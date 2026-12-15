"""Markdown path sections. Keep examples outside the list and history after it."""

import re
import shlex

from records import text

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
GUIDE = """## 维护方式

在项目根目录运行。将 R 指向 gktlab-replica 的 scripts/replica.py，T 指向本文件。示例 ID 和证据请替换为实值。

```sh
R="$HOME/.agents/skills/gktlab-replica/scripts/replica.py"
T="docs/replica/interaction-paths.md"
python3 "$R" paths "$T"
python3 "$R" paths update "$T" --actor implement --id A --add --set '交互路径=首页 → 开局' --set 静态线索=Start
python3 "$R" paths update "$T" --actor playtest --id A --set 动态证据=E1 --set 采集=已采集
python3 "$R" paths update "$T" --actor implement --id A --set 实现=已实现
```

更新默认预览。核对 diff 后在同一命令末尾追加 `--apply "预览返回的table_sha256"`。手改后运行第一条检查命令。
静态线索记代码或配置。动态证据记原版实测记录 ID 或文件。勾选对应已采集、基准验收、直达为是，以及精修已通过、已跳过或不适用。
"""


def state(value, choices):
    cleaned = value.replace("**", "").replace("`", "").strip()
    for choice in choices:
        if cleaned == choice or re.match(re.escape(choice) + r"[\s（(：:，,；;·\[<]", cleaned):
            return choice
    return None


def cites(cell, reference):
    # Match a full ID, link target or reason, not R1 inside R10 or folder/R1.md.
    boundary = r"[\s`*\[\]()（）《》、，,；;：:。·<>]"
    return bool(re.search(rf"(?:^|{boundary}){re.escape(reference)}(?=$|{boundary})", cell))


def template(path):
    guide = GUIDE.replace('"docs/replica/interaction-paths.md"', shlex.quote(str(path)))
    return f"# 交互路径\n\n{guide}\n{SECTION}\n\n## 维护记录\n"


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


def convert(lines, header, positions, info, proof, path, static_only, nl):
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
    guide = template(path).split("\n\n", 1)[1]
    content = guide.replace(SECTION, SECTION + ("\n\n" + "\n\n".join(body) if body else ""))
    return "".join(lines[:first]) + content.replace("\n", nl) + "".join(lines[end:])
