"""Content identities for one independently reusable output or build."""

import hashlib
import json
import os
from pathlib import Path

from record_validation import text


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def hash_file(path):
    sha = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            sha.update(chunk)
    return sha.hexdigest()


def tree_files(path):
    # scandir propagates unreadable directories instead of silently skipping them.
    with os.scandir(path) as entries:
        for entry in entries:
            child = Path(entry.path)
            if entry.is_symlink():
                raise ValueError(f"unsupported symlink: {child}")
            if entry.is_dir():
                yield from tree_files(child)
            elif entry.is_file():
                yield child
            else:
                raise ValueError(f"unsupported file: {child}")


def digest(path, *, output=True):
    if path.is_symlink():
        raise ValueError(f"unsupported symlink: {path}")
    if path.is_file():
        if output and not path.stat().st_size:
            raise ValueError(f"empty output: {path}")
        return hash_file(path)
    if not path.is_dir():
        raise ValueError(f"missing file or directory: {path}")
    files = {p.relative_to(path).as_posix(): hash_file(p) for p in tree_files(path)}
    if not files or (output and all(v == hashlib.sha256(b"").hexdigest() for v in files.values())):
        raise ValueError(f"empty directory: {path}")
    return hashlib.sha256(canonical(files)).hexdigest()


def identity(spec, base, artifact):
    if not isinstance(spec, dict) or spec.get("kind") not in ("artifact", "build"):
        raise ValueError("expected kind: artifact or build")
    parts = {}
    for field in ("input_version", "format_version"):
        if not text(spec.get(field)):
            raise ValueError(f"missing {field}")
        parts[field] = spec[field]
    for field in ("inputs", "scripts"):
        paths = spec.get(field)
        if not isinstance(paths, list) or not all(map(text, paths)) or (field == "inputs" and not paths):
            raise ValueError(f"invalid {field}")
        parts[field] = {name: digest(base / name, output=False) for name in paths}
    for field in ("tools", "parameters"):
        if not isinstance(spec.get(field), dict):
            raise TypeError(f"invalid {field}")
        parts[field] = spec[field]
    if spec["kind"] == "build" and not parts["tools"]:
        raise ValueError("missing build tools")
    if any(not text(k) or not text(v) for k, v in parts["tools"].items()):
        raise ValueError("expected tool names and versions")
    if spec["kind"] == "build":
        variant = spec.get("variant")
        if not isinstance(variant, dict) or not all(
            text(variant.get(k)) for k in ("product", "platform", "skin")
        ):
            raise ValueError("expected variant product/platform/skin")
        parts["variant"] = variant
    if spec.keys() - parts.keys() - {"kind"}:
        raise ValueError("put additional fingerprint inputs in parameters")
    fingerprint = hashlib.sha256(canonical(parts)).hexdigest()
    result = {
        "kind": spec["kind"],
        "fingerprint": fingerprint,
        "components": parts,
        "artifact_sha256": digest(artifact),
    }
    if "variant" in parts:
        result["variant"] = parts["variant"]
    return result


def compare(previous, current):
    if not isinstance(previous, dict):
        raise TypeError("expected previous identity")
    fields = ["kind", "fingerprint", "artifact_sha256"]
    if current["kind"] == "build":
        fields.append("variant")
    issues = [key for key in fields if previous.get(key) != current[key]]
    old = previous.get("components")
    changed = []
    if isinstance(old, dict):
        changed = sorted(
            key
            for key in current["components"].keys() | old.keys()
            if canonical(old.get(key)) != canonical(current["components"].get(key))
        )
        if changed and "fingerprint" not in issues:
            issues.append("components")
    return {"reusable": not issues, "issues": issues, "changed": changed, "current": current}


def variant_key(variant):
    """Escape separators inside components, so different triples never share a key."""
    from urllib.parse import quote
    return "-".join(quote(variant[k], safe="").replace("-", "%2D") for k in ("product", "platform", "skin"))
