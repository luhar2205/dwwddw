# Texto cinético e ritmo na batida

Tirado quadro a quadro da referência (curta de mascote, 120 BPM). O que faz o texto parecer caro não é
a fonte: é **mola + cascata + borrão + batida**.

## Regras
1. **Um evento por batida.** Palavra, ícone, corte, pulo: cada um numa batida (`G.t(n)`). Entre eles,
   só movimento secundário (olhos, deriva). 120 BPM = 0,5 s; 100 BPM = 0,6 s (mais calmo).
2. **Nunca aparece, sempre chega.** Tudo entra com mola que passa do ponto (z 0,3–0,45) e assenta.
   Nada de fade sozinho.
3. **Cascata curta.** Letras: 0,03–0,07 s entre uma e outra. Palavras: uma por batida.
4. **Saída mais rápida que a entrada**, acelerando (`fx.chicote`, `fx.explode`); o borrão faz o resto.
5. **Personagem contracena**: olha a palavra que chega (olho 0,1 s antes, corpo 0,13 s depois),
   reage com um pulinho na palavra forte, espia por baixo, pisca na pausa.
6. **Câmera para na batida**: em sequência de itens (ícones, telas), a câmera chega com mola em cada um
   exatamente na batida; depois **abre o quadro** para mostrar o conjunto.
7. **Fechamento**: fundo escuro, logo entra com impacto (`boom`), nome letra a letra quicando,
   faixa de luz atravessando, batida final (`end_hit`) e 0,5 s de respiro.

## Receitas (`assets/motion/motion.js`)
| Efeito | Código | Som |
|---|---|---|
| palavra a palavra | `ps = M.palavras(el)`; `M.pos(ps[i], M.fx.pop(t, G.t(n+i)))` | pop_soft / pop |
| letras caindo e quicando | `M.cascata(M.letras(el), t, t0, 0.055, M.fx.cair, {h: 34, z: 0.3})` | tick a cada 2 letras + land |
| letras em perspectiva | `M.cascata(ls, t, t0, 0.035, M.fx.perspectiva)` | tick |
| subir de trás de uma linha | `M.fx.subir(t, t0, {h: 20})` + `overflow:hidden` no pai | whoosh_up |
| saída em chicote | `M.junta(cam, M.fx.chicote(t, t0, {dx: -170}))` no grupo da cena | whip |
| entrada que continua o chicote | `M.fx.chega(t, t0, {dx: 150})` | (mesmo whip) |
| zoom de saída | `M.fx.explode(t, t0, {s: 4})` | whoosh |
| etiqueta/pílula | `M.junta(M.fx.pop(t, t0), {r: M.molas(t, -6, [[t0, 0]])})` | ding |
| pulo do mascote | `p = M.pulo(t, t0, t1, x0, x1, altura)` → `{x, y, sq}` | hop / land |
| piscada | fecha em 0,06 s, abre em 0,14 s | blink |
| nunca parado | `M.deriva(t, 0.6)` na câmera | — |

Combine efeitos com `M.junta(a, b, ...)` (posições somam; escala e opacidade multiplicam).

## Tipografia
- Fonte da marca em `assets/fonts/` (padrão Funnel Display, OFL), peso 700–800, `letter-spacing:-0.045em`.
- Título ocupa ~80% da largura no 9:16; no máximo 3 palavras por tela.
- Texto escuro em fundo claro quente (#F3F1EA) ou claro em fundo quase preto (#06080A).
- Unidades em `rem` com `html{font-size:1vmin}`: a mesma cena serve para 9:16, 1:1 e 16:9.

## Verificar
Prévia (`motion.py --preview`): letra amassada demais, palavra cortada na borda, quadro vazio no corte,
item escondido atrás de outro. Vídeo: o evento cai NA batida? (ouça com fone; o `montar.py` imprime o BPM).
