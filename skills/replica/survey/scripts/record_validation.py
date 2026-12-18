"""Strict JSON reading shared by the object index checker."""

import json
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
