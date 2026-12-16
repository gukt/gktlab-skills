import hashlib
import json
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

GROUP = Path(__file__).resolve().parents[2] / "skills/replica"
sys.path.insert(0, str(GROUP / "playtest/scripts"))
sys.path.insert(0, str(GROUP / "main/scripts"))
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
            "bytes": 3,
            "sha256": hashlib.sha256(b"123").hexdigest(),
        }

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

    def test_batch_metadata(self):
        self.verify([dict(self.row, batch="2026-12-12-01", device="iPhone 13", date="2026-12-12")])
        for invalid in (" ", None, 1):
            with self.assertRaisesRegex(ValueError, "batch ID"):
                self.verify([dict(self.row, batch=invalid)])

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


class Records(unittest.TestCase):
    def test_artifact(self):
        from record_validation import check_records

        row = {
            "path": "old",
            "tier": "R",
            "status": "deleted",
            "produced_by": "tool",
            "inputs": [{"sha256": "a" * 64}],
            "superseded_by": None,
            "used_by": [],
        }
        self.assertFalse(check_records("artifact", row)["issues"])
        self.assertFalse(check_records("artifact", dict(row, inputs="不可得"))["issues"])
        for bad in [{"inputs": [{}]}, {"status": "candidate"}, {"tier": "Z"}, {"tier": "P"}, {"tier": "D"}]:
            self.assertTrue(check_records("artifact", dict(row, **bad))["issues"])

    def test_evidence_is_distinct_from_capture(self):
        from check_capture_manifest import SOURCES
        from record_validation import MEDIA_SOURCE, check_records

        self.assertEqual(SOURCES, set(MEDIA_SOURCE))
        row = {
            "source": "original",
            "grade": "observed",
            "app_version": "2",
            "device_group": "phone",
            "capture_method": "recording",
            "state": "open",
            "action": "go",
            "file": "play.mov",
            "source_time_s": 0,
            "claim": "opened",
            "limitations": [],
        }
        self.assertFalse(check_records("evidence", row)["issues"])
        still = dict(row, source_time_s="不适用", limitations=["单张截图"])
        self.assertFalse(check_records("evidence", still)["issues"])
        for field in (
            "app_version",
            "device_group",
            "capture_method",
            "state",
            "action",
            "file",
            "source_time_s",
        ):
            self.assertTrue(check_records("evidence", dict(row, **{field: None}))["issues"])
        for seconds in (False, -1, float("nan"), "不适用"):
            self.assertTrue(check_records("evidence", dict(row, source_time_s=seconds))["issues"])
        for bad in [{"source": "original-device"}, {"grade": "pass"}]:
            self.assertTrue(check_records("evidence", dict(row, **bad))["issues"])

    def test_gallery_links(self):
        from record_validation import check_records

        row = {
            "id": "A",
            "kind": "level",
            "source": "derived",
            "grade": "derived-from-code",
            "title": "level",
            "path": "1.png",
            "sha256": "a" * 64,
            "links": ["B"],
            "scenes": [],
            "capture_receipt": None,
            "notes": "",
            "tier": "R",
            "status": "active",
            "level_no": 1,
            "config_sha": "c" * 64,
            "render_source": "web",
            "render_version": "2",
            "image_sha": "a" * 64,
            "image_size": [1, 1],
            "mechanics": [],
        }
        self.assertFalse(check_records("gallery", [row, dict(row, id="B", links=[])])["issues"])
        self.assertTrue(check_records("gallery", [row])["issues"])
        self.assertTrue(check_records("gallery", [row, row])["issues"])

    def test_asset(self):
        from record_validation import check_records

        row = {
            "id": "A",
            "path": "file",
            "kind": "image",
            "origin": "generated",
            "status": "candidate",
            "replaced_by": None,
            "used_in": [],
            "retired_reason": "",
            "license_note": "",
            "generation": {"prompt": "p", "seed": 0, "model": "m"},
        }
        self.assertFalse(check_records("asset", row)["issues"])
        for bad in [{"status": "superseded"}, {"generation": None}]:
            self.assertTrue(check_records("asset", dict(row, **bad))["issues"])
