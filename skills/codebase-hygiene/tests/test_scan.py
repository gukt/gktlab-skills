"""Read-only CLI regression cases. No project or global Git setup required."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCAN = Path(__file__).resolve().parents[1] / "scripts" / "scan.py"


class ScanTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.docs = self.root / "docs"
        self.docs.mkdir()

    def run_scan(self, *args):
        return subprocess.run(
            [sys.executable, "-B", str(SCAN), str(self.root), *args],
            capture_output=True,
            text=True,
            check=True,
        ).stdout

    def test_refs(self):
        (self.docs / "one.md").write_text("[asset](../assets/a%20b.png)")
        (self.root / "assets").mkdir()
        (self.root / "assets/self.md").write_text("assets/a b.png")
        (self.root / "src.py").write_text(
            '"assets/a b.png"\n"a b.png"\n"assets/a b.png.old"'
        )
        (self.root / ".env").write_text("assets/a b.png")
        self.assertNotIn("references", json.loads(self.run_scan()))
        result = json.loads(
            self.run_scan("--refs", "assets/a b.png", "assets", "unused")
        )
        refs = result["references"]
        self.assertEqual(refs["assets/a b.png"]["lines"], {"path": 3, "name": 1})
        self.assertEqual(refs["assets"]["lines"], {"path": 3})
        self.assertFalse(refs["unused"]["lines"])
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_scan("--refs", "../outside")

    def test_docs(self):
        readme = self.docs / "README.md"
        readme.write_text("""<!-- index:start -->
| 文档 | 范围 | 状态 | 更新 |
| --- | --- | --- | --- |
| [A](a.md) | [See B](b.md) | 草稿 | 2001-01-01 |
| [A](a.md) | 主题 | 调研 | 2001-01-01 |
| [C](c.md) | 主题 | 调研 | 2001-01-01 |
<!-- index:end -->
""")
        text = "# 主题\n状态: 调研\n日期: 2001-01-01\n范围: 主题\n证据: 实测\n"
        for name in ("a.md", "b.md"):
            (self.docs / name).write_text(text)
        before = readme.read_bytes()
        report = json.loads(self.run_scan("--docs", "--stale-days", "30"))
        for item in (
            "index_unlisted",
            "index_duplicate",
            "index_mismatch",
            "index_unseen",
        ):
            self.assertEqual(report["counts"][item], 1)
        self.assertEqual(report["counts"]["age_hint"], 2)
        self.assertIn("[主题](b.md)", self.run_scan("--render-index", "docs"))
        self.assertEqual(before, readme.read_bytes())

    def test_unmarked(self):
        (self.docs / "README.md").write_text("# Manual index")
        (self.docs / "a.md").write_text("Plain text")
        result = json.loads(self.run_scan("--docs"))
        self.assertFalse(result["indexes"])
        self.assertNotIn("metadata_missing", result["counts"])
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_scan("--render-index", "docs")
