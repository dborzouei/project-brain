"""Reproducible bulk fixture. Run with an installed CLI from any directory."""
import argparse
import contextlib
import io
import json
import os
from pathlib import Path
import tempfile
import time

from project_brain.cli import main

parser = argparse.ArgumentParser()
parser.add_argument("--groups", type=int, default=2500)
n = parser.parse_args().groups
assert 1 <= n <= 50000
stats = {}


def run(label, *args):
    import sys
    sys.argv = ["brain", *args]
    buf = io.StringIO()
    start = time.perf_counter()
    with contextlib.redirect_stdout(buf):
        main()
    stats[label] = round(time.perf_counter() - start, 3)
    return buf.getvalue()


with tempfile.TemporaryDirectory() as tmp, contextlib.ExitStack() as stack:
    stack.callback(os.chdir, Path.cwd())
    os.chdir(tmp)
    run("init", "init", "--name", "Synthetic", "--prefix", "S")
    for kind in ("SES", "DEC", "EVD", "FND"):
        path = Path("brain/records") / kind
        path.mkdir(parents=True)
        for i in range(1, n+1):
            key = f"S-{kind}-{i:04}"
            links = {} if kind == "SES" else {"source": [f"S-SES-{i:04}"]}
            if kind == "FND":
                links.update(evidence=[f"S-EVD-{i:04}"], related=[f"S-DEC-{i:04}"])
            row = dict(id=key, kind=kind, title=f"سند {kind} {i}", actor="synthetic",
                       scope="core", status="observed" if kind == "FND" else "recorded",
                       topics=["fixture"], date="2026-12-25", links=links)
            (path / (key+".md")).write_text("---\n"+json.dumps(row)+"\n---\n"+
                f"آزمون-{kind}-{i:08} "+("متن نمونه "*25)+"\n", encoding="utf-8")
    assert f"OK {4*n} records" in run("validate", "validate", "--closed")
    run("index", "index")
    p = Path(".project-brain/indexes")
    snapshot = {x.name: x.read_bytes() for x in p.iterdir()}
    assert len(snapshot["relations.jsonl"].splitlines()) == n*5
    run("rebuild", "index")
    assert snapshot == {x.name: x.read_bytes() for x in p.iterdir()}
    for i in {1, (n+1)//2, n}:
        output = run("search_"+str(i), "search", f"آزمون-FND-{i:08}")
        assert len(output.splitlines()) == 1 and output.startswith(f"S-FND-{i:04} ")
    assert not run("miss", "search", "no-matching-text-here")
    run("resume", "resume")
    run("append", "record", "TSK", "--actor", "test", "--title", "write", "--body", "ok")
    print(json.dumps(dict(records=4*n, edges=5*n, seconds=stats)))
