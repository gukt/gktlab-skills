#!/usr/bin/env python3
"""Replica checks and explicit project edits. Output JSON. Exit 0 for OK, 1 for issues, 2 for input errors."""

import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

from artifact_fingerprint import compare, digest, identity
from interaction_path_csv import delimiter
from interaction_paths import freeze, inspect_table
from path_updates import edit
from project_setup import setup
from record_validation import ENUMS, check_records, read_json


def parser():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    draft = commands.add_parser("draft-artifact", help="print a manifest entry with hashed inputs")
    draft.add_argument("path")
    draft.add_argument("--input", action="append", type=Path, required=True)
    records = commands.add_parser("records", help="check JSON record(s), not the truth of their claims")
    records.add_argument("kind", choices=ENUMS)
    records.add_argument("file", type=Path)
    for name, help_text in [
        ("identity", "hash current inputs and actual output"),
        ("reuse", "compare current identity against a prior record"),
    ]:
        sub = commands.add_parser(name, help=help_text)
        sub.add_argument("spec", type=Path, help="input paths are relative to this JSON file")
        sub.add_argument("artifact", type=Path, help="output file or directory")
        if name == "reuse":
            sub.add_argument("previous", type=Path, help="identity JSON from previous run")
    spec = commands.add_parser("spec", help="recover an input draft from a prior identity")
    spec.add_argument("previous", type=Path)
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
    paths = commands.add_parser("paths", help="inspect or edit TSV, CSV or legacy Markdown path tables")
    actions = paths.add_subparsers(dest="action", required=True)
    inspect = actions.add_parser("inspect")
    inspect.add_argument("table", type=Path)
    inspect.add_argument("--draft", nargs="+", metavar="ID")
    for name in ["update", "migrate", "invalidate"]:
        sub = actions.add_parser(name)
        sub.add_argument("table", type=Path)
        sub.add_argument("--actor", required=True)
        sub.add_argument("--apply", metavar="PLAN_SHA256", help="without this argument only preview")
        if name == "update":
            sub.add_argument("--id", required=True)
            sub.add_argument("--set", action="append", default=[])
            sub.add_argument("--receipt")
            sub.add_argument("--scope", type=Path, help="target variant and required checks per path")
            sub.add_argument("--spec", type=Path, help="current build spec for regression")
            sub.add_argument("--artifact", type=Path, help="delivery build for regression")
            sub.add_argument("--add", action="store_true", help="initialize a new ID")
            sub.add_argument("--init-variant", metavar="VARIANT")
            sub.add_argument("--product-plan", help="confirmed plan for variant-only path")
        elif name == "invalidate":
            sub.add_argument("--variant", required=True)
            sub.add_argument("--reason", required=True)
            sub.add_argument("--id", action="append", help="affected paths only; omit for whole package")
        else:
            sub.add_argument("--review", type=Path)
            sub.add_argument("--static-only", action="store_true", help="all old evidence is static")
    check = commands.add_parser(
        "check-freeze",
        help="ready: implementation and UI only; eligible: declared scope checks passed; never tags",
    )
    check.add_argument("table", type=Path)
    check.add_argument("review", type=Path)
    baseline = commands.add_parser(
        "verify-baseline", help="read snapshot and review from a pinned local Git tag"
    )
    baseline.add_argument("adr", type=Path)
    for field in ("tag", "commit", "snapshot", "review"):
        baseline.add_argument(field)
    return cli


def run(args):
    if args.command == "verify-baseline":
        from baseline import verify

        return verify(args)
    if args.command == "draft-artifact":
        return {
            "path": args.path,
            "tier": "不可得",
            "status": "不可得",
            "produced_by": "不可得",
            "inputs": [{"path": str(p), "sha256": digest(p, output=False)} for p in args.input],
            "superseded_by": "不可得",
            "used_by": "不可得",
        }
    if args.command == "setup":
        return setup(args)
    if args.command == "paths" and args.action != "inspect":
        return edit(args)
    if args.command == "spec":
        old = read_json(args.previous)
        if not isinstance(old, dict) or not isinstance(old.get("components"), dict):
            raise ValueError("previous identity has no components")
        spec = dict(old["components"], kind=old.get("kind"))
        for key in ("inputs", "scripts"):
            if not isinstance(spec.get(key), dict):
                raise TypeError(f"invalid {key}")
            spec[key] = list(spec[key])
        return spec
    if args.command == "records":
        return check_records(args.kind, read_json(args.file))
    if args.command in ("identity", "reuse"):
        current = identity(read_json(args.spec), args.spec.parent, args.artifact)
        return current if args.command == "identity" else compare(read_json(args.previous), current)
    table = inspect_table(
        args.table.read_bytes().decode("utf-8"), delimiter=delimiter(args.table)
    )
    if args.command == "check-freeze":
        return freeze(table, read_json(args.review))
    if args.draft:
        if table["structural"] or set(args.draft) - table["paths"].keys():
            raise ValueError("invalid table or unknown path")
        return {
            "table_sha256": table["table_sha256"],
            "adr": None,
            "scope_complete": False,
            "excluded": {key: None for key in table["paths"] if key not in args.draft},
            "evidence_ids": [],
            "mechanics": None,
            "console": None,
            "levels_playable": None,
            "level_counts": None,
            "paths": {key: {"capture_required": None} for key in args.draft},
        }
    return table


if __name__ == "__main__":
    try:
        argv = sys.argv[1:]
        if (
            len(argv) > 1
            and argv[0] == "paths"
            and argv[1] not in ("inspect", "update", "migrate", "invalidate", "--help", "-h")
        ):
            argv.insert(1, "inspect")
        result = run(parser().parse_args(argv))
        print(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2))
        sys.exit(int(bool(result.get("issues"))))
    except (ValueError, TypeError, OSError, RuntimeError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)
