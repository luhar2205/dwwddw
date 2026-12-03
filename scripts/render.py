"""render.py - prévia lado a lado e render final (retomável, divisível).

  python3 render.py CENA.py --preview prev.png            momentos-chave em baixa (barato)
  python3 render.py CENA.py --out quadros/ [--pct 66] [--spp 32]
          [--frames 120-180] [--only 131,140] [--part 1/3] [--fur 160000] [--meta-only]

A cena precisa ter: build(fur_count) e MOMENTS {nome: segundos}. Opcional: SOUND, background(t).
- Pula quadros que já existem (pode parar e continuar).
- --part i/n divide os quadros entre n máquinas (ex.: 3 abas do Colab grátis).
- --only refaz só os quadros afetados por uma correção.
Com Blender instalado: blender -b -P render.py -- CENA.py ...
"""
import os, sys, time, json, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy
import kit


def load(path):
    sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
    spec = importlib.util.spec_from_file_location('cena', path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def opt(a, name, default=None, cast=str):
    return cast(a[a.index(name) + 1]) if name in a else default


def main():
    a = kit.args()
    cena = load(a[0])
    preview = opt(a, '--preview')
    fur = opt(a, '--fur', 50_000 if preview else 160_000, int)
    info = cena.build(fur_count=fur)
    sc = bpy.context.scene
    fps = sc.render.fps = getattr(cena, 'FPS', 30)
    transparent = hasattr(cena, 'background')
    W, H = getattr(cena, 'SIZE', (1080, 1920))

    if preview:
        dev = kit.render_setup(W, H, fps, spp=opt(a, '--spp', 10, int), pct=opt(a, '--pct', 25, int),
                               transparent=transparent, noise=0.1)
        sc.cycles.use_denoising = True
        tmp = preview + '_frames'; os.makedirs(tmp, exist_ok=True)
        tiles = []
        for name, sec in cena.MOMENTS.items():
            f = int(round(sec * fps)) + 1
            sc.frame_set(f)
            sc.render.filepath = os.path.join(tmp, f'{f:04d}_{name}.png')
            bpy.ops.render.render(write_still=True)
            tiles.append((sc.render.filepath, f'{sec:.2f}s  {name}', sec))
        contact(tiles, preview, cena)
        print(f'[{dev}] prévia -> {preview}')
        return

    out = opt(a, '--out', 'quadros')
    os.makedirs(out, exist_ok=True)
    dev = kit.render_setup(W, H, fps, spp=opt(a, '--spp', 32, int), pct=opt(a, '--pct', 100, int),
                           transparent=transparent, noise=opt(a, '--noise', 0.04, float))
    f0, f1 = sc.frame_start, sc.frame_end
    if '--frames' in a:
        f0, f1 = map(int, opt(a, '--frames').split('-'))
    frames = list(range(f0, f1 + 1))
    if '--only' in a:
        frames = [int(x) for x in opt(a, '--only').split(',')]
        for f in frames:  # refazer = apagar o antigo
            p = os.path.join(out, f'{f:04d}.png')
            if os.path.exists(p): os.remove(p)
    if '--part' in a:
        i, n = map(int, opt(a, '--part').split('/'))
        frames = frames[i - 1::n]
    meta = dict(fps=fps, frames=[sc.frame_start, sc.frame_end], size=[W, H],
                sound=getattr(cena, 'SOUND', []), moments=cena.MOMENTS, transparent=transparent)
    if transparent:  # cor do fundo por quadro, composta na montagem
        meta['bg'] = [[round(float(x), 4) for x in cena.background((f - 1) / fps)]
                      for f in range(sc.frame_start, sc.frame_end + 1)]
    json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'))
    if '--meta-only' in a:
        print('meta.json atualizado'); return
    todo = [f for f in frames if not os.path.exists(os.path.join(out, f'{f:04d}.png'))]
    print(f'[{dev}] {len(todo)} quadros a renderizar ({len(frames) - len(todo)} já prontos)')
    t0 = time.time()
    for k, f in enumerate(todo, 1):
        sc.frame_set(f)
        sc.render.filepath = os.path.join(out, f'{f:04d}.png')
        t = time.time()
        bpy.ops.render.render(write_still=True)
        el = time.time() - t0
        print(f'quadro {f} {time.time() - t:.1f}s  ({k}/{len(todo)}, falta ~{el / k * (len(todo) - k) / 60:.0f} min)', flush=True)


def contact(tiles, out, cena):
    """Todos os momentos lado a lado, com rótulo de tempo."""
    from PIL import Image, ImageDraw, ImageFont
    ims = []
    for p, label, sec in tiles:
        im = Image.open(p).convert('RGBA')
        if hasattr(cena, 'background'):
            import numpy as np
            c = tuple(int(255 * x) for x in cena.background(sec)) + (255,)
            bg = Image.new('RGBA', im.size, c); bg.alpha_composite(im); im = bg
        im = im.convert('RGB')
        d = ImageDraw.Draw(im)
        try:
            fnt = ImageFont.truetype(os.path.join(kit.ASSETS, 'fonts', 'FunnelDisplay.ttf'), max(14, im.width // 14))
        except Exception:
            fnt = None
        d.rectangle([0, 0, im.width, im.width // 9], fill=(0, 0, 0))
        d.text((8, 4), label, fill=(255, 255, 255), font=fnt)
        ims.append(im)
    cols = min(len(ims), 5); rows = (len(ims) + cols - 1) // cols
    w, h = ims[0].size
    sheet = Image.new('RGB', (cols * w + (cols + 1) * 6, rows * h + (rows + 1) * 6), (30, 30, 30))
    for i, im in enumerate(ims):
        sheet.paste(im, (6 + (i % cols) * (w + 6), 6 + (i // cols) * (h + 6)))
    sheet.save(out)


if __name__ == '__main__':
    main()
