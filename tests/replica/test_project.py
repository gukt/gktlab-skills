"""replica init and freeze on a throwaway project."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

CLI = Path(__file__).resolve().parents[2] / "skills/replica/scripts/replica.py"
def replica(*args, code=0):
    result = subprocess.run([sys.executable, CLI, *map(str, args)], capture_output=True, text=True)
    assert result.returncode == code, result.stdout + result.stderr
    return json.loads(result.stdout or result.stderr)


def git(root, *args):
    subprocess.run(["git", "-C", root, *args], check=True, capture_output=True)


class Project(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "200-demo"
        self.root.mkdir()
        git(self.root, "init", "-q")
        git(self.root, "config", "user.email", "t@example.com")
        git(self.root, "config", "user.name", "t")

    def init(self, *extra):
        plan = replica("init", self.root, *extra)
        return replica("init", self.root, *extra, "--apply", plan["plan_sha256"])

    def test_init_is_idempotent(self):
        result = self.init("--genre", "levels", "--engine", "unity")
        self.assertEqual(result["issues"], [])
        self.assertIn("关卡工作台", (self.root / "GLOSSARY.md").read_text())
        self.assertIn("/game/[Ll]ibrary/", (self.root / ".gitignore").read_text())
        self.assertFalse(replica("map", "check", self.root)["issues"])
        again = replica("init", self.root, "--genre", "levels", "--engine", "unity")
        self.assertEqual((again["create"], again["mkdir"], again["gitignore_add"]), ([], [], []))

    def test_init_creates_missing_root_and_keeps_files(self):
        self.root = self.root / "201-new"
        self.root.mkdir()
        (self.root / "README.md").write_text("mine\n")
        self.init()
        self.assertEqual((self.root / "README.md").read_text(), "mine\n")
        self.assertTrue((self.root / "docs/replica/map/pages.tsv").is_file())

    def test_init_leaves_path_table_projects_without_map(self):
        table = self.root / "docs/replica/interaction-paths.tsv"
        table.parent.mkdir(parents=True)
        table.write_text("ID\n")
        self.init()
        self.assertFalse((self.root / "docs/replica/map").exists())

    def test_stale_init_plan_rejected(self):
        plan = replica("init", self.root)["plan_sha256"]
        (self.root / "AGENTS.md").write_text("x\n")
        replica("init", self.root, "--apply", plan, code=2)

    def test_layout_is_a_passing_stub(self):
        self.assertEqual(replica("layout", self.root)["issues"], [])

    def project(self, progress, commit=True):
        """A two-page map: home.main and shop.main, the latter still 待核实."""
        self.init()
        base = self.root / "docs/replica/map"
        with (base / "pages.tsv").open("a") as out:
            out.write("home.main\t首页\t场景\t推测\t1.2\ttrue\t\t\n")
            out.write("shop.main\t商店\t页面\t待核实\t1.2\t\t\t\n")
        with (base / "progress.tsv").open("a") as out:
            out.write(progress)
        with (base / "coverage.tsv").open("a") as out:
            out.write("Assets/Home.prefab\t已归属\thome.main\t\n")
        with (self.root / "docs/replica/mechanics.tsv").open("a") as out:
            out.write("match\t消除\t三个同色消除\tCore.cs\t已对齐\tcode:Core.Match\t\t\n")
        adr = self.root / "docs/replica/scope.md"
        adr.write_text(adr.read_text().replace("范围确认：", "范围确认：2026-01-01"))
        if commit:
            git(self.root, "add", "-A")
            git(self.root, "commit", "-qm", "init")

    DONE = "home.main\t是\t是\t是\t\tstatic:x\t\t\n"

    def freeze(self, *extra, code=0):
        return replica("freeze", self.root, "--slice", "a", *extra, code=code)

    def test_freeze(self):
        self.project(self.DONE)
        self.assertIn("整体冻结前", str(self.freeze("--pending", "x", code=1)["issues"]))
        self.assertIn("--pending", str(self.freeze("--pages", "shop", code=1)["issues"]))
        part = self.freeze("--pages", "home", "--pending", "开服后复查")
        self.assertEqual((part["pages"], part["unverified"]), (1, []))
        done = self.freeze("--pages", "home", "--pending", "开服后复查", "--apply", part["plan_sha256"])
        self.assertTrue(done["applied"])
        status = subprocess.run(["git", "-C", self.root, "status", "--porcelain"], capture_output=True, text=True)
        self.assertEqual(status.stdout, "")
        self.assertIn("already exists", str(self.freeze("--pages", "home", code=1)["issues"]))

    def test_freeze_refuses_unfinished_and_dirty(self):
        self.project("home.main\t是\t\t\t\t\t\t\n")
        (self.root / "game/new.cs").write_text("x\n")
        issues = str(self.freeze("--pages", "home,nope", "--tag", "bad tag..", code=1)["issues"])
        for word in ("缺 对、像", "nope: no such page", "including untracked files", "not a valid Git tag"):
            self.assertIn(word, issues)

    def test_freeze_checks_ignores_and_evidence(self):
        self.project("home.main\t是\t是\t是\t\tx\t\t\nshop.main\t\t\t\t不做\t\t\t\n")
        issues = str(self.freeze(code=1)["issues"])
        for word in ("evidence 'x' 找不到", "shop.main: 被忽略"):
            self.assertIn(word, issues)
        adr = self.root / "docs/replica/scope.md"
        adr.write_text(adr.read_text().replace("|---|---|---|\n", "|---|---|---|\n| shop | 隐藏 | 2026-01-01 |\n", 1))
        self.assertNotIn("被忽略", str(self.freeze(code=1)["issues"]))

    def test_freeze_needs_aligned_mechanics(self):
        self.project(self.DONE)
        table = self.root / "docs/replica/mechanics.tsv"
        with table.open("a") as out:
            out.write("booster\t道具\t打乱\tB.cs\t静态发现\t\t\t\n")
        self.assertIn("1 条机制没对齐", str(self.freeze("--pending", "x", code=1)["issues"]))
        text = subprocess.run([sys.executable, CLI, "map", "status", self.root], capture_output=True, text=True).stdout
        self.assertIn("**现在：重建 · 机制**", text)
        table.write_text(table.read_text().splitlines()[0] + "\n")
        self.assertIn("无独立机制", str(self.freeze("--pending", "x", code=1)["issues"]))

    def verified(self):
        """Settle the 待核实 page so a whole freeze is possible."""
        pages = self.root / "docs/replica/map/pages.tsv"
        pages.write_text(pages.read_text().replace("待核实", "推测"))
        with (self.root / "docs/replica/map/progress.tsv").open("a") as out:
            out.write("shop.main\t是\t是\t是\t\tcode:Shop\t\t\n")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "verified")

    def test_freeze_evidence_must_exist_and_be_in_git(self):
        self.project("home.main\t是\t是\t是\t\tcapture:shot.png\t\t\n")
        self.verified()
        self.assertIn("找不到", str(self.freeze(code=1)["issues"]))
        with (self.root / ".gitignore").open("a") as out:
            out.write("shot.png\n")
        git(self.root, "commit", "-qam", "ignore")
        (self.root / "shot.png").write_text("x")
        self.assertIn("没进 Git", str(self.freeze(code=1)["issues"]))
        git(self.root, "add", "-f", "shot.png")
        git(self.root, "commit", "-qm", "shot")
        self.assertEqual(self.freeze()["issues"], [])

    def test_partial_freeze_and_status_report_open_mechanics(self):
        self.project(self.DONE)
        table = self.root / "docs/replica/mechanics.tsv"
        with table.open("a") as out:
            out.write("shop.refund\t退款\t只退一次\tS.cs\t静态发现\t\t\t\n")
        self.assertIn("什么时候补", str(self.freeze("--pages", "home", code=1)["issues"]))
        table.write_text(table.read_text().replace("静态发现\t\t\t", "静态发现\t\t不做\t"))
        adr = self.root / "docs/replica/scope.md"
        adr.write_text(adr.read_text().replace("|---|---|---|\n", "|---|---|---|\n| shop | 隐藏 | 2026-01-01 |\n", 1))
        self.assertIn("机制 shop.refund: 被忽略", str(self.freeze(code=1)["issues"]))

    def test_variant_needs_a_finished_page(self):
        self.project(self.DONE)
        args = ("variants", "set", self.root, "--page", "shop.main", "--variant", "iaa-web", "--status", "已构建")
        self.assertIn("不能记", str(replica(*args, code=1)["issues"]))

    def test_status_names_the_next_step_without_a_map(self):
        out = subprocess.run([sys.executable, CLI, "map", "status", self.root], capture_output=True, text=True).stdout
        self.assertIn("replica init", out)

    def test_freeze_reads_legacy_scope_adr(self):
        self.project(self.DONE)
        (self.root / "docs/replica/scope.md").rename(self.root / "docs/adr/0016-scope.md")
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "legacy")
        plan = self.freeze("--pages", "home")
        self.assertTrue(plan["scope_file"].endswith("0016-scope.md"))

    def test_only_comparison_reports_are_tracked_under_artifacts(self):
        self.project(self.DONE)
        ignored = lambda p: subprocess.run(["git", "-C", str(self.root), "check-ignore", "-q", p]).returncode == 0
        self.assertFalse(ignored("artifacts/comparison/b1/report.md"))
        self.assertTrue(ignored("artifacts/comparison/b1/shot.png"))
        self.assertTrue(ignored("artifacts/builds/web/index.html"))
        self.assertFalse(ignored("levels/solved/1.json"))
        self.assertFalse(ignored("art/default/approved/a.png"))
        self.assertTrue(ignored("art/default/gen/a.png"))

    def test_status_says_where_we_are(self):
        self.project(self.DONE)
        text = subprocess.run([sys.executable, CLI, "map", "status", self.root], capture_output=True, text=True).stdout
        self.assertIn("**现在：重建 · 待核实**", text)
        self.verified()
        text = subprocess.run([sys.executable, CLI, "map", "status", self.root], capture_output=True, text=True).stdout
        self.assertIn("**现在：冻结**", text)

    def test_engine_detection(self):
        game = self.root / "game"
        (game / "assets").mkdir(parents=True)
        (game / "package.json").write_text('{"creator": {"version": "3.8.0"}}')
        self.assertEqual(replica("init", self.root)["engine"], "cocos")
        (game / "assets").rmdir()
        self.assertEqual(replica("init", self.root)["engine"], "web")

    def test_plan_is_bound_to_its_root(self):
        other = self.root.parent / "elsewhere" / self.root.name
        other.mkdir(parents=True)
        plan = replica("init", self.root)["plan_sha256"]
        replica("init", other, "--apply", plan, code=2)


if __name__ == "__main__":
    unittest.main()
