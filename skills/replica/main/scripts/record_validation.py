"""Read-only checks for existing Replica JSON records."""

import json
import math
import re
import sys
from pathlib import Path


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def parse_json_record(raw):
    def invalid_constant(value):
        raise ValueError(f"invalid JSON constant: {value}")

    return json.loads(raw, object_pairs_hook=unique_object, parse_constant=invalid_constant)


def read_json(path):
    raw = sys.stdin.read() if str(path) == "-" else Path(path).read_text(encoding="utf-8")
    return parse_json_record(raw)


def text(value):
    return isinstance(value, str) and value.strip() not in {
        "",
        "-",
        "—",
        "不可得",
        "待定",
        "待查",
        "未验证",
        "待验证",
        "待补",
        "未知",
    }


def sha256(value):
    return isinstance(value, str) and re.fullmatch("[a-fA-F0-9]{64}", value) is not None


GRADES = ["observed", "code-verified", "derived-from-code", "inferred", "unverified"]
STATUS = ["active", "superseded", "void", "deleted"]
MEDIA_SOURCE = {
    "original-device": "original",
    "original-reference": "original",
    "project-device": "demo",
    "project-web": "demo",
    "project-editor": "demo",
}
ENUMS = {
    "evidence": {"source": ["original", "demo", "derived"], "grade": GRADES},
    "artifact": {"tier": list("PRTD"), "status": STATUS},
    "gallery": {
        "kind": ["page", "video", "asset", "level"],
        "grade": GRADES,
        "tier": list("PRTD"),
        "status": STATUS,
        "source": [*MEDIA_SOURCE, "derived"],
    },
    "asset": {
        "kind": ["image", "text", "audio", "font", "anim"],
        "status": ["candidate", "active", "superseded", "deleted"],
        "origin": ["original", "generated", "derived", "handmade", "provided"],
    },
}
FIELDS = {
    "evidence": "app_version device_group capture_method state action file source_time_s claim limitations",
    "artifact": "path produced_by inputs superseded_by used_by",
    "gallery": "id title path sha256 links scenes capture_receipt notes",
    "asset": "id path replaced_by used_in retired_reason license_note",
}
EXTRA = {
    "page": "screen state theme app_version device_group viewport level action source_clip components",
    "video": "device_group event source_video source_time_s clip_range cut_map related_pages role",
    "asset": "type size_or_duration bundle_and_object_id references reference_confidence origin asset_status used_in",
    "level": "level_no config_sha render_source render_version image_sha image_size mechanics",
}


def record_issues(kind, row):
    for field, choices in ENUMS[kind].items():
        if kind == "artifact" and row.get(field) == "不可得":
            continue
        if row.get(field) not in choices:
            yield f"{field}: expected {' / '.join(choices)}"
    for field in FIELDS[kind].split():
        if field not in row:
            yield f"missing {field}"
    if kind == "evidence" and not text(row.get("claim")):
        yield "missing evidence claim"
    if kind == "evidence" and row.get("grade") == "observed":
        limits = row.get("limitations")
        explained = text(limits) or (isinstance(limits, list) and any(map(text, limits)))
        for field in ("app_version", "device_group", "capture_method", "state", "action", "file"):
            value = row.get(field)
            if field in ("app_version", "action") and value in ("不适用", "不可得") and explained:
                continue
            if not text(value) or value.strip() == "不适用":
                yield f"invalid observed {field}"
        seconds = row.get("source_time_s")
        if seconds in ("不适用", "不可得"):
            if not explained:
                yield "explain missing source_time_s in limitations"
        elif (
            type(seconds) not in (int, float)
            or seconds < 0
            or (isinstance(seconds, float) and not math.isfinite(seconds))
        ):
            yield "invalid observed source_time_s"
    if (
        kind in ("artifact", "gallery", "asset")
        and not text(row.get("path"))
        and not (kind == "artifact" and row.get("path") == "不可得")
    ):
        yield "invalid path"
    if kind in ("artifact", "gallery") and row.get("status") == "deleted" and row.get("tier") in ("P", "D"):
        yield "only R or T files can be deleted"
    if kind == "artifact":
        inputs = row.get("inputs")
        if inputs != "不可得":
            if isinstance(inputs, dict):
                inputs = [inputs] if "sha256" in inputs else list(inputs.values())
            if not isinstance(inputs, list):
                yield "expected inputs with sha256"
            else:
                for item in inputs:
                    value = item.get("sha256") if isinstance(item, dict) else item
                    if value != "不可得" and not sha256(value):
                        yield "invalid inputs.sha256"
    if kind == "gallery":
        if row.get("source") in tuple(MEDIA_SOURCE) and (
            not text(row.get("capture_receipt")) or row["capture_receipt"].strip() in ("待采集", "不适用")
        ):
            yield "capture records require capture_receipt"
        if not sha256(row.get("sha256")):
            yield "invalid sha256"
        for field in ("links", "scenes"):
            if not isinstance(row.get(field), list) or not all(map(text, row[field])):
                yield f"invalid {field}"
        for field in EXTRA.get(str(row.get("kind")), "").split():
            if field not in row:
                yield f"missing {field}"
        if row.get("kind") == "video" and row.get("role") not in ("baseline", "diff"):
            yield "invalid video role"
    if kind == "asset":
        retired = isinstance(row.get("path"), str) and "retired" in Path(row["path"]).parts
        if retired or row.get("retired_reason") or row.get("status") == "deleted":
            if row.get("used_in") != []:
                yield "retirement requires a completed scan with zero references"
            if retired and (not text(row.get("retired_reason")) or row.get("status") not in ("superseded", "deleted")):
                yield "expected superseded or deleted asset with retirement reason"
        if row.get("origin") == "generated":
            generation = row.get("generation")
            if not isinstance(generation, dict) or not {"model", "seed", "prompt"} <= generation.keys():
                yield "missing generation fields"
        if row.get("status") == "superseded" and not text(row.get("replaced_by")):
            yield "missing replaced_by"


def check_records(kind, data):
    rows = data if isinstance(data, list) else [data]
    ids = set()
    problems = []
    for index, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            problems.append(f"row {index}: expected object")
            continue
        if kind in ("gallery", "asset"):
            key = row.get("id")
            if not text(key) or key in ids:
                problems.append(f"row {index}: invalid or duplicate id")
            else:
                ids.add(key)
        problems.extend(f"row {index}: {issue}" for issue in record_issues(kind, row))
    if kind == "gallery":
        for index, row in enumerate(rows, 1):
            if isinstance(row, dict) and isinstance(row.get("links"), list):
                for link in row["links"]:
                    if text(link) and link not in ids:
                        problems.append(f"row {index}: missing link target {link}")
    return {"records": len(rows), "issues": problems}
