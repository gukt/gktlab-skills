#!/usr/bin/env python3
"""Check capture manifests and the files they register, without modifying them."""
import argparse
import json
from pathlib import Path
import sys

from media_manifest import digest

SOURCES = {"original-device", "original-reference", "project-device", "project-web", "project-editor"}
MEDIA = {".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".webm"}


def check(manifest):
    root = manifest.parent.resolve()
    rows = json.loads(manifest.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty array of capture records")
    seen = set()
    errors = []
    for number, row in enumerate(rows, 1):
        try:
            if not isinstance(row, dict):
                raise ValueError("expected an object")
            name = row.get("file")
            if (not isinstance(name, str) or not name or Path(name).is_absolute()
                    or "\\" in name or ".." in Path(name).parts):
                raise ValueError("expected a batch-relative file")
            path = (root / name).resolve()
            if not path.is_relative_to(root) or not path.is_file() or path.suffix.lower() not in MEDIA:
                raise ValueError(f"missing, external or unsupported file: {name}")
            if path in seen:
                raise ValueError(f"duplicate file: {name}")
            seen.add(path)
            if not isinstance(row.get("source"), str) or row["source"] not in SOURCES:
                raise ValueError(f"invalid source: {row.get('source')!r}")
            if type(row.get("bytes")) is not int or row["bytes"] <= 0 or row["bytes"] != path.stat().st_size:
                raise ValueError(f"invalid bytes: {name}")
            if digest(path) != row.get("sha256"):
                raise ValueError(f"invalid sha256: {name}")
            if "level" in row and row["level"] is not None and (type(row["level"]) is not int or row["level"] < 1):
                raise ValueError(f"invalid level: {name}")
        except (ValueError, OSError, RuntimeError) as error:
            errors.append(f"row {number}: {error}")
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
