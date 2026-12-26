"""One reviewed public message per file. Parentage never follows timestamps."""
import datetime
import json
import re
import sys
import uuid

EVENTS = ("root", "reply", "continue", "fork", "unknown")
ROLES = ("user", "assistant")
MODES = ("verbatim", "redacted", "summary", "draft")


def arguments(sub):
    cmd = sub.add_parser("chat").add_subparsers(dest="action", required=True)
    p = cmd.add_parser("add")
    p.add_argument("--scope")
    p.add_argument("--id", default="m-" + uuid.uuid4().hex)
    p.add_argument("--thread", required=True)
    p.add_argument("--role", required=True, choices=ROLES)
    p.add_argument("--event", required=True, choices=EVENTS)
    p.add_argument("--mode", required=True, choices=MODES)
    p.add_argument("--parent")
    p.add_argument("--record", required=True)
    p.add_argument("--summary", required=True)
    p.add_argument("--body", default="-")
    p.add_argument("--origin", required=True)
    p = cmd.add_parser("match")
    p.add_argument("--scope")
    p.add_argument("--apply", action="store_true")
    p.add_argument("--record")
    p.add_argument("--summary")
    p.add_argument("--origin")
    p.add_argument("--mode", choices=MODES, default="verbatim")
    p = cmd.add_parser("export")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--all", action="store_true")
    group.add_argument("--scope")


def check(ok, error):
    if not ok:
        raise ValueError(error)


def token(value):
    return isinstance(value, str) and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,95}", value)


def validate(rows, docs):
    threads, next_ids = {}, {}
    fields = set("id role scope thread event mode parent record summary text origin captured_at".split())
    for k, row in rows.items():
        check(set(row) == fields and token(k) and row["id"] == k, "Invalid message fields")
        thread, parent, scope = row["thread"], row["parent"], row["scope"]
        check(token(thread) and row["role"] in ROLES and row["mode"] in MODES, k)
        check(all(isinstance(row[f], str) and row[f].strip()
                  for f in ("text", "summary", "origin", "captured_at")), "Missing data " + k)
        check(datetime.datetime.fromisoformat(row["captured_at"]).tzinfo, "Missing time zone")
        ref = docs.get(row["record"])
        check(ref and ref["scope"] == scope, "Missing or cross-scope record " + k)
        check(ref["kind"] in {"SES", "DISC"}, "Transcript requires SES or DISC: " + k)
        event = row["event"]
        check(event in EVENTS, "Unknown event")
        if event in ("root", "unknown"):
            check(parent is None, "Unexpected parent " + k)
        else:
            check(token(parent) and parent in rows and rows[parent]["scope"] == scope,
                  "Missing or cross-scope parent " + k)
            check((rows[parent]["thread"] == thread) == (event == "reply"),
                  "Use a fresh thread for a fork or continuation")
        if event != "reply":
            check((scope, thread) not in threads, "Duplicate thread start " + thread)
            threads[scope, thread] = k
        else:
            check(parent not in next_ids, "Two replies in one thread. Use a fork")
            next_ids[parent] = k
    done = set()
    for key in rows:
        path = set()
        while key is not None and key not in done:
            check(key not in path, "Cycle in transcript")
            path.add(key)
            key = rows[key]["parent"]
        done.update(path)


def load_rows(root, read, docs):
    rows = {}
    for p in sorted(root.rglob("messages/**/*.json")):
        row = json.loads(read(p))
        check(isinstance(row, dict) and p.stem not in rows, "Duplicate or invalid message")
        check(p == root / "messages" / (p.stem + ".json"), "Unexpected message path")
        rows[p.stem] = row
    validate(rows, docs)
    return rows


def run(a, root, docs, rows, current, write, dump, scopes):
    if a.action == "export" and a.all:
        selected = rows
    else:
        scope = a.scope or current()
        check(scope == "core" or scope in scopes().values(), "Unknown scope")
        if a.action == "match" and not resolve(a, rows, scope, dump):
            return
        if a.action == "add":
            body = sys.stdin.buffer.read().decode("utf-8") if a.body == "-" and not hasattr(a, "apply") else a.body
            row = {field: getattr(a, field) for field in
                   ("id", "role", "thread", "event", "mode", "parent", "record", "summary", "origin")}
            row.update(scope=scope, text=body,
                       captured_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
            check(a.id not in rows, "Message ID already exists")
            rows[a.id] = row
            validate(rows, docs)
            write(root / "messages" / (a.id + ".json"), dump(row), new=True)
            print(a.id)
            return
        selected = {k: row for k, row in rows.items() if row["scope"] == scope}
    children = {k: [] for k in selected}
    starts = []
    for k, row in selected.items():
        if row["parent"] is not None:
            children[row["parent"]].append(k)
        if row["event"] != "reply":
            starts.append(k)
    output = {"format": 1, "messages": selected, "thread_starts": starts, "children": children}
    sys.stdout.buffer.write(dump(output).encode("utf-8"))


def match(rows, payload):
    """Match complete visible context suffixes. Never use timestamps or fuzzy search."""
    check(isinstance(payload, dict), "Expected history and incoming")
    check(isinstance(payload.get("new_thread", False), bool), "new_thread must be boolean")
    history, incoming = payload.get("history"), payload.get("incoming")
    check(isinstance(history, list) and isinstance(incoming, dict), "Invalid context")
    for item in [*history, incoming]:
        check(isinstance(item, dict) and item.get("role") in ROLES
              and isinstance(item.get("text"), str) and item["text"].strip(), "Invalid message")

    def same(row, msg):
        return (row["role"] == msg["role"] and
                row["text"].replace("\r\n", "\n") == msg["text"].replace("\r\n", "\n")
                and ("id" not in msg or msg["id"] == row["id"]))

    if not history:
        return {"action": "unknown", "reason": "missing_history"}
    candidates = []
    for key in rows:
        at = key
        for item in reversed(history):
            if at is None or not same(rows[at], item):
                break
            at = rows[at]["parent"]
        else:
            candidates.append(key)
    if len(candidates) != 1:
        return {"action": "ambiguous" if candidates else "unknown", "candidates": candidates}
    parent = candidates[0]
    children = [r for r in rows.values() if r["parent"] == parent]
    seen = [r["id"] for r in children if same(r, {"role": incoming["role"], "text": incoming["text"]})]
    if not history[-1].get("id"):
        if len(history) < 2:
            return {"action": "ambiguous", "candidates": candidates, "reason": "single_message"}
        at = parent
        for item in reversed(history):
            if rows[at]["mode"] != "verbatim":
                return {"action": "ambiguous", "candidates": candidates, "reason": "unverified_text"}
            at = rows[at]["parent"]
    if any(rows[k]["mode"] != "verbatim" for k in seen):
        return {"action": "ambiguous", "reason": "unverified_child",
                "parent": parent, "candidates": seen}
    if seen:
        return {"action": "replay" if len(seen) == 1 else "ambiguous",
                "parent": parent, "candidates": seen}
    action = "fork" if children else "continue" if payload.get("new_thread") else "reply"
    return {"action": action, "parent": parent, "matched": len(history),
            "thread": rows[parent]["thread"] if action == "reply" else None}


def resolve(a, rows, scope, dump):
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
    decision = match({k: r for k, r in rows.items() if r["scope"] == scope}, data)
    if not a.apply or decision["action"] not in ("reply", "fork", "continue"):
        print(dump(decision))
        return False
    check(a.record and a.summary and a.origin, "Apply requires --record --summary --origin")
    a.role, a.body = data["incoming"]["role"], data["incoming"]["text"]
    a.event, a.parent = decision["action"], decision["parent"]
    a.thread = decision["thread"] or "t-" + uuid.uuid4().hex
    a.id = "m-" + uuid.uuid4().hex
    a.origin += " | context match: " + str(decision["matched"])
    a.action = "add"
    return True
