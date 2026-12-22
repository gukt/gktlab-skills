import atexit
import shutil
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_map  # noqa: E402

PAGES_HOME = """
schema: replica.pages/1
system: home
items:
  - id: home.main
    name: 首页
    kind: 页面
    root: true
    source: [Assets/UI/Home.prefab]
    confidence: 已证实
    surveyed: "1.1.63"
"""
PAGES_SHOP = """
schema: replica.pages/1
system: shop
items:
  - id: shop.main
    name: 商店
    kind: 页面
    deps: [shop.coin-bar]
    source: [Assets/UI/Shop.prefab]
    confidence: 推测
    surveyed: "1.1.63"
  - id: shop.coin-bar
    name: 金币栏
    kind: 公共组件
    confidence: 待核实
    surveyed: "1.1.63"
"""
LINKS_SHOP = """
schema: replica.links/1
system: shop
items:
  - id: shop.open-from-home
    from: home.main
    to: shop.main
    trigger: 点击
    control: shop-button
    when: cond.shop.open
    confidence: 已证实
    evidence: [static:HomeView.OnShop]
"""
CONDITIONS = """
schema: replica.conditions/1
items:
  - id: cond.shop.open
    name: 商店可进入
    kind: 等级
    when:
      all:
        - { field: player.level, op: ">=", value: 3 }
        - not: { field: remote.shop_disabled, op: "==", value: true }
    confidence: 推测
"""


class Project:
    def __init__(self, files):
        root = tempfile.mkdtemp()
        atexit.register(shutil.rmtree, root, ignore_errors=True)
        self.base = Path(root) / "docs/replica/map"
        for name, text in files.items():
            path = self.base / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(textwrap.dedent(text).lstrip(), encoding="utf-8")

    def report(self, **kw):
        return check_map.report(self.base, **kw)


GOOD = {"pages/home.yml": PAGES_HOME, "pages/shop.yml": PAGES_SHOP, "links/shop.yml": LINKS_SHOP,
        "conditions.yml": CONDITIONS}


class CheckMap(unittest.TestCase):
    def issues(self, files, **kw):
        return "\n".join(Project(files).report(**kw)["issues"])

    def test_good_map_has_no_issues_and_reports_counts(self):
        result = Project(GOOD).report()
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["counts"]["pages"], 3)
        self.assertEqual(result["gaps"]["orphan_pages"], [])
        self.assertEqual(result["systems"]["shop"]["页面"], 2)

    def test_unknown_key_is_rejected(self):
        files = {**GOOD, "pages/home.yml": PAGES_HOME.replace("root: true", "root: true\n    priority: 1")}
        self.assertIn("不允许的键 'priority'", self.issues(files))

    def test_enum_and_number_version_are_rejected(self):
        files = {**GOOD, "pages/home.yml": PAGES_HOME.replace("页面", "页面X").replace('"1.1.63"', "1.2")}
        text = self.issues(files)
        self.assertIn("不在允许值", text)
        self.assertIn("请加引号", text)

    def test_duplicate_keys_and_aliases(self):
        self.assertIn("重复的键", self.issues({**GOOD, "pages/home.yml": PAGES_HOME + "    name: 另一个\n"}))
        self.assertIn("别名", self.issues({**GOOD, "pages/home.yml": PAGES_HOME.replace(
            "source: [Assets/UI/Home.prefab]", "source: &a [x]\n    note: *a")}))

    def test_project_schema_and_stray_files_are_rejected(self):
        text = self.issues({**GOOD, "pages/pages.schema.json": "{}", "notes.md": "x", "pages/a.yaml": ""})
        self.assertIn("不得放 schema", text)
        self.assertIn("notes.md", text)
        self.assertIn("只允许 <系统>.yml", text)

    def test_ext_is_free(self):
        self.assertEqual(Project({**GOOD, "ext/anything.yml": "a: 1"}).report()["issues"], [])

    def test_system_and_id_prefix_must_match_file(self):
        self.assertIn("必须与文件名", self.issues({**GOOD, "pages/shop.yml": PAGES_SHOP.replace("system: shop", "system: store")}))
        self.assertIn("必须以 shop. 开头", self.issues({**GOOD, "links/shop.yml": LINKS_SHOP.replace(
            "id: shop.open-from-home", "id: home.open-shop")}))

    def test_references_and_cycles(self):
        text = self.issues({**GOOD, "links/shop.yml": LINKS_SHOP.replace("to: shop.main", "to: shop.nope")
                            .replace("cond.shop.open", "cond.shop.missing")})
        self.assertIn("未定义的页面 shop.nope", text)
        self.assertIn("未定义的条件", text)
        cyc = PAGES_SHOP.replace("deps: [shop.coin-bar]", "deps: [shop.coin-bar]").replace(
            "    name: 金币栏\n", "    name: 金币栏\n    deps: [shop.main]\n")
        self.assertIn("deps 有环", self.issues({**GOOD, "pages/shop.yml": cyc}))

    def test_confirmed_needs_evidence(self):
        text = self.issues({**GOOD, "links/shop.yml": LINKS_SHOP.replace("    evidence: [static:HomeView.OnShop]\n", "")})
        self.assertIn("已证实但没有 evidence", text)

    def test_condition_expression_rules(self):
        bad = CONDITIONS.replace('op: ">=", value: 3', 'op: ">=", value: [1]')
        self.assertIn("标量 value", self.issues({**GOOD, "conditions.yml": bad}))
        bad = CONDITIONS.replace("player.level", "wallet.level")
        self.assertIn("不符合格式", self.issues({**GOOD, "conditions.yml": bad}))
        bad = CONDITIONS.replace("all:", "all: []\n      any:")
        self.assertTrue(self.issues({**GOOD, "conditions.yml": bad}))
        ok = CONDITIONS.replace('{ field: player.level, op: ">=", value: 3 }', "{ unknown: 远程配置未查明 }")
        result = Project({**GOOD, "conditions.yml": ok}).report()
        self.assertEqual(result["issues"], [])
        self.assertEqual(result["gaps"]["unknown_conditions"], ["cond.shop.open"])

    def test_gaps_and_strict(self):
        files = {**GOOD, "links/shop.yml": "schema: replica.links/1\nsystem: shop\nitems: []\n"}
        result = Project(files).report()
        self.assertEqual(result["gaps"]["orphan_pages"], ["shop.main"])
        self.assertEqual(result["issues"], [])
        self.assertIn("strict: orphan_pages", "\n".join(Project(files).report(strict=True)["issues"]))

    def test_progress_and_coverage(self):
        progress = """
        schema: replica.progress/1
        system: shop
        items:
          - { page: shop.main, capture: 已采集, impl: 已实现, direct: 不可达, polish: 待精修 }
        """
        text = self.issues({**GOOD, "progress/shop.yml": progress})
        self.assertIn("不可达 必须写 reason", text)
        self.assertIn("已采集必须有 evidence", text)
        coverage = """
        schema: replica.coverage/1
        items:
          - { source: Assets/UI/Home.prefab, status: 已归属, page: home.main }
          - { source: Assets/UI/Shop.prefab, status: 待判 }
        """
        project = Project({**GOOD, "coverage.yml": coverage})
        result = check_map.report(project.base, resources=["Assets/UI/Home.prefab", "Assets/UI/Shop.prefab", "Assets/UI/Lost.prefab"])
        self.assertEqual(result["gaps"]["coverage_pending"], ["Assets/UI/Shop.prefab"])
        self.assertEqual(result["gaps"]["resources_unmapped"], ["Assets/UI/Lost.prefab"])


class StatusAndPaths(unittest.TestCase):
    def test_status_renders_graphs_and_next_tasks(self):
        import map_view
        project = Project(GOOD)
        model, issues = map_view.load(project.base)
        self.assertEqual(issues, [])
        text = map_view.render(model, check_map.report(project.base))
        self.assertIn("flowchart LR", text)
        self.assertIn("-->|\"点击 · 商店可进入\"|", text)
        self.assertIn("下一批可开工", text)
        queue = map_view.next_tasks(model)
        self.assertEqual(queue["home"][0][0], "home.main")
        self.assertEqual(queue["shop"][0][0], "shop.coin-bar")

    def test_path_table_columns_are_fixed(self):
        import paths
        header = "\t".join(paths.FIELDS)
        row = "\t".join(["A01", "首页 → 开局", "流程", "—", "—", "—", "必做", "1", "待采集", "未实现", "否", "待精修", "—", "—"])
        self.assertEqual(paths.inspect(f"{header}\n{row}\n")["issues"], [])
        wide = paths.inspect(f"{header}\t新列\n{row}\tx\n")
        self.assertIn("columns are fixed", wide["issues"][0])
        self.assertIn("migrate", wide["issues"][0])

    def test_migrate_moves_extra_columns(self):
        import argparse
        import paths
        root = Path(tempfile.mkdtemp())
        atexit.register(shutil.rmtree, root, ignore_errors=True)
        legacy = ["ID", "交互路径", "前置条件", "批次", "采集", "实现", "直达", "精修", "静态线索", "动态证据", "缺口",
                  "范围", "微信开发版", "基线范围", "未知项", "本地验证"]
        a = ["A01", "首页 → 开局", "新档", "A", "待采集", "已实现", "否", "待精修", "—", "—", "待重采", "原表", "已构建", "必做", "教学遮挡", "未测"]
        b = ["A02", "合并项", "—", "A", "待采集", "未实现", "否", "待精修", "—", "—", "待重采", "归并 C10", "—", "待核实", "—", "未测"]
        table = root / "interaction-paths.tsv"
        table.write_text("\n".join("\t".join(r) for r in (legacy, a, b)) + "\n", encoding="utf-8")
        args = argparse.Namespace(table=table, variant=["微信开发版=iaa-wechat"], apply=None)
        preview = paths.migrate(args)
        self.assertEqual(preview["issues"], [])
        self.assertIn("本地验证", preview["dropped_constant_columns"])
        args.apply = preview["plan_sha256"]
        paths.migrate(args)
        report = paths.inspect(table.read_text(encoding="utf-8"))
        self.assertEqual(report["issues"], [])
        self.assertEqual(report["paths"]["A02"]["范围"], "排除（归并 C10）")
        self.assertEqual(report["paths"]["A01"]["范围"], "必做")
        self.assertIn("教学遮挡", (root / "ext/paths-legacy.tsv").read_text(encoding="utf-8"))
        self.assertIn("A01\tiaa-wechat\t已构建", (root / "variants.tsv").read_text(encoding="utf-8"))

    def test_variants_rules(self):
        import variants
        header = "\t".join(variants.FIELDS)
        self.assertEqual(variants.inspect(f"{header}\nA01\tiaa-wechat\t已构建\t—\t—\n")["issues"], [])
        bad = variants.inspect(f"{header}\nA01\twechat\t真机已验证\t—\t—\n", {"A01"})["issues"]
        self.assertEqual(len(bad), 2)


if __name__ == "__main__":
    unittest.main()
