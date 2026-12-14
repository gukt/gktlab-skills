"""Reversible, same-filesystem quarantine for ordinary files only."""

import hashlib
import json
import os
import stat
import tempfile
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def local(root, key):
    # Check each component before touching the next one, including on restore.
    parts = key.split("/")
    require(
        not any(p.lower() in {"", ".", "..", ".git"} for p in parts)
        and "\\" not in key
        and not Path(key).drive,
        "invalid relative path",
    )
    path = root
    for part in parts:
        path /= part
        require(not path.is_symlink(), f"symlink: {key}")
        if path != root / key:
            require(
                path.is_dir() and not (path / ".git").exists(),
                f"missing or nested parent: {key}",
            )
    return path


def fingerprint(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode), f"not a regular file: {path}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            digest.update(block)
    return {"bytes": info.st_size, "sha256": digest.hexdigest()}


def prepare(root, parent, entries):
    parent = parent.resolve(strict=True)
    require(
        parent.is_dir() and not parent.is_relative_to(root),
        "quarantine must be outside repository",
    )
    for row in entries:
        info = local(root, row["path"]).lstat()
        require(
            info.st_dev == parent.stat().st_dev and info.st_nlink == 1,
            "need same filesystem and single-link files",
        )
    batch = Path(tempfile.mkdtemp(prefix="hygiene-", dir=parent))
    with (batch / "restore.json").open("x", encoding="utf-8") as f:
        json.dump({"root": str(root), "entries": entries}, f)
        f.flush()
        os.fsync(f.fileno())
    return batch


def transfer(src, dst, expected):
    require(fingerprint(src) == expected, f"contents changed: {src}")
    # link() is exclusive: concurrent files cannot be silently overwritten.
    os.link(src, dst, follow_symlinks=False)
    require(
        os.path.samefile(src, dst) and fingerprint(dst) == expected,
        f"transfer mismatch: {dst}",
    )
    src.unlink()


def load_batch(root, batch):
    batch = batch.resolve(strict=True)
    require(not batch.is_relative_to(root), "invalid quarantine")
    journal = json.loads(local(batch, "restore.json").read_text(encoding="utf-8"))
    require(journal["root"] == str(root), "wrong repository")
    return batch, journal["entries"]


def recheck(root, batch):
    batch, entries = load_batch(root, batch)
    report = {
        "absent": 0,
        "present_same": [],
        "present_changed": [],
        "recovery_errors": [],
    }
    for i, row in enumerate(entries):
        key = row["path"]
        try:
            dst = local(root, key)
            if dst.exists():
                same = fingerprint(dst) == row["file"]
                report["present_same" if same else "present_changed"].append(key)
            else:
                report["absent"] += 1
                require(
                    fingerprint(local(batch, str(i))) == row["file"], "invalid backup"
                )
        except (ValueError, OSError):
            report["recovery_errors"].append(key)
    return report


def restore(root, batch):
    batch, entries = load_batch(root, batch)
    conflicts = []
    for i, row in enumerate(entries):
        try:
            dst = local(root, row["path"])
            src = local(batch, str(i))
            if not src.exists():
                require(fingerprint(dst) == row["file"], "unavailable")
            elif dst.exists() and dst.samefile(src) and fingerprint(dst) == row["file"]:
                src.unlink()  # Interrupted between link and unlink.
            else:
                transfer(src, dst, row["file"])
        except (ValueError, OSError):
            conflicts.append(row["path"])
    require(not conflicts, f"restore conflicts, preserve batch {batch}: {conflicts}")
    return len(entries)
