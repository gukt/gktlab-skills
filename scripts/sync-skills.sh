#!/usr/bin/env bash
# 把本仓库 skills/ 下的每个技能（含 SKILL.md 的目录）软链接到 ~/.agents/skills，
# Codex、Cursor 等工具从这里读取技能。
#
# 同时做两件清理：
#   1. 删除 ~/.agents/skills 里指向本仓库、但目标已不存在或名称已不是当前技能名的链接。
#   2. 删除旧位置 ~/.codex/skills 里指向本仓库的链接，避免同一技能被读到两次。
#
# 用法：
#   scripts/sync-skills.sh            同步
#   scripts/sync-skills.sh --dry-run  只打印要做什么，不改动
#
# 目标目录默认 ~/.agents/skills，可用环境变量 AGENT_SKILLS_DIR 改。
# 技能目录里有 .claude-only 标记文件时，只链接到 ~/.claude/skills
# （可用 CLAUDE_SKILLS_DIR 改），并从 ~/.agents/skills 移除，Codex 读不到。
# 只动指向本仓库的链接。名字被其他文件或其他位置的链接占用时，跳过并提示。

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$REPO/skills"
DEST="${AGENT_SKILLS_DIR:-$HOME/.agents/skills}"
CLAUDE_DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
LEGACY_DIRS=("$HOME/.codex/skills")
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1

run() {
  if [ "$DRY" = 1 ]; then echo "[dry-run] $*"; else "$@"; fi
}

mkdir -p "$DEST"
added=0; removed=0; kept=0; skipped=0; migrated=0

# 1. 为每个技能建链接
while IFS= read -r skill_md; do
  dir="$(dirname "$skill_md")"
  # 链接沿用技能声明名，仓库目录可以使用短名。
  name="$(awk 'NR == 1 && $0 != "---" { exit } NR > 1 && /^---$/ { exit } /^name:/ { print $2; exit }' "$skill_md")"
  if [[ ! "$name" =~ ^[a-z0-9][a-z0-9-]*$ ]]; then
    echo "无效的技能名称: $skill_md" >&2
    exit 1
  fi
  target_dir="$DEST"
  other_dir=""
  if [ -e "$dir/.claude-only" ]; then
    target_dir="$CLAUDE_DEST"; other_dir="$DEST"
    run mkdir -p "$target_dir"
    # 只带 Claude 标记的技能不应出现在 Codex 读取的目录
    if [ -L "$other_dir/$name" ] && [[ "$(readlink "$other_dir/$name")" == "$SRC"/* ]]; then
      run rm "$other_dir/$name"; echo "移出共享目录: $name"; migrated=$((migrated + 1))
    fi
  fi
  link="$target_dir/$name"
  if [ -L "$link" ]; then
    current="$(readlink "$link")"
    if [ "$current" = "$dir" ]; then
      kept=$((kept + 1))
    elif [ ! -e "$link" ] && [[ "$current" == "$SRC"/* ]]; then
      run ln -sfn "$dir" "$link"; echo "更新: $name -> $dir"; added=$((added + 1))
    else
      echo "跳过: $name 已指向别处 ($current)"; skipped=$((skipped + 1))
    fi
  elif [ -e "$link" ]; then
    echo "跳过: $link 已存在且不是软链接"; skipped=$((skipped + 1))
  else
    run ln -s "$dir" "$link"; echo "新增: $name -> $dir"; added=$((added + 1))
  fi
done < <(find "$SRC" -name SKILL.md -not -path '*/node_modules/*' | sort)

# 2. 清掉目标目录里指向本仓库、但已失效或名称已不是当前技能名的链接
for link in "$DEST"/* "$CLAUDE_DEST"/*; do
  [ -L "$link" ] || continue
  target="$(readlink "$link")"
  [[ "$target" == "$SRC"/* ]] || continue
  if [ ! -e "$link" ]; then
    run rm "$link"; echo "删除失效链接: $(basename "$link")"; removed=$((removed + 1))
    continue
  fi
  skill_md="$target/SKILL.md"
  [ -f "$skill_md" ] || continue
  name="$(awk 'NR == 1 && $0 != "---" { exit } NR > 1 && /^---$/ { exit } /^name:/ { print $2; exit }' "$skill_md")"
  if [ "$(basename "$link")" != "$name" ]; then
    run rm "$link"; echo "删除旧名称链接: $(basename "$link")"; removed=$((removed + 1))
  fi
done

# 3. 清掉旧位置里指向本仓库的链接
for legacy in "${LEGACY_DIRS[@]}"; do
  [ -d "$legacy" ] || continue
  [ "$legacy" = "$DEST" ] && continue
  for link in "$legacy"/*; do
    [ -L "$link" ] || continue
    target="$(readlink "$link")"
    if [[ "$target" == "$SRC"/* ]]; then
      run rm "$link"; echo "移出旧位置: $link"; migrated=$((migrated + 1))
    fi
  done
done

# 4. 技能组的命令行入口，链接到 PATH 上的目录
BIN="${AGENT_BIN_DIR:-$HOME/.local/bin}"
COMMANDS=("replica:$SRC/replica/scripts/replica.py")
for entry in "${COMMANDS[@]}"; do
  cmd="${entry%%:*}"; script="${entry#*:}"; link="$BIN/$cmd"
  real_src="$(cd "$SRC" && pwd -P)"
  target="$(readlink -f "$link" 2>/dev/null || true)"
  if [ -L "$link" ] && [ "$(readlink "$link")" = "$script" ]; then
    kept=$((kept + 1))
  elif { [ -e "$link" ] || [ -L "$link" ]; } && [[ "$target" != "$real_src"/* ]] && [[ "$(readlink "$link" 2>/dev/null)" != "$SRC"/* ]]; then
    echo "跳过: $link 已存在且不指向本仓库"; skipped=$((skipped + 1))
  else
    run mkdir -p "$BIN"; run ln -sfn "$script" "$link"; echo "命令: $cmd -> $script"; added=$((added + 1))
  fi
done

echo "完成：新增或更新 ${added}，删除失效或旧名称 ${removed}，移出旧位置 ${migrated}，已正确 ${kept}，跳过 ${skipped}"
