import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class Brain(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.git("init", "-q", "-b", "main")
        self.cli("init", "--name", "Demo", "--prefix", "T", "--memory", "git")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=t@example.org", "commit", "-qm", "base")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.root, check=True)

    def cli(self, *args, fail=False):
        result = subprocess.run([sys.executable, "-m", "project_brain.cli", *args],
                                cwd=self.root, text=True, capture_output=True)
        self.assertEqual(result.returncode, 2 if fail else 0, result.stderr)
        return result.stdout + result.stderr

    def add(self, *opts, fail=False):
        return self.cli("record", "DEC", "--actor", "Tester", "--title", "آزمون",
                        "--body", "Local note", *opts, fail=fail)

    def test_isolation(self):
        self.git("checkout", "-qb", "a")
        self.assertIn("Unmapped", self.add(fail=True))
        self.cli("workstream", "WS-A", "--base", "main")
        self.add()
        self.cli("checkpoint", "create", "--actor", "Tester", "--title", "pass", "--body", "local")
        self.assertIn("T-WS-A-CP-0001", self.cli("resume"))
        self.git("checkout", "-qb", "b")
        self.cli("workstream", "WS-B", "--base", "main")
        self.assertNotIn("WS-A", self.cli("search", "آزمون"))
        self.assertIn("WS-A", self.cli("search", "آزمون", "--all"))
        self.assertNotIn("WS-A", self.cli("search", "آزمون", "--scope", "core"))
        self.cli("validate")

    def test_index(self):
        self.add()
        self.cli("index")
        path = self.root / ".project-brain/indexes/catalog.json"
        data = path.read_bytes()
        path.unlink()
        self.cli("index")
        self.assertEqual(path.read_bytes(), data)

    def test_supersession(self):
        self.add()
        self.add("--status", "accepted", "--link", "supersedes=T-DEC-0001")
        self.assertIn("T-DEC-0001 superseded", self.cli("search", "آزمون"))

    def test_invalid(self):
        self.add("--link", "related=T-CP-0099", fail=True)
        self.add("--status", "observed", fail=True)
        self.assertIn("T-DEC-0001", self.add())
        self.cli("validate")

    def test_conflict(self):
        p = self.root / ".project-brain/agents/researcher/SOUL.md"
        p.write_text("custom")
        self.cli("upgrade", "--apply", fail=True)
        self.assertEqual(p.read_text(), "custom")
        self.cli("doctor", fail=True)

    def test_upgrade(self):
        self.add()
        before = {p: p.read_bytes() for p in (self.root / "brain").rglob("*.md")}
        p = self.root / ".project-brain/lock.json"
        old = json.loads(p.read_text())
        old["version"] = "1.0.0"
        f = ".project-brain/profiles/business.md"
        del old["files"][f]
        (self.root / f).unlink()
        p.write_text(json.dumps(old))
        self.cli("upgrade")
        self.assertFalse((self.root / f).exists())
        self.cli("upgrade", "--apply")
        self.assertTrue((self.root / f).exists())
        self.cli("validate")
        self.assertTrue(all(p.read_bytes() == v for p, v in before.items()))

    def test_stale(self):
        self.cli("checkpoint", "create", "--actor", "T", "--title", "x", "--body", "y")
        (self.root / "brain/STATE.md").write_text("stale")
        self.cli("validate", fail=True)

    def test_collision(self):
        self.cli("init", "--name", "Second", "--prefix", "Z", fail=True)
        self.cli("profile", "add", "scientific")
        self.assertIn("scientific", self.cli("doctor"))

    def test_incoming_links(self):
        self.add()
        self.add("--link", "related=T-DEC-0001")
        self.assertIn("Incoming: T-DEC-0002", self.cli("show", "T-DEC-0001"))

    def test_detached(self):
        self.git("checkout", "-q", "--detach")
        self.assertIn("Detached", self.add(fail=True))
        self.assertIn("T-DEC-0001", self.add("--scope", "core"))

    def test_promotion(self):
        self.add()
        self.git("checkout", "-qb", "a")
        self.cli("workstream", "WS-A", "--base", "main")
        self.add()
        args = ["--scope", "core", "--status", "accepted", "--link", "promotes=T-WS-A-DEC-0001"]
        self.add(*args, fail=True)
        self.add(*args, "--link", "source=T-DEC-0001")
        self.assertIn("T-DEC-0002", self.cli("search", "local", "--scope", "core"))

    def test_project_instructions(self):
        self.assertTrue((self.root / "SOUL.md").is_file())
        self.assertEqual(len(list(self.root.glob(".agents/skills/*/SKILL.md"))), 12)
        self.assertEqual(len(list(self.root.glob(".project-brain/agents/*/SOUL.md"))), 10)

    def test_turn_recovery(self):
        params = ["--actor", "User", "--title", "ask", "--body", "test"]
        key = self.cli("turn", "start", *params).strip()
        self.assertIn(key, self.cli("resume"))
        self.assertIn(key, self.cli("validate", "--closed", fail=True))
        self.cli("turn", "finish", key, "--actor", "Assistant", "--title", "answer", "--body", "done")
        self.cli("validate", "--closed")
        self.cli("turn", "finish", key, *params, fail=True)
        self.assertIn("Incoming: T-DISC-0001", self.cli("show", key))
        self.assertNotIn("T-DISC-0002", self.cli("search", "test"))

    def test_turn_scope(self):
        params = ["--actor", "Tester", "--title", "ask", "--body", "test"]
        self.git("checkout", "-qb", "topic")
        self.cli("workstream", "WS-A", "--base", "main")
        key = self.cli("turn", "start", *params).strip()
        self.assertNotIn(key, self.cli("resume", "--scope", "core"))
        self.cli("turn", "finish", key, *params, "--scope", "core", fail=True)
        self.assertIn(key, self.cli("doctor"))

    def test_route(self):
        self.assertIn("TURNS.md", (self.root / "AGENTS.md").read_text())
        self.assertIn("milestone", (self.root / ".project-brain/TURNS.md").read_text())
        result = self.cli("route").splitlines()
        self.assertEqual(len(result), 3)
        for key in ["capture", "audit", "resume"]:
            self.assertIn("brain-" + key + "/", " ".join(result))
        result = self.cli("route", "bootstrap", "branch", "trial", "hypothesis", "context",
                          "choice", "milestone", "upgrade", "trial").splitlines()
        self.assertEqual(len(set(result)), 12)
        for path in result:
            self.assertTrue((self.root / path).is_file())
        self.cli("route", "unknown", fail=True)

    def test_interrupted_turn_context(self):
        key = self.cli("turn", "start", "--title", "Review intake", "--actor", "User",
                       "--body", "Private request details").strip()
        task = self.cli("record", "TSK", "--actor", "Assistant", "--title", "Saved plan",
                        "--body", "Private task details", "--link", "source=" + key).strip()
        self.cli("record", "TSK", "--actor", "Assistant", "--title", "Unrelated work",
                 "--body", "Other")
        out = self.cli("resume")
        for marker in ["Review intake", "Saved plan", task + ".md", "Check records"]:
            self.assertIn(marker, out)
        for marker in ["Unrelated work", "Private task details", "Private request details"]:
            self.assertNotIn(marker, out)
        self.cli("turn", "finish", key, "--actor", "Assistant", "--title", "Answer", "--body", "done")
        self.assertNotIn("Saved plan", self.cli("resume"))

    def message(self, key, thread, event, parent=None, fail=False, scope="core",
                record="T-SES-0001", role="user"):
        parent_args = ["--parent", parent] if parent else []
        return self.cli("chat", "add", "--id", key, "--thread", thread, "--event", event,
                        "--record", record, "--scope", scope, "--mode", "verbatim",
                        "--role", role, "--origin", "synthetic", "--summary", "note",
                        "--body", "  فارسی\n**x**\n", *parent_args, fail=fail)

    def test_chat_tree(self):
        self.cli("turn", "start", "--title", "x", "--actor", "User", "--body", "x")
        self.message("a", "t1", "unknown")
        self.message("b", "t1", "reply", "a", role="assistant")
        self.message("c", "t2", "continue", "b")
        self.message("d", "t3", "fork", "a")
        self.message("e", "t4", "fork", "d")
        graph = json.loads(self.cli("chat", "export"))
        self.assertEqual(graph["children"]["a"], ["b", "d"])
        self.assertEqual(graph["messages"]["e"]["text"], "  فارسی\n**x**\n")
        self.assertEqual(graph["messages"]["c"]["event"], "continue")
        self.assertEqual(graph["messages"]["a"]["event"], "unknown")
        self.assertEqual(self.cli("chat", "export"), self.cli("chat", "export", "--all"))

    def test_bad_ancestry(self):
        self.cli("turn", "start", "--title", "x", "--actor", "User", "--body", "x")
        self.message("a", "t1", "root")
        self.message("a", "t1", "root", fail=True)
        self.message("b", "t1", "fork", "a", fail=True)
        self.message("b", "t1", "reply", "missing", fail=True)
        self.message("b", "t1", "reply", "a")
        self.message("c", "t1", "reply", "a", fail=True)
        self.message("d", "t2", "reply", "a", fail=True)
        self.message("../x", "t3", "root", fail=True)
        path = self.root / "brain/messages/a.json"
        row = json.loads(path.read_text())
        row.update(event="reply", parent="b")
        path.write_text(json.dumps(row))
        self.assertIn("Cycle", self.cli("validate", fail=True))

    def test_chat_scope(self):
        self.cli("turn", "start", "--title", "x", "--actor", "User", "--body", "x")
        self.message("a", "t1", "root")
        self.git("checkout", "-qb", "a")
        self.cli("workstream", "WS-A", "--base", "main")
        self.cli("turn", "start", "--title", "y", "--actor", "User", "--body", "y")
        self.message("b", "t2", "fork", "a", True, "WS-A", "T-WS-A-SES-0001")
        self.message("b", "t2", "unknown", None, False, "WS-A", "T-WS-A-SES-0001")
        self.assertEqual(list(json.loads(self.cli("chat", "export"))["messages"]), ["b"])
        self.assertEqual(len(json.loads(self.cli("chat", "export", "--all"))["messages"]), 2)

    def test_merge_and_review(self):
        for branch, days in [("A", "30"), ("B", "90")]:
            self.git("checkout", "-qb", branch, "main")
            self.cli("workstream", "WS-" + branch, "--base", "main")
            self.cli("record", "DEC", "--actor", "User", "--title", days,
                     "--body", days, "--status", "accepted", "--topic", "retention")
            self.git("add", "brain")
            self.git("-c", "user.name=Test", "-c", "user.email=t@example.org", "commit", "-qm", days)
        self.git("checkout", "-q", "main")
        for branch in ("A", "B"):
            self.git("-c", "user.name=Test", "-c", "user.email=t@example.org",
                     "merge", "--no-ff", "-qm", "merge", branch)
        self.assertEqual(self.cli("search", "retention"), "")
        self.assertIn("retention T-WS-A-DEC-0001 T-WS-B-DEC-0001", self.cli("doctor"))
        self.cli("validate", "--closed")

    def test_concurrent_workstreams(self):
        commands = []
        for b in ["a", "b"]:
            ws = "WS-" + b.upper()
            self.cli("workstream", ws, "--branch", b, "--base", "main")
            commands.append([sys.executable, "-m", "project_brain.cli", "record", "DEC",
                             "--title", b, "--scope", ws, "--body", b, "--actor", "agent"])
        writers = [subprocess.Popen(cmd, cwd=self.root, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, text=True) for cmd in commands]
        for writer in writers:
            out, err = writer.communicate(timeout=30)
            self.assertEqual(writer.returncode, 0, err)
        self.assertEqual(len(self.cli("search", "agent", "--all").splitlines()), 2)

    def test_same_message_race(self):
        self.cli("turn", "start", "--title", "x", "--actor", "User", "--body", "x")
        cmd = [sys.executable, "-m", "project_brain.cli", "chat", "add",
               "--id", "collision", "--record", "T-SES-0001", "--thread", "t1",
               "--event", "root", "--role", "user", "--mode", "verbatim",
               "--origin", "synthetic", "--summary", "note", "--body"]
        jobs = [subprocess.Popen(cmd + [body], cwd=self.root, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE) for body in ("first", "second")]
        for job in jobs:
            job.communicate(timeout=30)
        self.assertEqual(sorted(j.returncode for j in jobs), [0, 2])
        result = json.loads(self.cli("chat", "export"))["messages"]
        self.assertEqual(len(result), 1)
        self.assertIn(result["collision"]["text"], ["first", "second"])

    def test_match_apply_and_replay(self):
        self.cli("turn", "start", "--title", "x", "--actor", "User", "--body", "x")
        self.message("a", "t1", "root")
        self.message("b", "t1", "reply", "a", role="assistant")
        cmd = [sys.executable, "-m", "project_brain.cli", "chat", "match", "--apply",
               "--origin", "synthetic", "--record", "T-SES-0001", "--summary", "new"]
        data = json.dumps(dict(history=[dict(role="user",id="a",text="  فارسی\n**x**\n")],
                               incoming=dict(role="assistant", text="alternate")))
        def invoke():
            return subprocess.check_output(cmd, cwd=self.root, text=True, input=data).strip()
        key = invoke()
        self.assertEqual(json.loads(invoke())["action"], "replay")
        rows = json.loads(self.cli("chat", "export"))["messages"]
        self.assertEqual((len(rows), rows[key]["event"], rows[key]["parent"]), (3, "fork", "a"))
        self.cli("viewer", "--no-open", "--output", "map.html")
        self.assertIn("alternate", (self.root/"map.html").read_text(encoding="utf-8"))
        self.cli("viewer", "--no-open", "--output", "map.html", fail=True)

    def test_message_provenance(self):
        self.add()
        self.assertIn("SES or DISC", self.message("a", "t", "root", record="T-DEC-0001", fail=True))
        self.assertEqual(json.loads(self.cli("chat", "export"))["messages"], {})

    def interrupt(self, scope, point):
        script = """
import os,sys
from project_brain import cli
original = cli.write
def crash(p, *args, **kwargs):
    if sys.argv[2] == 'before' and p.parent.name == 'CP':
        os._exit(73)
    if p.name == 'STATE.md' and sys.argv[2] == 'during':
        os._exit(73)
    original(p, *args, **kwargs)
    if p.name == 'STATE.md' and sys.argv[2] == 'after':
        os._exit(73)
cli.write = crash
cli.run(cli.build_parser().parse_args(['checkpoint','create','--scope',sys.argv[1],
    '--title','draft','--actor','test','--body','saved\\r\\nsecond line']))
"""
        result = subprocess.run([sys.executable, "-c", script, scope, point], cwd=self.root)
        self.assertEqual(result.returncode, 73)

    def test_interrupted_checkpoint(self):
        self.cli("workstream", "WS-A", "--branch", "feature", "--base", "main")
        for scope in ("core", "WS-A"):
            for point in ("before", "during", "after"):
                self.interrupt(scope, point)
                self.assertIn("recover", self.cli("resume", "--scope", scope, fail=True))
                args = ["recover", "--scope", scope]
                preview = self.cli(*args)
                self.assertEqual(preview, self.cli(*args, "--dry-run"))
                self.assertIn("Preview", preview)
                self.cli(*args, "--apply")
                self.assertIn("No pending", self.cli(*args, "--apply"))
                self.cli("validate")
            self.assertIn("CP-0002", self.cli("resume", "--scope", scope))
        self.assertEqual(len(list((self.root/"brain").rglob("*-CP-*.md"))), 4)

    def test_recovery_conflict(self):
        self.interrupt("core", "during")
        path = self.root / "brain/STATE.md"
        path.write_text("manual edit")
        self.cli("recover", "--apply", fail=True)
        self.assertEqual(path.read_text(), "manual edit")

    def test_same_scope_checkpoints(self):
        cmd = [sys.executable, "-m", "project_brain.cli", "checkpoint", "create",
               "--actor", "agent", "--body", "ok", "--title"]
        jobs = [subprocess.Popen(cmd + [str(i)], cwd=self.root, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, text=True) for i in range(8)]
        ids = set()
        for job in jobs:
            out, err = job.communicate(timeout=30)
            self.assertEqual(job.returncode, 0, err)
            ids.add(out.strip())
        self.assertEqual(len(ids), 8)
        self.assertIn("T-CP-0008", self.cli("resume"))
        self.cli("validate", "--closed")

    def test_invalid_checkpoint_never_published(self):
        for opts in (["--body", "  "], ["--link", "source=missing"], ["--date", "x"]):
            self.cli("checkpoint", "create", "--actor", "A", "--title", "t", "--body", "ok",
                     *opts, fail=True)
            self.assertFalse((self.root/"brain/.checkpoint.pending").exists())
            self.assertFalse((self.root/"brain/records/CP").exists())
        self.cli("validate")

    def test_incompatible_archive_blocks_upgrade(self):
        self.cli("record", "SES", "--actor", "a", "--body", "ok", "--title", "test")
        self.add()
        self.message("a", "t", "root")
        path = self.root / "brain/messages/a.json"
        path.write_text(path.read_text().replace("T-SES-0001", "T-DEC-0001"))
        lock = self.root / ".project-brain/lock.json"
        before = lock.read_bytes()
        self.cli("upgrade", "--apply", fail=True)
        self.assertEqual(lock.read_bytes(), before)

    def test_release_order(self):
        from project_brain.cli import version_key
        versions = ["0.8.0", "0.9.0rc1", "0.9.0rc10", "0.9.0", "1.0.0"]
        self.assertEqual(sorted(reversed(versions), key=version_key), versions)

    def test_pending_upgrade_stops_without_writes(self):
        self.cli("workstream", "WS-A", "--branch", "feature", "--base", "main")
        self.interrupt("WS-A", "during")
        lock = self.root / ".project-brain/lock.json"
        original = lock.read_bytes()
        for opts in ([], ["--apply"]):
            self.assertIn("recover --scope WS-A", self.cli("upgrade", *opts, fail=True))
            self.assertEqual(original, lock.read_bytes())
        self.cli("recover", "--scope", "WS-A", "--apply")
        self.cli("upgrade", "--apply")
        self.cli("validate")

    def test_version_gate(self):
        lock = self.root / ".project-brain/lock.json"
        old = json.loads(lock.read_text())
        for version in ("0.0.9", "0.7.0", "1.2.1", "2.0.0"):
            old["version"] = version
            lock.write_text(json.dumps(old))
            self.assertIn("Unsafe version", self.cli("upgrade", "--apply", fail=True))
            self.assertEqual(json.loads(lock.read_text()), old)

    def test_device_transfer(self):
        with tempfile.TemporaryDirectory() as repo:
            remote = Path(repo)/"origin.git"
            self.git("init", "--bare", "-q", str(remote))
            self.git("remote", "add", "origin", str(remote))
            self.git("checkout", "-qb", "feature")
            self.cli("workstream", "WS-A", "--base", "main")
            self.git("config", "brain.device", "desk")
            self.cli("handoff", "claim")
            self.cli("handoff", "offer", "--to", "laptop", "--next", "review", fail=True)
            cp = self.cli("checkpoint", "create", "--title", "test", "--body", "ok", "--actor", "a").strip()
            self.git("config", "brain.device", "other")
            self.add(fail=True)
            self.git("config", "brain.device", "desk")
            ignore = self.root/".gitignore"
            ignore.write_text("**/records/CP/\n")
            self.cli("handoff", "offer", "--to", "laptop", "--next", "review", fail=True)
            ignore.unlink()
            self.cli("handoff", "offer", "--to", "laptop", "--next", "review")
            self.assertIn("laptop", self.cli("resume"))
            self.add(fail=True)
            self.git("add", ".")
            self.git("-c", "user.name=Test", "-c", "user.email=t@example.org", "commit", "-qm", "transfer")
            self.git("push", "-qu", "origin", "feature")
            sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=self.root, text=True).strip()
            self.git("clone", "-q", "-b", "feature", str(remote), str(Path(repo)/"second"))
            first = self.root
            self.root = Path(repo)/"second"
            args = ["handoff", "accept", "--sha", sha, "--checkpoint", cp]
            self.cli(*args, fail=True)
            self.git("config", "brain.device", "laptop")
            cp_file = next((self.root/"brain/workstreams/WS-A/records/CP").glob("*.md"))
            original = cp_file.read_bytes()
            cp_file.unlink()
            self.assertIn("Missing", self.cli("validate", fail=True))
            self.assertIn("Missing", self.cli(*args, fail=True))
            cp_file.write_bytes(original + b"changed")
            self.cli(*args, fail=True)
            cp_file.write_bytes(original)
            self.cli(*args, "--sha", "0"*40, fail=True)
            self.cli(*args, "--checkpoint", "wrong", fail=True)
            dirty = self.root/"dirty.txt"
            dirty.touch()
            self.cli(*args, fail=True)
            dirty.unlink()
            self.cli(*args)
            self.cli(*args, fail=True)
            self.assertIn("T-WS-A-DEC-0001", self.add())
            self.cli("validate", "--closed")
            self.root = first
            self.add(fail=True)

    def prior_install(self):
        import hashlib
        lock = self.root/".project-brain/lock.json"
        old = json.loads(lock.read_bytes())
        old["version"] = "1.0.0"
        oldname = ".project-brain/TURNS.md"
        (self.root/oldname).write_bytes(b"old\r\n")
        old["files"][oldname] = hashlib.sha256(b"old\n").hexdigest()
        newname = ".project-brain/profiles/business.md"
        del old["files"][newname]
        (self.root/newname).unlink()
        lock.write_bytes(json.dumps(old).encode())
        return lock, self.root/oldname, self.root/newname

    def stop_upgrade(self, flag, point):
        script = """
import os, sys
from project_brain import cli
original = cli.write
def crash(p, *args, **kwargs):
    original(p, *args, **kwargs)
    if p.name == sys.argv[2]:
        os._exit(73)
cli.write = crash
cli.run(cli.build_parser().parse_args(["upgrade",sys.argv[1]]))
"""
        r = subprocess.run([sys.executable, "-c", script, flag, point], cwd=self.root)
        self.assertEqual(r.returncode, 73)

    def test_upgrade_crash_resume(self):
        lock, prior, new = self.prior_install()
        self.stop_upgrade("--apply", "upgrade.json")
        self.assertIn("Pending upgrade", self.cli("upgrade"))
        self.assertEqual(prior.read_bytes(), b"old\r\n")
        self.cli("upgrade", "--apply", fail=True)
        self.cli("upgrade", "--resume", "--rollback", fail=True)
        self.cli("resume", fail=True)
        self.stop_upgrade("--resume", "TURNS.md")
        self.stop_upgrade("--resume", "lock.json")
        self.cli("validate", fail=True)
        self.cli("upgrade", "--resume")
        self.assertTrue(new.is_file())
        self.cli("validate")
        self.assertIn("No pending", self.cli("upgrade", "--resume"))

    def test_upgrade_crash_rollback(self):
        lock, prior, new = self.prior_install()
        original = lock.read_bytes()
        self.stop_upgrade("--apply", "lock.json")
        self.stop_upgrade("--rollback", "TURNS.md")
        self.cli("upgrade", "--rollback")
        self.assertFalse(new.exists())
        self.assertEqual(prior.read_bytes(), b"old\r\n")
        self.assertEqual(lock.read_bytes(), original)
        self.assertIn("No pending", self.cli("upgrade", "--rollback"))
        self.cli("upgrade", "--apply")
        self.cli("validate")

    def test_upgrade_external_edit(self):
        lock, prior, new = self.prior_install()
        self.stop_upgrade("--apply", "lock.json")
        installed = prior.read_bytes()
        new.write_bytes(b"manual")
        for flag in ("--resume", "--rollback"):
            self.assertIn("conflict", self.cli("upgrade", flag, fail=True))
            self.assertEqual(new.read_bytes(), b"manual")
            self.assertEqual(prior.read_bytes(), installed)
        tx = self.root/".project-brain/transactions/upgrade.json"
        tx.write_text(tx.read_text().replace("old", "modified"))
        self.assertIn("Damaged", self.cli("upgrade", "--rollback", fail=True))

    def test_journal_must_not_be_visible_to_git(self):
        lock, prior, new = self.prior_install()
        ignore = self.root/".project-brain/transactions/.gitignore"
        ignore.parent.mkdir(exist_ok=True)
        ignore.write_text("*.tmp\n")
        before = lock.read_bytes()
        self.assertIn("Git must ignore", self.cli("upgrade", "--apply", fail=True))
        self.assertFalse((ignore.parent/"upgrade.json").exists())
        self.assertEqual(lock.read_bytes(), before)
        self.assertEqual(prior.read_bytes(), b"old\r\n")
        ignore.write_text("*\n")
        self.stop_upgrade("--apply", "upgrade.json")
        git_status = subprocess.check_output(["git", "status", "--porcelain", "--untracked-files=all"],
                                             cwd=self.root, text=True)
        self.assertNotIn("upgrade.json", git_status)
        self.cli("upgrade", "--rollback")
