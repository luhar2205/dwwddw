# Direção: o que torna o 3D convincente

O material (pelúcia, vidro, plástico) não é o segredo. Convence a soma de **atuação, câmera, luz e ritmo**.
Base: os 12 princípios da animação da Disney, levados ao 3D por John Lasseter (Pixar, SIGGRAPH 1987).
Nenhuma ferramenta ou arquivo da Pixar é usado; só o que ela ensina de graça (Pixar in a Box).

## Prompt de direção (use antes de animar cada plano)
> Dirija esta cena como um curta de animação. Para cada plano, diga: o que o personagem pensa, para onde
> o público olha, por que a câmera se move, o que está em foco e qual contraste muda em relação ao plano
> anterior. Use preparação, amassa e estica, sobra e pausa. Lente de 50 mm. Profundidade de campo e
> motion blur calculados no render. Três camadas de profundidade. Luz principal, preenchimento e contorno.
> Se um movimento não tiver motivo, tire.

Funciona: contraste. Uma pausa antes do impacto, o vazio antes do caos.
Não funciona: tudo ao mesmo tempo. Se tudo se move, nada chama atenção.

## 1. Atuação: primeiro o pensamento, depois o movimento
- **Olhar primeiro**: olhos viram para o estímulo; o corpo vem 4 quadros depois (`tl.delay(x, 4)`).
- **Preparação**: encolhe/gira ao contrário antes de girar/pular.
- **Amassa e estica**: peso no pulo e no susto, volume constante (`tl.squash`).
- **Sobra**: passa do ponto, volta, para (`tl.spring`, z 0.3–0.45).
- **Pausa**: depois da explosão, quase parado — a piscada ganha força ali.
- Rosto só com olhos: emoção = abertura (sono 0.07, susto 1.0+, pânico tamanho 1.2, decisão 0.55), tamanho e direção.

## 2. Composição: uma ideia por quadro
- Um único destaque; o olho do público precisa saber para onde ir.
- Silhueta clara: reconhecível só pelo contorno.
- Contraste de cor: o personagem é o único com cor forte; cartões quase todos brancos.
- Espaço vazio no começo, para a avalanche parecer enorme.
- Camadas: algo na frente (desfocado), personagem no meio, algo atrás.
- No momento-chave (decisão, impacto), **nada cobre o rosto**.

## 3. Câmera: cada movimento tem um motivo
| Movimento | Sentimento | Exemplo |
|---|---|---|
| Começar colado e recuar | curiosidade | personagem dormindo |
| Girar devagar em volta | profundidade | pedidos chegando |
| Aproximar aos poucos | pressão | avalanche |
| Avançar rápido | impacto | explosão |
| Chicote | energia | troca de cena |
| Abrir o quadro | revelação | logo / ícones |

Lente de 50 mm do começo ao fim. Chega perto andando, sem zoom. Nunca totalmente parada (`tl.drift`).
O alvo da câmera acompanha parte do pulo, para o personagem não sair do quadro.

## 4. Foco: diga para onde olhar
- O rosto guia o foco (`focus_object` = empty preso ao rosto).
- O que está longe desfoca de leve; muito perto, desfoque de macro (f/1.8).
- Com texto para ler, diminua o desfoque (f/3.5–4).

## 5. Motion blur: o que dá velocidade
- 30 fps, obturador 0,55, calculado no render (câmera, personagem, cartões).
- Esconde trocas (ex.: material muda no meio de um giro).
- Borrão sozinho não dá peso: precisa de movimento que acelera e freia.

## 6. Luz: desenhe a forma
- Principal: grande e macia, de um lado. Preenchimento: fraca, do outro. Contorno: por trás.
- `kit.three_point(alvo, key=..., fill=0.15–0.25, rim=1.6–2.2)`.

## 7. Cor e ritmo: conte a história sem palavras
- Cor: fundo claro no começo, branco na virada, quase preto na logo.
- Ritmo: calma, acúmulo, caos, silêncio, impacto, respiro.
- Som: o drop da música cai junto com a explosão na tela.

## Logo de vidro
Casca grossa e transparente com borda arredondada que distorce a luz; miolo aceso com o degradê da marca;
símbolo em relevo; fundo quase preto com brilho da cor da marca atrás; luzes que aparecem **só no reflexo**
(planos emissivos com `visible_camera = False`). Vidro em fundo liso e claro parece plástico.
Logo real: importe o SVG (`bpy.ops.import_curve.svg`) e use os números exatos, extrudados.
