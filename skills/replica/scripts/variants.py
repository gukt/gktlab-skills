"""Variant status of each page, one row per (page, variant). Only variant writes it."""

import csv
import hashlib
import io
import json
import re
from pathlib import Path

import check_map
import map_view
from safe_write import locked, publish

FIELDS = ["页面ID", "变体", "状态", "设备", "构建"]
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
            issues.append(f"line {n}: unknown page ID {key}")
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


def page_ids(root):
    base = root / check_map.MAP_DIR
    model, issues = map_view.load(base) if base.is_dir() else (None, [])
    if issues:
        raise ValueError(f"fix the map first: {issues[:3]}")
    return set(model["pages"]) if model else None


def check(root):
    root = Path(root)
    file = root / "docs/replica/variants.tsv"
    ids = page_ids(root)
    if not file.is_file():
        return {"rows": 0, "issues": []}
    result = inspect(file.read_text(encoding="utf-8"), ids)
    return {"rows": len(result["rows"]), "issues": result["issues"]}


def edit(args):
    root = args.root.resolve(strict=True)
    file = root / "docs/replica/variants.tsv"
    row = [args.page, args.variant, args.status, args.device or "—", args.build or "—"]
    with locked(file.parent):
        previous = file.read_bytes() if file.exists() else None
        old_rows = read_rows(previous.decode("utf-8"))[1] if previous else []
        merged = {(r[0], r[1]): r for r in old_rows} | {(row[0], row[1]): row}
        result = dump(sorted(merged.values()))
        issues = inspect(result, page_ids(root) or set())["issues"]
        base = root / check_map.MAP_DIR
        model = map_view.load(base)[0] if base.is_dir() else None
        if args.status != "—" and model and args.page in model["pages"] \
                and (map_view.ignored(model, args.page) or not map_view.released(model, args.page)):
            issues.append(f"{args.page} 还没通、对、像（或已忽略），不能记“{args.status}”")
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
