"""The arena of Level 10: inside the cranium of the giant (Katrina Stone's boss fight).

The braincase seen from inside: sutures and vessel grooves overhead, sunlight through fractures, the
skull base as an amphitheatre (the wings of the sphenoid in front, the petrous ridges behind, the foramen
magnum at the back), a flat fighting platform in the middle, the pedestal with the Atlas pages, loose bone
lying about (it becomes Marrow Master later) and the narrow tunnel in through the front wall.

Local coordinates: the platform's middle is (0, 1.5, 0), the floor there is z 0, the way in is -Y.
Textures: sets/cranium_paint.py. Everything is offset by `origin`.
"""
import math
import os
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import akcore as ak
import jungle as JG
import overlook as OV

V = OV.V
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cranium_tex')
XRAY = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'xray')
RX, RY, RZ = 22.0, 29.0, 21.0            # the vault's inner half width, half length, height
CZ = 2.0                                 # its middle's height
PLAT = V(0, 1.5, 0)
PLAT_R = 8.6
SUN_TO = V(.46, .52, .85).normalized()   # toward the sun: behind the pedestal, to the right
PED = V(0, 5.6, 0)
PED_TOP = 1.02
TUN_R, TUN_Y0, TUN_Y1 = 1.55, -28.6, -52.0
# where shafts of sun land, and how big the fracture each comes through is: (floor point, long, wide, turn)
CRACKS = [(V(.3, 4.6, 0), 4.6, 1.5, .5), (V(-6.2, 2.0, 0), 5.2, .75, 1.3), (V(7.0, -5.0, 0), 4.0, .7, 2.5),
          (V(-3.5, -13.0, 0), 5.5, .8, .2), (V(-12.0, 9.0, 0), 4.2, .7, 2.0), (V(11.0, 9.0, 0), 3.2, .6, .9),
          (V(3.0, -21.0, 0), 3.2, .6, 1.2)]


def _sm(x, a, b):
    k = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def _wob(a, seed, n=5):
    r = np.random.default_rng(seed)
    return sum(r.uniform(-1, 1) * np.sin((k + 1) * a + r.uniform(0, 6.28)) / (k + 1) for k in range(1, n + 1))


def floor_z(x, y):
    """Height of the skull base: platform and way in flat at 0, the fossae sunk around them, two ridges a side."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    dx, dy = x - PLAT.x, y - PLAT.y
    r, a = np.hypot(dx, dy), np.arctan2(dy, dx)
    edge = PLAT_R + .35 * _wob(a, 3) + .12 * _wob(a * 3, 5)
    out = _sm(r, edge, edge + .9)
    bowl = -1.5 - 1.3 * _sm(r, edge, 14) + 6.5 * _sm(r, 15, 27) + .35 * np.sin(x * .55 + 1) * np.cos(y * .47)
    ridge = np.zeros_like(r)
    for sd in (-1, 1):
        for (x0, y0), (x1, y1), h, w in (((8.5, 7.5), (19.5, 1.5), 3.3, 1.5), ((7.6, -5.0), (18.5, -11.5), 3.6, 1.3)):
            ax, ay = sd * x0, y0
            bx, by = sd * x1 - ax, y1 - y0
            t = np.clip(((x - ax) * bx + (y - ay) * by) / (bx * bx + by * by), 0, 1)
            d = np.hypot(x - ax - t * bx, y - ay - t * by)
            ridge = np.maximum(ridge, (h + 1.5 * t) * np.exp(-(d / (w * (1 + .5 * t))) ** 2))
    d = np.hypot(x, (y - 18.5) * .85)
    hole = 9.0 * (1 - _sm(d, 2.6, 3.6)) - .7 * np.exp(-((d - 4.1) / .7) ** 2)          # the foramen magnum and its raised rim
    z = out * (bowl + ridge) - hole
    way = (1 - _sm(np.abs(x) + .25 * np.sin(y * 1.3), 1.7, 2.7)) * (y < PLAT.y)        # the causeway from the tunnel
    return z * (1 - way)


def dome_pt(az, el):
    """Inner surface: az from +X round to +Y, el from the rim (negative) up to the crown."""
    ce, se = np.cos(el), np.sin(el)
    n = 2.35                                        # a little squarer than an egg
    p = lambda v: np.sign(v) * np.abs(v) ** (2 / n)
    x, y, z = RX * p(ce) * p(np.cos(az)), RY * p(ce) * p(np.sin(az)), RZ * p(se)
    k = 1 + .012 * np.sin(5 * az + 3 * el) + .010 * np.sin(9 * az - 7 * el + 2)
    x, y, z = x * k, y * k, z * k
    front, back = np.exp(-(x / 1.0) ** 2) * (y < -10), np.exp(-(x / 1.3) ** 2) * (y > 8)
    y = y + front * 1.3 * _sm(z, 16, 3) * _sm(z, -1, 4) - back * 1.1 * _sm(z, 18, 6)    # the frontal crest, the occipital crest
    cross = np.exp(-((z - 7.0) / 1.1) ** 2) * _sm(y, 4, 14)
    return x * (1 - .045 * cross), y * (1 - .045 * cross), z + CZ


def ray_dome(p):
    """Where the sun reaching floor point p comes through the vault."""
    s = 0.0
    while s < 80:
        q = p + SUN_TO * s
        if (abs(q.x) / RX) ** 2.35 + (abs(q.y) / RY) ** 2.35 + (abs(max(q.z - CZ, 0)) / RZ) ** 2.35 >= 1:
            return q
        s += .1
    return p + SUN_TO * 30


# ------------------------------------------------------------------ materials
def image(name, data=False):
    im = bpy.data.images.load(os.path.join(TEX, name), check_existing=True)
    if data:
        im.colorspace_settings.name = 'Non-Color'
    return im


def mat_painted(name, tex, bump, dist, rough=.82, tint=None):
    m, nt, N, L, out, p = OV._bsdf_mat(name)
    c, h, b = N.new('ShaderNodeTexImage'), N.new('ShaderNodeTexImage'), N.new('ShaderNodeBump')
    c.image, h.image = image(tex + '_col.jpg'), image(tex + '_hgt.png', True)
    col = c.outputs[0]
    if tint:
        mx = N.new('ShaderNodeMix')
        mx.data_type, mx.blend_type = 'RGBA', 'MULTIPLY'
        mx.inputs[0].default_value = 1.0
        L.new(col, mx.inputs[6])
        mx.inputs[7].default_value = ak.lin(tint)
        col = mx.outputs[2]
    L.new(col, p.inputs['Base Color'])
    tc, nz = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeTexNoise')       # fine grain, for the close shots
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = 2.6, 8.0
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    ma = N.new('ShaderNodeMath')
    ma.operation = 'MULTIPLY_ADD'
    ma.inputs[1].default_value = .1
    L.new(nz.outputs[0], ma.inputs[0])
    L.new(h.outputs[0], ma.inputs[2])
    L.new(ma.outputs[0], b.inputs['Height'])
    b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = bump, dist
    L.new(b.outputs[0], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = rough
    L.new(p.outputs[0], out.inputs['Surface'])
    return m


def mat_bone(name, c0, c1, scale=1.4, bump=.35):
    m, nt, N, L, out, p = OV._bsdf_mat(name)
    col, nz = OV._noise_ramp(N, L, scale, c0, c1, detail=8)
    L.new(col, p.inputs['Base Color'])
    b = N.new('ShaderNodeBump')
    L.new(nz.outputs[0], b.inputs['Height'])
    b.inputs['Strength'].default_value, b.inputs['Distance'].default_value = bump, .08
    L.new(b.outputs[0], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = .78
    L.new(p.outputs[0], out.inputs['Surface'])
    return m


def mat_emit(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o, e = nt.nodes.new('ShaderNodeOutputMaterial'), nt.nodes.new('ShaderNodeEmission')
    e.inputs['Color'].default_value, e.inputs['Strength'].default_value = ak.lin(col), strength
    nt.links.new(e.outputs[0], o.inputs['Surface'])
    return m


def mat_screen(name, im=None, tint='#a8d8ff', strength=1.0, alpha=.93):
    """A light panel that is a little see-through; an image on it, or its plain colour. Returns (material, level socket)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    N, L = nt.nodes, nt.links
    N.clear()
    o, e, tr, mx, lv = (N.new('ShaderNode' + k) for k in ('OutputMaterial', 'Emission', 'BsdfTransparent', 'MixShader', 'Value'))
    if im:
        t, mu = N.new('ShaderNodeTexImage'), N.new('ShaderNodeMix')
        t.image = im
        mu.data_type, mu.blend_type = 'RGBA', 'MULTIPLY'
        mu.inputs[0].default_value = 1.0
        L.new(t.outputs[0], mu.inputs[6])
        mu.inputs[7].default_value = ak.lin(tint)
        L.new(mu.outputs[2], e.inputs['Color'])
    else:
        e.inputs['Color'].default_value = ak.lin(tint)
    st, al = N.new('ShaderNodeMath'), N.new('ShaderNodeMath')
    st.operation = al.operation = 'MULTIPLY'
    st.inputs[1].default_value, al.inputs[1].default_value = strength, alpha
    L.new(lv.outputs[0], st.inputs[0])
    L.new(lv.outputs[0], al.inputs[0])
    al.use_clamp = True
    L.new(st.outputs[0], e.inputs['Strength'])
    L.new(al.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(e.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], o.inputs['Surface'])
    try:
        m.surface_render_method = 'BLENDED'
    except AttributeError:
        pass
    return m, lv.outputs[0]


# ------------------------------------------------------------------ building
def grid_obj(name, coll, O, X, Y, Z, U, W, mat, wrap=False, cut=None, flip=False):
    """A grid of quads. cut: a value per vertex, negative where the surface is broken away (faces are cut along 0)."""
    ny, nx = X.shape
    verts = np.stack([X, Y, Z], -1).reshape(-1, 3).tolist()
    U, W = U.reshape(-1).tolist(), W.reshape(-1).tolist()
    cf = None if cut is None else cut.reshape(-1)
    made = {}

    def clip(q):
        out = []
        for a, b in zip(q, q[1:] + q[:1]):
            if cf[a] >= 0:
                out.append(a)
            if (cf[a] >= 0) != (cf[b] >= 0):
                key = (min(a, b), max(a, b))
                if key not in made:
                    k = cf[key[0]] / (cf[key[0]] - cf[key[1]])
                    made[key] = len(verts)
                    verts.append([p + (r - p) * k for p, r in zip(verts[key[0]], verts[key[1]])])
                    U.append(U[key[0]] + (U[key[1]] - U[key[0]]) * k)
                    W.append(W[key[0]] + (W[key[1]] - W[key[0]]) * k)
                out.append(made[key])
        return tuple(out)
    fs = []
    for j in range(ny - 1):
        for i in range(nx if wrap else nx - 1):
            i2 = (i + 1) % nx
            q = (j * nx + i, j * nx + i2, (j + 1) * nx + i2, (j + 1) * nx + i)
            if cf is not None and min(cf[v] for v in q) < 0:
                q = clip(q)
                if len(q) < 3:
                    continue
            fs.append(q[::-1] if flip else q)
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], fs)
    uv = me.uv_layers.new(name='UVMap')
    vi = np.empty(len(me.loops), np.int64)
    me.loops.foreach_get('vertex_index', vi)
    uv.data.foreach_set('uv', np.stack([np.array(U)[vi], np.array(W)[vi]], -1).astype(np.float32).reshape(-1))
    me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    ob.location = O
    coll.objects.link(ob)
    return ob


def jag(a, seed, amt=.3):
    r = np.random.default_rng(seed)
    n = 26
    v = 1 + amt * (r.random(n) * 2 - 1)
    x = (a / (2 * np.pi) % 1) * n
    i = np.floor(x).astype(int)
    k = x - i
    return v[i % n] * (1 - k) + v[(i + 1) % n] * k


def build_vault(coll, O, M):
    NA, NE = 640, 230
    az = np.linspace(0, 2 * np.pi, NA, endpoint=False)
    el = np.linspace(-.30, math.pi / 2 - .004, NE)
    A, E = np.meshgrid(az, el)
    X, Y, Z = dome_pt(A, E)
    P = np.stack([X, Y, Z], -1)
    C = P
    cut = np.full(C.shape[:2], 9.0)
    rims = []
    for n, (fp, a, b, turn) in enumerate(CRACKS):
        c = np.array(ray_dome(fp))
        t1 = np.cross(np.array(SUN_TO), [0, 0, 1])
        t1 /= np.linalg.norm(t1)
        t2 = np.cross(np.array(SUN_TO), t1)
        u, v = math.cos(turn) * t1 + math.sin(turn) * t2, -math.sin(turn) * t1 + math.cos(turn) * t2
        d = C - c
        du, dv = d @ u, d @ v
        dv = dv - .22 * a * np.sin(du / a * 3.0 + n)                                  # a fracture is never straight
        q = np.hypot(du / a, dv / b) / jag(np.arctan2(dv / b, du / a), 40 + n, .34)
        cut = np.where(np.linalg.norm(d, axis=-1) < a * 2.2, np.minimum(cut, q - 1), cut)
        rims.append((Vector(c), a, b, Vector(u), Vector(v)))
    cut = np.where(C[..., 1] < 0, np.minimum(cut, np.hypot(C[..., 0], C[..., 2] - .55) - 1.75 - .15 * np.sin(np.arctan2(C[..., 2], C[..., 0]) * 5)), cut)   # the tunnel
    for sd in (-1, 1):                                                                # the fissures either side, open to the eye sockets
        dx, dz = C[..., 0] - sd * 6.8, C[..., 2] - 5.4
        du, dv = dx * .82 + sd * dz * .57, -sd * dx * .57 + dz * .82
        cut = np.where(C[..., 1] < 0, np.minimum(cut, np.hypot(du / 2.9, (dv - .25 * sd * np.sin(du)) / (.62 + .13 * sd * du)) - 1 - .05 * np.sin(du * 4)), cut)
    rr = (math.pi / 2 - E) / (math.pi / 2 + .30)
    L = np.hypot(X / RX, Y / RY) + 1e-6
    U, W = .5 + .5 * rr * (X / RX) / L, .5 - .5 * rr * (Y / RY) / L
    ob = grid_obj('CraniumVault', coll, O, X, Y, Z, U, W, M['vault'], wrap=True, cut=cut, flip=True)
    so = ob.modifiers.new('Thick', 'SOLIDIFY')
    so.thickness, so.offset = 1.1, -1
    return ob, rims


def build_floor(coll, O, M):
    r = np.concatenate([np.linspace(0, 7.5, 24), np.linspace(7.7, 11, 34), np.linspace(11.2, 34, 110)])
    a = np.linspace(0, 2 * np.pi, 420, endpoint=False)
    A, R = np.meshgrid(a, r)
    X, Y = PLAT.x + R * np.cos(A), PLAT.y + R * np.sin(A) * 1.15
    Z = floor_z(X, Y)
    return grid_obj('CraniumFloor', coll, O, X, Y, Z, .5 + X / 62, .5 + Y / 62, M['floor'], wrap=True)


def build_tunnel(coll, O, M):
    a = np.linspace(-.42 * np.pi, 1.42 * np.pi, 72)
    y = np.linspace(TUN_Y0 + 1.6, TUN_Y1, 90)
    A, Yg = np.meshgrid(a, y)
    w = TUN_R * (1 + .10 * np.sin(Yg * 1.1 + 2 * A) + .07 * np.sin(Yg * 2.3 - 3 * A + 1) + .05 * np.sin(5 * A + Yg))
    w = w + .9 * _sm(Yg, TUN_Y0 - 1.5, TUN_Y0 + 1.6)
    X = w * np.cos(A) + .25 * np.sin(Yg * .35) * _sm(-Yg, 30, 34)
    Z = np.maximum(1.05 + w * 1.12 * np.sin(A), -.15)
    t = grid_obj('SkullTunnel', coll, O, X, Yg, Z, A / 9 + .5, Yg / 26, M['tunnel'], flip=False)
    xs = np.linspace(-2.4, 2.4, 14)
    XX, YY = np.meshgrid(xs, np.linspace(TUN_Y0 + 2.5, TUN_Y1, 60))
    f = grid_obj('TunnelFloor', coll, O, XX, YY, np.zeros_like(XX) + .002, .5 + XX / 62, .5 + YY / 62, M['floor'])
    end = OV.part_obj('TunnelEnd', coll, ak.uv_sphere(O + V(0, TUN_Y1 + .2, 1.2), (4, .8, 4), segs=20, rings=12), M['tunnel'])
    return t, f, end


def fragments(coll, O, M, rnd):
    """Loose bone round the arena: long bones, small ones, vertebrae, plates of vault. Decorative -- until phase 2."""
    protos = []
    for k in range(3):                                                                # long bones: a shaft, two knuckled ends
        L = 1.6 + .5 * k
        p = [ak.tube([V(-L / 2, 0, 0), V(-L * .32, .03, 0), V(0, .06, 0), V(L * .32, .03, 0), V(L / 2, 0, 0)],
                     [.21, .13, .105, .13, .2], ring=16, per=5)]
        for sx, sy, r in ((-1, -1, .17), (-1, 1, .15), (1, -1, .16), (1, 1, .18)):
            p.append(ak.uv_sphere(V(sx * L / 2, sy * .11, 0), (r, r, r), segs=14, rings=9))
        protos.append(('long', ak.merge_parts(*p), .16))
    protos.append(('vert', OV.vertebra(V(0, 0, 0), .42), .3))
    for k in range(4):                                                                # broken plates of the vault
        n, ring = 13, []
        am = [rnd.uniform(.65, 1.15) for _ in range(n)]
        verts, faces = [], []
        for z0, s in ((0, 1.0), (.13, .97)):
            for q in (1.0, .62, .25):
                for i in range(n):
                    a = i / n * 2 * math.pi
                    x, y = math.cos(a) * am[i] * q * s, math.sin(a) * am[i] * .72 * q * s
                    verts.append(V(x, y, z0 + .3 - .32 * (x * x + y * y)))
        for lay in (0, 1):
            b = lay * 3 * n
            for j in range(2):
                for i in range(n):
                    f = (b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i)
                    faces.append(f if lay else f[::-1])
            c = tuple(b + 2 * n + i for i in range(n))
            faces.append(c if lay else c[::-1])
        for i in range(n):
            faces.append((i, (i + 1) % n, 3 * n + (i + 1) % n, 3 * n + i))
        protos.append(('plate', dict(verts=verts, faces=faces), .05))
    obs = [(kind, OV.part_obj(f'FragProto{i}', coll, p, M['frag'][i % 2], smooth=kind != 'plate'), lift) for i, (kind, p, lift) in enumerate(protos)]
    out, spots = [], []
    tries = 0
    while len(out) < 74 and tries < 4000:
        tries += 1
        a, r = rnd.uniform(0, 6.283), rnd.uniform(6.9, 19)
        x, y = PLAT.x + r * math.cos(a), PLAT.y + r * math.sin(a) * 1.1
        s = rnd.uniform(.5, 1.0) if r < 9 else rnd.uniform(.9, 2.3)
        if (abs(x) < 2.6 + s and y < 0) or math.hypot(x, y - 18.5) < 4.5 or any(math.hypot(x - q[0], y - q[1]) < (s + q[2]) * .75 for q in spots):
            continue
        spots.append((x, y, s))
        kind, pr, lift = rnd.choice(obs)
        o = pr.copy()
        o.name = f'Fragment{len(out):02d}'
        o.location = O + V(x, y, float(floor_z(x, y)) + lift * s * .7)
        o.rotation_euler = (rnd.uniform(-.35, .35), rnd.uniform(-.35, .35), rnd.uniform(0, 6.28))
        o.scale = (s, s, s)
        coll.objects.link(o)
        out.append(o)
    for _, pr, _ in obs:
        bpy.data.objects.remove(pr, do_unlink=True)
    return out


def pedestal(coll, O, M, page_ob):
    at = O + PED
    mb = ak.MeshBuilder('Pedestal')
    for c, s, r in (((0, 0, .11), (1.75, 1.3, .24), .05), ((0, 0, .3), (1.45, 1.02, .18), .05), ((0, 0, .6), (1.12, .74, .5), .06),
                    ((0, 0, .89), (1.36, .94, .13), .04), ((0, 0, .97), (1.5, 1.06, .1), .03)):
        mb.add(ak.rounded_box(at + V(*c), s, r=r), M['stone'])
    for sd in (-1, 1):                                                               # two giant finger bones prop it up
        for y in (-.36, .36):
            mb.add(ak.tube([at + V(sd * .74, y * 1.2, .02), at + V(sd * .64, y, .42), at + V(sd * .72, y * 1.15, .86)],
                           [.12, .075, .11], ring=12, per=5), M['frag'][0])
    for k in range(5):                                                               # carved lines, glowing with the pages
        mb.add(ak.rounded_box(at + V(-.36 + .18 * k, -.385, .6), (.035, .03, .3 - .05 * abs(k - 2)), r=.01), M['rune'])
    ob = mb.build(coll)
    pages = []
    for i, (x, y, z, yaw, tilt) in enumerate(((-.34, .05, .32, 16, -10), (.0, .10, .40, 0, -8), (.34, .05, .32, -16, -10),
                                              (-.16, -.22, .2, 8, -38), (.18, -.22, .2, -10, -38))):
        o = page_ob.copy()
        o.data = page_ob.data.copy()
        o.name = f'BossPage{i}'
        o.hide_render = False
        for c in list(o.users_collection):
            c.objects.unlink(o)
        coll.objects.link(o)
        o['base'] = (x, y, z, yaw, tilt)
        o.scale = (1.35,) * 3
        pages.append(o)
    return ob, pages


def display(coll, O, M):
    """The imaging display over the arena: an X-ray, a CT slice and an MRI slice (the vault's own films, all credited)."""
    root = bpy.data.objects.new('Display', None)
    root.location = O + V(0, 7.4, 5.3)
    root.rotation_euler = (math.radians(-9), 0, 0)
    coll.objects.link(root)
    lv = []

    def quad(name, x, z, w, h, y, mat):
        me = bpy.data.meshes.new(name)
        me.from_pydata([(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [], [(0, 1, 2, 3)])
        uv = me.uv_layers.new(name='UVMap')
        for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
            uv.data[i].uv = c
        me.materials.append(mat)
        o = bpy.data.objects.new(name, me)
        o.parent = root
        o.visible_shadow = False
        coll.objects.link(o)
        return o
    back, s = mat_screen('ScreenBack', tint='#0b2f4c', strength=.9, alpha=.72)
    lv.append((s, 1.0))
    obs = [quad('ScreenBack', 0, 0, 9.2, 4.5, .06, back)]
    for i, (f, x, w, h) in enumerate((('wrist_pa.jpg', -3.0, 2.6, 3.7), ('chest_ct.jpg', 0, 3.1, 1.85), ('knee_mri.jpg', 3.0, 2.6, 3.65))):
        im = bpy.data.images.load(os.path.join(XRAY, f), check_existing=True)
        m, s = mat_screen('Screen' + f[:-4], im, '#bfe4ff', 1.5, .96)
        lv.append((s, 1.0))
        obs.append(quad('Screen' + f[:-4], x, 0, w, h, 0, m))
    line, s = mat_screen('ScreenLine', tint='#6fd4ff', strength=5.0, alpha=1.0)
    lv.append((s, 1.0))
    for x, z, w, h in ((0, 2.27, 9.3, .05), (0, -2.27, 9.3, .05), (-4.63, 0, .05, 4.5), (4.63, 0, .05, 4.5), (-1.62, 0, .02, 4.2), (1.62, 0, .02, 4.2)):
        obs.append(quad('ScreenLine', x, z, w, h, -.02, line))
    sweep = quad('ScreenSweep', 0, 0, 9.1, .05, -.04, line)
    obs.append(sweep)
    li = bpy.data.lights.new('DisplayLight', 'AREA')
    li.shape, li.size, li.size_y, li.color, li.volume_factor = 'RECTANGLE', 8.5, 4.2, ak.lin('#8fd2ff')[:3], .3
    li.use_shadow = False
    lo = bpy.data.objects.new('DisplayLight', li)
    lo.parent = root
    lo.location = (0, -.2, 0)
    lo.rotation_euler = (math.radians(90), 0, 0)                                    # shines out of the front (-Y)
    coll.objects.link(lo)
    return dict(root=root, obs=obs, levels=lv, sweep=sweep, light=li)


def hanging_ivy(coll, O, rims, M, rnd):
    mb = ak.MeshBuilder('CraniumIvy')
    for c, a, b, u, v in rims[:6]:
        for k in range(9):
            t = rnd.uniform(0, 6.28)
            p = c + u * math.cos(t) * a * .95 + v * (math.sin(t) * b * .95) - SUN_TO * .4
            L = rnd.uniform(1.5, 6.5)
            sway = V(rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), 0)
            pts = [p + sway * (q * q) + V(math.sin(q * 5 + k) * .12, 0, -L * q) for q in (0, .25, .5, .75, 1)]
            mb.add(ak.tube(pts, [.05, .045, .04, .03, .015], ring=5, per=4), M['jg']['vine'])
            for q in range(int(L * 6)):
                f = q / (L * 6)
                i = min(3, int(f * 4))
                at = pts[i].lerp(pts[i + 1], f * 4 - i)
                an = rnd.uniform(0, 6.28)
                s = rnd.uniform(.16, .32)
                mb.add(JG.big_leaf(at, V(math.cos(an), math.sin(an), 0), s, s * .42, rnd.uniform(.3, 1.0)), M['jg']['leaf'][q % 3 + 1])
    return mb.build(coll)


def plants(coll, O, rnd, M):
    J = M['jg']
    protos = [JG.make_fern(coll, rnd, .9, f'CrFern{i}', J) for i in range(3)] + [JG.make_big_leaf(coll, rnd, .9, f'CrLeaf{i}', J) for i in range(2)]
    out, n = [], 0
    lit = [c[0] for c in CRACKS]                                                    # things grow where the sun lands
    while n < 150:
        c = rnd.choice(lit)
        x, y = c.x + rnd.gauss(0, 3.0), c.y + rnd.gauss(0, 3.0)
        r = math.hypot(x - PLAT.x, y - PLAT.y)
        n += 1
        if r < 8.0 or (abs(x) < 2.6 and y < 0) or math.hypot(x, y - 18.5) < 4 or r > 23:
            continue
        out.append(JG.place(coll, {'O': O}, rnd.choice(protos), x, y, float(floor_z(x, y)) - .04, rnd.uniform(0, 6.28), rnd.uniform(.5, 1.3), f'CrPlant{n}'))
    return out


def motes(coll, O, rnd, mat, n=420):
    """Dust shaken down from the sutures: one small mesh, moved by drop()."""
    b = [V(rnd.uniform(-11, 11), rnd.uniform(-8, 13), rnd.uniform(4, 19)) for _ in range(n)]
    sz = [rnd.uniform(.008, .03) if rnd.random() < .9 else rnd.uniform(.02, .03) for _ in range(n)]
    verts, faces = [], []
    for i in range(n):
        k = len(verts)
        verts += [(0, 0, 0)] * 4
        faces += [(k, k + 1, k + 2), (k, k + 2, k + 3), (k, k + 3, k + 1), (k + 1, k + 3, k + 2)]
    me = bpy.data.meshes.new('Motes')
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    ob = bpy.data.objects.new('Motes', me)
    ob.location = O
    coll.objects.link(ob)
    delay = [rnd.uniform(0, 2.2) for _ in range(n)]

    def drop(t):
        """t: seconds since the skull shook (None: nothing falls)."""
        if t is None:
            ob.hide_render = True
            return
        ob.hide_render = False
        co = []
        for p, s, d in zip(b, sz, delay):
            f = max(0.0, t - d)
            z = p.z - min(1.2, f) ** 2 * 1.6 - max(0.0, f - 1.2) * (2.2 + 18 * s)
            hide = f <= 0 or z < 0
            q = V(p.x + .25 * math.sin(f * 1.3 + d * 9), p.y + .2 * math.cos(f + d * 5), z)
            for e in ((0, 0, 1), (.9, 0, -.4), (-.5, .8, -.4), (-.5, -.8, -.4)):
                co += [0, 0, -50] if hide else [q.x + e[0] * s, q.y + e[1] * s, q.z + e[2] * s]
        me.vertices.foreach_set('co', co)
        me.update()
    return drop


def build(coll, origin, page_ob):
    O = Vector(origin)
    rnd = random.Random(23)
    M = dict(vault=mat_painted('CraniumBone', 'vault', .8, .55), floor=mat_painted('CraniumFloor', 'floor', .7, .3, .9),
             tunnel=mat_painted('TunnelBone', 'vault', .8, .3, tint='#d8c8ae'),
             frag=[mat_bone('FragBone0', '#a8916c', '#eadcb8'), mat_bone('FragBone1', '#8f7a58', '#d6c49a')],
             stone=mat_bone('PedStone', '#5f574c', '#958a78', 2.2, .6), rune=mat_emit('PedRune', '#ffb648', 1.2),
             mote=mat_bone('MoteDust', '#cdbb95', '#f2e6c6'), jg=JG.materials())
    S = dict(O=O, M=M)
    S['vault'], rims = build_vault(coll, O, M)
    S['floor'] = build_floor(coll, O, M)
    S['tunnel'] = build_tunnel(coll, O, M)
    S['frags'] = fragments(coll, O, M, rnd)
    S['ped'], S['pages'] = pedestal(coll, O, M, page_ob)
    S['display'] = display(coll, O, M)
    hanging = hanging_ivy(coll, O, rims, M, rnd)
    hanging.location = O
    S['plants'] = plants(coll, O, rnd, M)
    S['drop'] = motes(coll, O, rnd, M['mote'])
    # the day outside: a bright shell of sky seen only through the breaks
    sky = OV.part_obj('OutsideSky', coll, ak.uv_sphere(O + V(0, 0, 0), 150.0, segs=32, rings=20), mat_emit('OutsideSky', '#cfe9ff', 5.0))
    sky.visible_shadow = False
    sky.visible_diffuse = sky.visible_volume_scatter = False
    # the sun, coming through the breaks in shafts
    l = bpy.data.lights.new('CraniumSun', 'SUN')
    l.energy, l.angle, l.color, l.volume_factor = 15.0, math.radians(.8), ak.lin('#fff0d2')[:3], 1.5
    S['sun'] = bpy.data.objects.new('CraniumSun', l)
    S['sun'].rotation_euler = (-SUN_TO).to_track_quat('-Z', 'Y').to_euler()
    coll.objects.link(S['sun'])
    S['fills'] = []
    for i, y in enumerate((-33.0, -38.5, -44.0, -27.6)):                                    # daylight reaching a little way down the tunnel
        l = bpy.data.lights.new(f'TunnelGlow{i}', 'POINT')
        l.energy, l.color, l.shadow_soft_size, l.use_shadow, l.volume_factor = (110, 65, 40, 60)[i], ak.lin('#ffe0b0')[:3], .6, False, 0.0
        o = bpy.data.objects.new(l.name, l)
        o.location = O + V(.5 - i * .5 if i < 3 else 0, y, 2.15 if i < 3 else 3.2)
        coll.objects.link(o)
    for nm, loc, e, col, r in (('BounceFill', (0, 3, 7), 2300, '#ffe6bc', 5.0), ('CoolFront', (-9, -15, 9), 1100, '#c3d3e8', 5.0),
                               ('CoolBack', (9, 19, 10), 1200, '#c6d6ea', 5.0), ('CoolLeft', (-14, 8, 9), 900, '#bccfe8', 5.0),
                               ('CrownFill', (0, 0, 16), 2600, '#f8e6c4', 6.0)):
        l = bpy.data.lights.new(nm, 'POINT')
        l.energy, l.color, l.shadow_soft_size, l.use_shadow, l.volume_factor = e, ak.lin(col)[:3], r, False, 0.0
        o = bpy.data.objects.new(nm, l)
        o.location = O + V(*loc)
        coll.objects.link(o)
        S['fills'].append(o)
    l = bpy.data.lights.new('PagesLight', 'POINT')
    l.energy, l.color, l.shadow_soft_size, l.use_shadow, l.volume_factor = 12, ak.lin('#ffcf78')[:3], .3, False, .5
    S['pages_light'] = bpy.data.objects.new('PagesLight', l)
    S['pages_light'].location = O + PED + V(0, -.45, PED_TOP + .45)
    coll.objects.link(S['pages_light'])
    # thin dust in the air
    me = bpy.data.meshes.new('CraniumHaze')
    x, y0, y1, z0, z1 = 21.5, -28.0, 28.0, -3.0, 22.5
    me.from_pydata([(-x, y0, z0), (x, y0, z0), (x, y1, z0), (-x, y1, z0), (-x, y0, z1), (x, y0, z1), (x, y1, z1), (-x, y1, z1)], [],
                   [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    v = bpy.data.materials.new('CraniumHaze')
    v.use_nodes = True
    v.node_tree.nodes.clear()
    o_, pv = v.node_tree.nodes.new('ShaderNodeOutputMaterial'), v.node_tree.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value, pv.inputs['Anisotropy'].default_value = .0075, .35
    pv.inputs['Color'].default_value = (.95, .88, .75, 1)
    v.node_tree.links.new(pv.outputs[0], o_.inputs['Volume'])
    me.materials.append(v)
    hz = bpy.data.objects.new('CraniumHaze', me)
    hz.location = O
    coll.objects.link(hz)
    S['haze'] = pv.inputs['Density']
    return S


def set_display(S, k, t):
    """k 0..1 on; flickers as it opens. t: film time, for the sweep."""
    d = S['display']
    d['root'].scale = (.15 + .85 * min(1, k * 2.2), 1, max(.012, min(1, max(0, k * 2 - .8))))
    fl = k if k >= 1 else k * (.75 + .25 * math.sin(t * 71) * math.sin(t * 43))
    for s, mul in d['levels']:
        s.default_value = fl * mul
    d['light'].energy = 420 * fl
    d['sweep'].location.z = 2.1 * math.sin(t * .9)
    for o in d['obs']:
        o.hide_render = k <= .01


def set_pages(S, glow, t, page_strength=None):
    """The pages float and turn a little over the stone; glow 0..1."""
    at = S['O'] + PED + V(0, 0, PED_TOP)
    for i, o in enumerate(S['pages']):
        x, y, z, yaw, tilt = o['base']
        lift = .1 * glow * (1 + .3 * i % 2)
        o.location = at + V(x, y, z + lift + .012 * math.sin(t * 1.4 + i * 1.7))
        o.rotation_euler = (math.radians(tilt + 2 * math.sin(t * 1.1 + i)), 0, math.radians(yaw + 3 * math.sin(t * .8 + i * 2)))
    S['pages_light'].data.energy = 14 + 190 * glow
    e = next(n for n in S['M']['rune'].node_tree.nodes if n.type == 'EMISSION')
    e.inputs['Strength'].default_value = .9 + 6 * glow
    if page_strength is not None:
        page_strength.default_value = .25 + 1.6 * glow
