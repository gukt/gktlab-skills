"""Create only the missing skeleton files of a Replica project. Preview by default; never overwrite."""

import hashlib
from pathlib import Path

import layout
import original

TEMPLATES = Path(__file__).resolve().parents[1] / "main/templates"
GENRES = sorted(p.stem.removeprefix("glossary-") for p in TEMPLATES.glob("glossary-*.md"))
ENGINES = tuple(layout.ENGINE_IGNORE)

def template(name):
    return (TEMPLATES / name).read_text(encoding="utf-8")


def glossary(genre):
    text = template("glossary.md")
    if genre:
        text = text.rstrip() + "\n\n" + template(f"glossary-{genre}.md").replace("## ", "### ") + "\n"
    return text


def files(root, name, genre):
    readme = (f"# {name}\n\n<一句话说明复刻对象和目标>\n\n"
              "[术语](GLOSSARY.md) · [缺口与风险](GAP.md) · [范围](docs/adr/0001-scope.md) · [路径表](docs/replica/interaction-paths.md)"
              " · [工具选型](docs/replica/toolchain.md) · [项目工具](tools/README.md) · [文档导航](docs/README.md)\n")
    has_scope = any((root / "docs/adr").glob("*scope*.md"))
    source = "data" if original.legacy(root) else "original"
    registry = layout.registry(root).name
    wanted = {
        "README.md": readme,
        "AGENTS.md": "# 项目规则\n\n复刻流程由 gktlab-replica 调度。这里只写本项目特有、且 agent 不写就会做错的规则。\n",
        "GAP.md": template("gap.md"),
        "GLOSSARY.md": glossary(genre).replace("<游戏名>", name),
        "docs/README.md": "# 文档\n\n- [adr/](adr/) 决策\n- [replica/](replica/) 路径表、工具选型\n- [缺口与风险](../GAP.md)\n\n## 例外\n\n",
        "docs/adr/0001-scope.md": None if has_scope else template("scope-adr.md"),
        "docs/replica/interaction-paths.tsv": template("interaction-paths.tsv"),
        "docs/replica/interaction-paths.md": template("interaction-paths.md"),
        "docs/replica/toolchain.md": template("toolchain.md"),
        f"{source}/README.md": template("original.md") if source == "original" else "# 原版资料\n\n只读。版本见 `extracted/receipt.json` 的 `app_version`。\n",
        "tools/README.md": f"# 项目工具\n\n登记表见 [{registry}]({registry})。通用脚本放 `tools/<purpose>/`。登记路径相对 `tools/`，领域工具使用 `../levels/` 和 `../art/`，原型不登记。\n\n## 已退役\n\n",
        f"tools/{registry}": "\t".join(layout.TOOL_COLUMNS) + "\n",
    }
    if layout.map_only(root):
        for ext in ("md", "tsv"):
            wanted.pop(f"docs/replica/interaction-paths.{ext}")
        wanted["README.md"] = readme.replace("[路径表](docs/replica/interaction-paths.md)", "[界面地图](docs/replica/map/)")
        wanted["docs/README.md"] = wanted["docs/README.md"].replace("路径表", "界面地图")
        wanted["GLOSSARY.md"] = wanted["GLOSSARY.md"].replace(
            "路径表", "界面地图").replace("docs/replica/interaction-paths.tsv", "docs/replica/map/").replace("按路径 ID", "按页面和链接 ID")
    return {k: v for k, v in wanted.items() if v is not None and not (root / k).exists()}


def ignore_lines(root, engine):
    path = root / ".gitignore"
    existing = [l.rstrip() for l in path.read_text(encoding="utf-8-sig", errors="replace").splitlines()] \
        if path.is_file() else []
    rules = layout.ignore_rules(root) + layout.engine_rules(engine)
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
    engine = args.engine or layout.detect(root)
    name = args.name or root.name
    create = files(root, name, args.genre)
    dirs = [d for d in ("data" if original.legacy(root) else "original", "game", "docs/adr") if not (root / d).is_dir()]
    ignore = ignore_lines(root, engine)
    digest = hashlib.sha256(repr((str(root), sorted(create.items()), dirs, ignore)).encode()).hexdigest()
    result = {"root": str(root), "engine": engine,
              **({} if engine else {"note": "engine not detected; pass --engine or rerun init after game/ exists"}), "create": sorted(create), "mkdir": dirs,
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
