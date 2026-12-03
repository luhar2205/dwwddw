"""Plano B: logo de vidro (revelação). Fundo quase preto, renderizado opaco.

 tempo     câmera (motivo)                       tela                         som
 0.0-0.4   chega em chicote (continua o plano A)  logo girando, borrão         whoosh (cauda)
 0.4-2.2   recua devagar (abrir o quadro)         vidro acomoda com mola       acorde
 1.3       —                                      nome sobe                    pop suave
 2.2-3.5   quase parada                           respiro                      batida final em 3.4

Para usar a logo real: troque `simbolo()` por curvas do SVG
(bpy.ops.import_curve.svg) com os números exatos do arquivo, extrudadas.
"""
import math, os, sys
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
import kit

FPS = 30
DUR = 3.5
NOME = os.environ.get('BRAND_NAME', 'bolota')
C1 = os.environ.get('BRAND_COLOR', '#2FCB6A')
C2 = os.environ.get('BRAND_COLOR2', '#19B8C9')
MOMENTS = {'chicote': 0.15, 'chega': 0.45, 'acomoda': 0.9, 'nome': 1.5, 'final': 3.3}
SOUND = [('whip_tail', 0.0, 0.0), ('chord', 0.35, 0.0), ('pop_soft', 1.3, 0.0), ('end_hit', 3.38, 0.0)]


def simbolo(parent, mat):
    """Símbolo em relevo: os dois olhos do mascote."""
    obs = []
    for sx in (-1, 1):
        V, F = kit.uv_sphere(32, 24)
        V = V * np.array([0.085, 0.05, 0.135])
        ob = kit.mesh_obj('olho_logo', V, F, mats=[mat], parent=parent)
        ob.location = (0.15 * sx, -0.11, 0.03)
        obs.append(ob)
    return obs


def build(fur_count=0):
    kit.reset()
    tl = kit.Timeline(DUR, FPS)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, tl.N
    kit.world(kit.rgb('#06080A'), 1.0)
    t = tl.t

    logo = kit.empty('logo', loc=(0, 0, 0))
    glass = kit.rounded_box('casca', size=(1.0, 0.3, 1.0), bevel=0.2, mats=[kit.mat_glass(rough=0.015, ior=1.5)], parent=logo)
    grad = [(0.0, kit.rgb(C2)), (1.0, kit.rgb(C1))]
    core = kit.rounded_box('miolo', size=(0.78, 0.12, 0.78), bevel=0.14,
                           mats=[kit.mat_emit(None, 1.1, 'miolo', gradient=grad, axis='Z', span=(-0.4, 0.4))], parent=logo)
    simbolo(logo, kit.mat_eye('olho_logo'))

    # brilho da cor da marca atrás (desfoca com a profundidade de campo)
    halo, nt, out = kit.new_mat('halo')
    tc = nt.nodes.new('ShaderNodeTexCoord'); g = nt.nodes.new('ShaderNodeTexGradient'); g.gradient_type = 'SPHERICAL'
    nt.links.new(tc.outputs['Object'], g.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = kit.rgb(C1)
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'POWER'; mul.inputs[1].default_value = 2.2
    nt.links.new(g.outputs['Fac'], mul.inputs[0])
    s = nt.nodes.new('ShaderNodeMath'); s.operation = 'MULTIPLY'; s.inputs[1].default_value = 2.4
    nt.links.new(mul.outputs[0], s.inputs[0]); nt.links.new(s.outputs[0], em.inputs['Strength'])
    nt.links.new(em.outputs[0], out.inputs[0])
    V, F = kit.uv_sphere(48, 2)
    disk = kit.mesh_obj('halo', [(math.cos(a) * 2.2, 0, math.sin(a) * 2.2) for a in np.linspace(0, 2 * np.pi, 64, endpoint=False)],
                        [tuple(range(64))], mats=[halo])
    disk.location = (0, 2.2, 0.0)
    disk.scale = (1, 1, 1)

    # luzes que aparecem SÓ no reflexo: tiras emissivas fora do quadro
    for name, loc, rot, sz in (('tira_esq', (-2.2, -1.0, 0.6), (0, math.radians(60), math.radians(-70)), (0.25, 3.0)),
                               ('tira_dir', (2.4, -0.6, -0.2), (0, math.radians(-60), math.radians(70)), (0.2, 3.0)),
                               ('tira_topo', (0.0, -0.8, 2.4), (math.radians(-35), 0, 0), (3.0, 0.25))):
        w, h = sz
        ob = kit.mesh_obj(name, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)],
                          mats=[kit.mat_emit((1, 1, 1, 1), 6.0, name)])
        ob.location = loc; ob.rotation_euler = rot
        ob.visible_camera = False
    kit.area('rim', (0.8, 2.5, 1.6), (0, 0, 0), 300, size=1.5)

    # animação: gira chegando (continua o chicote), passa do ponto, volta e acomoda
    turn = tl.spring(tl.step((-1, 70), (0.02, 0)), hz=1.6, z=0.38)
    tilt = tl.spring(tl.step((-1, -12), (0.02, 0)), hz=1.4, z=0.45)
    tl.bake(logo, 'rotation_euler', np.stack([np.radians(tilt) * 0.5, np.zeros(tl.n), np.radians(turn)], -1))
    lz = 0.18 + tl.drift(0.012, 0.3, 4)
    tl.bake(logo, 'location', np.stack([np.zeros(tl.n), np.zeros(tl.n), lz], -1))

    # nome sobe com mola em 1.3 s
    txt = kit.text3d(NOME, size=0.3, extrude=0.025, bevel=0.006, mat=kit.mat_plastic((0.92, 0.94, 0.93, 1), 0.3, glow=0.85))
    up = tl.spring(tl.step((-1, 0), (1.3, 1)), hz=3.2, z=0.5)
    tl.bake(txt, 'location', np.stack([np.zeros(tl.n), np.full(tl.n, -0.05), -0.75 + 0.18 * up - 0.18], -1))
    tl.bake(txt, 'scale', np.repeat(np.clip(up, 1e-3, 1.2)[:, None], 3, 1))

    # câmera 50 mm: chega no chicote e recua devagar (revelação)
    focus = kit.empty('foco', loc=(0, -0.16, 0.1))
    cam = kit.camera(50, 2.8, focus)
    dist = tl.key((0, 3.4), (0.4, 3.6), (2.2, 4.4), (3.5, 4.5)) + tl.drift(0.02, 0.2, 2)
    camz = tl.key((0, 0.1), (2.2, -0.05), (3.5, -0.06))
    pos = np.stack([np.full(tl.n, 0.0) + tl.drift(0.03, 0.15, 1), -dist, camz], -1)
    rot = np.array([tuple(kit.look_at_euler(p, (0, 0, -0.12))) for p in pos])
    whip = np.radians(16) * (1 - kit.ease(t / 0.3)) ** 2      # sai do chicote desacelerando
    rot[:, 2] += whip
    tl.bake(cam, 'location', pos)
    tl.bake(cam, 'rotation_euler', rot)
    return dict(tl=tl, cam=cam)


SIZE = (1080, 1920)

if __name__ == '__main__':
    import time
    build()
    a = kit.args()
    kit.render_setup(*SIZE, FPS, spp=48, pct=50)
    sc = bpy.context.scene
    sc.frame_set(int(1.6 * FPS))
    sc.render.filepath = a[0] if a else '/tmp/logo_teste.png'
    t0 = time.time(); bpy.ops.render.render(write_still=True); print('render', time.time() - t0)
