"""replica init on a throwaway project."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

CLI = Path(__file__).resolve().parents[2] / "skills/replica/scripts/replica.py"


def replica(*args, code=0):
    result = subprocess.run([sys.executable, "-B", CLI, *map(str, args)], capture_output=True, text=True)
    assert result.returncode == code, result.stdout + result.stderr
    return json.loads(result.stdout or result.stderr)


class Init(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "200-demo"

    def test_creates_once_and_keeps_files(self):
        self.root.mkdir()
        (self.root / "README.md").write_text("mine\n")
        args = ("init", self.root, "--genre", "levels", "--engine", "unity")
        replica(*args, "--apply", replica(*args)["plan_sha256"])
        self.assertEqual((self.root / "README.md").read_text(), "mine\n")
        self.assertIn("关卡工作台", (self.root / "GLOSSARY.md").read_text())
        self.assertIn("/game/[Ll]ibrary/", (self.root / ".gitignore").read_text())
        again = replica(*args)
        self.assertEqual((again["create"], again["mkdir"], again["gitignore_add"]), ([], [], []))

    def test_stale_plan_rejected(self):
        plan = replica("init", self.root)["plan_sha256"]
        self.root.mkdir()
        (self.root / "AGENTS.md").write_text("x\n")
        replica("init", self.root, "--apply", plan, code=2)


if __name__ == "__main__":
    unittest.main()
