"""Check a Replica project against the directory contract in references/layout.md. Read-only."""

import csv
import json
import re
import subprocess
from pathlib import Path

import paths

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

REQUIRED = [
    "README.md", "AGENTS.md", "GLOSSARY.md", "GAP.md", "docs/README.md",
    "docs/replica/interaction-paths.tsv", "docs/replica/toolchain.md",
    "data", "game", "tools/README.md", "tools/tools.tsv",
]
# Entries allowed directly under each directory. None means children are free.
ALLOWED = {
    "": {"README.md", "AGENTS.md", "GLOSSARY.md", "GAP.md", "justfile", "docs", "data", "game", "prototypes",
         "tools", "artifacts", "gallery", "package.json", "pnpm-lock.yaml", "node_modules",
         "pyproject.toml", "uv.lock", "LICENSE"},
    "docs": {"README.md", "adr", "research", "replica", "product", "platform"},
    "data": {"README.md", "manifest.json", "raw", "extracted", "captures", "annotations", "local"},
    "data/extracted": {"README.md", "manifest.json", "receipt.json", "objects.jsonl", "references.tsv",
                       "assets", "levels", "symbols", "native", "project", "extra"},
    "data/extracted/assets": {"images", "atlases", "fonts", "audio", "animations", "particles", "models",
                              "materials", "shaders", "scenes", "prefabs", "scripts", "config", "localization"},
    "artifacts": {"README.md", "builds", "checks", "comparison", "levels", "art"},
}
TOOL_PURPOSES = ("survey", "extract", "reverse", "capture", "mechanics", "level", "build", "check",
                 "compare", "gallery", "art", "platform", "deploy", "shared")
PURPOSE = re.compile(rf"(?:{'|'.join(TOOL_PURPOSES)})(?:-{KEBAB})?")
TOOL_FILES = {"README.md", "tools.tsv", "package.json", "pnpm-lock.yaml"}
SKIP = {"__pycache__", "node_modules"}
# Generated or vendored trees inside tools/: virtualenvs, build outputs.
GENERATED = SKIP | {"obj", "bin", "build", "dist", "target", "site-packages"}
CAPTURE_DIRS = {"manifest.json", "screenshots", "videos", "clips", "receipts"}
SKILL_REFS = re.compile(r"\.agents/skills|\.codex/skills|\.claude/skills|gktlab-skills/skills")
TEXT = {".py", ".sh", ".js", ".mjs", ".cjs", ".ts", ".cs", ".md", ".json", ".toml", ".yaml", ".yml", ""}
SCRIPTS = {".py", ".sh", ".js", ".mjs", ".cjs", ".ts", ".cs", ".swift", ".gd", ".lua"}
# Project-authored places. Extracted and raw data keep the original package's formats.
AUTHORED = ("docs", "tools", "artifacts", "data/annotations", "data/captures")


def generated(path, root):
    parts = path.relative_to(root).parts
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
    for sample, ignored in IGNORE_SAMPLES:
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
    if tracked:
        issues.append(f"git: {len(tracked)} tracked files that should stay out of Git, e.g. {tracked[0]}; "
                      "git rm --cached them")
    return issues


def core_terms():
    """Bold terms of the shared glossary template, e.g. **原版（Original）** -> 原版."""
    text = GLOSSARY.read_text(encoding="utf-8", errors="replace")
    return re.findall(r"^\*\*([^*（(]+)", text, re.MULTILINE)


def tool_header(root):
    table = root / "tools/tools.tsv"
    lines = table.read_text(encoding="utf-8-sig", errors="replace").splitlines() if table.is_file() else []
    return lines[0].split("\t") if lines else []


def registered_tools(root):
    table = root / "tools/tools.tsv"
    if not table.is_file():
        return set()
    rows = csv.reader(table.read_text(encoding="utf-8-sig", errors="replace").splitlines(), delimiter="\t")
    next(rows, None)
    return {row[0].strip() for row in rows if row and row[0].strip()}


def versions(root):
    """Extracted app_version and the builds seen in each device's capture manifest."""
    def load(path):
        try:
            return json.loads(path.read_text(encoding="utf-8-sig", errors="replace"))
        except (OSError, ValueError):
            return None
    receipt = load(root / "data/extracted/receipt.json")
    extracted = receipt if isinstance(receipt, dict) and receipt.get("app_version") \
        else load(root / "data/extracted/manifest.json")
    captures = {}
    for manifest in sorted((root / "data/captures").glob("*/manifest.json")):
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

    for item in REQUIRED:
        if not (root / item).exists():
            issues.append(f"missing: {item}")
    if (root / "GAP.md").exists() and not (root / "GAP.md").is_file():
        issues.append("invalid: GAP.md must be a file")
    for name in ("gaps.md", "risks.md"):
        misplaced = root / "docs/replica" / name
        if misplaced.exists():
            issues.append(f"misplaced: {rel(misplaced)} — merge unresolved items into root GAP.md")

    for parent, names in ALLOWED.items():
        for child in children(root / parent):
            if child.name not in names:
                report("unregistered", child, f"not in the contract for {parent or 'root'}/; register under 例外")

    for child in children(root / "tools"):
        if child.is_file() and child.name not in TOOL_FILES:
            report("unregistered", child, "scripts live in tools/<purpose>/, not tools/")
        elif child.is_dir() and not PURPOSE.fullmatch(child.name):
            report("naming", child, f"tools/<purpose> starts with one of {list(TOOL_PURPOSES)}")

    captures = root / "data/captures"
    for device in children(captures):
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

    scanned = [root / "justfile", *(root / "tools").rglob("*")]
    for path in scanned:
        if generated(path, root) or not path.is_file() or path.suffix not in TEXT or path.suffix == ".md":
            continue
        if path.stat().st_size > 1_000_000:
            continue
        if SKILL_REFS.search(path.read_text(encoding="utf-8", errors="ignore")):
            report("skill-ref", path, "projects must not reference skill folders; copy the script into tools/")

    lacking = [c for c in TOOL_COLUMNS if (root / "tools/tools.tsv").is_file() and c not in tool_header(root)]
    if lacking:
        issues.append(f"tool: tools/tools.tsv lacks columns {lacking}")
    registered = registered_tools(root)
    for path in sorted((root / "tools").rglob("*")):
        if generated(path, root) or not path.is_file() or path.suffix not in SCRIPTS:
            continue
        r = path.relative_to(root / "tools").as_posix()
        if r not in registered and not any(r.startswith(e.rstrip("/") + "/") for e in registered):
            report("tool", path, "register it in tools/tools.tsv (a folder entry like level/ covers its files)")
    for entry in sorted(registered):
        if not (root / "tools" / entry).exists():
            issues.append(f"tool: tools/tools.tsv lists {entry}, which does not exist")

    for place in AUTHORED:
        for path in sorted((root / place).rglob("*.csv")):
            if not generated(path, root):
                report("format", path, "tables are TSV, not CSV")

    glossary = root / "GLOSSARY.md"
    if glossary.is_file():
        text = glossary.read_text(encoding="utf-8", errors="replace")
        lost = [t for t in core_terms() if not re.search(rf"\*\*{re.escape(t)}[（(*]", text)]
        if lost:
            issues.append(f"glossary: GLOSSARY.md lacks shared terms {lost}; copy them from the template")

    found = versions(root)
    if (root / "data/extracted").is_dir() and not found["extracted"]:
        issues.append("version: data/extracted/receipt.json needs a top-level app_version")

    table = root / "docs/replica/interaction-paths.tsv"
    if table.is_file():
        issues += [f"paths: {i}" for i in paths.inspect(table.read_text(encoding="utf-8", errors="replace"))["issues"]]
    issues += git_issues(root)
    return {"root": str(root), "exceptions": allowed_paths, "versions": found, "issues": collapse(issues)}
