"""Disposable, project-local read model. Python keeps Unity integers lossless."""

import csv, fcntl, hashlib, json, re, sqlite3, subprocess, sys, tempfile
from pathlib import Path

root = Path(sys.argv[1]).resolve()
data = root / "data"
ext = data / "extracted"
cache = root / ".studio/cache"
review = cache / "review"
target = cache / "index.db"
mode = sys.argv[2] if len(sys.argv) > 2 else "ensure"
read = lambda p: json.loads(p.read_bytes())
dump = lambda row: json.dumps(row, ensure_ascii=False, separators=(",", ":"))


def sha(file):
    with file.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def sources():
    paths = [
        Path(__file__),
        cache / "collection.json",
        root / ".studio/project.json",
        ext / "manifest.json",
        ext / "catalog.json",
        ext / "receipt.json",
        review / "items.json",
        review / "gaps.json",
        data / "manifest.json",
        data / "annotations/usage.tsv",
    ]
    for pattern in [
        "data/captures/*/manifest.json",
        "prototypes/*/output/media/gallery-entry.json",
        "artifacts/demo-media/*/gallery-entries.json",
    ]:
        paths.extend(sorted(root.glob(pattern)))
    if (data / "manifest.json").exists():
        m = read(data / "manifest.json")
        for key, names in [
            ("asset_extraction", ["objects.jsonl", "outputs.sha256"]),
            ("structure_extraction", ["references.tsv"]),
            ("field_recovery", ["objects.json", "references.tsv"]),
            ("editor_settings_recovery", ["common.json"]),
        ]:
            if key in m:
                paths.extend(data / m[key]["directory"] / n for n in names)
    paths.extend(ext / n for n in ["objects.jsonl", "references.tsv", "receipt.json"])
    return {
        ("index.py" if p == Path(__file__) else str(p)): sha(p)
        for p in paths
        if p.is_file()
    }


def rows(path):
    with path.open(newline="") as f:
        yield from csv.DictReader(f, delimiter="\t")


def file(p, h=None, size=None):
    if not p:
        return
    if p.startswith(".studio/cache/review/"):
        if not re.fullmatch(
            r"\.studio/cache/review/(?:[A-Za-z0-9_-]+\.png|posters/[A-Za-z0-9_-]+\.jpg)",
            p,
        ):
            raise ValueError(p)
    elif not p.startswith(
        ("data/extracted/", "data/captures/", "prototypes/", "artifacts/demo-media/")
    ) or ".." in p.split("/"):
        raise ValueError(p)
    db.execute("insert or ignore into files values(?,?,?)", (p, h, size))


def asset(r, kind="object"):
    path = r.get("path", "")
    errors = r.get("errors", [])
    title = r.get("title") or r["id"]
    origin = r.get("origin", "")
    level = str(r.get("level") or r.get("level_no") or "")
    scenes = r.get("scenes") or []
    db.execute(
        "insert into assets values(?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
        (
            r["id"],
            kind,
            title,
            r["type"],
            origin,
            path,
            int(bool(r.get("preview"))),
            int(
                bool(errors)
                or r.get("decode_status") in ("failed", "partial", "unknown")
            ),
            (
                " ".join(
                    [
                        title,
                        r["id"],
                        path,
                        origin,
                        r["type"],
                        *scenes,
                        *(
                            str(r.get(k, ""))
                            for k in (
                                "action",
                                "notes",
                                "category",
                                "object_id",
                                "serialized_file",
                                "paths",
                                "batch",
                                "status",
                                "used_in",
                                "bundle_and_object_id",
                            )
                        ),
                    ]
                )
            ).lower(),
            level,
            dump(scenes),
            int(bool(r.get("featured"))),
            r.get("status", "active"),
            r.get("poster", ""),
        ),
    )
    for k in (
        "category",
        "grade",
        "tier",
        "batch",
        "device_group",
        "asset_status",
        "kind",
    ):
        if r.get(k):
            db.execute("insert into facets values(?,?,?)", (k, str(r[k]), r["id"]))
    for scene in scenes:
        db.execute("insert into facets values('scene',?,?)", (scene, r["id"]))
    db.execute("insert into details values(?,?)", (r["id"], dump(r)))


def edge(a, b, r, evidence):
    db.execute(
        "insert into relations values(?,?,?,?,?)",
        (a, b, r.get("field", ""), r.get("occurrences", ""), evidence),
    )


def legacy(m):
    base = data / m["asset_extraction"]["directory"]
    rel = lambda p: str((base / p).relative_to(root))
    key = lambda r: r["source"] + ":" + str(r["path_id"])
    hashes = {}
    for line in (base / "outputs.sha256").open():
        h, p = line.rstrip().split("  ", 1)
        hashes[p] = h
    recovery = {}
    if "field_recovery" in m:
        recovery = {
            key(x): x
            for x in read(data / m["field_recovery"]["directory"] / "objects.json")
        }
    for line in (base / "objects.jsonl").open():
        r = json.loads(line)
        i = key(r)
        outputs = r["outputs"]
        raw = next(p for p in outputs if p.startswith("serialized/"))
        preview = next(
            (p for p in outputs if p.endswith((".png", ".wav", ".mp4"))), None
        )
        fields = next((rel(p) for p in outputs if p.endswith(".json.gz")), None)
        for p in outputs:
            file(rel(p), hashes[p])
        r.update(
            id=i,
            object_id=str(r.pop("path_id")),
            origin=r["source"],
            title=r.get("name") or f"{r['type']} · {i.split(':')[-1]}",
            path=rel(preview or raw),
            preview=bool(preview),
            sha256=hashes[preview or raw],
            raw_path=rel(raw),
            field_path=fields,
            field_status=r.get("fields", "failed"),
            scenes=["Main"] if r["source"] == "level0" else [],
            outputs=[
                dict(
                    path=rel(p),
                    role="preview"
                    if p == preview
                    else "raw"
                    if p == raw
                    else "fields"
                    if p.endswith(".json.gz")
                    else "export",
                )
                for p in outputs
            ],
        )
        if i in recovery:
            x = recovery[i]
            r["recovery_record"] = x
            if x["status"] == "recovered":
                r.update(
                    field_path="data/" + x["field_path"],
                    field_status="full",
                    recovery="same-build-types",
                )
        if i == "resources.assets:32423" and "editor_settings_recovery" in m:
            r.update(
                field_path="data/"
                + m["editor_settings_recovery"]["directory"]
                + "/common.json",
                field_status="partial",
                errors=[
                    "共通字段已恢复。多个官方 SDK 版本均能匹配数据，布尔字段含义待核实。"
                ],
            )
        file(r["field_path"])
        asset(r)
    for k in ["structure_extraction", "field_recovery"]:
        if k in m:
            for r in rows(data / m[k]["directory"] / "references.tsv"):
                edge(key(r), r["target_source"] + ":" + r["target_id"], r, k)


def standard():
    checker = Path(__file__).with_name("check_object_index.py")
    if not checker.is_file():
        checker = (
            Path(__file__).resolve().parents[5]
            / "replica/main/scripts/check_object_index.py"
        )
    subprocess.run([sys.executable, "-B", checker, root], check=True)
    for line in (ext / "objects.jsonl").open():
        r = json.loads(line)
        out = {x["role"]: x["path"] for x in reversed(r["outputs"])}
        p = next(
            (out[k] for k in ["preview", "export", "fields", "raw"] if k in out), ""
        )
        r.update(
            title=r["name"] or r["id"],
            origin=r["source_file"],
            path=p,
            preview="preview" in out,
            field_path=out.get("fields"),
            raw_path=out.get("raw"),
        )
        asset(r)
    for r in rows(ext / "references.tsv"):
        edge(r["source_id"], r["target_id"], r, r["evidence"])


def catalog(unity=False):
    # Schema 2 stores package metadata separately from its reviewed media.
    for r in read(ext / "catalog.json"):
        name = r["path"]
        if not name.startswith("data/extracted/"):
            raise ValueError(name)
        known = db.execute("select sha256 from files where path=?", (name,)).fetchone()
        if known and known[0] != r.get("sha256"):
            raise ValueError(f"Catalog fingerprint mismatch: {name}")
        file(name, r.get("sha256"))
        r.update(
            package_origin=r.get("origin"),
            origin=r.get("source") or "original-package",
            object_id=str(r.get("object_id", "")),
            preview=Path(name).suffix.lower()
            in {
                ".png",
                ".jpg",
                ".jpeg",
                ".webp",
                ".gif",
                ".wav",
                ".mp3",
                ".m4a",
                ".flac",
                ".ogg",
            },
        )
        if unity:
            r.update(
                outputs=[{"path": p} for p in r.get("faces", [])],
                raw_path=r.get("raw"),
                field_path=r.get("fields"),
                errors=[r["error"]] if r.get("error") else [],
            )
        asset(r)
        for target_id in r.get("references", []):
            edge(r["id"], target_id, {}, r.get("reference_confidence") or "catalog")
    if unity:
        return
    for failure in read(ext / "receipt.json").get("failures", []):
        for key in ("raw", "partial"):
            file(failure.get(key + "_path"), failure.get(key + "_sha256"))
        asset(
            {
                **failure,
                "id": "extract:" + failure["id"],
                "title": failure.get("name") or failure["id"],
                "errors": [failure["error"]],
                "path": failure.get("partial_path", ""),
                "origin": "original-package",
            },
            "gap",
        )


def reviewed():
    records = read(review / "items.json")
    original = {
        r["path"]: r for p in data.glob("captures/*/manifest.json") for r in read(p)
    }
    records.sort(
        key=lambda r: (
            int(r.get("level") or 0) if str(r.get("level") or "0").isdigit() else 0,
            re.sub(r"\d+", lambda m: m[0].zfill(10), r["id"]),
        )
    )
    for r in records:
        path = r["path"]
        raw = r["original"]
        if original[raw["path"]]["sha256"] != raw["sha256"]:
            raise ValueError(r["id"])
        if r["kind"] == "video" and original[path]["sha256"] != r["sha256"]:
            raise ValueError(path)
        file(path, r["sha256"])
        file(raw["path"], raw["sha256"])
        file(r.get("poster"), r.get("poster_sha256"))
        r.update(
            origin=r["device"],
            type="截图" if r["kind"] == "page" else "精简片",
            preview=True,
            raw_path=raw["path"],
        )
        asset(r, "capture")
        for linked in r["links"]:
            edge(r["id"], linked, {}, "关联记录")
    for gap in read(review / "gaps.json"):
        asset(
            {**gap, "type": gap["status"], "errors": [gap["status"]], "origin": "试玩"},
            "gap",
        )


def collection():
    captures = False
    for r in read(cache / "collection.json"):
        kind = r["recordKind"]
        if kind not in ("material", "archive", "level", "capture"):
            raise ValueError(kind)
        captures |= kind == "capture"
        r["preview"] = bool(r["path"])
        for name in [
            r["path"],
            r.get("poster"),
            *(x["path"] for x in r.get("outputs", [])),
        ]:
            if not name:
                continue
            if not name.startswith(("data/captures/", ".studio/cache/review/")):
                if (
                    not name.startswith(
                        (
                            "asset-archive/",
                            "game/assets/content/",
                            "game/native/engine/",
                            "game/Assets/Resources/Original/",
                            "artifacts/levels/",
                            "artifacts/art-pipeline/",
                            "artifacts/checks/Web/",
                            "reverse-engineering/artifacts/",
                            "reverse-engineering/tools/apk-analysis/",
                        )
                    )
                    or ".." in name.split("/")
                    or Path(name).suffix.lower()
                    not in {
                        ".png",
                        ".jpg",
                        ".jpeg",
                        ".webp",
                        ".mp4",
                        ".wav",
                        ".mp3",
                        ".m4a",
                        ".ogg",
                        ".mov",
                        ".webm",
                        ".atlas",
                        ".skel",
                        ".ttf",
                        ".json",
                    }
                ):
                    raise ValueError(name)
                db.execute(
                    "insert or ignore into files values(?,?,?)",
                    (
                        name,
                        r.get("sha256") if name == r["path"] else None,
                        r.get("bytes") if name == r["path"] else None,
                    ),
                )
            else:
                file(
                    name,
                    r.get("sha256") if name == r["path"] else None,
                    r.get("bytes") if name == r["path"] else None,
                )
        asset(r, kind)
    return captures


def build():
    db.executescript("""
    pragma journal_mode=off;
    pragma synchronous=off;
    create table files(path text primary key,sha256 text,size integer);
    create table assets(id text primary key,kind text,title text,type text,origin text,path text,preview integer,gap integer,search text,level text,scenes text,featured integer,status text,poster text);
    create table facets(key text,value text,id text);
    create table details(id text primary key,detail text);
    create table relations(src text,dst text,field text,occurrences text,evidence text);
    create table usage(id text,detail text);
    create table meta(signature text,build text);
    """)
    m = read(ext / "manifest.json") if (ext / "manifest.json").exists() else {}
    version = m.get("app_version", "")
    for f in m.get("entries", []):
        file(f["path"], f["sha256"], f.get("size", f.get("bytes")))
    has_review = (review / "items.json").is_file()
    config = root / ".studio/project.json"
    if (
        not has_review
        and config.exists()
        and read(config).get("gallery", {}).get("reviewed")
    ):
        raise RuntimeError(
            "缺少已审核的媒体索引，请先在项目根目录运行 just prepare-gallery"
        )
    has_captures = False
    if config.exists() and read(config).get("gallery", {}).get("collection"):
        if not (cache / "collection.json").exists():
            raise RuntimeError("请先运行 just prepare-gallery")
        has_captures = collection()
    if has_review:
        reviewed()
    if "index_version" in m:
        if m["index_version"] != 1:
            raise ValueError("Unknown index version")
        standard()
    elif "schema" not in m and (ext / "catalog.json").is_file() and m.get("entries"):
        catalog(unity=True)
    elif m.get("schema") == 2 and (ext / "catalog.json").is_file():
        catalog()
    elif (data / "manifest.json").is_file() and "asset_extraction" in (
        old := read(data / "manifest.json")
    ):
        version = old["build"]
        legacy(old)
    for pattern in [
        "prototypes/*/output/media/gallery-entry.json",
        "artifacts/demo-media/*/gallery-entries.json",
    ]:
        for p in sorted(root.glob(pattern)):
            records = read(p)
            for r in records if isinstance(records, list) else [records]:
                file(r["path"], r.get("sha256"))
                file(r.get("field_path"))
                asset(r, "sample")
                if r.get("kind") == "page":
                    for i in r.get("links", []):
                        edge(r["id"], i, {}, "sample")
    for p in (
        []
        if has_review or has_captures
        else sorted(data.glob("captures/*/manifest.json"))
    ):
        for r in read(p):
            kind = {"videos": "原片", "screenshots": "截图", "clips": "精简片"}.get(
                r["file"].split("/")[0]
            )
            if not kind:
                continue
            path = str((p.parent / r["file"]).relative_to(root))
            file(path, r["sha256"], r["bytes"])
            asset(
                {
                    **r,
                    "id": "capture:"
                    + (r.get("id") or r["sha256"])
                    + (
                        ":" + r["file"]
                        if (ext / "catalog.json").exists()
                        or has_captures
                        or (cache / "collection.json").exists()
                        else ""
                    ),
                    "type": kind,
                    "title": r.get("label") or r.get("state") or r["file"],
                    "origin": r.get("device") or p.parent.name,
                    "path": path,
                    "preview": True,
                    "capture_receipt": str(p.relative_to(root)),
                },
                "capture",
            )
    usage = data / "annotations/usage.tsv"
    if usage.exists():
        for r in rows(usage):
            if r["build"] == version:
                db.execute("insert into usage values(?,?)", (r["asset_id"], dump(r)))
    db.execute("insert into meta values(?,?)", (dump(inputs), version))
    db.executescript("""
    create index filters on facets(key,value,id);
    create index picks on assets(featured,status);
    create index levels on assets(level);
    create index incoming on relations(dst,src);
    create index outgoing on relations(src,dst);
    create index uses on usage(id);
    create index browse on assets(kind,preview,type);
    create index gaps on assets(gap);
    create index types on assets(type);
    create index origins on assets(origin);
    """)


def current():
    if not target.exists():
        return False
    try:
        with sqlite3.connect(f"{target.as_uri()}?mode=ro", uri=True) as conn:
            return conn.execute("select signature from meta").fetchone() == (
                dump(inputs),
            ) and conn.execute("pragma quick_check").fetchone() == ("ok",)
    except sqlite3.Error:
        return False


cache.mkdir(parents=True, exist_ok=True)
with (cache / "writer.lock").open("a") as lock:
    fcntl.flock(lock, fcntl.LOCK_EX)
    inputs = sources()
    if mode == "rebuild" or not current():
        for f in cache.glob("stage-*.tmp"):
            f.unlink()
        with tempfile.NamedTemporaryFile(
            dir=cache, prefix="stage-", suffix=".tmp", delete=False
        ) as f:
            stage = Path(f.name)
        try:
            db = sqlite3.connect(stage)
            build()
            db.commit()
            if (
                db.execute("pragma quick_check").fetchone() != ("ok",)
                or inputs != sources()
            ):
                raise RuntimeError("索引损坏或输入已变化")
            db.close()
            stage.replace(target)
            print("rebuilt", flush=True)
        finally:
            stage.unlink(missing_ok=True)
    if mode == "check":
        db = sqlite3.connect(target)
        failures = []
        for name, h, size in db.execute("select * from files"):
            p = root / name
            if (
                not p.is_file()
                or p.resolve() != p
                or (size != None and p.stat().st_size != size)
                or (h and sha(p) != h)
            ):
                failures.append(name)
        print(
            dict(db.execute("select kind,count(*) from assets group by kind")),
            len(failures),
            "文件异常",
            failures[:5],
        )
        sys.exit(bool(failures))
