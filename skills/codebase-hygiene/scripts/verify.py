"""Check repository-local files against explicit SHA-256 manifests. Read only."""

import argparse
import json
from pathlib import Path

from recovery import fingerprint, local, require


def verify(root, manifests, pins):
    result = {}
    for key in pins:
        result[key] = fingerprint(local(root, key))
    for key, base in manifests:
        source = local(root, key)
        info = result[key] = fingerprint(source)
        document = json.loads(source.read_text(encoding="utf-8"))
        if isinstance(document, list):
            rows = document
        elif isinstance(document, dict) and isinstance(document.get("files"), dict):
            rows = [dict(v, file=k) for k, v in document["files"].items()]
        elif isinstance(document, dict) and isinstance(document.get("levels"), list):
            rows = document["levels"]
            require(
                len(rows) == document.get("totalLevels"), f"incomplete catalog: {key}"
            )
        else:
            raise TypeError(f"unknown manifest format: {key}")
        require(
            rows and all(isinstance(r, dict) for r in rows),
            f"empty or malformed rows: {key}",
        )
        info.update(check_rows(root, base, rows))
        require(
            fingerprint(source) == {"bytes": info["bytes"], "sha256": info["sha256"]},
            "manifest changed",
        )
    return result


def check_rows(root, base, rows):
    seen = {}

    def check(name, sha, size=None, shared=False):
        require(
            isinstance(name, str) and name and not name.startswith("/"),
            "invalid file",
        )
        target = name if base == "." else base + "/" + name
        if target in seen:
            require(shared and seen[target] == sha, f"duplicate entry: {target}")
            return
        actual = fingerprint(local(root, target))
        require(
            actual["sha256"] == sha and (size is None or size == actual["bytes"]),
            f"checksum or size mismatch: {target}",
        )
        seen[target] = sha

    for row in rows:
        check(row["file"], row["sha256"], row.get("bytes"))
        if "sourceSha256" in row:
            check(
                row["sourceFile"],
                row["sourceSha256"],
                row.get("sourceBytes"),
                shared=True,
            )
        if "thumbnailSha256" in row:
            # The atlas exposes a URL. Only its filename maps into the supplied base.
            check(Path(row["thumbnail"]).name, row["thumbnailSha256"])
    return {"rows": len(rows), "files": len(seen)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument(
        "--manifest",
        nargs=2,
        action="append",
        default=[],
        metavar=("JSON", "FILE_ROOT"),
    )
    parser.add_argument(
        "--pin", action="append", default=[], help="also fingerprint a protected file"
    )
    args = parser.parse_args()
    if not args.pin and not args.manifest:
        parser.error("specify at least one --pin or --manifest")
    try:
        print(
            json.dumps(
                verify(args.root.resolve(strict=True), args.manifest, args.pin),
                sort_keys=True,
            )
        )
    except (KeyError, TypeError, ValueError, OSError) as exc:
        raise SystemExit(f"verification failed: {exc}") from exc
