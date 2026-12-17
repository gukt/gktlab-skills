import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "skills/replica/main/scripts/replica.py"


class Setup(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def run_cli(self, *args, code=0):
        result = subprocess.run([sys.executable, CLI, *args], text=True, check=False, capture_output=True)
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return json.loads(result.stderr if code == 2 else result.stdout)

    def test_inspect_writes_nothing(self):
        result = self.run_cli("setup", "inspect", self.root, "--summary", "种花")
        self.assertIn("docs/replica/interaction-paths.tsv", result["missing"])
        self.assertEqual(list(self.root.iterdir()), [])

    def test_apply_needs_matching_plan(self):
        args = ("setup", "apply", self.root, "--name", "蓝星", "--summary", "种花")
        self.run_cli(*args, "--plan", "bad", code=2)
        plan = self.run_cli("setup", "plan", self.root, "--name", "蓝星", "--summary", "种花")["plan_sha256"]
        created = self.run_cli(*args, "--plan", plan)["created"]
        self.assertIn("GLOSSARY.md", created)
        table = self.root / "docs/replica/interaction-paths.tsv"
        self.assertEqual(self.run_cli("paths", "inspect", table)["issues"], [])
        again = self.run_cli("setup", "plan", self.root, "--name", "蓝星", "--summary", "种花")
        self.assertEqual(again["create"], {})

    def test_summary_required_for_new_glossary(self):
        plan = self.run_cli("setup", "plan", self.root, "--name", "蓝星")
        self.assertEqual(plan["required"], ["--summary"])


if __name__ == "__main__":
    unittest.main()
