#!/usr/bin/env bash
# 把 art-studio-cli 安装为命令：~/.local/bin/art-studio-cli 链接到本仓库。
# 项目的 justfile 只调用命令名，不依赖技能目录。技能被删除或移动后，重新运行本脚本即可。
#
# 用法：
#   scripts/install-cli.sh            安装或更新
#   scripts/install-cli.sh --dry-run  只打印

set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$REPO/skills/art-studio/scripts/art-studio-cli"
BIN="${ART_STUDIO_BIN_DIR:-$HOME/.local/bin}"
LINK="$BIN/art-studio-cli"
DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1

[ -x "$SRC" ] || { echo "找不到可执行文件: $SRC" >&2; exit 1; }
case ":$PATH:" in *":$BIN:"*) ;; *) echo "注意: $BIN 不在 PATH 中" >&2 ;; esac

if [ -e "$LINK" ] && [ ! -L "$LINK" ]; then
  echo "跳过: $LINK 已存在且不是软链接" >&2
  exit 1
fi
if [ "$(readlink "$LINK" 2>/dev/null || true)" = "$SRC" ]; then
  echo "已正确: $LINK"
  exit 0
fi
if [ "$DRY" = 1 ]; then
  echo "[dry-run] ln -sfn $SRC $LINK"
else
  mkdir -p "$BIN"
  ln -sfn "$SRC" "$LINK"
  echo "安装: $LINK -> $SRC"
fi
