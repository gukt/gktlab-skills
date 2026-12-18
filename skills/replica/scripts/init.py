"""Create only the missing skeleton files of a Replica project. Preview by default; never overwrite."""

import hashlib
import json
from pathlib import Path

import layout

TEMPLATES = Path(__file__).resolve().parents[1] / "main/templates"
GENRES = sorted(p.stem.removeprefix("glossary-") for p in TEMPLATES.glob("glossary-*.md"))
ENGINES = ("unity", "cocos", "godot", "web")

ENGINE_OUTPUTS = {
    "unity": ("[Ll]ibrary", "[Tt]emp", "[Oo]bj", "[Ll]ogs", "[Uu]ser[Ss]ettings"),
    "cocos": ("library", "temp", "local", "build"),
    "godot": (".godot",),
    "web": ("dist",),
}
def template(name):
    return (TEMPLATES / name).read_text(encoding="utf-8")


def glossary(genre):
    text = template("glossary.md")
    if genre:
        text = text.rstrip() + "\n\n" + template(f"glossary-{genre}.md").replace("## ", "### ") + "\n"
    return text


def detect(root):
    game = root / "game"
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


def files(root, name, genre):
    readme = (f"# {name}\n\n<一句话说明复刻对象和目标>\n\n"
              "[术语](GLOSSARY.md) · [范围](docs/adr/0001-scope.md) · [路径表](docs/replica/interaction-paths.md)"
              " · [工具选型](docs/replica/toolchain.md) · [项目工具](tools/README.md) · [文档导航](docs/README.md)\n")
    has_scope = any((root / "docs/adr").glob("*scope*.md"))
    wanted = {
        "README.md": readme,
        "AGENTS.md": "# 项目规则\n\n复刻流程由 gktlab-replica 调度。这里只写本项目特有、且 agent 不写就会做错的规则。\n",
        "GLOSSARY.md": glossary(genre).replace("<游戏名>", name),
        "docs/README.md": "# 文档\n\n- [adr/](adr/) 决策\n- [replica/](replica/) 路径表、工具选型、缺口\n\n## 例外\n\n",
        "docs/adr/0001-scope.md": None if has_scope else template("scope-adr.md"),
        "docs/replica/interaction-paths.tsv": template("interaction-paths.tsv"),
        "docs/replica/interaction-paths.md": template("interaction-paths.md"),
        "docs/replica/toolchain.md": template("toolchain.md"),
        "data/README.md": "# 原版资料\n\n只读。版本见 `extracted/manifest.json` 的 `app_version`。\n",
        "tools/README.md": "# 项目工具\n\n登记表见 [tools.tsv](tools.tsv)。脚本放 `tools/<purpose>/`。\n\n## 已退役\n\n",
        "tools/tools.tsv": "\t".join(layout.TOOL_COLUMNS) + "\n",
    }
    return {k: v for k, v in wanted.items() if v is not None and not (root / k).exists()}


def ignore_lines(root, engine):
    path = root / ".gitignore"
    existing = [l.rstrip() for l in path.read_text(encoding="utf-8-sig", errors="replace").splitlines()] \
        if path.is_file() else []
    outputs = ENGINE_OUTPUTS.get(engine, ())
    rules = layout.IGNORE + [f"/game/{d}/" for d in outputs] + [f"/prototypes/*/game/{d}/" for d in outputs]
    missing = [r for r in rules if r not in existing]
    # Git applies the last matching rule, so re-append negations after any newly added ignore.
    if any(not r.startswith("!") for r in missing):
        missing += [r for r in rules if r.startswith("!") and r not in missing]
    return missing


def init(args):
    root = Path(args.root).resolve()
    if args.genre and args.genre not in GENRES:
        raise ValueError(f"--genre is one of {GENRES}")
    engine = args.engine or detect(root)
    name = args.name or root.name
    create = files(root, name, args.genre)
    dirs = [d for d in ("data", "game", "docs/adr") if not (root / d).is_dir()]
    ignore = ignore_lines(root, engine)
    digest = hashlib.sha256(repr((str(root), sorted(create.items()), dirs, ignore)).encode()).hexdigest()
    result = {"root": str(root), "engine": engine, "create": sorted(create), "mkdir": dirs,
              "gitignore_add": ignore, "plan_sha256": digest}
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
    issues = layout.check(root)["issues"]
    return result | {"applied": True, "issues": issues}
