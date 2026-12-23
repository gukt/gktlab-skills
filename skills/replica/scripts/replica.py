#!/usr/bin/env python3
"""The single entry point for Replica tooling. Exit 0 for OK, 1 for issues, 2 for input errors.

init <project>               create only the missing skeleton files
capture check|probe|trim     check and process captured media
index check                  check the extracted object index
"""

import argparse
import importlib
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import init

# Commands that keep their own argument parsing: (group, action) -> module with main()
DELEGATED = {
    ("capture", "check"): "check_capture_manifest",
    ("capture", "probe"): "probe_media",
    ("capture", "trim"): "suggest_trim",
    ("index", "check"): "check_object_index",
}


def parser():
    cli = argparse.ArgumentParser(prog="replica", description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = cli.add_subparsers(dest="command", required=True)
    start = commands.add_parser("init", help="create only the missing skeleton files")
    start.add_argument("root", type=Path)
    start.add_argument("--name", help="game name for README and GLOSSARY; default is the folder name")
    start.add_argument("--genre", help=f"add genre terms: {', '.join(init.GENRES)}")
    start.add_argument("--engine", choices=init.ENGINES, help="default is detected from game/")
    start.add_argument("--apply", metavar="PLAN_SHA256", help="without this argument only preview")
    for group in sorted({g for g, _ in DELEGATED}):
        actions = sorted(a for g, a in DELEGATED if g == group)
        commands.add_parser(group, help=f"{' | '.join(actions)}; run 'replica {group} <action> --help'")
    return cli


if __name__ == "__main__":
    argv = sys.argv[1:]
    if tuple(argv[:2]) in DELEGATED:
        module = importlib.import_module(DELEGATED[tuple(argv[:2])])
        sys.argv = [f"replica {argv[0]} {argv[1]}", *argv[2:]]
        sys.exit(module.main() or 0)
    args = parser().parse_args()
    if args.command != "init":
        parser().error(f"usage: replica {args.command} <action>; see replica --help")
    try:
        print(json.dumps(init.init(args), ensure_ascii=False, indent=2))
    except (ValueError, OSError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(2)
