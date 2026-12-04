---
name: site-cinematico
description: Cria sites cinematográficos de custo zero no estilo das referências premiadas (MotionSites, 60fps, Scrolltide): filme 3D que avança com a rolagem, títulos que sobem por máscara, carrossel em anel 3D com mola, cursor próprio, revelação por mancha de tinta, cartões que empilham, sons de interface opcionais. A mídia vem da skill video-3d-codigo (Blender/motor 2D), as fontes do Fontshare/Google (self-hosted) e o resultado é checado com capturas em pontos da rolagem no desktop e no celular. Use quando pedirem site, landing page, portfólio, página de produto, "site com vibe 3D", scrollytelling ou "site tipo awwwards".
---

# Site cinematográfico (custo zero)

Esta skill junta três coisas:
1. **Mídia própria** — personagens e cenas 3D renderizados pela skill `video-3d-codigo` (Blender, grátis)
   ou animações do motor 2D dela. Nada de banco de imagem, nada de crédito de IA.
2. **Motor de rolagem próprio** (`assets/js/`, ES modules, sem build): um laço só, Lenis, palcos fixos,
   filme por quadros, mola, texto em máscara, anel 3D, cursor, tinta, som.
3. **As skills do Scrolltide** (MIT), instaladas à parte com `scripts/instalar_scrolltide.sh`, para
   estilo da casa, padrões extras (camadas, caminhos que se desenham, shaders, seções) e o `scrollshot.mjs`.

## Fluxo

1. **Referência → momento.** Antes de código, escreva em uma frase o *momento de rolagem* do site
   ("a Bolota dorme, as mensagens chegam, ela pula"). Um site, um momento principal. Veja
   `references/referencias.md` para onde buscar referência e como traduzir em batidas.
2. **Batidas.** Liste o momento como janelas de progresso `[início, fim]` de 0 a 1 e o que acontece em
   cada (filme anda, filme segura + texto, troca de cor). Holds são onde o texto mora.
3. **Mídia.** Gere com a skill de vídeo (render 3D ou motor 2D) e prepare:
   ```bash
   python3 scripts/midia.py filme QUADROS/ SITE/media/filme --d 1600 --m 720   # sequência webp d/m
   python3 scripts/midia.py loop video.mp4 SITE/media/hero                     # loop sem costura + pôster
   python3 scripts/midia.py imagem a.png b.png SITE/media/itens --aparar
   python3 scripts/midia.py som pop tick whoosh SITE/media/sons                # sons CC0 da skill de vídeo
   ```
   **Renderize no formato da tela:** 16:9 para o filme do desktop e 9:16 para o celular. Render só
   retrato? Mostre-o como janela de propósito no desktop (o piloto faz isso). `--largo 16:9` estende as
   laterais borradas, mas só fica bom se o personagem não encosta na borda.
4. **Fontes.** `python3 scripts/fontes.py listar --busca display` e
   `python3 scripts/fontes.py baixar SITE clash-display@600 satoshi@400,500 google:Instrument+Serif@400i`.
   Display grande e apertado (-0.03em), uma palavra em serifa itálica por título, mono pequeno para rótulos.
5. **Montar.** `bash scripts/novo_site.sh PASTA` copia o motor e o piloto como esqueleto. Textos em
   `conteudo.js`; cada seção do piloto é um padrão (ver `references/tecnicas.md`).
6. **Checar.** `node ~/.claude/skills/scrolltide-ai-studio/scripts/scrollshot.mjs PASTA shots --stops 0,10,20,...`
   e OLHE cada captura (desktop e celular). Siga `checks.md` do scrolltide: nada travado, texto legível,
   holds pegos, passagem de seção sem emenda. Corrija e rode de novo.
7. **Publicar.** `references/publicar.md` (GitHub Pages, Netlify, Cloudflare Pages: todos grátis).

## Estilo da casa (resumo)

- Chão de papel e tinta, nunca `#fff`/`#000` puros — **exceto** quando o chão precisa bater com o fundo
  do render (aí a cor do render manda; meça o pixel).
- Um acento só. Pílulas a 999px, cartões a 28px. Curva de saída `cubic-bezier(.16,1,.3,1)`.
- Uma coisa se mexendo por vez na tela. Títulos entram por **máscara** (sobem de trás de uma linha), não por fade.
- `prefers-reduced-motion` e `(hover: none)` sempre respeitados (o motor já faz). Som desligado por padrão.
- Mídia baixada e servida do próprio site; nunca link direto para CDN de terceiros.

## O que NÃO fazer

- Não recriar sites de terceiros (motor compilado, marcas, personagens, layout exato). Prompts de
  "recriação exata" servem como **referência de técnica**; reescreva com marca, mídia e texto próprios.
- Não usar `<video>` com `currentTime` para filme de rolagem — sempre sequência de quadros.
- Não dizer que checou visualmente sem ter aberto as capturas.

## Arquivos

- `assets/js/motor.js` laço, Lenis, `conduzir` (palco fixo), `atravessar`, `range`/`janela`, `mola`, `persegue`
- `assets/js/filme.js` quadros grosso→fino, `remap` com holds, `desenhar` cover/contain com foco
- `assets/js/texto.js` `mascarar` / `mascaraEm`, `caber` (linha de borda a borda), `acender` (letra a letra)
- `assets/js/anel.js` anel 3D com mola + `abrirDeCartao` (FLIP)
- `assets/js/cursor.js`, `tinta.js`, `som.js`, `revela.js`
- `exemplos/bolota/` piloto completo (filme 3D, manifesto, anel de materiais, cartões, logo, rodapé com tinta)
- `references/tecnicas.md` receitas · `references/referencias.md` onde buscar · `references/publicar.md`
