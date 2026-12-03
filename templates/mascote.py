"""Mascote: corpo + só olhos. Reconhecível pela silhueta.

MATERIAL e FORMA são escolhas do briefing (não é tudo pelúcia):
  material = pelucia | vinil | plastico | borracha | argila | gelatina | vidro | metal
  forma    = 'blob' (bala de goma) | 'bloco' (ícone arredondado) | 'caminho/da/marca.svg' (extrudado)
O pelo só é criado quando material='pelucia'.

Hierarquia (cada nível anima uma coisa, sem brigar):
  rig      posição e giro no mundo
  squash   amassa e estica (pivô na base)
  body     malha + pelo
  eyes     grupo dos olhos (direção do olhar)
  eye_L/R  abertura (escala Z) e tamanho
"""
import math, os, sys
import bpy  # precisa vir antes de mathutils quando roda via pip (bpy)
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
import kit


def build(color='#2FCB6A', fur_count=160_000, fur_len=0.045, radii=(0.5, 0.46, 0.56), name='mascote',
          material='pelucia', forma='blob', olhos=True):
    col = kit.rgb(color)
    body_m, fur_m = kit.mat_personagem(material, col, name)
    if fur_m is None:
        fur_count = 0
    rig = kit.empty(name + '_rig')
    sq = kit.empty(name + '_squash', parent=rig)
    if forma == 'blob':
        body = kit.blob(name + '_body', radii=radii, mats=[body_m], parent=sq)
    elif forma == 'bloco':
        w, d, h = radii[0] * 2, radii[1] * 1.3, radii[2] * 1.75
        body = kit.rounded_box(name + '_body', size=(w, d, h), bevel=min(w, h) * 0.28, segs=10, mats=[body_m], parent=sq)
        body.location.z = h / 2
        bpy.context.view_layer.objects.active = body
        for md in list(body.modifiers):
            bpy.ops.object.modifier_apply(modifier=md.name)
        for v in body.data.vertices: v.co.z += h / 2
        body.location.z = 0
    else:                                   # SVG da marca
        body = kit.forma_svg(forma, name + '_body', altura=radii[2] * 1.8, espessura=radii[1] * 0.7,
                             mats=[body_m], parent=sq)
    H = max(v.co.z for v in body.data.vertices)
    if not olhos:
        fur = kit.fur(body, fur_m, count=fur_count, length=fur_len, radius=0.0014, lean=0.6,
                      comb=(0, 0.25, -1), name=name + '_fur') if fur_count else None
        return dict(rig=rig, squash=sq, body=body, fur=fur, eyes=None, eye_L=None, eye_R=None, height=H)

    # olhos na frente (-Y), apoiados na superfície
    eyes = kit.empty(name + '_eyes', loc=(0, 0, 0), parent=sq)
    eye_m = kit.mat_eye()
    centers = []
    for side, sx in (('L', -1), ('R', 1)):
        x, z = 0.135 * sx, H * 0.6
        ok, loc, nrm, _ = body.ray_cast(Vector((x, -3, z)), Vector((0, 1, 0)))
        bpy_eye = _eye(name + '_eye_' + side, eye_m, eyes)
        bpy_eye.location = loc + nrm * 0.012
        bpy_eye.rotation_euler = nrm.to_track_quat('Z', 'Y').to_euler()
        centers.append(np.array(loc))
    eye_r = 0.07   # meia-largura do olho

    def short_near_eyes(P):
        # pelo curtinho sob e em volta dos olhos: o olho fechado não deixa buraco.
        # cresce suave até o comprimento normal conforme se afasta do olho.
        d = np.full(len(P), 9.0)
        for c in centers:
            q = P - c
            e = np.sqrt((q[:, 0] / eye_r) ** 2 + (q[:, 2] / (eye_r * 1.45)) ** 2)
            d = np.minimum(d, np.where(q[:, 1] > 0.15, 9.0, e))
        x = np.clip((d - 0.8) / 0.9, 0, 1)
        return 0.1 + 0.9 * x * x * (3 - 2 * x)

    fur = None
    if fur_count:
        fur = kit.fur(body, fur_m, count=fur_count, length=fur_len, radius=0.0014,
                      lean=0.6, comb=(0, 0.25, -1), length_fn=short_near_eyes, name=name + '_fur')
    return dict(rig=rig, squash=sq, body=body, fur=fur, eyes=eyes,
                eye_L=eyes.children[0], eye_R=eyes.children[1], height=H)


def _eye(name, mat, parent):
    import bpy
    V, F = kit.uv_sphere(32, 24)
    V = V * np.array([0.066, 0.1, 0.034])     # oval alto e achatado contra o corpo
    ob = kit.mesh_obj(name, V, F, mats=[mat], parent=parent)
    return ob


if __name__ == '__main__':
    # Passo 2: só uma imagem parada para aprovar o personagem
    import bpy, time
    a = kit.args()
    out = a[0] if a else '/tmp/mascote_teste.png'
    color = a[1] if len(a) > 1 else '#2FCB6A'
    material = a[2] if len(a) > 2 else 'pelucia'
    forma = a[3] if len(a) > 3 else 'blob'
    kit.reset()
    dev = kit.render_setup(W=1080, H=1350, spp=48, pct=50)
    kit.world((0.93, 0.95, 0.96, 1), 0.5)
    m = build(color, material=material, forma=forma)
    floor = kit.mesh_obj('chao', [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)],
                         mats=[kit.mat_plastic(kit.rgb('#EEF1F3'), 0.6)])
    focus = kit.empty('foco', loc=(0, -0.45, m['height'] * 0.6))
    cam = kit.camera(50, 2.8, focus)
    cam.location = (0.55, -3.1, 0.95)
    cam.rotation_euler = kit.look_at_euler(cam.location, (0, 0, m['height'] * 0.5))
    kit.three_point((0, 0, m['height'] * 0.5), key=700)
    bpy.context.scene.render.filepath = out
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'[{dev}] render {time.time() - t:.1f}s -> {out}')
