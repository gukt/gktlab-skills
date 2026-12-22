"""Variant status of each path, one row per (path, variant). Only ship writes it."""

import csv
import hashlib
import io
import json
import re
from pathlib import Path

import paths
from safe_write import locked, publish

FIELDS = ["路径ID", "变体", "状态", "设备", "构建"]
STATES = ("—", "已构建", "真机已验证")
VARIANT = re.compile(r"^(baseline|iaa|premium|iap)-[a-z][a-z0-9]*(-[a-z0-9]+)*$")


def read_rows(content):
    reader = csv.reader(io.StringIO(content.removeprefix("\ufeff"), newline=""), delimiter="\t", strict=True)
    rows = list(reader)
    return (rows[0] if rows else []), [r for r in rows[1:] if any(c.strip() for c in r)]


def dump(rows):
    out = io.StringIO(newline="")
    writer = csv.writer(out, delimiter="\t", lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(rows)
    return out.getvalue()


def write_rows(path, rows):
    """Upsert (path, variant) rows, creating the file when missing."""
    existing = []
    if path.exists():
        _, existing = read_rows(path.read_text(encoding="utf-8"))
    merged = {(r[0], r[1]): r for r in existing}
    merged.update({(r[0], r[1]): list(r) for r in rows})
    path.write_text(dump(sorted(merged.values())), encoding="utf-8")


def inspect(content, known_ids=None):
    issues = []
    names, rows = read_rows(content)
    if names != FIELDS:
        return {"issues": [f"invalid header: columns are fixed, expected {FIELDS}"], "rows": []}
    seen = set()
    for n, row in enumerate(rows, 2):
        if len(row) != len(FIELDS):
            issues.append(f"line {n}: expected {len(FIELDS)} columns")
            continue
        key, variant, state, device, build = row
        if known_ids is not None and key not in known_ids:
            issues.append(f"line {n}: unknown path ID {key}")
        if not VARIANT.fullmatch(variant):
            issues.append(f"line {n}: invalid variant {variant!r}, use <product>-<target>[-<skin>]")
        if state not in STATES:
            issues.append(f"line {n}: invalid 状态 {state!r}")
        if state == "真机已验证" and (device in ("", "—") or build in ("", "—")):
            issues.append(f"line {n}: 真机已验证 requires 设备 and 构建")
        if (key, variant) in seen:
            issues.append(f"line {n}: duplicate {key} × {variant}")
        seen.add((key, variant))
    return {"issues": issues, "rows": rows}


def check(root):
    root = Path(root)
    file = root / "docs/replica/variants.tsv"
    table = root / "docs/replica/interaction-paths.tsv"
    ids = set(paths.inspect(table.read_text(encoding="utf-8"))["paths"]) if table.is_file() else None
    if not file.is_file():
        return {"rows": 0, "issues": []}
    result = inspect(file.read_text(encoding="utf-8"), ids)
    return {"rows": len(result["rows"]), "issues": result["issues"]}


def edit(args):
    root = args.root.resolve(strict=True)
    file = root / "docs/replica/variants.tsv"
    row = [args.path, args.variant, args.status, args.device or "—", args.build or "—"]
    with locked(file.parent):
        previous = file.read_bytes() if file.exists() else None
        old_rows = read_rows(previous.decode("utf-8"))[1] if previous else []
        merged = {(r[0], r[1]): r for r in old_rows} | {(row[0], row[1]): row}
        result = dump(sorted(merged.values()))
        ids = set(paths.inspect((root / "docs/replica/interaction-paths.tsv").read_text(encoding="utf-8"))["paths"])
        issues = inspect(result, ids)["issues"]
        plan = hashlib.sha256(json.dumps([str(file), hashlib.sha256(previous or b"").hexdigest(), row],
                                         ensure_ascii=False).encode()).hexdigest()
        if args.apply is None:
            return {"plan_sha256": plan, "row": row, "issues": issues}
        if args.apply != plan:
            raise ValueError("stale or wrong --apply, preview again")
        if issues:
            raise ValueError(f"edit would leave variants.tsv invalid: {issues[:3]}")
        publish(file, result.encode(), previous=previous)
        return {"applied": True, "issues": []}
