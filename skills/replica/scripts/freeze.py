"""Freeze a release slice: every listed path released and the tree clean, then commit a row in the scope ADR and tag it."""

import datetime
import hashlib
import re
import subprocess
from pathlib import Path

import paths

RELEASED_POLISH = ("已通过", "已跳过", "不适用")


def git(root, *args):
    result = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return result.returncode, (result.stdout if result.returncode == 0 else result.stderr or result.stdout).strip()


def adr(root):
    """The ADR under docs/adr/ that holds the 冻结 table."""
    for doc in sorted((root / "docs/adr").glob("*.md")):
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


def plan(args):
    root = Path(args.root).resolve(strict=True)
    table = root / "docs/replica/interaction-paths.tsv"
    report = paths.inspect(table.read_text(encoding="utf-8"))
    issues = list(report["issues"])
    ids = list(dict.fromkeys(i.strip() for i in args.ids.split(",") if i.strip()))
    if not ids:
        issues.append("--ids lists no path IDs")
    for key in ids:
        row = report["paths"].get(key)
        if row is None:
            issues.append(f"{key}: not in the path table")
        elif not paths.state(row["实现"], ("基准验收",)) or not paths.state(row["精修"], RELEASED_POLISH):
            issues.append(f"{key}: not released (实现={row['实现']}, 精修={row['精修']})")
    if (root / "docs/replica/map").is_dir():
        import check_map
        strict = check_map.report(root / "docs/replica/map")
        issues += [f"map: {i}" for i in strict["issues"][:5]]
    if re.search(r"[|\r\n]", args.pending + args.slice):
        issues.append("--slice and --pending cannot contain | or line breaks")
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
    doc = adr(root)
    if doc is None:
        issues.append("no ADR under docs/adr/ has a '## 冻结' section")
    else:
        bounds = table_bounds(doc.read_text(encoding="utf-8").splitlines())
        if bounds is None or len(cells(doc.read_text(encoding="utf-8").splitlines()[bounds[0]])) != COLUMNS:
            issues.append(f"{doc.name}: '## 冻结' needs a {COLUMNS}-column table "
                          "(切片、路径、标签、提交、日期、待核实)")
    row = f"| {args.slice} | {'、'.join(ids)} | {tag} | {commit} | {date} | {args.pending} |"
    digest = hashlib.sha256(f"{root}\n{tag}\n{commit}\n{row}".encode()).hexdigest()
    return root, doc, tag, row, {"slice": args.slice, "paths": ids, "tag": tag, "commit": commit,
                                 "adr": str(doc) if doc else None, "adr_row": row,
                                 "plan_sha256": digest, "issues": issues}


def freeze(args):
    root, doc, tag, row, result = plan(args)
    if result["issues"] or not args.apply:
        return result
    if args.apply != result["plan_sha256"]:
        raise ValueError("plan changed since preview; rerun without --apply")
    original = doc.read_bytes().decode("utf-8")
    doc.write_bytes(append_row(original, row).encode())
    message = f"freeze slice {args.slice}: {', '.join(result['paths'])}"
    for step in (("add", "--", str(doc)), ("commit", "-q", "-m", message), ("tag", "-a", tag, "-m", message)):
        code, out = git(root, *step)
        if code:
            if step[0] == "tag":
                git(root, "reset", "-q", "--soft", "HEAD~1")
            git(root, "reset", "-q", "--", str(doc))
            doc.write_bytes(original.encode())
            raise RuntimeError(out or f"git {step[0]} failed")
    return result | {"applied": True}
