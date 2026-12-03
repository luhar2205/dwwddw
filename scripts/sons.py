"""sons.py - monta a biblioteca local de sons REAIS (gravações) a partir do Freesound, só licença CC0.

  python3 sons.py baixar [--pasta assets/sons] [--por 6] [--so pop,whoosh]   # monta/atualiza
  python3 sons.py listar                                                     # o que tem
  python3 sons.py importar pasta_de_wavs/ categoria                          # seus próprios sons (Sonniss etc.)
  python3 sons.py remover fs123 fs456                                       # tira (e não baixa mais)

Chave: grátis em freesound.org/apiv2/apply. Em sessão na nuvem o proxy injeta a chave sozinho;
no seu computador use FREESOUND_KEY=... (nunca coloque a chave no código ou no chat).

Cada arquivo vai para assets/sons/<categoria>/<id>.flac (48 kHz, sem silêncio no começo) e entra em
assets/sons/index.json com autor, licença e link. CREDITOS.md é gerado junto.
O audio.py usa a biblioteca automaticamente; sem ela, cai no som sintetizado.
"""
import sys, os, json, subprocess, urllib.request, urllib.parse, shutil, glob

HERE = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.join(HERE, '..', 'assets', 'sons')
API = 'https://freesound.org/apiv2/search/text/'

# categoria: (buscas, duração mín, duração máx). Nomes batem com os eventos SOUND das cenas.
CATEGORIAS = {
    'pop':       (['pop', 'bubble pop', 'mouth pop'], 0.03, 0.5),
    'pop_soft':  (['soft pop', 'cute pop ui'], 0.03, 0.6),
    'click':     (['ui click', 'button click'], 0.01, 0.35),
    'tick':      (['tick ui', 'clock tick'], 0.01, 0.3),
    'ding':      (['notification', 'message notification', 'ding'], 0.15, 2.0),
    'whoosh':    (['whoosh', 'swoosh'], 0.25, 1.3),
    'whip':      (['swish fast', 'whip swish', 'swish'], 0.08, 0.5),
    'whoosh_up': (['whoosh rise', 'swoosh up', 'reverse whoosh'], 0.3, 1.5),
    'boom':      (['cinematic boom', 'boom impact', 'sub drop'], 0.6, 4.5),
    'impact':    (['punchy impact', 'hit impact', 'punch hit'], 0.1, 1.6),
    'land':      (['soft thud', 'thump', 'body fall soft'], 0.05, 0.9),
    'hop':       (['boing', 'cartoon jump', 'cartoon bounce'], 0.1, 0.9),
    'blink':     (['cartoon blink', 'tiny squeak', 'blink'], 0.03, 0.35),
    'breath':    (['sigh', 'breath out'], 0.3, 2.2),
    'riser':     (['riser', 'uplifter', 'tension riser'], 1.0, 6.0),
    'typing':    (['keyboard typing', 'typing fast'], 0.5, 4.0),
    'sparkle':   (['sparkle', 'magic shimmer', 'twinkle'], 0.3, 3.0),
    'stinger':   (['logo reveal', 'logo sting', 'stinger'], 0.8, 5.0),
    'trilha':    (['upbeat loop', 'electronic groove loop', 'funky loop', 'pop beat loop'], 8.0, 150.0),
}
# palavras que tiram um resultado da categoria (achadas na prática: busca por texto traz parentes errados)
NAO = {'*': ['gun', 'pistol', 'scream', 'fart', 'fail', 'awkward', 'horror', 'trumpet', 'wah', 'jumpscare'],
       'boom': ['punch', 'boxing'], 'impact': ['whip', 'swish'], 'stinger': ['piano'],
       'trilha': ['bpm.wav', 'drumroll'], 'whoosh': ['chop'], 'tick': ['ambiance']}


def api(query, dmin, dmax, n):
    filt = f'license:"Creative Commons 0" duration:[{dmin} TO {dmax}] avg_rating:[3.5 TO *]'
    q = urllib.parse.urlencode({'query': query, 'filter': filt, 'sort': 'downloads_desc', 'page_size': n,
                                'fields': 'id,name,username,license,duration,previews,avg_rating,num_downloads,tags'})
    key = os.environ.get('FREESOUND_KEY', 'proxy-injected')   # na nuvem o proxy troca pelo valor real
    req = urllib.request.Request(f'{API}?{q}', headers={'Authorization': f'Token {key}',
                                                        'User-Agent': 'video-skill/1.0'})
    return json.load(urllib.request.urlopen(req, timeout=30))['results']


def converter(src, dst, trilha=False):
    af = [] if trilha else ['-af', 'silenceremove=start_periods=1:start_threshold=-48dB,'
                                   'areverse,silenceremove=start_periods=1:start_threshold=-60dB,areverse']
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, *af, '-ar', '48000', '-ac', '2', dst], check=True)


def carregar_index(pasta):
    p = os.path.join(pasta, 'index.json')
    return json.load(open(p)) if os.path.exists(p) else []


def salvar_index(pasta, idx):
    json.dump(idx, open(os.path.join(pasta, 'index.json'), 'w'), ensure_ascii=False, indent=1)
    with open(os.path.join(pasta, 'CREDITOS.md'), 'w') as f:
        f.write('# Sons da biblioteca\n\nCC0 (domínio público): uso comercial livre, crédito não obrigatório.\n'
                'Origem: freesound.org (exceto os importados).\n\n| categoria | arquivo | nome | autor | licença | link |\n'
                '|---|---|---|---|---|---|\n')
        for s in sorted(idx, key=lambda s: (s['cat'], s['file'])):
            f.write(f"| {s['cat']} | {s['file']} | {s['name']} | {s.get('author', '')} | {s['license']} | {s.get('url', '')} |\n")


def baixar(pasta, por, so=None):
    idx = carregar_index(pasta)
    tem = {s['id'] for s in idx}
    bp = os.path.join(pasta, 'removidos.json')
    banidos = set(json.load(open(bp))) if os.path.exists(bp) else set()
    tmp = os.path.join(pasta, '_tmp'); os.makedirs(tmp, exist_ok=True)
    for cat, (buscas, dmin, dmax) in CATEGORIAS.items():
        if so and cat not in so:
            continue
        alvo = por if cat != 'trilha' else max(por, 8)
        atuais = [s for s in idx if s['cat'] == cat]
        if len(atuais) >= alvo:
            print(f'{cat}: já tem {len(atuais)}'); continue
        cand, autores = [], {}
        for q in buscas:
            try:
                cand += api(q, dmin, dmax, 15)
            except Exception as e:
                print(f'  busca "{q}" falhou: {e}')
        cand.sort(key=lambda r: -r['num_downloads'])
        for s in atuais:
            autores[s.get('author')] = autores.get(s.get('author'), 0) + 1
        os.makedirs(os.path.join(pasta, cat), exist_ok=True)
        for r in cand:
            if len(atuais) >= alvo:
                break
            sid = f"fs{r['id']}"
            if sid in tem or sid in banidos or autores.get(r['username'], 0) >= 2:   # variedade: máx. 2 por autor
                continue
            nome = r['name'].lower()
            if r['duration'] < 0.03 or any(w in nome for w in NAO['*'] + NAO.get(cat, [])):
                continue
            mp3 = os.path.join(tmp, f'{sid}.mp3')
            try:
                urllib.request.urlretrieve(r['previews']['preview-hq-mp3'], mp3)
                if cat == 'trilha':          # música: guarda o mp3 como veio (flac só incharia)
                    rel = f'{cat}/{sid}.mp3'; shutil.copy(mp3, os.path.join(pasta, rel))
                else:
                    rel = f'{cat}/{sid}.flac'; converter(mp3, os.path.join(pasta, rel))
            except Exception as e:
                print(f'  {sid} falhou: {e}'); continue
            s = {'id': sid, 'cat': cat, 'file': rel, 'name': r['name'], 'author': r['username'],
                 'license': 'CC0', 'url': f"https://freesound.org/s/{r['id']}/",
                 'duration': round(r['duration'], 3), 'downloads': r['num_downloads']}
            idx.append(s); atuais.append(s); tem.add(sid)
            autores[r['username']] = autores.get(r['username'], 0) + 1
        print(f'{cat}: {len(atuais)} sons')
        salvar_index(pasta, idx)
    shutil.rmtree(tmp, ignore_errors=True)
    salvar_index(pasta, idx)


def remover(pasta, ids):
    """Tira sons da biblioteca (e não baixa de novo). Use quando um som não combinar: python3 sons.py remover fs123"""
    idx = carregar_index(pasta)
    bp = os.path.join(pasta, 'removidos.json')
    ban = set(json.load(open(bp))) if os.path.exists(bp) else set()
    for s in [s for s in idx if s['id'] in ids]:
        try: os.remove(os.path.join(pasta, s['file']))
        except FileNotFoundError: pass
    ban |= set(ids)
    json.dump(sorted(ban), open(bp, 'w'))
    salvar_index(pasta, [s for s in idx if s['id'] not in ids])
    print('removidos:', ', '.join(ids))


def importar(pasta, origem, cat):
    """Seus próprios sons (ex.: Sonniss GDC Bundle, gravações suas). Você garante a licença."""
    idx = carregar_index(pasta)
    os.makedirs(os.path.join(pasta, cat), exist_ok=True)
    for f in sorted(glob.glob(os.path.join(origem, '*'))):
        if not f.lower().endswith(('.wav', '.mp3', '.flac', '.ogg', '.aif', '.aiff', '.m4a')):
            continue
        base = os.path.splitext(os.path.basename(f))[0]
        sid = 'imp_' + ''.join(c if c.isalnum() else '_' for c in base)[:60]
        rel = f'{cat}/{sid}.flac'
        converter(f, os.path.join(pasta, rel), cat == 'trilha')
        idx = [s for s in idx if s['id'] != sid]
        idx.append({'id': sid, 'cat': cat, 'file': rel, 'name': base, 'license': 'importado (licença sua)'})
    salvar_index(pasta, idx)
    print(f'{cat}: importado de {origem}')


if __name__ == '__main__':
    a = sys.argv[1:]
    opt = lambda k, d=None: a[a.index(k) + 1] if k in a else d
    pasta = os.path.abspath(opt('--pasta', PASTA))
    os.makedirs(pasta, exist_ok=True)
    cmd = a[0] if a else 'listar'
    if cmd == 'baixar':
        so = opt('--so'); baixar(pasta, int(opt('--por', 6)), so.split(',') if so else None)
    elif cmd == 'remover':
        remover(pasta, a[1:])
    elif cmd == 'importar':
        importar(pasta, a[1], a[2])
    else:
        from collections import Counter
        idx = carregar_index(pasta)
        for c, n in sorted(Counter(s['cat'] for s in idx).items()):
            print(f'{c:10s} {n}')
        print(f'total {len(idx)} sons em {pasta}')
