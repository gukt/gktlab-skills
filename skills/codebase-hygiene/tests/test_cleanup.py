"""CLI regression cases using disposable files only."""

import hashlib
import json
import py_compile
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"


class CleanupTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name)
        self.root = self.parent / "repo"
        self.root.mkdir()
        self.source = self.root / "module.py"
        self.source.write_text("value = 42\n")
        (self.root / ".gitignore").write_text("__pycache__/\n.work/\nartifacts/\n")
        self.cache = Path(py_compile.compile(str(self.source), doraise=True))
        for args in [
            ["init", "-q"],
            ["add", "."],
            [
                "-c",
                "user.name=Test",
                "-c",
                "user.email=test@example.org",
                "-c",
                "commit.gpgsign=false",
                "commit",
                "-qm",
                "fixture",
            ],
        ]:
            subprocess.run(["git", *args], cwd=self.root, check=True)
        self.guard = [
            sys.executable,
            "-B",
            str(SCRIPTS / "verify.py"),
            ".",
            "--pin",
            "module.py",
        ]

    def cli(self, *args, fail=False, script="cleanup.py"):
        r = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / script), *map(str, args)],
            check=False,
            text=True,
            capture_output=True,
        )
        if fail:
            self.assertNotEqual(r.returncode, 0)
            return r.stderr
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def apply(self, plan, command=None, fail=False):
        return self.cli(
            "apply-safe",
            self.root,
            "--plan-id",
            plan["id"],
            "--quarantine",
            self.parent,
            "--check",
            json.dumps(command or self.guard),
            fail=fail,
        )

    def test_restore_conflict_and_recurrence(self):
        old = self.cache.read_bytes()
        batch = self.apply(self.cli("plan", self.root))["batch"]
        self.assertFalse(self.cache.exists())
        self.cache.write_bytes(b"new")
        self.assertTrue(self.cli("recheck", self.root, batch)["present_changed"])
        self.cli("restore", self.root, batch, fail=True)
        self.assertEqual(self.cache.read_bytes(), b"new")
        self.cache.unlink()
        self.cli("restore", self.root, batch)
        self.assertEqual(self.cache.read_bytes(), old)

    def test_failed_validation_and_stale_plan(self):
        plan = self.cli("plan", self.root)
        old = self.cache.read_bytes()
        err = self.apply(
            plan,
            [*self.guard, "--pin", self.cache.relative_to(self.root).as_posix()],
            fail=True,
        )
        self.assertIn("rolled back and rechecked", err)
        self.assertEqual(self.cache.read_bytes(), old)
        self.source.write_text("value = 99\n")
        self.apply(plan, fail=True)
        self.assertEqual(self.cache.read_bytes(), old)

    def test_protected_and_mismatched_backup(self):
        tmp = self.root / ".work"
        tmp.mkdir()
        (tmp / "ref.png").write_bytes(b"original")
        (tmp / "link.png").symlink_to(tmp / "ref.png")
        backup = self.parent / "backup"
        (backup / ".work").mkdir(parents=True)
        (backup / ".work/ref.png").write_bytes(b"wrong")
        result = self.cli(
            "plan",
            self.root,
            ".work/ref.png",
            ".work/link.png",
            "module.py",
            "../other",
            "--backup",
            backup,
        )
        self.assertFalse(result["eligible"])
        self.assertEqual(len(result["held"]), 4)

    def test_manifest_and_inventory(self):
        db = self.root / "artifacts" / "drafts" / "library.sqlite3"
        db.parent.mkdir(parents=True)
        db.write_bytes(b"fixture")
        sha = hashlib.sha256(db.read_bytes()).hexdigest()
        text = self.root / "hashes.txt"
        text.write_text(f"{sha}  artifacts/drafts/library.sqlite3\n")
        report = self.cli(
            self.root, "--artifacts", "artifacts", "--manifest", text, script="scan.py"
        )
        self.assertEqual(report["counts"]["manifest_match"], 1)
        self.assertEqual(report["artifacts"]["database"]["files"], 1)
        (self.root / "files.json").write_text(
            json.dumps([{"file": db.name, "sha256": sha}])
        )
        args = [self.root, "--manifest", "files.json", "artifacts/drafts"]
        self.cli(*args, script="verify.py")
        db.write_bytes(b"broken")
        self.cli(*args, script="verify.py", fail=True)

    def test_backed_derivative(self):
        key = "artifacts/evidence/run/test-frames/01.png"
        backup = self.parent / "backup"
        for folder in [self.root, backup]:
            path = folder / key
            path.parent.mkdir(parents=True)
            path.write_bytes(b"frame")
        targets = [key, "--backup", backup]
        plan = self.cli("plan", self.root, *targets)
        args = [
            *targets,
            "--plan-id",
            plan["id"],
            "--quarantine",
            self.parent,
            "--check",
            json.dumps(self.guard),
        ]
        self.cli("apply-safe", self.root, *args, fail=True)
        result = self.cli("apply", self.root, *args)
        self.assertFalse((self.root / key).exists())
        self.assertEqual(self.cli("recheck", self.root, result["batch"])["absent"], 1)
        self.cli("restore", self.root, result["batch"])
        self.assertEqual((self.root / key).read_bytes(), b"frame")
        (backup / key).write_bytes(b"different")
        self.cli("apply", self.root, *args, fail=True)
        self.assertTrue((self.root / key).exists())
