"""Read and edit the interaction path table (TSV). Edits preview first and apply only a matching plan."""

import csv
import difflib
import hashlib
import io
import json
from pathlib import Path

from safe_write import assignments, locked, publish

FIELDS = ["ID", "交互路径", "前置条件", "批次", "采集", "实现", "直达", "精修", "静态线索", "动态证据"]
STATES = {
    "采集": ("待采集", "已采集"),
    "实现": ("未实现", "已实现", "基准验收"),
    "直达": ("是", "否", "不可达"),
    "精修": ("待精修", "精修中", "已通过", "已跳过", "不适用"),
}
INITIAL = {"批次": "—", "采集": "待采集", "实现": "未实现", "直达": "否", "精修": "待精修", "静态线索": "—", "动态证据": "—"}
# Who may write which fixed column. Extra columns (variants, notes) belong to the roles below.
OWNED = {
    "implement": {"交互路径", "前置条件", "批次", "实现", "直达", "静态线索"},
    "playtest": {"采集", "动态证据"},
    "ui-polish": {"精修"},
}
EXTRA_WRITERS = {"main", "build", "platform", "iaa", "reskin", "implement"}
ANY_ROLE_COLUMNS = {"缺口"}
RESET_ONLY = {"build", "iaa", "reskin"}  # may only reset a variant column to "—"
ROLES = {"main", *OWNED, *EXTRA_WRITERS}


def state(value, choices):
    """A cell may carry a reason after the state, e.g. 不可达（缺原版入口）."""
    value = value.strip()
    return next((c for c in choices if value.startswith(c)), None)


def read(content):
    reader = csv.reader(io.StringIO(content.removeprefix("\ufeff"), newline=""), delimiter="\t", strict=True)
    try:
        names = next(reader, [])
        rows = []
        for values in reader:
            rows.append((reader.line_num, values))
    except csv.Error as error:
        raise ValueError(f"line {reader.line_num}: {error}") from None
    return names, rows


def inspect(content):
    issues = []
    paths = {}
    try:
        names, rows = read(content)
    except ValueError as error:
        return {"table_sha256": sha(content), "paths": {}, "issues": [str(error)]}
    missing = [k for k in FIELDS if k not in names]
    if missing or len(set(names)) != len(names):
        issues.append(f"invalid header, missing {missing}")
        return {"table_sha256": sha(content), "paths": {}, "issues": issues}
    for n, values in rows:
        if len(values) != len(names):
            issues.append(f"line {n}: expected {len(names)} columns")
            continue
        row = dict(zip(names, values))
        key = row["ID"]
        if not key.strip() or key in paths:
            issues.append(f"line {n}: missing or duplicate ID {key!r}")
            continue
        for column, choices in STATES.items():
            if not state(row[column], choices):
                issues.append(f"{key}: invalid {column} {row[column]!r}")
        if state(row["采集"], STATES["采集"]) == "已采集" and row["动态证据"].strip() in ("", "—", "待采集"):
            issues.append(f"{key}: 已采集 requires 动态证据")
        if row["直达"].strip() == "不可达":
            issues.append(f"{key}: 不可达 requires a reason, write 不可达（原因）")
        paths[key] = row
    return {
        "table_sha256": sha(content),
        "columns": names,
        "paths": paths,
        "progress": {
            "总数": len(paths),
            "已采集": sum(state(r["采集"], ("已采集",)) is not None for r in paths.values()),
            "基准验收": sum(state(r["实现"], ("基准验收",)) is not None for r in paths.values()),
            "已通过": sum(state(r["精修"], ("已通过",)) is not None for r in paths.values()),
        },
        "supplement": [k for k, r in paths.items() if "需补采" in r.get("缺口", "")],
        "issues": issues,
    }


def sha(content):
    return hashlib.sha256(content.encode()).hexdigest()


def write(names, rows, nl):
    out = io.StringIO(newline="")
    writer = csv.writer(out, delimiter="\t", lineterminator=nl)
    writer.writerow(names)
    for row in rows:
        writer.writerow([row.get(k, "—") for k in names])
    return out.getvalue()


def allowed(actor, column):
    if actor == "main":
        return True
    if column in ANY_ROLE_COLUMNS:
        return True
    if column in FIELDS:
        return column in OWNED.get(actor, ())
    return actor in EXTRA_WRITERS


def edit(args):
    if args.actor not in ROLES:
        raise ValueError(f"--actor must be one of {sorted(ROLES)}")
    path = args.table.resolve(strict=True)
    sets = assignments(args.set)
    with locked(path.parent):
        raw = path.read_bytes()
        content = raw.decode("utf-8")
        names, rows = read(content)
        if not set(FIELDS) <= set(names):
            raise ValueError("invalid table header")
        bom = "\ufeff" if content.startswith("\ufeff") else ""
        nl = "\r\n" if "\r\n" in content else "\n"
        table = [dict(zip(names, values)) for _, values in rows]
        if args.add:
            if any(r["ID"] == args.id for r in table):
                raise ValueError(f"ID exists: {args.id}")
            if "交互路径" not in sets:
                raise ValueError("--add requires --set 交互路径=...")
            target = {k: INITIAL.get(k, "—") for k in names} | {"ID": args.id}
            table.append(target)
        else:
            matches = [r for r in table if r["ID"] == args.id]
            if len(matches) != 1:
                raise ValueError(f"unknown or duplicate ID: {args.id}")
            target = matches[0]
        for column, value in sets.items():
            if column not in names:
                if column in FIELDS:
                    raise ValueError(f"missing column {column}")
                names = [*names, column]
                for row in table:
                    row.setdefault(column, "—")
            if column == "ID" or not allowed(args.actor, column):
                raise ValueError(f"{args.actor} may not write {column}")
            if args.actor in RESET_ONLY and column not in ANY_ROLE_COLUMNS and value != "—":
                raise ValueError(f"{args.actor} may only reset {column} to —")
            if column in STATES and not state(value, STATES[column]):
                raise ValueError(f"{column} must start with one of {STATES[column]}")
            target[column] = value
        result = bom + write(names, table, nl)
        diff = "".join(
            difflib.unified_diff(
                content.splitlines(True), result.splitlines(True), "before", "after", n=0
            )
        )
        plan = hashlib.sha256(json.dumps([str(path), sha(content), sha(result)]).encode()).hexdigest()
        if args.apply is None:
            return {"plan_sha256": plan, "diff": diff, "issues": inspect(result)["issues"]}
        if args.apply != plan:
            raise ValueError("stale or wrong --apply, preview again")
        if result == content:
            return {"unchanged": True, "issues": []}
        publish(path, result.encode(), previous=raw)
        return {"applied": True, "issues": inspect(result)["issues"]}


def check(path):
    return inspect(Path(path).read_bytes().decode("utf-8"))


GUIDE = """# 交互路径

[打开交互路径清单]({filename})

直接编辑 TSV，每条路径一行。ID 唯一且保持不变。新增时填写交互路径、前置条件和批次，未知写"待查"，空项写"—"。

| 字段 | 填写规则 |
|---|---|
| 采集 | 待采集 → 已采集。证据完整后再标已采集 |
| 实现 | 未实现 → 已实现 → 基准验收 |
| 直达 | 复刻端能否一键到达。初始为否，验证后填是，受限填"不可达（原因）" |
| 精修 | 待精修 → 精修中 → 已通过。已跳过须有用户决定，不适用须有原因 |
| 静态线索 | 代码、配置、资源中的发现 |
| 动态证据 | 原版实测的记录、截图或视频时间段。追加时保留已有证据 |

补采写在缺口列，如"需补采 录像"。每个变体加一列，取值：—、已构建、真机已验证。
"""
