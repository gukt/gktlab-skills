import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

MEDIA = Path(__file__).resolve().parents[2] / "skills/replica/playtest/scripts"


class Media(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def cli(self, script, *args, code=0):
        run = subprocess.run(
            [sys.executable, MEDIA / (script + ".py"), *args],
            cwd=self.root,
            env={**os.environ, "PATH": str(self.root)},
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertNotIn("Traceback", run.stderr)
        self.assertEqual(run.returncode, code, run.stdout + run.stderr)
        return run

    def test_missing_tools_and_invalid_parameters(self):
        for fps in ("0", "-1", "nan", "inf"):
            run = self.cli("suggest_trim", "clip.mov", "--fps", fps, code=2)
            self.assertIn("fps", run.stderr)
        self.assertIn("ff", self.cli("suggest_trim", "clip.mov", code=2).stderr)

    def test_probe_skips_broken_link(self):
        (self.root / "lost.mp4").symlink_to("missing")
        (self.root / "still.png").write_bytes(b"file")
        run = self.cli("probe_media", ".", "--output", "receipts/B1.json")
        self.assertEqual(json.loads(run.stdout)["skipped"], 1)
        self.assertEqual(json.loads(run.stdout)["metadata_unavailable"], 1)
        self.cli("probe_media", ".", "--output", "manifest.json", code=2)

    def test_invalid_duration(self):
        for name, output in [("ffprobe", "echo N/A"), ("ffmpeg", "/bin/cat /dev/null")]:
            path = self.root / name
            path.write_text("#!/bin/sh\n" + output)
            path.chmod(0o700)
        self.assertIn("duration", self.cli("suggest_trim", "clip.mov", code=2).stderr)
