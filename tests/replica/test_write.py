import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from test_paths import HEADER, OLD, A, B

CLI = Path(__file__).resolve().parents[2] / "skills/replica/main/scripts/replica.py"


class Write(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.table = self.root / "paths.md"

    def call(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, CLI, *args], cwd=self.root, text=True, capture_output=True, check=False
        )
        self.assertEqual(result.returncode, code, result.stderr + result.stdout)
        return json.loads(result.stdout if code != 2 else result.stderr)

    def change(self, *args):
        old = self.table.read_bytes()
        preview = self.call("paths", *args)
        self.assertEqual(old, self.table.read_bytes())
        return self.call("paths", *args, "--apply", preview["plan_sha256"])

    def test_standalone_markdown(self):
        plan = self.call("setup", "plan", ".", "--summary", "G")
        self.call("setup", "apply", ".", "--summary", "G", "--plan", plan["plan_sha256"])
        fresh = self.root / "docs/replica/interaction-paths.md"
        self.table.write_text(HEADER + B)
        self.change("migrate", "paths.md", "--actor", "main")
        for path in (fresh, self.table):
            doc = path.read_text()
            for token in (".agents/", "replica.py", "python3", "--apply", "sha256"):
                self.assertNotIn(token, doc)
        self.assertIn("](interaction-paths.tsv)", fresh.read_text())
        self.call("paths", str(fresh.with_suffix(".tsv")))
        self.call("paths", self.table.name)

    def test_setup(self):
        self.assertEqual(
            self.call("setup", "inspect", ".")["git_check_ignore"], ["未建仓，跳过 Git 忽略检查"]
        )
        args = [".", "--name", "蓝星", "--summary", "种花", "--acceptance", "样本 A"]
        plan = self.call("setup", "plan", *args)
        self.assertEqual(list(self.root.iterdir()), [])
        self.call("setup", "apply", *args, "--plan", plan["plan_sha256"])
        files = {str(p.relative_to(self.root)) for p in self.root.rglob("*") if p.is_file()}
        self.assertEqual(
            files,
            {
                "README.md",
                ".gitignore",
                "GLOSSARY.md",
                "docs/adr/0001-scope.md",
                "docs/replica/interaction-paths.md",
                "docs/replica/interaction-paths.tsv",
                "docs/replica/toolchain.md",
            },
        )
        self.assertIn("蓝星", (self.root / "GLOSSARY.md").read_text())
        self.assertIn("样本 A", (self.root / "docs/adr/0001-scope.md").read_text())
        self.assertFalse(self.call("setup", "plan", *args)["create"])

    def test_setup_reuse(self):
        (self.root / "docs/adr").mkdir(parents=True)
        (self.root / "docs/adr/0003-old.md").write_text("other")
        (self.root / ".gitignore").write_text("!data/")
        self.table.write_text(OLD)
        args = [".", "--name", "G", "--summary", "S", "--path", "paths=paths.md"]
        plan = self.call("setup", "plan", *args)
        self.call("setup", "apply", *args, "--plan", plan["plan_sha256"])
        self.assertTrue((self.root / "docs/adr/0004-scope.md").exists())
        self.assertEqual(self.table.read_text(), OLD)
        self.assertFalse(self.table.with_suffix(".tsv").exists())
        self.assertEqual((self.root / ".gitignore").read_text(), "!data/")
        self.assertIn("paths.md", (self.root / "README.md").read_text())
        self.assertFalse((self.root / "docs/replica/interaction-paths.md").exists())
        self.assertTrue((self.root / "docs/replica/toolchain.md").is_file())

    def test_toolchain_existing_project(self):
        path = "docs/replica/toolchain.md"
        readme = self.root / "README.md"
        readme.write_text("已有内容")
        self.assertIn(path, self.call("setup", "inspect", ".")["missing"])
        self.assertFalse((self.root / path).exists())
        plan = self.call("setup", "plan", ".", "--summary", "G")
        self.assertIn("核对 README 链接 toolchain", plan["review"])
        self.assertIn("候选与替代方案", plan["create"][path])
        self.call("setup", "apply", ".", "--summary", "G", "--plan", plan["plan_sha256"])
        self.assertEqual(readme.read_text(), "已有内容")
        (self.root / path).write_text("现有选型")
        rerun = self.call("setup", "plan", ".")
        self.assertFalse(rerun["create"])
        self.call("setup", "apply", ".", "--plan", rerun["plan_sha256"])
        self.assertEqual((self.root / path).read_text(), "现有选型")

    def test_toolchain_override(self):
        args = [".", "--summary", "G", "--path", "toolchain=docs/my tools.md"]
        plan = self.call("setup", "plan", *args)
        self.assertIn("[工具选型](docs/my%20tools.md)", plan["create"]["README.md"])
        self.call("setup", "apply", *args, "--plan", plan["plan_sha256"])
        self.assertFalse(self.call("setup", "inspect", *args)["review"])
        self.assertFalse((self.root / "docs/replica/toolchain.md").exists())

    def test_setup_stale_and_escape(self):
        args = [".", "--name", "G", "--summary", "S"]
        plan = self.call("setup", "plan", *args)
        self.table.write_text("mine")
        (self.root / "README.md").write_text("changed")
        self.call("setup", "apply", *args, "--plan", plan["plan_sha256"], code=2)
        self.assertFalse((self.root / "GLOSSARY.md").exists())
        self.call("setup", "plan", *args, "--path", "paths=../bad", code=2)
        (self.root / "docs").symlink_to(self.root)
        self.call("setup", "plan", *args, code=2)

    def test_update(self):
        old = ("intro\n" + HEADER + A + "\n" + B + "\n\nend").replace("\n", "\r\n").encode()
        self.table.write_bytes(old)
        args = ["update", "paths.md", "--actor", "playtest", "--id", "A", "--set", "证据=E2"]
        self.change(*args)
        self.assertEqual(self.table.read_bytes(), old.replace(b"E1", "E1、E2".encode()))
        self.assertFalse(self.change(*args)["changed"])
        self.call("paths", *args, "--set", "实现=未实现", code=2)
        self.call("paths", *args[:-1], "证据=bad\n| fake |", code=2)

    def test_migrate(self):
        self.table.write_text(OLD)
        args = ["migrate", "paths.md", "--actor", "setup"]
        self.change(*args)
        paths = self.call("paths", "paths.md")["paths"]
        self.assertEqual(paths["A"]["implementation"], "基准验收")
        self.assertEqual(paths["A"]["cells"]["微信"], "已回归")
        self.assertEqual(paths["A"]["polish"], "待精修")
        self.assertIn("已精修", self.table.read_text())
        self.assertEqual(paths["B"]["capture"], "待采集")
        self.assertFalse(self.change(*args)["changed"])

    def test_invalidate(self):
        content = HEADER.replace("批次 |", "批次 | V·平台 | V·回归 |").replace("---|\n", "---|---|---|\n")
        self.table.write_text(content + A + " 真机已验证 | 已回归 R1 |\n" + B + " — | 未验 |")
        self.change("invalidate", "paths.md", "--actor", "build", "--variant", "V", "--reason", "换包")
        data = self.call("paths", "paths.md")["paths"]
        self.assertEqual(data["A"]["cells"]["V·平台"], "—")
        self.assertEqual(data["A"]["cells"]["V·回归"], "待回归")
        self.assertEqual(data["B"]["cells"]["V·回归"], "未验")
        self.assertIn("换包", self.table.read_text())
        self.assertIn("已回归 R1", self.table.read_text())

    def test_concurrent_updates_and_stale_preview(self):
        self.table.write_text(HEADER + A)
        args = ["paths", "update", "paths.md", "--actor", "playtest", "--id", "A", "--set"]
        plans = {v: self.call(*args, "证据=" + v)["plan_sha256"] for v in ("E2", "E3")}
        self.call(*args, "证据=E3", "--apply", plans["E2"], code=2)
        self.assertEqual(self.table.read_text(), HEADER + A)
        workers = [
            subprocess.Popen(
                [sys.executable, CLI, *args, "证据=" + v, "--apply", plans[v]],
                cwd=self.root,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            for v in ("E2", "E3")
        ]
        outputs = [w.communicate(timeout=10) for w in workers]
        self.assertEqual(sorted(w.returncode for w in workers), [0, 2], outputs)
        self.assertEqual(sum(s in self.table.read_text() for s in ("E2", "E3")), 1)
        self.assertEqual(list(self.root.iterdir()), [self.table])

    def test_reviewer_and_drafts(self):
        self.table.write_text(OLD)
        draft = self.call("paths", "paths.md", "--draft", "A", "B")
        self.assertFalse(draft["scope_complete"])
        self.assertIsNone(draft["paths"]["A"]["capture_required"])
        draft["paths"] = {"A": {"capture_verified": "E1", "report": "R1"}, "B": {"skip_decision": "D1"}}
        (self.root / "proof.json").write_text(json.dumps(draft))
        self.change("migrate", "paths.md", "--actor", "main", "--review", "proof.json")
        rows = self.call("paths", "paths.md")["paths"]
        self.assertEqual(rows["A"]["capture"], "已采集")
        self.assertEqual(rows["A"]["polish"], "已通过")
        self.assertEqual(rows["B"]["polish"], "已跳过")

    def test_add_and_variant(self):
        self.table.write_text(HEADER + A)
        self.change(
            "update", "paths.md", "--id", "B", "--actor", "implement", "--add", "--set", "交互路径=开局"
        )
        self.change(
            "update",
            "paths.md",
            "--id",
            "A",
            "--actor",
            "platform-adapt",
            "--set",
            "Web·平台=平台已构建",
            "--receipt",
            "layout1",
            "--init-variant",
            "Web",
        )
        self.call(
            "paths",
            "update",
            "paths.md",
            "--id",
            "A",
            "--actor",
            "platform-polish",
            "--set",
            "Web·回归=已回归",
            "--receipt",
            "run1",
            code=2,
        )
        row = self.call("paths", "paths.md")["paths"]["A"]["cells"]
        self.assertEqual(self.call("paths", "paths.md")["paths"]["B"]["capture"], "待采集")
        self.assertEqual(row["Web·回归"], "未验")
        self.assertEqual(row["Web·平台"], "平台已构建")

    def test_supplement_survives_migration(self):
        self.table.write_text(OLD.replace("基准验收", "基准验收（需补采 录像）"))
        self.change("migrate", "paths.md", "--actor", "setup")
        self.assertTrue(self.call("paths", "paths.md")["paths"]["A"]["supplement"])

    def test_skip_needs_decision(self):
        self.table.write_text(HEADER + A)
        self.call(
            "paths",
            "update",
            "paths.md",
            "--actor",
            "ui-polish",
            "--id",
            "A",
            "--set",
            "精修=已跳过",
            code=2,
        )

    def test_setup_with_terms(self):
        (self.root / "docs/adr").mkdir(parents=True)
        (self.root / "docs/adr/README.md").write_text("index")
        args = [".", "--summary", "简介", "--term", "求解器"]
        plan = self.call("setup", "plan", *args)
        self.assertIn("README.md", plan["create"])
        self.assertIn("求解器", plan["create"]["GLOSSARY.md"])
        self.assertNotIn("关卡工作台", plan["create"]["GLOSSARY.md"])

    def test_partial_invalidation(self):
        header = HEADER.replace("批次 |", "批次 | Web·平台 | Web·回归 |").replace("---|\n", "---|---|---|\n")
        self.table.write_text(header + A + " 真机已验证 | 已回归 |\n" + B + " 平台已构建 | 已移除 |")
        args = [
            "invalidate",
            "paths.md",
            "--actor",
            "implement",
            "--variant",
            "Web",
            "--id",
            "A",
            "--reason",
            "改布局",
        ]
        self.change(*args)
        paths = self.call("paths", "paths.md")["paths"]
        self.assertEqual(paths["A"]["cells"]["Web·平台"], "真机已验证")
        self.assertEqual(paths["A"]["cells"]["Web·回归"], "待回归")
        self.assertEqual(paths["B"]["cells"]["Web·回归"], "已移除")
        self.assertFalse(self.change(*args)["changed"])

    def test_no_unrelated_blockers(self):
        self.table.write_text(HEADER + A + "\n" + B.replace("待采集", "未知"))
        self.change("update", "paths.md", "--actor", "playtest", "--id", "A", "--set", "证据=E2")
        self.assertIn("未知", self.table.read_text())

    def test_old_evidence_never_overwritten(self):
        self.table.write_text(HEADER + A.replace("E1", r"图\|说明 E1"))
        self.change("update", "paths.md", "--actor", "playtest", "--id", "A", "--set", "证据=E2")
        self.assertIn(r"图\|说明 E1、E2", self.table.read_text())

    def test_invalid_status(self):
        self.table.write_text(HEADER + A)
        self.call(
            "paths", "update", "paths.md", "--actor", "ui-polish", "--id", "A", "--set", "精修=不做", code=2
        )

    def test_prototype_ignore_keeps_sources(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        plan = self.call("setup", "plan", ".", "--summary", "G")
        self.call("setup", "apply", ".", "--summary", "G", "--plan", plan["plan_sha256"])
        ignored = [
            ".studio/cache/index.db",
            ".studio/annotations/annotations.db",
            "data/extracted/manifest.json",
            "data/captures/iphone13/videos/raw.mp4",
            "data/captures/iphone-13/videos/raw.mp4",
            "data/captures/iphone-13/archive/source.png",
            "data/local/inputs.txt",
            "data/raw/base.apk",
            "data/extracted/assets/sample.png",
            "prototypes/page/output/build/index.html",
            "prototypes/page/.work/log.txt",
            "prototypes/page/node_modules/pkg/index.js",
            "prototypes/page/game/Library/import.cache",
            "prototypes/page/game/Temp/build.log",
            "prototypes/page/game/Logs/editor.log",
        ]
        tracked = [
            ".studio/project.json",
            "data/captures/iphone-13/manifest.json",
            "data/captures/iphone-13/screenshots/home.png",
            "data/captures/iphone-13/clips/start.mp4",
            "data/captures/iphone-13/receipts/run.json",
            "data/README.md",
            "data/manifest.json",
            "data/captures/iphone13/manifest.json",
            "tools/tools.tsv",
            "prototypes/page/README.md",
            "prototypes/page/task.json",
            "prototypes/page/game/Assets/Test.cs",
            "prototypes/page/tools/verify.py",
        ]
        result = subprocess.run(
            ["git", "check-ignore", "--no-index", "--", *ignored, *tracked],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(set(result.stdout.splitlines()), set(ignored))

        rules = (self.root / ".gitignore").read_text()
        self.assertNotIn("/gallery/", rules)
        self.assertNotIn("!/data/extracted/README.md", rules)
        self.assertFalse((self.root / "gallery").exists())

    def test_setup_keeps_existing_gallery_and_extraction_docs(self):
        (self.root / "gallery").mkdir()
        readme = self.root / "data/extracted/README.md"
        readme.parent.mkdir(parents=True)
        readme.write_text("existing")
        (self.root / "game").mkdir()
        (self.root / "game/package.json").write_text("{}")
        plan = self.call("setup", "plan", ".", "--summary", "G")
        rules = plan["create"][".gitignore"].splitlines()
        for rule in ("/gallery/node_modules/", "/gallery/dist/", "/game/node_modules/",
                     "!/data/extracted/README.md"):
            self.assertIn(rule, rules)
        self.assertEqual(readme.read_text(), "existing")

    def test_preserve_local_exceptions(self):
        subprocess.run(["git", "init", "-q"], cwd=self.root, check=True)
        (self.root / ".gitignore").write_text("/data/*\n!/data/open\n")
        plan = self.call("setup", "plan", ".", "--summary", "G")
        self.assertTrue(any("/data/" in line for line in plan["git_check_ignore"]))
        self.call("setup", "apply", ".", "--summary", "G", "--plan", plan["plan_sha256"])
        self.assertEqual((self.root / ".gitignore").read_text(), "/data/*\n!/data/open\n")

    def test_absolute_table_path(self):
        self.table.write_text(OLD)
        self.change("migrate", self.table, "--actor", "main")
        link = self.root / "alias.md"
        link.symlink_to(self.table)
        self.call("paths", "migrate", link, "--actor", "main", code=2)

    def test_list_updates_and_evidence(self):
        from legacy_path_blocks import template

        self.table.write_text(template())
        args = ["update", "paths.md", "--actor", "implement", "--id", "A"]
        self.change(*args, "--add", "--set", "交互路径=开局", "--set", "静态线索=Start")
        self.change(*args, "--set", "实现=已实现")
        self.assertIn("- [ ] 实现：已实现", self.table.read_text())
        args[3] = "playtest"
        self.call("paths", *args, "--set", "采集=已采集", code=2)
        self.change(*args, "--set", "动态证据=E1", "--set", "采集=已采集")
        self.change(*args, "--set", "动态证据=E2")
        table = self.call("paths", "paths.md")
        self.assertEqual(table["progress"]["采集"], 1)
        self.assertEqual(table["paths"]["A"]["cells"]["动态证据"], "E1、E2")
        self.assertIn("- [x] 采集：已采集", self.table.read_text())
        self.table.write_text(self.table.read_text().replace("[x]", "[ ]"))
        self.call("paths", "paths.md", code=1)

    def test_list_migration_and_variant(self):
        self.table.write_text(HEADER + A + "\n" + B + "\n\n备注\n")
        self.change("migrate", "paths.md", "--actor", "main")
        row = self.call("paths", "paths.md")["paths"]["A"]["cells"]
        self.assertEqual((row["旧证据"], row["动态证据"], row["采集"]), ("E1", "—", "待采集"))
        self.change(
            "update",
            "paths.md",
            "--actor",
            "platform-adapt",
            "--id",
            "A",
            "--init-variant",
            "Web",
            "--set",
            "Web·平台=平台已构建",
            "--receipt",
            "R",
        )
        self.change(
            "invalidate",
            "paths.md",
            "--actor",
            "build",
            "--variant",
            "Web",
            "--reason",
            "换包",
        )
        table = self.call("paths", "paths.md")
        self.assertEqual(table["paths"]["A"]["cells"]["Web·平台"], "—")
        self.assertIn("备注", self.table.read_text())
        self.assertIn("换包", self.table.read_text())

    def test_static_only(self):
        args = ["migrate", "paths.md", "--actor", "setup", "--static-only"]
        self.table.write_text(HEADER + A)
        self.call("paths", *args, code=2)
        self.table.write_text(HEADER + B.replace("—", "Start"))
        self.change(*args)
        row = self.call("paths", "paths.md")["paths"]["B"]["cells"]
        self.assertEqual((row["静态线索"], row["动态证据"]), ("Start", "—"))

    def test_migration_freeze_equivalence(self):
        from test_paths import freeze, inspect_table, scope

        self.table.write_text(OLD)
        old = inspect_table(OLD)
        review = scope(old)
        review["paths"]["A"]["console_verified"] = "run1"
        self.assertTrue(freeze(old, review)["eligible"])
        (self.root / "proof.json").write_text(json.dumps(review))
        self.change("migrate", "paths.md", "--actor", "main", "--review", "proof.json")
        new = inspect_table(self.table.read_text())
        review["table_sha256"] = new["table_sha256"]
        self.assertTrue(freeze(new, review)["eligible"])
        del review["paths"]["A"]["console_verified"]
        self.assertFalse(freeze(new, review)["eligible"])

    def test_gap_replacement(self):
        self.table.write_text(HEADER + A.replace("已通过 R1", "已通过 R1（需补采 录像）"))
        args = ["update", "paths.md", "--actor", "ui-polish", "--id", "A", "--set"]
        self.call("paths", *args, "精修=精修中（需补采 截图）", code=2)
        self.change(*args, "精修=精修中（需补采 录像）（需补采 截图）")
        self.call("paths", *args, "精修=精修中（需补采 录像）", code=2)
        self.change(*args, "精修=精修中（需补采 录像）", "--receipt", "recheck")

    def test_resume_csv_read_only_then_invalidate_regression(self):
        self.table = self.root / "docs/replica/interaction-paths.csv"
        self.table.parent.mkdir(parents=True)
        self.table.with_suffix(".md").write_text("[清单](interaction-paths.csv)")
        self.table.write_text(
            "ID,交互路径,前置条件,批次,采集,实现,直达,精修,静态线索,动态证据,缺口,Web·平台,Web·回归\n"
            "A,首页,首次,1,已采集,基准验收,是,已通过 R1,Start,E1,—,真机已验证,已回归\n"
        )

        def snapshot():
            return {p: p.read_bytes() if p.is_file() else None for p in self.root.rglob("*")}

        before = snapshot()
        self.call("setup", "inspect", ".")
        self.call("paths", "inspect", self.table)
        self.assertEqual(snapshot(), before)
        self.change(
            "invalidate", str(self.table), "--actor", "build", "--variant", "Web", "--reason", "替换构建"
        )
        row = self.call("paths", self.table)["paths"]["A"]["cells"]
        self.assertEqual(row["Web·平台"], "—")
        self.assertEqual(row["Web·回归"], "待回归")
        self.assertEqual(row["动态证据"], "E1")
        self.assertEqual(row["精修"], "已通过 R1")

    def test_regression_receipt(self):
        header = HEADER.replace("批次 |", "批次 | V·平台 | V·回归 |").replace("---|\n", "---|---|---|\n")
        self.table.write_text(header + A + " — | 未验 |")
        args = ["update", "paths.md", "--actor", "main", "--id", "A", "--set", "V·回归=已回归"]
        self.call("paths", *args, "--receipt", "R1", code=2)
        (self.root / "src").write_text("input")
        (self.root / "dist").write_text("build")
        spec = {
            "kind": "build",
            "input_version": "1",
            "format_version": "1",
            "inputs": ["src"],
            "scripts": [],
            "tools": {"compiler": "1"},
            "parameters": {},
            "variant": {"product": "baseline", "platform": "web", "skin": "default"},
        }
        (self.root / "spec.json").write_text(json.dumps(spec))
        build = self.call("identity", "spec.json", "dist")
        receipt = {
            "build": build,
            "column": "V",
            "id": "A",
            "result": "已回归",
            "checks": {"布局": True},
            "platform": "真机已验证",
        }
        file = self.root / "receipt.json"
        plan = {
            "variant": spec["variant"],
            "legacy_column": "V",
            "paths": {"A": {"checks": ["布局"], "platform": "真机已验证", "ads": False}},
        }
        target = self.root / "scope.json"
        target.write_text(json.dumps(plan))
        args += [
            "--receipt",
            "receipt.json",
            "--spec",
            "spec.json",
            "--artifact",
            "dist",
            "--scope",
            "scope.json",
        ]
        receipt.update(gaps=[])
        file.write_text(json.dumps(receipt))
        self.call("paths", *args, code=2)
        self.table.write_text(header + A + " 真机已验证 | 未验 |")
        for bad in [
            {"gaps": ["待平台接入"]},
            {"checks": {"无关项": True}},
            {"id": "B"},
            {"column": "W"},
            {"checks": {"布局": False}},
            {"build": dict(build, fingerprint="x")},
        ]:
            file.write_text(json.dumps(receipt | bad))
            self.call("paths", *args, code=2)
        file.write_text(json.dumps(receipt))
        for bad in [
            {"variant": dict(spec["variant"], platform="ios")},
            {"legacy_column": "X"},
            {"paths": {}},
        ]:
            target.write_text(json.dumps(plan | bad))
            self.call("paths", *args, code=2)
        # A canonical column cannot be remapped to a different build.
        wrong = "baseline-ios-default"
        self.table.write_text(self.table.read_text().replace("V·", wrong + "·"))
        target.write_text(json.dumps(plan | {"legacy_column": wrong}))
        file.write_text(json.dumps(receipt | {"column": wrong}))
        self.call("paths", *(v.replace("V·", wrong + "·") for v in args), code=2)
        self.table.write_text(header + A + " 真机已验证 | 未验 |")
        plan["paths"]["A"]["ads"] = True
        target.write_text(json.dumps(plan))
        for mode in ["mock", "placeholder"]:
            file.write_text(json.dumps(receipt | {"ads": mode}))
            self.call("paths", *args, code=2)
        receipt["ads"] = "real"
        file.write_text(json.dumps(receipt))
        self.change(*args)
        self.assertFalse(self.change(*args)["changed"])
        (self.root / "dist").write_text("changed")
        self.call("paths", *args, code=2)
        (self.root / "dist").write_text("build")
        args[7] = "V·回归=已移除"
        receipt.update(result="已移除", decision="ADR1")
        file.write_text(json.dumps(receipt))
        self.call("paths", *args, code=2)
        plan["paths"]["A"] = {"decision": "ADR1", "checks": ["入口", "返回", "奖励", "存档"]}
        target.write_text(json.dumps(plan))
        receipt.update(checks=dict.fromkeys(["入口", "返回", "奖励", "存档"], True))
        file.write_text(json.dumps(receipt))
        self.change(*args)

    def test_repeated_device_verification(self):
        header = HEADER.replace("批次 |", "批次 | V·平台 | V·回归 |").replace("---|\n", "---|---|---|\n")
        self.table.write_text(header + A + " 真机已验证 | 未验 |")
        args = [
            "update",
            "paths.md",
            "--actor",
            "platform-polish",
            "--id",
            "A",
            "--set",
            "V·平台=真机已验证",
            "--receipt",
        ]
        self.change(*args, "R1")
        self.change(*args, "R2")
        self.assertFalse(self.change(*args, "R2")["changed"])
        self.assertIn("R1", self.table.read_text())
        self.assertIn("R2", self.table.read_text())

    def test_tsv_round_trip(self):
        import interaction_path_csv as table

        row = {"ID": "A", "交互路径": '首页, "开始"\t操作\n下一行'}
        content = table.write([row])
        self.assertEqual(content.splitlines()[0], "\t".join(table.FIELDS))
        issues = []
        parsed = list(table.read(content, issues, None, "\t"))
        self.assertEqual(issues, [])
        self.assertEqual(parsed[0][1]["交互路径"], row["交互路径"])

    def test_setup_reuses_csv_without_creating_tsv(self):
        path = self.root / "docs/replica/interaction-paths.csv"
        path.parent.mkdir(parents=True)
        import interaction_path_csv as table

        path.write_text(table.write([], sep=","))
        args = [".", "--summary", "样本"]
        plan = self.call("setup", "plan", *args)
        self.call("setup", "apply", *args, "--plan", plan["plan_sha256"])
        self.assertIn("](interaction-paths.csv)", path.with_suffix(".md").read_text())
        self.assertFalse(path.with_suffix(".tsv").exists())
        path.with_suffix(".tsv").write_text(table.write([]))
        self.call("setup", "inspect", ".", code=2)

    def test_tsv_edits(self):
        import interaction_path_csv

        self.table = self.root / "paths.tsv"
        self.table.write_text(interaction_path_csv.write([]))
        edit = ["update", "paths.tsv", "--id", "A", "--actor", "implement"]
        self.change(*edit, "--add", "--set", '交互路径=首页, "开始"')
        self.change(*edit, "--set", "直达=是", "--set", "实现=基准验收")
        self.change(*edit[:-1], "playtest", "--set", "采集=已采集", "--set", "动态证据=E1")
        self.change(*edit[:-1], "ui-polish", "--set", "精修=已通过 R1")
        self.change(
            *edit[:-1],
            "platform-adapt",
            "--init-variant",
            "Web",
            "--set",
            "Web·平台=平台已构建",
            "--receipt",
            "R",
        )
        self.change("invalidate", "paths.tsv", "--actor", "build", "--variant", "Web", "--reason", "换包")
        table = self.call("paths", "paths.tsv")
        row = table["paths"]["A"]["cells"]
        self.assertEqual(row["交互路径"], '首页, "开始"')
        self.assertEqual(row["可一键到达"], "是")
        self.assertIn("换包", row["维护记录"])
        self.assertIn("直达", self.table.read_text().splitlines()[0])
        from test_paths import scope

        (self.root / "proof.json").write_text(json.dumps(scope(table)))
        self.assertTrue(self.call("check-freeze", "paths.tsv", "proof.json")["eligible"])

    def test_csv_preserves_extra_fields(self):
        import interaction_path_csv

        self.table = self.root / "paths.csv"
        source = "\ufeff" + ",".join(interaction_path_csv.FIELDS) + ",备注,缺口\r\n"
        row = 'A,开局,—,1,待采集,未实现,否,待精修,—,—,"一,二\r\n三",需补采录像\r\n'
        self.table.write_bytes((source + row).encode())
        self.change("update", "paths.csv", "--actor", "implement", "--id", "A", "--set", "实现=已实现")
        self.assertEqual(self.table.read_bytes().decode(), source + row.replace("未实现", "已实现"))
        self.assertTrue(self.call("paths", "paths.csv")["paths"]["A"]["supplement"])
        for bad in (source + row * 2, source + "A,开局", source.replace("实现", "采集"), source + '"oops'):
            self.table.write_text(bad)
            self.call("paths", "paths.csv", code=1)

    def test_tsv_shared_requests(self):
        import interaction_path_csv as csv

        self.table = self.root / "paths.tsv"
        self.table.write_text(csv.write([]))
        args = ["update", self.table, "--id", "A", "--actor"]
        self.change(*args, "implement", "--add", "--set", "交互路径=开局")
        for actor, reason in [("implement", "录像"), ("ui-polish", "截图")]:
            self.change(*args, actor, "--set", "缺口=需补采 " + reason)
        self.call("paths", *args, "implement", "--set", "缺口=—", code=2)
        self.call("paths", *args, "playtest", "--set", "缺口=—", "--receipt", "E", code=2)
        self.change(*args, "implement", "--set", "缺口=—", "--receipt", "R")
        row = self.call("paths", self.table)["paths"]["A"]
        self.assertTrue(row["supplement"])
        self.assertEqual(row["cells"]["缺口"], "ui-polish 需补采 截图")
        self.change(*args, "ui-polish", "--set", "缺口=—", "--receipt", "R2")
        self.assertFalse(self.call("paths", self.table)["paths"]["A"]["supplement"])

    def test_read_frozen_snapshot(self):
        from test_paths import inspect_table, scope

        def git(*args):
            return subprocess.check_output(["git", *args], cwd=self.root, text=True).strip()

        git("init", "-q")
        self.table.write_text(HEADER + A)
        review = scope(inspect_table(HEADER + A))
        review["evidence_ids"] = ["E1"]
        (self.root / "review.json").write_text(json.dumps(review))
        git("add", ".")
        git("-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-qm", "fixture")
        commit = git("rev-parse", "HEAD")
        (self.root / "adr.md").write_text(f"baseline-v1 {commit}")
        args = ["verify-baseline", "adr.md", "baseline-v1", commit, "paths.md", "review.json"]
        self.call(*args, code=2)
        git("tag", "baseline-v1")
        self.table.write_text("changed")
        self.assertTrue(self.call(*args)["eligible"])
        (self.root / "adr.md").write_text("baseline-v10 " + commit)
        self.call(*args, code=2)
        git("add", "paths.md")
        git("-c", "user.name=test", "-c", "user.email=test@example.org", "commit", "-qm", "other")
        git("tag", "-f", "baseline-v1")
        self.call(*args, code=2)

    def test_stack_ignore_rules(self):
        for engine, expected in [("unity", "[Ll]ibrary"), ("cocos", "temp"), ("web", "dist")]:
            plan = self.call("setup", "plan", ".", "--engine", engine, "--summary", "G")
            self.assertIn(f"/game/{expected}/", plan["create"][".gitignore"])
            self.assertNotIn("/game/assets/", plan["create"][".gitignore"])
        (self.root / "game").mkdir()
        (self.root / "game/package.json").write_text("{}")
        plan = self.call("setup", "plan", ".", "--summary", "G")
        self.assertIn("/game/node_modules/", plan["create"][".gitignore"])
        (self.root / ".gitignore").write_text("mine")
        plan = self.call("setup", "plan", ".", "--engine", "cocos")
        self.assertNotIn(".gitignore", plan["create"])
        self.assertIn("/game/temp/", plan["ignore_suggestions"])

    def test_tsv_lifecycle(self):
        from test_paths import scope

        setup = [".", "--summary", "临时样本"]
        token = self.call("setup", "plan", *setup)["plan_sha256"]
        self.call("setup", "apply", *setup, "--plan", token)
        self.table = self.root / "docs/replica/interaction-paths.tsv"
        args = ["update", self.table, "--id", "A", "--actor"]
        self.change(*args, "implement", "--add", "--set", "交互路径=首页 → 开局")
        self.change(*args, "implement", "--set", "实现=已实现", "--set", "缺口=需补采 录像")
        self.change(*args, "playtest", "--set", "动态证据=E1", "--set", "采集=已采集")
        self.change(*args, "implement", "--set", "实现=基准验收", "--set", "直达=是")
        self.change(*args, "ui-polish", "--set", "精修=已通过 R1")

        def review(code):
            facts = scope(self.call("paths", self.table))
            (self.root / "review.json").write_text(json.dumps(facts))
            return self.call("check-freeze", self.table, "review.json", code=code)

        self.assertFalse(review(1)["eligible"])
        self.change(*args, "implement", "--set", "缺口=—", "--receipt", "run")
        self.assertTrue(review(0)["eligible"])
        self.change(
            *args,
            "platform-adapt",
            "--init-variant",
            "baseline-web-default",
            "--set",
            "baseline-web-default·平台=平台已构建",
            "--receipt",
            "layout",
        )
        for name in ("src", "assets", "config.json", "build.py", "dist"):
            (self.root / name).write_text(name)
        import re

        examples = {
            section.splitlines()[0]: json.loads(match[1])
            for section in (CLI.parent.parent / "references/cli.md").read_text().split("\n## ")[1:]
            if (match := re.search(r"```json\n(.*?)```", section, re.DOTALL))
        }
        (self.root / "spec.json").write_text(json.dumps(examples["复用"]))
        (self.root / "scope.json").write_text(json.dumps(examples["组合回归范围"]))
        receipt = examples["组合回归写入"]
        receipt["build"] = self.call("identity", "spec.json", "dist")
        (self.root / "result.json").write_text(json.dumps(receipt))
        regression = [
            *args,
            "main",
            "--set",
            "baseline-web-default·回归=已回归",
            "--receipt",
            "result.json",
            "--scope",
            "scope.json",
            "--spec",
            "spec.json",
            "--artifact",
            "dist",
        ]
        self.change(*regression)
        (self.root / "dist").write_text("new")
        self.call("paths", *regression, code=2)
        self.change(
            "invalidate",
            self.table,
            "--actor",
            "build",
            "--variant",
            "baseline-web-default",
            "--reason",
            "换包",
        )
        row = self.call("paths", self.table)["paths"]["A"]["cells"]
        self.assertEqual(row["baseline-web-default·回归"], "待回归")
        self.assertEqual(row["baseline-web-default·平台"], "—")

    def test_main_can_prepare_without_claiming_results(self):
        self.table.write_text(HEADER + A + "\n" + B)
        args = ["update", self.table, "--actor", "main", "--id", "A", "--init-variant", "iaa-web-blue"]
        self.change(*args)
        for row in self.call("paths", self.table)["paths"].values():
            self.assertEqual(row["cells"]["iaa-web-blue·平台"], "—")
            self.assertEqual(row["cells"]["iaa-web-blue·回归"], "未验")
        self.change(
            "invalidate",
            self.table,
            "--actor",
            "iaa-implement",
            "--id",
            "A",
            "--variant",
            "iaa-web-blue",
            "--reason",
            "更新入口",
        )
        paths = self.call("paths", self.table)["paths"]
        self.assertEqual(paths["A"]["cells"]["iaa-web-blue·回归"], "待回归")
        self.assertEqual(paths["B"]["cells"]["iaa-web-blue·回归"], "未验")
