import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "skills/replica/scripts"
CLI = SCRIPTS / "replica.py"
sys.path.insert(0, str(SCRIPTS))
import paths

HEADER = "ID\t交互路径\t前置条件\t批次\t采集\t实现\t直达\t精修\t静态线索\t动态证据\t缺口\n"
A = "A\t首页 → 开局\t首次进入\t1\t待采集\t未实现\t否\t待精修\tStart\t—\t—\n"
B = "B\t暂停 → 返回\t开局后\t1\t已采集\t已实现\t不可达（缺入口）\t待精修\t—\tE1\t需补采 录像\n"


class Inspect(unittest.TestCase):
    def test_valid(self):
        info = paths.inspect(HEADER + A + B)
        self.assertEqual(info["issues"], [])
        self.assertEqual(info["progress"]["总数"], 2)
        self.assertEqual(info["supplement"], ["B"])

    def test_reasons_may_follow_state(self):
        self.assertEqual(paths.state("不可达（缺入口）", paths.STATES["直达"]), "不可达")
        self.assertIsNone(paths.state("已通过但没过", paths.STATES["精修"]))
        self.assertIsNone(paths.state("基准验收还没完", paths.STATES["实现"]))

    def test_blank_lines_are_skipped(self):
        self.assertEqual(paths.inspect(HEADER + A + "\n" + B)["issues"], [])

    def test_problems(self):
        bad = {
            "duplicate": HEADER + A + A,
            "state": HEADER + A.replace("待采集", "采完了"),
            "evidence": HEADER + A.replace("待采集", "已采集"),
            "reason": HEADER + A.replace("\t否\t", "\t不可达\t"),
            "skip": HEADER + A.replace("待精修", "已跳过"),
            "na": HEADER + A.replace("待精修", "不适用"),
            "columns": HEADER + "A\t首页\n",
        }
        for name, content in bad.items():
            with self.subTest(name):
                self.assertTrue(paths.inspect(content)["issues"])

    def test_missing_fixed_column(self):
        self.assertTrue(paths.inspect(HEADER.replace("精修\t", "") + A)["issues"])


class Update(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.table = Path(tmp.name) / "interaction-paths.tsv"
        self.table.write_text(HEADER + A + B)

    def run_cli(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, CLI, "paths", "update", self.table, *args],
            text=True,
            check=False,
            capture_output=True,
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return json.loads(result.stderr if code == 2 else result.stdout)

    def test_preview_does_not_write(self):
        before = self.table.read_bytes()
        plan = self.run_cli("--id", "A", "--set", "采集=已采集", "--set", "动态证据=E2")
        self.assertIn("plan_sha256", plan)
        self.assertEqual(before, self.table.read_bytes())

    def test_apply_changes_only_that_row(self):
        args = ("--id", "A", "--set", "采集=已采集", "--set", "动态证据=E2")
        plan = self.run_cli(*args)["plan_sha256"]
        self.assertTrue(self.run_cli(*args, "--apply", plan)["applied"])
        lines = self.table.read_text().splitlines()
        self.assertIn("已采集\t未实现\t否\t待精修\tStart\tE2", lines[1])
        self.assertEqual(lines[2], B.rstrip("\n"))

    def test_stale_plan_rejected(self):
        args = ("--id", "A", "--set", "精修=精修中")
        plan = self.run_cli(*args)["plan_sha256"]
        self.table.write_text(HEADER + A + B + "C\tx\t—\t1\t待采集\t未实现\t否\t待精修\t—\t—\t—\n")
        self.run_cli(*args, "--apply", plan, code=2)

    def test_bad_state_and_unknown_id(self):
        self.run_cli("--id", "A", "--set", "实现=差不多", code=2)
        self.run_cli("--id", "Z", "--set", "实现=已实现", code=2)

    def test_add_and_new_variant_column(self):
        args = ("--id", "C", "--add", "--set", "交互路径=结算")
        self.run_cli(*args, "--apply", self.run_cli(*args)["plan_sha256"])
        self.run_cli("--id", "C", "--set", "微信=已构建", code=2)
        args = ("--id", "C", "--set", "微信=已构建", "--new-column", "微信")
        self.run_cli(*args, "--apply", self.run_cli(*args)["plan_sha256"])
        info = paths.inspect(self.table.read_text())
        self.assertEqual(info["issues"], [])
        self.assertEqual(info["paths"]["C"]["微信"], "已构建")
        self.assertEqual(info["paths"]["A"]["微信"], "—")

    def test_any_writer_may_reset_variant_column(self):
        args = ("--id", "A", "--set", "微信=—", "--new-column", "微信")
        self.run_cli(*args, "--apply", self.run_cli(*args)["plan_sha256"])

    def test_id_is_immutable(self):
        self.run_cli("--id", "A", "--set", "ID=Z", code=2)

    def test_blank_line_does_not_break_update(self):
        self.table.write_text(HEADER + A + "\n" + B)
        args = ("--id", "A", "--set", "精修=精修中")
        self.assertTrue(self.run_cli(*args, "--apply", self.run_cli(*args)["plan_sha256"])["applied"])

    def test_invalid_table_is_not_rewritten(self):
        self.table.write_text(HEADER + A.rstrip("\n") + "\tSECRET\n" + B)
        self.run_cli("--id", "B", "--set", "精修=精修中", code=2)
        self.assertIn("SECRET", self.table.read_text())

    def test_edit_that_breaks_rules_is_refused(self):
        args = ("--id", "A", "--set", "采集=已采集")
        plan = self.run_cli(*args, code=1)
        self.assertTrue(plan["issues"])
        self.run_cli(*args, "--apply", plan["plan_sha256"], code=2)

    def test_duplicate_add_rejected(self):
        self.run_cli("--id", "A", "--add", "--set", "交互路径=x", code=2)


class Template(unittest.TestCase):
    def test_empty_table_has_fixed_columns(self):
        self.assertEqual(paths.write(paths.FIELDS, [], "\n").split("\t")[0], "ID")
        self.assertEqual(paths.inspect(paths.write(paths.FIELDS, [], "\n"))["issues"], [])


if __name__ == "__main__":
    unittest.main()
