"""Read-only comparison against a frozen 124 legacy catalog and device manifest."""

import csv, hashlib, json, sqlite3, sys
from pathlib import Path
from collections import Counter

root = Path(sys.argv[1]).resolve()
cache = root / ".studio/comparison"
db = sqlite3.connect(
    (root / ".studio/cache/index.db").as_uri() + "?mode=ro", uri=True
)
read = lambda p: json.loads(p.read_bytes())
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
old = {r["id"]: r for r in read(cache / "catalog.json")}
new = {k: json.loads(v) for k, v in db.execute("select id,detail from details")}
meta = read(cache / "manifest.json")
checks = {}
for f, h in meta["inputs"].items():
    if f.startswith("gallery/"):
        continue
    digest = sha(root / f)
    if f == "data/manifest.json" and digest != h:
        # Reconstruct the frozen manifest only for the raw snapshot path migration.
        current = read(root / f)["asset_extraction"]
        previous = read(root / "data" / current["directory"] / "report.json")
        assert current["source_snapshot"] == "raw/BitLife.app"
        assert (root / "data" / current["source_snapshot"]).is_dir()
        assert current["input_files_sha256"] == previous["input_files_sha256"]
        original = (root / f).read_bytes().replace(
            current["source_snapshot"].encode(), previous["source_snapshot"].encode(), 1
        )
        digest = hashlib.sha256(original).hexdigest()
    assert digest == h, f
for f in ["catalog.json", "relations.json"]:
    assert sha(cache / f) == meta["outputs"][f]
checks["IDs"] = len(set(old) ^ {k for k in new if not k.startswith("capture:")})
for field in [
    "path",
    "sha256",
    "preview",
    "field_path",
    "field_status",
    "recovery",
    "raw_path",
    "errors",
    "type",
    "origin",
    "title",
]:
    checks[field] = sum(r.get(field) != new[i].get(field) for i, r in old.items())
for name, pred in [
    ("media", lambda r: r.get("preview")),
    ("gaps", lambda r: r.get("errors")),
]:
    checks[name] = len(
        {k for k, r in old.items() if pred(r)}
        ^ {k for k, r in new.items() if k in old and pred(r)}
    )
relations = read(cache / "relations.json")
pairs = set(db.execute("select src,dst from relations"))
for side in ["in", "out"]:
    expected = {
        (k, v) if side == "out" else (v, k)
        for k, r in relations.items()
        for v in r[side]
    }
    checks[side] = len(expected ^ pairs)
counts = {}
for source, p in [
    ("structure_extraction", "symbols"),
    ("field_recovery", "symbols/recovered"),
]:
    with (root / "data/extracted" / p / "references.tsv").open(newline="") as f:
        records = Counter(
            (
                r["source"] + ":" + r["path_id"],
                r["target_source"] + ":" + r["target_id"],
                r["field"],
                r["occurrences"],
            )
            for r in csv.DictReader(f, delimiter="\t")
        )
    got = Counter(
        db.execute(
            "select src,dst,field,occurrences from relations where evidence=?",
            (source,),
        )
    )
    counts[source] = sum(got.values())
    checks[source] = sum((records - got).values()) + sum((got - records).values())
(manifest,) = (root / "data/captures").glob("*/manifest.json")
caps = read(manifest)
checks["capture"] = sum(
    new["capture:" + (r.get("id") or r["sha256"])]["sha256"] != r["sha256"]
    for r in caps
)
files = read(root / "data/extracted/manifest.json")["entries"]
got = dict(db.execute("select path,sha256 from files"))
checks["files"] = sum(got.get(f["path"]) != f["sha256"] for f in files)
print(
    json.dumps(
        dict(
            build=meta["build"],
            inputs=meta["inputs"],
            captures_sha256=sha(manifest),
            legacy_outputs={
                k: meta["outputs"][k] for k in ["catalog.json", "relations.json"]
            },
            objects=Counter(x[0] for x in db.execute("select kind from assets")),
            preview=sum(bool(x.get("preview")) for x in old.values()),
            gaps=sum(bool(x.get("errors")) for x in old.values()),
            recovered=sum(bool(x.get("recovery")) for x in old.values()),
            files=len(files),
            references=counts,
            pairs=len(pairs),
            captures=Counter(r["file"].split("/")[0] for r in caps),
            differences=checks,
        ),
        indent=2,
    )
)
assert not any(checks.values())
