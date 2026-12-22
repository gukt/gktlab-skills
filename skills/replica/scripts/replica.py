#!/usr/bin/env python3
"""The single entry point for Replica tooling. Exit 0 for OK, 1 for issues, 2 for input errors.

Project: init, layout, paths inspect|update, freeze (JSON output).
Map: map migrate (YAML to TSV), map check (against schema/), map status (STATUS.md with graphs and next tasks). Evidence: capture check|probe|trim, index check.
"""

import argparse
import importlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import freeze
import init
import layout
import paths
import variants

# Commands that keep their own argument parsing: (group, action) -> module with main()
DELEGATED = {
    ("capture", "check"): "check_capture_manifest",
    ("capture", "probe"): "probe_media",
    ("capture", "trim"): "suggest_trim",
    ("index", "check"): "check_object_index",
    ("map", "migrate"): "migrate_map",
    ("map", "check"): "check_map",
    ("map", "status"): "map_view",
}


def delegate(argv):
    module = importlib.import_module(DELEGATED[tuple(argv[:2])])
    sys.argv = [f"replica {argv[0]} {argv[1]}", *argv[2:]]
    return module.main()


def parser():
    cli = argparse.ArgumentParser(prog="replica", description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = cli.add_subparsers(dest="command", required=True)
    project = commands.add_parser("layout", help="check a project against the directory contract")
    project.add_argument("root", type=Path)
    start = commands.add_parser("init", help="create only the missing skeleton files")
    start.add_argument("root", type=Path)
    start.add_argument("--name", help="game name for README and GLOSSARY; default is the folder name")
    start.add_argument("--genre", help=f"add genre terms: {', '.join(init.GENRES)}")
    start.add_argument("--engine", choices=init.ENGINES, help="default is detected from game/")
    start.add_argument("--apply", metavar="PLAN_SHA256", help="without this argument only preview")
    table = commands.add_parser("paths", help="inspect or edit the TSV path table")
    actions = table.add_subparsers(dest="action", required=True)
    inspect = actions.add_parser("inspect")
    inspect.add_argument("table", type=Path)
    update = actions.add_parser("update")
    update.add_argument("table", type=Path)
    update.add_argument("--id", required=True)
    update.add_argument("--set", action="append", default=[], metavar="列=值")
    update.add_argument("--add", action="store_true", help="create a new ID")
    update.add_argument("--apply", metavar="PLAN_SHA256", help="without this argument only preview")
    migrate = actions.add_parser("migrate", help="convert an older, wider path table to the fixed columns")
    migrate.add_argument("table", type=Path)
    migrate.add_argument("--variant", action="append", default=[], metavar="列=变体名",
                         help="old variant column and its variant name, e.g. 微信开发版=iaa-wechat")
    migrate.add_argument("--apply", metavar="PLAN_SHA256", help="without this argument only preview")
    var = commands.add_parser("variants", help="inspect or set per-variant status (ship only)")
    var_actions = var.add_subparsers(dest="action", required=True)
    var_check = var_actions.add_parser("check")
    var_check.add_argument("root", type=Path)
    var_set = var_actions.add_parser("set")
    var_set.add_argument("root", type=Path)
    var_set.add_argument("--path", required=True)
    var_set.add_argument("--variant", required=True)
    var_set.add_argument("--status", required=True, choices=variants.STATES)
    var_set.add_argument("--device")
    var_set.add_argument("--build")
    var_set.add_argument("--apply", metavar="PLAN_SHA256", help="without this argument only preview")
    slice_ = commands.add_parser("freeze", help="freeze a release slice")
    slice_.add_argument("root", type=Path)
    slice_.add_argument("--slice", required=True, help="slice name, kebab-case")
    slice_.add_argument("--ids", required=True, help="comma-separated path IDs of the slice")
    slice_.add_argument("--tag", help="default baseline-<slice>-<date>")
    slice_.add_argument("--pending", default="—", help="待核实项 and how to recheck them")
    slice_.add_argument("--apply", metavar="PLAN_SHA256", help="without this argument only preview")
    for group in sorted({g for g, _ in DELEGATED}):
        actions = sorted(a for g, a in DELEGATED if g == group)
        commands.add_parser(group, help=f"{' | '.join(actions)}; run 'replica {group} <action> --help'")
    return cli


def run(args):
    if args.command == "layout":
        return layout.check(args.root)
    if args.command == "init":
        return init.init(args)
    if args.command == "freeze":
        if not layout.NAME.fullmatch(args.slice):
            raise ValueError("--slice must be kebab-case")
        return freeze.freeze(args)
    if args.command == "variants":
        return variants.check(args.root) if args.action == "check" else variants.edit(args)
    if args.action == "migrate":
        return paths.migrate(args)
    if args.action == "update":
        return paths.edit(args)
    return paths.check(args.table)


if __name__ == "__main__":
    if tuple(sys.argv[1:3]) in DELEGATED:
        sys.exit(delegate(sys.argv[1:]) or 0)
    if sys.argv[1:2] in (["capture"], ["index"], ["map"]):
        actions = sorted(a for g, a in DELEGATED if g == sys.argv[1])
        asked = sys.argv[2:3] in (["-h"], ["--help"])
        print(f"usage: replica {sys.argv[1]} {{{','.join(actions)}}} ...  (replica {sys.argv[1]} <action> --help)",
              file=sys.stdout if asked else sys.stderr)
        sys.exit(0 if asked else 2)
    try:
        result = run(parser().parse_args())
        print(json.dumps(result, ensure_ascii=False, allow_nan=False, indent=2))
        sys.exit(int(bool(result.get("issues"))))
    except (ValueError, TypeError, OSError, RuntimeError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)
