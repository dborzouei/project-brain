"""Measure real CLI reads of synthetic message files. Requires an installed wheel."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

parser = argparse.ArgumentParser()
parser.add_argument("--count", type=int, default=10000)
count = parser.parse_args().count
assert 10 <= count <= 50000
stats = {}


def run(*args, payload=None):
    start = time.perf_counter()
    result = subprocess.check_output([sys.executable, "-m", "project_brain.cli", *args],
                                     cwd=root, input=payload)
    stats[" ".join(args[:2])] = round(time.perf_counter() - start, 3)
    return result.decode("utf-8")


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    run("init", "--prefix", "DM", "--name", "Synthetic")
    run("record", "SES", "--actor", "Test", "--title", "Trial", "--body", "fixture")
    folder = root / "brain/messages"
    folder.mkdir(exist_ok=True)
    ids = [f"m{count-i:06}" for i in range(count)]
    for i, key in enumerate(ids):
        row = dict(id=key, parent=ids[i-1] if i else None, role="assistant" if i%2 else "user",
                   mode="verbatim", scope="core", event="reply" if i else "root", thread="t",
                   captured_at="2026-12-25T00:00:00+00:00", origin="synthetic", record="DM-SES-0001",
                   summary=f"note {i}", text=f"{i} " + ("متن نمونه " * 40))
        (folder/f"{key}.json").write_text(json.dumps(row, ensure_ascii=False), encoding="utf-8")
    run("validate", "--closed")
    assert ids[-1] in run("resume")
    graph = json.loads(run("chat", "export"))
    assert len(graph["messages"]) == count
    for i in range(1, count):
        assert graph["children"][ids[i-1]] == [ids[i]]
    context = dict(history=[graph["messages"][k] for k in ids[-2:]],
                   incoming=dict(role="user", text="new question"))
    result = json.loads(run("chat", "match", payload=json.dumps(context).encode()))
    assert result["action"] == "reply" and result["parent"] == ids[-1]
    run("viewer", "--no-open", "--output", "map.html")
    print(json.dumps(dict(messages=count, bytes=(root/"map.html").stat().st_size, seconds=stats)))
