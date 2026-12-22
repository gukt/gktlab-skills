"""Generate docs/replica/STATUS.md from the map: progress, gaps, next tasks and Mermaid graphs.

The map is the source. STATUS.md is derived and must not be edited by hand.
Exit 0 for OK, 1 when the map has issues, 2 for input errors.
"""

import argparse
import datetime
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_map  # noqa: E402

IMPLEMENTED = ("已实现", "基准验收")
RELEASED_POLISH = ("已通过", "已跳过", "不适用")
SHAPES = {"弹窗": '("{}")', "入口": '{{{{"{}"}}}}', "公共组件": '[["{}"]]', "常驻": '[["{}"]]', "提示": '("{}")'}
GAP_TITLES = {
    "orphan_pages": "孤儿页面（有页面没入口）",
    "unknown_origin_links": "起点未知的链接",
    "unknown_conditions": "条件未查明",
    "unused_conditions": "未被引用的条件",
    "pages_without_source": "没有 source 的页面",
    "coverage_pending": "待判资源",
    "resources_unmapped": "清单里未登记的资源",
    "pages_without_progress": "没有进度行的页面",
    "paths_without_pages": "路径表里缺起点页或终点页",
    "pages_in_no_path": "没有被任何路径引用的页面",
}


def load(base):
    issues = []
    data = check_map.read_all(base, check_map.Validator(check_map.SCHEMAS), issues)
    if issues:
        return None, issues
    pages, links, conditions, progress, _ = check_map.cross_check(data, issues)
    if issues:
        return None, issues
    return {"pages": {k: v[1] for k, v in pages.items()}, "links": [v[1] for v in links.values()],
            "conditions": {k: v[1] for k, v in conditions.items()}, "progress": progress,
            "has_progress": bool(data["progress"])}, []


def stage(model, pid):
    row = model["progress"].get(pid)
    if row is None:
        return "未实现"
    return row["impl"]


def released(model, pid):
    row = model["progress"].get(pid)
    return bool(row) and row["impl"] == "基准验收" and row["polish"] in RELEASED_POLISH


def label(text):
    return text.replace('"', "'")


def node(index, page, model):
    shape = SHAPES.get(page["kind"], '["{}"]').format(label(page["name"]))
    return f"  n{index}{shape}"


def next_tasks(model):
    pages, links = model["pages"], model["links"]
    incoming = defaultdict(list)
    for link in links:
        incoming[link["to"]].append(link["from"])
    ready = defaultdict(list)
    for pid in sorted(pages):
        page = pages[pid]
        if stage(model, pid) in IMPLEMENTED:
            continue
        if any(stage(model, d) not in IMPLEMENTED for d in page.get("deps", [])):
            continue
        entered = page.get("root") or page["kind"] in check_map.NO_ENTRY_NEEDED or not incoming[pid] \
            or any(f == "?" or stage(model, f) in IMPLEMENTED for f in incoming[pid])
        if entered:
            claim = model["progress"].get(pid, {}).get("claim")
            ready[pid.split(".")[0]].append((page["kind"] != "公共组件", pid, claim))
    return {system: [(pid, claim) for _, pid, claim in sorted(items)] for system, items in sorted(ready.items())}


def overview_graph(model):
    systems = sorted({p.split(".")[0] for p in model["pages"]})
    index = {s: i for i, s in enumerate(systems)}
    lines = ["```mermaid", "flowchart LR"]
    for s in systems:
        done = sum(released(model, p) for p in model["pages"] if p.startswith(s + "."))
        total = sum(p.startswith(s + ".") for p in model["pages"])
        lines.append(f'  s{index[s]}["{s}<br/>{done}/{total} 放行"]')
    edges = Counter()
    for link in model["links"]:
        if link["from"] != "?":
            a, b = link["from"].split(".")[0], link["to"].split(".")[0]
            if a != b:
                edges[(a, b)] += 1
    for (a, b), n in sorted(edges.items()):
        lines.append(f"  s{index[a]} -->|{n}| s{index[b]}")
    lines.append("```")
    return "\n".join(lines)


def system_graph(model, system):
    pages = model["pages"]
    mine = {p for p in pages if p.startswith(system + ".")}
    links = [l for l in model["links"] if l["to"] in mine or l["from"] in mine]
    shown = sorted(mine | {l["to"] for l in links} | {l["from"] for l in links if l["from"] != "?"})
    index = {p: i for i, p in enumerate(shown)}
    lines = ["```mermaid", "flowchart LR"]
    classes = defaultdict(list)
    for pid in shown:
        lines.append(node(index[pid], pages[pid], model))
        if pid not in mine:
            classes["ext"].append(f"n{index[pid]}")
        elif released(model, pid):
            classes["released"].append(f"n{index[pid]}")
        elif stage(model, pid) in IMPLEMENTED:
            classes["built"].append(f"n{index[pid]}")
        if pid in mine and pages[pid]["confidence"] == "待核实":
            classes["unverified"].append(f"n{index[pid]}")
    if any(l["from"] == "?" for l in links):
        lines.append('  unk(("?"))')
    for link in links:
        src = "unk" if link["from"] == "?" else f"n{index[link['from']]}"
        text = link["trigger"]
        if "when" in link:
            text += " · " + model["conditions"][link["when"]]["name"]
        arrow = "-.->" if link["confidence"] != "已证实" else "-->"
        lines.append(f'  {src} {arrow}|"{label(text)}"| n{index[link["to"]]}')
    lines += ["  classDef released fill:#c8e6c9,stroke:#2e7d32",
              "  classDef built fill:#bbdefb,stroke:#1565c0",
              "  classDef unverified stroke:#e65100,stroke-dasharray:4 3",
              "  classDef ext fill:#f5f5f5,stroke:#9e9e9e,color:#757575"]
    lines += [f"  class {','.join(ids)} {name}" for name, ids in classes.items()]
    lines.append("```")
    return "\n".join(lines)


def render(model, result):
    pages = model["pages"]
    systems = sorted({p.split(".")[0] for p in pages})
    out = ["<!-- 自动生成，勿手改：replica map status <项目> --write -->", "# 界面地图状态", "",
           f"生成日期 {datetime.date.today().isoformat()}。数据源是 `docs/replica/map/`，图例：绿色已放行，蓝色已实现，"
           "橙色虚线边框待核实，虚线箭头未证实，灰色是其他系统的页面。", "", "## 总览", "",
           "| 系统 | 页面 | 已证实 | 推测 | 待核实 | 已采集 | 已实现 | 基准验收 | 已放行 |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    total = Counter()
    for s in systems:
        ids = [p for p in pages if p.startswith(s + ".")]
        conf = Counter(pages[p]["confidence"] for p in ids)
        row = {"页面": len(ids), "已证实": conf["已证实"], "推测": conf["推测"], "待核实": conf["待核实"],
               "已采集": sum(model["progress"].get(p, {}).get("capture") == "已采集" for p in ids),
               "已实现": sum(stage(model, p) in IMPLEMENTED for p in ids),
               "基准验收": sum(stage(model, p) == "基准验收" for p in ids),
               "已放行": sum(released(model, p) for p in ids)}
        total.update(row)
        out.append(f"| {s} | " + " | ".join(str(row[k]) for k in row) + " |")
    out.append("| **合计** | " + " | ".join(f"**{total[k]}**" for k in
               ("页面", "已证实", "推测", "待核实", "已采集", "已实现", "基准验收", "已放行")) + " |")
    out += ["", "## 缺口", ""]
    gaps = {k: v for k, v in result["gaps"].items() if v}
    if not gaps:
        out.append("没有缺口。")
    for key, items in gaps.items():
        shown = "、".join(f"`{i}`" for i in items[:8]) + (f" 等 {len(items)} 项" if len(items) > 8 else "")
        out.append(f"- **{GAP_TITLES.get(key, key)}**（{len(items)}）：{shown}")
    out += ["", "## 下一批可开工的页面", "",
            "依赖和入口都已实现的页面。同一系统内按顺序串行，不同系统可以并行。公共组件排在前面。", ""]
    queue = next_tasks(model)
    if not queue:
        out.append("没有可开工的页面。")
    else:
        out += ["| 系统 | 并行首项 | 其后（串行） | 认领 |", "|---|---|---|---|"]
        for s, items in queue.items():
            first, rest = items[0], items[1:4]
            out.append(f"| {s} | `{first[0]}` | {'、'.join(f'`{p}`' for p, _ in rest) or '—'}"
                       f"{' 等' if len(items) > 4 else ''} | {first[1] or '—'} |")
    out += ["", "## 系统关系", "", overview_graph(model), "", "## 各系统页面图", ""]
    for s in systems:
        out += [f"<details><summary>{s}</summary>", "", system_graph(model, s), "", "</details>", ""]
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("root", type=Path)
    parser.add_argument("--write", action="store_true", help="write docs/replica/STATUS.md, otherwise print")
    args = parser.parse_args()
    base = args.root.resolve() / check_map.MAP_DIR
    if not base.is_dir():
        print(json.dumps({"issues": [f"缺少 {check_map.MAP_DIR}"]}, ensure_ascii=False))
        return 1
    result = check_map.report(base)
    model, issues = load(base) if not result["issues"] else (None, result["issues"])
    if issues:
        print(json.dumps({"issues": issues}, ensure_ascii=False, indent=2))
        return 1
    text = render(model, result)
    if args.write:
        target = base.parent / "STATUS.md"
        target.write_text(text, encoding="utf-8")
        print(json.dumps({"written": str(target)}, ensure_ascii=False))
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
