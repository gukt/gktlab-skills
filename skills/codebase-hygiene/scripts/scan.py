"""Read-only repository inventory. Python 3.9+, standard library only."""

import argparse
import hashlib
import json
import os
import re
import stat
import subprocess
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote

SKIP = {"node_modules", ".venv", "__pycache__", ".cache", ".gradle", ".next"}
TEXT = {
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".cjs",
    ".mjs",
    ".cs",
    ".cpp",
    ".h",
    ".go",
    ".java",
    ".kt",
    ".rs",
    ".rb",
    ".php",
    ".sh",
    ".bash",
    ".zsh",
    ".ps1",
    ".lua",
    ".swift",
    ".dart",
    ".yml",
    ".yaml",
    ".toml",
    ".json",
    ".xml",
    ".gradle",
    ".props",
    ".targets",
    ".csproj",
}
TEMP = re.compile(
    r"""(?:^|[\s'"\x60(/=])(?:\.scratch(?:/|['"])|(?:tmp|temp|artifacts|output)/)"""
    r"""|(?:^|['"\x60(=])(?:/(?:tmp|var/tmp|Users|home)/|[A-Za-z]:/Users/)""",
    re.IGNORECASE,
)
LINK = re.compile(
    r"!?\[[^\]\n]*\]\(\s*(?:<([^>]+)>|((?:[^()\s]|\([^()\s]*\))+))(?:\s+[\"'][^\n]*?[\"'])?\s*\)"
)
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")


def git(root, *args):
    result = subprocess.run(
        [
            "git",
            "--no-optional-locks",
            "-c",
            "core.fsmonitor=false",
            "-C",
            str(root),
            *args,
        ],
        stdout=subprocess.PIPE,
        check=True,
    )
    return [os.fsdecode(x) for x in result.stdout.split(b"\0") if x]


def inventory(root, base, limit):
    if not (root / ".git").exists():
        if base:
            raise SystemExit("--base requires a Git worktree root")
        return None, set(), [], {}
    tracked = set(git(root, "ls-files", "-z"))
    other = set(git(root, "ls-files", "-o", "--exclude-standard", "-z"))
    changed = git(root, "status", "--porcelain=v1", "-z", "-uno", "--no-renames")
    delta = {}
    if base:
        rev = git(
            root, "rev-parse", "--verify", "--end-of-options", base + "^{commit}"
        )[0].strip()
        names = git(
            root,
            "diff",
            "--no-ext-diff",
            "--no-textconv",
            "--no-renames",
            "--name-only",
            "-z",
            rev,
            "--",
        )
        delta = {
            "_changed": set(names),
            "commit": rev,
            "paths": len(names),
            "by_root": Counter(p.split("/")[0] for p in names).most_common(limit),
        }
    return tracked, other, changed, delta


def local_links(root, path, text, counts, emit, tracked):
    links = defaultdict(list)
    fence = ""
    for i, line in enumerate(text.splitlines(), 1):
        mark = FENCE.match(line)
        if fence:
            if re.fullmatch(
                r" {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*", line
            ):
                fence = ""
            continue
        if mark:
            fence = mark[1]
            continue
        for m in LINK.finditer(re.sub(r"(`+).*?\1", "", line)):
            raw = re.split("[?#]", m[1] or m[2])[0]
            if not raw or re.match(r"^(?:/|[a-zA-Z][\w+.-]*:)", raw):
                continue
            target = Path(os.path.abspath(path.parent / unquote(raw)))
            if not target.is_relative_to(root) or "\0" in str(target):
                counts["links_skipped"] += 1
                continue
            cur = root
            for part in target.relative_to(root).parts:
                cur /= part
                if cur.is_symlink():
                    counts["links_skipped"] += 1
                    break
            else:
                links[i].append(target.relative_to(root).as_posix())
                counts["links_checked"] += 1
                if not target.exists():
                    emit("missing", [path.relative_to(root).as_posix(), i, raw])
                elif (
                    tracked is not None
                    and path.relative_to(root).as_posix() in tracked
                    and target.is_file()
                    and target.relative_to(root).as_posix() not in tracked
                ):
                    emit("local_only_link", [path.relative_to(root).as_posix(), i, raw])
    return links


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def artifact_role(rel):
    """Triage only. A filename does not grant cleanup authority."""
    parts = {s.lower() for s in rel.parts}
    if rel.suffix.lower() in {
        ".sqlite",
        ".sqlite3",
        ".db",
        ".sqlite-wal",
        ".sqlite3-wal",
    }:
        return "database"
    if parts & {"captures", "capture", "raw", "original", "originals", "archive"}:
        return "source_media"
    if parts & {"builds", "releases", "dist"}:
        return "build"
    if parts & {"levels", "baselines", "fixtures", "prepared", "imagegen"}:
        return "baseline_or_input"
    if any(s.endswith("-frames") for s in parts):
        return "frames"
    if parts & {"evidence", "receipts", "checks", "reports"}:
        return "evidence"
    return "other"


def scan(args):
    root = args.root.resolve(strict=True)
    if not root.is_dir():
        raise SystemExit("expected a directory")
    tracked, other, changed, delta = inventory(root, args.base, args.limit)
    counts, sizes, files, samples = Counter(), Counter(), Counter(), defaultdict(list)
    docs, candidates, expected = {}, defaultdict(list), {}
    locations = defaultdict(Counter)
    roles = defaultdict(Counter)
    artifact_dirs = defaultdict(Counter)
    if args.artifacts:
        scope = Path(os.path.abspath(root / args.artifacts))
        if not scope.is_relative_to(root):
            raise SystemExit("--artifacts expects a directory inside the scanned root")
    if args.manifest:
        for line in args.manifest.read_text().splitlines():
            m = re.fullmatch(r"([\da-fA-F]{64}) [ *](.+)", line)
            if m:
                key = m[2].removeprefix("./")
                if key in expected:
                    raise SystemExit("duplicate manifest path: " + key)
                expected[key] = m[1].lower()
            elif line.strip():
                raise SystemExit("expected sha256sum format")

    def emit(kind, row):
        counts[kind] += 1
        if kind in {"missing", "path_hints", "local_only_link", "scratch_hints"}:
            locations[kind][row[0]] += 1
        if len(samples[kind]) < args.limit:
            samples[kind].append(row)

    def error(exc):
        emit("errors", [exc.filename, exc.strerror])

    changed_paths = delta.pop("_changed", set())
    if args.refs:
        from refs import References

        references = References(root, args.refs, args.limit)
    if args.docs or args.render_index:
        from docs import Documents

        documents = Documents(emit, args.stale_days, changed_paths)

    preview = None
    if args.render_index:
        preview = Path(os.path.abspath(root / args.render_index))
        if not preview.is_relative_to(root):
            raise SystemExit(
                "--render-index expects a directory inside the scanned root"
            )
    for directory, dirs, names in os.walk(root, onerror=error):
        parent = Path(directory)
        if preview and parent in preview.parents:
            dirs[:] = [
                d
                for d in dirs
                if parent / d == preview or parent / d in preview.parents
            ]
            names = []
        dirs.sort()
        for d in dirs.copy():
            child = parent / d
            if d == ".git" or child.is_symlink() or (child / ".git").exists():
                dirs.remove(d)
                if d != ".git":
                    emit("skipped_dirs", str(child.relative_to(root)))
        for name in sorted(names):
            if name == ".git" or (preview and not name.endswith(".md")):
                continue
            path = parent / name
            rel = path.relative_to(root)
            key = rel.as_posix()
            try:
                info = path.lstat()
                if not stat.S_ISREG(info.st_mode):
                    counts["skipped_special"] += 1
                    continue
                size = info.st_size
                counts["files"] += 1
                counts["bytes"] += size
                kind = (
                    "filesystem"
                    if tracked is None
                    else "tracked"
                    if key in tracked
                    else "untracked"
                    if key in other
                    else "ignored_or_unlisted"
                )
                counts[kind] += 1
                group = "/".join(rel.parts[: args.depth])
                sizes[group] += size
                files[group] += 1
                if args.artifacts and path.is_relative_to(scope):
                    role = artifact_role(rel)
                    roles[role]["files"] += 1
                    roles[role]["bytes"] += size
                    roles[role][kind] += 1
                    artifact_dirs[role][parent.relative_to(root).as_posix()] += size
                    if role == "database":
                        emit("protect_database", key)
                if key in expected:
                    if digest(path) == expected.pop(key):
                        counts["manifest_match"] += 1
                    else:
                        emit("manifest_changed", key)
                if args.duplicates and size and not SKIP.intersection(rel.parts):
                    candidates[size].append(key)
                if (
                    kind == "ignored_or_unlisted" and not args.include_ignored
                ) or SKIP.intersection(rel.parts):
                    continue
                ext = path.suffix.lower()
                if (
                    ext not in TEXT
                    and not (
                        args.refs
                        and ext
                        in {
                            ".txt",
                            ".ini",
                            ".cfg",
                            ".html",
                            ".rst",
                            ".csv",
                            ".properties",
                        }
                    )
                    and ext not in {".md", ".mdx"}
                    and name.lower() not in {"justfile", "makefile", "dockerfile"}
                ):
                    continue
                if size > 2 * 1024 * 1024 or name.startswith(".env"):
                    counts["skipped_text"] += 1
                    continue
                text = path.read_text(encoding="utf-8", errors="replace")
                links = {}
                if ext in {".md", ".mdx"}:
                    docs[key] = len(text)
                    links = local_links(root, path, text, counts, emit, tracked)
                    if args.docs or args.render_index:
                        documents.inspect(key, text, links)
                else:
                    counts["source_files"] += 1
                    for i, line in enumerate(text.splitlines(), 1):
                        line = line.replace("\\", "/")
                        if (
                            ".scratch/" in line
                            or '".scratch"' in line
                            or "'.scratch'" in line
                        ):
                            emit("scratch_hints", [key, i])
                        elif TEMP.search(line):
                            emit("path_hints", [key, i])
                if args.refs:
                    references.inspect(key, text, links)
            except OSError as exc:
                error(exc)
    if args.render_index:
        if counts["errors"] or counts["skipped_text"] or counts["skipped_special"]:
            raise SystemExit("incomplete scan; cannot preview index")
        return documents.render(preview.relative_to(root).as_posix())
    for k in expected:
        emit("manifest_unseen", k)
    for size in sorted(candidates, reverse=True):
        if len(candidates[size]) < 2:
            continue
        hashes = defaultdict(list)
        for key in candidates[size]:
            try:
                hashes[digest(root / key)].append(key)
            except OSError as exc:
                error(exc)
        for paths in hashes.values():
            if len(paths) > 1:
                counts["duplicate_logical_bytes"] += size * (len(paths) - 1)
                emit("equal_content", [size, len(paths), paths[:3]])
    counts["markdown"] = len(docs)
    return {
        **(
            {
                "artifacts": {
                    k: {
                        **v,
                        "largest_directories": artifact_dirs[k].most_common(args.limit),
                    }
                    for k, v in roles.items()
                }
            }
            if args.artifacts
            else {}
        ),
        **({"indexes": documents.check()} if args.docs else {}),
        **({"references": references.summary} if args.refs else {}),
        "counts": counts,
        "git": None
        if tracked is None
        else {
            "index": len(tracked),
            "untracked": len(other),
            "changes": Counter(p[:2] for p in changed),
            "changed_roots": Counter(p[3:].split("/")[0] for p in changed).most_common(
                args.limit
            ),
        },
        "delta": delta,
        "groups": len(files),
        "largest_bytes_files": [
            [k, v, files[k]] for k, v in sizes.most_common(args.limit)
        ],
        "root_entries_chars": {
            k: v
            for k, v in docs.items()
            if k.lower()
            in {
                "agents.md",
                "readme.md",
                "claude.md",
                "gemini.md",
                "gap.md",
                "skill.md",
            }
        },
        "largest_chars": Counter(docs).most_common(args.limit),
        "top_sources": {k: v.most_common(args.limit) for k, v in locations.items()},
        "samples": samples,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, nargs="?", default=Path.cwd())
    parser.add_argument(
        "--base", help="Git commit to compare against current tracked worktree"
    )
    parser.add_argument("--depth", type=int, default=1)
    parser.add_argument("--limit", type=int, default=6)
    parser.add_argument(
        "--include-ignored", action="store_true", help="also inspect ignored text"
    )
    parser.add_argument(
        "--duplicates",
        action="store_true",
        help="hash same-size files including ignored",
    )
    parser.add_argument(
        "--manifest", type=Path, help="sha256sum list, paths relative to root"
    )
    parser.add_argument(
        "--refs",
        nargs="+",
        metavar="PATH",
        help="inbound references to repository-relative paths",
    )
    parser.add_argument(
        "--docs", action="store_true", help="audit marked Markdown indexes"
    )
    parser.add_argument(
        "--stale-days", type=int, help="optional document age hint for --docs"
    )
    parser.add_argument(
        "--render-index",
        metavar="DIR",
        help="preview a marked research index as Markdown on stdout",
    )
    parser.add_argument(
        "--artifacts",
        metavar="DIR",
        help="classify local outputs by path hints under DIR, including ignored files",
    )
    options = parser.parse_args()
    if options.stale_days is not None and (not options.docs or options.stale_days < 1):
        parser.error("--stale-days requires --docs and a positive value")
    if options.render_index is not None and (
        not options.render_index
        or options.docs
        or options.refs
        or options.base
        or options.duplicates
        or options.artifacts
        or options.manifest
    ):
        parser.error("--render-index is a standalone preview")
    if min(options.depth, options.limit) < 1:
        parser.error("depth and limit must be positive")
    result = scan(options)
    print(result if options.render_index else json.dumps(result, ensure_ascii=False))
