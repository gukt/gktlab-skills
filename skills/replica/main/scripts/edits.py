"""Preview path edits against the original bytes. Only explicit apply may replace a table."""

import difflib
import re
from contextlib import nullcontext

from paths import COLUMNS, STATES, cells, cites, inspect_table, state
from records import read_json, text
from writing import assignments, locked, publish

OWNED = {
    "implement": {"交互路径", "前置条件", "批次", "实现", "可一键到达"},
    "playtest": {"采集", "证据"},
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


def extend(lines, info, positions, header, args):
    n, cols = header
    if "状态" in cols:
        raise ValueError("extend only split tables")
    if args.init_variant:
        variant = safe(args.init_variant)
        pair = [variant + "·平台", variant + "·回归"]
        if (
            args.actor not in ("main", "platform-adapt")
            or set(pair) & set(cols)
            or not set(pair) & assignments(args.set).keys()
        ):
            raise ValueError("expected new variant and matching owner")
        cols = cols + pair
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
        if not text(changes.get("交互路径")) or changes.keys() - {"交互路径", "前置条件", "批次"}:
            raise ValueError("supply 交互路径 and optional 前置条件, 批次")
        initial.update({k: safe(v) for k, v in changes.items()})
        end = max(positions.values(), default=n + 1)
        nl = "\r\n" if lines[n - 1].endswith("\r\n") else "\n"
        if not lines[end - 1].endswith("\n"):
            lines[end - 1] += nl
        lines.insert(
            end, render([initial.get(k, "未验" if k.endswith("·回归") else "—") for k in cols], nl)
        )


def update(lines, info, positions, args):
    if args.id not in positions:
        raise ValueError("unknown path ID")
    item = info["paths"][args.id]
    row = item["cells"]
    changes = assignments(args.set)
    if not changes:
        raise ValueError("expected --set column=value")
    for name, value in changes.items():
        safe(value)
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
        elif name not in OWNED.get(args.actor, set()):
            raise ValueError(f"{args.actor} cannot update {name}")
        elif name == "证据":
            if not text(value):
                raise ValueError("expected evidence")
            if text(row[name]):
                changes[name] = row[name] if cites(row[name], value) else row[name] + "、" + value
        elif name == "精修":
            status = state(value, STATES[name])
            if not status:
                raise ValueError("use a current polish status")
            if status in ("已通过", "已跳过", "不适用") and not text(
                value.split(status, 1)[1].strip(" *`：:（）()")
            ):
                raise ValueError("missing report, skip decision or reason")
        if (
            name in ("实现", "精修")
            and "需补采" in value
            and not text(value.split("需补采", 1)[1].strip(" *`：:（）()"))
        ):
            raise ValueError("describe missing capture after 需补采")
        if (
            name in ("实现", "精修")
            and "需补采" in row[name]
            and "需补采" not in value
            and not text(args.receipt)
        ):
            raise ValueError("clearing 需补采 requires a recheck receipt")
    index = positions[args.id] - 1
    lines[index] = patch(lines[index], row, changes)
    if args.receipt and any(row[k] != v for k, v in changes.items()):
        plan = " " + safe(args.product_plan) if args.product_plan else ""
        return [f"{args.id} {args.actor} {'、'.join(changes)} {safe(args.receipt)}{plan}"]
    return []


def migrate(lines, info, positions, header, args):
    if args.actor not in ("setup", "main"):
        raise ValueError("migration requires setup or main")
    n, columns = header
    if "状态" not in columns:
        return []
    proof = read_json(args.review) if args.review else {}
    if args.review and (not isinstance(proof, dict) or proof.get("table_sha256") != info["table_sha256"]):
        raise ValueError("stale migration review")
    facts = proof.get("paths", {})
    if not isinstance(facts, dict) or facts.keys() - positions.keys():
        raise ValueError("unknown migration path")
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
            "可一键到达": "否",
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
    return []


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
                f"{key} {args.variant} {row[platform]} / {row[regression]} → {safe(args.reason)}"
            )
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
        info = inspect_table(before, headers=headers, positions=positions)
        sha = info["table_sha256"]
        if args.apply is not None and sha != args.apply:
            raise ValueError("stale table, read and merge again")
        if len(headers) != 1 or info["structural"]:
            raise ValueError(f"expected one unambiguous path table: {info['structural']}")
        previous_issues = set(info["issues"])
        if args.action == "migrate":
            history = migrate(lines, info, positions, headers[0], args)
        elif args.action == "invalidate":
            history = invalidate(lines, info, positions, args)
        else:
            if args.add or args.init_variant:
                extend(lines, info, positions, headers[0], args)
                positions = {}
                info = inspect_table("".join(lines), positions=positions)
            history = [] if args.add else update(lines, info, positions, args)
        after = "".join(lines)
        if history:
            nl = "\r\n" if "\r\n" in before else "\n"
            after += nl + nl + nl.join("- " + entry for entry in history) + nl
        result = inspect_table(after)
        new_issues = set(result["issues"]) - previous_issues
        if result["structural"] or new_issues or result["paths"].keys() != positions.keys():
            raise ValueError(f"invalid result: {result['issues']}")
        changed = after != before
        if args.apply is not None and changed:
            publish(path, after.encode(), original)
        diff = "\n".join(difflib.unified_diff(before.splitlines(), after.splitlines(), n=1, lineterm=""))
        return {
            "table": str(path),
            "table_sha256": sha,
            "changed": changed,
            "applied": args.apply is not None and changed,
            "result_sha256": result["table_sha256"],
            "diff": diff,
        }
