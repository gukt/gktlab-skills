"""Check a Replica project against the directory contract in references/layout.md. Read-only."""

import csv
import json
import re
from pathlib import Path

GLOSSARY = Path(__file__).resolve().parents[1] / "main/templates/glossary.md"

KEBAB = r"[a-z0-9]+(?:-[a-z0-9]+)*"
PRODUCTS = "baseline|iaa|premium|iap"
PORTALS = "itch|crazygames|poki|gamedistribution|xiaohongshu"
TARGETS = f"web-(?:{PORTALS})|web|wechat|douyin|taptap|android|ios|steam"
VARIANT = re.compile(rf"(?:{PRODUCTS})-(?:{TARGETS})(?:-{KEBAB})?")
BATCH = re.compile(rf"\d{{4}}-\d{{2}}-\d{{2}}-{KEBAB}")
NAME = re.compile(KEBAB)
SERIAL = re.compile(r"emulator-\d+|unknown|device\d*")

REQUIRED = [
    "README.md", "AGENTS.md", "GLOSSARY.md", "docs/README.md",
    "docs/replica/interaction-paths.tsv", "docs/replica/toolchain.md",
    "data", "game", "tools/README.md", "tools/tools.tsv",
]
# Entries allowed directly under each directory. None means children are free.
ALLOWED = {
    "": {"README.md", "AGENTS.md", "GLOSSARY.md", "justfile", "docs", "data", "game", "prototypes",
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
                 "compare", "gallery", "art", "platform", "deploy")
PURPOSE = re.compile(rf"(?:{'|'.join(TOOL_PURPOSES)})(?:-{KEBAB})?")
TOOL_FILES = {"README.md", "tools.tsv", "package.json", "pnpm-lock.yaml"}
SKIP = {"__pycache__", "node_modules"}
CAPTURE_DIRS = {"manifest.json", "screenshots", "videos", "clips", "receipts"}
SKILL_REFS = re.compile(r"\.agents/skills|\.codex/skills|\.claude/skills|gktlab-skills/skills")
TEXT = {".py", ".sh", ".js", ".mjs", ".cjs", ".ts", ".cs", ".md", ".json", ".toml", ".yaml", ".yml", ""}
SCRIPTS = {".py", ".sh", ".js", ".mjs", ".cjs", ".ts", ".cs", ".swift", ".gd", ".lua"}
# Project-authored places. Extracted and raw data keep the original package's formats.
AUTHORED = ("docs", "tools", "artifacts", "data/annotations", "data/captures")


def core_terms():
    """Bold terms of the shared glossary template, e.g. **原版（Original）** -> 原版."""
    text = GLOSSARY.read_text(encoding="utf-8")
    return re.findall(r"^\*\*([^*（(]+)", text, re.MULTILINE)


def registered_tools(root):
    table = root / "tools/tools.tsv"
    if not table.is_file():
        return set()
    rows = csv.reader(table.read_text(encoding="utf-8").splitlines(), delimiter="\t")
    next(rows, None)
    return {row[0].strip() for row in rows if row and row[0].strip()}


def versions(root):
    """Extracted app_version and the builds seen in each device's capture manifest."""
    def load(path):
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
    extracted = load(root / "data/extracted/manifest.json")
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
    text = doc.read_text(encoding="utf-8") if doc.is_file() else ""
    section = re.search(r"^## 例外\s*$(.*?)(?=^## |\Z)", text, re.MULTILINE | re.DOTALL)
    found = re.findall(r"^\s*[-*]\s+`([^`]+)`", section[1], re.MULTILINE) if section else []
    return [p.strip("/") for p in found]


def children(path):
    if not path.is_dir():
        return []
    return sorted(p for p in path.iterdir() if not p.name.startswith(".") and p.name not in SKIP)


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
    if (root / "GAP.md").exists():
        report("misplaced", root / "GAP.md", "move to docs/replica/gaps.md")

    for parent, names in ALLOWED.items():
        for child in children(root / parent):
            if child.name not in names and not (parent == "" and child.name == "GAP.md"):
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
        if not device.is_dir() or not NAME.fullmatch(device.name) or SERIAL.fullmatch(device.name):
            report("naming", device, "<device> is a model name, emu-<os>-<version> or devtools-<target>")
            continue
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

    for child in children(root / "prototypes"):
        if child.is_dir() and not NAME.fullmatch(child.name):
            report("naming", child, "<name> is kebab-case")

    scanned = [root / "justfile", *(root / "tools").rglob("*")]
    for path in scanned:
        if "node_modules" in path.parts or not path.is_file() or path.suffix not in TEXT:
            continue
        if path.stat().st_size > 1_000_000:
            continue
        if SKILL_REFS.search(path.read_text(encoding="utf-8", errors="ignore")):
            report("skill-ref", path, "projects must not reference skill folders; copy the script into tools/")

    registered = registered_tools(root)
    for path in sorted((root / "tools").rglob("*")):
        if SKIP & set(path.parts) or not path.is_file() or path.suffix not in SCRIPTS:
            continue
        r = path.relative_to(root / "tools").as_posix()
        if r not in registered and not any(r.startswith(e.rstrip("/") + "/") for e in registered):
            report("tool", path, "register it in tools/tools.tsv (a folder entry like level/ covers its files)")
    for entry in sorted(registered):
        if not (root / "tools" / entry).exists():
            issues.append(f"tool: tools/tools.tsv lists {entry}, which does not exist")

    for place in AUTHORED:
        for path in sorted((root / place).rglob("*.csv")):
            if not SKIP & set(path.parts):
                report("format", path, "tables are TSV, not CSV")

    glossary = root / "GLOSSARY.md"
    if glossary.is_file():
        text = glossary.read_text(encoding="utf-8")
        lost = [t for t in core_terms() if t not in text]
        if lost:
            issues.append(f"glossary: GLOSSARY.md lacks shared terms {lost}; copy them from the template")

    found = versions(root)
    if (root / "data/extracted").is_dir() and not found["extracted"]:
        issues.append("version: data/extracted/manifest.json needs a top-level app_version")

    return {"root": str(root), "exceptions": allowed_paths, "versions": found, "issues": issues}
