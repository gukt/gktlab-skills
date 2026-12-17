#!/usr/bin/env python3
"""Check Replica's flat skill metadata, navigation and local references."""

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

DEFAULT = Path(__file__).resolve().parents[1] / "skills/replica"

sys.dont_write_bytecode = True
sys.path.insert(0, str(DEFAULT / "main/scripts"))
from paths import STATES, inspect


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

    navigation = set()
    edges = {}
    for doc in sorted(root.rglob("*.md")):
        edges[doc] = set()
        raw = doc.read_text()
        owner = next((d for d in doc.parents if d in names.values()), None)
        directory = owner / "scripts" if owner else Path(__file__).resolve().parent
        linked = {(doc.parent / ref).resolve() for ref in re.findall(r"\]\(([^)]+\.py)\)", raw)}
        for script in re.findall(r"\bpython3? (?:-B )?scripts/([\w-]+\.py)\b", raw):
            if not (directory / script).is_file() and not any(
                target.name == script and target.is_file() for target in linked
            ):
                yield f"{doc}: missing script {script}"
        body = re.sub(r"^```.*?^``` *$", "", raw, flags=re.DOTALL | re.MULTILINE)
        for url in re.findall(r"\]\(([^)\s]+)\)", body):
            ref = urlsplit(url)
            if ref.scheme or ref.netloc:
                continue
            target = (doc.parent / unquote(ref.path)).resolve() if ref.path else doc
            edges[doc].add(target)
            if doc == root / "README.md":
                navigation.add(target)
            if not target.is_file():
                yield f"{doc}: missing {url}"
            elif ref.fragment:
                headings = re.findall(r"^#+ (.+)$", target.read_text(), re.MULTILINE)
                if unquote(ref.fragment) not in {
                    re.sub(r"[^\w -]", "", h).lower().replace(" ", "-") for h in headings
                }:
                    yield f"{doc}: missing anchor {url}"
        for prefix, script in re.findall(r"`(?:(gktlab-replica[\w-]*)/)?scripts/([\w-]+\.py)\b", body):
            owner = names.get(prefix) if prefix else doc.parent
            if not owner or not (owner / "scripts" / script).is_file():
                yield f"{doc}: missing script {script}"
    pending = [root / "README.md", *skills]
    visited = set()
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

    template = root / "main/references/interaction-paths.md"
    content = template.read_text() if template.is_file() else ""
    example = re.search(r"```tsv\n(.*?)\n```", content, re.DOTALL)
    parsed = inspect(example.group(1) if example else "")
    if not parsed["paths"] or parsed["issues"]:
        yield f"{template}: invalid path example {parsed['issues']}"
    for field, states in STATES.items():
        for state in states:
            if state not in content:
                yield f"{template}: missing {field} value {state}"
    for doc in sorted(root.rglob("*.md")):
        limit = 130 if doc.name == "SKILL.md" else 220
        body = re.sub(r"^```.*?^``` *$", lambda m: "\n" * m[0].count("\n"), doc.read_text(), flags=re.DOTALL | re.MULTILINE)
        for n, line in enumerate(body.splitlines(), 1):
            shown = re.sub(r"\]\([^)]*\)", "]", line)
            if len(shown) > limit and not line.startswith("|"):
                yield f"{doc}:{n}: line longer than {limit} characters"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=DEFAULT)
    issues = list(lint(parser.parse_args().root.resolve()))
    print("\n".join(issues) if issues else "Replica lint OK")
    raise SystemExit(int(bool(issues)))
