"""Create only the missing skeleton files of a Replica project. Preview by default; never overwrite."""

import hashlib
import json
from pathlib import Path

import map_view

SKILL = Path(__file__).resolve().parents[1]
TEMPLATES = SKILL / "main/templates"
GENRES = sorted(p.stem.removeprefix("glossary-") for p in TEMPLATES.glob("glossary-*.md"))
IGNORE = [
    "/original/*/raw/", "/original/*/extracted/*", "!/original/*/extracted/receipt.json",
    "!/original/*/extracted/README.md", "/original/*/captures/*/videos/", "/original/*/captures/*/archive/",
    "/artifacts/*", "!/artifacts/comparison/", "/artifacts/comparison/*/*", "!/artifacts/comparison/*/report.md",
    "/art/*/gen/", "/art/*/candidates/", "/.cache/", "/.work/", "/.locks/", "node_modules/", "__pycache__/",
    "/prototypes/*/output/", "/prototypes/*/.work/",
]
ENGINE_IGNORE = {
    "unity": ["[Ll]ibrary/", "[Tt]emp/", "[Oo]bj/", "[Ll]ogs/", "[Uu]ser[Ss]ettings/", "[Bb]uild/", "[Bb]uilds/",
              ".vs/", "*.csproj", "*.sln"],
    "cocos": ["library/", "temp/", "local/", "build/"],
    "godot": [".godot/", ".import/"],
    "web": ["dist/", "build/", ".vite/"],
}
ENGINES = tuple(ENGINE_IGNORE)


def detect(root):
    game = Path(root) / "game"
    if (game / "ProjectSettings/ProjectVersion.txt").is_file():
        return "unity"
    if (game / "project.godot").is_file():
        return "godot"
    if (game / "assets").is_dir() and ((game / "project.json").is_file() or creator(game / "package.json")):
        return "cocos"
    if (game / "package.json").is_file() or (game / "index.html").is_file():
        return "web"
    return None


def creator(package):
    """Cocos Creator 3 marks package.json with a creator block."""
    try:
        return "creator" in json.loads(package.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        return False


def template(name):
    return (TEMPLATES / name).read_text(encoding="utf-8")


def glossary(genre):
    text = template("glossary.md")
    if genre:
        text = text.rstrip() + "\n\n" + template(f"glossary-{genre}.md").replace("## ", "### ") + "\n"
    return text


def files(root, name, genre):
    has_scope = any((root / "docs/adr").glob("*scope*.md"))  # legacy location
    wanted = {
        "README.md": (f"# {name}\n\n<一句话说明复刻对象和目标>\n\n"
                      "[术语](GLOSSARY.md) · [缺口与风险](GAP.md) · [范围](docs/replica/scope.md)"
                      " · [页面清单](docs/replica/map/) · [工具选型](docs/replica/toolchain.md)"
                      " · [项目工具](tools/README.md)\n"),
        "AGENTS.md": "# 项目规则\n\n复刻流程由 gktlab-replica 调度。这里只写本项目特有、且 agent 不写就会做错的规则。\n",
        "GAP.md": template("gap.md"),
        "GLOSSARY.md": glossary(genre).replace("<游戏名>", name),
        "docs/README.md": "# 文档\n\n- [adr/](adr/) 决策\n- [replica/](replica/) 范围、页面清单、进度、工具选型\n- [缺口与风险](../GAP.md)\n",
        "docs/replica/scope.md": None if has_scope else template("scope.md"),
        "docs/replica/toolchain.md": template("toolchain.md"),
        "original/README.md": template("original.md"),
        "tools/README.md": "# 项目工具\n\n这里只放用过两次以上的工具。一行写一个：路径、用途、运行命令。一次性脚本放 `.work/`。\n",
    }
    if not (root / "docs/replica/interaction-paths.tsv").exists():
        headers = json.loads((SKILL / "schema/tables.json").read_text(encoding="utf-8"))
        for table, columns in headers.items():
            wanted[f"docs/replica/map/{table}.tsv"] = "\t".join(columns) + "\n"
        wanted["docs/replica/map/conditions.yml"] = "schema: replica.conditions/1\nitems: []\n"
        if (root / "docs/replica/map/pages").is_dir():  # YAML layout: never mix the two.
            wanted = {k: v for k, v in wanted.items() if not k.startswith("docs/replica/map/")}
        wanted["docs/replica/mechanics.tsv"] = "\t".join(map_view.MECHANIC_FIELDS) + "\n"
    return {k: v for k, v in wanted.items() if v is not None and not (root / k).exists()}


def ignore_lines(root, engine):
    path = root / ".gitignore"
    existing = [l.rstrip() for l in path.read_text(encoding="utf-8-sig", errors="replace").splitlines()] \
        if path.is_file() else []
    outputs = ENGINE_IGNORE.get(engine, [])
    rules = IGNORE + [f"/game/{d}" for d in outputs] + [f"/prototypes/*/game/{d}" for d in outputs]
    missing = [r for r in rules if r not in existing]
    # Git applies the last matching rule, so a negation goes after any newly added ignore that covers it.
    added = [r.rstrip("*") for r in missing if not r.startswith("!")]
    missing += [r for r in rules if r.startswith("!") and r not in missing
                and any(r[1:].startswith(a) for a in added)]
    return missing


def init(args):
    root = Path(args.root).resolve()
    if args.genre and args.genre not in GENRES:
        raise ValueError(f"--genre is one of {GENRES}")
    engine = args.engine or detect(root)
    create = files(root, args.name or root.name, args.genre)
    dirs = [d for d in ("original", "game", "docs/adr") if not (root / d).is_dir()]
    ignore = ignore_lines(root, engine)
    digest = hashlib.sha256(repr((str(root), sorted(create.items()), dirs, ignore)).encode()).hexdigest()
    result = {"root": str(root), "engine": engine,
              **({} if engine else {"note": "engine not detected; pass --engine or rerun init after game/ exists"}),
              "create": sorted(create), "mkdir": dirs, "gitignore_add": ignore, "plan_sha256": digest}
    if not args.apply:
        return result | {"issues": []}
    if args.apply != digest:
        raise ValueError("plan changed since preview; rerun without --apply")
    root.mkdir(parents=True, exist_ok=True)
    for d in dirs:
        (root / d).mkdir(parents=True, exist_ok=True)
    for rel, text in create.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    if ignore:
        path = root / ".gitignore"
        old = path.read_bytes() if path.is_file() else b""
        nl = b"\r\n" if b"\r\n" in old else b"\n"
        tail = b"" if not old or old.endswith(b"\n") else nl
        path.write_bytes(old + tail + nl.join(r.encode() for r in ignore) + nl)
    return result | {"applied": True, "issues": []}
