"""Optional checks for marked Markdown indexes. Never write project files."""

import re
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
from pathlib import PurePosixPath
from urllib.parse import quote

START, END = "<!-- index:start -->", "<!-- index:end -->"
FIELDS = ("状态", "日期", "范围", "证据")


def metadata(text):
    lines = text.splitlines()[:15]
    fields = {}
    for line in lines:
        match = re.match(r"^(状态|日期|范围|证据)\s*[:：]\s*(.*)$", line.strip())
        if match:
            fields[match[1]] = match[2].strip()
    dates = re.findall(r"\d{4}-\d{2}-\d{2}", fields.get("日期", ""))
    fields["updated"] = dates[-1] if dates else ""
    fields["title"] = next(
        (line[2:].strip() for line in lines if line.startswith("# ")), ""
    )
    return fields


class Documents:
    def __init__(self, emit, stale_days, changed):
        self.emit = emit
        self.stale_days = stale_days
        self.changed = changed
        self.pages = {}
        self.indexes = {}
        self.summary = {}

    def inspect(self, key, text, links):
        page = self.pages[key] = metadata(text)
        if (
            self.stale_days
            and page["updated"]
            and not page.get("状态", "").startswith("已作废")
        ):
            try:
                age = (
                    datetime.now(timezone.utc).date()
                    - date.fromisoformat(page["updated"])
                ).days
            except ValueError:
                self.emit("invalid_date", key)
            else:
                if age > self.stale_days:
                    self.emit("age_hint", [key, age])
        if self.changed and key not in self.changed:
            for item in sorted(
                {p for targets in links.values() for p in targets} & self.changed
            ):
                self.emit("changed_link_target", [key, item])
        if PurePosixPath(key).name.lower() != "readme.md":
            return
        lines = [line.strip() for line in text.splitlines()]
        if START not in lines and END not in lines:
            return
        if (
            lines.count(START) != 1
            or lines.count(END) != 1
            or lines.index(END) < lines.index(START)
        ):
            self.emit("index_markers", key)
            return
        rows = self.indexes[key] = []
        research = False
        for i in range(lines.index(START) + 1, lines.index(END)):
            if lines[i].startswith("|"):
                if lines[i].replace(" ", "") == "|文档|范围|状态|更新|":
                    research = True
            else:
                research = False
            for target in links.get(i + 1, ()):
                if target.lower().endswith((".md", ".mdx")):
                    rows.append((target, i + 1, lines[i] if research else ""))
                    if research:
                        break  # Only the first column indexes a document.

    def check(self):
        for key, rows in self.indexes.items():
            parent = PurePosixPath(key).parent
            expected = {
                k
                for k in self.pages
                if PurePosixPath(k).is_relative_to(parent)
                and PurePosixPath(k).name.lower() != "readme.md"
                and k.lower().endswith(".md")
            }
            listed = Counter(k for k, _, _ in rows)
            self.summary[key] = {
                "documents": len(expected),
                "entries": len(rows),
                "covered": len(expected & listed.keys()),
            }
            for k in sorted(expected - listed.keys()):
                self.emit("index_unlisted", [key, k])
            for k, n in listed.items():
                if n > 1:
                    self.emit("index_duplicate", [key, k, n])
                if k not in self.pages:
                    self.emit("index_unseen", [key, k])
            for k, n, line in rows:
                if k not in self.pages:
                    continue
                page = self.pages[k]
                # Only interpret columns of the known four-column research table.
                cells = re.split(r"(?<!\\)\|", line.strip("|"))
                if len(cells) != 4 or not line.startswith("| ["):
                    continue
                missing = [f for f in FIELDS if not page.get(f)]
                if missing:
                    self.emit("metadata_missing", [k, missing])
                for field, value in zip(("状态", "updated"), cells[2:]):
                    if (
                        page.get(field)
                        and value.strip().replace(r"\|", "|") != page[field]
                    ):
                        self.emit("index_mismatch", [key, n, k, field])
                if any(page.get(f) == "待补" for f in FIELDS):
                    self.emit("metadata_placeholder", k)
        return self.summary

    def render(self, directory):
        parent = PurePosixPath(directory)
        key = (parent / "README.md").as_posix()
        if key not in self.indexes:
            raise SystemExit(
                "expected a scanned README.md with index:start and index:end markers"
            )
        groups = defaultdict(list)
        for name, page in self.pages.items():
            path = PurePosixPath(name)
            if (
                not path.is_relative_to(parent)
                or path.name.lower() == "readme.md"
                or path.suffix != ".md"
            ):
                continue
            if not all(page.get(f) for f in FIELDS):
                raise SystemExit("missing research metadata: " + name)
            groups[path.stem.split("-")[0]].append((path, page))
        out = []
        for topic, items in sorted(groups.items()):
            out.extend(
                [
                    f"### {topic}",
                    "",
                    "| 文档 | 范围 | 状态 | 更新 |",
                    "| --- | --- | --- | --- |",
                ]
            )
            items.sort(key=lambda pair: pair[0].as_posix())
            items.sort(key=lambda pair: pair[1]["updated"], reverse=True)
            items.sort(
                key=lambda pair: (
                    pair[1]["状态"].startswith("已作废"),
                    not pair[0].stem.endswith("-overview"),
                )
            )
            for path, page in items:
                link = quote(path.relative_to(parent).as_posix(), safe="/-._")
                title = (page["title"] or path.stem).replace("|", r"\|")
                scope = page["范围"].replace("|", r"\|")
                out.append(
                    f"| [{title}]({link}) | {scope} | {page['状态'] or '—'} | {page['updated'] or '—'} |"
                )
            out.append("")
        return "\n".join(out)
