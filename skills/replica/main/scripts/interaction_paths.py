"""Read TSV, CSV and legacy Markdown path tables. Never infer approval or capture completeness from prose."""

import hashlib
import re

import interaction_path_csv
import legacy_path_blocks
from legacy_path_blocks import cites, state
from record_validation import text

COLUMNS = ["ID", "交互路径", "前置条件", "采集", "实现", "可一键到达", "精修", "证据", "批次"]
STATES = {
    "采集": ("待采集", "已采集"),
    "实现": ("未实现", "已实现", "基准验收"),
    "精修": ("待精修", "精修中", "已通过", "已跳过", "不适用"),
    "可一键到达": ("是", "否", "不可达"),
    "平台": ("—", "平台已构建", "真机已验证"),
    "回归": ("未验", "待回归", "已回归", "已移除"),
}
BASIS = {
    "已通过": "report",
    "已跳过": "skip_decision",
    "不适用": "no_visual_reason",
    "已精修": "report",
    "不做": "skip_decision",
}


def cells(line):
    return [
        s.strip().replace(r"\|", "|")
        for s in re.split(r"(?<!\\)\|", line.strip().removeprefix("|").removesuffix("|"))
    ]


def rows(content, issues, variants, headers=None):
    headings = None
    found = False
    fence = None
    lines = content.splitlines()
    for start, end in legacy_path_blocks.section(lines):
        if found:
            issues.append("multiple path lists")
        found = True
        entries = legacy_path_blocks.parse(lines, start, end, issues)
        cols = list(legacy_path_blocks.FIELDS)
        for _, row in entries:
            cols.extend(k for k in row if k not in cols)
        if headers is not None:
            headers.append((start + 1, cols))
        for n, row in entries:
            for name in cols:
                if name.endswith(("·平台", "·回归")):
                    pair = name[:-2] + ("回归" if name.endswith("平台") else "平台")
                    if name not in row or pair not in row:
                        issues.append(f"line {n}: incomplete variant {name}")
            yield n, row
    has_list = found
    for n, line in enumerate(lines, 1):
        if line.strip().startswith(("```", "~~~")):
            fence = None if fence == line.strip()[:3] else fence or line.strip()[:3]
            headings = None
            continue
        if fence or "|" not in line:
            headings = None
            continue
        values = cells(line)
        if n < len(lines) and "|" in lines[n] and all(re.fullmatch(":?-+:?", s) for s in cells(lines[n])):
            headings = None
            if "ID" in values and ("交互路径" in values or "状态" in values or "实现" in values):
                if has_list:
                    issues.append("mixed path formats")
                found = True
                headings = values
                if headers is not None:
                    headers.append((n, values))
                if len(set(values)) != len(values) or len(cells(lines[n])) != len(values):
                    issues.append(f"line {n}: invalid header")
                if "状态" not in values:
                    missing = [key for key in COLUMNS if key not in values]
                    if missing:
                        issues.append(f"line {n}: missing {missing}")
                for key in values:
                    if key.endswith(("·平台", "·回归")):
                        pair = key[:-2] + ("回归" if key.endswith("平台") else "平台")
                        if pair not in values:
                            variants.append(f"line {n}: missing {pair}")
            continue
        if headings is None or all(re.fullmatch(":?-+:?", s) for s in values):
            continue
        if len(values) != len(headings):
            issues.append(f"line {n}: expected {len(headings)} columns")
            continue
        yield n, dict(zip(headings, values))
    if not found:
        issues.append("missing path table")


def old_status(value, choices):
    # Only map explicit status tokens. Leave mixed or conflicting narratives pending.
    if legacy_path_blocks.REVOKED.search(value):
        return None
    pieces = re.split(r"[、,，;；/]|<br\s*/?>", value)
    found = {state(piece, choices) for piece in pieces} - {None}
    return next(iter(found)) if len(found) == 1 else None


def evidence_of(row):
    return row.get("动态证据", row.get("证据", row.get("证据与缺口", "")))


def inspect_table(content, *, headers=None, positions=None, delimiter=None):
    issues = []
    paths = {}
    row_issues = {}
    variants = []
    source = (
        interaction_path_csv.read(content, issues, headers, delimiter)
        if delimiter
        else rows(content, issues, variants, headers)
    )
    for n, row in source:
        key = row["ID"]
        if not text(key) or key in paths:
            issues.append(f"line {n}: missing or duplicate ID {key}")
            continue
        if positions is not None:
            positions[key] = n
        local = []
        legacy = "状态" in row
        if not text(row.get("交互路径")):
            local.append(f"{key}: missing 交互路径")
        values = {}
        for name, value in row.items():
            if name.endswith(("·平台", "·回归")):
                if not state(value, STATES[name.split("·")[-1]]):
                    variants.append(f"{key}: invalid {name} {value}")
                continue
            column = name
            if column not in COLUMNS or column not in STATES:
                continue
            choices = STATES[column]
            if column == "可一键到达" and "旧状态" in row:
                choices += ("旧表未记录",)
            if column == "精修" and (legacy or value in ("已精修", "不做", "待复核", "未做")):
                choices += ("已精修", "不做", "待复核", "未做")
            values[name] = state(value, choices)
            if not values[name] and not (legacy and not value):
                local.append(f"{key}: invalid {name} {value}")
        status = row.get("状态", "")
        impl = values.get("实现") or old_status(status, STATES["实现"]) or "未实现"
        polish = values.get("精修") or old_status(status, ("已精修", "不做")) or "待精修"
        capture = values.get("采集") or "待采集"
        evidence = evidence_of(row)
        if capture == "已采集" and (not text(evidence) or evidence == "待采集"):
            local.append(f"{key}: missing 证据")
        console = values.get("可一键到达")
        if console == "不可达" and not text(row["可一键到达"].split("不可达", 1)[1].strip("（）()：: ")):
            local.append(f"{key}: missing 不可达 reason")
        if local:
            row_issues[key] = local
        paths[key] = {
            "legacy": legacy,
            "implementation": impl,
            "capture": capture,
            "polish": polish if polish in STATES["精修"] else "待精修",
            "legacy_polish": polish if polish in ("已精修", "不做") else None,
            "supplement": any(
                "需补采" in row.get(col, "") for col in ("采集", "实现", "精修", "状态", "缺口")
            ),
            "console": console,
            "cells": row,
        }
    return {
        "table_sha256": hashlib.sha256(content.encode()).hexdigest(),
        "paths": paths,
        "progress": {
            name: sum(state(p["cells"].get(name, ""), done) is not None for p in paths.values())
            for name, done in legacy_path_blocks.DONE.items()
        }
        | {"总数": len(paths)},
        "structural": issues,
        "row_issues": row_issues,
        "issues": issues + variants + [v for group in row_issues.values() for v in group],
    }


def freeze(table, review):
    """Check only the explicit baseline scope against the supplied review facts."""
    if not isinstance(review, dict):
        raise TypeError("expected review object")
    issues = list(table["structural"])
    ready = []
    scope = review.get("paths")
    if not isinstance(scope, dict) or not scope:
        issues.append("missing baseline path scope")
        scope = {}
    outside = sorted(table["paths"].keys() - scope.keys())
    if "excluded" in review:
        excluded = review["excluded"]
        if (
            not isinstance(excluded, dict)
            or sorted(excluded) != outside
            or not all(map(text, excluded.values()))
        ):
            issues.append("review all excluded paths against the scope ADR")
    ids = review.get("evidence_ids", [])
    if not isinstance(ids, list) or not all(map(text, ids)):
        issues.append("invalid evidence_ids")
        ids = []
    if not text(review.get("adr")):
        issues.append("missing scope ADR")
    for field in ("scope_complete", "mechanics", "console"):
        if review.get(field) is not True:
            issues.append(f"unverified: {field}")
    for field in ("levels_playable", "level_counts"):
        if text(review.get("no_levels_reason")) and field not in review:
            continue
        if review.get(field) is not True:
            issues.append(f"unverified: {field}")
    if review.get("table_sha256") != table["table_sha256"]:
        issues.append("stale or missing table_sha256")
    if not table["structural"] and review.get("table_sha256") == table["table_sha256"]:
        for key, facts in scope.items():
            path = table["paths"].get(key)
            if not path or not isinstance(facts, dict):
                issues.append(f"{key}: missing path or review")
                continue
            if key in table["row_issues"]:
                issues.extend(table["row_issues"][key])
                continue
            row = path["cells"]
            basis = BASIS.get(path["legacy_polish"] or path["polish"])
            if path["implementation"] != "基准验收":
                issues.append(f"{key}: implement / 基准验收")
            elif not basis or not text(facts.get(basis)):
                issues.append(f"{key}: ui-polish / {basis or '待精修'}")
            elif not path["legacy_polish"] and not cites(
                row["精修"].split(path["polish"], 1)[-1], facts[basis]
            ):
                issues.append(f"{key}: ui-polish / missing basis in 精修")
            else:
                ready.append(key)
            if path["supplement"] and not text(facts.get("optional_gap_basis")):
                issues.append(f"{key}: 需补采 / 复查是否影响必过项")
            if facts.get("capture_required") is True:
                ref = facts.get("capture_verified")
                if (
                    not text(ref)
                    or ("evidence_ids" in review and ref not in ids)
                    or ("采集" in row and path["capture"] != "已采集")
                    or not cites(evidence_of(row), ref)
                ):
                    issues.append(f"{key}: playtest / required evidence")
            elif facts.get("capture_required") is not False:
                issues.append(f"{key}: confirm capture requirement")
            if path["console"] == "否" or (
                path["console"] != "是" and not text(facts.get("console_verified"))
            ):
                issues.append(f"{key}: implement / console coverage or review 不可达")
    return {
        "eligible": not issues,
        "scope": list(scope),
        "outside_scope": outside,
        "ready": ready,
        "issues": issues,
    }
