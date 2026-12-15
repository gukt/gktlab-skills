#!/usr/bin/env python3
"""Check capture manifests and the files they register, without modifying them."""

import argparse
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path

sys.dont_write_bytecode = True

from media_manifest import digest

SOURCES = {"original-device", "original-reference", "project-device", "project-web", "project-editor"}
MEDIA = {".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".webm"}


def check_metadata(row):
    if "batch" in row and (not isinstance(row["batch"], str) or not row["batch"].strip()):
        raise ValueError("expected a nonempty batch ID")
    scenes = row.get("scenes")
    if scenes is not None and (not isinstance(scenes, list) or any(not isinstance(s, str) for s in scenes)):
        raise ValueError("scenes must be an array of strings")
    if row.get("date") is not None:
        try:
            if date.fromisoformat(row["date"]).isoformat() != row["date"]:
                raise ValueError
        except (ValueError, TypeError):
            raise ValueError("invalid date (YYYY-MM-DD)") from None
    stamp = row.get("capturedAt")
    if stamp is not None:
        try:
            if not isinstance(stamp, str):
                raise TypeError
            if stamp.endswith("Z"):
                stamp = stamp[:-1] + "+00:00"
            if datetime.fromisoformat(stamp).utcoffset() is None:
                raise ValueError
        except (ValueError, TypeError, OverflowError):
            raise ValueError("expected capturedAt with timezone (ISO 8601)") from None
    source = row.get("sourceFile")
    if source is not None and (not isinstance(source, str) or not source.strip()):
        raise ValueError("invalid sourceFile")
    sha = row.get("sourceSha256")
    if sha is not None and (not isinstance(sha, str) or not re.fullmatch("[a-fA-F0-9]{64}", sha)):
        raise ValueError("invalid sourceSha256")


def unique_fields(pairs):
    record = dict(pairs)
    if len(record) != len(pairs):
        raise ValueError("duplicate JSON field in capture manifest")
    return record


def check(manifest):
    root = manifest.parent.resolve()
    rows = json.loads(manifest.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty array of capture records")
    seen = set()
    errors = []
    registered = {}
    derived = []
    for number, row in enumerate(rows, 1):
        try:
            if not isinstance(row, dict):
                raise TypeError("expected an object")
            name = row.get("file")
            if (
                not isinstance(name, str)
                or not name
                or Path(name).is_absolute()
                or "\\" in name
                or ".." in Path(name).parts
            ):
                raise ValueError("expected a device-relative file")
            path = (root / name).resolve()
            if not path.is_relative_to(root) or not path.is_file() or path.suffix.lower() not in MEDIA:
                raise ValueError(f"missing, external or unsupported file: {name}")
            if path in seen:
                raise ValueError(f"duplicate file: {name}")
            seen.add(path)
            if not isinstance(row.get("source"), str) or row["source"] not in SOURCES:
                raise ValueError(f"invalid source: {row.get('source')!r}")
            if (
                type(row.get("bytes")) is not int
                or row["bytes"] <= 0
                or row["bytes"] != path.stat().st_size
            ):
                raise ValueError(f"invalid bytes: {name}")
            if digest(path) != row.get("sha256"):
                raise ValueError(f"invalid sha256: {name}")
            if (
                "level" in row
                and row["level"] is not None
                and (type(row["level"]) is not int or row["level"] < 1)
            ):
                raise ValueError(f"invalid level: {name}")
            check_metadata(row)
            registered[name] = row["sha256"]
            if row.get("sourceFile") and row.get("sourceSha256"):
                derived.append((number, row["sourceFile"], row["sourceSha256"]))
        except (ValueError, TypeError, OSError, RuntimeError) as error:
            errors.append(f"row {number}: {error}")
    for number, source, sha in derived:
        if source in registered and registered[source] != sha.lower():
            errors.append(f"row {number}: sourceSha256 differs from {source}")
    if errors:
        raise ValueError("\n".join(errors))
    return len(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifests", type=Path, nargs="+")
    failed = False
    for manifest in parser.parse_args().manifests:
        try:
            print(f"{manifest}: {check(manifest)} records OK")
        except (OSError, ValueError, RuntimeError) as error:
            print(f"{manifest}: {error}", file=sys.stderr)
            failed = True
    sys.exit(int(failed))
