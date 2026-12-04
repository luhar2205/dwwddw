#!/usr/bin/env bash
# Cria a pasta de um site novo com o MOTOR (peças em js/) e um esqueleto VAZIO.
# Não copia o visual de nenhum site anterior: a forma vem da ficha de direção.
#   bash novo_site.sh ~/sites/meu-site
set -euo pipefail
AQUI="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:?uso: novo_site.sh PASTA}"
mkdir -p "$DEST"/{media,fonts}
cp -r "$AQUI/assets/js" "$DEST/js"
cp -r "$AQUI/assets/vendor" "$DEST/vendor"
[ -f "$DEST/index.html" ] || cp "$AQUI/templates/esqueleto.html" "$DEST/index.html"
[ -f "$DEST/estilo.css" ] || cp "$AQUI/templates/base.css" "$DEST/estilo.css"
[ -f "$DEST/app.js" ] || printf "import { iniciar } from './js/motor.js';\nimport { revelar } from './js/revela.js';\n\niniciar();\nrevelar();\n" > "$DEST/app.js"
echo "pronto -> $DEST"
echo "próximo: ficha de direção (references/direcao.md), fontes (fontes.py), mídia (midia.py)"
