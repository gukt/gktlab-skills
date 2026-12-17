#!/usr/bin/env python3
"""Replica project setup and interaction-path table. Output JSON. Exit 0 for OK, 1 for issues, 2 for input errors."""

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import paths
from project_setup import setup


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    project = commands.add_parser("setup", help="inspect, plan, or create missing files")
    project.add_argument("mode", choices=["inspect", "plan", "apply"])
    project.add_argument("root", type=Path)
    project.add_argument("--engine", choices=("unity", "cocos", "web"))
    project.add_argument("--term", action="append", default=[], help="enabled level glossary term")
    project.add_argument("--path", action="append", default=[], help="role=relative-path")
    for field in (
        "name",
        "summary",
        "goal",
        "reference",
        "implementation",
        "acceptance",
        "release",
        "context",
        "plan",
    ):
        project.add_argument("--" + field)
    table = commands.add_parser("paths", help="inspect or edit the TSV path table")
    actions = table.add_subparsers(dest="action", required=True)
    inspect = actions.add_parser("inspect")
    inspect.add_argument("table", type=Path)
    update = actions.add_parser("update")
    update.add_argument("table", type=Path)
    update.add_argument("--actor", required=True)
    update.add_argument("--id", required=True)
    update.add_argument("--set", action="append", default=[], metavar="列=值")
    update.add_argument("--add", action="store_true", help="create a new ID")
    update.add_argument("--apply", metavar="PLAN_SHA256", help="without this argument only preview")
    return cli


def run(args):
    if args.command == "setup":
        return setup(args)
    if args.action == "update":
        return paths.edit(args)
    return paths.check(args.table)


if __name__ == "__main__":
    try:
        result = run(parser().parse_args())
        print(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2))
        sys.exit(int(bool(result.get("issues"))))
    except (ValueError, TypeError, OSError, RuntimeError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)
