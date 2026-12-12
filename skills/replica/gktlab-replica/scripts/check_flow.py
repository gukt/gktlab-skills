#!/usr/bin/env python3
"""校验 flow.yml、入口 SKILL.md 与路径表。无第三方依赖。

用法：
  check_flow.py                      校验依赖、配方、技能目录、入口流程图与配方行
  check_flow.py --write              刷新 references/flow.md
  check_flow.py --paths PATHS.md     另外读路径表，报告各状态计数与未“可一键到达”的路径
退出码：有错误为 1。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # skills/replica/gktlab-replica
FAMILY = ROOT.parent                                 # skills/replica
ENTRY = ROOT / "SKILL.md"
FLOW_MD = ROOT / "references" / "flow.md"


def parse_flow(path):
    """解析 flow.yml 的受限子集：两层缩进，值为 [a, b] 行内列表。"""
    data, top, sub = {}, None, None
    for raw in path.read_text(encoding="utf-8").splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        key, _, val = raw.strip().partition(":")
        val = val.strip()
        if indent == 0:
            top, data[key] = key, {}
        elif indent == 2:
            if val:
                data[top][key] = [x.strip() for x in val.strip("[]").split(",") if x.strip()]
            else:
                sub, data[top][key] = key, {}
        else:
            data[top][sub][key] = [x.strip() for x in val.strip("[]").split(",") if x.strip()]
    return data


FLOW = parse_flow(ROOT / "references" / "flow.yml")


def closure(names, skills):
    seen, stack = set(), list(names)
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        stack.extend(skills.get(n, []))
    return seen


def mermaid(flow):
    n = lambda x: x.replace("-", "_")
    lines = ["```mermaid", "graph LR"]
    for s, deps in flow["skills"].items():
        if not deps:
            lines.append(f"  {n(s)}[{s}]")
        for d in deps:
            lines.append(f"  {n(d)}[{d}] --> {n(s)}[{s}]")
    for s, deps in flow.get("soft", {}).items():
        for d in deps:
            lines.append(f"  {n(d)}[{d}] -.-> {n(s)}[{s}]")
    for s, deps in flow.get("conditional", {}).items():
        for d in deps:
            lines.append(f"  {n(d)}[{d}] -. 有关卡时 .-> {n(s)}[{s}]")
    lines.append("```")
    return "\n".join(lines)


def check():
    errs = []
    skills = FLOW["skills"]
    for s, deps in skills.items():
        if not (FAMILY / f"gktlab-replica-{s}" / "SKILL.md").exists():
            errs.append(f"技能目录缺失: gktlab-replica-{s}")
        for d in deps:
            if d not in skills:
                errs.append(f"{s} 依赖未知技能: {d}")
    # 无环
    def visit(n, path):
        if n in path:
            errs.append("依赖成环: " + " -> ".join(path + [n]))
            return
        for d in skills.get(n, []):
            visit(d, path + [n])
    for s in skills:
        visit(s, [])
    for kind in ("soft", "conditional"):
        for s, deps in FLOW.get(kind, {}).items():
            for x in [s] + deps:
                if x not in skills:
                    errs.append(f"{kind} 中出现未知技能: {x}")

    entry = ENTRY.read_text(encoding="utf-8")
    for name, r in FLOW["recipes"].items():
        members, assumes = set(r["members"]), set(r["assumes"])
        have = members | closure(assumes, skills)
        for m in members:
            for d in skills[m]:
                if d not in have:
                    errs.append(f"配方“{name}”含 {m}，但缺它的前置 {d}（加入 members 或 assumes）")
        line = next((l for l in entry.splitlines() if l.startswith("- " + name)), None)
        if line is None:
            errs.append(f"入口 SKILL.md 缺配方行: {name}")
        else:
            for m in members:
                if m not in line and name != "全流程":
                    errs.append(f"入口配方行“{name}”未提到 {m}")

    if not FLOW_MD.exists() or FLOW_MD.read_text(encoding="utf-8") != render_md(FLOW):
        errs.append("references/flow.md 过期：运行 check_flow.py --write")
    if "references/flow.md" not in entry:
        errs.append("入口 SKILL.md 未链接 references/flow.md")
    return errs


def render_md(flow):
    return "# 技能依赖图\n\n由 scripts/check_flow.py 从 flow.yml 生成，勿手改。实线是硬前置，虚线是软前置或条件前置（箭头为“前置 → 技能”）。\n\n" + mermaid(flow) + "\n"


def write():
    FLOW_MD.write_text(render_md(FLOW), encoding="utf-8")
    print("已刷新 references/flow.md")


def report_paths(p):
    if not Path(p).exists():
        print(f"路径表不存在: {p}")
        return
    rows = [l for l in Path(p).read_text(encoding="utf-8").splitlines() if l.startswith("|")]
    if len(rows) < 3:
        print("路径表为空")
        return
    head = [c.strip() for c in rows[0].strip("|").split("|")]
    idx = {h: i for i, h in enumerate(head)}
    for need in ("ID", "状态", "可一键到达"):
        if need not in idx:
            print(f"路径表缺列: {need}")
            return
    counts, blocked = {}, []
    for l in rows[2:]:
        c = [x.strip() for x in l.strip("|").split("|")]
        if len(c) < len(head):
            continue
        counts[c[idx["状态"]]] = counts.get(c[idx["状态"]], 0) + 1
        if c[idx["可一键到达"]] != "是" and not c[idx["可一键到达"]].startswith("不可达"):
            blocked.append(c[idx["ID"]])
    print("状态计数:", counts)
    print("尚不能一键到达（先补 console）:", ", ".join(blocked) or "无")


if __name__ == "__main__":
    if "--write" in sys.argv:
        write()
    errs = check()
    for e in errs:
        print("错误:", e)
    if "--paths" in sys.argv:
        report_paths(sys.argv[sys.argv.index("--paths") + 1])
    print("通过" if not errs else f"{len(errs)} 项错误")
    sys.exit(1 if errs else 0)
