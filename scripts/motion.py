"""motion.py - renderiza uma cena do MOTOR 2D (HTML + motion.js) quadro a quadro, com borrão de movimento real.

  python3 motion.py cena.html --preview folha.png              # momentos lado a lado (segundos)
  python3 motion.py cena.html --out quadros/ [--escala 0.5] [--sub 12] [--obt 0.5] [--frames 1-90]
  python3 motion.py cena.html --out quadros/ --meta-only

- Borrão de movimento: cada quadro é a média de --sub subquadros espalhados no tempo de obturador
  (--obt 0.5 = meio quadro, como uma câmera de verdade). Rápido parado = nítido; rápido em movimento = rastro.
- Retomável: quadros prontos são pulados. Saída compatível com montar.py (meta.json com sons, bpm, momentos).
- --escala 0.5 --sub 4 para animação em prévia (rápido); --sub 1 desliga o borrão.
  Com menos de ~10 subquadros, movimentos muito rápidos mostram 'cópias' em vez de rastro contínuo.
"""
import sys, os, json, subprocess, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTE = os.path.join(HERE, '..', 'assets', 'fonts', 'FunnelDisplay.ttf')


def opt(a, k, d=None):
    return a[a.index(k) + 1] if k in a else d


class Servidor:
    def __init__(self, cena, escala):
        self.p = subprocess.Popen(['node', os.path.join(HERE, 'motion.mjs'), cena, str(escala)],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.info = json.loads(self.p.stdout.readline())

    def quadros(self, ts, prefixo):
        self.p.stdin.write(json.dumps({'t': ts, 'out': prefixo}) + '\n'); self.p.stdin.flush()
        if self.p.stdout.readline().strip() != 'ok':
            sys.exit('o navegador parou (veja ERRO NA CENA acima)')
        return [f'{prefixo}_{i}.png' for i in range(len(ts))]

    def fim(self):
        try:
            self.p.stdin.write('{"fim":1}\n'); self.p.stdin.close(); self.p.wait(20)
        except Exception:
            self.p.kill()


def media(arquivos):
    """Média com alfa pré-multiplicado (bordas transparentes corretas no borrão)."""
    acc = None
    for f in arquivos:
        a = np.asarray(Image.open(f).convert('RGBA')).astype(np.float32) / 255
        a[..., :3] *= a[..., 3:4]
        acc = a if acc is None else acc + a
        os.remove(f)
    acc /= len(arquivos)
    rgb = np.where(acc[..., 3:4] > 1e-4, acc[..., :3] / np.maximum(acc[..., 3:4], 1e-4), 0)
    out = np.concatenate([rgb, acc[..., 3:4]], -1)
    return Image.fromarray(np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8), 'RGBA')


def folha(imgs, nomes, saida, colunas=4):
    w, h = imgs[0].size
    esc = 360 / w
    tw, th = int(w * esc), int(h * esc)
    linhas = (len(imgs) + colunas - 1) // colunas
    F = Image.new('RGB', (colunas * (tw + 12) + 12, linhas * (th + 48) + 12), (24, 24, 26))
    d = ImageDraw.Draw(F)
    try:
        fnt = ImageFont.truetype(FONTE, 22)
    except Exception:
        fnt = ImageFont.load_default()
    for i, (im, n) in enumerate(zip(imgs, nomes)):
        x, y = 12 + (i % colunas) * (tw + 12), 12 + (i // colunas) * (th + 48)
        bg = Image.new('RGBA', im.size, (128, 128, 128, 255)); bg.alpha_composite(im.convert('RGBA'))
        F.paste(bg.convert('RGB').resize((tw, th), Image.LANCZOS), (x, y + 36))
        d.text((x, y + 4), n, fill=(240, 240, 240), font=fnt)
    F.save(saida)
    print('folha ->', saida)


def main():
    a = sys.argv[1:]
    cena = a[0]
    escala = float(opt(a, '--escala', 1))
    if '--preview' in a:
        escala = float(opt(a, '--escala', 0.4))
    srv = Servidor(cena, escala)
    info = srv.info
    fps, dur = info['fps'], info['dur']
    N = int(round(dur * fps))
    try:
        if '--preview' in a:
            saida = opt(a, '--preview')
            tmp = saida + '_q'; os.makedirs(tmp, exist_ok=True)
            mom = sorted(info['momentos'].items(), key=lambda kv: kv[1]) or [(f'{t:.1f}s', t) for t in np.linspace(0, dur - 0.1, 8)]
            sub = int(opt(a, '--sub', 3))
            imgs = []
            for n, t in mom:
                ts = [t + 0.5 / fps * ((i + 0.5) / sub - 0.5) for i in range(sub)]
                imgs.append(media(srv.quadros(ts, os.path.join(tmp, 'p'))))
            folha(imgs, [f'{n}  {t:.2f}s' for n, t in mom], saida)
            return
        out = opt(a, '--out', 'quadros')
        os.makedirs(out, exist_ok=True)
        sub, obt = int(opt(a, '--sub', 12)), float(opt(a, '--obt', 0.5))
        meta = {'fps': fps, 'frames': [1, N], 'size': [info['W'], info['H']], 'sound': info['sons'],
                'moments': info['momentos'], 'transparent': info['transparente'], 'bpm': info['bpm'],
                'pausa': info['pausa'], 'motor': '2d', 'sombra': False}
        json.dump(meta, open(os.path.join(out, 'meta.json'), 'w'), indent=1)
        if '--meta-only' in a:
            return
        f0, f1 = 1, N
        if opt(a, '--frames'):
            f0, f1 = map(int, opt(a, '--frames').split('-'))
        t0 = time.time(); feitos = 0
        for f in range(f0, f1 + 1):
            p = os.path.join(out, f'{f:04d}.png')
            if os.path.exists(p):
                continue
            tc = (f - 1) / fps
            ts = [max(0, tc + obt / fps * ((i + 0.5) / sub - 0.5)) for i in range(sub)] if sub > 1 else [tc]
            im = media(srv.quadros(ts, p[:-4] + '_s'))
            (im if info['transparente'] else im.convert('RGB')).save(p, compress_level=1)
            feitos += 1
            if feitos % 15 == 0 or f == f1:
                el = (time.time() - t0) / feitos
                print(f'quadro {f}/{N}  {el:.2f}s/quadro  falta ~{el * (f1 - f) / 60:.1f} min', flush=True)
        print('pronto ->', out)
    finally:
        srv.fim()


if __name__ == '__main__':
    main()
