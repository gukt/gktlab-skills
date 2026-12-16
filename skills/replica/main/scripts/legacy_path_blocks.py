"""Markdown path sections. Keep examples outside the list and history after it."""

import re

from record_validation import text

SECTION = "## 交互路径清单"
FIELDS = [
    "ID",
    "交互路径",
    "前置条件",
    "批次",
    "静态线索",
    "动态证据",
    "采集",
    "实现",
    "可一键到达",
    "精修",
]
DONE = {
    "采集": ("已采集",),
    "实现": ("基准验收",),
    "可一键到达": ("是",),
    "精修": ("已通过", "已跳过", "不适用"),
}
GUIDE = """按 ID 找到路径，直接修改对应字段并同步勾选。新增路径时复制一条，换用新 ID，重填条件和线索，清空证据并重置进度。

- 静态线索来自代码、配置或资源。动态证据填写实测记录 ID 或文件路径。
- 采集在有完整实测证据时勾选。实现依次为未实现、已实现、基准验收，仅基准验收时勾选。
- 可一键到达为“是”时勾选，受限时写“不可达（原因）”。精修为已通过、已跳过或不适用时勾选并附依据。
"""


REVOKED = re.compile(r"撤销|作废|失效|未通过|待复核|已驳回|已回退|取消验收")


def state(value, choices):
    cleaned = value.replace("**", "").replace("`", "").strip()
    for choice in choices:
        if cleaned == choice:
            return choice
        if not re.match(re.escape(choice) + r"[\s（(：:，,；;·\[<]", cleaned):
            continue
        # Reasons for an unreachable path and pending work are free text.
        if choice in ("不可达", "待精修", "精修中", "未实现", "待采集", "待回归"):
            return choice
        tail = cleaned[len(choice) :].strip()
        if REVOKED.search(tail) or any(
            other != choice and len(other) > 1 and other in tail for other in choices
        ):
            return None
        if choice == "基准验收" and not re.fullmatch(r"[（(]?需补采.+", tail):
            return None
        if choice == "是" and re.search(r"(?:^|[（(：: ])否", tail):
            return None
        return choice
    return None


def cites(cell, reference):
    # Match a full ID, link target or reason, not R1 inside R10 or folder/R1.md.
    boundary = r"[\s`*\[\]()（）《》、，,；;：:。·<>]"
    return bool(re.search(rf"(?:^|{boundary}){re.escape(reference)}(?=$|{boundary})", cell))


def template():
    return f"# 交互路径\n\n{GUIDE}\n{SECTION}\n\n## 维护记录\n"


def field(name, value):
    prefix = "- "
    if name in DONE:
        checked = state(value, DONE[name]) is not None
        prefix += "[x] " if checked else "[ ] "
    return f"{prefix}{name}：{value}"


def render_block(row):
    lines = [f"### {row['ID']} · {row['交互路径']}", ""]
    for name, value in row.items():
        if name not in ("ID", "交互路径"):
            lines.append(field(name, value))
    return "\n".join(lines)


def section(lines):
    fence = None
    for i, line in enumerate(lines):
        if line.strip().startswith(("```", "~~~")):
            fence = None if fence == line.strip()[:3] else fence or line.strip()[:3]
        elif not fence and line.rstrip() == SECTION:
            end = next(
                (j for j in range(i + 1, len(lines)) if re.match(r"^#{1,2} ", lines[j])),
                len(lines),
            )
            yield i, end


def parse(lines, start, end, issues):
    rows = []
    row = None
    for i in range(start + 1, end):
        line = lines[i].rstrip()
        if not line:
            continue
        if line.startswith("### ") and " · " in line:
            key, title = line[4:].split(" · ", 1)
            row = {"ID": key, "交互路径": title}
            rows.append((i + 1, row))
            continue
        match = re.fullmatch(r"- (?:\[([ x])\] )?([^：]+)：(.*)", line)
        if row is None or not match:
            issues.append(f"line {i + 1}: expected path heading or field")
            continue
        _, name, value = match.groups()
        if name in row or name in ("状态", "证据") or field(name, value) != line:
            issues.append(f"line {i + 1}: duplicate, reserved or inconsistent field {name}")
        row[name] = value
    for n, row in rows:
        missing = [k for k in FIELDS if k not in row]
        if missing:
            issues.append(f"line {n}: missing {missing}")
    return rows


def rewrite(lines, info, positions, nl):
    """Replace only changed blocks. Keep surrounding prose and history intact."""
    start, end = next(section(lines))
    output = lines[: start + 1]
    cursor = start + 1
    for key, item in info["paths"].items():
        row = item["cells"]
        if key in positions:
            i = positions[key] - 1
            output.extend(lines[cursor:i])
            cursor = i + 1
            while cursor < end and not lines[cursor].startswith("### "):
                cursor += 1
            while cursor > i + 1 and not lines[cursor - 1].strip():
                cursor -= 1
            if item.get("original") == row:
                output.extend(lines[i:cursor])
                continue
        else:
            if not output[-1].endswith("\n"):
                output[-1] += nl
            output.append(nl)
        output.append(render_block(row).replace("\n", nl) + nl)
    return "".join(output + lines[cursor:])


def convert(lines, header, positions, info, proof, static_only, nl):
    first = header[0] - 1
    end = max(positions.values(), default=first + 2)
    if end != first + 2 + len(positions):
        raise ValueError("expected contiguous table")
    body = []
    for key, item in info["paths"].items():
        old = item["cells"].copy()
        if old.keys() & {"旧证据", "动态证据", "旧采集"}:
            raise ValueError("ambiguous evidence fields")
        evidence = old.pop("证据", "")
        facts = proof.get(key, {})
        if not isinstance(facts, dict):
            raise TypeError("invalid migration facts")
        verified = facts.get("capture_verified")
        if static_only:
            if text(verified) or item["capture"] == "已采集" or text(old.get("静态线索")):
                raise ValueError(f"{key}: conflicting static-only migration")
            old["静态线索"] = evidence or "—"
            evidence = ""
        if text(verified) and not cites(evidence, verified):
            raise ValueError(f"{key}: unknown evidence")
        if evidence and evidence != "—":
            old["旧证据"] = evidence
        old["动态证据"] = verified if text(verified) else "—"
        if item["capture"] == "已采集" and not text(verified):
            old["旧采集"] = old["采集"]
            old["采集"] = "待采集"
        row = {k: old.pop(k, "—") for k in FIELDS}
        if any("：" in name or name.startswith("[") for name in old):
            raise ValueError("unsupported field name")
        row.update(old)
        body.append(render_block(row))
    guide = template().split("\n\n", 1)[1]
    content = guide.replace(SECTION, SECTION + ("\n\n" + "\n\n".join(body) if body else ""))
    return "".join(lines[:first]) + content.replace("\n", nl) + "".join(lines[end:])
