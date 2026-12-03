---
name: video-3d-codigo
description: Gerador de vídeos animados com FLUIDEZ de estúdio, custo zero (sem Modal, ElevenLabs, Epidemic ou créditos). Dois motores — 3D real (Blender + Cycles por Python: mascote de pelúcia/vinil/argila/gelatina/vidro/metal ou a partir do SVG da marca, cartões dentro da cena, DOF e motion blur, logo de vidro) e 2D por código (HTML + molas, renderizado quadro a quadro com borrão de movimento real) — com texto cinético (palavra a palavra, letras caindo e quicando, perspectiva, chicote), tudo na grade de batida da música, e efeitos sonoros REAIS (biblioteca CC0 do Freesound). Use quando o usuário pedir vídeo animado, motion de marca/produto/lançamento, animação de mascote, texto animado, vídeo estilo Pixar, vídeo com comentários chegando, logo animada, ou quiser repetir/variar um vídeo feito com esta skill.
---

# Vídeo animado por código, custo zero

A IA escreve a cena; o usuário dirige. Nada sai de gerador de vídeo: é animação de verdade, por código,
montada no FFmpeg. Tudo grátis e local (ou GPU grátis do Colab/Kaggle). O objetivo é **fluidez**:
mola, preparação, olho antes do corpo, amassa e estica, borrão de movimento, tudo na batida.

## Qual motor (decida no passo 1 e diga ao usuário)
| Pedido | Motor | Custo/quadro (CPU 4 núcleos) |
|---|---|---|
| ritmo, texto, ícones, UI, lançamento, logo 2D | **2D** `scripts/motion.py` + `templates/motion_demo.html` | ~1,5–3 s |
| personagem com material (pelo, vinil, vidro…), luz e profundidade reais | **3D** `scripts/render.py` + `templates/curta_demo.py` | 13–60 s |
| os dois | 3D para o personagem, 2D para textos/abertura; junte no `montar.py` (`--plano` em sequência) | — |
Na dúvida, comece pelo 2D: é 10–20× mais rápido e é onde mora a maior parte da "fluidez".

**A IA executa. O olho é do usuário.** Nunca entregue sem prévia e sem revisão (passo 7).

## Pilha (tudo gratuito)

| Função | Ferramenta | Substitui (pago) |
|---|---|---|
| 3D, luz, câmera, render | `pip install bpy` (Blender como módulo Python) ou Blender instalado | — |
| Render pesado | CPU local; GPU própria; **Colab/Kaggle grátis** (`references/render_gratis.md`) | Modal |
| Cartões e textos | `scripts/cards.mjs` (Playwright → PNG transparente) | — |
| Animação 2D / texto cinético | `scripts/motion.py` + `assets/motion/motion.js` (Playwright, quadro a quadro) | After Effects |
| Efeitos sonoros | **gravações reais CC0** em `assets/sons/` (`scripts/sons.py`, Freesound); síntese só de reserva | ElevenLabs |
| Trilha | faixa da biblioteca (CC0) ou do usuário, **esticada para o BPM da cena** e alinhada ao impacto | Epidemic Sound |
| Montagem, -14 LUFS | `scripts/montar.py` (FFmpeg) | — |
| Revisão | `scripts/qc.py` + folha de contato | — |

Instalação: `pip install bpy numpy scipy pillow` (bpy 5.x pede Python 3.13; bpy 4.2–4.5 pede 3.11 —
confira com `pip index versions bpy`). Playwright: `npm i playwright` (ou o global). FFmpeg no PATH.
Fonte padrão: `assets/fonts/FunnelDisplay.ttf` (OFL).

## Arquivos

```
scripts/kit.py         base 3D: render_setup, materiais (pelúcia, olho, vidro, emissão, cartão),
                       mat_personagem(tipo), forma_svg, blob, fur, card, text3d, three_point, camera,
                       screen_to_world, Timeline (key/spring/delay/drift/squash/bake)
scripts/motion.py      motor 2D: --preview (momentos) | render com borrão real (--sub 12), retomável
scripts/motion.mjs     servidor de quadros (Playwright) usado pelo motion.py
assets/motion/motion.js  mola exata, molas encadeadas, pulo, impacto, preparo, deriva, Grade(bpm),
                       letras/palavras + efeitos prontos (pop, cair, subir, perspectiva, chicote, chega, explode)
scripts/sons.py        biblioteca de sons reais: baixar (Freesound CC0) | importar (Sonniss/seus) | remover
assets/sons/           os sons + index.json + CREDITOS.md (autor, licença, link de cada um)
templates/motion_demo.html  cena 2D completa (roteiro no topo) — copie e adapte
references/texto_cinetico.md  receitas de texto animado e de ritmo na batida
references/sons.md     de onde vêm os sons, licenças, música em rede social
scripts/render.py      --preview (momentos lado a lado) | render final retomável, --part, --only
scripts/cards.mjs      cartões HTML → PNG (comentário, notificação, título, html livre)
scripts/audio.py       efeitos + trilha sintetizados; alinha música externa ao drop
scripts/montar.py      fundo por quadro + planos + som + loudnorm -14 → MP4
scripts/qc.py          checagens automáticas + folha de contato
templates/mascote.py   personagem (só olhos): material= pelucia|vinil|plastico|borracha|argila|gelatina|vidro|metal,
                       forma= blob|bloco|arquivo.svg — teste de personagem
templates/curta_demo.py plano A completo (roteiro no topo do arquivo) — copie e adapte
templates/logo_vidro.py plano B: logo de vidro em fundo escuro
references/direcao.md  os princípios (atuação, composição, câmera, foco, blur, luz, cor/ritmo)
references/render_gratis.md  custos medidos e como renderizar de graça mais rápido
references/prompts.md  modelos de pedido e de correção para o usuário
```

## Fluxo em 7 passos (não pule nenhum)

Trabalhe numa pasta do projeto (ex.: `projeto/`). Copie `templates/` para lá e edite as cópias.

### 1. Referência
Peça um vídeo/print de referência. Se vier vídeo: extraia quadros (`ffmpeg -i ref.mp4 -vf fps=4 ref/%03d.png`),
olhe-os e descreva o que faz parecer caro: material, luz, câmera, olhos, ritmo, texto. Diga como aplicar
ao personagem do usuário. **Ainda não crie nada.** "Mais premium" sem exemplo não é briefing.

### 2. Teste do personagem
**Não presuma pelúcia.** Pergunte/deduza da referência o material e a forma. Com o SVG oficial da marca,
use `forma=arquivo.svg` (números exatos, extrudado e chanfrado). Renderize **uma imagem parada**:
`python3 templates/mascote.py teste.png '#COR' vinil blob` (material e forma são opcionais).
Regras: reconhecível só pela silhueta; cor forte e única. Pelúcia: pelo fino, denso e penteado (fio grosso
vira grama); olho fechado sem buraco (já resolvido). Vidro/metal: fundo escuro e luz de contorno forte
(`three_point(rim=6)`), senão o metal fica preto. No 2D, o mascote é o `mascote()` do modelo HTML
(troque pelo SVG da marca mantendo `.masc-corpo` e `.masc-olhos`). Aprove antes de animar.

### 3. Roteiro com tempo
Tabela no topo do arquivo da cena: tempo | o que sente | câmera (e o MOTIVO) | tela | som.
Uma emoção por cena. Ritmo: calma → acúmulo → caos → silêncio → impacto → respiro.
**Grade de batida**: escolha o BPM (padrão 120 → 1 batida = 0,5 s) e ponha cada evento importante numa
batida (`G = M.Grade(120)`, `G.t(8)`). É o que faz o vídeo "encaixar" na música. Texto cinético:
receitas em `references/texto_cinetico.md`.
Comentários/textos **reais** do usuário, sem mudar uma vírgula, nomes escondidos (`j***a`).
Se não houver material real, use exemplos marcados como exemplo e avise.

### 4. Animação (o passo que mais muda o resultado)
Use a `Timeline` do kit, em segundos:
- **olho primeiro, corpo 4 quadros depois**: `eye = tl.spring(alvo, hz=7)`, `body = tl.spring(tl.delay(alvo, 4), hz=2.2, z=0.32)`
- **mola** (passa do ponto, volta, acomoda): `tl.spring(tl.step(...))`
- **preparação** no sentido contrário antes de todo movimento grande (agachar antes do pulo, girar ao contrário antes de virar)
- **amassa e estica** com volume constante: `sx, sz = tl.squash(z, impact=...)`
- **pausa** depois do caos (é ela que dá força à piscada)
- **nunca parado**: `tl.drift()` na câmera e nos cartões
- rosto só com olhos: emoção = abertura, tamanho, direção
- cartões **dentro** da cena 3D, na frente e atrás, sem atravessar o corpo; posicione em coordenadas de TELA
  com `kit.screen_to_world(...)` (no 9:16 a 50 mm o quadro é estreito: ~0,67 m de meia-largura a 3 m)
- câmera 50 mm do começo ao fim, chega andando (sem zoom); cada movimento tem motivo
  (ver `references/direcao.md`); troca de cena com chicote + borrão real
- fundo transparente (`background(t)` na cena) + chão `is_shadow_catcher`: trocar a cor depois não refaz o 3D

Depois: **prévia lado a lado** (barata):
3D: `python3 scripts/render.py projeto/cena.py --preview projeto/previa.png` (~1 min)
2D: `python3 scripts/motion.py projeto/cena.html --preview projeto/previa.png` (~5 s)
Olhe a folha. Corrija. Repita até cada momento estar certo. Então a **animação em prévia** (vídeo inteiro em baixa):
`python3 scripts/render.py projeto/cena.py --out projeto/animatic --pct 25 --spp 8 --noise 0.12 --fur 40000`
e monte com `montar.py` para conferir ritmo e som. Mostre ao usuário antes do render final.

### 5. Render final
Só depois da aprovação da prévia animada.
2D: `python3 scripts/motion.py projeto/cena.html --out projeto/final_2d` (1080×1920, borrão 12 subquadros)
3D:
`python3 scripts/render.py projeto/cena.py --out projeto/final_A --pct 100 --spp 32`
- retomável (pula quadros prontos); `--part 2/3` divide entre máquinas; `--only 131,140` refaz só o que mudou
- custo medido e onde economizar: `references/render_gratis.md` (o pelo é ~60% do custo)
- vidro/logo: renderize opaco (sem `background`), fundo quase preto

### 6. Som
`montar.py` lê os eventos que a própria cena gerou (`SOUND` no 3D, `CENA.sons` no 2D) e usa **gravações
reais** da biblioteca (`assets/sons`, alterna variações para não repetir). Trilha: a da biblioteca, ou
`--music faixa.mp3`, ou `--trilha ID`; é **esticada para o BPM da cena** e a batida forte cai no `boom`;
termina no `end_hit`. Normaliza em **-14 LUFS**. `--sem-pausa` = música contínua (no 2D já é o padrão).
`python3 scripts/montar.py --plano projeto/final_A --plano projeto/final_B --out projeto/video.mp4`
Biblioteca vazia ou faltando categoria: `python3 scripts/sons.py baixar` (precisa da chave grátis do
Freesound — ver `references/sons.md`); sem ela, cai no sintetizado e avisa quais faltaram.
Música "do momento" de TikTok/Reels: **não embuta**; poste com o som pelo próprio app (licença deles).
Avise: a IA mede o volume, quem escuta é o usuário.

### 7. Revisão com print
`python3 scripts/qc.py projeto/video.mp4_tmp --cor-marca '#COR'` e **abra a folha de contato e quadros-chave**.
Procure: objeto atravessando outro, texto cortado, letras encostando, quadro vazio, tremor, branco estourado,
cor diferente da marca, personagem saindo do quadro, cartão cobrindo o rosto no momento importante.
Corrija e só depois mostre. Ao mostrar, entregue o MP4 + a folha.

## Correções do usuário

Peça no formato: "Em [SEGUNDO], [O QUE VÊ]. Quero [RESULTADO]. Não mude o resto."
Mude só aquilo; refaça só os quadros afetados (`--only` / `--frames`); mostre antes/depois do mesmo quadro.

## Erros que já custaram tempo (evite)
- `import bpy` antes de `from mathutils import ...` quando roda via pip.
- Blender 5: animação vai por `Timeline.bake` (actions em camadas/slots), não `action.fcurves`.
- Branco do cartão fica cinza no AgX: o `mat_card` já soma um pouco de emissão da própria arte.
- Emissão forte + AgX = pastel: no miolo da logo use força ~1, não 2+.
- Look `AgX - Punchy` para cor de marca forte; sombra pesada → luz principal maior (size ~5) e world ~0.9.
- **Chicote no 9:16 a 50 mm: no máximo ~16°.** A meia-largura do quadro é ~11°; girar 38–75° deixa 0,3 s de quadros vazios.
- Cartão que cai/passa perto da lente vira um 'flash' de 1 quadro: na camada da frente, entre pela lateral.
- Prévia com pelo reduzido (`--fur 40000`) é suficiente para julgar movimento; não para julgar o pelo.
- 2D: borrão com poucos subquadros (<10) mostra "cópias" no chicote e nas letras caindo; use 12 no final.
- 2D: elemento que começa a crescer exatamente no corte gera 1 quadro vazio; comece 2 quadros antes.
- 2D: elementos em `preserve-3d` com `rotateY` podem passar por trás de outros; dê `z` positivo a quem
  deve ficar na frente (o mascote em cima do ícone).
- Letra que cai: amassar no pouso no máximo ~22% (`fx.cair` já limita); mais que isso vira borrão ilegível.
- Música alinhada ao impacto não pode deixar silêncio no começo: o `audio.py` desloca por compassos inteiros.
- Busca de som por texto traz parentes errados (pistola em "stinger", soco em "boom"): ouça a prévia e use
  `sons.py remover ID` — fica registrado e não volta.
