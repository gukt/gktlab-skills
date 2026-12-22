"""Check a Replica project against the directory contract in references/layout.md. Read-only."""

import csv
import json
import re
import subprocess
from pathlib import Path

import paths
import original

GLOSSARY = Path(__file__).resolve().parents[1] / "main/templates/glossary.md"

KEBAB = r"[a-z0-9]+(?:-[a-z0-9]+)*"
PRODUCTS = "baseline|iaa|premium|iap"
PORTALS = "itch|crazygames|poki|gamedistribution|xiaohongshu"
BASE_TARGETS = ("web", "wechat", "douyin", "taptap", "android", "ios", "steam", "desktop")
TARGETS = f"web-(?:{PORTALS})|" + "|".join(BASE_TARGETS)
VARIANT = re.compile(rf"(?:{PRODUCTS})-(?:{TARGETS})(?:-{KEBAB})?")
BATCH = re.compile(rf"\d{{4}}-\d{{2}}-\d{{2}}-{KEBAB}")
NAME = re.compile(KEBAB)
SERIAL = re.compile(r"emulator(?:-.*)?|unknown|device(?:-?\d+)?|[0-9a-f]{8,}|[a-z]+\d{6,}")
# A real device is a model name; emulators and developer tools have fixed forms.
DEVICE_FORMS = {"emu": re.compile(r"emu-[a-z]+-\d+(?:-\d+)*"),
                "devtools": re.compile(rf"devtools-(?:{TARGETS})")}
TOOL_COLUMNS = ["工具", "状态", "用途", "命令", "输入", "输出", "退出条件"]

# Git: originals, local inputs, extracted content, raw recordings, builds and caches stay out;
# the extraction receipt and README, capture manifests, screenshots, clips and receipts are tracked.
# data/extracted/manifest.json lists every extracted file and can pass 100 MB, so it stays local. init writes these rules, layout samples them.
IGNORE = [
    "/data/raw/", "/data/local/", "/data/extracted/*",
    "!/data/extracted/receipt.json", "!/data/extracted/README.md", "/data/captures/*/videos/",
    "/artifacts/", "/.cache/", "/.work/", "/.locks/",
    "/gallery/dist/", "/gallery/node_modules/", "node_modules/", "__pycache__/",
    "/prototypes/*/output/", "/prototypes/*/.work/", "/prototypes/*/node_modules/",
]
IGNORE_SAMPLES = [
    ("data/raw/original.apk", True), ("data/local/key.txt", True), ("artifacts/builds/x", True),
    ("data/captures/iphone-13/videos/a.mov", True), ("data/extracted/assets/images/a.png", True),
    (".cache/x", True), (".work/x/y", True),
    ("data/extracted/manifest.json", True), ("data/extracted/receipt.json", False),
    ("data/captures/iphone-13/manifest.json", False),
    ("data/captures/iphone-13/screenshots/a.png", False), ("data/captures/iphone-13/clips/a.mp4", False),
    ("GAP.md", False), ("docs/replica/interaction-paths.tsv", False),
    ("prototypes/probe/output/a.png", True), ("prototypes/probe/README.md", False),
]
NEVER_TRACKED = ("data/raw", "data/local", "artifacts", ".cache", ".work", ":(glob)data/captures/*/videos/**",
                 ":(glob)data/extracted/**",
                 ":(exclude)data/extracted/receipt.json", ":(exclude)data/extracted/README.md",
                 ":(glob)game/[Ll]ibrary/**", ":(glob)game/[Tt]emp/**", "game/.godot", ":(glob)game/library/**")

VERSION_IGNORE = [
    "/original/*/raw/", "/original/*/extracted/*", "!/original/*/extracted/receipt.json",
    "!/original/*/extracted/README.md", "/original/*/captures/*/videos/", "/original/*/captures/*/archive/",
    "/art/gallery/web/dist/", "/levels/**/bin/", "/levels/**/obj/",
]
VERSION_SAMPLES = [
    ("original/baseline.json", False), ("original/1.2/raw/a.apk", True),
    ("original/1.2/extracted/manifest.json", True), ("original/1.2/extracted/assets/a.png", True),
    ("original/1.2/extracted/receipt.json", False), ("original/1.2/extracted/README.md", False),
    ("original/1.2/captures/iphone-13/manifest.json", False),
    ("original/1.2/captures/iphone-13/screenshots/a.png", False),
    ("original/1.2/captures/iphone-13/videos/a.mov", True),
    ("original/1.2/captures/iphone-13/archive/a.png", True),
    ("art/gallery/web/node_modules/a.js", True), ("levels/tools/solve/bin/a.dll", True),
    ("levels/tools/verify/obj/a", True),
]
NEVER_TRACKED += (":(glob)original/*/raw/**", ":(glob)original/*/extracted/**",
                  ":(exclude,glob)original/*/extracted/receipt.json",
                  ":(exclude,glob)original/*/extracted/README.md",
                  ":(glob)original/*/captures/*/videos/**", ":(glob)original/*/captures/*/archive/**",
                  ":(glob)levels/**/bin/**", ":(glob)levels/**/obj/**", "art/gallery/web/node_modules")


def ignore_rules(root):
    if original.legacy(root):
        return IGNORE
    return VERSION_IGNORE + [r for r in IGNORE if not r.lstrip("!").startswith(("/data/", "/gallery/"))]


REQUIRED = [
    "README.md", "AGENTS.md", "GLOSSARY.md", "GAP.md", "docs/README.md",
    "docs/replica/toolchain.md",
    "game", "tools/README.md",
]
# Entries allowed directly under each directory. None means children are free.
ALLOWED = {
    "": {"README.md", "AGENTS.md", "GLOSSARY.md", "GAP.md", "justfile", "docs", "data", "game", "prototypes",
         "tools", "artifacts", "gallery", "original", "art", "levels", "package.json", "pnpm-lock.yaml", "node_modules",
         "pyproject.toml", "uv.lock", "LICENSE"},
    "docs": {"README.md", "adr", "research", "replica", "product", "platform"},
    "original": {"README.md", "baseline.json", "annotations"},
    "art": {"README.md", "docs", "gallery", "studio", "pipeline"},
    "art/gallery": {"README.md", "web", "server", "tests"},
    "levels": {"README.md", "tools", "workbench", "docs", "baselines"},
    "levels/tools": {"solve", "verify", "evaluate", "design", "research", "atlas"},
    "data": {"README.md", "manifest.json", "raw", "extracted", "captures", "annotations", "local"},
    "data/extracted": {"README.md", "manifest.json", "receipt.json", "objects.jsonl", "references.tsv",
                       "assets", "levels", "symbols", "native", "project", "extra"},
    "data/extracted/assets": {"images", "atlases", "fonts", "audio", "animations", "particles", "models",
                              "materials", "shaders", "scenes", "prefabs", "scripts", "config", "localization"},
    "artifacts": {"README.md", "builds", "checks", "comparison", "levels", "art"},
}
TOOL_PURPOSES = ("original", "game", "survey", "extract", "reverse", "capture", "mechanics", "level", "build", "check",
                 "compare", "gallery", "art", "platform", "deploy", "shared")
PURPOSE = re.compile(rf"(?:{'|'.join(TOOL_PURPOSES)})(?:-{KEBAB})?")
TOOL_FILES = {"README.md", "registry.tsv", "tools.tsv", "package.json", "pnpm-lock.yaml"}
SKIP = {"__pycache__", "node_modules"}
# Generated or vendored trees inside tools/: virtualenvs, build outputs.
GENERATED = SKIP | {"obj", "bin", "build", "dist", "target", "site-packages"}
CAPTURE_DIRS = {"manifest.json", "screenshots", "videos", "clips", "receipts", "archive"}
SKILL_REFS = re.compile(r"\.agents/skills|\.codex/skills|\.claude/skills|gktlab-skills/skills")
TEXT = {".py", ".sh", ".js", ".mjs", ".cjs", ".ts", ".cs", ".md", ".json", ".toml", ".yaml", ".yml", ""}
SCRIPTS = {".py", ".sh", ".js", ".mjs", ".cjs", ".ts", ".cs", ".swift", ".gd", ".lua"}
# Project-authored places. Extracted and raw data keep the original package's formats.
AUTHORED = ("docs", "tools", "artifacts", "original/annotations", "data/annotations", "data/captures")


def generated(path, root):
    parts = path.relative_to(root).parts
    # The game build scripts are source, unlike generated engine build trees.
    if parts[:3] == ("tools", "game", "build"):
        parts = parts[3:]
    return any(p in GENERATED or p.startswith(".") for p in parts[:-1])


ENGINE_IGNORE = {
    "unity": ["[Ll]ibrary/", "[Tt]emp/", "[Oo]bj/", "[Ll]ogs/", "[Uu]ser[Ss]ettings/", "[Bb]uild/", "[Bb]uilds/",
              ".vs/", "*.csproj", "*.sln"],
    "cocos": ["library/", "temp/", "local/", "build/"],
    "godot": [".godot/", ".import/"],
    "web": ["dist/", "build/", ".vite/"],
}


def engine_rules(engine):
    outputs = ENGINE_IGNORE.get(engine, [])
    return [f"/game/{d}" for d in outputs] + [f"/prototypes/*/game/{d}" for d in outputs]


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


def git_issues(root):
    def git(*args):
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    if git("rev-parse").returncode:
        return []
    issues = []
    samples = IGNORE_SAMPLES if original.legacy(root) else [
        item for item in IGNORE_SAMPLES if not item[0].startswith("data/")
    ] + VERSION_SAMPLES
    if map_only(root):
        samples = [(path, ignored) for path, ignored in samples if path != "docs/replica/interaction-paths.tsv"]
        samples.append(("docs/replica/map/pages.tsv", False))
    for sample, ignored in samples:
        if (git("check-ignore", "-q", "--no-index", sample).returncode == 0) != ignored:
            issues.append(f"git: {sample} should be {'ignored' if ignored else 'tracked'}; run replica init")
    def sample(rule):
        path = re.sub(r"\[(\w)\w\]", r"\1", rule.lstrip("/")).replace("*", "a")
        return path + "x" if path.endswith("/") else path
    lacking = [r for r in engine_rules(detect(root))
               if git("check-ignore", "-q", "--no-index", sample(r)).returncode != 0]
    if lacking:
        issues.append(f"git: .gitignore lacks {detect(root)} rules {lacking[:4]}; run replica init")
    tracked = [p for p in git("ls-files", "-z", "--", *NEVER_TRACKED).stdout.split("\0") if p]
    # A project can opt in to versioning numbered level JSON for one explicit release.
    registered = set(exceptions(root))
    def tracked_level(path):
        match = re.fullmatch(r"(original/[^/]+/extracted/levels/)Level_[1-9][0-9]*\.json", path)
        return match and match[1] + "Level_*.json" in registered
    tracked = [path for path in tracked if not tracked_level(path)]
    if tracked:
        issues.append(f"git: {len(tracked)} tracked files that should stay out of Git, e.g. {tracked[0]}; "
                      "git rm --cached them")
    return issues


def map_only(root):
    base = root / "docs/replica"
    return (base / "map").is_dir() and not (base / "interaction-paths.tsv").exists()


def core_terms():
    """Bold terms of the shared glossary template, e.g. **原版（Original）** -> 原版."""
    text = GLOSSARY.read_text(encoding="utf-8", errors="replace")
    return re.findall(r"^\*\*([^*（(]+)", text, re.MULTILINE)


def registry(root):
    current = root / "tools/registry.tsv"
    previous = root / "tools/tools.tsv"
    return previous if previous.is_file() and not current.exists() else current


def tool_header(table):
    lines = table.read_text(encoding="utf-8-sig", errors="replace").splitlines() if table.is_file() else []
    return lines[0].split("\t") if lines else []


def registered_tools(table):
    if not table.is_file():
        return set()
    rows = csv.reader(table.read_text(encoding="utf-8-sig", errors="replace").splitlines(), delimiter="\t")
    next(rows, None)
    return {row[0].strip() for row in rows if row and row[0].strip()}


def versions(root, extracted_dir, captures_dir):
    """Extracted app_version and the builds seen in each device's capture manifest."""
    def load(path):
        try:
            return json.loads(path.read_text(encoding="utf-8-sig", errors="replace"))
        except (OSError, ValueError):
            return None
    receipt = load(extracted_dir / "receipt.json")
    extracted = receipt if isinstance(receipt, dict) and receipt.get("app_version") \
        else load(extracted_dir / "manifest.json")
    captures = {}
    for manifest in sorted(captures_dir.glob("*/manifest.json")):
        entries = load(manifest)
        if isinstance(entries, list):
            builds = {e.get("build") for e in entries if isinstance(e, dict) and e.get("build")}
            captures[manifest.parent.name] = sorted(builds)
    return {"extracted": extracted.get("app_version") if isinstance(extracted, dict) else None,
            "captures": captures}


def exceptions(root):
    """Backticked paths listed under the "## 例外" heading of docs/README.md."""
    doc = root / "docs/README.md"
    text = doc.read_text(encoding="utf-8", errors="replace") if doc.is_file() else ""
    text = re.sub(r"^```.*?^```[ \t]*$", "", text, flags=re.MULTILINE | re.DOTALL)
    section = re.search(r"^## 例外\s*$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    found = re.findall(r"^\s*[-*]\s+`([^`]+)`", section[1], re.MULTILINE) if section else []
    return [p.strip("/") for p in found]


def hollow(path):
    """A folder holding only generated leftovers, such as a stray __pycache__, counts as absent."""
    if not path.is_dir():
        return False
    return not any(f.is_file() and not any(part in GENERATED or part.startswith(".")
                                           for part in f.relative_to(path).parts[:-1])
                   for f in path.rglob("*"))


def children(path):
    if not path.is_dir():
        return []
    return sorted(p for p in path.iterdir()
                  if not p.name.startswith(".") and p.name not in SKIP and not hollow(p))


def collapse(issues, limit=5):
    """Fold more than `limit` issues of one kind under one folder into a single line."""
    groups = {}
    for issue in issues:
        m = re.match(r"(\w[\w-]*): (\S+) — (.*)", issue)
        key = (m[1], m[2].rsplit("/", 1)[0], m[3]) if m and "/" in m[2] else issue
        groups.setdefault(key, []).append(issue)
    out = []
    for key, items in groups.items():
        if isinstance(key, tuple) and len(items) > limit:
            sample = ", ".join(re.match(r"\S+ (\S+)", i)[1].rsplit("/", 1)[1] for i in items[:3])
            out.append(f"{key[0]}: {key[1]}/ — {len(items)} entries ({sample}, …); {key[2]}")
        else:
            out += items
    return out


def check(root):
    root = Path(root).resolve(strict=True)
    allowed_paths = exceptions(root)
    issues = []

    def rel(p):
        return p.relative_to(root).as_posix()

    def excepted(p):
        r = rel(p)
        return any(r == e or r.startswith(e + "/") for e in allowed_paths)

    def report(kind, p, hint):
        if not excepted(p):
            issues.append(f"{kind}: {rel(p)} — {hint}")

    legacy = original.legacy(root)
    base = root / ("data" if legacy else "original")
    version = None
    version_dirs = []
    if not legacy:
        try:
            version = original.baseline(root)
        except (OSError, ValueError) as exc:
            issues.append(f"version: original/baseline.json: {exc}")
        for folder in children(base):
            if folder.name in ALLOWED["original"]:
                continue
            if not folder.is_dir() or not re.fullmatch(r"[0-9]+(?:\.[0-9]+)*", folder.name):
                report("naming", folder, "expected a version without build number")
                continue
            version_dirs.append(folder)
        if version_dirs and not version:
            issues.append("version: set original/baseline.json before importing inputs")
        if version and any((v / "extracted").is_dir() for v in version_dirs) and not (base / version / "extracted").is_dir():
            issues.append(f"version: missing original/{version}/extracted")
    active = base / (version or "")
    extracted = active / "extracted"
    captures = active / "captures"
    table = registry(root)
    if table.name == "registry.tsv" and (root / "tools/tools.tsv").is_file():
        issues.append("tool: merge duplicate registries into tools/registry.tsv")
    for item in [*REQUIRED, rel(table), base.name if legacy else "original/README.md"]:
        if not (root / item).exists():
            issues.append(f"missing: {item}")
    if (root / "GAP.md").exists() and not (root / "GAP.md").is_file():
        issues.append("invalid: GAP.md must be a file")
    for name in ("gaps.md", "risks.md"):
        misplaced = root / "docs/replica" / name
        if misplaced.exists():
            issues.append(f"misplaced: {rel(misplaced)} — merge unresolved items into root GAP.md")

    allowed = ALLOWED.copy()
    if not legacy:
        allowed[""] = allowed[""] - {"data", "gallery"}
        allowed["original"] = ALLOWED["original"] | {v.name for v in version_dirs}
        for v in version_dirs:
            allowed[rel(v)] = {"raw", "extracted", "captures"}
            folder = v / "extracted"
            allowed[rel(folder)] = (ALLOWED["data/extracted"] - {"native"}) | {"platform", "catalog.json"}
            allowed[rel(folder / "assets")] = ALLOWED["data/extracted/assets"] | {
                "effects", "meshes", "prefabs-scenes", "settings", "textures"}
    for parent, names in allowed.items():
        for child in children(root / parent):
            if child.name not in names:
                report("unregistered", child, f"not in the contract for {parent or 'root'}/; register under 例外")

    for child in children(root / "tools"):
        if child.is_file() and child.name not in TOOL_FILES:
            report("unregistered", child, "scripts live in tools/<purpose>/, not tools/")
        elif child.is_dir() and not PURPOSE.fullmatch(child.name):
            report("naming", child, f"tools/<purpose> starts with one of {list(TOOL_PURPOSES)}")

    capture_roots = [captures] if legacy else [v / "captures" for v in version_dirs]
    for device in (d for folder in capture_roots for d in children(folder)):
        if device.name == "README.md":
            continue
        form = DEVICE_FORMS.get(device.name.split("-")[0])
        if (not device.is_dir() or not NAME.fullmatch(device.name) or SERIAL.fullmatch(device.name)
                or (form and not form.fullmatch(device.name))):
            report("naming", device, "<device> is a model name, emu-<os>-<version> or devtools-<target>")
            continue
        if not form and re.match(r"(android|ios|harmony)-", device.name):
            report("naming", device, "emulators are emu-<os>-<version>; real devices use the model name")
        elif not form and re.search(r"[a-z]\d", device.name):
            report("naming", device, "separate model words from numbers, e.g. iphone-13")
        for child in children(device):
            if child.name not in CAPTURE_DIRS:
                report("unregistered", child, f"capture device folders hold {sorted(CAPTURE_DIRS)}")
            elif child.is_dir():
                for sub in children(child):
                    if sub.is_dir() and not BATCH.fullmatch(sub.name):
                        report("naming", sub, "batch folders are YYYY-MM-DD-<topic>")

    for sub, pattern, hint in (
        ("builds", VARIANT, "<variant> is <product>-<target>[-<skin>]"),
        ("checks", BATCH, "<batch> is YYYY-MM-DD-<topic>"),
        ("comparison", BATCH, "<batch> is YYYY-MM-DD-<topic>"),
        ("art", NAME, "<skin> is kebab-case"),
    ):
        for child in children(root / "artifacts" / sub):
            if child.is_dir() and not pattern.fullmatch(child.name):
                report("naming", child, hint)
            elif sub == "builds" and child.name.endswith("-original"):
                report("naming", child, "the original look is skin default, which is left out of the name")

    for child in children(root / "prototypes"):
        if child.is_dir() and not NAME.fullmatch(child.name):
            report("naming", child, "<name> is kebab-case")
        elif child.is_dir() and not (child / "README.md").is_file():
            report("missing", child / "README.md", "say purpose, how to run, result and status")

    tool_dirs = ("tools", "levels/tools", "levels/workbench", "art/gallery/server", "art/gallery/tests")
    scripts = [p for place in tool_dirs for p in (root / place).rglob("*")]
    scanned = [root / "justfile", *scripts]
    for path in scanned:
        if generated(path, root) or not path.is_file() or path.suffix not in TEXT or path.suffix == ".md":
            continue
        if path.stat().st_size > 1_000_000:
            continue
        if SKILL_REFS.search(path.read_text(encoding="utf-8", errors="ignore")):
            report("skill-ref", path, "projects must not reference skill folders; copy the script into tools/")

    header = tool_header(table)
    lacking = [c for c in TOOL_COLUMNS if table.is_file() and c not in header]
    if lacking:
        issues.append(f"tool: {rel(table)} lacks columns {lacking}")
    registered = registered_tools(table)
    for path in sorted(scripts):
        if generated(path, root) or not path.is_file() or path.suffix not in SCRIPTS:
            continue
        r = rel(path).removeprefix("tools/") if rel(path).startswith("tools/") else "../" + rel(path)
        if r not in registered and not any(r.startswith(e.rstrip("/") + "/") for e in registered):
            report("tool", path, f"register it in {rel(table)} (a folder entry like level/ covers its files)")
    for entry in sorted(registered):
        if not any((root / "tools" / entry).resolve().is_relative_to(root / place) for place in tool_dirs):
            issues.append(f"tool: outside registered tool directories: {entry}")
        elif not (root / "tools" / entry).exists():
            issues.append(f"tool: {rel(table)} lists {entry}, which does not exist")

    for place in (*AUTHORED, *(rel(v / "captures") for v in version_dirs)):
        for path in sorted((root / place).rglob("*.csv")):
            if not generated(path, root):
                report("format", path, "tables are TSV, not CSV")

    glossary = root / "GLOSSARY.md"
    if glossary.is_file():
        text = glossary.read_text(encoding="utf-8", errors="replace")
        terms = core_terms()
        if map_only(root):
            terms = ["界面地图" if t == "路径表" else t for t in terms]
        lost = [t for t in terms if not re.search(rf"\*\*{re.escape(t)}[（(*]", text)]
        if lost:
            issues.append(f"glossary: GLOSSARY.md lacks shared terms {lost}; copy them from the template")

    found = versions(root, extracted, captures)
    if extracted.is_dir() and not found["extracted"]:
        issues.append(f"version: {rel(extracted)}/receipt.json needs a top-level app_version")
    if version and found["extracted"] and str(found["extracted"]).split(" ")[0] != version:
        issues.append(f"version: extracted app_version must match {version}")

    table = root / "docs/replica/interaction-paths.tsv"
    if not table.is_file() and not map_only(root):
        issues.append("missing: docs/replica/interaction-paths.tsv or docs/replica/map/")
    if table.is_file():
        issues += [f"paths: {i}" for i in paths.inspect(table.read_text(encoding="utf-8", errors="replace"))["issues"]]
    if (root / "docs/replica/variants.tsv").is_file():
        import variants
        issues += [f"variants: {i}" for i in variants.check(root)["issues"]]
    if (root / "docs/replica/map").is_dir():
        import check_map
        result = check_map.report(root / "docs/replica/map")
        issues += [f"map: {i}" for i in result["issues"]]
        if map_only(root) and not result["counts"]["pages"]:
            issues.append("map: no pages registered")
    issues += git_issues(root)
    return {"root": str(root), "exceptions": allowed_paths, "versions": found, "issues": collapse(issues)}
