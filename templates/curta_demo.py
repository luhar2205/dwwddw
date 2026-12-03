"""Curta de demonstração (plano A): mascote x avalanche de pedidos.

ROTEIRO (30 fps, 9:16). Uma emoção por cena. Ritmo: calma, acúmulo, caos, silêncio, impacto, respiro.
 tempo      sente      câmera (motivo)                       tela                    som
 0.0-2.0    sono       colada no rosto e recua (curiosidade)  mascote dormindo        respiração, silêncio
 2.0-2.6    susto      parada quase, drift                    1º pedido aparece       pop
 2.6-5.0    atenção    gira devagar (profundidade)            pedidos chegando        pop por cartão, música entra
 5.0-6.2    pânico     aproxima aos poucos (pressão)          avalanche               pops em cascata, riser
 6.2-6.8    decisão    quase parada (silêncio antes)          amassa, olhos firmes    corte seco
 6.8-7.6    impacto    avança rápido (impacto)                pulo, cartões explodem  BOOM = drop da música
 7.6-8.1    respiro    drift                                  piscada lenta           —
 8.1-8.5    troca      chicote com borrão (energia)           —                       whoosh
Plano B (logo_vidro.py) continua com o chicote.

Uso direto: python3 curta_demo.py  (constrói e salva .blend)  — o render é feito por render.py
"""
import math, os, sys, json
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
sys.path.insert(0, HERE)
import kit, mascote

FPS = 30
DUR = 8.5
CARDS_DIR = os.environ.get('CARDS_DIR', '/home/user/demo/cards')
COLOR = os.environ.get('BRAND_COLOR', '#2FCB6A')

# momentos-chave para a prévia lado a lado (segundos) e para o som
MOMENTS = {'sono': 0.6, 'acorda': 2.3, 'atencao': 4.0, 'panico': 5.8, 'decisao': 6.6,
           'impacto': 6.95, 'pouso': 7.35, 'piscada': 7.85, 'chicote': 8.35}
# eventos de som (gerados junto com a animação, mesma fonte de verdade)
SOUND = []


def build(fur_count=160_000):
    kit.reset()
    tl = kit.Timeline(DUR, FPS)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, tl.N
    kit.world((0.92, 0.94, 0.95, 1), 0.9)

    m = mascote.build(COLOR, fur_count=fur_count)
    H = m['height']
    # chão que só recebe sombra (fundo transparente -> cor do fundo trocada na pós sem refazer o 3D)
    floor = kit.mesh_obj('chao', [(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [(0, 1, 2, 3)],
                         mats=[kit.mat_plastic((0.8, 0.8, 0.8, 1), 0.7)])
    floor.is_shadow_catcher = True

    t = tl.t
    # ---------------------------------------------------------------- MASCOTE
    # olhos: abertura 0.08 = fechado; abrem no susto com mola; arregalam no pânico; firmes na decisão
    open_ = tl.spring(tl.step((0, 0.07), (2.12, 1.0), (5.0, 1.0), (6.25, 0.55), (6.85, 1.15), (7.4, 1.0)), hz=5, z=0.45)
    size = tl.spring(tl.step((0, 1.0), (5.0, 1.22), (6.25, 0.95), (6.85, 1.0)), hz=4, z=0.4)
    # piscada lenta depois do caos (a pausa dá força a ela)
    blink = 1 - 0.93 * np.exp(-((t - 7.85) / 0.07) ** 2)
    # respiração no sono
    breathe = 1 + 0.025 * np.sin(2 * math.pi * 0.45 * t) * tl.window(-1, 2.1)
    eye_z = np.clip(open_ * blink, 0.05, 1.4) * size
    for e in (m['eye_L'], m['eye_R']):
        tl.bake(e, 'scale', np.stack([size, eye_z, size], -1))   # eixo Y local do olho = vertical

    # alvos do olhar (azimute em graus): OLHOS primeiro, CORPO 4 quadros depois, com preparação
    look_keys = [(0, 0), (2.25, -38), (3.05, 30), (3.7, -20), (4.2, 42), (4.65, -45), (5.1, 15),
                 (5.4, -30), (5.65, 25), (5.9, -10), (6.2, 0)]
    look = tl.step(*look_keys)
    eye_look = tl.spring(look, hz=7, z=0.55)                      # olho: rápido
    body_look = tl.spring(tl.delay(look, 4) * 0.85, hz=2.2, z=0.32)  # corpo: atrasado, passa do ponto e volta
    # preparação: antes de cada virada grande, gira um pouco ao contrário
    antic = np.zeros(tl.n)
    for (t0, a0), (t1, a1) in zip(look_keys, look_keys[1:]):
        antic += -0.12 * (a1 - a0) * np.exp(-((t - (t1 + 0.04)) / 0.05) ** 2)
    yaw = np.radians(body_look + antic)
    m['eyes'].rotation_mode = 'XYZ'
    tl.bake(m['eyes'], 'rotation_euler', np.stack([np.zeros(tl.n), np.zeros(tl.n),
                                                   np.radians(np.clip(eye_look - body_look, -14, 14))], -1))
    # pânico: pulinhos nervosos; decisão: amassa fundo; impacto: pula alto; pouso: amassa e acomoda
    hops = np.zeros(tl.n)
    for th in (5.05, 5.42, 5.75, 6.02):
        x = (t - th) / 0.22
        hops += np.where((x > 0) & (x < 1), 0.09 * 4 * x * (1 - x), 0)
    jt0, jt1, jpeak = 6.82, 7.32, 0.62
    xj = (t - jt0) / (jt1 - jt0)
    jump = np.where((xj > 0) & (xj < 1), jpeak * 4 * xj * (1 - xj), 0)
    z = hops + jump
    crouch = 0.3 * tl.window(6.3, 6.8, 0.25) * (t < 6.84)            # preparação do pulo
    land = 0.32 * np.exp(-np.maximum(t - jt1, 0) / 0.06) * (t >= jt1)  # impacto no pouso
    hop_land = sum(0.12 * np.exp(-np.maximum(t - (th + 0.22), 0) / 0.05) * (t >= th + 0.22)
                   for th in (5.05, 5.42, 5.75, 6.02))
    sx, sz = tl.squash(z, k=0.085, hi=1.2, impact=tl.spring(crouch + land + hop_land, hz=6, z=0.3))
    sz = sz * breathe
    tl.bake(m['squash'], 'scale', np.stack([sx, sx, sz], -1))
    tl.bake(m['rig'], 'location', np.stack([np.zeros(tl.n), np.zeros(tl.n), z], -1))
    spin = np.radians(360) * kit.ease((t - 6.86) / 0.42)               # giro no ar
    tl.bake(m['rig'], 'rotation_euler', np.stack([np.zeros(tl.n), np.zeros(tl.n), yaw + spin], -1))

    # ---------------------------------------------------------------- CÂMERA (50 mm, chega andando)
    focus = kit.empty('foco', loc=(0, -0.42, H * 0.6), parent=m['squash'])
    cam = kit.camera(50, 2.0, focus)
    # o alvo acompanha parte do pulo (o personagem não sai do quadro)
    tz = H * 0.5 + 0.85 * tl.spring(z, hz=4, z=0.7)
    az = tl.key((0, -4), (2.0, -8), (2.6, -10), (5.0, 22), (6.2, 26), (6.8, 26), (7.3, 22), (8.1, 18))
    el = tl.key((0, 4), (2.0, 8), (5.0, 11), (6.2, 9), (7.0, 7), (8.1, 7))
    dist = tl.key((0, 1.55), (2.0, 2.85), (2.6, 3.05), (5.0, 2.95), (6.2, 2.55), (6.8, 2.6), (7.0, 2.3), (7.6, 2.35), (8.1, 2.4))
    az = az + tl.drift(1.2, 0.2, 1); el = el + tl.drift(0.8, 0.17, 2); dist = dist + tl.drift(0.03, 0.15, 3)
    shake = np.exp(-np.maximum(t - 6.85, 0) / 0.12) * (t >= 6.85)     # tranco curto no impacto
    a, e = np.radians(az), np.radians(el)
    pos = np.stack([np.sin(a) * np.cos(e) * dist, -np.cos(a) * np.cos(e) * dist, np.sin(e) * dist + tz], -1)
    pos[:, 2] += 0.02 * shake * np.sin(t * 90)
    rot = np.array([tuple(kit.look_at_euler(p, (0, 0, zz))) for p, zz in zip(pos, tz)])
    # chicote: gira a câmera ~16° em 0,36 s (sem sair de todo do quadro: nada de quadro vazio) acelerando (o borrão real faz a transição)
    whip = np.radians(-16) * kit.ease((t - 8.14) / 0.36) ** 2
    rot[:, 2] += whip
    tl.bake(cam, 'location', pos)
    tl.bake(cam, 'rotation_euler', rot)
    pngs = sorted(f for f in os.listdir(CARDS_DIR) if f.endswith('.png'))
    # foco: macro no começo (f/1.8), texto legível na atenção (f/4), impacto f/2.4
    tl.bake(cam.data, 'dof.aperture_fstop', tl.key((0, 1.8), (2.0, 2.4), (2.6, 4.0), (5.0, 3.5), (6.2, 2.4), (8.5, 2.4)))

    # ---------------------------------------------------------------- CARTÕES (dentro da cena)
    pngs = sorted(f for f in os.listdir(CARDS_DIR) if f.endswith('.png'))
    rng = np.random.default_rng(4)
    arrivals = [2.0, 2.85, 3.5, 4.05, 4.5, 4.85, 5.1, 5.3, 5.45, 5.58, 5.7, 5.8, 5.9, 5.98, 6.05, 6.1]
    # posição em TELA (u, v em -1..1) + profundidade a partir da câmera:
    # 3 camadas: frente (perto da câmera, desfoca), meio (lado do personagem), trás (atrás dele)
    # o personagem ocupa ~u[-0.45,0.45] v[-0.5,0.3]: cartões da FRENTE ficam nas bordas (rosto livre)
    slots = [(0.0, 0.72, 3.7), (-0.5, -0.6, 2.0), (0.55, 0.66, 3.8), (-0.42, 0.86, 4.3),
             (0.52, -0.78, 1.75), (-0.56, 0.3, 2.7), (0.3, 0.97, 4.6), (-0.22, -0.92, 1.55),
             (0.62, 0.08, 3.9), (-0.62, -0.12, 4.0), (0.12, 0.78, 2.3), (-0.4, 0.62, 1.65),
             (0.56, -0.38, 2.45), (-0.52, -0.78, 2.7), (0.48, 0.82, 1.45), (-0.08, 1.02, 3.3)]
    burst = 6.84
    pngs_sel = [pngs[i % len(pngs)] for i in range(len(arrivals))]
    for i, (ta, (u, v, depth)) in enumerate(zip(arrivals, slots)):
        ob = kit.card(os.path.join(CARDS_DIR, pngs_sel[i]), width=0.62, name=f'card{i}')
        ci = min(int(ta * FPS) + 4, tl.n - 1)
        home = kit.screen_to_world(pos[ci], rot[ci], u, v, depth)
        # sem atravessar o corpo: empurra para fora de um cilindro em volta do personagem
        rr = np.hypot(home[0], home[1])
        if rr < 0.8 and home[2] < H + 0.35:
            home[:2] = home[:2] / max(rr, 1e-3) * 0.8
        face = pos[ci] - home
        yawc = math.atan2(face[0], -face[1])
        pitch = math.atan2(face[2], np.hypot(face[0], face[1]))
        tilt = rng.normal(0, 0.1, 2)
        # entrada: sobe de baixo (pedidos) ou cai de cima (avalanche), com mola e escala pop
        # perto da lente: entra pela lateral (cair na frente do rosto vira um 'flash' de 1 quadro)
        if ta > 5.0 and depth < 2.2:
            side = kit.screen_to_world(pos[ci], rot[ci], 1.0 if u > 0 else -1.0, v, depth) - home
            from_ = home + side * 1.6
        elif ta > 5.0:
            from_ = home + np.array([0, 0, 1.8])
        else:
            from_ = home + np.array([rng.normal(0, .2), 0.0, -0.3])
        arr = tl.step((-1, 0), (ta, 1))
        k = tl.spring(arr, hz=3.2 if ta <= 5 else 2.4, z=0.42)
        p = from_ + (home - from_) * k[:, None]
        sc_ = np.clip(tl.spring(arr, hz=5, z=0.35), 0, 1.3)
        # flutuação lenta (nunca parado) que quase congela no silêncio da decisão
        calm = 1 - 0.85 * tl.window(6.2, 6.8, 0.2)
        p[:, 2] += 0.02 * np.sin(t * 1.7 + i) * calm
        # explosão: sai radial acelerando forte e girando (o borrão de movimento faz o resto)
        d = home - np.array([0, 0, 0.5]); d /= np.linalg.norm(d)
        xb = np.clip((t - burst - 0.012 * (i % 4)) / 0.9, 0, 1)
        p += d[None] * (6.5 * (1 - (1 - xb) ** 3))[:, None]
        r = np.stack([np.full(tl.n, math.radians(90) - pitch + tilt[0]), np.full(tl.n, tilt[1]),
                      np.full(tl.n, yawc) + 7 * (1 - (1 - xb) ** 2) * (rng.random() - 0.5)], -1)
        tl.bake(ob, 'location', p)
        tl.bake(ob, 'rotation_euler', r)
        tl.bake(ob, 'scale', np.repeat(np.maximum(sc_, 1e-3)[:, None], 3, 1))
        SOUND.append(('pop', ta, float(np.clip(u, -1, 1))))

    # ---------------------------------------------------------------- LUZ (desenha a forma)
    k, f, r = kit.three_point((0, 0, H * 0.5), key=520, fill=0.25, rim=2.2, dist=3.5)
    k.data.size = 5.0   # principal grande = sombra macia
    # flash branco na virada: a luz principal sobe junto com o impacto
    tl.bake(k.data, 'energy', 520 * (1 + 0.8 * np.exp(-np.maximum(t - 6.85, 0) / 0.25) * (t >= 6.85)))

    SOUND.extend([('breath', 0.0, 0.0), ('blink', 7.8, 0.0), ('riser', 5.0, 6.2), ('cut', 6.2, 0.0),
                  ('boom', 6.84, 0.0), ('whoosh_up', 6.82, 0.0), ('land', 7.32, 0.0), ('whip', 8.1, 0.0)])
    for th in (5.05, 5.42, 5.75, 6.02):
        SOUND.append(('hop', th + 0.22, 0.0))
    return dict(tl=tl, mascote=m, cam=cam)


def background(t):
    """Cor do fundo por tempo (composto na pós). Claro no começo, branco na virada."""
    a = np.array([0.93, 0.95, 0.94]); b = np.array([1.0, 1.0, 1.0])
    w = 1 / (1 + np.exp(-(t - 6.86) / 0.04))
    return a * (1 - w) + b * w


if __name__ == '__main__':
    build()
    out = kit.args()[0] if kit.args() else '/tmp/curta_demo.blend'
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print('salvo', out)
