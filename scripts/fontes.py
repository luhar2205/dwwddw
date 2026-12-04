"""fontes.py - baixa fontes grátis para o site (self-hosted: nada de link para CDN de terceiros).

  python3 fontes.py listar [--busca clash] [--n 40]                 # catálogo do Fontshare
  python3 fontes.py baixar SITE/ clash-display@600,700 satoshi@400,500,700
  python3 fontes.py baixar SITE/ google:Instrument+Serif@400i google:JetBrains+Mono@400

Saída: SITE/fonts/*.woff2 + SITE/fonts/fonts.css (@font-face com font-display: swap).
Fontshare (Indian Type Foundry): licença ITF FFL = grátis para uso pessoal e comercial, inclusive web.
Google Fonts: OFL. As licenças ficam anotadas no topo do fonts.css.
"""
import sys, os, re, json, urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/124 Safari/537.36'}


def get(url, binario=False):
    r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read()
    return r if binario else r.decode()


def listar(busca=None, n=40):
    fonts = json.loads(get(f'https://api.fontshare.com/v2/fonts?limit=200'))['fonts']
    for f in fonts:
        if busca and busca.lower() not in (f['name'] + f['slug'] + ' '.join(f.get('tags', []) or [])).lower():
            continue
        pesos = sorted({s['weight']['number'] for s in f.get('styles', [])})
        print(f"{f['slug']:24s} {f['category']:10s} {f['license_type']:8s} pesos {pesos}")
        n -= 1
        if n <= 0:
            break


def css_de(spec):
    if spec.startswith('google:'):
        fam, _, w = spec[7:].partition('@')
        eixos = []
        for x in (w or '400').split(','):
            it = x.endswith('i'); eixos.append((1 if it else 0, int(x.rstrip('i'))))
        eixos.sort()
        q = 'ital,wght@' + ';'.join(f'{i},{p}' for i, p in eixos)
        return get(f'https://fonts.googleapis.com/css2?family={fam}:{q}&display=swap'), 'Google Fonts (OFL)'
    slug, _, w = spec.partition('@')
    return get(f'https://api.fontshare.com/v2/css?f[]={slug}@{w or "400"}&display=swap'), 'Fontshare (ITF FFL, uso comercial livre)'


def baixar(site, specs):
    pasta = os.path.join(site, 'fonts'); os.makedirs(pasta, exist_ok=True)
    blocos, origens = [], set()
    for spec in specs:
        css, origem = css_de(spec); origens.add(origem)
        for bloco in re.findall(r'@font-face\s*{[^}]+}', css):
            # Google manda vários subsets; fica com latin (o último bloco de cada peso cobre o básico)
            sub = re.search(r'/\*\s*([\w-]+)\s*\*/\s*$', css[:css.find(bloco)]) if spec.startswith('google:') else None
            if sub and sub.group(1) not in ('latin', 'latin-ext'):
                continue
            url = re.search(r'url\([\'"]?([^)\'"]+\.woff2)', bloco)
            if not url:
                continue
            u = url.group(1)
            u = 'https:' + u if u.startswith('//') else u
            fam = re.search(r"font-family:\s*'?([^;']+)'?;", bloco).group(1).strip()
            peso = re.search(r'font-weight:\s*(\d+)', bloco).group(1)
            est = re.search(r'font-style:\s*(\w+)', bloco).group(1)
            tag = sub.group(1) if sub else 'all'
            nome = f"{re.sub(r'[^a-z0-9]+', '-', fam.lower())}-{peso}{'i' if est == 'italic' else ''}-{tag}.woff2"
            open(os.path.join(pasta, nome), 'wb').write(get(u, True))
            novo = re.sub(r'src:[^;]+;', f"src: url('./{nome}') format('woff2');", bloco)
            if 'font-display' not in novo:
                novo = novo.replace('{', '{\n  font-display: swap;', 1)
            blocos.append((f'/* {tag} */\n' if sub else '') + novo)
            print('  ', nome)
    with open(os.path.join(pasta, 'fonts.css'), 'w') as f:
        f.write('/* Fontes self-hosted. Origem e licença: ' + '; '.join(sorted(origens)) + ' */\n\n')
        f.write('\n\n'.join(blocos) + '\n')
    print('pronto ->', os.path.join(pasta, 'fonts.css'))


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    if not a or a[0] == 'listar':
        listar(opt('--busca'), int(opt('--n', 40)))
    elif a[0] == 'baixar':
        baixar(a[1], a[2:])
