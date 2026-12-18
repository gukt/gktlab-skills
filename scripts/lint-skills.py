#!/usr/bin/env python3
"""Check the Replica skill group: metadata, links, commands, enum tables and size budgets."""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

DEFAULT = Path(__file__).resolve().parents[1] / "skills/replica"
SKILLS_ROOT = DEFAULT.parent

sys.dont_write_bytecode = True
sys.path.insert(0, str(DEFAULT / "scripts"))
import layout
import replica
from paths import FIELDS, STATES, inspect

# Lines per SKILL.md and bytes of all Markdown. Raise only with a reason in the commit message.
BUDGET = {"main": 110, "other": 60, "markdown": 90_000}


def code_spans(text):
    return re.findall(r"`([^`\n]+)`", text) + re.findall(r"^```.*?\n(.*?)^```", text, re.DOTALL | re.MULTILINE)


def commands():
    """Valid `replica <group> [action]` pairs, from the CLI itself."""
    parser = replica.parser()
    sub = next(a for a in parser._actions if a.dest == "command")
    valid = {(name, None) for name in sub.choices}
    paths = sub.choices["paths"]._actions
    valid |= {("paths", a) for act in paths if act.dest == "action" for a in act.choices}
    valid |= set(replica.DELEGATED)
    return valid


def anchors(path):
    headings = re.findall(r"^#+ (.+)$", path.read_text(), re.MULTILINE)
    return {re.sub(r"[^\w -]", "", h).lower().replace(" ", "-") for h in headings}


def cell_values(text, row_start, column):
    row = next((l for l in text.splitlines() if l.startswith(row_start)), "")
    cells = row.split("|")
    return set(re.findall(r"`([^`]+)`", cells[column])) if len(cells) > column else set()


def lint(root):
    skills = sorted(root.rglob("SKILL.md"))
    names = {}
    if not skills:
        yield "no SKILL.md found"
    for skill in skills:
        body = skill.read_text()
        header = re.match(r"---\n(.*?)\n---\n", body, re.DOTALL)
        fields = header[1] if header else ""
        match = re.search(r"^name: +([a-z0-9-]+) *$", fields, re.MULTILINE)
        if "仅在用户点名" not in fields:
            yield f"{skill}: missing explicit invocation boundary"
        if not match or not re.search(r"^description: +\S", fields, re.MULTILINE):
            yield f"{skill}: expected name and description"
            continue
        name = match[1]
        if name in names:
            yield f"{skill}: duplicate {name} in {names[name]}"
        names[name] = skill.parent
        agent = skill.parent / "agents/openai.yaml"
        config = agent.read_text() if agent.is_file() else ""
        if not re.search(r"^policy:\n +allow_implicit_invocation: false *$", config, re.MULTILINE):
            yield f"{agent}: expected allow_implicit_invocation: false"
        if not re.search(r"^ +default_prompt: .*\$" + re.escape(name) + r"(?![\w-])", config, re.MULTILINE):
            yield f"{agent}: wrong default_prompt for {name}"
        if (skill.parent / "scripts").exists():
            yield f"{skill.parent}/scripts: code lives in the group's scripts/, behind the replica command"
        if skill.parent.name != "main" and "realpath" not in body:
            yield f"{skill}: say that cross-skill links resolve through realpath"
        limit = BUDGET["main" if skill.parent.name == "main" else "other"]
        if body.count("\n") > limit:
            yield f"{skill}: {body.count(chr(10))} lines, budget {limit}"

    valid = commands()
    navigation, edges, total = set(), {}, 0
    for doc in sorted(root.rglob("*.md")):
        edges[doc] = set()
        raw = doc.read_text()
        total += len(raw.encode())
        for span in code_spans(raw):
            for group, action in re.findall(r"(?:^|\s)replica ([a-z]+)(?: ([a-z]+))?", span, re.MULTILINE):
                if (group, None) not in valid:
                    yield f"{doc}: unknown command 'replica {group}'"
                elif group in ("paths", "capture", "index") and (group, action) not in valid:
                    yield f"{doc}: unknown command 'replica {group} {action}'"
        if re.search(r"python3? [\"$]R\b|技能目录运行", raw):
            yield f"{doc}: call scripts through the replica command"
        body = re.sub(r"^```.*?^``` *$", "", raw, flags=re.DOTALL | re.MULTILINE)
        for url in re.findall(r"\]\(([^)\s]+)\)", body):
            ref = urlsplit(url)
            if ref.scheme or ref.netloc:
                continue
            target = (doc.parent / unquote(ref.path)).resolve() if ref.path else doc
            edges[doc].add(target)
            if doc == root / "README.md":
                navigation.add(target)
            if not target.exists():
                yield f"{doc}: missing {url}"
            elif ref.fragment and target.is_file() and unquote(ref.fragment) not in anchors(target):
                yield f"{doc}: missing anchor {url}"
        shown_limit = 130 if doc.name == "SKILL.md" else 220
        plain = re.sub(r"^```.*?^``` *$", lambda m: "\n" * m[0].count("\n"), raw, flags=re.DOTALL | re.MULTILINE)
        for n, line in enumerate(plain.splitlines(), 1):
            if len(re.sub(r"\]\([^)]*\)", "]", line)) > shown_limit and not line.startswith("|"):
                yield f"{doc}:{n}: line longer than {shown_limit} characters"
    if total > BUDGET["markdown"]:
        yield f"Markdown is {total} bytes, budget {BUDGET['markdown']}"

    pending, visited = [root / "README.md", *skills], set()
    while pending:
        doc = pending.pop()
        if doc not in visited:
            visited.add(doc)
            pending.extend(edges.get(doc, ()))
    for ref in sorted(root.rglob("references/**/*.md")):
        if ref not in visited:
            yield f"{ref}: unreachable reference"
    for skill in skills:
        if skill not in navigation:
            yield f"README.md: missing {skill.relative_to(root)}"

    yield from check_flow(root, skills)
    yield from check_paths(root)
    yield from check_layout(root)


def check_flow(root, skills):
    short = {s.parent.name for s in skills} - {"main"}
    for doc in (root / "README.md", root / "main/SKILL.md"):
        text = doc.read_text() if doc.is_file() else ""
        flow = re.search(r"```mermaid\n(.*?)```", text, re.DOTALL)
        if not flow:
            yield f"{doc}: missing mermaid flowchart"
            continue
        for name in sorted(short):
            if name not in flow[1]:
                yield f"{doc}: flowchart does not mention {name}"


def check_paths(root):
    doc = root / "main/references/paths.md"
    content = doc.read_text() if doc.is_file() else ""
    example = re.search(r"```tsv\n(.*?)\n```", content, re.DOTALL)
    parsed = inspect(example[1] if example else "")
    if not parsed["paths"] or parsed["issues"]:
        yield f"{doc}: invalid path example {parsed['issues']}"
    for column, states in STATES.items():
        listed = set(re.split(r"[、（]", next((l.split("|")[2] for l in content.splitlines()
                                               if l.startswith(f"| {column} |")), "")))
        missing = [s for s in states if not any(v.strip().startswith(s) for v in listed)]
        if missing:
            yield f"{doc}: {column} row lacks {missing}"
    header = (root / "main/templates/interaction-paths.tsv").read_text().splitlines()[0].split("\t")
    if header != FIELDS:
        yield f"templates/interaction-paths.tsv: header {header} differs from {FIELDS}"


def check_layout(root):
    doc = root / "main/references/layout.md"
    text = doc.read_text() if doc.is_file() else ""
    expect = {
        "`<product>`": set(layout.PRODUCTS.split("|")),
        "`<purpose>`": set(layout.TOOL_PURPOSES),
        "`<target>`": {"web", "wechat", "douyin", "taptap", "android", "ios", "steam", "web-<portal>"},
    }
    for row, values in expect.items():
        found = cell_values(text, f"| {row} |", 3)
        if found != values:
            yield f"{doc}: {row} row {sorted(found)} differs from layout.py {sorted(values)}"
    for label, values in (("`<portal>`", set(layout.PORTALS.split("|"))),
                          ("`<category>`", layout.ALLOWED["data/extracted/assets"])):
        line = next((l for l in text.splitlines() if l.startswith(label)), "")
        found = {v for v in re.findall(r"`([^`]+)`", line) if not v.startswith("<")}
        if found != values:
            yield f"{doc}: {label} line {sorted(found)} differs from layout.py {sorted(values)}"


def check_drafts(skills_root):
    for draft in sorted(skills_root.rglob("SKILL.draft.md")):
        if (draft.parent / "SKILL.md").exists():
            yield f"{draft.parent}: a draft must not also have SKILL.md"
        if not re.search(r"^description: +\"?【草稿", draft.read_text(), re.MULTILINE):
            yield f"{draft}: description must start with 【草稿，未启用】"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=DEFAULT)
    root = parser.parse_args().root.resolve()
    issues = list(lint(root)) + (list(check_drafts(SKILLS_ROOT)) if root == DEFAULT else [])
    print("\n".join(issues) if issues else "Replica lint OK")
    raise SystemExit(int(bool(issues)))
