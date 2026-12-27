import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class Privacy(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "project"
        self.root.mkdir()
        self.git("init", "-q", "-b", "main")

    def git(self, *args):
        return subprocess.check_output(["git", *args], cwd=self.root, text=True)

    def cli(self, *args, fail=False):
        result = subprocess.run([sys.executable, "-m", "project_brain.cli", *args],
                                input="", cwd=self.root, capture_output=True, text=True)
        self.assertEqual(bool(result.returncode), fail, result.stderr)
        return result.stdout

    def test_default_local_with_records(self):
        (self.root / ".gitignore").write_text("*.log")
        (self.root / "SOUL.md").write_text("keep")
        self.assertIn("Other clones", self.cli("init", "--name", "Demo", "--prefix", "T"))
        self.cli("turn", "start", "--title", "Test", "--actor", "Sam", "--body", "private")
        self.cli("index")
        self.git("add", ".")
        self.assertEqual(set(self.git("ls-files").split()), {".gitignore", "SOUL.md"})
        self.assertTrue((self.root / ".gitignore").read_text().startswith("*.log\n"))
        self.cli("handoff", "status", fail=True)

    def test_explicit_git(self):
        self.cli("init", "--name", "Demo", "--prefix", "T", "--memory", "git")
        self.git("add", ".")
        self.assertIn("brain/STATE.md", self.git("ls-files").splitlines())

    def test_tracked_memory(self):
        (self.root / "brain").mkdir()
        path = self.root / "brain/old"
        path.write_text("test")
        self.git("add", ".")
        path.unlink()
        path.parent.rmdir()
        self.cli("init", "--name", "Demo", "--prefix", "T", "--memory", "local", fail=True)
        self.assertFalse((self.root / ".gitignore").exists())

    def approve(self, src, data=b"product", dest="file"):
        row = dict(source=src, target=dest, sha256=hashlib.sha256(data).hexdigest())
        (self.root / ".brain-publish.json").write_text(json.dumps([row]))

    def test_clean_export(self):
        self.cli("init", "--name", "Demo", "--prefix", "T", "--memory", "local")
        self.approve("product")
        src = self.root / "product"
        src.write_text("product")
        out = self.root.parent / "out"
        self.cli("publish", "--dry-run")
        self.cli("publish", "--audit")
        self.cli("publish", "--export", "here", fail=True)
        self.cli("publish", "--export", str(out))
        self.assertEqual(list(out.iterdir()), [out / "file"])
        self.cli("publish", "--export", str(out), fail=True)
        src.write_text("modified")
        self.cli("publish", "--audit", fail=True)

    def test_restricted(self):
        for name in ("brain/chat", ".git/config", ".env", "SOUL.md"):
            path = self.root / name
            if not path.exists():
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(b"product")
            self.approve(name, path.read_bytes())
            self.cli("publish", "--audit", fail=True)
        (self.root / "src").write_bytes(b"product")
        for dest in ("../escape", "/absolute", "a\\b", "dir/.git/HEAD"):
            self.approve("src", dest=dest)
            self.cli("publish", "--audit", fail=True)

    def test_png_is_opt_in_and_preserves_bytes(self):
        data = b"\x89PNG\r\n\x1a\n\x00"
        (self.root / "demo.png").write_bytes(data)
        self.approve("demo.png", data, "demo.png")
        self.cli("publish", "--audit", fail=True)
        manifest = self.root / ".brain-publish.json"
        row = json.loads(manifest.read_text())[0]
        manifest.write_text(json.dumps([dict(row, format="png")]))
        out = self.root.parent / "out"
        self.cli("publish", "--export", str(out))
        self.assertEqual((out / "demo.png").read_bytes(), data)
        (self.root / "demo.png").write_bytes(data + b"x")
        self.cli("publish", "--audit", fail=True)
