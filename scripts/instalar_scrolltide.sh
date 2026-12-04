#!/usr/bin/env bash
# Instala as skills do Scrolltide (MIT; a biblioteca do ai-studio é © Scrolltide: use em sites seus
# e de clientes, não redistribua como template). Clona do GitHub, não vem dentro desta skill.
#   bash instalar_scrolltide.sh            -> ~/.claude/skills
#   bash instalar_scrolltide.sh ./.claude/skills   (só neste projeto)
set -euo pipefail
DEST="${1:-$HOME/.claude/skills}"
TMP="$(mktemp -d)"
mkdir -p "$DEST"
for r in ai-studio-skill components-skill sections-skill shaders-skill ui-skill; do
  echo "== $r"
  git clone -q --depth 1 "https://github.com/scrolltide/$r" "$TMP/$r"
  for s in "$TMP/$r"/skills/*/; do
    n="$(basename "$s")"
    rm -rf "$DEST/$n"; cp -r "$s" "$DEST/$n"
    echo "   instalada: $n"
  done
done
rm -rf "$TMP"
echo "pronto -> $DEST"
