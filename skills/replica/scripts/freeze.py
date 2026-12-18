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
    return result.returncode, result.stdout.strip()


def adr(root):
    """The ADR under docs/adr/ that holds the 冻结 table."""
    for doc in sorted((root / "docs/adr").glob("*.md")):
        if re.search(r"^## 冻结\s*$", doc.read_text(encoding="utf-8"), re.MULTILINE):
            return doc
    return None


def append_row(text, row):
    lines = text.splitlines()
    start = next(i for i, line in enumerate(lines) if re.match(r"^## 冻结\s*$", line))
    end = start + 1
    while end < len(lines) and not lines[end].startswith("## "):
        end += 1
    last = max((i for i in range(start, end) if lines[i].startswith("|")), default=end - 1)
    lines.insert(last + 1, row)
    return "\n".join(lines) + "\n"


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
    code, dirty = git(root, "status", "--porcelain")
    if code:
        issues.append("not a Git work tree")
    elif dirty:
        issues.append("commit or ignore all changes, including untracked files, before freezing")
    _, commit = git(root, "rev-parse", "--short", "HEAD")
    date = datetime.date.today().isoformat()
    tag = args.tag or f"baseline-{args.slice}-{date}"
    if git(root, "rev-parse", "-q", "--verify", f"refs/tags/{tag}")[0] == 0:
        issues.append(f"tag {tag} already exists; pass --tag")
    doc = adr(root)
    if doc is None:
        issues.append("no ADR under docs/adr/ has a '## 冻结' section")
    row = f"| {args.slice} | {'、'.join(ids)} | {tag} | {commit} | {date} | {args.pending} |"
    digest = hashlib.sha256(f"{tag}\n{commit}\n{row}".encode()).hexdigest()
    return root, doc, tag, row, {"slice": args.slice, "paths": ids, "tag": tag, "commit": commit,
                                 "adr": str(doc) if doc else None, "adr_row": row,
                                 "plan_sha256": digest, "issues": issues}


def freeze(args):
    root, doc, tag, row, result = plan(args)
    if result["issues"] or not args.apply:
        return result
    if args.apply != result["plan_sha256"]:
        raise ValueError("plan changed since preview; rerun without --apply")
    original = doc.read_text(encoding="utf-8")
    doc.write_text(append_row(original, row), encoding="utf-8")
    message = f"freeze slice {args.slice}: {', '.join(result['paths'])}"
    for step in (("add", "--", str(doc)), ("commit", "-q", "-m", message), ("tag", "-a", tag, "-m", message)):
        code, out = git(root, *step)
        if code:
            if step[0] != "tag":
                git(root, "reset", "-q", "--", str(doc))
                doc.write_text(original, encoding="utf-8")
            raise RuntimeError(out or f"git {step[0]} failed")
    return result | {"applied": True}
