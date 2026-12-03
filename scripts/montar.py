"""montar.py - junta planos + fundo + som e gera o MP4 final (FFmpeg, -14 LUFS).

  python3 montar.py --plano quadros_A --plano quadros_B --out video.mp4
                    [--music faixa.mp3 | --trilha ID] [--sintetico] [--sem-pausa]
                    [--size 1080x1920] [--crf 17] [--sombra 0.5]

- Planos com fundo transparente recebem a cor de fundo por quadro (meta.json 'bg'):
  trocar a cor do fundo NÃO exige refazer o 3D.
- Eventos de som de cada plano (meta.json 'sound') são deslocados pelo início do plano.
- drop = primeiro 'boom'; final = 'end_hit' (ou o fim do vídeo).
"""
import sys, os, json, subprocess, shutil, glob, re
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def opt(a, k, d=None):
    return a[a.index(k) + 1] if k in a else d


def loudnorm(src, dst, target=-14.0, tp=-1.0):
    """Normalização em duas passadas (medir, depois aplicar) para -14 LUFS."""
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', src, '-af',
                        f'loudnorm=I={target}:TP={tp}:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True)
    m = json.loads(re.findall(r'\{[^{}]*\}', r.stderr)[-1])
    f = (f"loudnorm=I={target}:TP={tp}:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
         f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f, '-ar', '48000', dst], check=True)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', dst, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)
    if I and abs(float(I[-1]) - target) > 0.5:          # loudnorm linear às vezes erra: ajuste fino de ganho
        g = target - float(I[-1])
        tmp = dst + '.g.wav'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', dst, '-af', f'volume={g:.2f}dB,alimiter=limit=0.89:level=false',
                        tmp], check=True)
        os.replace(tmp, dst)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', dst, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                           capture_output=True, text=True)
        I = re.findall(r'I:\s+(-?[\d.]+) LUFS', r.stderr)
    print(f'volume final: {I[-1] if I else "?"} LUFS (alvo {target})')


def main():
    a = sys.argv[1:]
    planos = [a[i + 1] for i, x in enumerate(a) if x == '--plano']
    out = opt(a, '--out', 'video.mp4')
    size = opt(a, '--size')
    shadow = float(opt(a, '--sombra', 0.5))   # 0 = sem sombra, 1 = como renderizou
    work = out + '_tmp'
    shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
    events, offset, k, fps, bpm, sem_pausa = [], 0.0, 0, None, None, False
    for d in planos:
        meta = json.load(open(os.path.join(d, 'meta.json')))
        fps = fps or meta['fps']
        bpm = bpm or meta.get('bpm')
        if meta.get('pausa') is False: sem_pausa = True
        f0, f1 = meta['frames']
        bg = meta.get('bg')
        for f in range(f0, f1 + 1):
            p = os.path.join(d, f'{f:04d}.png')
            if not os.path.exists(p):
                sys.exit(f'faltando {p} (render incompleto)')
            im = Image.open(p)
            if im.mode == 'RGBA':
                # sombra do chão (shadow catcher = pixel preto semi-transparente): suaviza sem refazer o 3D
                arr = np.asarray(im).astype(np.float32)
                sh = (arr[..., :3].max(-1) < 10) & (arr[..., 3] < 250)
                arr[..., 3] = np.where(sh, arr[..., 3] * shadow, arr[..., 3])
                im = Image.fromarray(arr.astype(np.uint8), 'RGBA')
                c = bg[f - f0] if bg else (0.93, 0.95, 0.94)
                base = Image.new('RGBA', im.size, tuple(int(255 * x) for x in c) + (255,))
                base.alpha_composite(im); im = base
            k += 1
            im.convert('RGB').save(os.path.join(work, f'{k:05d}.png'), compress_level=1)
        for name, sec, pan in meta.get('sound', []):
            # 'riser' guarda o fim no 3º campo (tempo), os outros guardam pan
            events.append([name, sec + offset, pan + offset if name == 'riser' else pan])
        offset += (f1 - f0 + 1) / fps
    dur = offset
    booms = [e[1] for e in events if e[0] == 'boom']
    ends = [e[1] for e in events if e[0] == 'end_hit']
    drop = booms[0] if booms else dur * 0.6
    end = ends[-1] if ends else dur - 0.1
    json.dump(events, open(os.path.join(work, 'eventos.json'), 'w'))
    cmd = [sys.executable, os.path.join(HERE, 'audio.py'), os.path.join(work, 'eventos.json'),
           os.path.join(work, 'mix.wav'), '--dur', str(dur), '--drop', str(drop), '--end', str(end)]
    for o in ('--music', '--trilha', '--bpm'):
        if opt(a, o): cmd += [o, opt(a, o)]
    if not opt(a, '--bpm') and bpm: cmd += ['--bpm', str(bpm)]
    cmd += [o for o in ('--sintetico', '--sem-pausa') if o in a]
    if sem_pausa and '--sem-pausa' not in cmd: cmd.append('--sem-pausa')
    subprocess.run(cmd, check=True)
    loudnorm(os.path.join(work, 'mix.wav'), os.path.join(work, 'mix_14.wav'))
    vf = []
    if size:
        w, h = size.split('x'); vf.append(f'scale={w}:{h}:flags=lanczos')
    vf.append('format=yuv420p')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(fps), '-i', os.path.join(work, '%05d.png'),
                    '-i', os.path.join(work, 'mix_14.wav'), '-vf', ','.join(vf),
                    '-c:v', 'libx264', '-preset', 'slow', '-crf', opt(a, '--crf', '17'), '-pix_fmt', 'yuv420p',
                    '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                    '-c:a', 'aac', '-b:a', '256k', '-shortest', '-movflags', '+faststart', out], check=True)
    print(f'vídeo -> {out}  ({dur:.2f}s, {k} quadros, {fps} fps, drop {drop:.2f}s, final {end:.2f}s)')
    print(f'quadros compostos em {work}/ (use no qc.py)')


if __name__ == '__main__':
    main()
