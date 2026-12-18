import hashlib
import json
import sys
import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory

GROUP = Path(__file__).resolve().parents[2] / "skills/replica"
sys.path.insert(0, str(GROUP / "scripts"))
from check_capture_manifest import check


class Captures(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        self.manifest = root / "manifest.json"
        (root / "a.png").write_bytes(b"123")
        self.row = {
            "file": "a.png",
            "source": "original-device",
            "device": "iPhone 13",
            "date": "2026-12-12",
            "batch": "B1",
            "captureMethod": "iPhone Mirroring / ScreenCaptureKit",
            "bytes": 3,
            "sha256": hashlib.sha256(b"123").hexdigest(),
        }

    def test_snapshot(self):
        from check_capture_manifest import snapshot
        self.verify([self.row])
        old = self.manifest.parent / "session" / "previous.json"
        snapshot(self.manifest, old)
        self.assertEqual(self.manifest.read_bytes(), old.read_bytes())
        with self.assertRaises(FileExistsError):
            snapshot(self.manifest, old)
        self.manifest.write_text(json.dumps([dict(self.row, file="other.png")]))
        with self.assertRaisesRegex(ValueError, "removed"):
            check(self.manifest, previous=old)

    def verify(self, rows):
        self.manifest.write_text(json.dumps(rows))
        return check(self.manifest)

    def test_minimal_and_extended(self):
        self.assertEqual(self.verify([self.row]), 1)
        for stamp in ["2024-02-29T12:55:00Z", "2024-02-29T12:55:00+08:00"]:
            self.verify(
                [
                    dict(
                        self.row,
                        scenes=["home"],
                        date="2024-02-29",
                        capturedAt=stamp,
                        sourceFile="old.png",
                        sourceSha256=self.row["sha256"],
                        level=None,
                        custom=4,
                    )
                ]
            )

    def test_paths_and_hashes_are_normalised(self):
        self.assertEqual(self.verify([dict(self.row, file="./a.png", sha256=self.row["sha256"].upper())]), 1)
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.verify([self.row, dict(self.row, file="./a.png")])

    def test_symlink_and_name_suffix_rejected(self):
        root = self.manifest.parent
        (root / "link.png").symlink_to(root / "a.png")
        (root / "notes.txt").write_bytes(b"123")
        for name in ("link.png", "notes.txt"):
            with self.subTest(name), self.assertRaisesRegex(ValueError, "symlink or unsupported"):
                self.verify([dict(self.row, file=name)])

    def test_batch_metadata(self):
        self.verify([dict(self.row, batch="2026-12-12-01", device="iPhone 13", date="2026-12-12")])
        for invalid in (" ", None, 1):
            with self.assertRaisesRegex(ValueError, "batch ID"):
                self.verify([dict(self.row, batch=invalid)])

    def test_new_metadata_required(self):
        for field in ("device", "date", "batch", "captureMethod"):
            bad = self.row.copy()
            del bad[field]
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                self.verify([bad])
            for value in (" ", None, 12):
                with self.subTest(field=field, value=value), self.assertRaisesRegex(ValueError, field):
                    self.verify([dict(self.row, **{field: value})])

    def test_previous_only_relaxes_unchanged_rows(self):
        old = self.row.copy()
        del old["batch"]
        previous = self.manifest.with_name("previous.json")
        previous.write_text(json.dumps([old]))
        (self.manifest.parent / "b.png").write_bytes(b"123")
        new = dict(self.row, file="b.png")
        self.manifest.write_text(json.dumps([new, old]))
        warnings = StringIO()
        with redirect_stderr(warnings):
            self.assertEqual(check(self.manifest, previous=previous), 2)
        self.assertIn("1 record missing batch", warnings.getvalue())
        for bad in [dict(old, file="b.png"), dict(old, source="original-reference")]:
            self.manifest.write_text(json.dumps([bad]))
            with self.assertRaisesRegex(ValueError, "missing batch"):
                check(self.manifest, previous=previous)
        with self.assertRaisesRegex(ValueError, "separate"):
            check(self.manifest, previous=self.manifest)

    def test_audit_is_read_only_and_still_checks_hashes(self):
        row = {k: v for k, v in self.row.items() if k not in ("date", "device", "batch", "captureMethod")}
        self.manifest.write_text(json.dumps([row]))
        before = self.manifest.read_bytes()
        warnings = StringIO()
        with redirect_stderr(warnings):
            self.assertEqual(check(self.manifest, audit=True), 1)
        self.assertIn("device, date, batch, captureMethod", warnings.getvalue())
        self.assertEqual(before, self.manifest.read_bytes())
        (self.manifest.parent / "a.png").write_bytes(b"456")
        with self.assertRaisesRegex(ValueError, "sha256"):
            check(self.manifest, audit=True)

    def test_simulator_source_and_limitations(self):
        for field, value in [("device", "iOS Simulator"), ("captureMethod", "xcrun simctl"),
                             ("device", "emulator-5554"), ("captureMethod", "安卓模拟器")]:
            for source in ("original-device", "project-device"):
                self.manifest.write_text(json.dumps([dict(self.row, source=source, **{field: value})]))
                for audit in (True, False):
                    with self.subTest(value=value, source=source, audit=audit), self.assertRaisesRegex(
                        ValueError, "simulator"
                    ):
                        check(self.manifest, audit=audit)
        row = dict(self.row, source="original-reference", captureMethod="iOS Simulator")
        with self.assertRaisesRegex(ValueError, "limitations"):
            self.verify([row])
        self.assertEqual(self.verify([dict(row, limitations="模拟器截图，未验真机")]), 1)

    def test_duplicate_source(self):
        self.manifest.write_text('[{"source":"demo","source":"original-device"}]')
        with self.assertRaisesRegex(ValueError, "duplicate"):
            check(self.manifest)

    def test_bad_optional_metadata(self):
        for field, value in [
            ("date", "2026-02-31"),
            ("scenes", "home"),
            ("scenes", [2]),
            ("capturedAt", "2024-01-01T11:22:33"),
            ("sourceSha256", "foo"),
        ]:
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                self.verify([dict(self.row, **{field: value})])

    def test_derived_media_hash_matches_registered_source(self):
        (self.manifest.parent / "b.png").write_bytes(b"123")
        derived = dict(self.row, file="b.png", sourceFile="a.png", sourceSha256=self.row["sha256"])
        self.verify([derived, self.row])
        with self.assertRaisesRegex(ValueError, "sourceSha256"):
            self.verify([dict(derived, sourceSha256="0" * 64), self.row])

    def test_existing_checks(self):
        for rows in [[], [self.row, self.row]] + [
            [dict(self.row, **item)]
            for item in [
                {"file": "../a.png"},
                {"source": "derived"},
                {"bytes": 2},
                {"level": True},
                {"sha256": "0" * 64},
            ]
        ]:
            with self.assertRaises(ValueError):
                self.verify(rows)
