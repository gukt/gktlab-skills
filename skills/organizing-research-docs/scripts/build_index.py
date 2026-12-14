#!/usr/bin/env python3
"""根据各文档头部生成调研索引、检查头部是否合规，并可补齐缺失的头部。

文档头部（标题之后，四行）：
    状态: 现行 | 草稿 | 已作废（2026-12-05，被 xxx.md 取代）
    日期: 创建 2026-11-25 · 更新 2026-12-07
    范围: 一句话
    证据: 位置

用法：
    build_index.py <文档目录>                     生成/刷新索引（写 README.md 的标记区间）
    build_index.py <文档目录> --check             只检查，有警告返回非 0，不写文件
    build_index.py <文档目录> --fix               补齐缺失的头部（直接写入）
    build_index.py <文档目录> --fix --dry-run     同上但只预览改动，不写文件
    build_index.py <文档目录> --dry-run           只打印索引表，不写 README.md

    build_index.py refs <路径>...                 删除或移动前查入向引用：谁引用了这些路径（有引用返回 1）

--fix 只处理“四个头部字段一个都没有”的文档：在标题后插入头部，创建/更新日期取自 git 历史
（无历史则取文件时间），状态默认“草稿”，范围/证据写“待补”。已有部分字段的文档不动，只报告。
绝不修改正文；会拒绝改动有未提交修改或未被 git 跟踪的文件（--force 可跳过）。
“待补”占位符会让 --check 继续报警告，补齐前不会被当成合规。
"""
from __future__ import annotations
import argparse
import difflib
import re
import subprocess
import sys
from datetime import date, datetime
from pathlib import Path

START, END = "<!-- index:start -->", "<!-- index:end -->"
FIELDS = ("状态", "日期", "范围", "证据")
SKIP = {"README.md"}
PLACEHOLDER = "待补"


def parse(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()[:15]
    title = next((l[2:].strip() for l in lines if l.startswith("# ")), path.stem)
    head = {}
    for line in lines:
        m = re.match(r"^(状态|日期|范围|证据)\s*[:：]\s*(.*)$", line.strip())
        if m:
            head[m.group(1)] = m.group(2).strip()
    status = head.get("状态", "")
    dates = re.findall(r"\d{4}-\d{2}-\d{2}", head.get("日期", ""))
    kind = ("已作废" if status.startswith("已作废") else "草稿" if status.startswith("草稿")
            else "现行" if status.startswith("现行") else "")
    return {
        "file": path, "title": title, "status": status, "kind": kind,
        "created": dates[0] if dates else "", "updated": dates[-1] if dates else "",
        "scope": head.get("范围", ""), "evidence": head.get("证据", ""),
        "present": [f for f in FIELDS if f in head], "missing": [f for f in FIELDS if f not in head],
        "topic": path.stem.split("-")[0],
    }


def build(docs: Path, stale_days: int) -> tuple[str, list[str]]:
    items = [parse(p) for p in sorted(docs.rglob("*.md")) if p.name not in SKIP]
    warnings = []
    today = date.today()
    for it in items:
        rel = it["file"].relative_to(docs).as_posix()
        if it["missing"]:
            warnings.append(f"头部缺字段 {'/'.join(it['missing'])}: {rel}")
        if "状态" in it["present"] and it["kind"] == "":
            warnings.append(f"状态写法无法识别（应以 现行/草稿/已作废 开头）: {rel}")
        if it["kind"] == "已作废" and not re.search(r"\d{4}-\d{2}-\d{2}", it["status"]):
            warnings.append(f"已作废但缺作废日期: {rel}")
        if it["file"].stem.endswith("-overview") and not re.search(
                r"^#{2,3}\s*相关资源", it["file"].read_text(encoding="utf-8"), re.M):
            warnings.append(f"总览缺“## 相关资源”一节（列出 adr/data/artifacts/tools 中的关联内容）: {rel}")
        if PLACEHOLDER in (it["scope"], it["evidence"]):
            warnings.append(f"范围/证据仍是占位符“{PLACEHOLDER}”，请补写: {rel}")
        if it["kind"] == "现行" and it["updated"]:
            age = (today - date.fromisoformat(it["updated"])).days
            if age > stale_days:
                warnings.append(f"现行文档已 {age} 天未更新，请确认是否仍有效: {rel}")
    by_topic: dict[str, list[dict]] = {}
    for it in items:
        by_topic.setdefault(it["topic"], []).append(it)
    out = []
    for topic in sorted(by_topic):
        group = by_topic[topic]
        # 总览文档在最前，其余按更新日期倒序；作废的沉底
        group.sort(key=lambda i: (
            i["kind"] == "已作废",
            not i["file"].stem.endswith("-overview"),
            -int(i["updated"].replace("-", "") or 0),
        ))
        out += [f"### {topic}", "", "| 文档 | 范围 | 状态 | 更新 |", "| --- | --- | --- | --- |"]
        for i in group:
            rel = i["file"].relative_to(docs).as_posix()
            scope = i["scope"].replace("|", "\\|")
            out.append(f"| [{i['title']}]({rel}) | {scope} | {i['status'] or '—'} | {i['updated'] or '—'} |")
        out.append("")
    return "\n".join(out), warnings


# ---------- --fix ----------

def git(path: Path, *args: str) -> str | None:
    try:
        r = subprocess.run(["git", "-C", str(path.parent), *args], capture_output=True, text=True)
        return r.stdout if r.returncode == 0 else None
    except FileNotFoundError:
        return None


def file_dates(path: Path) -> tuple[str, str, str]:
    """返回 (创建, 更新, 来源)。优先 git 历史（跟随改名），否则文件时间。"""
    out = git(path, "log", "--follow", "--format=%as", "--", path.name)
    days = out.split() if out else []
    if days:
        return days[-1], days[0], "git"
    day = datetime.fromtimestamp(path.stat().st_mtime).strftime("%Y-%m-%d")
    return day, day, "文件时间"


def is_clean(path: Path) -> bool:
    """已被 git 跟踪且没有未提交修改。"""
    out = git(path, "status", "--porcelain", "--", path.name)
    return out is not None and out.strip() == ""


def plan_header(path: Path, default_status: str) -> tuple[str | None, str, str]:
    """返回 (新全文或 None, 说明, 日期来源)。"""
    info = parse(path)
    if info["present"]:
        return None, f"已有部分字段（{'/'.join(info['present'])}），需人工处理", ""
    text = path.read_text(encoding="utf-8")
    lines = text.split("\n")
    idx = next((i for i, l in enumerate(lines[:15]) if l.startswith("# ")), None)
    if idx is None:
        return None, "前 15 行没有一级标题，无法定位插入位置", ""
    created, updated, src = file_dates(path)
    header = [f"状态: {default_status}", f"日期: 创建 {created} · 更新 {updated}",
              f"范围: {PLACEHOLDER}", f"证据: {PLACEHOLDER}"]
    new = lines[: idx + 1] + [""] + header
    rest = lines[idx + 1:]
    if rest and rest[0].strip() != "":
        new.append("")
    new += rest
    return "\n".join(new), "补齐四行头部", src


def run_fix(docs: Path, dry_run: bool, force: bool, default_status: str) -> int:
    apply = not dry_run
    targets = [p for p in sorted(docs.rglob("*.md")) if p.name not in SKIP]
    fixable, manual, refused = [], [], []
    for p in targets:
        new, note, src = plan_header(p, default_status)
        rel = p.relative_to(docs).as_posix()
        if new is None:
            if parse(p)["missing"]:
                manual.append((rel, note))
            continue
        if not force and not is_clean(p):
            refused.append(rel)
            if apply:
                continue
        fixable.append((p, rel, new, src))
    for p, rel, new, src in fixable:
        if apply:
            p.write_text(new, encoding="utf-8")
        else:
            old = p.read_text(encoding="utf-8").splitlines()
            diff = difflib.unified_diff(old, new.splitlines(), f"a/{rel}", f"b/{rel}", n=1, lineterm="")
            print("\n".join(list(diff)[:14]))
            print()
    verb = "已补头部" if apply else "将补头部（预览，未写入）"
    srcs = {s for *_, s in fixable}
    print(f"{verb}: {len(fixable)} 份；日期来源: {', '.join(sorted(srcs)) or '—'}")
    if refused:
        tip = "已拒绝" if apply else "上面的预览包含它们，但实际执行时会被拒绝"
        print(f"有未提交修改或未被 git 跟踪（{tip}；--force 可跳过）: {len(refused)} 份", file=sys.stderr)
        for r in refused[:10]:
            print("  -", r, file=sys.stderr)
    if manual:
        print(f"需人工处理: {len(manual)} 份", file=sys.stderr)
        for r, n in manual[:10]:
            print(f"  - {r}: {n}", file=sys.stderr)
    if not apply and fixable:
        print("确认无误后去掉 --dry-run 执行。补完后范围/证据仍是“待补”，需要逐份写成一句话。")
    return 0


# ---------- refs ----------

def repo_root() -> Path:
    r = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return Path(r.stdout.strip()) if r.returncode == 0 and r.stdout.strip() else Path.cwd()


def candidate_files(root: Path) -> list[Path]:
    r = subprocess.run(["git", "-C", str(root), "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
                       capture_output=True)
    if r.returncode == 0 and r.stdout:
        return [root / n for n in r.stdout.decode("utf-8", "replace").split("\0") if n]
    skip = {".git", "node_modules", "Library", "Temp", "obj"}
    return [p for p in root.rglob("*") if p.is_file() and not (set(p.relative_to(root).parts) & skip)]


def run_refs(paths: list[str], limit: int) -> int:
    root = repo_root()
    targets = []
    for raw in paths:
        p = Path(raw).resolve()
        try:
            rel = p.relative_to(root).as_posix().rstrip("/")
        except ValueError:
            print(f"路径不在仓库内: {raw}", file=sys.stderr)
            return 2
        targets.append((rel, p))
    files = candidate_files(root)
    def weak_match(i: int, text: str) -> bool:
        """文件名匹配：无目录前缀，或前缀（去掉开头的 ./ ../）是目标路径的结尾部分才算。"""
        rel = targets[i][0]
        for m in npats[i].finditer(text):
            prefix = re.sub(r"^(?:\.{1,2}/)+", "", m.group(1))
            if prefix == "" or ("/" + rel).endswith("/" + prefix + targets[i][1].name):
                return True
        return False

    # 路径边界：前面不能紧贴名字字符，后面不能紧接名字字符（避免 level-solver 误中 level-solver-bench）
    pats = [re.compile(r"(?<![\w-])" + re.escape(rel) + r"(?![\w-])(?!\.\w)") for rel, _ in targets]
    inside = [{f.resolve() for f in files if f.resolve() == p or p in f.resolve().parents} for _, p in targets]
    # 文件目标另加“按文件名”的弱匹配：同目录的相对链接常只写文件名，路径匹配会漏掉
    npats = [None if p.is_dir() else re.compile(r"(?<![\w-])((?:[\w.@-]+/)*)" + re.escape(p.name) + r"(?![\w-])(?!\.\w)")
             for _, p in targets]
    hits: list[dict[str, list[tuple[int, str]]]] = [{} for _ in targets]
    weak: list[dict[str, list[tuple[int, str]]]] = [{} for _ in targets]
    for f in files:
        if not f.is_file() or f.stat().st_size > 2_000_000:
            continue
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        fr, name = f.resolve(), f.relative_to(root).as_posix()
        for i, pat in enumerate(pats):
            if fr in inside[i]:
                continue
            strong = pat.search(text)
            if not strong and (npats[i] is None or not weak_match(i, text)):
                continue
            bucket = hits[i] if strong else weak[i]
            for n, line in enumerate(text.splitlines(), 1):
                if (pat.search(line) if strong else weak_match(i, line)):
                    bucket.setdefault(name, []).append((n, line.strip()[:100]))
    found_any = False
    def show(by_file, title):
        print(f"  {title}：")
        for f, items in list(by_file.items())[:limit]:
            print(f"  - {f}:{items[0][0]}  {items[0][1]}" + (f"  （共 {len(items)} 处）" if len(items) > 1 else ""))
        if len(by_file) > limit:
            print(f"  ... 另有 {len(by_file) - limit} 个文件（--limit 调整）")

    for (rel, p), by_file, by_name in zip(targets, hits, weak):
        print(f"## {rel}" + (" /" if p.is_dir() else ""))
        if not by_file and not by_name:
            print("  无其他文件引用，可以删除或移动。")
            continue
        found_any = True
        if by_file:
            show(by_file, f"被 {len(by_file)} 个文件按路径引用")
        if by_name:
            show(by_name, f"另有 {len(by_name)} 个文件按文件名提到（弱匹配，可能是相对链接，也可能是同名误报）")
    print("\n说明：按仓库相对路径匹配，文件另按文件名弱匹配；别名表、拼接出来的路径、仓库外的引用查不到。", file=sys.stderr)
    return 1 if found_any else 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "refs":
        rp = argparse.ArgumentParser(prog="build_index.py refs", description="查询谁引用了这些路径")
        rp.add_argument("paths", nargs="+")
        rp.add_argument("--limit", type=int, default=15, help="每个路径最多列出的引用文件数")
        a = rp.parse_args(sys.argv[2:])
        return run_refs(a.paths, a.limit)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("docs", type=Path)
    ap.add_argument("--readme", type=Path)
    ap.add_argument("--stale-days", type=int, default=60)
    ap.add_argument("--check", action="store_true", help="只检查，不写文件")
    ap.add_argument("--fix", action="store_true", help="补齐缺失的头部（直接写入）")
    ap.add_argument("--dry-run", action="store_true", help="只预览，不写任何文件")
    ap.add_argument("--force", action="store_true", help="--fix 时跳过“未提交修改”保护")
    ap.add_argument("--default-status", default="草稿", help="自动补头部时的状态，默认 草稿")
    a = ap.parse_args()
    if a.fix:
        return run_fix(a.docs, a.dry_run, a.force, a.default_status)
    table, warnings = build(a.docs, a.stale_days)
    for w in warnings:
        print("警告:", w, file=sys.stderr)
    if a.check:
        return 1 if warnings else 0
    if a.dry_run:
        print(table)
        return 0
    readme = a.readme or a.docs / "README.md"
    block = f"{START}\n<!-- 由 build_index.py 生成，请勿手改此区间 -->\n\n{table}\n{END}"
    text = readme.read_text(encoding="utf-8") if readme.exists() else "# 调研索引\n\n"
    if START in text and END in text:
        text = re.sub(re.escape(START) + r".*?" + re.escape(END), lambda _: block, text, flags=re.S)
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    readme.write_text(text, encoding="utf-8")
    print(f"已写入 {readme}（{sum(1 for l in table.splitlines() if l.startswith('| ['))} 份文档，{len(warnings)} 条警告）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
