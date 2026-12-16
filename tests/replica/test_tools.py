import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

CHECK = Path(__file__).resolve().parents[2] / "skills/replica/main/scripts/check_tools.py"


class ToolInventory(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.group = self.root / "tools/review"
        self.group.mkdir(parents=True)
        (self.group.parent / "README.md").write_text(
            "| 工具组 | 用途 | 状态 | 退出条件 |\n"
            "|---|---|---|---|\n"
            "| [review](review/README.md) | 报告 | 在用 | 替代核验 |\n"
        )
        self.doc = self.group / "README.md"
        self.doc.write_text(
            "| 工具 | 状态 | 用途 | 命令 | 输入 | 输出 | 使用者 | 退出条件 |\n"
            "|---|---|---|---|---|---|---|---|\n"
            "| [a.py](a.py) | 待退役 | 解析 | b.py | 数据 | 明细 | 报告 | 新入口验证 |\n"
            "| [b.py](b.py) | 按需 | 报告 | python3 tools/review/b.py | 明细 | 报告 | 人 | 归档 |\n"
        )
        (self.group / "a.py").write_text("raise RuntimeError('must not execute')")
        (self.group / "b.py").write_text("from a import parse\n")

    def run_check(self, code=0):
        result = subprocess.run(
            [sys.executable, "-B", CHECK, self.root],
            check=False,
            cwd=self.root,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return json.loads(result.stdout)

    def test_dependencies_and_review(self):
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        data = self.run_check()
        self.assertEqual(
            data["review"],
            [{"tool": "tools/review/a.py", "reason": "新入口验证", "references": ["tools/review/b.py"]}],
        )
        self.assertEqual(data["tools"]["tools/review/b.py"]["dependencies"], ["tools/review/a.py"])
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def test_missing_and_unregistered(self):
        (self.group / "b.py").rename(self.group / "extra.py")
        (self.group.parent / "package.json").write_text('{"scripts":{"x":"node review/missing.mjs"}}')
        ignored = self.group / "node_modules"
        ignored.mkdir()
        (ignored / "dependency.js").touch()
        issues = " ".join(self.run_check(1)["issues"])
        for name in ["b.py", "extra.py", "missing.mjs"]:
            self.assertIn(name, issues)
        self.assertNotIn("dependency.js", issues)

    def test_state_and_duplicate(self):
        self.doc.write_text(
            self.doc.read_text().replace("待退役", "不明")
            + "| [b.py](b.py) | 在用 | 报告 | b | x | y | z | 替换 |\n"
        )
        issues = " ".join(self.run_check(1)["issues"])
        self.assertIn("状态", issues)
        self.assertIn("重复", issues)

    def test_package_and_prototype(self):
        (self.group / "b.py").write_text("directory = 'prototypes/trial/data'\n")
        (self.group.parent / "package.json").write_text('{"scripts":{"x":"python3 review/b.py"}}')
        data = self.run_check(1)
        self.assertIn("prototypes/trial", data["issues"][0])
        (self.root / "prototypes/trial").mkdir(parents=True)
        self.assertIn("tools/package.json", self.run_check()["tools"]["tools/review/b.py"]["references"])

    def test_stale_command(self):
        self.doc.write_text(
            self.doc.read_text().replace("python3 tools/review/b.py", "python3 tools/old.py")
        )
        self.assertIn("tools/old.py", self.run_check(1)["issues"][0])
