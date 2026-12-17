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

    def test_skill_directory_reference_is_an_issue(self):
        (self.group / "b.py").write_text("from a import parse\nP = '~/.agents/skills/x/run.py'\n")
        data = self.run_check(1)
        self.assertTrue(any("引用技能目录" in issue for issue in data["issues"]))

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


class TsvToolInventory(ToolInventory):
    def setUp(self):
        super().setUp()
        self.guide = self.doc
        self.legacy = self.guide.read_text()
        self.guide.write_text("[工具登记表](tools.tsv)\n")
        self.doc = self.group / "tools.tsv"
        self.doc.write_text(
            "工具\t状态\t用途\t命令\t输入\t输出\t使用者\t退出条件\n"
            "a.py\t待退役\t解析\tb.py\t数据\t明细\t报告\t新入口验证\n"
            "b.py\t按需\t报告\tpython3 tools/review/b.py\t明细\t报告\t人\t归档\n"
        )

    def test_state_and_duplicate(self):
        content = self.doc.read_text()
        self.doc.write_text(content.replace("待退役", "不明") + content.splitlines(True)[2])
        issues = " ".join(self.run_check(1)["issues"])
        self.assertIn("状态", issues)
        self.assertIn("重复", issues)

    def test_conflicting_inventories_and_missing_link(self):
        self.guide.write_text(self.legacy)
        issues = " ".join(self.run_check(1)["issues"])
        self.assertIn("同时存在", issues)
        self.assertIn("缺少 tools.tsv 链接", issues)

    def test_missing_table_and_invalid_rows(self):
        source = self.doc.read_text()
        self.doc.unlink()
        self.assertIn("缺少登记文件", self.run_check(1)["issues"][0])
        for old, new, message in [
            ("工具", "脚本", "表头"),
            ("a.py", "../a.py", "相对路径"),
            ("解析", " ", "字段"),
            ("解析", "解\t析", "字段"),
        ]:
            with self.subTest(message=message):
                self.doc.write_text(source.replace(old, new))
                self.assertIn(message, self.run_check(1)["issues"][0])

    def test_category_keeps_retirement_reason(self):
        lines = self.doc.read_text().splitlines()
        self.doc.write_text("\n".join(
            row + ("\t分类" if i == 0 else "\t导出") for i, row in enumerate(lines)
        ))
        self.assertEqual(self.run_check()["review"][0]["reason"], "新入口验证")

    def test_root_inventory_only_covers_direct_children(self):
        root = self.group.parent
        guide = root / "README.md"
        guide.write_text(guide.read_text() + "\n[直属工具](tools.tsv)\n")
        (root / "paths.py").touch()
        table = root / "tools.tsv"
        table.write_text(self.doc.read_text().splitlines()[0] +
                         "\npaths.py\t按需\t路径\t导入\t目录\t路径\t工具\t迁移\n")
        self.assertIn("tools/paths.py", self.run_check()["tools"])
        table.write_text(table.read_text().replace("paths.py", "review/a.py"))
        self.assertIn("直属工具", " ".join(self.run_check(1)["issues"]))

    def test_central_inventory(self):
        root = self.group.parent
        guide = root / "README.md"
        guide.write_text(guide.read_text() + "\n[总表](tools.tsv)\n")
        self.guide.write_text("[总表](../tools.tsv)\n")
        rows = self.doc.read_text().splitlines()
        table = root / "tools.tsv"
        table.write_text(rows[0] + "\n" + "".join("review/" + row + "\n" for row in rows[1:]))
        self.assertIn("同时使用", " ".join(self.run_check(1)["issues"]))
        self.doc.unlink()
        self.assertEqual(len(self.run_check()["tools"]), 2)
        table.unlink()
        self.assertIn("缺少登记文件", " ".join(self.run_check(1)["issues"]))
