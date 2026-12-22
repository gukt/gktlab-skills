"""Read and edit the interaction path table (TSV). Edits preview first and apply only a matching plan."""

import csv
import difflib
import hashlib
import io
import json
from pathlib import Path

from safe_write import assignments, locked, publish

# The header is fixed: exactly these columns, in this order. Projects cannot add columns.
FIELDS = ["ID", "交互路径", "类别", "起点页", "终点页", "前置条件", "范围", "批次", "采集", "实现", "直达", "精修",
          "动态证据", "缺口"]
STATES = {
    "类别": ("流程", "机制", "系统", "条件分支", "待定"),
    "范围": ("必做", "待核实", "排除"),
    "采集": ("待采集", "已采集"),
    "实现": ("未实现", "已实现", "基准验收"),
    "直达": ("是", "否", "不可达"),
    "精修": ("待精修", "精修中", "已通过", "已跳过", "不适用"),
}
INITIAL = {"类别": "待定", "起点页": "—", "终点页": "—", "前置条件": "—", "范围": "待核实", "批次": "—", "采集": "待采集",
           "实现": "未实现", "直达": "否", "精修": "待精修", "动态证据": "—", "缺口": "—"}


def state(value, choices):
    """A cell may carry a reason after the state, e.g. 不可达（缺原版入口）."""
    value = value.strip()
    return next((c for c in choices if value == c or value.startswith((f"{c}（", f"{c}("))), None)


def read(content):
    reader = csv.reader(io.StringIO(content.removeprefix("\ufeff"), newline=""), delimiter="\t", strict=True)
    try:
        names = next(reader, [])
        rows = []
        for values in reader:
            if any(v.strip() for v in values):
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
    if names != FIELDS:
        extra = [k for k in names if k not in FIELDS]
        missing = [k for k in FIELDS if k not in names]
        hint = "; run `replica paths migrate` to convert an older table" if extra or missing else ""
        issues.append(f"invalid header: the columns are fixed. extra {extra}, missing {missing}, "
                      f"expected order {FIELDS}{hint}")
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
        for column, bare in (("直达", "不可达"), ("精修", "不适用"), ("精修", "已跳过"), ("范围", "排除")):
            if row[column].strip() == bare:
                issues.append(f"{key}: {bare} requires a reason, write {bare}（原因）")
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


def edit(args):
    path = args.table.resolve(strict=True)
    sets = assignments(args.set)
    with locked(path.parent):
        raw = path.read_bytes()
        content = raw.decode("utf-8")
        names, rows = read(content)
        before = inspect(content)["issues"]
        if before:
            raise ValueError(f"fix the table first: {before[:3]}")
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
            if column not in FIELDS:
                raise ValueError(f"no column {column!r}: the table has fixed columns {FIELDS}. "
                                 "Variant status goes to variants.tsv, other notes to GAP.md or ext/")
            if column == "ID":
                raise ValueError("ID cannot be changed")
            if column in STATES and not state(value, STATES[column]):
                raise ValueError(f"{column} must start with one of {STATES[column]}")
            target[column] = value
        result = bom + write(names, table, nl)
        diff = "".join(
            difflib.unified_diff(
                content.splitlines(True), result.splitlines(True), "before", "after", n=0
            )
        )
        plan = hashlib.sha256(json.dumps([str(path), sha(content), sha(result)], ensure_ascii=False).encode()).hexdigest()
        if args.apply is None:
            return {"plan_sha256": plan, "diff": diff, "issues": inspect(result)["issues"]}
        if args.apply != plan:
            raise ValueError("stale or wrong --apply, preview again")
        after = inspect(result)["issues"]
        if after:
            raise ValueError(f"edit would leave the table invalid: {after[:3]}")
        if result == content:
            return {"unchanged": True, "issues": []}
        publish(path, result.encode(), previous=raw)
        return {"applied": True, "issues": inspect(result)["issues"]}


def check(path):
    return inspect(Path(path).read_bytes().decode("utf-8"))


PLACEHOLDERS = {"", "—", "待查", "待重采", "未测"}
VARIANT_STATES = ("—", "已构建", "真机已验证")


def migrate(args):
    """Convert an older, wider table to the fixed columns. Dropped notes go to ext/, variant states to variants.tsv."""
    import variants

    path = args.table.resolve(strict=True)
    docs = path.parent
    names, rows = read(path.read_text(encoding="utf-8"))
    table = [dict(zip(names, values)) for _, values in rows]
    required = ["ID", "交互路径", "前置条件", "批次", "采集", "实现", "直达", "精修", "动态证据", "缺口"]
    if [k for k in required if k not in names] or not table:
        raise ValueError(f"not a legacy path table, missing {[k for k in required if k not in names]}")
    variant_columns = dict(item.split("=", 1) for item in args.variant)
    for column in variant_columns:
        if column not in names:
            raise ValueError(f"--variant column not found: {column}")
    dropped = [c for c in names if c not in FIELDS and c not in variant_columns]
    constant = [c for c in dropped if len({r.get(c, "") for r in table}) == 1]
    notes, new_rows, built, recheck = [], [], [], []
    for row in table:
        scope, base = row.get("范围", ""), row.get("基线范围", "")
        if scope.startswith("归并"):
            range_ = f"排除（{scope}）"
        else:
            range_ = base if base in STATES["范围"] and base != "排除" else "待核实"
        new = {k: INITIAL.get(k, "—") for k in FIELDS} | {k: row[k] for k in FIELDS if k in row and row[k].strip()}
        new["范围"] = range_
        new_rows.append(new)
        for column in dropped:
            if column not in constant and row.get(column, "").strip() not in PLACEHOLDERS:
                notes.append((row["ID"], column, row[column].strip()))
        for column, variant in variant_columns.items():
            value = row.get(column, "").strip()
            if value == "已构建":
                built.append((row["ID"], variant, "已构建", "—", "—"))
            elif value == "真机已验证":
                recheck.append(row["ID"])
                notes.append((row["ID"], column, "真机已验证（缺设备与构建，迁移时未写入 variants.tsv）"))
    content = write(FIELDS, new_rows, "\n")
    ext = docs / "ext" / "paths-legacy.tsv"
    vfile = docs / "variants.tsv"
    plan = hashlib.sha256(json.dumps([str(path), sha(path.read_text(encoding="utf-8")), len(notes), len(built)],
                                     ensure_ascii=False).encode()).hexdigest()
    result = {"plan_sha256": plan, "rows": len(new_rows), "dropped_constant_columns": constant,
              "legacy_notes": len(notes), "variants_built": len(built), "variant_needs_recheck": recheck,
              "issues": inspect(content)["issues"]}
    if args.apply is None:
        return result
    if args.apply != plan:
        raise ValueError("stale or wrong --apply, preview again")
    if result["issues"]:
        raise ValueError(f"migration would leave the table invalid: {result['issues'][:3]}")
    if notes:
        ext.parent.mkdir(exist_ok=True)
        ext.write_text("ID\t来源列\t内容\n" + "".join(f"{a}\t{b}\t{c.replace(chr(9), ' ').replace(chr(10), ' ')}\n"
                                                   for a, b, c in notes), encoding="utf-8")
    if built:
        variants.write_rows(vfile, built)
    path.write_text(content, encoding="utf-8")
    return result | {"applied": True}
