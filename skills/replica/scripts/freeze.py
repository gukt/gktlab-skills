"""Freeze: every page in scope is 通, 对 and 像 and the tree is clean, then commit a row in the scope file and tag it."""

import datetime
import hashlib
import re
import subprocess
from pathlib import Path

import check_map
import map_view


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return result.returncode, (result.stdout if result.returncode == 0 else result.stderr or result.stdout).strip()


def freeze_doc(root):
    """The scope file that holds the 冻结 table."""
    for doc in map_view.scope_files(root):
        if re.search(r"^## 冻结\s*$", doc.read_text(encoding="utf-8"), re.MULTILINE):
            return doc
    return None


COLUMNS = 6


def table_bounds(lines):
    """(first, last) line of the table under ## 冻结, or None when the section has no table."""
    start = next(i for i, line in enumerate(lines) if re.match(r"^## 冻结\s*$", line))
    first = next((i for i in range(start + 1, len(lines))
                  if lines[i].startswith("|") or lines[i].startswith("## ")), None)
    if first is None or not lines[first].startswith("|"):
        return None
    last = first
    while last + 1 < len(lines) and lines[last + 1].startswith("|"):
        last += 1
    return first, last


def cells(line):
    return line.strip().strip("|").split("|")


def append_row(text, row):
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.splitlines()
    _, last = table_bounds(lines)
    lines.insert(last + 1, row)
    return nl.join(lines) + nl


def scope(model, wanted):
    """Page IDs picked by --pages, which takes page IDs and system names."""
    if not wanted:
        return list(model["pages"]), []
    picked, unknown = {}, []
    for name in (w.strip() for w in wanted.split(",") if w.strip()):
        found = [p for p in model["pages"] if p == name or p.startswith(name + ".")]
        picked.update(dict.fromkeys(found))
        if not found:
            unknown.append(f"{name}: no such page or system")
    return list(picked), unknown


def unrecorded_ignores(root, pids):
    """Ignored pages with no dated row in the 忽略清单 naming the page or its system."""
    named = set()
    for text in map_view.scope_texts(root):
        for line in map_view.section(text, "忽略清单"):
            if line.startswith("|") and re.search(r"\d{4}-\d{2}-\d{2}", line):
                named.update(re.findall(r"[a-z0-9]+(?:[.-][a-z0-9]+)*", cells(line)[0]))
    return [p for p in pids if p not in named and p.split(".")[0] not in named]


def bad_evidence(root, value):
    """Evidence items that are neither a prefixed reference nor a file in the project."""
    items = value if isinstance(value, list) else [value] if value else []
    return [i for i in items
            if not re.match(r"(static|capture|code):.+", i) and not (root / i.split("#")[0]).is_file()]


def mechanic_issues(root):
    """A whole-project freeze needs every mechanic aligned, with evidence that points somewhere."""
    rows, issues = map_view.mechanics(root)
    if rows is None:
        return [f"缺少 {map_view.MECHANICS}，先列机制清单"]
    if issues:
        return issues[:5]
    if not rows:
        if any(re.search(r"^无独立机制[:：]\s*\d{4}-\d{2}-\d{2}", t, re.MULTILINE) for t in map_view.scope_texts(root)):
            return []
        return ["机制清单是空的。确实没有就在范围文件写“无独立机制：日期”"]
    left = map_view.unaligned(rows)
    if left:
        issues.append(f"{len(left)} 条机制没对齐（如 {left[0]}）")
    for item in rows:
        if item["ignore"]:
            continue
        if item["status"] == "已对齐" and not item["evidence"]:
            issues.append(f"机制 {item['id']}: 已对齐但没有 evidence")
        for bad in bad_evidence(root, [e for e in item["evidence"].split(";") if e]):
            issues.append(f"机制 {item['id']}: evidence {bad!r} 找不到")
    for pid in unrecorded_ignores(root, [r["id"] for r in rows if r["ignore"]]):
        issues.append(f"机制 {pid}: 被忽略，但范围文件的忽略清单里没有带日期的记录")
    return issues


def plan(args):
    root = Path(args.root).resolve(strict=True)
    base = root / check_map.MAP_DIR
    issues, ids, skipped, unverified = [], [], 0, []
    if not base.is_dir():
        issues.append(f"missing {check_map.MAP_DIR}")
    else:
        issues += [f"map: {i}" for i in check_map.report(base)["issues"][:5]]
    if not issues:
        model, errors = map_view.load(base)
        issues += errors[:5]
    if not issues:
        picked, unknown = scope(model, args.pages)
        issues += unknown
        if not map_view.scope_confirmed(map_view.scope_texts(root)):
            issues.append("范围文件里没有“范围确认：日期”，先和用户定范围")
        for pid in unrecorded_ignores(root, [p for p in picked if map_view.ignored(model, p)]):
            issues.append(f"{pid}: 被忽略，但范围文件的忽略清单里没有带日期的记录")
        if not args.pages:
            coverage = base / "coverage.tsv"
            if not (base / "coverage.yml").is_file() and (
                    not coverage.is_file() or len(coverage.read_text(encoding="utf-8-sig").split()) <= 4):
                issues.append("coverage 是空的，没法证明页面没漏")
            issues += mechanic_issues(root)
            pending = check_map.report(base)["gaps"].get("coverage_pending", [])
            if pending:
                issues.append(f"coverage 还有 {len(pending)} 项待判（如 {pending[0]}）")
        for pid in picked:
            if map_view.ignored(model, pid):
                skipped += 1
            elif map_view.released(model, pid):
                ids.append(pid)
                for item in bad_evidence(root, map_view.row(model, pid).get("evidence")):
                    issues.append(f"{pid}: evidence {item!r} 找不到（写项目内文件路径，或 static:/capture:/code: 开头）")
            elif model["pages"][pid]["confidence"] == "待核实":
                unverified.append(pid)
            else:
                r = map_view.row(model, pid)
                missing = [n for n, k in (("通", "works"), ("对", "logic"), ("像", "visual")) if not r.get(k)]
                issues.append(f"{pid}: 缺 {'、'.join(missing)}")
        if len(issues) > 20:
            issues = issues[:20] + [f"... and {len(issues) - 20} more"]
        if not ids:
            issues.append("no finished page in scope")
        if unverified and args.pending == "—":
            issues.append(f"{len(unverified)} 个页面仍待核实（如 {unverified[0]}），用 --pending 写复查条件")
    if re.search(r"[|\r\n]", args.pending + args.slice + (args.pages or "")):
        issues.append("--slice, --pages and --pending cannot contain | or line breaks")
    code, dirty = git(root, "status", "--porcelain")
    if code:
        issues.append("not a Git work tree")
    elif dirty:
        issues.append("commit or ignore all changes, including untracked files, before freezing")
    code, commit = git(root, "rev-parse", "--short", "HEAD")
    if code:
        issues.append("no commit yet; commit the project before freezing")
        commit = ""
    date = datetime.date.today().isoformat()
    tag = args.tag or f"baseline-{args.slice}-{date}"
    if git(root, "check-ref-format", f"refs/tags/{tag}")[0]:
        issues.append(f"tag {tag!r} is not a valid Git tag name")
    elif git(root, "rev-parse", "-q", "--verify", f"refs/tags/{tag}")[0] == 0:
        issues.append(f"tag {tag} already exists; pass --tag")
    doc = freeze_doc(root)
    if doc is None:
        issues.append("docs/replica/scope.md (or a legacy ADR) has no '## 冻结' section")
    else:
        lines = doc.read_text(encoding="utf-8").splitlines()
        bounds = table_bounds(lines)
        if bounds is None or len(cells(lines[bounds[0]])) != COLUMNS:
            issues.append(f"{doc.name}: '## 冻结' needs a {COLUMNS}-column table (切片、范围、标签、提交、日期、待核实项)")
    covered = f"{args.pages or '全部'}（{len(ids)} 页，忽略 {skipped}，待核实 {len(unverified)}）"
    row = f"| {args.slice} | {covered} | {tag} | {commit} | {date} | {args.pending} |"
    digest = hashlib.sha256(f"{root}\n{tag}\n{commit}\n{row}".encode()).hexdigest()
    return root, doc, tag, row, {"slice": args.slice, "pages": len(ids), "ignored": skipped,
                                 "unverified": unverified, "tag": tag, "commit": commit,
                                 "scope_file": str(doc) if doc else None, "row": row,
                                 "plan_sha256": digest, "issues": issues}


def freeze(args):
    root, doc, tag, row, result = plan(args)
    if result["issues"] or not args.apply:
        return result
    if args.apply != result["plan_sha256"]:
        raise ValueError("plan changed since preview; rerun without --apply")
    original = doc.read_bytes().decode("utf-8")
    doc.write_bytes(append_row(original, row).encode())
    message = f"freeze slice {args.slice}: {result['pages']} pages"
    for step in (("add", "--", str(doc)), ("commit", "-q", "-m", message), ("tag", "-a", tag, "-m", message)):
        code, out = git(root, *step)
        if code:
            if step[0] == "tag":
                git(root, "reset", "-q", "--soft", "HEAD~1")
            git(root, "reset", "-q", "--", str(doc))
            doc.write_bytes(original.encode())
            raise RuntimeError(out or f"git {step[0]} failed")
    return result | {"applied": True}
