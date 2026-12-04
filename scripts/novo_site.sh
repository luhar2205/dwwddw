#!/usr/bin/env bash
# Cria a pasta de um site novo com o motor da skill (js/ + vendor/) e um esqueleto.
#   bash novo_site.sh ~/sites/meu-site
set -euo pipefail
AQUI="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:?uso: novo_site.sh PASTA}"
mkdir -p "$DEST"/{media,fonts}
cp -r "$AQUI/assets/js" "$DEST/js"
cp -r "$AQUI/assets/vendor" "$DEST/vendor"
[ -f "$DEST/index.html" ] || cp "$AQUI/exemplos/bolota/index.html" "$DEST/index.html"
[ -f "$DEST/estilo.css" ] || cp "$AQUI/exemplos/bolota/estilo.css" "$DEST/estilo.css"
[ -f "$DEST/app.js" ] || cp "$AQUI/exemplos/bolota/app.js" "$DEST/app.js"
[ -f "$DEST/conteudo.js" ] || cp "$AQUI/exemplos/bolota/conteudo.js" "$DEST/conteudo.js"
echo "pronto -> $DEST  (troque textos em conteudo.js/index.html, mídia em media/, fontes com fontes.py)"
echo "ver:  cd $DEST && python3 -m http.server 8080"
