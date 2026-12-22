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

SHAPES = {"弹窗": '("{}")', "入口": '{{{{"{}"}}}}', "公共组件": '[["{}"]]', "常驻": '[["{}"]]', "提示": '("{}")'}
GAP_TITLES = {
    "orphan_pages": "孤儿页面（有页面没入口）",
    "unknown_origin_links": "起点未知的链接",
    "unknown_conditions": "条件未查明",
    "unused_conditions": "未被引用的条件",
    "pages_without_source": "没有 source 的页面",
    "coverage_pending": "待判资源",
    "resources_unmapped": "清单里未登记的资源",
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
            "conditions": {k: v[1] for k, v in conditions.items()}, "progress": progress}, []


def row(model, pid):
    return model["progress"].get(pid, {})


def ignored(model, pid):
    return bool(row(model, pid).get("ignore"))


def works(model, pid):
    return row(model, pid).get("works") == "是"


def released(model, pid):
    r = row(model, pid)
    return r.get("works") == "是" and r.get("logic") == "是" and r.get("visual") in ("是", "不适用")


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
        if works(model, pid) or ignored(model, pid):
            continue
        if any(not works(model, d) for d in page.get("deps", [])):
            continue
        entered = page.get("root") or page["kind"] in check_map.NO_ENTRY_NEEDED or not incoming[pid] \
            or any(f == "?" or works(model, f) for f in incoming[pid])
        if entered:
            claim = model["progress"].get(pid, {}).get("claim")
            ready[pid.split(".")[0]].append((page["kind"] != "公共组件", pid, claim))
    return {system: [(pid, claim) for _, pid, claim in sorted(items)] for system, items in sorted(ready.items())}


def overview_graph(model):
    systems = sorted({p.split(".")[0] for p in model["pages"]})
    index = {s: i for i, s in enumerate(systems)}
    lines = ["```mermaid", "flowchart LR"]
    for s in systems:
        ids = [p for p in model["pages"] if p.startswith(s + ".") and not ignored(model, p)]
        done = sum(works(model, p) for p in ids)
        lines.append(f'  s{index[s]}["{s}<br/>通 {done}/{len(ids)}"]')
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
        elif ignored(model, pid):
            classes["ext"].append(f"n{index[pid]}")
        elif released(model, pid):
            classes["released"].append(f"n{index[pid]}")
        elif works(model, pid):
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
    out = ["<!-- 自动生成，勿手改：replica map status <项目> --write -->", "# 复刻进度", "",
           f"生成日期 {datetime.date.today().isoformat()}。通：能进能出、功能可用。对：逻辑和条件已核对。"
           "像：已对照原版画面。分母不含忽略页面。", "",
           "| 系统 | 通 | 对 | 像 | 忽略 | 页面待核实 |", "|---|---:|---:|---:|---:|---:|"]

    def cells(ids):
        live = [p for p in ids if not ignored(model, p)]
        counts = [sum(row(model, p).get(k) == "是" or (k == "visual" and row(model, p).get(k) == "不适用")
                      for p in live) for k in ("works", "logic", "visual")]
        return [f"{n}/{len(live)}" for n in counts] + [
            str(len(ids) - len(live)), str(sum(pages[p]["confidence"] == "待核实" for p in live))]

    for s in systems:
        out.append(f"| {s} | " + " | ".join(cells([p for p in pages if p.startswith(s + ".")])) + " |")
    out.append("| **合计** | " + " | ".join(f"**{c}**" for c in cells(list(pages))) + " |")
    out += ["", "## 缺口", ""]
    gaps = {k: v for k, v in result["gaps"].items() if v}
    if not gaps:
        out.append("没有缺口。")
    for key, items in gaps.items():
        shown = "、".join(f"`{i}`" for i in items[:8]) + (f" 等 {len(items)} 项" if len(items) > 8 else "")
        out.append(f"- **{GAP_TITLES.get(key, key)}**（{len(items)}）：{shown}")
    out += ["", "## 下一批可开工的页面", "",
            "依赖和入口都已通的页面。同一系统内按顺序串行，不同系统可以并行。公共组件排在前面。", ""]
    queue = next_tasks(model)
    if not queue:
        out.append("没有可开工的页面。")
    else:
        out += ["| 系统 | 并行首项 | 其后（串行） | 认领 |", "|---|---|---|---|"]
        for s, items in queue.items():
            first, rest = items[0], items[1:4]
            out.append(f"| {s} | `{first[0]}` | {'、'.join(f'`{p}`' for p, _ in rest) or '—'}"
                       f"{' 等' if len(items) > 4 else ''} | {first[1] or '—'} |")
    out += ["", "## 系统关系", "", "绿色：通、对、像齐全。蓝色：已通。橙色虚线框：页面待核实。虚线箭头：跳转未证实。"
            "灰色：其他系统或已忽略。", "", overview_graph(model), "", "## 各系统页面图", ""]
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
