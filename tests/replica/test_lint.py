import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class LintTest(unittest.TestCase):
    def lint(self, folder):
        return subprocess.run(
            [sys.executable, "-B", ROOT / "scripts/lint-skills.py", folder],
            check=False,
            capture_output=True,
            text=True,
        )

    def test_repository(self):
        result = self.lint(ROOT / "skills/replica")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_detect_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            group = Path(tmp) / "replica"
            shutil.copytree(ROOT / "skills/replica", group)
            changes = {
                "main/SKILL.md": ("# 复刻编排", "# 复刻编排\n[x](references/media.md#missing)"),
                "setup/agents/openai.yaml": ("false", "true"),
                "build/agents/openai.yaml": ("$gktlab-replica-build", "$gktlab-replica"),
                "survey/SKILL.md": ("name: gktlab-replica-survey", "name: gktlab-replica-build"),
                "README.md": ("./compare/SKILL.md", "./main/SKILL.md"),
                "main/references/interaction-paths.md": (
                    "\t实现\t",
                    "\t实现状态\t",
                ),
            }
            for name, (old, new) in changes.items():
                path = group / name
                path.write_text(path.read_text().replace(old, new))
            (group / "playtest/scripts/suggest_trim.py").unlink()
            (group / "main/references/unused.md").write_text("# unused")
            with (group / "main/SKILL.md").open("a") as f:
                f.write("\n```sh\npython3 scripts/gone.py\n```\n")
            result = self.lint(group)
            self.assertEqual(result.returncode, 1)
            for word in [
                "unused.md", "gone.py", "missing",
                "allow_implicit_invocation",
                "default_prompt",
                "duplicate",
                "compare/SKILL.md",
                "suggest_trim.py",
                "实现",
            ]:
                self.assertIn(word, result.stdout)

    def test_delivery_flow(self):
        diagram = (ROOT / "skills/replica/README.md").read_text().split("```mermaid")[-1]
        for edge in ("build --> polish", "implement -->|单条基准验收|", "survey -->|只读检查或仅盘点|"):
            self.assertIn(edge, diagram)

    def test_replica_independent_of_archived_studio(self):
        root = ROOT / "skills/replica"
        for path in root.rglob("*"):
            if path.suffix in {".md", ".py"}:
                for legacy in ("gktlab-art-studio", "just studio", "ports.json", "/.studio/"):
                    self.assertNotIn(legacy, path.read_text(), str(path))

    def test_export_explicit(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "replica"
            cmd = [sys.executable, ROOT / "scripts/export-replica.py", root]
            subprocess.run(cmd, check=True)
            self.assertEqual(self.lint(root).returncode, 0)
            for entry in root.glob("*/SKILL.md"):
                self.assertIn("disable-model-invocation: true", entry.read_text().split("---")[1])
            self.assertNotEqual(subprocess.run(cmd, capture_output=True, check=False).returncode, 0)
