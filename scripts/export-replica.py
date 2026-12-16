#!/usr/bin/env python3
"""Export a standalone Cursor skill tree without altering the shared Codex sources."""

import argparse
import shutil
from pathlib import Path


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("destination", type=Path)
    dest = cli.parse_args().destination.expanduser().resolve()
    source = Path(__file__).resolve().parents[1] / "skills/replica"
    if dest.exists() or dest.is_relative_to(source):
        cli.error("choose a new directory outside the source tree")
    shutil.copytree(source, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
    for entry in dest.glob("*/SKILL.md"):
        content = entry.read_text(encoding="utf-8")
        entry.write_text(
            content.replace("---\n", "---\ndisable-model-invocation: true\n", 1), encoding="utf-8"
        )


if __name__ == "__main__":
    main()
