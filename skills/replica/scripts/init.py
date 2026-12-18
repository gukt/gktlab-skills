"""Create only the missing skeleton files of a Replica project. Preview by default; never overwrite."""

import hashlib
import subprocess
from pathlib import Path

import layout

TEMPLATES = Path(__file__).resolve().parents[1] / "main/templates"
GENRES = sorted(p.stem.removeprefix("glossary-") for p in TEMPLATES.glob("glossary-*.md"))
ENGINES = ("unity", "cocos", "godot", "web")

IGNORE = [
    "/data/raw/", "/data/local/", "/data/extracted/*", "!/data/extracted/manifest.json",
    "!/data/extracted/receipt.json", "/data/captures/*/videos/",
    "/artifacts/", "/.cache/", "/.work/", "/.locks/",
    "/gallery/dist/", "/gallery/node_modules/", "node_modules/", "__pycache__/",
]
ENGINE_OUTPUTS = {
    "unity": ("[Ll]ibrary", "[Tt]emp", "[Oo]bj", "[Ll]ogs", "[Uu]ser[Ss]ettings"),
    "cocos": ("library", "temp", "local", "build"),
    "godot": (".godot",),
    "web": ("dist",),
}
# Samples for `git check-ignore`: (path, should be ignored)
IGNORE_SAMPLES = [
    ("data/raw/original.apk", True), ("data/local/key.txt", True), ("artifacts/builds/x", True),
    ("data/captures/iphone-13/videos/a.mov", True), ("data/extracted/assets/images/a.png", True),
    ("data/extracted/manifest.json", False), ("data/captures/iphone-13/manifest.json", False),
    ("data/captures/iphone-13/screenshots/a.png", False), ("docs/replica/interaction-paths.tsv", False),
]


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
    if (game / "project.json").is_file() and (game / "assets").is_dir():
        return "cocos"
    return None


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
        "tools/tools.tsv": "工具\t状态\t用途\t命令\t输入\t输出\t退出条件\n",
    }
    return {k: v for k, v in wanted.items() if v is not None and not (root / k).exists()}


def ignore_lines(root, engine):
    existing = (root / ".gitignore").read_text(encoding="utf-8").splitlines() if (root / ".gitignore").is_file() else []
    rules = IGNORE + [f"/game/{d}/" for d in ENGINE_OUTPUTS.get(engine, ())]
    return [r for r in rules if r not in existing]


def ignore_review(root):
    if subprocess.run(["git", "-C", str(root), "rev-parse"], capture_output=True).returncode:
        return ["not a Git work tree; .gitignore samples not checked"]
    wrong = []
    for sample, ignored in IGNORE_SAMPLES:
        hit = subprocess.run(["git", "-C", str(root), "check-ignore", "-q", "--no-index", sample]).returncode == 0
        if hit != ignored:
            wrong.append(f"gitignore: {sample} should be {'ignored' if ignored else 'tracked'}")
    return wrong


def init(args):
    root = Path(args.root).resolve()
    if args.genre and args.genre not in GENRES:
        raise ValueError(f"--genre is one of {GENRES}")
    engine = args.engine or detect(root)
    name = args.name or root.name
    create = files(root, name, args.genre) if root.is_dir() else {}
    dirs = [d for d in ("data", "game", "docs/adr") if not (root / d).is_dir()]
    ignore = ignore_lines(root, engine)
    digest = hashlib.sha256(repr((sorted(create.items()), dirs, ignore)).encode()).hexdigest()
    result = {"root": str(root), "engine": engine, "create": sorted(create), "mkdir": dirs,
              "gitignore_add": ignore, "plan_sha256": digest}
    if not args.apply:
        return result | {"issues": []}
    if args.apply != digest:
        raise ValueError("plan changed since preview; rerun without --apply")
    for d in dirs:
        (root / d).mkdir(parents=True, exist_ok=True)
    for rel, text in create.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    if ignore:
        path = root / ".gitignore"
        old = path.read_text(encoding="utf-8") if path.is_file() else ""
        path.write_text(old + ("" if not old or old.endswith("\n") else "\n") + "\n".join(ignore) + "\n", encoding="utf-8")
    issues = ignore_review(root) + layout.check(root)["issues"]
    return result | {"applied": True, "issues": issues}
