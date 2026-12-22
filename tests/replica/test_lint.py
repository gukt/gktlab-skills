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
            shutil.copytree(ROOT / "skills/replica", group, ignore=shutil.ignore_patterns("__pycache__"))
            changes = {
                "main/SKILL.md": ("# 游戏复刻", "# 游戏复刻\n[x](references/progress.md#missing)\n`replica nope`"),
                "rebuild/agents/openai.yaml": ("false", "true"),
                "variant/agents/openai.yaml": ("$gktlab-replica-variant", "$gktlab-replica"),
                "extract/SKILL.md": ("name: gktlab-replica-extract", "name: gktlab-replica-variant"),
                "capture/SKILL.md": ("realpath", "真实路径"),
                "README.md": ("./rebuild/SKILL.md", "./main/SKILL.md"),
            }
            for name, (old, new) in changes.items():
                path = group / name
                text = path.read_text()
                self.assertIn(old, text, name)
                path.write_text(text.replace(old, new, 1))
            (group / "main/references/unused.md").write_text("# unused")
            with (group / "extract/SKILL.md").open("a") as f:
                f.write("\n" + "很长的一行" * 40 + "\n")
            result = self.lint(group)
            self.assertEqual(result.returncode, 1)
            for word in [
                "unused.md", "missing anchor", "unknown command 'replica nope'",
                "allow_implicit_invocation", "default_prompt", "duplicate", "realpath",
                "README.md: missing rebuild/SKILL.md", "longer than",
            ]:
                self.assertIn(word, result.stdout)

    def test_flow_shows_every_stage(self):
        diagram = (ROOT / "skills/replica/README.md").read_text().split("```mermaid")[1]
        for step in ("立项", "extract", "定范围", "rebuild", "冻结", "variant", "capture"):
            self.assertIn(step, diagram)

    def test_export_explicit(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "replica"
            cmd = [sys.executable, ROOT / "scripts/export-replica.py", root]
            subprocess.run(cmd, check=True)
            self.assertEqual(self.lint(root).returncode, 0, self.lint(root).stdout)
            for entry in root.glob("*/SKILL.md"):
                self.assertIn("disable-model-invocation: true", entry.read_text().split("---")[1])
            self.assertNotEqual(subprocess.run(cmd, capture_output=True, check=False).returncode, 0)


if __name__ == "__main__":
    unittest.main()
