"""Generate docs/replica/STATUS.md from the map: progress, gaps, next tasks and Mermaid graphs.

The map is the source. STATUS.md is derived and must not be edited by hand.
Exit 0 for OK, 1 when the map has issues, 2 for input errors.
"""

import argparse
import datetime
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_map  # noqa: E402

SHAPES = {"弹窗": '("{}")', "入口": '{{{{"{}"}}}}', "公共组件": '[["{}"]]', "常驻": '[["{}"]]', "提示": '("{}")'}
GAP_TITLES = {
    "orphan_pages": "有页面但没入口",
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


def section(text, title):
    """Lines under `## title`, up to the next heading of the same level."""
    found = re.search(rf"^## {title}[ \t]*$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    return found[1].splitlines() if found else []


SCOPE = "docs/replica/scope.md"


def scope_files(root):
    """The scope file. Projects from before it existed keep the same sections in an ADR."""
    own = root / SCOPE
    return [own] if own.is_file() else sorted((root / "docs/adr").glob("*.md"))


def scope_texts(root):
    return [d.read_text(encoding="utf-8") for d in scope_files(root)]


def dated(text):
    """True when text holds a real YYYY-MM-DD date."""
    for found in re.findall(r"\d{4}-\d{2}-\d{2}", text):
        try:
            datetime.date.fromisoformat(found)
            return True
        except ValueError:
            pass
    return False


def scope_confirmed(texts):
    return any(dated(line) for t in texts for line in re.findall(r"^范围确认[:：].*$", t, re.MULTILINE))


MECHANICS = "docs/replica/mechanics.tsv"
MECHANIC_FIELDS = ["id", "name", "rule", "source", "status", "evidence", "ignore", "gap"]
MECHANIC_STATES = ("未扫描", "静态发现", "分支已定位", "已对齐")


def mechanics(root):
    """(rows, issues) from mechanics.tsv. A missing file gives (None, [])."""
    path = root / MECHANICS
    if not path.is_file():
        return None, []
    lines = [l for l in path.read_text(encoding="utf-8-sig").splitlines() if l.strip()]
    if not lines or lines[0].split("\t") != MECHANIC_FIELDS:
        return [], [f"mechanics.tsv: 固定表头应为 {MECHANIC_FIELDS}"]
    rows, issues, seen = [], [], set()
    for n, line in enumerate(lines[1:], 2):
        values = line.split("\t")
        if len(values) != len(MECHANIC_FIELDS):
            issues.append(f"mechanics.tsv:{n}: 需要 {len(MECHANIC_FIELDS)} 列，实际 {len(values)}")
            continue
        item = dict(zip(MECHANIC_FIELDS, (v.strip() for v in values)))
        if not re.fullmatch(r"[a-z0-9]+(?:[.-][a-z0-9]+)*", item["id"]) or item["id"] in seen:
            issues.append(f"mechanics.tsv:{n}: id 要唯一，小写加连字符：{item['id']!r}")
        if item["status"] not in MECHANIC_STATES:
            issues.append(f"mechanics.tsv:{n}: status 只能是 {'、'.join(MECHANIC_STATES)}")
        seen.add(item["id"])
        rows.append(item)
    return rows, issues


def unaligned(rows):
    return [r["id"] for r in rows or [] if not r["ignore"] and r["status"] != "已对齐"]


def unrecorded_ignores(root, ids, by_system=True):
    """Ignored IDs with no dated row in the 忽略清单. A page may be covered by its system; a mechanic may not."""
    named = set()
    for text in scope_texts(root):
        for line in section(text, "忽略清单"):
            if line.startswith("|") and dated(line):
                named.update(re.findall(r"[a-z0-9]+(?:[.-][a-z0-9]+)*", line.strip().strip("|").split("|")[0]))
    return [i for i in ids if i not in named and not (by_system and i.split(".")[0] in named)]


def evidence_file(item):
    """The project file an evidence item points to, or None for static: and code: references."""
    if re.match(r"(static|code):.+", item):
        return None
    return item.removeprefix("capture:").split("#")[0]


def evidence_items(value):
    return value if isinstance(value, list) else [value] if value else []


def bad_evidence(root, value):
    """Evidence items that should be a file in the project and are not."""
    return [i for i in evidence_items(value)
            if (path := evidence_file(i)) is not None and not (path and (root / path).is_file())]


def mechanic_issues(root):
    """What stops the mechanics list from passing a whole-project freeze."""
    rows, issues = mechanics(root)
    if rows is None:
        return [f"缺少 {MECHANICS}，先列机制清单"]
    if issues:
        return issues[:5]
    if not rows:
        if any(dated(line) for t in scope_texts(root) for line in re.findall(r"^无独立机制[:：].*$", t, re.MULTILINE)):
            return []
        return ["机制清单是空的。确实没有就在范围文件写“无独立机制：日期”"]
    left = unaligned(rows)
    if left:
        issues.append(f"{len(left)} 条机制没对齐（如 {left[0]}）")
    for item in rows:
        if item["ignore"]:
            continue
        if item["status"] == "已对齐" and not item["evidence"]:
            issues.append(f"机制 {item['id']}: 已对齐但没有 evidence")
        for bad in bad_evidence(root, [e for e in item["evidence"].split(";") if e]):
            issues.append(f"机制 {item['id']}: evidence {bad!r} 找不到")
    for pid in unrecorded_ignores(root, [r["id"] for r in rows if r["ignore"]], by_system=False):
        issues.append(f"机制 {pid}: 被忽略，但范围文件的忽略清单里没有带日期的记录（机制要写完整 id）")
    return issues


def stage(model, root):
    """(stage name, what to do next), worked out from the files alone."""
    texts = scope_texts(root)
    pages = model["pages"]
    if not pages:
        return "提取", "页面清单还是空的。用 gktlab-replica-extract 提取。"
    if not scope_confirmed(texts):
        return "定范围", "回答范围问卷（需要你）。确认后在范围文件写“范围确认：日期”。"
    live = [p for p in pages if not ignored(model, p)]
    unfinished = [p for p in live if not released(model, p) and pages[p]["confidence"] != "待核实"]
    if unfinished:
        if not any(row(model, p).get("visual") == "是" for p in live):
            return "重建 · 样板", "挑一条代表路线做到通、对、像。"
        if any(row(model, p).get("logic") != "是" for p in unfinished):
            return "重建 · 铺开", "按下面的待通、待对清单做。"
        return "重建 · 精修", "按下面的待像清单做；缺原版画面的开试玩采集。"
    problems = mechanic_issues(root)
    if problems:
        return "重建 · 机制", f"页面做完了，机制清单还过不了：{problems[0]}（docs/replica/mechanics.tsv）。"
    unsure = [p for p in live if pages[p]["confidence"] == "待核实"]
    if unsure:
        return "重建 · 待核实", f"还有 {len(unsure)} 个页面待核实。逐个查清要不要做，查清前不能整体冻结。"
    if any(line.startswith("|") and dated(line)
           for t in texts for line in section(t, "冻结")):
        return "派生版本", "用 gktlab-replica-variant。"
    return "冻结", "走通串联路径后运行 replica freeze（需要你确认）。"


def todo_lists(model):
    """Pages waiting for 对, for 像, for capture, and captured but not yet compared."""
    lists = {"待对": [], "待像": [], "待补采": [], "已补采，待对比": []}
    for pid in sorted(model["pages"]):
        if ignored(model, pid):
            continue
        r = row(model, pid)
        gap = r.get("gap") or ""
        if gap.startswith("需补采"):
            lists["待补采"].append(pid)
        elif gap.startswith("已补采"):
            lists["已补采，待对比"].append(pid)
        if r.get("works") == "是" and r.get("logic") != "是":
            lists["待对"].append(pid)
        elif r.get("logic") == "是" and not r.get("visual") and not gap.startswith("需补采"):
            lists["待像"].append(pid)
    return lists


def shortlist(items, limit):
    return "、".join(f"`{i}`" for i in items[:limit]) + (f" 等 {len(items)} 项" if len(items) > limit else "")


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


def render(model, result, root=None):
    pages = model["pages"]
    systems = sorted({p.split(".")[0] for p in pages})
    out = ["<!-- 自动生成，勿手改：replica map status <项目> --write -->", "# 复刻进度", "",
           f"生成日期 {datetime.date.today().isoformat()}。通：能进能出、功能可用。对：逻辑和条件已核对。"
           "像：已对照原版画面。总数不含忽略的页面。", "",
           "| 系统 | 通 | 对 | 像 | 忽略 | 页面待核实 |", "|---|---:|---:|---:|---:|---:|"]
    if root:
        name, todo = stage(model, root)
        at = out.index("# 复刻进度") + 2
        out[at:at] = [f"**现在：{name}**。下一步：{todo}", ""]

    def cells(ids):
        live = [p for p in ids if not ignored(model, p)]
        counts = [sum(row(model, p).get(k) == "是" or (k == "visual" and row(model, p).get(k) == "不适用")
                      for p in live) for k in ("works", "logic", "visual")]
        return [f"{n}/{len(live)}" for n in counts] + [
            str(len(ids) - len(live)), str(sum(pages[p]["confidence"] == "待核实" for p in live))]

    for s in systems:
        out.append(f"| {s} | " + " | ".join(cells([p for p in pages if p.startswith(s + ".")])) + " |")
    out.append("| **合计** | " + " | ".join(f"**{c}**" for c in cells(list(pages))) + " |")
    if root:
        rows, problems = mechanics(root)
        out += ["", "## 机制", ""]
        if rows is None:
            out.append("还没有 `docs/replica/mechanics.tsv`。")
        else:
            live = [r for r in rows if not r["ignore"]]
            left = unaligned(rows)
            seen = sum("capture:" in r["evidence"] for r in live)
            out.append(f"已对齐 {len(live) - len(left)}/{len(live)}，其中在原版上观察过 {seen} 条。")
            if left:
                out += ["", f"未对齐：{shortlist(left, 30)}"]
            out += problems
    out += ["", "## 缺口", ""]
    gaps = {k: v for k, v in result["gaps"].items() if v}
    if not gaps:
        out.append("没有缺口。")
    for key, items in gaps.items():
        out.append(f"- **{GAP_TITLES.get(key, key)}**（{len(items)}）：{shortlist(items, 8)}")
    out += ["", "## 待通：下一批可开工的页面", "",
            "依赖和入口都已通的页面。同一系统按顺序一个个做，不同系统可以同时做。公共组件排在前面。", ""]
    queue = next_tasks(model)
    if not queue:
        out.append("没有可开工的页面。")
    else:
        out += ["| 系统 | 先做 | 接着做 | 谁在做 |", "|---|---|---|---|"]
        for s, items in queue.items():
            first, rest = items[0], items[1:4]
            out.append(f"| {s} | `{first[0]}` | {'、'.join(f'`{p}`' for p, _ in rest) or '—'}"
                       f"{' 等' if len(items) > 4 else ''} | {first[1] or '—'} |")
    for title, items in todo_lists(model).items():
        out += ["", f"## {title}（{len(items)}）", "", shortlist(items, 30) or "无。"]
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
        legacy = (args.root / "docs/replica/interaction-paths.tsv").is_file()
        hint = "这是旧路径表项目：用 replica paths inspect 看进度，迁移到页面清单前不能冻结" if legacy \
            else "现在：立项。下一步：运行 replica init"
        print(json.dumps({"issues": [f"缺少 {check_map.MAP_DIR}。{hint}"]}, ensure_ascii=False))
        return 1
    result = check_map.report(base)
    model, issues = load(base) if not result["issues"] else (None, result["issues"])
    if issues:
        print(json.dumps({"issues": issues}, ensure_ascii=False, indent=2))
        return 1
    text = render(model, result, args.root.resolve())
    if args.write:
        target = base.parent / "STATUS.md"
        target.write_text(text, encoding="utf-8")
        print(json.dumps({"written": str(target)}, ensure_ascii=False))
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
