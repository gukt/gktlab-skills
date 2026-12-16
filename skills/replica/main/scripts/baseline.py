"""Check a frozen project without switching branches or trusting live project data."""

import json
import re
import subprocess
from pathlib import PurePosixPath

from interaction_paths import freeze, inspect_table
from record_validation import text, unique_object


def git(*args):
    run = subprocess.run(["git", *args], check=False, capture_output=True)
    if run.returncode:
        raise ValueError(run.stderr.decode(errors="replace").strip() or "missing Git object")
    return run.stdout.decode()


def verify(args):
    ref = "refs/tags/" + args.tag
    git("check-ref-format", ref)
    commit = git("rev-parse", "--verify", ref + "^{commit}").strip()
    if commit != args.commit:
        raise ValueError("tag target differs from pinned commit")
    adr = args.adr.read_text(encoding="utf-8")
    token = r"[\w./-]"
    if not any(
        commit in line and re.search(rf"(?<!{token}){re.escape(args.tag)}(?!{token})", line)
        for line in adr.splitlines()
    ):
        raise ValueError("missing tag and commit in scope ADR")

    def read(name):
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("expected repository-relative snapshot or review")
        return git("cat-file", "blob", f"{commit}:{path}")

    table = inspect_table(read(args.snapshot), csv_file=args.snapshot.lower().endswith(".csv"))
    review = json.loads(read(args.review), object_pairs_hook=unique_object)
    result = freeze(table, review)
    ids = review.get("evidence_ids")
    if not isinstance(ids, list) or not all(map(text, ids)):
        raise ValueError("expected frozen evidence_ids")
    for key, facts in review["paths"].items() if isinstance(review.get("paths"), dict) else ():
        if (
            isinstance(facts, dict)
            and facts.get("capture_required")
            and facts.get("capture_verified") not in ids
        ):
            result["issues"].append(f"{key}: missing frozen evidence ID")
    result.update(commit=commit, eligible=not result["issues"])
    return result
