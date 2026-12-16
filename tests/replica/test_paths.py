import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/replica/main/scripts"))
from interaction_paths import freeze, inspect_table

HEADER = """| ID | 交互路径 | 前置条件 | 采集 | 实现 | 可一键到达 | 精修 | 证据 | 批次 |
|---|---|---|---|---|---|---|---|---|
"""
A = r"| A | a \| b | - | 已采集 | 基准验收 | 是 | 已通过 R1 | E1 | 1 |"
B = "| B | b | - | 待采集 | 基准验收 | 是 | 已跳过 ADR2 | — | 1 |"
OLD = """| ID | 交互路径 | 状态 | 精修 | 证据与缺口 | 微信 |
|---|---|---|---|---|---|
| A | a | 基准验收 | 已精修 | E1 | 已回归 |
| B | b | 已实现 | 不做 | 图片 | 未验 |"""


def scope(table):
    return {
        "table_sha256": table["table_sha256"],
        "adr": "ADR1",
        "scope_complete": True,
        "mechanics": True,
        "levels_playable": True,
        "level_counts": True,
        "console": True,
        "paths": {"A": {"report": "R1", "capture_required": True, "capture_verified": "E1"}},
    }


class Paths(unittest.TestCase):
    def test_sample_scope(self):
        table = inspect_table(HEADER + A + "\n" + B)
        plan = scope(table)
        self.assertTrue(freeze(table, plan)["eligible"])
        plan["paths"]["B"] = {"skip_decision": "ADR2", "capture_required": True}
        result = freeze(table, plan)
        self.assertFalse(result["eligible"])
        self.assertIn("B", result["ready"])
        plan["paths"]["B"]["capture_required"] = False
        self.assertTrue(freeze(table, plan)["eligible"])

    def test_incomplete_scope(self):
        table = inspect_table(HEADER + A)
        for bad in (
            {"adr": "待定"},
            {"scope_complete": False},
            {"paths": {}},
            {"paths": {"C": {}}},
            {"mechanics": False},
            {"console": "false"},
            {"level_counts": False},
            {"levels_playable": False},
            {"table_sha256": "stale"},
        ):
            with self.subTest(bad=bad):
                self.assertFalse(freeze(table, dict(scope(table), **bad))["eligible"])

    def test_wrong_basis(self):
        for state in ("已跳过 ADR2", "不适用 无画面", "精修中", "待精修", "已通过"):
            table = inspect_table(HEADER + A.replace("已通过 R1", state))
            self.assertFalse(freeze(table, scope(table))["eligible"])

    def test_supplement_keeps_progress(self):
        table = inspect_table(HEADER + A.replace("基准验收", "基准验收（需补采 录像）"))
        self.assertEqual(table["paths"]["A"]["implementation"], "基准验收")
        self.assertTrue(table["paths"]["A"]["supplement"])
        self.assertFalse(freeze(table, scope(table))["eligible"])

    def test_legacy_needs_explicit_evidence(self):
        table = inspect_table(OLD)
        self.assertEqual(table["paths"]["A"]["capture"], "待采集")
        self.assertEqual(table["paths"]["B"]["implementation"], "已实现")
        self.assertFalse(freeze(table, scope(table))["eligible"])
        plan = scope(table)
        plan["paths"]["A"]["console_verified"] = "run1"
        self.assertTrue(freeze(table, plan)["eligible"])
        del plan["paths"]["A"]["report"]
        self.assertFalse(freeze(table, plan)["eligible"])

    def test_bad_tables(self):
        for s in (
            "",
            HEADER + A + "\n" + A,
            HEADER + A.replace("已采集", "完成"),
            HEADER + A.replace("基准验收", "基准验收失败"),
            HEADER + A.replace("| E1 |", "|"),
            HEADER + A.replace("E1", "—"),
        ):
            with self.subTest(s=s):
                self.assertTrue(inspect_table(s)["issues"])

    def test_empty_and_fenced(self):
        table = inspect_table("```md\n" + HEADER + A + "\n```\n" + HEADER)
        self.assertEqual(table["paths"], {})
        self.assertFalse(freeze(table, scope(table))["eligible"])

    def test_unrelated_paths_and_nonrequired_supplement(self):
        table = inspect_table(
            HEADER + A.replace("基准验收", "基准验收（需补采 音频）") + "\n" + B.replace("待采集", "未知")
        )
        plan = scope(table)
        plan["paths"]["A"]["optional_gap_basis"] = "ADR1 only requires screenshot"
        self.assertTrue(freeze(table, plan)["eligible"])

    def test_no_levels_and_no_visual(self):
        table = inspect_table(HEADER + A.replace("已通过 R1", "不适用 无画面"))
        plan = scope(table)
        del plan["levels_playable"], plan["level_counts"], plan["paths"]["A"]["report"]
        plan["paths"]["A"]["no_visual_reason"] = "无画面"
        self.assertFalse(freeze(table, plan)["eligible"])
        plan["no_levels_reason"] = "ADR1 sandbox"
        self.assertTrue(freeze(table, plan)["eligible"])

    def test_variant_pair_and_missing_reason(self):
        for bad in [A.replace("是", "不可达"), A.replace("是", "不可达（）")]:
            self.assertTrue(inspect_table(HEADER + bad)["issues"])
        s = HEADER.replace("批次 |", "批次 | Web·平台 |").replace("---|\n", "---|---|\n") + A + " — |"
        self.assertTrue(inspect_table(s)["issues"])
        s = s.replace("Web·平台 |", "Web·平台 | Web·回归 |").replace("---|\n", "---|---|\n") + " 未验 |"
        self.assertFalse(inspect_table(s)["issues"])
        broken = inspect_table(s.replace("未验", "未登记"))
        self.assertTrue(broken["issues"])
        self.assertTrue(freeze(broken, scope(broken))["eligible"])

    def test_exact_evidence_and_polish_references(self):
        for changed in (A.replace("R1", "R10"), A.replace("R1", "AR1"), A.replace("E1", "E10")):
            with self.subTest(changed=changed):
                table = inspect_table(HEADER + changed)
                self.assertFalse(freeze(table, scope(table))["eligible"])
        table = inspect_table(HEADER + A.replace("R1", "[R1](report.md)").replace("E1", "E0、E1"))
        self.assertTrue(freeze(table, scope(table))["eligible"])

    def test_legacy_combined_status_and_skip(self):
        old = "| ID | 交互路径 | 状态 | 证据与缺口 |\n|---|---|---|---|\n| A | a | 基准验收、 不做 | E1 |"
        table = inspect_table(old)
        plan = scope(table)
        facts = plan["paths"]["A"]
        facts["console_verified"] = "run"
        self.assertFalse(freeze(table, plan)["eligible"])
        facts["skip_decision"] = "ADR2"
        self.assertTrue(freeze(table, plan)["eligible"])

    def test_conflicting_approvals(self):
        for field, value in [
            ("基准验收", "基准验收（已撤销）"),
            ("基准验收", "基准验收（有争议）"),
            ("已通过 R1", "已通过 R1（已作废）"),
            ("已通过 R1", "已通过 R1；已跳过 ADR2"),
            ("已采集", "已采集（待采集）"),
        ]:
            table = inspect_table(HEADER + A.replace(field, value))
            self.assertFalse(freeze(table, scope(table))["eligible"], value)
        old = inspect_table(OLD.replace("基准验收", "基准验收、已撤销"))
        self.assertEqual(old["paths"]["A"]["implementation"], "未实现")
        table = inspect_table(HEADER + A.replace(" 是 ", " 不可达（是系统弹窗） "))
        plan = scope(table)
        plan["paths"]["A"]["console_verified"] = "run"
        self.assertTrue(freeze(table, plan)["eligible"])

    def test_scope_exclusions(self):
        table = inspect_table(HEADER + A + "\n" + B)
        plan = scope(table)
        self.assertEqual(freeze(table, plan)["outside_scope"], ["B"])
        plan["excluded"] = {}
        self.assertFalse(freeze(table, plan)["eligible"])
        plan["excluded"] = {"B":"ADR1 仅验样本 A"}
        self.assertTrue(freeze(table, plan)["eligible"])
        plan["excluded"]["B"] = "待查"
        self.assertFalse(freeze(table, plan)["eligible"])

    def test_review_evidence_set(self):
        table = inspect_table(HEADER + A)
        for ids in ([], ["E10"], None, [""]):
            self.assertFalse(freeze(table, scope(table) | {"evidence_ids": ids})["eligible"])
        self.assertTrue(freeze(table, scope(table) | {"evidence_ids": ["E1"]})["eligible"])
