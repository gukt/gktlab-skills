"""Check docs/replica/map against the skill's schemas. Read-only.

Layout of the map (the only files allowed):
  pages.tsv  page-sources.tsv  links.tsv  conditions.yml  coverage.tsv  progress.tsv  README.md  ext/

Exit 0 for OK, 1 for issues, 2 for input errors. `gaps` lists what is still unknown
and never fails the check; --strict turns the closable gaps into issues (freeze gate).
"""

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "_vendor"))
sys.path.insert(0, str(HERE))

import yaml  # noqa: E402  vendored PyYAML (pure Python)

from minischema import Validator  # noqa: E402

import map_tables  # noqa: E402

SCHEMAS = HERE.parent / "schema"
MAP_DIR = "docs/replica/map"
GROUPS = {"pages": "pages.schema.json", "links": "links.schema.json", "progress": "progress.schema.json"}
SINGLES = {"conditions.yml": "conditions.schema.json", "coverage.yml": "coverage.schema.json"}
ALLOWED = {*GROUPS, *SINGLES, "README.md", "ext"}
NO_ENTRY_NEEDED = {"公共组件", "常驻"}
NEEDS_REASON = {"direct": "不可达", "polish": ("已跳过", "不适用")}


class Loader(yaml.SafeLoader):
    """SafeLoader that rejects duplicate keys and aliases, which agents otherwise produce silently."""

    def compose_node(self, parent, index):
        if self.check_event(yaml.events.AliasEvent):
            event = self.peek_event()
            raise yaml.composer.ComposerError(None, None, "不允许 YAML 别名（*名称）", event.start_mark)
        return super().compose_node(parent, index)


def construct_mapping(loader, node, deep=False):
    seen = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=True)
        if not isinstance(key, str):
            raise yaml.constructor.ConstructorError(None, None, f"键必须是字符串，实际 {key!r}", key_node.start_mark)
        if key in seen:
            raise yaml.constructor.ConstructorError(None, None, f"重复的键 {key!r}", key_node.start_mark)
        seen.add(key)
    return yaml.SafeLoader.construct_mapping(loader, node, deep)


Loader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping)


def load(path):
    try:
        return yaml.load(path.read_text(encoding="utf-8"), Loader=Loader), None
    except (yaml.YAMLError, UnicodeDecodeError) as error:
        return None, str(error).replace("\n", " ")


def has_unknown(expr):
    if not isinstance(expr, dict):
        return False
    if "unknown" in expr:
        return True
    parts = expr.get("all") or expr.get("any") or ([expr["not"]] if "not" in expr else [])
    return any(has_unknown(p) for p in parts)


def check_expr(expr, at, issues):
    if "all" in expr or "any" in expr:
        for i, part in enumerate(expr.get("all") or expr.get("any")):
            check_expr(part, f"{at}.{'all' if 'all' in expr else 'any'}[{i}]", issues)
    elif "not" in expr:
        check_expr(expr["not"], f"{at}.not", issues)
    elif "field" in expr:
        op, has_value = expr["op"], "value" in expr
        value = expr.get("value")
        if op == "exists" and has_value:
            issues.append(f"{at}: exists 不带 value")
        elif op == "in" and not isinstance(value, list):
            issues.append(f"{at}: in 的 value 必须是列表")
        elif op not in ("exists", "in") and (not has_value or isinstance(value, (list, dict)) or value is None):
            issues.append(f"{at}: {op} 需要一个标量 value")


def structure(base, issues):
    tables = any((base / f).exists() for f in map_tables.FILES)
    allowed = (map_tables.FILES | {"conditions.yml", "README.md", "ext"}) if tables else ALLOWED
    if tables:
        for f in sorted(map_tables.FILES | {"conditions.yml"}):
            if not (base / f).is_file():
                issues.append(f"map/{f}: 缺少必需文件")
    for entry in sorted(base.iterdir()):
        if entry.name not in allowed:
            issues.append(f"map/{entry.name}: 不属于 map 目录。允许 {sorted(allowed)}；额外数据放 ext/")
        elif entry.name in GROUPS:
            if not entry.is_dir():
                issues.append(f"map/{entry.name}: 应为目录")
                continue
            for child in sorted(entry.iterdir()):
                if child.suffix != ".yml" or not child.is_file():
                    issues.append(f"map/{entry.name}/{child.name}: 只允许 <系统>.yml")
        elif entry.name in SINGLES and not entry.is_file():
            issues.append(f"map/{entry.name}: 应为文件")
    for stray in sorted(base.rglob("*")):
        if re.search(r"schema", stray.name, re.I) and stray.suffix in (".json", ".yml", ".yaml"):
            issues.append(f"map/{stray.relative_to(base)}: 项目内不得放 schema，结构由技能的 schema/ 统一定义")


def read_all(base, validator, issues):
    data = {name: [] for name in (*GROUPS, "conditions", "coverage")}
    files = [(g, p) for g in GROUPS if (base / g).is_dir() for p in sorted((base / g).glob("*.yml"))]
    files += [(n.removesuffix(".yml"), base / n) for n in SINGLES if (base / n).is_file()]
    if any((base / f).exists() for f in map_tables.FILES):
        map_tables.read(base, validator, issues, data)
        files = [(g, p) for g, p in files if g == "conditions"]
    for group, path in files:
        label = f"map/{path.relative_to(base).as_posix()}"
        doc, error = load(path)
        if error:
            issues.append(f"{label}: YAML 无法解析：{error}")
            continue
        schema = GROUPS.get(group) or SINGLES[f"{group}.yml"]
        problems = validator.validate(doc, schema)
        issues += [f"{label} {p}" for p in problems]
        if problems:
            continue
        system = doc.get("system")
        if system is not None and system != path.stem:
            issues.append(f"{label}: system 是 {system!r}，必须与文件名 {path.stem!r} 一致")
        for i, item in enumerate(doc["items"]):
            key = item.get("id", item.get("page"))
            if system is not None and not str(key).startswith(system + "."):
                issues.append(f"{label} items[{i}]: ID {key!r} 必须以 {system}. 开头")
            if group == "conditions":
                check_expr(item["when"], f"{label} items[{i}].when", issues)
            data[group].append((label, i, item))
    return data


def cross_check(data, issues):
    pages, links, conditions = {}, {}, {}
    for label, i, item in data["pages"]:
        if item["id"] in pages:
            issues.append(f"{label} items[{i}]: 页面 ID 重复 {item['id']}（另见 {pages[item['id']][0]}）")
        pages[item["id"]] = (label, item)
        if item["confidence"] == "已证实" and not item.get("source"):
            issues.append(f"{label} items[{i}]: {item['id']} 已证实但没有 source")
    for label, i, item in data["links"]:
        if item["id"] in links or item["id"] in pages:
            issues.append(f"{label} items[{i}]: ID 重复 {item['id']}")
        links[item["id"]] = (label, item)
        if item["confidence"] == "已证实" and not item.get("evidence"):
            issues.append(f"{label} items[{i}]: {item['id']} 已证实但没有 evidence")
    for label, i, item in data["conditions"]:
        if item["id"] in conditions:
            issues.append(f"{label} items[{i}]: 条件 ID 重复 {item['id']}")
        conditions[item["id"]] = (label, item)
        if item["confidence"] == "已证实" and not item.get("evidence"):
            issues.append(f"{label} items[{i}]: {item['id']} 已证实但没有 evidence")

    for pid, (label, page) in pages.items():
        for dep in page.get("deps", []):
            if dep == pid:
                issues.append(f"{label}: {pid} 依赖自身")
            elif dep not in pages:
                issues.append(f"{label}: {pid} 依赖未定义的页面 {dep}")
    state = {}

    def visit(pid, trail):
        if state.get(pid) == 2 or pid not in pages:
            return
        if state.get(pid) == 1:
            issues.append("deps 有环：" + " → ".join([*trail[trail.index(pid):], pid]))
            return
        state[pid] = 1
        for dep in pages[pid][1].get("deps", []):
            visit(dep, [*trail, pid])
        state[pid] = 2

    for pid in pages:
        visit(pid, [])

    for lid, (label, link) in links.items():
        if link["to"] not in pages:
            issues.append(f"{label}: {lid} 的 to 指向未定义的页面 {link['to']}")
        if link["from"] != "?" and link["from"] not in pages:
            issues.append(f"{label}: {lid} 的 from 指向未定义的页面 {link['from']}")
        if "when" in link and link["when"] not in conditions:
            issues.append(f"{label}: {lid} 引用未定义的条件 {link['when']}")

    progress = {}
    for label, i, item in data["progress"]:
        pid = item["page"]
        if pid not in pages:
            issues.append(f"{label} items[{i}]: page 指向未定义的页面 {pid}")
        if pid in progress:
            issues.append(f"{label} items[{i}]: {pid} 的进度重复")
        progress[pid] = item
        for field, values in NEEDS_REASON.items():
            if item[field] in (values if isinstance(values, tuple) else (values,)) and not item.get("reason"):
                issues.append(f"{label} items[{i}]: {pid} 的 {item[field]} 必须写 reason")
        if item["capture"] == "已采集" and not item.get("evidence"):
            issues.append(f"{label} items[{i}]: {pid} 已采集必须有 evidence")

    sources = {}
    for label, i, item in data["coverage"]:
        if item["source"] in sources:
            issues.append(f"{label} items[{i}]: source 重复 {item['source']}")
        sources[item["source"]] = item
        if item["status"] == "已归属" and item.get("page") not in pages:
            issues.append(f"{label} items[{i}]: 已归属必须指向已定义的页面，实际 {item.get('page')!r}")
        if item["status"] != "已归属" and "page" in item:
            issues.append(f"{label} items[{i}]: 只有已归属可以写 page")
    return pages, links, conditions, progress, sources


def report(base, strict=False, resources=None):
    issues = []
    validator = Validator(SCHEMAS)
    structure(base, issues)
    data = read_all(base, validator, issues)
    counts = {k: len(v) for k, v in data.items()}
    result = {"root": str(base), "counts": counts, "issues": issues}
    if issues:
        result["note"] = "先修好以上问题，引用与缺口检查才会运行"
        return result

    pages, links, conditions, progress, sources = cross_check(data, issues)
    entered = {link["to"] for _, link in links.values()}
    used = {link["when"] for _, link in links.values() if "when" in link}
    gaps = {
        "orphan_pages": sorted(p for p, (_, page) in pages.items()
                               if p not in entered and not page.get("root") and page["kind"] not in NO_ENTRY_NEEDED),
        "unknown_origin_links": sorted(k for k, (_, link) in links.items() if link["from"] == "?"),
        "unknown_conditions": sorted(k for k, (_, c) in conditions.items() if has_unknown(c["when"])),
        "unused_conditions": sorted(set(conditions) - used),
        "pages_without_source": sorted(p for p, (_, page) in pages.items() if not page.get("source")),
        "coverage_pending": sorted(s for s, item in sources.items() if item["status"] == "待判"),
    }
    if data["progress"]:
        gaps["pages_without_progress"] = sorted(set(pages) - set(progress))
    if resources is not None:
        gaps["resources_unmapped"] = sorted(set(resources) - set(sources))
        gaps["coverage_not_in_resources"] = sorted(set(sources) - set(resources))
    table = base.parent / "interaction-paths.tsv"
    if table.is_file():
        import paths
        rows = paths.inspect(table.read_text(encoding="utf-8"))["paths"]
        used_pages = set()
        for key, row in rows.items():
            for column in ("起点页", "终点页"):
                value = row[column].strip()
                if value in ("", "—"):
                    continue
                used_pages.add(value)
                if value not in pages:
                    issues.append(f"interaction-paths.tsv {key}: {column} 指向未定义的页面 {value}")
        gaps["paths_without_pages"] = sorted(k for k, r in rows.items()
                                             if "—" in (r["起点页"].strip(), r["终点页"].strip()))
        gaps["pages_in_no_path"] = sorted(set(pages) - used_pages)
    result["gaps"] = gaps
    result["systems"] = {}
    for _, page in pages.values():
        row = result["systems"].setdefault(page["id"].split(".")[0], Counter())
        row["页面"] += 1
        row[page["confidence"]] += 1
    result["systems"] = {k: dict(v) for k, v in sorted(result["systems"].items())}
    result["confidence"] = {kind: dict(Counter(i["confidence"] for _, _, i in data[kind]))
                            for kind in ("pages", "links", "conditions")}
    if strict:
        closable = ("orphan_pages", "unknown_origin_links", "unknown_conditions", "coverage_pending",
                    "resources_unmapped")
        for key in closable:
            if gaps.get(key):
                issues.append(f"strict: {key} 还有 {len(gaps[key])} 项：{gaps[key][:5]}")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", type=Path, help="project root")
    parser.add_argument("--strict", action="store_true", help="fail on gaps that can be closed (freeze gate)")
    parser.add_argument("--resources", type=Path,
                        help="file listing every Scene/Prefab/config path, one per line, to reconcile with coverage.tsv")
    args = parser.parse_args()
    base = args.root.resolve() / MAP_DIR
    if not base.is_dir():
        print(json.dumps({"root": str(base), "issues": [f"缺少 {MAP_DIR}，勘察阶段需要先建立界面地图"]},
                         ensure_ascii=False, indent=2))
        return 1
    resources = None
    if args.resources:
        resources = [l.strip() for l in args.resources.read_text(encoding="utf-8").splitlines() if l.strip()]
    result = report(base, args.strict, resources)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    sys.exit(main())
