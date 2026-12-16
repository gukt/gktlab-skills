import hashlib
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/replica/main/scripts"))
from artifact_fingerprint import compare, digest, identity


class Identity(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.package = self.root / "app"
        self.package.write_bytes(b"package")
        (self.root / "config").write_text("A")
        (self.root / "run.py").write_text("one")
        self.spec = {
            "kind": "build",
            "input_version": "1",
            "inputs": ["config"],
            "tools": {"compiler": "1.1"},
            "scripts": ["run.py"],
            "parameters": {"x": 1, "y": 2},
            "format_version": "1",
            "variant": {"product": "prod", "platform": "web", "skin": "s"},
        }
        self.old = self.current()

    def current(self, **kw):
        return identity(dict(self.spec, **kw), self.root, self.package)

    def test_repeatable(self):
        same = self.current(parameters={"y": 2, "x": 1})
        self.assertEqual(self.old, same)
        self.assertEqual(same["artifact_sha256"], hashlib.sha256(b"package").hexdigest())
        self.assertTrue(compare(self.old, same)["reusable"])

    def test_changed_package_same_inputs(self):
        self.package.write_bytes(b"new")
        new = self.current()
        self.assertEqual(self.old["fingerprint"], new["fingerprint"])
        self.assertEqual(compare(self.old, new)["issues"], ["artifact_sha256"])

    def test_changes(self):
        for kw in [
            {"input_version": "2"},
            {"tools": {"compiler": "1.2"}},
            {"parameters": {}},
            {"format_version": "2"},
            {"variant": dict(self.spec["variant"], skin="new")},
        ]:
            with self.subTest(kw=kw):
                self.assertFalse(compare(self.old, self.current(**kw))["reusable"])
        for file in ["run.py", "config"]:
            path = self.root / file
            before = path.read_bytes()
            path.write_text("new")
            self.assertFalse(compare(self.old, self.current())["reusable"])
            path.write_bytes(before)

    def test_incomplete(self):
        for kw in [{"variant": {}}, {"input_version": "不可得"}, {"inputs": []}, {"inputs": ["missing"]}]:
            with self.assertRaises((OSError, ValueError)):
                self.current(**kw)
        self.assertFalse(compare({}, self.old)["reusable"])
        self.package.write_bytes(b"")
        with self.assertRaises(ValueError):
            self.current()

    def test_directory(self):
        folder = self.root / "web"
        folder.mkdir()
        with self.assertRaises(ValueError):
            digest(folder)
        (folder / "a").write_text("abc")
        sha = digest(folder)
        (folder / "a").rename(folder / "b")
        self.assertNotEqual(sha, digest(folder))
        (folder / "other").symlink_to(self.package)
        with self.assertRaises(ValueError):
            digest(folder)
