"""Preview path edits against the original bytes. Only explicit apply may replace a table."""

import difflib
import hashlib
import re
from contextlib import nullcontext

import interaction_path_csv
import legacy_path_blocks
from artifact_fingerprint import canonical, compare, identity, variant_key
from file_operations import assignments, locked, publish
from interaction_paths import COLUMNS, STATES, cells, cites, inspect_table, state
from record_validation import read_json, text

OWNED = {
    "implement": {"静态线索", "运行入口", "实现证据", "交互路径", "前置条件", "批次", "实现", "可一键到达"},
    "playtest": {"采集", "证据", "动态证据"},
    "ui-polish": {"精修"},
}
CHANGE_ROLES = {
    "main",
    "build",
    "implement",
    "platform-adapt",
    "platform-polish",
    "reskin-swap",
    "iaa-design",
    "iaa-implement",
    "ui-polish",
}


def safe(value):
    if (
        not isinstance(value, str)
        or not value.strip()
        or value.splitlines() != [value]
        or "|" in value
        or value.endswith("\\")
    ):
        raise ValueError(f"invalid cell: {value!r}")
    return value


def render(values, original):
    end = original[len(original.rstrip("\r\n")) :]
    return "| " + " | ".join(v.replace("|", r"\|") for v in values) + " |" + end


def patch(line, row, changes):
    """Preserve unrelated cells byte for byte, including padding and escaped pipes."""
    chunks = re.split(r"(?<!\\)\|", line)
    offset = int(not chunks[0].strip())
    for name, value in changes.items():
        if row[name] == value:
            continue
        i = list(row).index(name) + offset
        raw = chunks[i]
        start = len(raw) - len(raw.lstrip(" \t"))
        chunks[i] = (
            raw[:start]
            + value.replace("|", r"\|")
            + (raw[len(raw.rstrip()) :] if raw.strip() else raw[start:])
        )
    return "|".join(chunks)


def extend(lines, info, positions, header, args, listed):
    n, cols = header
    if "状态" in cols:
        raise ValueError("extend only split tables")
    if args.init_variant:
        variant = safe(args.init_variant)
        pair = [variant + "·平台", variant + "·回归"]
        if (
            args.actor not in ("main", "platform-adapt")
            or set(pair) & set(cols)
            or args.id not in positions
            or args.add
            or (args.set and not set(pair) & assignments(args.set).keys())
            or (not args.set and args.actor != "main")
        ):
            raise ValueError("expected new variant and matching owner")
        cols = cols + pair
        if listed:
            for item in info["paths"].values():
                item["cells"].update(dict(zip(pair, ["—", "未验"])))
        else:
            lines[n - 1] = render(cols, lines[n - 1])
            lines[n] = render(cells(lines[n]) + ["---", "---"], lines[n])
            for key, num in positions.items():
                lines[num - 1] = render([*info["paths"][key]["cells"].values(), "—", "未验"], lines[num - 1])
    if args.add:
        if (
            args.id in positions
            or args.actor not in ("implement", "main", "setup")
            or not text(args.id)
            or args.id != args.id.strip()
            or " · " in args.id
        ):
            raise ValueError("expected new ID and table owner")
        initial = {
            "ID": safe(args.id),
            "采集": "待采集",
            "实现": "未实现",
            "可一键到达": "否",
            "精修": "待精修",
        }
        changes = assignments(args.set)
        if not text(changes.get("交互路径")) or changes.keys() - (
            {"交互路径", "前置条件", "批次", "静态线索"} & set(cols)
        ):
            raise ValueError("supply 交互路径 and optional 前置条件, 批次, 静态线索")
        initial.update({k: safe(v) for k, v in changes.items()})
        if listed:
            info["paths"][args.id] = {
                "cells": {
                    k: initial.get(k, "未验" if k.endswith("·回归") else "—")
                    for k in cols
                    if k in legacy_path_blocks.FIELDS or k.endswith(("·平台", "·回归"))
                }
            }
            return
        end = max(positions.values(), default=n + 1)
        nl = "\r\n" if lines[n - 1].endswith("\r\n") else "\n"
        if not lines[end - 1].endswith("\n"):
            lines[end - 1] += nl
        lines.insert(end, render([initial.get(k, "未验" if k.endswith("·回归") else "—") for k in cols], nl))


def gaps(value):
    return {s.strip(" ：:，,；;（(") for s in re.findall(r"需补采((?:(?!需补采)[^）)])*)", value)}


def regression(args, name, value, row):
    if not args.spec or not args.artifact or not args.scope:
        raise ValueError("regression needs --spec, --artifact and --scope")
    receipt = read_json(args.receipt)
    current = identity(read_json(args.spec), args.spec.parent, args.artifact)
    variant = name.removesuffix("·回归")
    if (
        current["kind"] != "build"
        or not isinstance(receipt, dict)
        or receipt.get("column") != variant
        or receipt.get("id") != args.id
        or receipt.get("result") != value
        or not compare(receipt.get("build"), current)["reusable"]
    ):
        raise ValueError("wrong regression scope, result or build")
    scope = read_json(args.scope)
    if not isinstance(scope, dict) or scope.get("variant") != current["variant"]:
        raise ValueError("wrong target variant")
    paths = scope.get("paths")
    rule = paths.get(args.id) if isinstance(paths, dict) else None
    expected = variant_key(current["variant"])
    if "legacy_column" in scope and variant.count("-") != 2:
        expected = scope["legacy_column"]
    if variant != expected or not isinstance(rule, dict):
        raise ValueError("unknown column or path for this variant")
    required = rule.get("checks")
    if not isinstance(required, list) or not required or not all(map(text, required)):
        raise ValueError("declare required checks for this path")
    if receipt.get("gaps") != []:
        raise ValueError("list blocking gaps; resolve all before acceptance")
    gap = row.get("缺口", "").strip()
    if (
        gap not in ("", "—", "-") or any("需补采" in row.get(k, "") for k in ("采集", "实现", "精修", "状态"))
    ) and not text(rule.get("optional_gap_basis")):
        raise ValueError("review outstanding path gaps")
    checks = receipt.get("checks")
    if (
        not isinstance(checks, dict)
        or not set(required) <= checks.keys()
        or not all(text(k) and v is True for k, v in checks.items())
    ):
        raise ValueError("missing or failed regression checks")
    if value == "已移除":
        if (
            rule.get("decision") != receipt.get("decision")
            or not text(receipt.get("decision"))
            or not {"入口", "返回", "奖励", "存档"} <= checks.keys()
        ):
            raise ValueError("missing removal decision or checks")
    else:
        level = receipt.get("platform")
        if "decision" in rule or level != rule.get("platform"):
            raise ValueError("unexpected path or platform status")
        if type(rule.get("ads")) is not bool or (rule["ads"] and receipt.get("ads") != "real"):
            raise ValueError("declare ad applicability and verify real integration when required")
        if receipt.get("ads") not in (None, "real", "不适用"):
            raise ValueError("pending ad integration")
        if level == "不适用":
            if not text(receipt.get("reason")):
                raise ValueError("missing platform exemption reason")
        elif (
            level not in ("平台已构建", "真机已验证")
            or state(row[variant + "·平台"], STATES["平台"]) != level
        ):
            raise ValueError("missing or inconsistent platform verification")
    return hashlib.sha256(canonical([scope, receipt])).hexdigest()


def update_requests(old, value, actor, receipt):
    # Each writer replaces only its own list. Keep unassigned historical notes intact.
    if actor not in ("implement", "ui-polish"):
        raise ValueError("only requesters may review gaps")
    entries = [] if old in ("", "—") else old.split("；")
    prefix = actor + " "
    own = [item for item in entries if item.startswith(prefix + "需补采 ")]
    new = [] if value == "—" else list(dict.fromkeys(value.split("；")))
    if any(not item.startswith("需补采 ") or not text(item[4:]) for item in new):
        raise ValueError("expected 需补采 reason, separated by ；")
    requested = [prefix + item for item in new]
    if set(own) - set(requested) and not text(receipt):
        raise ValueError("removing a request requires --receipt")
    if not requested and not own and entries:
        raise ValueError("no matching request, review legacy notes manually")
    if own == requested:
        return old
    return "；".join([item for item in entries if item not in own] + requested) or "—"


def update(lines, info, positions, args):
    if args.id not in positions:
        raise ValueError("unknown path ID")
    item = info["paths"][args.id]
    row = item["cells"]
    changes = assignments(args.set)
    if interaction_path_csv.delimiter(args.table) and "直达" in changes:
        if "可一键到达" in changes:
            raise ValueError("duplicate 直达")
        changes["可一键到达"] = changes.pop("直达")
    if not changes:
        raise ValueError("expected --set column=value")
    receipt_sha = None
    for name, value in changes.items():
        safe(value)
        if interaction_path_csv.delimiter(args.table) and name == "缺口":
            changes[name] = update_requests(row.setdefault(name, "—"), value, args.actor, args.receipt)
            continue
        if name not in row:
            raise ValueError(f"missing column {name}")
        if name.endswith(("·平台", "·回归")):
            phase = name.split("·")[-1]
            allowed = {"platform-adapt": "平台已构建", "platform-polish": "真机已验证"}
            if phase == "平台":
                if not text(args.product_plan) and (
                    item["implementation"] != "基准验收"
                    or item["polish"] not in ("已通过", "已跳过", "不适用")
                    or not text(row["精修"].split(item["polish"], 1)[1].strip(" *`：:（）()"))
                ):
                    raise ValueError("path not released or missing confirmed variant plan")
                valid = args.actor in allowed and value == allowed[args.actor]
                if value == "真机已验证" and state(row[name], STATES[phase]) not in (
                    "平台已构建",
                    "真机已验证",
                ):
                    raise ValueError("verify layout before device acceptance")
            else:
                valid = args.actor == "main" and value in ("已回归", "已移除")
            if not valid or not text(args.receipt):
                raise ValueError("wrong role or missing --receipt for variant")
            if phase == "回归":
                receipt_sha = regression(args, name, value, row)
        elif name not in OWNED.get(args.actor, set()):
            raise ValueError(f"{args.actor} cannot update {name}")
        elif name in ("证据", "动态证据", "静态线索", "实现证据"):
            if not text(value) or value == "待采集":
                raise ValueError("expected evidence")
            if text(row[name]) and row[name] != "待采集":
                changes[name] = row[name] if cites(row[name], value) else row[name] + "、" + value
        elif name == "精修":
            status = state(value, STATES[name])
            if not status:
                raise ValueError("use a current polish status")
            if status in ("已通过", "已跳过", "不适用") and not text(
                value.split(status, 1)[1].strip(" *`：:（）()")
            ):
                raise ValueError("missing report, skip decision or reason")
        if name in ("实现", "精修"):
            pending = gaps(value)
            if any(not text(gap.strip(" *`")) for gap in pending):
                raise ValueError("describe missing capture after 需补采")
            if gaps(row[name]) - pending and not text(args.receipt):
                raise ValueError("clearing 需补采 requires a recheck receipt")
    index = positions[args.id] - 1
    changed = any(row[k] != v for k, v in changes.items())
    if "original" in item:
        row.update(changes)
    else:
        lines[index] = patch(lines[index], row, changes)
    if args.receipt and (changed or any(k.endswith(("·平台", "·回归")) for k in changes)):
        plan = " " + safe(args.product_plan) if args.product_plan else ""
        entry = f"{args.id} {args.actor} {'、'.join(changes)} {safe(args.receipt)}{plan}"
        if receipt_sha:
            entry += f" sha256={receipt_sha}"
        if changed or not any(line.rstrip() == "- " + entry for line in lines):
            return [(args.id, entry)]
    return []


def migrate(lines, info, positions, header, args):
    if args.actor not in ("setup", "main"):
        raise ValueError("migration requires setup or main")
    n, columns = header
    proof = read_json(args.review) if args.review else {}
    if args.review and (not isinstance(proof, dict) or proof.get("table_sha256") != info["table_sha256"]):
        raise ValueError("stale migration review")
    facts = proof.get("paths", {})
    if not isinstance(facts, dict) or facts.keys() - positions.keys():
        raise ValueError("unknown migration path")
    if "状态" not in columns:
        return facts
    # Retain historical fields, including unverified conclusions, for later review.
    rename = {"状态": "旧状态"}
    if any(
        p["legacy_polish"] or p["cells"].get("精修") in ("待复核", "未做") for p in info["paths"].values()
    ):
        rename["精修"] = "旧精修"
    keys = [rename.get(k, k) for k in columns]
    if len(set(keys)) != len(keys):
        raise ValueError("history column collision")
    missing = [k for k in COLUMNS if k not in keys]
    lines[n - 1] = render(keys + missing, lines[n - 1])
    lines[n] = render(cells(lines[n]) + ["---"] * len(missing), lines[n])
    for key, num in positions.items():
        p = info["paths"][key]
        row = p["cells"]
        evidence = row.get("证据", row.get("证据与缺口", ""))
        verified = facts.get(key, {})
        if not isinstance(verified, dict):
            raise TypeError("invalid migration facts")
        capture = verified.get("capture_verified")
        if text(capture) and not cites(evidence, capture):
            raise ValueError(f"{key}: unknown evidence")
        polish = row.get("精修") if p["polish"] != "待精修" else "待精修"
        for old, field, status in [("已精修", "report", "已通过"), ("不做", "skip_decision", "已跳过")]:
            if p["legacy_polish"] == old and text(verified.get(field)):
                polish = status + " " + safe(verified[field])
        defaults = {
            "采集": "已采集" if text(capture) else "待采集",
            "实现": p["implementation"],
            "可一键到达": "旧表未记录",
            "精修": polish,
            "证据": evidence or "—",
        }
        if p["supplement"] and "需补采" not in (row.get("实现", "") + polish):
            if "实现" in missing:
                defaults["实现"] += "（需补采，见旧列）"
            elif "精修" in missing:
                defaults["精修"] += "（需补采，见旧列）"
            else:
                raise ValueError("preserve supplement in split columns first")
        values = list(row.values()) + [defaults.get(k, "—") for k in missing]
        lines[num - 1] = render(values, lines[num - 1])
    return facts


def invalidate(lines, info, positions, args):
    if args.actor not in CHANGE_ROLES or not text(args.reason):
        raise ValueError("expected change owner and reason")
    platform = safe(args.variant) + "·平台"
    regression = args.variant + "·回归"
    selected = set(args.id or positions)
    if not selected or selected - positions.keys():
        raise ValueError("unknown or empty path selection")
    history = []
    for key, num in positions.items():
        if key not in selected:
            continue
        row = info["paths"][key]["cells"]
        if platform not in row or regression not in row:
            raise ValueError(f"unknown variant {args.variant}")
        changes = {}
        if not args.id:
            changes[platform] = "—"
        if args.id or state(row[regression], STATES["回归"]) in ("已回归", "已移除"):
            changes[regression] = "待回归"
        if any(row[k] != v for k, v in changes.items()):
            history.append(
                (key, f"{key} {args.variant} {row[platform]} / {row[regression]} → {safe(args.reason)}")
            )
            if "original" in info["paths"][key]:
                row.update(changes)
            else:
                lines[num - 1] = patch(lines[num - 1], row, changes)
    return history


def edit(args):
    path = args.table.parent.resolve(strict=True) / args.table.name
    if path.is_symlink() or not path.is_file():
        raise ValueError("expected regular table file")
    with locked(path.parent) if args.apply is not None else nullcontext():
        original = path.read_bytes()
        before = original.decode()
        lines = before.splitlines(keepends=True)
        headers = []
        positions = {}
        delimiter = interaction_path_csv.delimiter(path)
        info = inspect_table(before, headers=headers, positions=positions, delimiter=delimiter)
        sha = info["table_sha256"]
        if len(headers) != 1 or info["structural"]:
            raise ValueError(f"expected one unambiguous path table: {info['structural']}")
        previous_issues = set(info["issues"])
        listed = bool(delimiter) or lines[headers[0][0] - 1].rstrip() == legacy_path_blocks.SECTION
        nl = "\r\n" if "\r\n" in before else "\n"
        if listed:
            for item in info["paths"].values():
                item["original"] = item["cells"].copy()
        history = []
        if args.action == "migrate":
            facts = migrate(lines, info, positions, headers[0], args)
            after = before
            if not listed:
                split = inspect_table("".join(lines))
                if split["structural"] or split["paths"].keys() != positions.keys():
                    raise ValueError("invalid intermediate table")
                after = legacy_path_blocks.convert(
                    lines,
                    headers[0],
                    positions,
                    split,
                    facts,
                    args.static_only,
                    nl,
                )
        else:
            if args.action == "invalidate":
                history = invalidate(lines, info, positions, args)
            else:
                if args.add or args.init_variant:
                    extend(lines, info, positions, headers[0], args, listed)
                    if not listed:
                        positions = {}
                        info = inspect_table("".join(lines), positions=positions)
                if not args.add and (args.set or not args.init_variant):
                    history = update(lines, info, positions, args)
            if delimiter:
                for key, entry in history:
                    row = info["paths"][key]["cells"]
                    old = row.get("维护记录", "—")
                    if entry not in old.split("；"):
                        row["维护记录"] = old + "；" + entry if text(old) else entry
                after = interaction_path_csv.rewrite(before, info, headers[0][1], nl, delimiter)
            else:
                after = legacy_path_blocks.rewrite(lines, info, positions, nl) if listed else "".join(lines)
                if history:
                    after += nl + nl + nl.join("- " + entry for _, entry in history) + nl
        result = inspect_table(after, delimiter=delimiter)
        new_issues = set(result["issues"]) - previous_issues
        if result["structural"] or new_issues or result["paths"].keys() != info["paths"].keys():
            raise ValueError(f"invalid result: {result['issues']}")
        plan_sha = hashlib.sha256(canonical([str(path), sha, result["table_sha256"]])).hexdigest()
        if args.apply is not None and args.apply != plan_sha:
            raise ValueError("stale table or different edit, preview again")
        changed = after != before
        if args.apply is not None and changed:
            publish(path, after.encode(), original)
        diff = "\n".join(difflib.unified_diff(before.splitlines(), after.splitlines(), n=1, lineterm=""))
        return {
            "table": str(path),
            "table_sha256": sha,
            "plan_sha256": plan_sha,
            "changed": changed,
            "applied": args.apply is not None and changed,
            "result_sha256": result["table_sha256"],
            "diff": diff,
        }
