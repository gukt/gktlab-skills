import json
import re
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from test_paths import HEADER, A, B, scope

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / "skills/replica/main/scripts/replica.py"


class Command(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.folder.iterdir()}

    def invoke(self, *args, code=0):
        before = self.snapshot()
        result = subprocess.run(
            [sys.executable, CLI, *args], cwd=self.folder, text=True, check=False, capture_output=True
        )
        self.assertEqual(before, self.snapshot())
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return json.loads(result.stderr if code == 2 else result.stdout)

    def test_path_check(self):
        path = self.folder / "table.md"
        path.write_bytes((HEADER + A).replace("\n", "\r\n").encode())
        table = self.invoke("paths", "table.md")
        (self.folder / "review.json").write_text(json.dumps(scope(table)))
        args = ("check-freeze", "table.md", "review.json")
        self.assertTrue(self.invoke(*args)["eligible"])
        path.write_text(HEADER + A + "\n")
        self.assertFalse(self.invoke(*args, code=1)["eligible"])

    def test_capture_gap_after_ui_approval_blocks_freeze(self):
        path = self.folder / "paths.csv"
        header = "ID,交互路径,前置条件,批次,采集,实现,直达,精修,静态线索,动态证据,缺口\n"
        row = "A,首页,首次,1,已采集,基准验收,是,已通过 R1,Start,E1,"
        path.write_text(header + row + "需补采 录像\n")
        review = self.folder / "review.json"
        review.write_text(json.dumps(scope(self.invoke("paths", "inspect", path))))
        args = ("check-freeze", path, review)
        blocked = self.invoke(*args, code=1)
        self.assertEqual(blocked["ready"], ["A"])
        self.assertFalse(blocked["eligible"])
        self.assertIn("需补采", str(blocked["issues"]))
        path.write_text(header + row + "—\n")
        self.assertIn("table_sha256", str(self.invoke(*args, code=1)["issues"]))
        review.write_text(json.dumps(scope(self.invoke("paths", path))))
        self.assertTrue(self.invoke(*args)["eligible"])

    def test_spec_and_reuse(self):
        (self.folder / "spec.json").write_text(
            json.dumps(
                {
                    "kind": "artifact",
                    "input_version": "1",
                    "inputs": ["input"],
                    "tools": {},
                    "scripts": [],
                    "parameters": {},
                    "format_version": "v1",
                }
            )
        )
        (self.folder / "input").write_bytes(b"abc")
        output = self.folder / "output"
        output.write_bytes(b"xyz")
        current = self.invoke("identity", "spec.json", "output")
        (self.folder / "prior").write_text(json.dumps(current))
        args = ("reuse", "spec.json", "output", "prior")
        self.assertTrue(self.invoke(*args)["reusable"])
        output.write_bytes(b"ab")
        self.assertFalse(self.invoke(*args, code=1)["reusable"])
        output.unlink()
        self.assertIn("error", self.invoke(*args, code=2))

    def test_records_and_input_errors(self):
        path = self.folder / "evidence.json"
        path.write_text('{"source":"original","source":"demo"}')
        self.assertIn("duplicate", self.invoke("records", "evidence", path, code=2)["error"])
        path.write_text("[{}]")
        self.assertTrue(self.invoke("records", "evidence", path, code=1)["issues"])

    def test_documented_inputs(self):
        doc = (CLI.parents[1] / "references/cli.md").read_text()
        examples = {}
        for section in doc.split("\n## ")[1:]:
            title, body = section.split("\n", 1)
            for block in re.findall(r"```json\n(.*?)```", body, re.DOTALL):
                self.assertNotIn(title, examples)
                examples[title] = json.loads(block)
        spec = examples["复用"]
        review = examples["路径与冻结"]
        regression = examples["组合回归写入"]
        self.assertEqual(regression["build"]["variant"], spec["variant"])
        self.assertEqual(regression["result"], "已回归")
        for name in spec["inputs"] + spec["scripts"] + ["dist"]:
            (self.folder / name).write_text(name)
        (self.folder / "spec.json").write_text(json.dumps(spec))
        result = self.invoke("identity", "spec.json", "dist")
        (self.folder / "previous.json").write_text(json.dumps(result))
        self.assertTrue(self.invoke("reuse", "spec.json", "dist", "previous.json")["reusable"])
        table = "interaction-paths.md"
        (self.folder / table).write_text(HEADER + A + "\n" + B)
        review["table_sha256"] = self.invoke("paths", table)["table_sha256"]
        (self.folder / "review.json").write_text(json.dumps(review))
        self.assertTrue(self.invoke("check-freeze", table, "review.json")["eligible"])

    def test_spec_roundtrip_stdin(self):
        spec = {
            "kind": "build",
            "input_version": "2",
            "format_version": "3",
            "inputs": ["source"],
            "scripts": [],
            "parameters": {"debug": False},
            "tools": {"build": "4"},
            "variant": {"product": "p", "platform": "web", "skin": "a"},
        }
        (self.folder / "source").write_text("content")
        (self.folder / "app").write_text("binary")
        result = subprocess.run(
            [sys.executable, CLI, "identity", "-", "app"],
            cwd=self.folder,
            input=json.dumps(spec),
            text=True,
            capture_output=True,
            check=True,
        )
        (self.folder / "identity.json").write_text(result.stdout)
        self.assertEqual(self.invoke("spec", "identity.json"), spec)

    def test_manifest_draft(self):
        (self.folder/"in").write_bytes(b"input")
        result = self.invoke("draft-artifact", "build", "--input", "in")
        self.assertEqual(len(result["inputs"][0]["sha256"]), 64)
        (self.folder/"record.json").write_text(json.dumps(result))
        self.assertFalse(self.invoke("records", "artifact", "record.json")["issues"])
