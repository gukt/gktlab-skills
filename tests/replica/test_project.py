"""replica init, layout and freeze on a throwaway project."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

CLI = Path(__file__).resolve().parents[2] / "skills/replica/scripts/replica.py"
HEADER = "ID\t交互路径\t前置条件\t批次\t采集\t实现\t直达\t精修\t静态线索\t动态证据\t缺口\n"
DONE = "A\t首页 → 开局\t—\t1\t已采集\t基准验收\t是\t已通过\t—\tE1\t—\n"
OPEN = "B\t设置\t—\t1\t待采集\t未实现\t否\t待精修\t—\t—\t—\n"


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

    def test_init_is_idempotent_and_passes_layout(self):
        result = self.init("--genre", "levels", "--engine", "unity")
        self.assertEqual(result["issues"], [])
        self.assertIn("关卡工作台", (self.root / "GLOSSARY.md").read_text())
        self.assertIn("/game/[Ll]ibrary/", (self.root / ".gitignore").read_text())
        again = replica("init", self.root, "--genre", "levels", "--engine", "unity")
        self.assertEqual((again["create"], again["mkdir"], again["gitignore_add"]), ([], [], []))

    def test_tracking_numbered_level_json_requires_explicit_version(self):
        self.init()
        folder = "original/1.2/extracted/levels/"
        def add(path):
            file = self.root / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text("{}")
            git(self.root, "add", "-f", path)
        (self.root / "original/baseline.json").write_text('{"version":"1.2"}')
        add("original/1.2/extracted/receipt.json")
        (self.root / "original/1.2/extracted/receipt.json").write_text('{"app_version":"1.2 (1)"}')
        add(folder + "Level_1.json")
        self.assertIn("1 tracked files", str(replica("layout", self.root, code=1)["issues"]))
        with (self.root / "docs/README.md").open("a") as doc:
            doc.write("\n- `" + folder + "Level_*.json` — source\n")
        self.assertFalse(replica("layout", self.root)["issues"])
        for name in ("Level_1.bytes", "Level_1_extra.json", "Level_0.json", "notes.json"):
            add(folder + name)
        add("original/1.3/extracted/levels/Level_1.json")
        self.assertIn("5 tracked files", str(replica("layout", self.root, code=1)["issues"]))

    def test_versioned_inputs_and_optional_domains(self):
        self.init()
        self.assertFalse((self.root / "data").exists())
        for rel, text in {
            "original/baseline.json": '{"version":"1.2"}',
            "original/1.2/raw/manifest.json": "{}",
            "original/1.2/extracted/receipt.json": '{"app_version":"1.2 (45)"}',
            "original/1.2/captures/iphone-13/manifest.json": '[{"build":"45"}]',
            "tools/original/capture/scenes.py": "",
            "art/docs/README.md": "art", "art/gallery/web/main.ts": "", "levels/tools/atlas/export.py": "",
            "art/gallery/server/run.py": "", "prototypes/stats/README.md": "prototype",
        }.items():
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        with (self.root / "tools/registry.tsv").open("a") as table:
            table.write("original/capture/scenes.py\n../levels/tools/atlas/export.py\n../art/gallery/server/run.py\n")
        result = replica("layout", self.root)
        self.assertEqual(result["versions"], {"extracted": "1.2 (45)", "captures": {"iphone-13": ["45"]}})
        (self.root / "original/baseline.json").write_text('{"version":"../bad"}')
        self.assertIn("baseline.json", str(replica("layout", self.root, code=1)["issues"]))

    def test_map_only_layout_and_init(self):
        base = self.root / "docs/replica/map"
        base.mkdir(parents=True)
        headers = json.loads((CLI.parents[1] / "schema/tables.json").read_text())
        for name, columns in headers.items():
            (base / (name + ".tsv")).write_text("\t".join(columns) + "\n")
        (base / "conditions.yml").write_text("schema: replica.conditions/1\nitems: []\n")
        with (base / "pages.tsv").open("a") as out:
            out.write("home.main\t首页\t场景\t推测\t1.2\ttrue\t\t\n")
        self.init()
        self.assertFalse(list(base.parent.glob("interaction-paths.*")))
        self.assertEqual(replica("layout", self.root)["issues"], [])
        (base / "links.tsv").unlink()
        self.assertIn("links.tsv", str(replica("layout", self.root, code=1)["issues"]))

    def test_game_build_is_source(self):
        self.init()
        script = self.root / "tools/game/build/build.sh"
        script.parent.mkdir(parents=True)
        script.write_text("#!/bin/sh")
        self.assertIn("game/build/build.sh", str(replica("layout", self.root, code=1)["issues"]))
        with (self.root / "tools/registry.tsv").open("a") as table:
            table.write("game/build/build.sh\n")
        self.assertEqual(replica("layout", self.root)["issues"], [])

    def test_init_creates_missing_root(self):
        self.root = self.root / "201-new"
        self.init()
        self.assertTrue((self.root / "GLOSSARY.md").is_file())
        self.assertTrue((self.root / "docs/replica/interaction-paths.tsv").is_file())

    def test_root_gap_is_required_and_preserved(self):
        self.init()
        gap = self.root / "GAP.md"
        self.assertIn("待核实风险", gap.read_text())
        gap.write_text("# 手工登记的事项")
        self.init()
        self.assertEqual(gap.read_text(), "# 手工登记的事项")
        gap.unlink()
        self.assertIn("missing: GAP.md", replica("layout", self.root, code=1)["issues"])

    def test_layout_reports_split_gap_lists_without_modifying_them(self):
        self.init()
        for name in ("gaps.md", "risks.md"):
            (self.root / "docs/replica" / name).write_text("待合并")
        issues = replica("layout", self.root, code=1)["issues"]
        for name in ("gaps.md", "risks.md"):
            self.assertTrue(any(name in issue and "GAP.md" in issue for issue in issues))
            self.assertEqual((self.root / "docs/replica" / name).read_text(), "待合并")

    def test_negation_follows_new_ignore(self):
        (self.root / "data").mkdir()  # Existing unversioned project.
        (self.root / ".gitignore").write_text("!/data/extracted/receipt.json\n")
        self.init()
        lines = (self.root / ".gitignore").read_text().splitlines()
        self.assertGreater(lines.index("!/data/extracted/receipt.json", 1), lines.index("/data/extracted/*"))

    def test_single_registry(self):
        self.init()
        current = self.root / "tools/registry.tsv"
        previous = self.root / "tools/tools.tsv"
        self.assertIn("(registry.tsv)", (self.root / "tools/README.md").read_text())
        current.rename(previous)
        self.assertEqual(self.init()["issues"], [])
        self.assertFalse(current.exists())
        current.write_bytes(previous.read_bytes())
        self.assertIn("duplicate registries", str(replica("layout", self.root, code=1)["issues"]))

    def test_bom_tools_table(self):
        self.init()
        table = self.root / "tools/registry.tsv"
        table.write_text("\ufeff" + table.read_text())
        self.assertEqual(replica("layout", self.root)["issues"], [])

    def test_init_keeps_existing_files(self):
        (self.root / "README.md").write_text("mine\n")
        self.init()
        self.assertEqual((self.root / "README.md").read_text(), "mine\n")

    def test_stale_init_plan_rejected(self):
        plan = replica("init", self.root)["plan_sha256"]
        (self.root / "AGENTS.md").write_text("x\n")
        replica("init", self.root, "--apply", plan, code=2)

    def test_layout_reports_drift(self):
        (self.root / "data").mkdir()  # Existing unversioned project.
        self.init()
        (self.root / "tools/x.py").write_text("")
        (self.root / "tools/level").mkdir()
        (self.root / "tools/level/solve.py").write_text("")
        (self.root / "docs/replica/table.csv").write_text("a,b\n")
        (self.root / "GLOSSARY.md").write_text("# g\n")
        (self.root / "artifacts/builds/Web").mkdir(parents=True)
        (self.root / "artifacts/builds/Web/f.txt").write_text("x")
        (self.root / "data/extracted").mkdir(parents=True)
        (self.root / "data/extracted/manifest.json").write_text("{}")
        (self.root / "data/captures/emu-android").mkdir(parents=True)
        (self.root / "data/captures/emu-android/f.txt").write_text("x")
        (self.root / "prototypes/probe").mkdir(parents=True)
        (self.root / "prototypes/probe/f.txt").write_text("x")
        (self.root / "tools/registry.tsv").write_text("工具\t状态\n")
        (self.root / ".gitignore").write_text("")
        (self.root / "data/raw").mkdir()
        (self.root / "data/raw/a.apk").write_text("x")
        git(self.root, "add", "-f", "data/raw/a.apk")
        issues = "\n".join(replica("layout", self.root, code=1)["issues"])
        for word in ("tools/x.py", "tools/level/solve.py", "TSV", "GLOSSARY.md lacks", "artifacts/builds/Web",
                     "app_version", "emu-android", "prototypes/probe/README.md", "lacks columns",
                     "data/raw/original.apk should be ignored", "should stay out of Git"):
            self.assertIn(word, issues)

    def test_bad_tag_is_caught_in_preview(self):
        self.init()
        (self.root / "docs/replica/interaction-paths.tsv").write_text(HEADER + DONE)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "init")
        issues = replica("freeze", self.root, "--slice", "a", "--ids", "A", "--tag", "bad tag..", code=1)["issues"]
        self.assertIn("not a valid Git tag", "\n".join(issues))

    def test_layout_checks_engine_rules_and_path_table(self):
        (self.root / "game/ProjectSettings").mkdir(parents=True)
        (self.root / "game/ProjectSettings/ProjectVersion.txt").write_text("m_EditorVersion: 6000.0.1f1\n")
        self.init()
        self.assertEqual(replica("layout", self.root)["issues"], [])
        ignore = self.root / ".gitignore"
        ignore.write_text(ignore.read_text().replace("/game/[Ll]ibrary/\n", ""))
        (self.root / "docs/replica/interaction-paths.tsv").write_text(HEADER + "A\t首页\n")
        issues = "\n".join(replica("layout", self.root, code=1)["issues"])
        self.assertIn("lacks unity rules", issues)
        self.assertIn("paths: line 2", issues)

    def test_hollow_folder_and_collapse(self):
        (self.root / "data").mkdir()  # Existing unversioned project.
        self.init()
        (self.root / "tools/services/__pycache__").mkdir(parents=True)
        (self.root / "tools/services/__pycache__/a.pyc").write_text("x")
        for n in range(7):
            (self.root / f"artifacts/checks/run{n}").mkdir(parents=True)
            (self.root / f"artifacts/checks/run{n}/r.json").write_text("{}")
        (self.root / "data/captures/iphone13").mkdir(parents=True)
        (self.root / "data/captures/iphone13/f.txt").write_text("x")
        (self.root / "tools/README.md").write_text("公共图鉴由 gktlab-skills/skills/ 维护\n")
        issues = replica("layout", self.root, code=1)["issues"]
        self.assertFalse([i for i in issues if "services" in i or "skill-ref" in i], issues)
        self.assertEqual(len([i for i in issues if "artifacts/checks" in i]), 1, issues)
        self.assertIn("7 entries", "\n".join(issues))
        self.assertIn("iphone-13", "\n".join(issues))

    def test_exception_is_honoured(self):
        self.init()
        (self.root / "notes").mkdir()
        (self.root / "notes/f.txt").write_text("x")
        self.assertTrue(replica("layout", self.root, code=1)["issues"])
        with (self.root / "docs/README.md").open("a") as f:
            f.write("- `notes/` — 临时笔记\n")
        self.assertEqual(replica("layout", self.root)["issues"], [])

    def test_freeze(self):
        self.init()
        (self.root / "docs/replica/interaction-paths.tsv").write_text(HEADER + DONE + OPEN)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "init")
        refused = replica("freeze", self.root, "--slice", "first", "--ids", "A,B", code=1)
        self.assertIn("B: not released", "\n".join(refused["issues"]))
        plan = replica("freeze", self.root, "--slice", "first", "--ids", " A, A ,")
        self.assertEqual(plan["paths"], ["A"])
        done = replica("freeze", self.root, "--slice", "first", "--ids", "A", "--apply", plan["plan_sha256"])
        self.assertTrue(done["applied"])
        tagged = subprocess.run(["git", "-C", self.root, "show", f"{plan['tag']}:docs/adr/0001-scope.md"],
                                capture_output=True, text=True).stdout
        self.assertIn(f"| first | A | {plan['tag']} |", tagged)
        status = subprocess.run(["git", "-C", self.root, "status", "--porcelain"], capture_output=True, text=True)
        self.assertEqual(status.stdout, "")
        again = replica("freeze", self.root, "--slice", "first", "--ids", "A", code=1)
        self.assertEqual(len(again["issues"]), 1, again["issues"])
        self.assertIn("already exists", again["issues"][0])
        replica("freeze", self.root, "--slice", "second", "--ids", "A")

    def test_freeze_requires_clean_tree(self):
        self.init()
        (self.root / "docs/replica/interaction-paths.tsv").write_text(HEADER + DONE)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "init")
        (self.root / "game/new.cs").write_text("x\n")
        issues = replica("freeze", self.root, "--slice", "first", "--ids", "A", code=1)["issues"]
        self.assertIn("including untracked files", "\n".join(issues))
        replica("freeze", self.root, "--slice", "first", "--ids", " , ", code=1)

    def test_freeze_needs_a_commit_and_safe_text(self):
        self.init()
        (self.root / "docs/replica/interaction-paths.tsv").write_text(HEADER + DONE)
        issues = "\n".join(replica("freeze", self.root, "--slice", "a", "--ids", "A", code=1)["issues"])
        self.assertIn("no commit yet", issues)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "init")
        issues = replica("freeze", self.root, "--slice", "a", "--ids", "A", "--pending", "x|y", code=1)["issues"]
        self.assertIn("cannot contain", "\n".join(issues))

    def test_freeze_row_stays_in_table(self):
        self.init()
        adr = self.root / "docs/adr/0001-scope.md"
        adr.write_text(adr.read_text().replace("|---|---|---|---|---|---|\n",
                                               "|---|---|---|---|---|---|\n\n后记。\n\n| 别的表 |\n"))
        (self.root / "docs/replica/interaction-paths.tsv").write_text(HEADER + DONE)
        git(self.root, "add", "-A")
        git(self.root, "commit", "-qm", "init")
        plan = replica("freeze", self.root, "--slice", "a", "--ids", "A")
        replica("freeze", self.root, "--slice", "a", "--ids", "A", "--apply", plan["plan_sha256"])
        lines = adr.read_text().splitlines()
        self.assertTrue(lines[lines.index("|---|---|---|---|---|---|") + 1].startswith("| a | A |"))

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
