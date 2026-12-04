---
name: site-cinematico
description: Skill-guarda-chuva para sites com motion (cinematográficos, 3D, scrollytelling, "tipo awwwards"). Não é um molde - é um repertório. Lê o contexto do negócio (pet shop, clínica, restaurante, SaaS, portfólio...), preenche uma ficha de direção e escolhe 2-4 peças que combinam (filme 3D na rolagem, camadas, caminho que se desenha, reel, anel 3D, prateleira VHS, shaders, tinta, HUD, sons...), entre o motor próprio, as skills Scrolltide (ai-studio, components, sections, shaders, ui) e a skill video-3d-codigo para gerar mídia. Guarda um registro do que já usou para nenhum site sair parecido com o anterior. Use sempre que pedirem site, landing page, portfólio, página de produto ou seção com movimento.
---

# Site com motion: repertório, não molde

**Princípio:** cada site nasce do contexto dele. As peças desta skill (e das skills que ela junta) são
vocabulário treinado; nenhuma é obrigatória. Dois pedidos diferentes devem dar dois sites diferentes,
inclusive no esqueleto da página. O piloto `exemplos/bolota/` é material de estudo, nunca ponto de partida.

## As skills que esta junta

| skill | para quê |
|---|---|
| esta (`assets/js/`) | motor leve sem build: rolagem, palco fixo, filme por quadros, mola, máscara, anel 3D, FLIP, cursor, tinta, som |
| `video-3d-codigo` | gerar a mídia: mascote/objeto 3D no material certo, forma do logo em 3D, tipo cinético 2D, sons CC0, ritmo por BPM |
| `scrolltide-ai-studio` | padrões de rolagem (film, layers, drawn, reel, video-hero, type), estilo da casa, `scrollshot.mjs`, 9 builds para estudo |
| `scrolltide-components` | interações físicas (molas, arrasto, ponteiro, canvas, WebGL) |
| `scrolltide-sections` | seções funcionais que não quebram (rodapé, preços, contato, FAQ) |
| `scrolltide-shaders` | fundos WebGL (gradiente vivo, aurora, halftone, voronoi, raymarch) e loops em MP4 |
| `scrolltide-ui` | telas de produto com dados coerentes (dashboards, tabelas, gráficos) |

Faltando as Scrolltide? `bash scripts/instalar_scrolltide.sh`.

## Fluxo

1. **Ler o contexto → ficha de direção** (`references/direcao.md`): negócio e público, sensação em 3
   palavras, o momento de rolagem em uma frase, personalidade de movimento, 2–4 peças, tipo e cor.
   Se o pedido for vago, decida com bom senso e diga a direção escolhida em uma linha.
2. **Conferir o registro:** `python3 scripts/registro.py ver` e `registro.py checar peça,fonte,#cor`.
   Troque o que se repetir nos 3 últimos sites (a menos que o pedido peça aquilo).
3. **Escolher as peças** em `references/repertorio.md` (tem "combina com / evite em" de cada uma).
   Quando a peça vive numa Scrolltide, leia o padrão dela antes de escrever código.
4. **Gerar a mídia** com a skill de vídeo, já pensando nos holds (onde a câmera para e o texto entra),
   no material que conta a marca e no formato da tela (16:9 desktop, 9:16 celular).
   Preparar: `scripts/midia.py filme|loop|imagem|som`.
5. **Fontes** por personalidade (`references/fontes.md`), baixadas com `scripts/fontes.py`.
6. **Montar:** `bash scripts/novo_site.sh PASTA` dá motor + esqueleto vazio. A forma vem da ficha.
   Receitas das peças em `references/tecnicas.md`. Todo texto num arquivo de conteúdo.
7. **Checar:** `node ~/.claude/skills/scrolltide-ai-studio/scripts/scrollshot.mjs PASTA shots --stops ...`
   e olhar cada captura (desktop e celular) com o `checks.md` da Scrolltide. Testar as interações com
   Playwright (arrastar, abrir, fechar, teclado). Corrigir e repetir.
8. **Registrar:** `python3 scripts/registro.py add "nome" --pecas ... --fontes ... --acento ... --movimento ... --esqueleto "..."`.
9. **Publicar:** `references/publicar.md`.

## Sempre

- Uma coisa se mexendo por vez; uma personalidade de movimento do começo ao fim.
- `prefers-reduced-motion` e telas de toque respeitados; som só se o contexto pedir e desligado por padrão.
- Mídia, fontes e sons servidos do próprio site. Custo zero.
- Não recriar sites, marcas ou personagens de terceiros; prompts de "recriação exata" viram lista de técnicas.
- Não dizer que checou visualmente sem ter aberto as capturas.

## Arquivos

- `references/direcao.md` ficha + leitura de contexto + regras contra a mesmice
- `references/repertorio.md` catálogo de peças e personalidades de movimento
- `references/fontes.md` fontes por personalidade (para crescer)
- `references/tecnicas.md` receitas · `references/referencias.md` onde buscar referência · `references/publicar.md`
- `scripts/` `midia.py` · `fontes.py` · `registro.py` · `novo_site.sh` · `instalar_scrolltide.sh`
- `assets/js/` o motor · `templates/` esqueleto vazio · `exemplos/bolota/` estudo
