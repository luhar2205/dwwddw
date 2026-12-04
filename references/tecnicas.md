# Receitas (código próprio; ideias comuns em sites premiados)

Todas existem em `assets/js/` e estão em uso no piloto `exemplos/bolota/`.

## Palco fixo + batidas
`<section class="palco" style="height:560svh"><div class="palco__fixo">…` com `position: sticky; height: 100svh`.
`conduzir(secao, p => …)` dá o progresso 0..1. Cada coisa vive numa janela: `janela(p, a, b, c, d)` sobe
em [a,b] e desce em [c,d]. Altura do palco ≈ 100svh por batida importante.

## Filme de rolagem
`filme(secao, 'media/filme', { batidas: [[p, seg], …] })`. Pares com o mesmo segundo = o filme segura
(é ali que entra o texto). Carrega 1 a cada 16 quadros primeiro, depois preenche; pinta o mais próximo.
`modo: 'cover'` + `foco` mantém o personagem em quadro no celular.

## Título em máscara (sem fade)
`mascarar(el)` embrulha cada palavra em `.mk > .mk__i`; fora de palco basta `data-revela data-mascara`
(CSS faz a cascata pelo `--i`). Dentro de palco: `mascaraEm(palavras, u)`.

## Linha que cabe exato
`caber(el)` mede em 100px e escala pela largura do pai (refaz quando a fonte carrega). Para wordmarks.

## Parágrafo que acende
`const f = acender(el); atravessar(el, p => f(range(p, .18, .62)))`.

## Anel 3D
Itens em `rotateY(θ) translateZ(R)`, `R = (w/2)/tan(π/n)·1.18`, palco em `translateZ(-R)` com perspectiva.
Mola criticamente amortecida (K≈95) persegue o alvo; arrastar move o alvo, soltar soma a inércia e
encaixa no item mais próximo. Profundidade: opacidade e desfoque pelo cosseno do ângulo.
Clique no da frente abre o detalhe por **FLIP** (`abrirDeCartao`): mede o retângulo do cartão e do
destino, anima o transform do destino a partir do cartão. Esc/clique fora/botão fecham e devolvem o foco.

## Cursor com estados
`cursor()` + `data-cursor="Arrastar|Ver|Abrir"` no elemento. Persegue com `1−e^(−18·dt)`. Some em toque.

## Mancha de tinta
`tinta(svg, imagem)` → `fn(u)`: círculos numa máscara SVG deformados por `feTurbulence` +
`feDisplacementMap` (escala 120). Bom para rodapé e revelação de foto.

## Cartões que empilham
`position: sticky; top: calc(90px + k·26px)`; o de baixo encolhe (`scale 1→.95`) e escurece quando o
próximo chega.

## Nav que lê em qualquer fundo
`mix-blend-mode: difference` com texto branco e nav sem fundo.

## Sons de interface
`sons(base, nomes, botao)` + `tocar('tick', {tom})`. Desligado até o visitante ligar; cada toque varia o
tom ±0,6 semitom para não soar repetido; volume baixo.

## Outras ideias (descritas em prompts de referência; monte quando precisar)
- Prateleira de fitas/livros que abre ao passar: lombadas em fila, espaçamento por
  `F(r)=r·(ws+gap)+(d−ws+gap)·B(r)` com `B(r)=(r+sin(πr)/π)/2` e abertura suavizada por smoothstep.
- Pinos num mapa com halo pulsando; folha de papel que nasce da capa por `clip-path: inset()` + rotação.
- Letreiro (marquee) guiado pela velocidade da rolagem; grão de papel com `feTurbulence` em multiply.
- Shaders de fundo (gradiente vivo, aurora): skill `scrolltide-shaders`.
