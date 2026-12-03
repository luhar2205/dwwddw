# video-3d-codigo — gerador de vídeos animados (2D e 3D), custo zero

Skill do Claude Code para vídeos com fluidez de estúdio, sem créditos e sem assinatura:
- **motor 2D** (HTML + molas, quadro a quadro, borrão real): texto cinético, ícones, mascote, logo — rápido;
- **motor 3D** (Blender + Cycles): personagem em pelúcia/vinil/argila/gelatina/vidro/metal ou do SVG da marca,
  cartões dentro da cena, DOF e motion blur;
- **sons reais** (CC0, Freesound) e trilha esticada para a batida da cena; -14 LUFS.

## Instalar
- Só para você: copie esta pasta para `~/.claude/skills/video-3d-codigo/`
- Num projeto: copie para `<projeto>/.claude/skills/video-3d-codigo/` e faça commit
- Dependências: `pip install bpy numpy scipy pillow`, `npm i playwright`, FFmpeg (o 2D não precisa do bpy)

## Usar
Peça ao Claude: "use a skill video-3d-codigo" + o que você quer. Ele segue os 7 passos:
referência → teste do personagem → roteiro com tempo → animação + prévia → render → som → revisão.
Modelos de pedido em `references/prompts.md`.

## Comandos diretos
```
# 2D
python3 scripts/motion.py templates/motion_demo.html --preview previa.png           # momentos lado a lado
python3 scripts/motion.py templates/motion_demo.html --out M --escala 0.5 --sub 4   # animação em prévia
python3 scripts/motion.py templates/motion_demo.html --out M_final                  # final 1080x1920
python3 scripts/montar.py --plano M_final --out video_2d.mp4
# sons
python3 scripts/sons.py baixar          # biblioteca CC0 (chave grátis do Freesound)
python3 scripts/sons.py listar
# 3D
node scripts/cards.mjs cartoes.json cards/                                  # cartões
python3 templates/mascote.py teste.png '#2FCB6A' vinil blob                 # personagem (material, forma)
python3 scripts/render.py templates/curta_demo.py --preview previa.png      # prévia lado a lado
python3 scripts/render.py templates/curta_demo.py --out A --pct 25 --spp 8 --fur 40000   # animação em prévia
python3 scripts/render.py templates/curta_demo.py --out A_final --pct 66 --spp 24        # final
python3 scripts/render.py templates/logo_vidro.py --out B_final --pct 66 --spp 32
python3 scripts/montar.py --plano A_final --plano B_final --out video.mp4 --size 1080x1920
python3 scripts/qc.py video.mp4_tmp --cor-marca '#2FCB6A'
```
Variáveis da demo: `CARDS_DIR`, `BRAND_COLOR`, `BRAND_COLOR2`, `BRAND_NAME`.
