"""midia.py - prepara a mídia gerada (skill de vídeo, Blender, motor 2D) para o site.

  # filme de rolagem: quadros -> webp em dois cortes (d = desktop, m = celular)
  python3 midia.py filme QUADROS_OU_VIDEO SITE/media/filme [--de 1 --ate 255] [--passo 1]
        [--d 1600] [--m 720] [--fundo '#EDF2F0'] [--q 78] [--alfa]
  # vídeo de fundo em loop (sem costura) + pôster
  python3 midia.py loop video.mp4 SITE/media/hero [--seg 6] [--cruza 0.6] [--largura 1920]
  # imagens soltas (cartões, produtos): webp com transparência aparada
  python3 midia.py imagem a.png b.png ... SITE/media/itens [--largura 900] [--aparar]
  # sons de interface da biblioteca da skill de vídeo -> mp3 curtinho
  python3 midia.py som pop click whoosh SITE/media/sons

Regras (as mesmas do scrolltide): filme de rolagem é SEQUÊNCIA DE QUADROS, nunca vídeo com currentTime
(trava e pula no Safari/Chrome). Cada filme ganha manifest.json {count, fps, d:[w,h], m:[w,h], fundo}.
Quadros RGBA da skill de vídeo: --fundo compõe na cor do chão do site (ou --alfa mantém transparente).
Render em retrato (9:16) e site no desktop? --largo 16:9 estende as laterais do corte d com a cor da
borda de cada linha (borrada), sem costura; o corte m (celular) continua em retrato.
"""
import sys, os, json, glob, subprocess, shutil, random
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SONS = os.path.join(HERE, '..', '..', 'video-3d-codigo', 'assets', 'sons')


def opt(a, k, d=None):
    return a[a.index(k) + 1] if k in a else d


def cor(h):
    h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ler_quadros(src, de, ate, passo, tmp):
    if os.path.isdir(src):
        fs = sorted(f for f in glob.glob(os.path.join(src, '*.png')) + glob.glob(os.path.join(src, '*.jpg'))
                    if os.path.basename(f)[0].isdigit())
    else:                                            # vídeo: extrai em png
        os.makedirs(tmp, exist_ok=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, os.path.join(tmp, '%05d.png')], check=True)
        fs = sorted(glob.glob(os.path.join(tmp, '*.png')))
    fs = fs[de - 1:ate][::passo]
    if not fs:
        sys.exit('nenhum quadro encontrado')
    return fs


def estender(im, proporcao):
    """Alarga um quadro retrato até a proporção pedida, preenchendo as laterais com a cor da borda."""
    import numpy as np
    from PIL import ImageFilter
    pw, ph = map(float, proporcao.split(':'))
    W = round(im.height * pw / ph)
    if W <= im.width:
        return im
    a = np.asarray(im.convert('RGB')).astype(np.float32)
    H, w = a.shape[:2]
    def borda(col):
        faixa = Image.fromarray(np.repeat(col[:, None, :], 8, 1).clip(0, 255).astype(np.uint8))
        return np.asarray(faixa.filter(ImageFilter.GaussianBlur(28))).astype(np.float32)[:, 0, :]
    esq, dir_ = borda(a[:, :16].mean(1)), borda(a[:, -16:].mean(1))
    x0 = (W - w) // 2
    out = np.empty((H, W, 3), np.float32)
    out[:, :x0] = esq[:, None, :]
    out[:, x0 + w:] = dir_[:, None, :]
    out[:, x0:x0 + w] = a
    # desfoque 2D só nas laterais: faixas viram brilho difuso (como uma lente fora de foco)
    borr = np.asarray(Image.fromarray(out.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(H / 12))).astype(np.float32)
    out[:, :x0] = borr[:, :x0]
    out[:, x0 + w:] = borr[:, x0 + w:]
    esq, dir_ = borr[:, x0 - 1], borr[:, x0 + w]
    f = 56                                              # costura: mistura a borda da imagem com o preenchimento
    r = np.linspace(0, 1, f)[None, :, None]
    out[:, x0:x0 + f] = a[:, :f] * r + esq[:, None, :] * (1 - r)
    out[:, x0 + w - f:x0 + w] = a[:, -f:] * r[:, ::-1] + dir_[:, None, :] * (1 - r[:, ::-1])
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))


def filme(a):
    src, out = a[1], a[2]
    de, ate, passo = int(opt(a, '--de', 1)), int(opt(a, '--ate', 10 ** 9)), int(opt(a, '--passo', 1))
    larg = {'d': int(opt(a, '--d', 1600)), 'm': int(opt(a, '--m', 720))}
    q, alfa, fundo, largo = int(opt(a, '--q', 78)), '--alfa' in a, opt(a, '--fundo'), opt(a, '--largo')
    tmp = out + '_tmp'
    fs = ler_quadros(src, de, ate, passo, tmp)
    meta_fps = 30
    mp = os.path.join(src, 'meta.json') if os.path.isdir(src) else None
    if mp and os.path.exists(mp):
        meta_fps = json.load(open(mp)).get('fps', 30)
    fps = meta_fps / passo
    dims = {}
    for corte in ('d', 'm'):
        os.makedirs(os.path.join(out, corte), exist_ok=True)
    for i, f in enumerate(fs, 1):
        im = Image.open(f)
        if im.mode == 'RGBA' and not alfa:
            bg = Image.new('RGBA', im.size, cor(fundo) + (255,) if fundo else (255, 255, 255, 255))
            bg.alpha_composite(im); im = bg.convert('RGB')
        elif not alfa:
            im = im.convert('RGB')
        for corte, w in larg.items():
            fonte = estender(im, largo) if largo and corte == 'd' else im
            w = min(w, fonte.width)
            r = fonte.resize((w, round(fonte.height * w / fonte.width)), Image.LANCZOS)
            r.save(os.path.join(out, corte, f'{i:04d}.webp'), 'WEBP', quality=q, method=5)
            dims[corte] = list(r.size)
        if i % 50 == 0:
            print(f'  {i}/{len(fs)}')
    shutil.rmtree(tmp, ignore_errors=True)
    man = {'count': len(fs), 'fps': fps, 'd': dims['d'], 'm': dims['m'], 'fundo': fundo, 'alfa': alfa}
    json.dump(man, open(os.path.join(out, 'manifest.json'), 'w'))
    tam = sum(os.path.getsize(p) for p in glob.glob(os.path.join(out, '*', '*.webp'))) / 1e6
    print(f'filme: {len(fs)} quadros a {fps:g} fps, {tam:.1f} MB -> {out}')
    if tam > 25:
        print('  aviso: pesado. Use --passo 2 (metade dos quadros) ou --q 70.')


def loop(a):
    src, out = a[1], a[2]
    seg, cruza, larg = float(opt(a, '--seg', 6)), float(opt(a, '--cruza', 0.6)), int(opt(a, '--largura', 1920))
    os.makedirs(out, exist_ok=True)
    esc = f'scale={larg}:-2:flags=lanczos'
    # costura invisível: o fim cruza com o começo (xfade), então o último quadro já é o primeiro.
    fc = (f'[0:v]trim=0:{seg},setpts=PTS-STARTPTS,{esc},format=yuv420p[a];'
          f'[0:v]trim=0:{cruza},setpts=PTS-STARTPTS,{esc},format=yuv420p[b];'
          f'[a][b]xfade=transition=fade:duration={cruza}:offset={seg - cruza}[v]')
    base = ['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', fc, '-map', '[v]', '-an']
    subprocess.run(base + ['-c:v', 'libx264', '-crf', '23', '-preset', 'slow', '-movflags', '+faststart',
                           os.path.join(out, 'loop.mp4')], check=True)
    subprocess.run(base + ['-c:v', 'libvpx-vp9', '-crf', '34', '-b:v', '0', '-row-mt', '1',
                           os.path.join(out, 'loop.webm')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(out, 'loop.mp4'), '-frames:v', '1',
                    '-q:v', '3', os.path.join(out, 'poster.jpg')], check=True)
    print('loop ->', out, '(loop.mp4, loop.webm, poster.jpg)')


def imagem(a):
    args = [x for i, x in enumerate(a[1:], 1) if not x.startswith('--') and not a[i - 1] in ('--largura',)]
    *fs, out = args
    larg = int(opt(a, '--largura', 900))
    os.makedirs(out, exist_ok=True)
    for f in fs:
        im = Image.open(f)
        if '--aparar' in a and im.mode == 'RGBA':
            bb = im.split()[-1].point(lambda v: 255 if v > 6 else 0).getbbox()
            if bb:
                im = im.crop(bb)
        if im.width > larg:
            im = im.resize((larg, round(im.height * larg / im.width)), Image.LANCZOS)
        n = os.path.splitext(os.path.basename(f))[0] + '.webp'
        im.save(os.path.join(out, n), 'WEBP', quality=82, method=5)
        print('  ', n, im.size)


def som(a):
    *cats, out = a[1:]
    idx = json.load(open(os.path.join(SONS, 'index.json')))
    os.makedirs(out, exist_ok=True)
    creditos = []
    for c in cats:
        op = [s for s in idx if s['cat'] == c]
        if not op:
            print('  sem som para', c); continue
        s = op[0]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(SONS, s['file']), '-t', '2.5',
                        '-af', 'afade=t=out:st=2.3:d=0.2,loudnorm=I=-20', '-ac', '1', '-b:a', '96k',
                        os.path.join(out, f'{c}.mp3')], check=True)
        creditos.append(f"{c}.mp3: {s['name']} por {s.get('author', '?')} ({s['license']}) {s.get('url', '')}")
        print('  ', c + '.mp3')
    open(os.path.join(out, 'CREDITOS.txt'), 'w').write('\n'.join(creditos) + '\n')


if __name__ == '__main__':
    a = sys.argv[1:]
    {'filme': filme, 'loop': loop, 'imagem': imagem, 'som': som}.get(a[0] if a else '', lambda a: print(__doc__))(a)
