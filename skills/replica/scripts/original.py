"""Project input paths shared by initialization, layout and index validation."""
import json
import re


def legacy(root):
    return (root / "data").is_dir() and not (root / "original").exists()


def baseline(root):
    file = root / "original/baseline.json"
    if not file.exists():
        return None
    config = json.loads(file.read_text(encoding="utf-8-sig"))
    value = config.get("version") if isinstance(config, dict) else None
    if not isinstance(value, str) or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", value):
        raise ValueError("expected a dotted version without build number")
    return value
