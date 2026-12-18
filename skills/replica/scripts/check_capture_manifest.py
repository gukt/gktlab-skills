#!/usr/bin/env python3
"""Check capture manifests and the files they register, without modifying them. --snapshot saves an independent pre-capture copy."""

import argparse
import json
import posixpath
import re
import sys
from datetime import date, datetime
from pathlib import Path

sys.dont_write_bytecode = True

from probe_media import digest

SOURCES = {"original-device", "original-reference", "project-device", "project-web", "project-editor"}
MEDIA = {".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".webm"}
REQUIRED = ("device", "date", "batch", "captureMethod")
SIMULATOR = re.compile(r"模拟器|模擬器|(?<![a-z])(?:simulator|emulator|simctl|avd)(?![a-z])", re.IGNORECASE)


def check_source(row):
    method = row.get("captureMethod", "")
    simulated = SIMULATOR.search(method) or SIMULATOR.search(row.get("device", ""))
    if simulated and row.get("source") in {"original-device", "project-device"}:
        raise ValueError("simulator/emulator cannot count as device evidence")
    if simulated and row.get("source") == "original-reference" and (
        not SIMULATOR.search(method) or not SIMULATOR.search(str(row.get("limitations", "")))
    ):
        raise ValueError("identify simulator in captureMethod and limitations")


def check_metadata(row):
    for key in REQUIRED:
        if key in row and (not isinstance(row[key], str) or not row[key].strip()):
            raise ValueError(f"expected a nonempty {key}" + (" ID" if key == "batch" else ""))
    check_source(row)
    scenes = row.get("scenes")
    if scenes is not None and (not isinstance(scenes, list) or any(not isinstance(s, str) for s in scenes)):
        raise ValueError("scenes must be an array of strings")
    if "date" in row:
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


def read_rows(manifest):
    rows = json.loads(manifest.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected a nonempty array of capture records")
    return rows


def snapshot(manifest, destination):
    before = manifest.read_bytes()
    check(manifest, audit=True)
    if manifest.read_bytes() != before:
        raise ValueError("manifest changed during snapshot")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as out:
        out.write(before)


def check(manifest, *, previous=None, audit=False):
    root = manifest.parent.resolve()
    legacy = {}
    if previous is not None:
        if audit or manifest.samefile(previous):
            raise ValueError("use a separate pre-capture manifest with --previous")
        for old in read_rows(previous):
            if not isinstance(old, dict) or not isinstance(old.get("file"), str) or old["file"] in legacy:
                raise ValueError("invalid or duplicate file in previous manifest")
            legacy[posixpath.normpath(old["file"])] = old
    rows = read_rows(manifest)
    warnings = {}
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
            name = posixpath.normpath(name)
            if (root / name).is_symlink() or Path(name).suffix.lower() not in MEDIA:
                raise ValueError(f"symlink or unsupported file name: {name}")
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
            if not isinstance(row.get("sha256"), str) or digest(path) != row["sha256"].lower():
                raise ValueError(f"invalid sha256: {name}")
            if (
                "level" in row
                and row["level"] is not None
                and (type(row["level"]) is not int or row["level"] < 1)
            ):
                raise ValueError(f"invalid level: {name}")
            check_metadata(row)
            missing = tuple(key for key in REQUIRED if key not in row)
            if missing:
                old = legacy.get(name)
                unchanged = old is not None and old == row
                if not audit and not unchanged:
                    raise ValueError("missing " + ", ".join(missing))
                warnings.setdefault(missing, []).append(number)
            registered[name] = row["sha256"].lower()
            if row.get("sourceFile") and row.get("sourceSha256"):
                derived.append((number, row["sourceFile"], row["sourceSha256"]))
        except (ValueError, TypeError, OSError, RuntimeError) as error:
            errors.append(f"row {number}: {error}")
    for name in legacy.keys() - registered.keys():
        errors.append(f"previous record removed or invalid: {name}")
    for number, source, sha in derived:
        source = posixpath.normpath(source) if isinstance(source, str) else source
        if source in registered and registered[source] != str(sha).lower():
            errors.append(f"row {number}: sourceSha256 differs from {source}")
    for missing, numbers in warnings.items():
        sample = ", ".join(map(str, numbers[:5]))
        label = "record" if len(numbers) == 1 else "records"
        print(
            f"{manifest}: warning: {len(numbers)} {label} missing {', '.join(missing)} "
            f"(rows {sample}{', ...' if len(numbers) > 5 else ''})",
            file=sys.stderr,
        )
    if errors:
        raise ValueError("\n".join(errors))
    return len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifests", type=Path, nargs="+")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--snapshot", type=Path, help="save a new pre-capture copy; never overwrite")
    mode.add_argument("--previous", type=Path, help="warn on missing metadata only for unchanged old rows")
    mode.add_argument("--audit", action="store_true", help="inventory only; warn on missing metadata")
    args = parser.parse_args()
    if (args.previous or args.snapshot) and len(args.manifests) != 1:
        parser.error("--previous or --snapshot requires exactly one current manifest")
    failed = False
    for manifest in args.manifests:
        try:
            if args.snapshot:
                snapshot(manifest, args.snapshot)
                print(f"snapshot saved: {args.snapshot}")
                continue
            count = check(manifest, previous=args.previous, audit=args.audit)
            print(f"{manifest}: {count} records checked" + (" (audit only)" if args.audit else ""))
        except (OSError, ValueError, RuntimeError) as error:
            print(f"{manifest}: {error}", file=sys.stderr)
            failed = True
    sys.exit(int(failed))


if __name__ == "__main__":
    main()
