# Render sem gastar nada

## Custos medidos (CPU de 4 núcleos, sem GPU, Blender 5.3 via pip)
| Situação | Tempo/quadro |
|---|---|
| Prévia lado a lado (25%, 10 amostras, 50 mil fios) | ~4 s |
| Animação em prévia (25%, 8 amostras, 40 mil fios) | ~4 s |
| 540×960, 24 amostras, 160 mil fios | ~55 s |
| 540×960, 16 amostras, 100 mil fios | ~33 s |
| mesmo, **sem pelo** | ~13 s |
| mesmo, sem motion blur | ~32 s (blur quase de graça) |
| mesmo, sem profundidade de campo | ~30 s |
| Logo de vidro 540×960, 48 amostras | ~27 s |
| Personagem sem pelo (vinil, argila, vidro…), imagem 324×405, 24 amostras | 7–12 s |
| **Motor 2D** 1080×1920, borrão 6 subquadros | ~1,5 s |
| **Motor 2D** 1080×1920, borrão 12 subquadros | ~3 s |
| **Motor 2D** prévia lado a lado (14 momentos) | ~5 s no total |

**Conclusão: o pelo é ~60% do custo.** Motion blur e DOF quase não pesam — nunca os tire para economizar.

## Onde economizar (em ordem)
1. **Prévia antes de tudo.** Renderizar alto para descobrir se a cena ficou boa é o maior desperdício.
2. **Pelo proporcional ao tamanho na tela**: muitos fios só em close; de longe, 60–100 mil bastam
   (fio um pouco mais grosso compensa). Em plano aberto com o personagem pequeno, ~40 mil.
3. **Amostragem adaptativa + OIDN** (já no `render_setup`): 16–32 amostras ficam limpas com o redutor de ruído.
4. **Fundo transparente**: mudar a cor do fundo não exige refazer o 3D.
5. **Refaça só os quadros afetados** (`--only`, `--frames`).
6. **Resolução**: renderize em 720×1280 e amplie para 1080×1920 (`montar.py --size 1080x1920`, lanczos)
   quando o tempo apertar; o pelo e o desfoque escondem bem a ampliação.
7. Emissões fracas (névoa, brilho) não devem virar fonte de luz; luzes que só aparecem no reflexo
   são planos emissivos invisíveis à câmera.

## GPU grátis (bem mais rápido que CPU)
O mesmo código roda numa GPU NVIDIA: `kit.device()` escolhe OPTIX/CUDA sozinho.

**Google Colab (gratuito, GPU T4)** — em um notebook:
```
!pip install bpy==<versão compatível com o Python do Colab> numpy scipy pillow
!git clone <seu repositório com a skill e o projeto>   # ou envie um .zip
!python3 video-3d-codigo/scripts/render.py projeto/cena.py --out final_A --part 1/2
```
Baixe a pasta de quadros (zip) e monte localmente com `montar.py`.
Confira a versão: `pip index versions bpy` (bpy 4.2–4.5 → Python 3.11; bpy 5.x → Python 3.13).
Se o Python do Colab não bater, instale o Blender oficial (tar.xz do blender.org) e rode
`blender -b -P video-3d-codigo/scripts/render.py -- projeto/cena.py --out final_A`.

**Kaggle Notebooks (gratuito, ~30 h de GPU por semana)**: mesmo procedimento; ative GPU e Internet nas
configurações do notebook.

**Dividir o trabalho**: `--part 1/3`, `--part 2/3`, `--part 3/3` em três sessões/máquinas diferentes
escrevem quadros diferentes na mesma numeração; junte as pastas antes de montar.

**Máquina própria com placa de vídeo**: instale o Blender, rode com `blender -b -P ...`. Uma placa
média renderiza o curta inteiro em minutos.

## O que NÃO fazer
- Renderizar em Full HD para "ver como ficou".
- Tirar motion blur/DOF para ganhar tempo (ganha quase nada e perde o visual).
- Colar cartões/efeitos 2D por cima do vídeo pronto (mistura 2D com 3D denuncia).
