"""Plan and quarantine verifiable cache files. Never purge the quarantine."""

import argparse
import hashlib
import importlib.util
import json
import os
import struct
import subprocess
import sys
from pathlib import Path

from recovery import fingerprint, local, prepare, recheck, require, restore, transfer
from scan import git, inventory

PROTECTED = {
    ".scratch",
    ".locks",
    ".cache",
    "env",
    "node_modules",
    "vendor",
    ".venv",
    "venv",
    "site-packages",
    "artifacts",
    "data",
    "library",
    "packages",
    "builds",
    "dist",
}


def identify(path, source):
    with path.open("rb") as f:
        header = f.read(16)
    if path.stat().st_size <= 16 or header[:4] != importlib.util.MAGIC_NUMBER:
        return False
    flags = int.from_bytes(header[4:8], "little")
    info = source.stat()
    if flags == 0:
        return header[8:] == struct.pack(
            "<II", int(info.st_mtime) & 0xFFFFFFFF, info.st_size & 0xFFFFFFFF
        )
    return flags in (1, 3) and header[8:] == importlib.util.source_hash(
        source.read_bytes()
    )


def plan(root, targets, backup=None):
    if backup is not None:
        backup = backup.resolve(strict=True)
        require(
            targets and backup.is_dir() and not backup.is_relative_to(root),
            "provide exact paths and a separate external backup directory",
        )
    tracked, _, changes, _ = inventory(root, None, 1)
    require(tracked is not None, "expected a Git worktree root")
    dirty = {entry[3:] for entry in changes}
    held, entries = [], []
    if backup:
        valid = []
        for key in sorted(set(targets)):
            try:
                local(root, key)
                valid.append(key)
            except (OSError, ValueError) as exc:
                held.append([key, str(exc)])
        targets = valid
        backup_ignored = (
            set(
                git(
                    root,
                    "--literal-pathspecs",
                    "ls-files",
                    "--others",
                    "--ignored",
                    "--exclude-standard",
                    "-z",
                    "--",
                    *targets,
                )
            )
            if targets
            else set()
        )
    else:
        ignored = set(
            git(
                root,
                "ls-files",
                "--others",
                "--ignored",
                "--exclude-standard",
                "-z",
                "--",
                "*.pyc",
            )
        )
        if not targets:
            targets = [
                p for p in ignored if not PROTECTED.intersection(p.lower().split("/"))
            ]
    for key in sorted(set(targets)):
        try:
            path = local(root, key)
            if backup:
                # Explicit, reviewed derivatives only. Backup is evidence, never a deletion rule.
                parts = set(key.lower().split("/"))
                require(
                    not parts.intersection(PROTECTED - {"artifacts"})
                    and not parts.intersection(
                        {
                            "captures",
                            "original",
                            "originals",
                            "raw",
                            "archive",
                            "levels",
                            "prepared",
                            "imagegen",
                            "evidence-source",
                        }
                    ),
                    "protected input",
                )
                require(
                    path.suffix.lower() in {".png", ".jpg", ".webp", ".log", ".tmp"}
                    and (
                        key.startswith(".work/")
                        or "__generated__" in parts
                        or (
                            key.startswith("artifacts/evidence/")
                            and path.parent.name.endswith("-frames")
                        )
                    ),
                    "outside reviewed derivative scope",
                )
                require(
                    key not in tracked
                    and key not in dirty
                    and path.is_file()
                    and path.stat().st_nlink == 1,
                    "protected file",
                )
                require(key in backup_ignored, "not ignored")
                other = local(backup, key)
                sig = fingerprint(path)
                require(
                    not path.samefile(other) and sig == fingerprint(other),
                    "backup mismatch",
                )
                entries.append({"path": key, "file": sig, "backup": str(backup)})
                continue
            require(
                not PROTECTED.intersection(key.lower().split("/")), "protected area"
            )
            require(
                key in ignored and key not in tracked and key not in dirty,
                "not an ignored bytecode candidate",
            )
            require(
                path.parent.name == "__pycache__"
                and path.stat().st_nlink == 1
                and path.is_file(),
                "nonstandard cache",
            )
            source_key = importlib.util.source_from_cache(key)
            require(
                path.name.startswith(
                    Path(source_key).stem + "." + sys.implementation.cache_tag + "."
                ),
                "other interpreter cache tag",
            )
            source = local(root, source_key)
            require(
                source_key in tracked and source_key not in dirty and source.is_file(),
                "source missing, untracked or changed",
            )
            require(
                identify(path, source), "cache and source do not match this interpreter"
            )
            entries.append(
                {
                    "path": key,
                    "file": fingerprint(path),
                    "source": source_key,
                    "input": fingerprint(source),
                }
            )
        except (OSError, ValueError) as exc:
            held.append([key, str(exc)])
    state = {
        "root": str(root),
        "head": git(root, "rev-parse", "HEAD")[0].strip(),
        "entries": entries,
    }
    return {
        "id": hashlib.sha256(json.dumps(state, sort_keys=True).encode()).hexdigest(),
        "eligible": entries,
        "bytes": sum(e["file"]["bytes"] for e in entries),
        "held": held,
    }


def verify(root, command, timeout):
    # Only explicit caller-supplied argv. Never discover commands in the project or journal.
    result = subprocess.run(
        command,
        cwd=root,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        timeout=timeout,
        check=True,
        env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1", GIT_OPTIONAL_LOCKS="0"),
    )
    return hashlib.sha256(result.stdout).hexdigest()


def apply(root, args, report):
    rows = report["eligible"]
    require(rows and args.plan_id == report["id"], "empty or stale plan")
    require(args.quarantine and args.check, "need --quarantine and --check")
    command = json.loads(args.check)
    require(
        isinstance(command, list)
        and command
        and all(isinstance(x, str) for x in command),
        "expected check argv as JSON",
    )
    require(Path(command[0]).is_absolute(), "use absolute check executable")
    require(args.timeout > 0, "expected a positive timeout")
    before = verify(root, command, args.timeout)
    require(
        plan(root, args.paths, args.backup)["id"] == report["id"],
        "baseline changed plan",
    )
    batch = prepare(root, args.quarantine, rows)
    print(f"recovery: {batch}", file=sys.stderr, flush=True)

    def invariants():
        for row in rows:
            if "backup" in row:
                require(
                    fingerprint(local(Path(row["backup"]), row["path"])) == row["file"],
                    "backup changed",
                )
                continue
            require(
                fingerprint(local(root, row["source"])) == row["input"],
                "source changed",
            )

    try:
        for i, row in enumerate(rows):
            transfer(local(root, row["path"]), batch / str(i), row["file"])
        invariants()
        require(
            verify(root, command, args.timeout) == before, "verification output changed"
        )
        invariants()
        post = recheck(root, batch)
        require(
            post["absent"] == len(rows) and not post["recovery_errors"],
            "files recreated or quarantine changed",
        )
    except BaseException:
        restore(root, batch)
        require(
            verify(root, command, args.timeout) == before,
            "restored files but baseline did not recover",
        )
        print("rolled back and rechecked", file=sys.stderr)
        raise
    return {
        "isolated": len(rows),
        "bytes": report["bytes"],
        "batch": str(batch),
        "baseline_sha256": before,
        "verified": True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action", choices=["plan", "apply-safe", "apply", "restore", "recheck"]
    )
    parser.add_argument("root", type=Path)
    parser.add_argument("paths", nargs="*")
    parser.add_argument(
        "--backup",
        type=Path,
        help="verified external tree, explicit derivative paths only",
    )
    parser.add_argument("--plan-id")
    parser.add_argument("--quarantine", type=Path)
    parser.add_argument(
        "--check", help="approved deterministic read-only check argv (JSON array)"
    )
    parser.add_argument("--timeout", type=int, default=120)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    if args.action in {"restore", "recheck"}:
        require(len(args.paths) == 1, "provide one recovery batch")
        if args.action == "recheck":
            return recheck(root, Path(args.paths[0]))
        return {"restored_or_intact": restore(root, Path(args.paths[0]))}
    if args.action == "apply":
        require(args.backup and args.paths, "apply requires exact paths and --backup")
    if args.action == "apply-safe":
        require(not args.backup, "apply-safe only supports verified caches")
    report = plan(root, args.paths, args.backup)
    if args.action == "plan":
        return report
    require(
        not (args.paths and report["held"]), "explicit batch includes protected files"
    )
    return apply(root, args, report)


if __name__ == "__main__":
    try:
        print(json.dumps(main(), ensure_ascii=False))
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise SystemExit(str(exc)) from exc
