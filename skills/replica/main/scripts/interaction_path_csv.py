"""TSV and legacy CSV storage for interaction paths. Markdown remains a standalone guide."""

import csv
import io

FIELDS = ["ID", "交互路径", "前置条件", "批次", "采集", "实现", "直达", "精修", "静态线索", "动态证据"]


def delimiter(path):
    return {".tsv": "\t", ".csv": ","}.get(path.suffix.lower())


def guide(filename):
    legacy = filename.lower().endswith(".csv")
    fmt, sep = ("CSV", "英文逗号") if legacy else ("TSV", "制表符（Tab）")
    return f"""# 交互路径

[打开交互路径清单]({filename})

直接编辑 {fmt}，每条路径一行。ID 唯一且保持不变。新增时填写操作路径、前置条件和批次，未知项写“待查”，空项写“—”。

| 字段 | 填写规则 |
|---|---|
| 采集 | 待采集 → 已采集。证据完整后再标已采集 |
| 实现 | 未实现 → 已实现 → 基准验收 |
| 直达 | 复刻端能否一键到达。初始为否，验证后填是，受限填不可达并注明原因 |
| 精修 | 待精修 → 精修中 → 已通过。已跳过须有用户决定，不适用须有原因 |
| 静态线索 | 代码、配置、资源中的发现 |
| 动态证据 | 原版实测记录、截图或视频时间段。追加时保留已有证据 |

并行时由一人汇总写入或统一加锁。补采在缺口列按请求方分写，如“implement 需补采 录像；ui-polish 需补采 截图”。仅请求方复查后清自己的项，维护记录留依据。使用 UTF-8 编码，以{sep}分隔。含分隔符、双引号或换行的字段用双引号包裹，内部双引号写两次。
"""


def read(content, issues, headers, sep):
    reader = csv.reader(io.StringIO(content.removeprefix("\ufeff"), newline=""), delimiter=sep, strict=True)
    try:
        names = next(reader, [])
        missing = [k for k in FIELDS if k not in names]
        if missing or len(set(names)) != len(names) or any(not k.strip() or k != k.strip() for k in names):
            issues.append(f"invalid table header, missing {missing}, expected {FIELDS}")
            return
        if set(names) & {"状态", "可一键到达", "证据"}:
            issues.append("ambiguous legacy table columns")
            return
        for key in names:
            if key.endswith(("·平台", "·回归")):
                other = key[:-2] + ("回归" if key.endswith("平台") else "平台")
                if other not in names:
                    issues.append(f"missing {other}")
        cols = ["可一键到达" if k == "直达" else k for k in names]
        if headers is not None:
            headers.append((1, cols))
        for values in reader:
            if len(values) != len(cols):
                issues.append(f"line {reader.line_num}: expected {len(cols)} columns")
                continue
            yield reader.line_num, dict(zip(cols, values))
    except csv.Error as error:
        issues.append(f"line {reader.line_num}: {error}")


def write(rows, columns=FIELDS, nl="\n", *, sep="\t"):
    out = io.StringIO(newline="")
    writer = csv.writer(out, delimiter=sep, lineterminator=nl)
    writer.writerow(["直达" if k == "可一键到达" else k for k in columns])
    for row in rows:
        writer.writerow([row.get(k, "—") for k in columns])
    return out.getvalue()


def rewrite(before, info, columns, nl, sep):
    items = list(info["paths"].values())
    cols = list(columns)
    for item in items:
        cols.extend(k for k in item["cells"] if k not in cols)
    if all(item.get("original") == item["cells"] for item in items):
        return before
    bom = "\ufeff" if before.startswith("\ufeff") else ""
    return bom + write((item["cells"] for item in items), cols, nl, sep=sep)
