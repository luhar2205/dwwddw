"""audio.py - efeitos e trilha. Usa a BIBLIOTECA DE SONS REAIS (assets/sons, CC0, montada pelo sons.py);
o que faltar nela é sintetizado (NumPy/SciPy). Custo zero.

Uso (normalmente chamado pelo montar.py):
  python3 audio.py eventos.json saida.wav --dur 12.0 --drop 6.84 --end 11.88 [--music arquivo.mp3]

eventos.json = [["pop", 2.0, -0.3], ["boom", 6.84, 0], ...]   (nome, segundos, pan -1..1)
Regras do método:
  - um som curto para cada ação (cartão, pulo, texto)
  - o momento mais forte da música cai junto com a explosão (--drop)
  - a trilha termina numa batida, junto com o último elemento (--end), sem fade longo
  - volume final -14 LUFS (feito no montar.py com ffmpeg loudnorm)
Trilha, nesta ordem: --music ARQUIVO (faixa sua/livre) > --trilha ID (da biblioteca) > a 1ª trilha
da biblioteca > trilha sintetizada. Com --bpm (a grade da cena), a faixa é esticada (até ±15%) para
cair no tempo das animações e uma batida forte é alinhada ao drop.
--sintetico: ignora a biblioteca.  --sem-pausa: música contínua (sem o silêncio antes do drop).
"""
import sys, os, json, math, subprocess
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
rng = np.random.default_rng(7)


# ------------------------------------------------------------------ utilidades
def n_(sec): return int(round(sec * SR))
def tt(dur): return np.arange(n_(dur)) / SR
def noise(dur, seed=0): return np.random.default_rng(seed).normal(size=n_(dur))
def bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, min(hi, SR / 2 - 200)], 'band', fs=SR, output='sos'), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x)


def env(dur, a=0.005, d=0.1, curve=4.0):
    t = tt(dur)
    e = np.minimum(t / max(a, 1e-4), 1.0) * np.exp(-np.maximum(t - a, 0) / d)
    return e


def sweep(f0, f1, dur, kind='exp'):
    t = tt(dur)
    f = f0 * (f1 / f0) ** (t / dur) if kind == 'exp' else f0 + (f1 - f0) * t / dur
    return np.sin(2 * np.pi * np.cumsum(f) / SR)


def sweep_bp(x, f0, f1, q=0.6, blocks=64):
    """filtro passa-banda que varre de f0 a f1 (whoosh, riser)"""
    out = np.zeros_like(x); L = len(x); B = L // blocks + 1
    for i in range(blocks):
        s, e = i * B, min((i + 1) * B + 512, L)
        if s >= L: break
        f = f0 * (f1 / f0) ** (i / blocks)
        seg = bp(x[max(s - 512, 0):e], f * (1 - q / 2), f * (1 + q / 2))
        seg = seg[(s - max(s - 512, 0)):]
        w = np.ones(e - s)
        out[s:e] += seg[:e - s] * w
    return out


# ------------------------------------------------------------------ efeitos
def sfx_pop(g=1.0):
    """'single soft cute bubble pop UI notification, short, clean, dry'"""
    d = 0.09
    s = sweep(520 * (1 + 0.15 * rng.random()), 1500, d) * env(d, 0.002, 0.028)
    click = hp(noise(0.004, int(rng.integers(1e6))), 2000) * 0.25
    s[:len(click)] += click
    return s * 0.9 * g


def sfx_pop_soft(): return lp(sfx_pop(0.8), 3000)


def sfx_whoosh(dur=0.45, f0=300, f1=4000, g=1.0, seed=3):
    x = noise(dur, seed)
    x = sweep_bp(x, f0, f1, q=0.9)
    t = tt(dur); e = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2
    return x * e * 0.9 * g


def sfx_whip(): return sfx_whoosh(0.32, 600, 6000, 1.1, 11)
def sfx_whip_tail(): return sfx_whoosh(0.35, 5000, 500, 0.7, 12)
def sfx_whoosh_up(): return sfx_whoosh(0.22, 400, 3500, 0.8, 13)


def sfx_boom():
    d = 1.6; t = tt(d)
    sub = np.sin(2 * np.pi * np.cumsum(38 + 50 * np.exp(-t / 0.08)) / SR) * env(d, 0.002, 0.55)
    crack = lp(noise(d, 21), 2500) * env(d, 0.001, 0.07) * 0.9
    air = bp(noise(d, 22), 150, 900) * env(d, 0.01, 0.35) * 0.5
    return np.tanh(1.6 * (sub * 1.1 + crack + air)) * 0.95


def sfx_land():
    d = 0.35; t = tt(d)
    thump = np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t / 0.03)) / SR) * env(d, 0.001, 0.09)
    fluff = bp(noise(d, 31), 300, 2500) * env(d, 0.002, 0.05) * 0.35
    return (thump + fluff) * 0.8


def sfx_hop():
    d = 0.18; t = tt(d)
    return (np.sin(2 * np.pi * np.cumsum(140 + 80 * np.exp(-t / 0.02)) / SR) * env(d, 0.001, 0.05)
            + bp(noise(d, 41), 500, 3000) * env(d, 0.001, 0.02) * 0.2) * 0.45


def sfx_blink():
    d = 0.08
    return bp(noise(d, 51), 1500, 5000) * env(d, 0.002, 0.012) * 0.18


def sfx_breath():
    d = 2.0; t = tt(d)
    e = (np.sin(2 * np.pi * 0.45 * t - 1.2) * 0.5 + 0.5) ** 2
    return bp(noise(d, 61), 250, 1200) * e * 0.06


def sfx_riser(dur=1.2):
    x = sweep_bp(noise(dur, 71), 200, 6000, q=0.5) * 0.6
    t = tt(dur)
    tone = sweep(110, 880, dur) * 0.25
    return (x + tone) * (t / dur) ** 2


def sfx_chord():
    return pad([57, 64, 69, 73, 76], 2.6, 0.32)     # Lá maior aberto


def sfx_end_hit():
    d = 1.2; t = tt(d)
    body = np.sin(2 * np.pi * np.cumsum(45 + 40 * np.exp(-t / 0.05)) / SR) * env(d, 0.001, 0.3)
    bell = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((880, 0.3), (1320, 0.15), (1760, 0.08))) * env(d, 0.001, 0.4)
    return np.tanh(1.3 * (body + bell)) * 0.85


# ------------------------------------------------------------------ trilha gerada
def mtof(m): return 440 * 2 ** ((m - 69) / 12)


def pad(notes, dur, g=0.3, att=0.08):
    t = tt(dur); s = 0
    for m in notes:
        f = mtof(m)
        for det in (-0.08, 0.0, 0.07):
            s = s + np.sin(2 * np.pi * f * (1 + det / 100 * 12 / 12) * t + rng.random() * 6) * 0.33
        s = s + 0.12 * np.sin(4 * np.pi * f * t)
    s = lp(s, 2600) * np.minimum(t / att, 1) * np.exp(-t / (dur * 0.7))
    return s * g / max(len(notes), 1)


def pluck(m, dur=0.35, g=0.25):
    t = tt(dur); f = mtof(m)
    s = (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(4 * np.pi * f * t) + 0.15 * np.sin(6 * np.pi * f * t))
    return lp(s, 3500) * env(dur, 0.002, 0.11) * g


def kick(g=0.9):
    d = 0.4; t = tt(d)
    return np.sin(2 * np.pi * np.cumsum(45 + 110 * np.exp(-t / 0.035)) / SR) * env(d, 0.001, 0.16) * g


def hat(g=0.12):
    d = 0.06
    return hp(noise(d, int(rng.integers(1e6))), 7000) * env(d, 0.001, 0.015) * g


def snare(g=0.35):
    d = 0.25; t = tt(d)
    return (bp(noise(d, int(rng.integers(1e6))), 1200, 7000) * env(d, 0.001, 0.07)
            + np.sin(2 * np.pi * 190 * t) * env(d, 0.001, 0.05) * 0.5) * g


def music(dur, drop, end, start=2.0):
    """Trilha que obedece ao roteiro: entra calma, acumula, corta no silêncio, explode no drop,
    termina numa batida em `end`. BPM escolhido para que drop e end caiam no tempo."""
    beats_after = max(4, round((end - drop) / 0.5))
    beat = (end - drop) / beats_after
    bpm = 60 / beat
    out = np.zeros(n_(dur) + SR)
    def put(x, sec, g=1.0):
        i = n_(sec)
        if i < 0 or i >= len(out): return
        e = min(len(out), i + len(x)); out[i:e] += x[:e - i] * g
    prog = [[57, 61, 64], [54, 57, 61], [50, 54, 57], [52, 56, 59]]    # A  F#m  D  E
    silence0 = drop - 0.64                                             # silêncio antes do impacto
    k = 0
    tb = drop - beat * math.floor((drop - start) / beat)
    while tb < silence0 - 1e-6:                                        # CALMA -> ACÚMULO
        pos = (tb - start) / (silence0 - start)
        ch = prog[(k // 4) % 4]
        if k % 4 == 0: put(pad(ch, beat * 4.2, 0.22 + 0.2 * pos), tb)
        put(pluck(ch[k % 3] + 12, g=0.12 + 0.12 * pos), tb)
        if pos > 0.35: put(pluck(ch[(k + 1) % 3] + 24, 0.25, 0.07 + 0.08 * pos), tb + beat / 2)
        if pos > 0.5: put(kick(0.4 + 0.4 * pos), tb)
        if pos > 0.7:
            for j in range(2): put(hat(0.08), tb + j * beat / 2)
        if pos > 0.85:                                                 # rufada para o caos
            for j in range(4): put(snare(0.08 + 0.2 * pos * j / 4), tb + j * beat / 4)
        tb += beat; k += 1
    # DROP e respiro
    for b in range(beats_after):
        tb = drop + b * beat
        ch = prog[(b // 4) % 4]
        if b % 4 == 0: put(pad([n + 12 for n in ch] + [ch[0]], beat * 4.2, 0.5), tb)
        put(kick(1.0), tb)
        if b % 2 == 1: put(snare(0.4), tb)
        put(hat(0.1), tb + beat / 2)
        put(pluck(ch[b % 3] + 24, 0.3, 0.12), tb)
        put(pluck(ch[(b + 2) % 3] + 12, 0.3, 0.1), tb + beat / 2)
    # batida final: acorde curto + grave, corta seco (sem cauda depois do vídeo)
    put(pad([45, 57, 64, 69, 73], 0.6, 0.6, att=0.005), end)
    put(kick(1.1), end)
    out = out[:n_(dur)]
    tail = n_(0.04)
    out[-tail:] *= np.linspace(1, 0, tail)
    return out, bpm


# ------------------------------------------------------------------ música externa (opcional)
def load_audio(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def strongest_hit(x):
    """Momento mais forte: maior salto de energia nos graves (onde a música 'explode')."""
    lo = lp(x, 180)
    hop = SR // 100
    e = np.sqrt(np.add.reduceat(lo ** 2, np.arange(0, len(lo), hop)) / hop)
    flux = np.maximum(np.diff(np.convolve(e, np.ones(4) / 4, 'same')), 0)
    win = np.convolve(e, np.ones(50) / 50, 'same')       # sustenta energia depois do ataque
    score = flux[:-1] * win[1:len(flux)]
    return (np.argmax(score) + 1) * hop / SR


def fit_music(path, dur, drop, end, bpm=None):
    x = load_audio(path)
    if bpm:
        b0 = tempo_bpm(x)
        cand = [b0 / 2, b0, b0 * 2]
        b0 = min(cand, key=lambda b: abs(math.log(bpm / b)))
        fator = bpm / b0
        if 0.85 < fator < 1.18 and abs(fator - 1) > 0.005:
            x = esticar(path, fator)
            print(f'música: {b0:.1f} BPM -> esticada para {bpm:.1f} BPM (grade da cena)')
        else:
            print(f'música: {b0:.1f} BPM (cena {bpm:.1f}); diferença grande, sem esticar')
    while len(x) < n_(dur) * 1.5:                    # faixa curta (loop): repete
        x = np.concatenate([x, x])
    hit = strongest_hit(x)
    off = hit - drop                       # quanto cortar do começo da música
    if off < 0:
        # o ataque vem cedo demais na faixa: em vez de silêncio no começo, usa a faixa repetida
        # deslocada por compassos inteiros (4 batidas) -> a fase da batida continua certa
        compasso = 4 * 60 / (bpm or tempo_bpm(x))
        L = len(x) / SR
        x = np.concatenate([x, x, x])
        off = hit + L - drop
        off -= math.floor((off - 0) / compasso) * compasso if off > compasso else 0
        if off < 0: off += math.ceil(-off / compasso) * compasso
    y = x[n_(off):n_(off) + n_(dur)]
    y = np.pad(y, (0, max(0, n_(dur) - len(y))))
    cut = n_(end + 0.06)                    # termina na batida, corte rápido
    if cut < len(y):
        y[cut:] = 0
        f = n_(0.06); y[cut - f:cut] *= np.linspace(1, 0, f)
    print(f'música: ataque mais forte em {hit:.2f}s da faixa -> alinhado em {drop:.2f}s do vídeo')
    return y / (np.abs(y).max() + 1e-9) * 0.7


def tempo_bpm(x):
    """BPM aproximado (autocorrelação do fluxo de energia), entre 70 e 180."""
    hop = SR // 200
    e = np.sqrt(np.add.reduceat(hp(x, 60) ** 2, np.arange(0, len(x), hop)) / hop)
    f = np.maximum(np.diff(np.log(e + 1e-6)), 0); f -= f.mean()
    ac = np.correlate(f, f, 'full')[len(f) - 1:]
    lags = np.arange(len(ac)) / 200
    ok = (lags > 60 / 180) & (lags < 60 / 70)
    lag = lags[ok][np.argmax(ac[ok])]
    return 60 / lag


def esticar(path, fator):
    """Muda o andamento sem mudar o tom (ffmpeg atempo)."""
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-af', f'atempo={fator:.5f}', '-f', 'f32le',
                          '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


# ------------------------------------------------------------------ biblioteca de sons reais
LIB = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'sons'))
# evento da cena -> categoria da biblioteca
ALIAS = {'whip_tail': 'whoosh', 'chord': 'stinger', 'end_hit': 'impact', 'swish': 'whip', 'notif': 'ding',
         'texto': 'pop_soft', 'letra': 'tick', 'cartao': 'pop'}
# ganho por categoria (os arquivos chegam com o pico normalizado)
GANHO = {'pop': .5, 'pop_soft': .45, 'click': .45, 'tick': .35, 'ding': .45, 'whoosh': .55, 'whip': .6,
         'whoosh_up': .55, 'boom': .95, 'impact': .75, 'land': .55, 'hop': .45, 'blink': .35, 'breath': .35,
         'riser': .5, 'typing': .3, 'sparkle': .4, 'stinger': .7}


class Biblioteca:
    def __init__(self, pasta=LIB):
        p = os.path.join(pasta, 'index.json')
        self.pasta, self.cache, self.vez = pasta, {}, {}
        self.idx = json.load(open(p)) if os.path.exists(p) else []

    def tem(self, cat):
        return any(s['cat'] == cat for s in self.idx)

    def sons(self, cat):
        return sorted([s for s in self.idx if s['cat'] == cat], key=lambda s: -s.get('downloads', 0))

    def pegar(self, nome):
        """Próxima variação da categoria (alterna para não repetir o mesmo arquivo)."""
        cat = ALIAS.get(nome, nome)
        ss = self.sons(cat)
        if not ss:
            return None, cat
        k = self.vez.get(cat, 0); self.vez[cat] = k + 1
        s = ss[k % len(ss)]
        if s['file'] not in self.cache:
            x = load_audio(os.path.join(self.pasta, s['file']))
            self.cache[s['file']] = x / (np.abs(x).max() + 1e-9)
        return self.cache[s['file']], cat

    def trilha(self, ident=None):
        ss = self.sons('trilha')
        if ident:
            ss = [s for s in ss if s['id'] == ident or ident.lower() in s['name'].lower()] or ss
        else:                       # padrão: faixa completa (loops curtos soam repetitivos)
            ss = sorted(ss, key=lambda s: (s.get('duration', 0) < 20, -s.get('downloads', 0)))
        return os.path.join(self.pasta, ss[0]['file']) if ss else None


# ------------------------------------------------------------------ mixagem
SFX = {k[4:]: v for k, v in globals().items() if k.startswith('sfx_')}


def mix(events, dur, drop, end, music_path=None, bpm=None, trilha=None, sintetico=False, pausa=True):
    lib = Biblioteca() if not sintetico else Biblioteca('/nao/existe')
    L = np.zeros(n_(dur)); R = np.zeros(n_(dur))
    def put(x, sec, pan=0.0, g=1.0):
        i = n_(sec)
        if i >= len(L): return
        x = x[:len(L) - i]
        a = (pan + 1) * math.pi / 4
        L[i:i + len(x)] += x * math.cos(a) * g * 1.41
        R[i:i + len(x)] += x * math.sin(a) * g * 1.41
    music_path = music_path or lib.trilha(trilha)
    if music_path:
        print('trilha:', os.path.basename(music_path))
        mus = fit_music(music_path, dur, drop, end, bpm)
    else:
        mus, bpm = music(dur, drop, end)
        print(f'trilha gerada: {bpm:.1f} BPM, drop em {drop:.2f}s, final em {end:.2f}s')
    # silêncio antes do impacto (música some), volta no drop
    t = np.arange(len(mus)) / SR
    duck = 1 - 0.92 * ((t > drop - 0.62) & (t < drop - 0.005)) if pausa else np.ones_like(t)
    put(mus * duck, 0, 0, 0.55)
    usados, sint = {}, set()
    for name, sec, pan in events:
        if name == 'cut': continue
        x, cat = lib.pegar(name)
        if x is not None:
            if name == 'riser':     # riser real: o FIM do arquivo (o pico) cai no fim pedido
                fim = pan; x = x[-n_(max(0.3, fim - sec + 0.4)):]
                f = min(len(x), n_(0.15)); x = x.copy(); x[:f] *= np.linspace(0, 1, f)
                put(x, fim - len(x) / SR, 0, GANHO['riser']); usados[cat] = usados.get(cat, 0) + 1; continue
            g = GANHO.get(cat, 0.5) * (0.92 + 0.16 * rng.random())       # humaniza o volume
            put(x, sec, pan * 0.6, g); usados[cat] = usados.get(cat, 0) + 1; continue
        if name == 'riser':        # riser: de sec até pan (fim)
            put(sfx_riser(max(0.3, pan - sec)), sec, 0, 0.5); sint.add(name); continue
        fn = SFX.get(name)
        if fn is None:
            print('som desconhecido:', name); continue
        put(fn(), sec, pan * 0.6, 0.8); sint.add(name)
    print('sons reais:', ', '.join(f'{k}×{v}' for k, v in sorted(usados.items())) or '-')
    if sint: print('sintetizados (faltam na biblioteca):', ', '.join(sorted(sint)))
    st = np.stack([L, R], -1)
    st = st / (np.abs(st).max() + 1e-9) * 0.89
    return st


def write_wav(path, st):
    import wave
    pcm = (np.clip(st, -1, 1) * 32767).astype('<i2')
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


if __name__ == '__main__':
    a = sys.argv[1:]
    ev = json.load(open(a[0])); out = a[1]
    g = lambda k, d=None: float(a[a.index(k) + 1]) if k in a else d
    o = lambda k: a[a.index(k) + 1] if k in a else None
    st = mix(ev, g('--dur'), g('--drop'), g('--end'), o('--music'), g('--bpm'), o('--trilha'),
             '--sintetico' in a, '--sem-pausa' not in a)
    write_wav(out, st)
    print('->', out)
