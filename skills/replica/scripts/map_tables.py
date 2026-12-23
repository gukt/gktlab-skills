"""TSV storage for the replica map. Logical rows still use the original JSON schemas."""
import csv
import json
from collections import defaultdict
from pathlib import Path

HEADERS = json.loads((Path(__file__).resolve().parent.parent / "schema/tables.json").read_text())
FILES = {name + ".tsv" for name in HEADERS}
LISTS = {"deps", "evidence"}


def encode(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, list):
        # Keep normal lists readable and preserve semicolons inside an evidence URI.
        if not value or any(";" in s for s in value) or value[0].startswith("["):
            return json.dumps(value, ensure_ascii=False)
        return ";".join(value)
    return value


def decode(key, value):
    if key == "root":
        if value not in ("true", "false"):
            raise ValueError("root 只能是 true、false 或空")
        return value == "true"
    if key in LISTS:
        if value.startswith("["):
            items = json.loads(value)
            if not isinstance(items, list) or not all(isinstance(s, str) for s in items):
                raise ValueError(f"{key} 需要字符串数组")
            return items
        return value.split(";")
    return value


def rows(base, name, issues):
    path = base / (name + ".tsv")
    columns = HEADERS[name]
    try:
        with path.open(encoding="utf-8-sig", newline="") as f:
            reader = csv.reader(f, delimiter="\t", strict=True)
            if next(reader, None) != columns:
                issues.append(f"{path.name}: 固定表头应为 {columns}。表里没有数据行的话，把第一行换成它就行")
                return
            for values in reader:
                line = reader.line_num
                if len(values) != len(columns):
                    issues.append(f"{path.name}:{line}: 需要 {len(columns)} 列，实际 {len(values)}")
                    continue
                try:
                    yield line, {k: decode(k, v) for k, v in zip(columns, values) if v != ""}
                except ValueError as err:
                    issues.append(f"{path.name}:{line}: {err}")
    except (OSError, UnicodeError, csv.Error) as err:
        issues.append(f"{path.name}: {err}")


def read(base, validator, issues, data):
    sources = defaultdict(list)
    for line, row in rows(base, "page-sources", issues):
        if not row.get("page") or not row.get("source"):
            issues.append(f"page-sources.tsv:{line}: page 和 source 均必填")
        else:
            sources[row["page"]].append(row["source"])
    for group in ("pages", "links", "progress", "coverage"):
        label = f"map/{group}.tsv"
        grouped = defaultdict(list)
        for line, item in rows(base, group, issues):
            pid = item.get("page" if group == "progress" else "id", "")
            if group == "pages" and pid in sources:
                item["source"] = sources.pop(pid)
            system = pid.partition(".")[0]
            if group == "links" and item.get("to", "").partition(".")[0] != system:
                issues.append(f"{label}:{line}: 链接 ID 与目标页必须同系统")
            grouped[system].append(item)
            data[group].append((label, line, item))
        for system, items in grouped.items():
            doc = {"schema": f"replica.{group}/1", "items": items}
            if group != "coverage":
                doc["system"] = system
            for problem in validator.validate(doc, group + ".schema.json"):
                issues.append(f"{label} {system} {problem}")
    for pid in sources:
        issues.append(f"page-sources.tsv: 未定义的页面 {pid}")


def write(base, data):
    tables = {g: [item for _, _, item in records] for g, records in data.items()}
    tables["page-sources"] = [{"page": row["id"], "source": src}
                              for row in tables["pages"] for src in row.get("source", [])]
    for group, header in HEADERS.items():
        with (base / (group + ".tsv")).open("x", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, delimiter="\t", lineterminator="\n")
            writer.writerow(header)
            for row in tables[group]:
                writer.writerow(encode(row.get(k, "")) for k in header)
