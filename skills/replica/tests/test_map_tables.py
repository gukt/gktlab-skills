import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_map
import migrate_map
import map_tables
from test_check_map import GOOD, Project


class TableTests(unittest.TestCase):
    def setUp(self):
        self.project = Project(GOOD)
        self.base = self.project.base

    def migrate(self):
        migrate_map.migrate(self.base, True)

    def test_roundtrip(self):
        self.assertFalse(migrate_map.migrate(self.base)["applied"])
        self.assertTrue((self.base / "pages").exists())
        original = migrate_map.logical(migrate_map.records(self.base))
        before = self.project.report(strict=True)
        self.migrate()
        self.assertEqual(original, migrate_map.logical(migrate_map.records(self.base)))
        self.assertEqual(before, self.project.report(strict=True))
        self.assertEqual({p.name for p in self.base.iterdir()}, map_tables.FILES | {"conditions.yml"})
        with self.assertRaises(ValueError):
            self.migrate()

    def test_progress_and_shared_sources(self):
        p = self.base / "progress/shop.yml"
        p.parent.mkdir()
        p.write_text("""schema: replica.progress/1
system: shop
items:
  - page: shop.main
    capture: 已采集
    impl: 已实现
    direct: 是
    polish: 待精修
    evidence: ['capture:a;b', 'capture:c']
""")
        self.migrate()
        with (self.base / "page-sources.tsv").open("a") as f:
            f.write("shop.main\tAssets/UI/Home.prefab\n")
        self.assertFalse(self.project.report()["issues"])
        records = migrate_map.records(self.base)
        self.assertEqual(records["progress"][0][2]["evidence"], ["capture:a;b", "capture:c"])
        self.assertEqual(len(records["pages"][1][2]["source"]), 2)

    def test_invalid_sources(self):
        self.migrate()
        p = self.base / "page-sources.tsv"
        text = p.read_text()
        for row in ["unknown.main\tX", "home.main\tAssets/UI/Home.prefab", "shop.main\t"]:
            p.write_text(text + row + "\n")
            self.assertTrue(self.project.report()["issues"])

    def test_bad_header_columns_root_and_missing_table(self):
        self.migrate()
        p = self.base / "pages.tsv"
        original = p.read_text()
        for text in (original.replace("name","extra",1), original.replace("true","yes"),
                     original.rstrip()+"\n", original.replace("页面","页面X")):
            p.write_text(text)
            self.assertTrue(self.project.report()["issues"])
        p.write_text(original)
        (self.base / "progress.tsv").unlink()
        self.assertTrue(self.project.report()["issues"])

    def test_no_mixing(self):
        (self.base / "pages.tsv").write_text("id\n")
        with self.assertRaises(ValueError):
            self.migrate()
        self.assertTrue((self.base / "pages/shop.yml").exists())
