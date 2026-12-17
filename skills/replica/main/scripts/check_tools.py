#!/usr/bin/env python3
"""Read project tool inventories and static references without executing project code."""

import argparse
import ast
import csv
import json
import os
import re
from pathlib import Path

SOURCE = {
    ".py",
    ".swift",
    ".mjs",
    ".js",
    ".cjs",
    ".ts",
    ".sh",
    ".bash",
    ".zsh",
    ".ps1",
    ".cs",
    ".go",
    ".rs",
    ".rb",
    ".bat",
    ".cmd",
    ".lua",
    ".java",
    ".kt",
    ".tsx",
    ".php",
}
TEXT = SOURCE | {".md", ".json", ".toml", ".yml", ".yaml"}
SKIP = {
    ".git",
    ".cache",
    ".venv",
    ".work",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    "bin",
    "obj",
    "Library",
    "Temp",
    "Logs",
    "Packages",
    "output",
}
STATES = {"在用", "按需", "待退役", "已退役"}


def files(folder, skip=()):
    for root, dirs, names in os.walk(folder):
        dirs[:] = sorted(d for d in dirs if d not in SKIP and (Path(root) != folder or d not in skip))
        for name in sorted(names):
            path = Path(root) / name
            if not path.is_symlink():
                yield path


def entries(doc, columns, issues):
    if not doc.is_file() or doc.is_symlink():
        issues.append(f"缺少登记文件 {doc}")
        return
    active = False
    found = False
    for n, line in enumerate(doc.read_text().splitlines(), 1):
        if not line.startswith("|"):
            active = False
            continue
        cells = [c.strip() for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]
        if cells == columns:
            active = found = True
            continue
        if not active or all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        if len(cells) != len(columns) or not all(cells) or cells[columns.index("状态")] not in STATES:
            issues.append(f"{doc}:{n} 登记字段或状态无效")
            continue
        link = re.fullmatch(r"\[[^\]]+\]\(([^)]+)\)", cells[0])
        if not link or ".." in Path(link[1]).parts or Path(link[1]).is_absolute():
            issues.append(f"{doc}:{n} 请用目录内相对链接")
            continue
        yield doc.parent / link[1], cells[columns.index("状态")], cells[-1]
    if not found:
        issues.append(f"{doc} 缺少表头 {' | '.join(columns)}")


TOOL_COLUMNS = ["工具", "状态", "用途", "命令", "输入", "输出", "使用者", "退出条件"]


def tool_entries(doc, issues):
    table = doc.with_name("tools.tsv")
    if not doc.is_file() or doc.is_symlink():
        issues.append(f"缺少登记文件 {doc}")
        return
    body = doc.read_text()
    linked = bool(re.search(r"\]\((?:\./)?tools\.tsv\)", body))
    if not linked and not table.exists() and not table.is_symlink():
        yield from entries(doc, TOOL_COLUMNS, issues)
        return
    if not linked:
        issues.append(f"{doc} 缺少 tools.tsv 链接")
    if any([v.strip() for v in line.strip("|").split("|")] == TOOL_COLUMNS
           for line in body.splitlines() if line.startswith("|")):
        issues.append(f"{doc} 同时存在 Markdown 和 TSV 登记表")
    if not table.is_file() or table.is_symlink():
        issues.append(f"缺少登记文件 {table}")
        return
    try:
        with table.open(encoding="utf-8-sig", newline="") as stream:
            rows = csv.reader(stream, delimiter="\t", strict=True)
            header = next(rows, None)
            if header not in (TOOL_COLUMNS, TOOL_COLUMNS + ["分类"]):
                issues.append(f"{table} 表头应为 {' | '.join(TOOL_COLUMNS)}")
                return
            for cells in rows:
                if len(cells) != len(header) or not all(c.strip() for c in cells) or cells[1] not in STATES:
                    issues.append(f"{table}:{rows.line_num} 登记字段或状态无效")
                    continue
                path = Path(cells[0])
                if path.is_absolute() or ".." in path.parts:
                    issues.append(f"{table}:{rows.line_num} 请用目录内相对路径")
                    continue
                yield table.parent / path, cells[1], cells[7]
    except (csv.Error, UnicodeDecodeError) as error:
        issues.append(f"{table} TSV 读取失败 {error}")


def inspect(project):
    project = project.resolve()
    base = project / "tools"
    issues = []
    known = {}
    groups = set()
    if not project.is_dir() or base.is_symlink() or (base.exists() and not base.is_dir()):
        raise ValueError("expected a project directory with local tools")
    if not base.exists():
        return {"tools": {}, "issues": [], "review": []}
    sources = {p for p in files(base) if p.suffix in SOURCE or (not p.suffix and os.access(p, os.X_OK))}
    root_doc = base / "README.md"
    if (base / "tools.tsv").exists() or (
        root_doc.is_file() and not root_doc.is_symlink()
        and re.search(r"\]\((?:\./)?tools\.tsv\)", root_doc.read_text())
    ):
        groups.add(root_doc)
    for doc, _, _ in entries(base / "README.md", ["工具组", "用途", "状态", "退出条件"], issues):
        if (
            doc.name != "README.md"
            or doc.parent.parent != base
            or doc.parent.is_symlink()
            or doc in groups
        ):
            issues.append(f"无效或重复的工具组 {doc}")
            continue
        groups.add(doc)
    centralized = set()
    for doc in groups - {root_doc}:
        if not doc.is_file() or doc.is_symlink():
            continue
        body = doc.read_text()
        if "](../tools.tsv)" not in body:
            continue
        centralized.add(doc.parent)
        if root_doc not in groups:
            issues.append(f"{doc} 引用缺失的工具总表")
        if doc.with_name("tools.tsv").exists() or any(
            [v.strip() for v in line.strip("|").split("|")] == TOOL_COLUMNS
            for line in body.splitlines() if line.startswith("|")
        ):
            issues.append(f"{doc} 同时使用集中和分组登记表")
    for doc in sorted(groups):
        if doc.parent in centralized:
            continue
        for script, status, reason in tool_entries(doc, issues):
            if doc == root_doc and script.parent != base and base / script.relative_to(base).parts[0] not in centralized:
                issues.append(f"根目录登记表仅收录直属工具和引用总表的工具组 {script}")
                continue
            if script in known:
                issues.append(f"重复登记 {script}")
            known[script] = {"status": status, "exit": reason, "references": [], "dependencies": []}
    for p in sorted(sources - known.keys()):
        issues.append(f"未登记 {p.relative_to(project)}")
    for p in sorted(known.keys() - sources):
        issues.append(f"登记入口缺失 {p.relative_to(project)}")
    targets = {p.relative_to(project).as_posix(): p for p in known}
    for p in files(project, {"data", "artifacts"}):
        inventory = p.name == "tools.tsv" and p.with_name("README.md") in groups
        if (not inventory and p.suffix not in TEXT) or p.stat().st_size > 2**21:
            continue
        rel = p.relative_to(project).as_posix()
        if rel.startswith("docs/migration/"):
            continue
        body = p.read_text(errors="replace")
        if p.is_relative_to(base) and p.suffix != ".md" and re.search(
            r"\.agents/skills|\.codex/skills|gktlab-skills/", body
        ):
            issues.append(f"{rel} 引用技能目录，请复制进项目 tools/ 并登记")
        if inventory or p.suffix == ".md" and (
            p.is_relative_to(base) or rel.startswith("docs/") or p == project / "README.md"
        ):
            for path in set(re.findall(r"(?<![\w/-])tools/[\w./-]+", body)):
                name = path.rstrip(".")
                if (
                    Path(name).suffix in SOURCE
                    and ".." not in Path(name).parts
                    and not (project / name).is_file()
                ):
                    issues.append(f"{rel} 命令引用缺失 {name}")
        if inventory or p in groups or p == base / "README.md":
            continue
        refs = {q for name, q in targets.items() if name in body}
        if p.is_relative_to(base):
            refs.update(q for q in known if q.name in body and q != p)
            if p.name == "package.json":
                for name in re.findall(
                    r"(?:node|python3|bash)\s+([\w./-]+\.(?:mjs|js|cjs|py|sh))\b", body
                ):
                    if not (p.parent / name).is_file():
                        issues.append(f"{rel} 包命令引用缺失 {name}")
            if p.suffix == ".py":
                try:
                    tree = ast.parse(body)
                except SyntaxError as error:
                    issues.append(f"{rel} {error}")
                    continue
                for node in ast.walk(tree):
                    names = []
                    if isinstance(node, ast.ImportFrom):
                        names = [node.module] if node.module else [a.name for a in node.names]
                    elif isinstance(node, ast.Import):
                        names = [a.name for a in node.names]
                    for name in names:
                        module = Path(*name.split(".")).with_suffix(".py")
                        refs.update({p.parent / module, base / module, project / module} & known.keys())
        if p in known:
            for name in re.findall(r"""["'](prototypes/[^"'\s/]+)""", body):
                known[p]["dependencies"].append(name)
                if not (project / name).is_dir():
                    issues.append(f"{rel} 引用缺失的原型 {name}")
        for target in sorted(refs - {p}):
            known[target]["references"].append(rel)
            if p in known:
                known[p]["dependencies"].append(target.relative_to(project).as_posix())
    review = []
    for name, p in sorted(targets.items()):
        row = known[p]
        if row["status"] == "已退役":
            issues.append(f"已退役条目应移至退役记录 {name}")
        if row["status"] == "在用" and not row["references"]:
            review.append(
                {
                    "tool": name,
                    "reason": "登记在用，未发现静态调用。核对手动入口和重建职责",
                    "references": [],
                }
            )
        if row["status"] == "待退役":
            review.append({"tool": name, "reason": row["exit"], "references": row["references"]})
    return {"tools": {name: known[p] for name, p in targets.items()}, "issues": issues, "review": review}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    result = inspect(parser.parse_args().root)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(int(bool(result["issues"])))
