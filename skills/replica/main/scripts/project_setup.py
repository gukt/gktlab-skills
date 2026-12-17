"""Inspect and bootstrap only missing Replica project files."""

import hashlib
import os
import re
import subprocess
from pathlib import Path
from urllib.parse import quote, unquote

import interaction_path_csv
from artifact_fingerprint import canonical
from file_operations import assignments, locked, publish
from interaction_paths import inspect_table
from record_validation import text

DEFAULT = {
    "readme": "README.md",
    "ignore": ".gitignore",
    "glossary": "GLOSSARY.md",
    "scope": "docs/adr/0001-scope.md",
    "paths": "docs/replica/interaction-paths.md",
    "toolchain": "docs/replica/toolchain.md",
}
REFERENCES = Path(__file__).resolve().parents[1] / "references"
GLOSSARY = REFERENCES / "glossary"
README_LINKS = ("glossary", "scope", "paths", "toolchain")
IGNORE = (
    "/.studio/*\n!/.studio/project.json\n"
    "/data/raw/\n/data/local/\n/data/extracted/*\n"
    "/data/captures/*/videos/\n/data/captures/*/archive/\n"
    "/artifacts/\n/.work/\n/.cache/\n/.locks/\n"
    "/prototypes/*/output/\n/prototypes/*/.work/\n/prototypes/*/node_modules/\n"
    "/prototypes/*/game/[Ll]ibrary/\n/prototypes/*/game/[Tt]emp/\n"
    "/prototypes/*/game/[Oo]bj/\n/prototypes/*/game/[Ll]ogs/\n"
    "/prototypes/*/game/[Uu]ser[Ss]ettings/\n"
)


def checked(root, name):
    rel = Path(name)
    if rel.is_absolute() or not rel.parts or any(x in ("..", ".git") for x in rel.parts):
        raise ValueError(f"invalid project path: {name}")
    current = root
    for part in rel.parts:
        current = current / part
        if current.is_symlink() or (current.exists() and current != root / rel and not current.is_dir()):
            raise ValueError(f"unsafe path: {current}")
    if current.exists() and not current.is_file():
        raise ValueError(f"not a file: {name}")
    return current


def discover(root, overrides):
    if overrides.keys() - DEFAULT.keys():
        raise ValueError(f"supported paths: {list(DEFAULT)}")
    files = {}
    for key, name in DEFAULT.items():
        if key in overrides:
            files[key] = checked(root, overrides[key])
            continue
        path = checked(root, name)
        if not path.exists() and key not in ("readme", "ignore"):
            choices = []
            for folder in ("", "docs", "docs/replica", "docs/adr"):
                parent = root / folder
                if parent.resolve() != parent or not parent.is_dir():
                    continue
                for item in parent.iterdir():
                    if item.name.lower() == path.name.lower() or (
                        key == "scope" and re.fullmatch(r"(?:\d+-)?scope\.md", item.name, re.IGNORECASE)
                    ):
                        choices.append(item)
            if len(choices) > 1:
                raise ValueError(f"ambiguous {key}, specify --path: {choices}")
            if choices:
                path = checked(root, choices[0].relative_to(root))
            elif key == "scope":
                ids = [int(m[1]) for f in path.parent.glob("*.md") if (m := re.match(r"(\d+)-", f.name))]
                path = checked(root, f"docs/adr/{max(ids, default=0) + 1:04d}-scope.md")
        files[key] = path
    guide = files["paths"]
    content = guide.read_text() if guide.exists() else ""
    candidates = [checked(root, guide.with_suffix(ext).relative_to(root)) for ext in (".tsv", ".csv")]
    tables = [p for p in candidates if p.exists() or f"]({quote(p.name)})" in content]
    if len(tables) > 1:
        raise ValueError("ambiguous path tables: both TSV and CSV found")
    if tables or not guide.exists():
        files["path_data"] = tables[0] if tables else candidates[0]
    for p in files.values():
        if any(p in other.parents for other in files.values()):
            raise ValueError("overlapping project paths")
    if len({str(p).casefold() for p in files.values()}) != len(files):
        raise ValueError("duplicate project paths")
    return files


def glossary(terms):
    content = (GLOSSARY / "GLOSSARY.md").read_text()
    if terms:
        blocks = (GLOSSARY / "levels.md").read_text().strip().split("\n\n")
        available = {b.split("（")[0][2:]: b for b in blocks if b.startswith("**")}
        if set(terms) - available.keys():
            raise ValueError(f"unknown term, choose from {list(available)}")
        content += "\n## 关卡工具\n\n" + "\n\n".join(b for k, b in available.items() if k in terms) + "\n"
    return content


STACK_OUTPUTS = {
    "unity": ("[Ll]ibrary", "[Tt]emp", "[Oo]bj", "[Ll]ogs", "[Uu]ser[Ss]ettings"),
    "cocos": ("library", "temp", "local", "build", "node_modules"),
    "web": ("dist", "node_modules"),
}


def ignore_rules(root, engine):
    rules = IGNORE.splitlines()
    # Preserve existing local layouts without introducing them in new games.
    if (root / "data/extracted/README.md").is_file():
        rules.append("!/data/extracted/README.md")
    if (root / "gallery").is_dir():
        rules.extend(("/gallery/dist/", "/gallery/node_modules/"))
    game = root / "game"
    if not engine:
        if (game / "ProjectSettings/ProjectVersion.txt").is_file():
            engine = "unity"
        elif (game / "project.json").is_file() and (game / "assets").is_dir():
            engine = "cocos"
        elif (game / "package.json").is_file():
            # A package.json alone does not identify the engine or its build directory.
            rules.append("/game/node_modules/")
    for name in STACK_OUTPUTS.get(engine, ()):
        rules.extend((f"/game/{name}/", f"/prototypes/*/game/{name}/"))
    return "\n".join(dict.fromkeys(rules)) + "\n"


def git_review(root, files, rules):
    samples = [str(files[k].relative_to(root)) for k in files if k != "ignore"]
    samples.extend(("data/README.md", "data/manifest.json", "data/captures/sample/manifest.json"))
    for pattern in rules.splitlines():
        if pattern.startswith("!"):
            samples.append(pattern[1:].strip("/"))
            continue
        name = re.sub(r"\[([A-Z])[a-z]\]", r"\1", pattern.strip("/").replace("*", "sample"))
        samples.append(name + "/sample")
    try:
        if not any((folder / ".git").exists() for folder in (root, *root.parents)):
            return ["未建仓，跳过 Git 忽略检查"]
        result = subprocess.run(
            ["git", "--no-optional-locks", "check-ignore", "-v", "--no-index", "--", *samples],
            check=False,
            capture_output=True,
            text=True,
            cwd=root,
        )
    except FileNotFoundError:
        return ["Git 不可用"]
    if result.returncode not in (0, 1):
        return [result.stderr.strip()]
    return result.stdout.splitlines()


def plan(root, args):
    files = discover(root, assignments(args.path))
    name = args.name or root.name
    summary = args.summary
    if any(v and ("\n" in v or "\r" in v) for v in [name, summary]):
        raise ValueError("expected one-line name and summary")

    def link(key):
        return quote(os.path.relpath(files[key], files["readme"].parent), safe="/.-_")

    rules = ignore_rules(root, args.engine)
    path_data = files.get("path_data", files["paths"].with_suffix(".tsv"))
    docs = {
        "readme": f"# {name}\n\n{args.goal or '项目目标待定，按范围决策补齐。'}\n\n"
        f"[术语表]({link('glossary')}) · [范围决策]({link('scope')}) · [交互路径表]({link('paths')}) · [工具选型]({link('toolchain')})\n",
        "ignore": rules,
        "paths": interaction_path_csv.guide(quote(path_data.name)),
        "path_data": interaction_path_csv.write([], sep=interaction_path_csv.delimiter(path_data)),
        "toolchain": (REFERENCES / "toolchain.md").read_text(),
        "scope": "# 项目范围\n\n"
        + "".join(
            f"## {label}\n\n{value or '待定，需确认' + label + '。'}\n\n"
            for label, value in [
                ("参考范围", args.reference),
                ("实现范围", args.implementation),
                ("验收范围", args.acceptance),
                ("发布范围", args.release),
                ("平台、授权与技术选择", args.context),
            ]
        ).rstrip()
        + "\n",
    }
    template = glossary(args.term)
    docs["glossary"] = template.replace("<游戏名>", name).replace(
        "<一句话介绍玩法>", summary or "<一句话介绍玩法>"
    )
    create = {}
    existing = {}
    notes = []
    for key, path in files.items():
        rel = str(path.relative_to(root))
        if not path.exists():
            create[rel] = docs[key]
            continue
        data = path.read_bytes()
        existing[rel] = hashlib.sha256(data).hexdigest()
        content = data.decode("utf-8")
        if key == "paths" and "path_data" in files:
            if f"]({quote(files['path_data'].name)})" not in content:
                notes.append("核对路径说明与数据表，保留原数据并确认唯一清单")
        elif key in ("paths", "path_data"):
            table = inspect_table(content, delimiter=interaction_path_csv.delimiter(path))
            notes.extend(table["issues"])
            if any(row["legacy"] for row in table["paths"].values()):
                notes.append("旧表，保留原列，按接续规则核对")
        if key == "readme":
            links = re.findall(r"\]\(([^)]+)\)", content)
            for target in README_LINKS:
                if not any(
                    (path.parent / unquote(url.split("#", 1)[0])).resolve() == files[target]
                    for url in links
                    if "://" not in url
                ):
                    notes.append(f"核对 README 链接 {target}")
        if key == "glossary":
            if "<游戏名>" in content or "<一句话介绍玩法>" in content:
                notes.append("补齐词表中的游戏名或简介")
            for term in re.findall(r"^\*\*([^（*]+)", template, re.MULTILINE):
                if term not in content:
                    notes.append(f"核对术语或同义词 {term}")
    if not files["scope"].exists():
        candidates = sorted(f.name for f in files["scope"].parent.glob("*.md") if f.name != "README.md")
        if candidates:
            notes.append(f"先核对已有决策，等价范围用 --path scope=实际路径复用 {candidates}")
    required = []
    if not files["glossary"].exists() and not text(summary):
        required.append("--summary")
    token = hashlib.sha256(canonical([str(root), existing, create])).hexdigest()
    return {
        "git_check_ignore": git_review(root, files, rules),
        "ignore_suggestions": sorted(set(rules.splitlines()) - set(files["ignore"].read_text().splitlines()))
        if files["ignore"].exists()
        else [],
        "create": create,
        "reuse": list(existing),
        "review": notes,
        "required": required,
        "plan_sha256": token,
    }


def setup(args):
    root = args.root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError("expected project directory")
    if args.mode != "apply":
        result = plan(root, args)
        if args.mode == "inspect":
            result["missing"] = list(result.pop("create"))
            del result["plan_sha256"]
        return result
    with locked(root):
        result = plan(root, args)
        if args.plan != result["plan_sha256"]:
            raise ValueError("missing or stale --plan, preview again")
        if result["required"]:
            raise ValueError(f"missing {result['required']}")
        created = []
        for name, body in result["create"].items():
            path = checked(root, name)
            path.parent.mkdir(parents=True, exist_ok=True)
            publish(checked(root, name), body.encode())
            created.append(name)
        return {
            "created": created,
            "reuse": result["reuse"],
            "review": result["review"],
            "git_check_ignore": git_review(
                root, discover(root, assignments(args.path)), ignore_rules(root, args.engine)
            ),
        }
