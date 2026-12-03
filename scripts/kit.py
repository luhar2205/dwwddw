"""kit.py - base para curtas 3D feitos só com código (Blender + Cycles, custo zero).

Roda de dois jeitos:
  python3 cena.py ...                 (com `pip install bpy`)
  blender -b -P cena.py -- ...        (com o Blender instalado)

Conteúdo:
  setup        reset(), device(), render_setup()
  cor          rgb('#hex')
  materiais    mat_plush, mat_eye, mat_glass, mat_plastic, mat_emit, mat_card
  geometria    blob(), fur(), card(), text3d(), rounded_box()
  luz/câmera   three_point(), camera(), world()
  animação     Timeline: key(), spring(), delay(), drift(), squash(), bake()
"""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(os.path.dirname(HERE), 'assets')


# ------------------------------------------------------------------ setup
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def device():
    """Usa a GPU se houver (Colab/Kaggle grátis, placa local); senão CPU. Retorna o tipo usado."""
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
    except KeyError:
        return 'CPU'
    for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == kind]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == kind
                bpy.context.scene.cycles.device = 'GPU'
                return kind
        except TypeError:
            continue
    bpy.context.scene.cycles.device = 'CPU'
    return 'CPU'


def render_setup(W=1080, H=1920, fps=30, spp=64, shutter=0.55, transparent=False,
                 pct=100, noise=0.03, look='AgX - Punchy'):
    """Padrões do método: 30 fps, obturador 0,55, motion blur e DOF no render, AgX, OIDN."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    dev = device()
    c = sc.cycles
    c.samples = spp
    c.use_adaptive_sampling = True          # para cedo onde já está limpo (ganho grande na CPU)
    c.adaptive_threshold = noise
    c.use_denoising = True
    c.denoiser = 'OPENIMAGEDENOISE'
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    c.denoising_prefilter = 'ACCURATE'
    c.max_bounces = 6
    c.diffuse_bounces = 2
    c.glossy_bounces = 3
    c.transmission_bounces = 6
    c.transparent_max_bounces = 16
    c.volume_bounces = 0
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.blur_glossy = 0.8
    c.sample_clamp_indirect = 5.0
    c.use_animated_seed = True
    sc.cycles_curves.shape = 'RIBBONS'
    sc.cycles_curves.subdivisions = 2
    sc.render.use_persistent_data = True
    sc.render.resolution_x = W
    sc.render.resolution_y = H
    sc.render.resolution_percentage = pct
    sc.render.fps = fps
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = shutter
    sc.render.film_transparent = transparent
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = look
    except TypeError:
        pass
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA' if transparent else 'RGB'
    sc.render.image_settings.color_depth = '8'
    return dev


# ------------------------------------------------------------------ cor e nós
def rgb(h, a=1.0):
    """'#rrggbb' (sRGB) -> RGBA linear"""
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)


def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    return m, nt, out


def _set(node, **kw):
    for k, v in kw.items():
        node.inputs[k.replace('_', ' ')].default_value = v
    return node


def mat_plush(color, name='plush'):
    """Pelúcia: corpo aveludado (sheen) + material de fio para o pelo. Retorna (corpo, pelo)."""
    body, nt, out = new_mat(name + '_body')
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    dark = tuple(x * 0.35 for x in color[:3]) + (1,)
    _set(p, Base_Color=dark, Roughness=0.9)
    _set(p, **{'Sheen Weight': 1.0, 'Sheen Roughness': 0.4, 'Sheen Tint': color})
    nt.links.new(p.outputs[0], out.inputs[0])

    hair, nt, out = new_mat(name + '_fur')
    h = nt.nodes.new('ShaderNodeBsdfHairPrincipled')
    h.parametrization = 'COLOR'
    # variação de cor por fio: dá profundidade sem textura
    info = nt.nodes.new('ShaderNodeHairInfo')
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(info.outputs['Random'], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].color = tuple(x * 0.6 for x in color[:3]) + (1,)
    e[1].color = tuple(x * 0.95 for x in color[:3]) + (1,)
    # ponta um pouco mais clara que a raiz (luz atravessando)
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    root = nt.nodes.new('ShaderNodeMapRange')
    nt.links.new(info.outputs['Intercept'], root.inputs[0])
    _set(root, To_Min=0.45, To_Max=1.0)
    nt.links.new(root.outputs[0], mix.inputs[0])
    nt.links.new(ramp.outputs[0], mix.inputs[6])
    mix.inputs[7].default_value = (0.5, 0.5, 0.5, 1)
    sw = nt.nodes.new('ShaderNodeMix'); sw.data_type = 'RGBA'
    nt.links.new(root.outputs[0], sw.inputs[0])
    nt.links.new(mix.outputs[2], sw.inputs[6])
    nt.links.new(ramp.outputs[0], sw.inputs[7])
    nt.links.new(sw.outputs[2], h.inputs['Color'])
    _set(h, Roughness=0.45, Radial_Roughness=0.6, Coat=0.15)
    nt.links.new(h.outputs[0], out.inputs[0])
    return body, hair


def mat_eye(name='eye'):
    """Olho preto brilhante: o brilho vem do reflexo da luz principal (nada pintado)."""
    m, nt, out = new_mat(name)
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    _set(p, Base_Color=(0.004, 0.004, 0.005, 1), Roughness=0.08)
    _set(p, **{'Coat Weight': 1.0, 'Coat Roughness': 0.02})
    nt.links.new(p.outputs[0], out.inputs[0])
    return m


def mat_glass(tint=(1, 1, 1, 1), rough=0.03, ior=1.45, name='glass'):
    m, nt, out = new_mat(name)
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    _set(p, Base_Color=tint, Roughness=rough, IOR=ior)
    _set(p, **{'Transmission Weight': 1.0})
    nt.links.new(p.outputs[0], out.inputs[0])
    return m


def mat_plastic(color, rough=0.35, name='plastic', glow=0.0):
    m, nt, out = new_mat(name)
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    _set(p, Base_Color=color, Roughness=rough)
    if glow:
        p.inputs['Emission Color'].default_value = color
        p.inputs['Emission Strength'].default_value = glow
    nt.links.new(p.outputs[0], out.inputs[0])
    return m


def mat_emit(color, strength=4.0, name='emit', gradient=None, axis='Z', span=(-1, 1)):
    """Emissão sólida ou degradê (gradient=[(pos, rgba), ...]) ao longo de um eixo do objeto."""
    m, nt, out = new_mat(name)
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Strength'].default_value = strength
    if gradient:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs['Object'], sep.inputs[0])
        mr = nt.nodes.new('ShaderNodeMapRange')
        nt.links.new(sep.outputs[axis], mr.inputs[0])
        mr.inputs[1].default_value, mr.inputs[2].default_value = span
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        nt.links.new(mr.outputs[0], ramp.inputs[0])
        el = ramp.color_ramp.elements
        while len(el) < len(gradient):
            el.new(0.5)
        for e, (pos, c) in zip(el, gradient):
            e.position = pos; e.color = c
        nt.links.new(ramp.outputs[0], em.inputs['Color'])
    else:
        em.inputs['Color'].default_value = color
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def mat_card(png, name=None, rough=0.42, glow=0.3):
    """Cartão com imagem (gerada pelo cards.mjs) e alpha recortado."""
    m, nt, out = new_mat(name or os.path.basename(png))
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.image = bpy.data.images.load(png, check_existing=True)
    tex.interpolation = 'Cubic'
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    _set(p, Roughness=rough)
    _set(p, **{'Coat Weight': 0.25, 'Coat Roughness': 0.15})
    nt.links.new(tex.outputs['Color'], p.inputs['Base Color'])
    nt.links.new(tex.outputs['Alpha'], p.inputs['Alpha'])
    # um pouco de emissão da própria arte: o branco do cartão lê como branco (sem estourar)
    nt.links.new(tex.outputs['Color'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = glow
    nt.links.new(p.outputs[0], out.inputs[0])
    return m, tex.image.size[:]


# ------------------------------------------------------------------ geometria
def mesh_obj(name, V, F, mats=(), smooth=True, parent=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F])
    me.update()
    if smooth:
        me.shade_smooth()
    for m in mats:
        me.materials.append(m)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def uv_sphere(nu=96, nv=64):
    th = np.linspace(0, np.pi, nv + 1)
    ph = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    V = [(0, 0, 1)]
    for t in th[1:-1]:
        for p in ph:
            V.append((math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t)))
    V.append((0, 0, -1))
    V = np.array(V)
    F = []
    for j in range(nu):
        F.append((0, 1 + j, 1 + (j + 1) % nu))
    for i in range(nv - 2):
        a, b = 1 + i * nu, 1 + (i + 1) * nu
        for j in range(nu):
            F.append((a + j, b + j, b + (j + 1) % nu, a + (j + 1) % nu))
    last = len(V) - 1; a = 1 + (nv - 2) * nu
    for j in range(nu):
        F.append((a + (j + 1) % nu, a + j, last))
    return V, F


def blob(name='body', radii=(0.5, 0.46, 0.56), flat=0.72, taper=0.12, mats=(), parent=None):
    """Corpo de 'bala de goma': base achatada, topo arredondado. Base em z=0."""
    V, F = uv_sphere()
    x, y, z = V.T
    # achata a base com uma curva suave (sem quina)
    zf = np.where(z < -flat, -flat + (z + flat) * 0.18, z)
    # afina o topo
    s = 1 - taper * np.clip(zf, 0, 1) ** 2
    V2 = np.stack([x * s * radii[0], y * s * radii[1], zf * radii[2]], -1)
    V2[:, 2] -= V2[:, 2].min()
    return mesh_obj(name, V2, F, mats=mats, parent=parent)


def sample_surface(ob, n, seed=0):
    """n pontos uniformes na superfície (por área) + normais."""
    me = ob.data
    me.calc_loop_triangles()
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co)
    co = co.reshape(-1, 3)
    tri = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', tri)
    tri = tri.reshape(-1, 3)
    a, b, c = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    cr = np.cross(b - a, c - a); area = np.linalg.norm(cr, axis=1)
    rng = np.random.default_rng(seed)
    idx = rng.choice(len(tri), n, p=area / area.sum())
    u, v = rng.random(n), rng.random(n)
    flip = u + v > 1; u[flip], v[flip] = 1 - u[flip], 1 - v[flip]
    P = a[idx] + (b[idx] - a[idx]) * u[:, None] + (c[idx] - a[idx]) * v[:, None]
    # normal suave interpolada
    vn = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('normal', vn)
    vn = vn.reshape(-1, 3)
    w = 1 - u - v
    N = vn[tri[idx, 0]] * w[:, None] + vn[tri[idx, 1]] * u[:, None] + vn[tri[idx, 2]] * v[:, None]
    N /= np.linalg.norm(N, axis=1, keepdims=True)
    return P.astype(float), N.astype(float)


def _unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)


def fur(surface, mat, count=250_000, length=0.05, radius=0.0016, lean=0.55, comb=(0, 0, -1),
        segs=5, jitter=0.12, exclude=None, length_fn=None, seed=1, name='fur'):
    """Pelo fio por fio: fino, denso e penteado na mesma direção (regra do método).
    exclude(P) -> máscara booleana de raízes a remover.
    length_fn(P) -> multiplicador de comprimento por fio (ex.: pelo curtinho em volta dos olhos)."""
    P, N = sample_surface(surface, count, seed)
    if exclude is not None:
        keep = ~exclude(P)
        P, N = P[keep], N[keep]
    n = len(P)
    rng = np.random.default_rng(seed + 7)
    flow = np.broadcast_to(np.array(comb, float), P.shape).copy()
    flow -= (flow * N).sum(1, keepdims=True) * N
    flow = _unit(flow + 1e-4)
    L = length * (0.75 + 0.5 * rng.random(n))
    if length_fn is not None:
        L = L * length_fn(P)
    jit = rng.normal(size=(n, 3)) * jitter
    pts = np.zeros((n, segs, 3))
    cur = P.copy(); pts[:, 0] = cur
    for k in range(1, segs):
        t = k / (segs - 1)
        lean_k = lean * (0.35 + 0.65 * t)          # sai reto, deita na ponta
        d = _unit(N * (1 - lean_k) + flow * lean_k + jit * t)
        cur = cur + d * (L / (segs - 1))[:, None]
        pts[:, k] = cur
    # pequenas mechas: puxa cada fio na direção do vizinho-guia (deixa de parecer grama)
    g = rng.choice(n, size=max(1, n // 60), replace=False)
    from_idx = _nearest(P[g], P)
    for k in range(1, segs):
        a = 0.35 * (k / (segs - 1)) ** 1.5
        pts[:, k] = pts[:, k] * (1 - a) + (pts[g[from_idx], k] - P[g[from_idx]] + P) * a
    hc = bpy.data.hair_curves.new(name)
    hc.add_curves([segs] * n)
    hc.attributes['position'].data.foreach_set('vector', pts.astype(np.float32).ravel())
    r = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT')
    taper = np.linspace(1.0, 0.25, segs)
    r.data.foreach_set('value', (radius * np.broadcast_to(taper, (n, segs))).astype(np.float32).ravel())
    hc.materials.append(mat)
    ob = bpy.data.objects.new(name, hc)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = surface.parent
    ob.matrix_parent_inverse = surface.matrix_parent_inverse.copy()
    ob.location = surface.location; ob.rotation_euler = surface.rotation_euler; ob.scale = surface.scale
    return ob


def _nearest(points, queries, chunk=20000):
    out = np.empty(len(queries), np.int64)
    for i in range(0, len(queries), chunk):
        q = queries[i:i + chunk]
        d = ((q[:, None, :] - points[None, :, :]) ** 2).sum(-1)
        out[i:i + chunk] = d.argmin(1)
    return out


def rounded_rect(w, h, r, n=10):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                       (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def card(png, width=0.9, thick=0.012, radius_px=None, name=None, parent=None):
    """Cartão 3D de verdade (com espessura) a partir de um PNG. Fica DENTRO da cena."""
    m, (iw, ih) = mat_card(png, name)
    h = width * ih / iw
    V = [(x, y, 0) for x, y in [(-width / 2, -h / 2), (width / 2, -h / 2), (width / 2, h / 2), (-width / 2, h / 2)]]
    ob = mesh_obj(name or 'card', V, [(0, 1, 2, 3)], mats=[m], smooth=False, parent=parent)
    uv = ob.data.uv_layers.new(name='UVMap')
    for i, l in enumerate(ob.data.loops):
        x, y, _ = V[l.vertex_index]
        uv.data[i].uv = (x / width + 0.5, y / h + 0.5)
    ob.rotation_euler = (math.radians(90), 0, 0)    # de pé, virado para -Y (câmera)
    if thick:
        sol = ob.modifiers.new('esp', 'SOLIDIFY'); sol.thickness = thick; sol.offset = 0
    return ob


def text3d(body, size=0.3, extrude=0.03, bevel=0.008, font=None, mat=None, align='CENTER', name='text'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.align_x = align
    cu.align_y = 'CENTER'
    f = font or os.path.join(ASSETS, 'fonts', 'FunnelDisplay.ttf')
    if os.path.exists(f):
        cu.font = bpy.data.fonts.load(f, check_existing=True)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        cu.materials.append(mat)
    ob.rotation_euler = (math.radians(90), 0, 0)
    return ob


def rounded_box(name, size=(1, 1, 0.3), bevel=0.25, segs=8, mats=(), parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    bv = ob.modifiers.new('bevel', 'BEVEL'); bv.width = bevel; bv.segments = segs; bv.limit_method = 'NONE'
    bv.affect = 'EDGES'
    ob.modifiers.new('sub', 'SUBSURF').levels = 1
    bpy.ops.object.shade_smooth()
    for m in mats:
        ob.data.materials.append(m)
    if parent:
        ob.parent = parent
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    if parent:
        e.parent = parent
    return e


# ------------------------------------------------------------------ luz, mundo, câmera
def area(name, loc, target, energy, size=2.0, color=(1, 1, 1), shape='DISK'):
    d = bpy.data.lights.new(name, 'AREA')
    d.energy = energy; d.size = size; d.color = color[:3]; d.shape = shape
    ob = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    _aim(ob, target)
    return ob


def _aim(ob, target):
    t = Vector(target.location if hasattr(target, 'location') else target)
    ob.rotation_euler = (t - ob.location).to_track_quat('-Z', 'Y').to_euler()


def three_point(target=(0, 0, 0.5), key=900, fill=0.12, rim=1.6, dist=4.0, warm=True):
    """Principal grande e macia de um lado, preenchimento fraco do outro, contorno por trás."""
    t = Vector(target)
    kc = (1.0, 0.95, 0.88) if warm else (1, 1, 1)
    k = area('key', t + Vector((-0.75, -0.8, 0.75)) * dist, t, key, size=dist * 0.9, color=kc)
    f = area('fill', t + Vector((1.0, -0.6, 0.15)) * dist, t, key * fill, size=dist * 1.2, color=(0.88, 0.94, 1.0))
    r = area('rim', t + Vector((0.35, 1.0, 0.6)) * dist, t, key * rim, size=dist * 0.35, color=(1, 1, 1))
    return k, f, r


def world(color=(0.9, 0.9, 0.9, 1), strength=0.6):
    w = bpy.data.worlds.new('world')
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs['Color'].default_value = color
    bg.inputs['Strength'].default_value = strength
    out = w.node_tree.nodes.get('World Output') or w.node_tree.nodes.new('ShaderNodeOutputWorld')
    w.node_tree.links.new(bg.outputs[0], out.inputs[0])
    return bg


def camera(lens=50, fstop=2.8, focus=None, sensor=36):
    """Lente única (50 mm por padrão) do começo ao fim: aproxima andando, sem zoom."""
    d = bpy.data.cameras.new('cam')
    d.lens = lens; d.sensor_width = sensor; d.sensor_fit = 'AUTO'
    d.dof.use_dof = True
    d.dof.aperture_fstop = fstop
    d.dof.aperture_blades = 7
    if focus is not None:
        d.dof.focus_object = focus
    d.clip_start = 0.02
    ob = bpy.data.objects.new('cam', d)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.scene.camera = ob
    return ob


def look_at_euler(pos, target, roll=0.0):
    q = (Vector(target) - Vector(pos)).to_track_quat('-Z', 'Y')
    e = q.to_euler()
    if roll:
        from mathutils import Quaternion
        q = q @ Quaternion((0, 0, 1), roll)
        e = q.to_euler()
    return e


def screen_to_world(cam_pos, cam_rot, u, v, depth, lens=50, sensor=36, aspect=9 / 16):
    """Ponto na TELA -> mundo. u,v em [-1,1] (borda do quadro), depth = metros à frente da câmera.
    Garante que o objeto apareça no quadro (essencial no 9:16, que é estreito)."""
    from mathutils import Euler
    half_big = sensor / 2 / lens * depth
    hw, hh = (half_big * aspect, half_big) if aspect < 1 else (half_big, half_big / aspect)
    local = Vector((u * hw, v * hh, -depth))
    return np.array(Vector(cam_pos) + Euler(cam_rot).to_matrix() @ local)


# ------------------------------------------------------------------ animação
class Timeline:
    """Tempo em SEGUNDOS no roteiro, gravado em quadros. Arrays numpy por quadro.

    Regras embutidas:
      key()    spline monotônica: entra e sai suave, nunca passa do ponto sozinha
      spring() mola de 2ª ordem: passa do ponto, volta e acomoda (sobra)
      delay()  atraso em quadros (olho primeiro, corpo 4 quadros depois)
      drift()  ruído lento: câmera e personagem nunca totalmente parados
      squash() amassa e estica com volume constante a partir da velocidade
    """

    def __init__(self, seconds, fps=30, pad=4):
        self.fps = fps
        self.N = int(round(seconds * fps))
        self.frames = np.arange(1 - pad, self.N + pad + 1)
        self.t = (self.frames - 1) / fps
        self.n = len(self.frames)

    def key(self, *keys):
        keys = sorted(keys)
        x = np.array([k[0] for k in keys], float)
        y = np.array([k[1] for k in keys], float)
        if len(x) == 1:
            return np.full(self.n, y[0])
        t = np.clip(self.t, x[0], x[-1])
        h = np.diff(x); d = np.diff(y) / h
        m = np.zeros(len(x))
        for i in range(1, len(x) - 1):
            if d[i - 1] * d[i] > 0:
                w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
                m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
        i = np.clip(np.searchsorted(x, t, side='right') - 1, 0, len(x) - 2)
        s = (t - x[i]) / h[i]
        h00 = 2 * s ** 3 - 3 * s ** 2 + 1; h10 = s ** 3 - 2 * s ** 2 + s
        h01 = -2 * s ** 3 + 3 * s ** 2; h11 = s ** 3 - s ** 2
        return h00 * y[i] + h10 * h[i] * m[i] + h01 * y[i + 1] + h11 * h[i] * m[i + 1]

    def vkey(self, *keys):
        dim = len(keys[0][1])
        return np.stack([self.key(*[(k[0], k[1][j]) for k in keys]) for j in range(dim)], -1)

    def step(self, *keys):
        """Valores em degrau (para alimentar a mola)."""
        keys = sorted(keys)
        out = np.full(self.n, float(keys[0][1]))
        for tk, v in keys:
            out[self.t >= tk] = v
        return out

    def const(self, v):
        return np.full(self.n, float(v))

    def spring(self, x, hz=3.0, z=0.35, sub=16):
        x = np.asarray(x, float)
        w = 2 * math.pi * hz; dt = 1 / self.fps / sub
        out = np.zeros_like(x); p = x[0].copy() if x.ndim > 1 else x[0]; v = p * 0
        for i in range(self.n):
            a = x[max(i - 1, 0)]; b = x[i]
            for k in range(sub):
                tgt = a + (b - a) * (k + 1) / sub
                acc = w * w * (tgt - p) - 2 * z * w * v
                v = v + acc * dt; p = p + v * dt
            out[i] = p
        return out

    def delay(self, a, frames):
        a = np.asarray(a, float)
        if a.ndim == 1:
            return np.interp(self.frames - frames, self.frames, a)
        return np.stack([np.interp(self.frames - frames, self.frames, a[:, j]) for j in range(a.shape[1])], -1)

    def drift(self, amp, hz=0.25, seed=0):
        r = np.random.default_rng(seed); o = 0
        for k, a in ((1.0, 1.0), (1.73, 0.5), (2.91, 0.22)):
            o = o + a * np.sin(2 * math.pi * hz * k * self.t + r.random() * 6.28)
        return amp * o / 1.4

    def window(self, t0, t1, ramp=0.25):
        """0 fora, 1 dentro de [t0,t1], com rampas suaves."""
        a = np.clip((self.t - t0) / ramp + 0.5, 0, 1); b = np.clip((t1 - self.t) / ramp + 0.5, 0, 1)
        s = np.minimum(a, b)
        return s * s * (3 - 2 * s)

    def squash(self, z, k=0.08, lo=0.72, hi=1.32, impact=None):
        """Escala (sx, sz) com volume constante: estica com a velocidade vertical,
        amassa nos impactos (impact = array extra de amassado, >0 amassa)."""
        vz = np.gradient(np.asarray(z, float)) * self.fps
        s = 1 + k * np.abs(vz)
        if impact is not None:
            s = s / (1 + impact)
        s = np.clip(s, lo, hi)
        return 1 / np.sqrt(s), s

    def bake(self, idb, path, arr, index=None):
        """Grava array por quadro em fcurves (rápido, API do Blender 4.4+/5.x)."""
        arr = np.asarray(arr, float)
        if arr.ndim == 1:
            arr = arr[:, None]
            idxs = [index or 0]
        else:
            idxs = list(range(arr.shape[1]))
        cb = _channelbag(idb)
        for j, i in enumerate(idxs):
            for old in [c for c in cb.fcurves if c.data_path == path and c.array_index == i]:
                cb.fcurves.remove(old)
            fc = cb.fcurves.new(path, index=i)
            fc.keyframe_points.add(self.n)
            co = np.empty(self.n * 2, np.float32)
            co[0::2] = self.frames; co[1::2] = arr[:, j]
            fc.keyframe_points.foreach_set('co', co)
            fc.keyframe_points.foreach_set('interpolation', np.ones(self.n, np.int32))  # LINEAR
            fc.update()


def _channelbag(idb):
    ad = idb.animation_data_create()
    if ad.action is None:
        act = bpy.data.actions.new(idb.name + '_act')
        slot = act.slots.new(id_type=idb.id_type, name=idb.name)
        ad.action = act
        ad.action_slot = slot
        layer = act.layers.new('L')
        layer.strips.new(type='KEYFRAME')
    act = ad.action
    return act.layers[0].strips[0].channelbag(ad.action_slot, ensure=True)


def ease(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ CLI comum
def args():
    """Argumentos depois de '--' (blender) ou do próprio script (python3)."""
    a = sys.argv
    return a[a.index('--') + 1:] if '--' in a else a[1:]


# ------------------------------------------------------------------ material do personagem (escolha do briefing)
MATERIAIS = ('pelucia', 'vinil', 'borracha', 'argila', 'gelatina', 'vidro', 'metal', 'plastico')


def mat_personagem(tipo, color, name='corpo'):
    """Material do corpo por tipo. Devolve (material_do_corpo, material_do_pelo ou None).
    O pelo só existe em 'pelucia' (é ~60% do custo de render: não use sem o personagem pedir)."""
    tipo = (tipo or 'pelucia').lower().replace('ú', 'u').replace('í', 'i')
    if tipo == 'pelucia':
        return mat_plush(color, name)
    m, nt, out = new_mat(f'{name}_{tipo}')
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(p.outputs[0], out.inputs[0])
    _set(p, Base_Color=color)
    if tipo == 'vinil':          # brinquedo de vinil: liso, verniz por cima, um pouco de luz por dentro
        _set(p, Roughness=0.32, **{'Coat Weight': 0.7, 'Coat Roughness': 0.08, 'Subsurface Weight': 0.12,
                                   'Subsurface Radius': (0.4, 0.2, 0.1)})
        p.inputs['Subsurface Scale'].default_value = 0.05
    elif tipo == 'plastico':
        _set(p, Roughness=0.22, **{'Specular IOR Level': 0.6})
    elif tipo == 'borracha':     # fosco, brilho largo e fraco
        _set(p, Roughness=0.62, **{'Specular IOR Level': 0.35, 'Sheen Weight': 0.25})
    elif tipo == 'argila':       # massinha: fosca, com marquinhas de dedo (relevo de ruído)
        _set(p, Roughness=0.78, **{'Subsurface Weight': 0.08})
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14; nz.inputs['Detail'].default_value = 3
        bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.3; bm.inputs['Distance'].default_value = 0.008
        nt.links.new(nz.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], p.inputs['Normal'])
    elif tipo == 'gelatina':     # bala de goma: luz atravessa e se espalha
        _set(p, Roughness=0.12, IOR=1.4, **{'Transmission Weight': 0.75, 'Subsurface Weight': 0.5,
                                            'Subsurface Radius': tuple(c * 0.6 for c in color[:3])})
        p.inputs['Subsurface Scale'].default_value = 0.2
    elif tipo == 'vidro':        # vidro colorido (fica melhor em fundo escuro com luz de contorno)
        _set(p, Roughness=0.04, IOR=1.45, **{'Transmission Weight': 1.0})
    elif tipo == 'metal':
        _set(p, Roughness=0.22, Metallic=1.0)
    else:
        raise ValueError(f'material desconhecido: {tipo} (use {", ".join(MATERIAIS)})')
    return m, None


def forma_svg(path, name='svg', altura=1.0, espessura=0.35, chanfro=0.06, mats=(), parent=None):
    """Forma a partir do SVG da marca: importa, extruda, arredonda as bordas, fica de pé virada para -Y.
    Use o SVG oficial (números exatos) — é o que deixa o personagem/logo idêntico à marca."""
    antes = set(bpy.data.objects)
    bpy.ops.import_curve.svg(filepath=os.path.abspath(path))
    curvas = [o for o in bpy.data.objects if o not in antes and o.type == 'CURVE']
    if not curvas:
        raise ValueError(f'nenhum caminho no SVG: {path}')
    bpy.ops.object.select_all(action='DESELECT')
    for c in curvas:
        c.select_set(True)
    bpy.context.view_layer.objects.active = curvas[0]
    if len(curvas) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    ob.data.dimensions = '2D'; ob.data.fill_mode = 'BOTH'
    ob.data.resolution_u = 24
    bpy.ops.object.convert(target='MESH')
    # normaliza: centro na base, altura pedida
    V = np.array([v.co[:] for v in ob.data.vertices])
    mn, mx = V.min(0), V.max(0)
    esc = altura / max(1e-6, mx[1] - mn[1])
    for v in ob.data.vertices:
        x, y, _ = v.co
        v.co = (((x - (mn[0] + mx[0]) / 2) * esc), 0.0, (y - mn[1]) * esc)
    ob.data.update()
    import bmesh
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    r = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
    for v in [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]:
        v.co.y += espessura
    for v in bm.verts:
        v.co.y -= espessura / 2
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(ob.data); bm.free()
    ob.location = (0, 0, 0); ob.rotation_euler = (0, 0, 0); ob.scale = (1, 1, 1)
    bv = ob.modifiers.new('chanfro', 'BEVEL'); bv.width = chanfro; bv.segments = 6; bv.limit_method = 'ANGLE'
    bpy.ops.object.modifier_apply(modifier='chanfro')
    bpy.ops.object.shade_auto_smooth() if hasattr(bpy.ops.object, 'shade_auto_smooth') else bpy.ops.object.shade_smooth()
    ob.data.materials.clear()
    for m in mats:
        ob.data.materials.append(m)
    if parent:
        ob.parent = parent
    return ob
