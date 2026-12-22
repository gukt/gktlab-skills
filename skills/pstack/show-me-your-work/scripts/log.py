#!/usr/bin/env python3
"""Append and check local decision trails. Requires Python 3 on macOS or Linux."""
import argparse
from datetime import datetime, timezone
import fcntl
import json
import os
from pathlib import Path
import sys

FIELDS = "id ts run_id agent_id phase decision why evidence result supersedes".split()
HEADER = "\t".join(FIELDS) + "\n"
TRANSCRIPT = ("FULL", "PARTIAL", "UNAVAILABLE", "FAILED")
REVIEW = ("NONE", "SELF", "SAME_VENDOR", "CROSS_VENDOR")
EVIDENCE = ("VERIFIED", "GAPS", "UNCHECKED")


def is_audit(row):
    # Older logs may use audit as an ordinary free-form phase.
    return row["phase"] == "audit" and row["decision"].startswith("核查至 D") and row["result"].startswith("{")


def audit_result(args):
    if args.review in ("SAME_VENDOR", "CROSS_VENDOR"):
        if not args.reviewer or not args.review_ref:
            raise ValueError("独立复核须注明审阅模型和复核记录位置")
    elif args.reviewer or args.review_ref:
        raise ValueError("无独立复核时请省略审阅模型和复核位置")
    return json.dumps(dict(transcript=args.transcript, evidence=args.proof,
                           review=args.review, reviewer=clean(args.reviewer) if args.reviewer else None,
                           review_ref=clean(args.review_ref) if args.review_ref else None),
                      ensure_ascii=False, separators=(",", ":"))


def clean(value):
    value = " ".join(value.splitlines()).replace("\t", " ").strip()
    if not value or "\0" in value:
        raise ValueError("必填字段为空或含空字符")
    if value.startswith(("=", "+", "-", "@")):
        value = "'" + value
    return value


def validate_row(row, active):
    for field in FIELDS[1:-1]:
        if clean(row[field]) != row[field]:
            raise ValueError(f"{row['id']} 的 {field} 格式错误")
    datetime.strptime(row["ts"], "%Y-%m-%dT%H:%M:%SZ")
    target = row["supersedes"]
    if target:
        if target not in active:
            raise ValueError(f"{target} 不存在或已被更正，请核对当前记录")
        active.remove(target)
    active.add(row["id"])


def read_log(stream):
    stream.seek(0)
    header = stream.readline()
    if header != HEADER:
        raise ValueError("表头不匹配或日志为空，请检查文件，原版六列日志请另存")
    rows, active = [], set()
    for index, line in enumerate(stream, 1):
        cells = line.removesuffix("\n").split("\t")
        if not line.endswith("\n") or len(cells) != len(FIELDS) or cells[0] != f"D{index:04}":
            raise ValueError(f"第 {index + 1} 行不完整、列数或编号有误")
        row = dict(zip(FIELDS, cells))
        validate_row(row, active)
        rows.append(row)
    if not rows:
        raise ValueError("只有表头，尚无记录")
    return rows, active


def append(args):
    audit = args.command == "audit"
    if audit:
        args.phase = "audit"
        args.decision = f"核查至 {args.through}"
        args.result = audit_result(args)
        args.supersedes = ""
    elif clean(args.phase) == "audit":
        raise ValueError("请使用 audit 命令记录审计状态")
    run = args.run or os.environ.get("CODEX_THREAD_ID")
    if not run:
        raise ValueError("请用 --run 指定本次会话的唯一编号")
    values = [run, args.agent, args.phase, args.decision, args.why, args.evidence, args.result]
    values = [clean(value) for value in values]
    args.log.parent.mkdir(parents=True, exist_ok=True)
    flags = os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK
    with os.fdopen(os.open(args.log, flags, 0o600), "a+", encoding="utf-8") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX)
        rows, active = read_log(stream) if os.fstat(stream.fileno()).st_size else ([], set())
        if audit:
            if not rows or rows[-1]["id"] != args.through:
                raise ValueError("核查截止编号与日志末行不符，请重新检查新增记录")
            if args.proof == "VERIFIED" and any(
                r["id"] in active and not is_audit(r) and missing_file(args.log, r["evidence"])
                for r in rows
            ):
                raise ValueError("当前记录有文件缺失，请核实或标记 GAPS")
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        cells = [f"D{len(rows)+1:04}", stamp, *values, args.supersedes]
        validate_row(dict(zip(FIELDS, cells)), active)
        stream.write(("" if rows else HEADER) + "\t".join(cells) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
        print(cells[0])


def missing_file(log, evidence):
    root = log.absolute().parent
    if root.name == ".audit":
        root = root.parent
    return evidence.startswith("file:") and not (root / evidence[5:]).is_file()


def check(args):
    with args.log.open(encoding="utf-8") as stream:
        fcntl.flock(stream, fcntl.LOCK_SH)
        rows, active = read_log(stream)
    print("末行", rows[-1]["id"])
    latest = next((r for r in reversed(rows) if is_audit(r) and r["id"] in active), None)
    if latest:
        status = json.loads(latest["result"])
        if (not isinstance(status, dict) or status.get("transcript") not in TRANSCRIPT
                or status.get("evidence") not in EVIDENCE or status.get("review") not in REVIEW):
            raise ValueError("最近审计状态无效")
        print("实录 / 证据 / 复核：", status["transcript"], "/", status["evidence"], "/", status["review"])
        print("最近审计" if latest == rows[-1] else "审计后有更新，需重核",
              latest["id"], latest["decision"], latest["result"], latest["why"], latest["evidence"])
    else:
        print("尚无审计记录")
    missing = manual = files = 0
    for row in rows:
        if row["id"] not in active or is_audit(row):
            continue
        evidence = row["evidence"]
        if evidence.startswith("file:"):
            if not missing_file(args.log, evidence):
                files += 1
                continue
            missing += 1
            state = "文件缺失"
        else:
            manual += 1
            state = "待人工核对"
        print(row["id"], state, evidence)
    print(f"总计 {len(rows)}，当前 {files + missing + manual} 条决定，文件存在 {files}，缺失 {missing}，待人工核对 {manual}")
    if latest:
        for ref in (latest["evidence"], status.get("review_ref")):
            if ref and missing_file(args.log, ref):
                print("最近审计材料缺失", ref)
                missing += 1
    if args.strict and (not latest or latest != rows[-1] or status["transcript"] != "FULL"
                        or status["evidence"] != "VERIFIED" or status["review"] != "CROSS_VENDOR"
                        or not status.get("reviewer") or not status.get("review_ref")):
        print("严格检查未达标")
        return 2
    return 1 if missing else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add", help="追加一条决策或更正")
    add.add_argument("log", type=Path)
    for field in ("phase", "decision", "why", "evidence", "result"):
        add.add_argument(field)
    audit = sub.add_parser("audit", help="追加实录覆盖、证据核对与复核状态")
    audit.add_argument("log", type=Path)
    audit.add_argument("--through", required=True, help="已核对的末行编号")
    audit.add_argument("--transcript", required=True, choices=TRANSCRIPT)
    audit.add_argument("--proof", required=True, choices=EVIDENCE)
    audit.add_argument("--review", required=True, choices=REVIEW)
    audit.add_argument("--reviewer")
    audit.add_argument("--review-ref")
    audit.add_argument("--scope", dest="why", required=True, help="范围、缺口及相关编号")
    audit.add_argument("--source", dest="evidence", required=True, help="核查材料位置或不可用原因")
    for command in (add, audit):
        command.add_argument("--run", help="默认读取 CODEX_THREAD_ID")
        command.add_argument("--agent", default="main")
    add.add_argument("--supersedes", default="", metavar="ID")
    verify = sub.add_parser("check", help="检查格式、更正关系和当前文件证据")
    verify.add_argument("log", type=Path)
    verify.add_argument("--strict", action="store_true", help="同时要求最新审计三项齐备")
    args = parser.parse_args()
    if args.log.suffix != ".tsv" or args.log.is_symlink() or (args.log.exists() and not args.log.is_file()):
        raise ValueError("日志须为普通 .tsv 文件")
    return check(args) if args.command == "check" else append(args)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        sys.exit(f"错误：{exc}")
