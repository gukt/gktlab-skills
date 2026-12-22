"""Preview the YAML to TSV migration. Use --apply to publish after a lossless round trip."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile

import check_map
import map_tables


def records(base):
    issues = []
    data = check_map.read_all(base, check_map.Validator(check_map.SCHEMAS), issues)
    if issues:
        raise ValueError(str(issues))
    return data


def logical(data):
    # JSON distinguishes false, 0 and "0". Keep the order within every list.
    return {k: [json.dumps(r, sort_keys=True, ensure_ascii=False) for _, _, r in v]
            for k, v in data.items()}


def migrate(base, apply=False):
    if not (base / "pages").is_dir() or base.is_symlink():
        raise ValueError("需要尚未迁移的地图目录和 pages/ 源文件")
    before = check_map.report(base)
    if before["issues"]:
        raise ValueError(str(before["issues"]))
    data = records(base)
    with tempfile.TemporaryDirectory(dir=base.parent, prefix=".map-") as tmp:
        stage = Path(tmp)
        map_tables.write(stage, data)
        if (base / "conditions.yml").exists():
            shutil.copy2(base / "conditions.yml", stage / "conditions.yml")
        else:
            (stage / "conditions.yml").write_text("schema: replica.conditions/1\nitems: []\n", encoding="utf-8")
        after = check_map.report(stage)
        if after["issues"]:
            raise ValueError(str(after["issues"]))
        if logical(data) != logical(records(stage)) or before["gaps"] != after["gaps"]:
            raise ValueError("转换后内容或缺口不一致，保留原文件")
        if apply:
            # Keep README, ext and the original conditions file in place.
            old = [p for p in base.iterdir() if p.name in {*check_map.GROUPS, "coverage.yml"}]
            new = [p for p in stage.iterdir() if p.name != "conditions.yml" or not (base / p.name).exists()]
            if any((base / p.name).exists() for p in new) or logical(data) != logical(records(base)):
                raise ValueError("迁移期间源文件发生变化")
            moved = []
            try:
                for src in new + old:
                    dst = (base if src.parent == stage else stage) / src.name
                    src.rename(dst)
                    moved.append((src, dst))
            except OSError:
                for src, dst in reversed(moved):
                    dst.rename(src)
                raise
    return {"applied": apply, "counts": before["counts"], "round_trip": True,
            "page_sources": sum(len(p.get("source", [])) for _, _, p in data["pages"])}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("root", type=Path)
    cli.add_argument("--apply", action="store_true")
    args = cli.parse_args()
    try:
        print(json.dumps(migrate(args.root.resolve() / check_map.MAP_DIR, args.apply)))
    except (ValueError, OSError) as exc:
        print(json.dumps({"issues": [str(exc)]}, ensure_ascii=False))
        return 1
    return 0
