import atexit
import shutil
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/replica/scripts"))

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
          - { page: shop.main, logic: 是 }
          - { page: shop.coin-bar, works: 是, visual: 是 }
        """
        text = self.issues({**GOOD, "progress/shop.yml": progress})
        self.assertIn("works 也必须为 是", text)
        self.assertIn("logic 为 是 必须有 evidence", text)
        self.assertIn("visual 为 是 必须有 evidence", text)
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


class StatusAndVariants(unittest.TestCase):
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

    def test_status_counts_leave_out_ignored_pages(self):
        import map_view
        progress = """
        schema: replica.progress/1
        system: shop
        items:
          - { page: shop.main, works: 是 }
          - { page: shop.coin-bar, ignore: 用户决定 }
        """
        project = Project({**GOOD, "progress/shop.yml": progress})
        model, issues = map_view.load(project.base)
        self.assertEqual(issues, [])
        self.assertIn("| shop | 1/1 | 0/1 | 0/1 | 1 | 0 |", map_view.render(model, check_map.report(project.base)))

    def test_variants_rules(self):
        import variants
        header = "\t".join(variants.FIELDS)
        self.assertEqual(variants.inspect(f"{header}\nA01\tiaa-wechat\t已构建\t—\t—\n")["issues"], [])
        bad = variants.inspect(f"{header}\nA01\twechat\t真机已验证\t—\t—\n", {"A01"})["issues"]
        self.assertEqual(len(bad), 2)


if __name__ == "__main__":
    unittest.main()
