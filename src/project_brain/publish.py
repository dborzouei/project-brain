"""Build a standalone snapshot without copying a Git history."""
import hashlib
import json
import re
import shutil
from pathlib import Path

BLOCKED = {".git", ".agents", ".project-brain", "brain", "agents.md", "soul.md",
           "conversations.json", ".brain-publish.json"}


def approved_path(name):
    parts = name.split("/")
    for part in parts:
        key = part.lower()
        if (not re.fullmatch(r"[a-zA-Z0-9._-]+", part) or key.endswith(".")
                or key in BLOCKED or key.startswith(".env")
                or key.endswith((".key", ".pem", ".pfx", ".jsonl"))
                or key.split(".")[0] in {"con", "aux", "prn", "nul"}):
            raise ValueError(f"Restricted publication path: {name}")
    return Path(name)


def snapshot():
    manifest = Path(".brain-publish.json")
    if manifest.is_symlink():
        raise ValueError("Unsafe publication manifest")
    rows = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("Provide a nonempty publication list")
    result = {}
    seen = set()
    for row in rows:
        src = approved_path(row["source"])
        dest = approved_path(row.get("target", row["source"]))
        key = dest.as_posix().lower()
        if key in seen or any(p.is_symlink() for p in (src, *src.parents)) or not src.is_file():
            raise ValueError(f"Duplicate target or unsafe source: {src}")
        seen.add(key)
        raw = src.read_bytes()
        image = row.get("format") == "png"
        if image and (src != dest or src.suffix != ".png" or not raw.startswith(b"\x89PNG\r\n\x1a\n")):
            raise ValueError(f"Expected a PNG at its original path: {src}")
        data = raw if image else raw.replace(b"\r\n", b"\n")
        digest = hashlib.sha256(data).hexdigest()
        if digest != row["sha256"]:
            raise ValueError(f"Review changed file: {src}")
        if (not image and b"\0" in data) or re.search(
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----|github_pat_[\w]{30,}|gh[pousr]_[\w]{30,}|sk-[\w-]{30,}",
            data.decode("latin1" if image else "utf-8")
        ):
            raise ValueError(f"Potential secret or binary: {src}")
        result[dest] = data
    return result


def publish(args):
    files = snapshot()
    if args.dry_run:
        for path, data in files.items():
            print(hashlib.sha256(data).hexdigest(), path.as_posix())
    if args.export:
        target = args.export
        if target.is_symlink() or target.resolve().is_relative_to(Path.cwd().resolve()):
            raise ValueError("Choose a new directory outside the project")
        target.mkdir()
        try:
            for path, data in files.items():
                out = target / path
                out.parent.mkdir(parents=True, exist_ok=True)
                with out.open("xb") as stream:
                    stream.write(data)
        except BaseException:
            shutil.rmtree(target)
            raise
    print(len(files), "approved files verified")
