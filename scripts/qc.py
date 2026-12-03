"""qc.py - revisão automática antes de mostrar (o 'abra os quadros e procure' do método).

  python3 qc.py pasta_de_quadros [--cor-marca '#2FCB6A'] [--folha folha.png]

Procura: quadro vazio, branco estourado, tremor (salto de brilho entre quadros),
cor da marca fora do tom. Gera uma folha de contato para olhar com os próprios olhos.
O que a máquina não vê (objeto atravessando outro, texto cortado, letras encostando):
abra a folha e olhe. A IA executa. O olho é seu.
"""
import sys, os, glob
import numpy as np
from PIL import Image


def hex2rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


def main():
    a = sys.argv[1:]
    d = a[0]
    files = sorted(glob.glob(os.path.join(d, '*.png')))
    brand = hex2rgb(a[a.index('--cor-marca') + 1]) if '--cor-marca' in a else None
    sheet = a[a.index('--folha') + 1] if '--folha' in a else os.path.join(d, '..', 'folha_qc.png')
    lum_prev, issues, brand_d = None, [], []
    for i, f in enumerate(files):
        im = np.asarray(Image.open(f).convert('RGB'), float)
        small = im[::4, ::4]
        lum = small.mean()
        std = small.std()
        if std < 3:
            issues.append((f, 'quadro vazio/chapado'))
        blown = (small.min(-1) > 252).mean()
        if blown > 0.35 and lum < 250:
            issues.append((f, f'branco estourado em {blown:.0%} do quadro'))
        if lum_prev is not None and abs(lum - lum_prev) > 18:
            issues.append((f, f'salto de brilho {lum - lum_prev:+.0f} (corte? flash? tremor?)'))
        lum_prev = lum
        if brand is not None:
            px = small.reshape(-1, 3)
            dist = np.linalg.norm(px - brand, axis=1)
            near = px[dist < 90]
            if len(near) > 200:
                brand_d.append(np.linalg.norm(np.median(near, 0) - brand))
    print(f'{len(files)} quadros verificados')
    for f, msg in issues:
        print(f'  {os.path.basename(f)}: {msg}')
    if not issues:
        print('  nenhum problema automático encontrado')
    if brand_d:
        print(f'  cor da marca: distância mediana {np.median(brand_d):.0f} (0 = exato; >40 = conferir luz/tom)')
    # folha de contato: 1 quadro a cada ~0,5 s
    step = max(1, len(files) // 24)
    pick = files[::step][:24]
    ims = [Image.open(f).convert('RGB') for f in pick]
    w = 216; h = int(ims[0].height * w / ims[0].width)
    cols = 8; rows = (len(ims) + cols - 1) // cols
    out = Image.new('RGB', (cols * w, rows * h), (20, 20, 20))
    for k, im in enumerate(ims):
        out.paste(im.resize((w, h)), ((k % cols) * w, (k // cols) * h))
    out.save(sheet)
    print('folha de contato ->', os.path.abspath(sheet))


if __name__ == '__main__':
    main()
