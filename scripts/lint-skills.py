#!/usr/bin/env python3
"""Check the Replica skill group: explicit invocation, links and replica commands."""

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1] / "skills/replica"
COMMANDS = {"init", "capture", "index"}


def lint(root):
    for skill in root.glob("*/SKILL.md"):
        head = skill.read_text().split("---")[1]
        if not re.search(r"^name: +\S", head, re.MULTILINE) or "仅在用户点名" not in head:
            yield f"{skill}: needs a name and an explicit invocation boundary"
        agent = skill.parent / "agents/openai.yaml"
        if not agent.is_file() or "allow_implicit_invocation: false" not in agent.read_text():
            yield f"{agent}: expected allow_implicit_invocation: false"
    for doc in root.rglob("*.md"):
        text = doc.read_text()
        for group in re.findall(r"`replica ([a-z]+)", text):
            if group not in COMMANDS:
                yield f"{doc}: unknown command 'replica {group}'"
        for url in re.findall(r"\]\(([^)\s]+)\)", text):
            ref = urlsplit(url)
            if ref.scheme:
                continue
            target = doc.parent / unquote(ref.path) if ref.path else doc
            if not target.exists():
                yield f"{doc}: missing {url}"
            elif ref.fragment and target.is_file():
                headings = re.findall(r"^#+ (.+)$", target.read_text(), re.MULTILINE)
                if unquote(ref.fragment) not in {re.sub(r"[^\w -]", "", h).lower().replace(" ", "-") for h in headings}:
                    yield f"{doc}: missing anchor {url}"


if __name__ == "__main__":
    issues = list(lint(ROOT))
    print("\n".join(issues) if issues else "Replica lint OK")
    sys.exit(int(bool(issues)))
