"""Muscle Mayhem (World 2): the overlook just inside the Tendon Gate, and the living country beyond it.

  build(coll, origin) -> dict of the set's parts          animate(S, t) moves it; bridge(S, k) tightens the tendon bridge
  blender -b --python sets/muscle.py -- [--shots vista,gate] [--t 3]      test renders in sets/renders/muscle/

Local frame as overlook.py: people stand near (0, 0, 0) and look out along +Y. The gate is behind them (y -7), a ravine
behind that, and the path runs on along the ridge to +X. Every muscle is a belly of fascicles that runs into pale tendon
at both ends; its 'Contract' shape key shortens and thickens the belly, so the tendons are always pulled, never pushed.
Friendly and matt: soft reds against cream ground, teal for what can be touched, nothing wet or raw.
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, '..', 'lib')):
    if p not in sys.path:
        sys.path.insert(0, p)
import akcore as ak          # noqa: E402
import overlook as OV        # noqa: E402

V = lambda *a: Vector(a)
HAZE = '#f3b184'
SUN_DIR = V(.50, .55, -.62).normalized()
PATH = np.array([(-.3, -40), (-.2, -14), (-.1, -7), (.1, -2.5), (1.6, .2), (5, 1.1), (10, 1.5), (20, 1.7), (45, 2.0)], float)
BR_A, BR_B = V(-24, 33, -1.0), V(15, 37, .2)         # the tendon bridge


# ------------------------------------------------------------------ the ground
def path_uv(x, y):
    """(distance along the path, signed distance across it) for arrays."""
    best, S, D = np.full(np.shape(x), 1e9), np.zeros(np.shape(x)), np.zeros(np.shape(x))
    run = 0.0
    P = np.array([[np.interp(k, range(len(PATH)), PATH[:, j]) for j in (0, 1)] for k in np.linspace(0, len(PATH) - 1, 90)])
    for _ in range(12):
        P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
    for a, b in zip(P, P[1:]):
        ab = b - a
        L = np.hypot(*ab)
        k = np.clip(((x - a[0]) * ab[0] + (y - a[1]) * ab[1]) / L ** 2, 0, 1)
        dx, dy = x - (a[0] + ab[0] * k), y - (a[1] + ab[1] * k)
        d = np.hypot(dx, dy)
        n = d < best
        best = np.where(n, d, best)
        S = np.where(n, run + k * L, S)
        D = np.where(n, d * np.sign(ab[0] * dy - ab[1] * dx), D)
        run += L
    return S, D


def _s(x, a, b):
    k = np.clip((x - a) / (b - a), 0, 1)
    return k * k * (3 - 2 * k)


def height(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    s, d = path_uv(x, y)
    off = _s(np.abs(d), 1.2, 4.5)
    z = .30 * off * (np.sin(x * .9 + 1) * np.cos(y * .7) + .6 * np.sin(x * .37 + y * .5)) + .10 * off
    lip = 7.6 + .7 * np.sin(x * .55) + .4 * np.sin(x * 1.3 + 2)                    # the overlook's edge
    z = z - 34 * _s(y, lip, lip + 9) - .5 * _s(y, lip - 1.6, lip)
    back = np.where(x > 7, -4.6 - .4 * np.sin(x), -9.0)                            # the ravine behind; the ridge's near side further on
    back = np.where((x > 3) & (x <= 7), -9 + 4.4 * _s(x, 3, 7), back)
    cause = _s(np.abs(d), 1.7, 3.4)                                               # the path's causeway stays
    z = z - 26 * _s(-y, -back, -back + 6) * np.where(x > 4, 1, cause)
    z = z - 30 * _s(-x, 13, 20)
    return z


def mat_ground():
    """Cream connective tissue, soft as moss; the path is a flat strap of red fibres between two pale bands."""
    m, nt, N, L, out, p = OV._bsdf_mat('MuscleGround')
    g, _ = OV._noise_ramp(N, L, .55, '#dc8f78', '#f8cdb0', detail=6)
    tealy, _ = OV._noise_ramp(N, L, .8, '#3f9c8c', '#93d1ae', detail=5)
    pt = N.new('ShaderNodeTexNoise')
    pt.inputs['Scale'].default_value = .33
    L.new(N.new('ShaderNodeTexCoord').outputs['Object'], pt.inputs['Vector'])
    pt.inputs['Detail'].default_value = 5
    pk = ramp01(N, L, pt.outputs[0], .47, .56)
    g = mixc(N, L, pk, g, tealy)
    uv = N.new('ShaderNodeUVMap')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(uv.outputs[0], sep.inputs[0])
    red = fibre_colour(N, L, sep.outputs[0], sep.outputs[1], 9.0, .35, 11.0)
    ad = math_(N, L, 'ABSOLUTE', sep.outputs[0])
    wob = N.new('ShaderNodeTexNoise')
    wob.inputs['Scale'].default_value = 1.4
    ad = math_(N, L, 'ADD', ad, math_(N, L, 'MULTIPLY', math_(N, L, 'SUBTRACT', wob.outputs[0], .5), .22))
    col = mixc(N, L, ramp01(N, L, ad, 1.02, 1.06), red, ak.lin('#f6e8d2'))
    col = mixc(N, L, ramp01(N, L, ad, 1.24, 1.34), col, g)
    cr = N.new('ShaderNodeNewGeometry')
    sz = N.new('ShaderNodeSeparateXYZ')
    L.new(cr.outputs['Normal'], sz.inputs[0])
    cliff, _ = OV._noise_ramp(N, L, .5, '#a8584c', '#d98d70', detail=6)
    col = mixc(N, L, ramp01(N, L, sz.outputs[2], .82, .60), col, cliff)
    L.new(col, p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .85
    bump(N, L, p, sep.outputs[0], sep.outputs[1], 9.0, .35, .25)
    L.new(OV._hazed(nt, p.outputs[0], 30, 500, .85, HAZE), out.inputs['Surface'])
    return m


# ------------------------------------------------------------------ shader pieces
def math_(N, L, op, a, b=0.0):
    n = N.new('ShaderNodeMath')
    n.operation = op
    for i, v in enumerate((a, b)):
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            L.new(v, n.inputs[i])
    return n.outputs[0]


def ramp01(N, L, x, lo, hi, a=0.0, b=1.0):
    n = N.new('ShaderNodeMapRange')
    n.interpolation_type = 'SMOOTHSTEP'
    L.new(x, n.inputs['Value'])
    if lo > hi:
        lo, hi, a, b = hi, lo, b, a
    for k, v in (('From Min', lo), ('From Max', hi), ('To Min', a), ('To Max', b)):
        n.inputs[k].default_value = v
    return n.outputs[0]


def mixc(N, L, k, a, b, blend='MIX'):
    n = N.new('ShaderNodeMix')
    n.data_type, n.blend_type = 'RGBA', blend
    for i, v in ((0, k), (6, a), (7, b)):
        if isinstance(v, (tuple, list, float, int)):
            n.inputs[i].default_value = v
        else:
            L.new(v, n.inputs[i])
    return n.outputs[2]


def streaks(N, L, u, v, fu, fv, detail=3):
    c = N.new('ShaderNodeCombineXYZ')
    L.new(math_(N, L, 'MULTIPLY', u, fu), c.inputs[0])
    L.new(math_(N, L, 'MULTIPLY', v, fv), c.inputs[1])
    n = N.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value, n.inputs['Detail'].default_value = 1.0, detail
    L.new(c.outputs[0], n.inputs['Vector'])
    return n.outputs[0]


def fibre_colour(N, L, u, v, fu, fv, stripes, dark='#a52a3a', light='#f0806a', band=.22):
    """Long red fibres (streaks along v) with the fine cross stripes of skeletal muscle."""
    s = streaks(N, L, u, v, fu, fv)
    col = mixc(N, L, ramp01(N, L, s, .34, .66), ak.lin(dark), ak.lin(light))
    w = math_(N, L, 'SINE', math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', v, stripes * 6.283), math_(N, L, 'MULTIPLY', s, 7.0)))
    return mixc(N, L, ramp01(N, L, w, -.2, 1.0, 0, band), col, ak.lin('#ffc2a4'))


def bump(N, L, p, u, v, fu, fv, strength):
    b = N.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = strength
    b.inputs['Distance'].default_value = .05
    L.new(streaks(N, L, u, v, fu * 1.7, fv, 2), b.inputs['Height'])
    L.new(b.outputs[0], p.inputs['Normal'])


def mat_muscle(name, fu=26.0, fv=.25, stripes=3.0, haze=(40, 900, .84), dark='#a52a3a', light='#f0806a', seam=0.0, band=.2):
    """Red belly running into pearl tendon. UV: u round it (0..1), v along it in metres; colour attribute R: 1 belly, 0 tendon."""
    m, nt, N, L, out, p = OV._bsdf_mat(name)
    uv = N.new('ShaderNodeUVMap')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(uv.outputs[0], sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    red = fibre_colour(N, L, u, v, fu, fv, stripes, dark, light, band)
    s2 = streaks(N, L, u, v, fu * 1.6, fv * .7)
    pearl = mixc(N, L, ramp01(N, L, s2, .3, .7), ak.lin('#d9c3ac'), ak.lin('#fff4e2'))
    at = N.new('ShaderNodeAttribute')
    at.attribute_name = 'Col'
    sc = N.new('ShaderNodeSeparateColor')
    L.new(at.outputs['Color'], sc.inputs[0])
    k = math_(N, L, 'ADD', sc.outputs[0], math_(N, L, 'MULTIPLY', math_(N, L, 'SUBTRACT', s2, .5), .9))      # fibres and tendon interlock
    col = mixc(N, L, ramp01(N, L, k, .36, .58), pearl, red)
    groove = mixc(N, L, ramp01(N, L, sc.outputs[1], .0, .55, .62, 0), col, ak.lin('#7c1f36'))                          # darker between fascicles
    col = mixc(N, L, ramp01(N, L, k, .3, .6), col, groove)
    L.new(col, p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .62
    if 'Sheen Weight' in p.inputs:
        p.inputs['Sheen Weight'].default_value = .25
        p.inputs['Sheen Tint'].default_value = ak.lin('#ffd9c0')
    glow = N.new('ShaderNodeValue')
    glow.name, glow.outputs[0].default_value = 'Glow', seam
    p.inputs['Emission Color'].default_value = ak.lin('#4fe0cf')
    L.new(math_(N, L, 'MULTIPLY', ramp01(N, L, sc.outputs[1], .5, .05), glow.outputs[0]), p.inputs['Emission Strength'])
    bump(N, L, p, u, v, fu, fv, .35)
    L.new(OV._hazed(nt, p.outputs[0], *haze, HAZE), out.inputs['Surface'])
    return m


# ------------------------------------------------------------------ a muscle
def belly(name, coll, O, pts, rb, mat, rt=None, fasc=14, tend=.16, squash=1.0, n=72, ring=None, pts2=None, short=.30, thick=1.38, depth=.11, cast=True, cord=False):
    """A muscle along pts: belly radius rb, tendon radius rt, fasc fascicles round it. pts2: the line it takes when tight."""
    ring = ring or fasc * 6
    rt = rt or rb * .16
    s = np.linspace(0, 1, n)

    def line(P):
        P = ak.catmull([Vector(q) for q in P], 24)
        P = np.array([tuple(q[0]) for q in P])
        c = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        return np.stack([np.interp(s * c[-1], c, P[:, i]) for i in range(3)], 1), c[-1]

    def shape(P, a, rm):
        C, L = line(P)
        T = np.gradient(C, axis=0)
        T /= np.linalg.norm(T, axis=1, keepdims=True)
        X = np.empty_like(T)                                                     # one frame carried along, so nothing ever flips
        x0 = np.cross(T[0], (0, 0, 1.0) if abs(T[0][2]) < .95 else (0, 1.0, 0))
        for i in range(n):
            x0 = x0 - T[i] * (x0 @ T[i])
            x0 = x0 / np.linalg.norm(x0)
            X[i] = x0
        Z = np.cross(X, T)
        k = np.clip((s - a[0]) / (1 - a[0] - a[1]), 0, 1)
        w = np.sin(np.pi * k).clip(0) ** .72 * (not cord)
        r = rt + (rm - rt) * w
        th = np.linspace(0, 2 * np.pi, ring + 1)
        tw = .5 * (s - .5)
        ph = th[None] * fasc / 2 + tw[:, None] * fasc / 2
        rope = np.abs(np.cos(ph)) ** .55                                         # 1 on a fascicle's back, 0 between two
        rr = r[:, None] * (1 + depth * (rope - .6) * np.clip(w * 1.6, .25, 1)[:, None])
        co = C[:, None] + X[:, None] * (rr * np.cos(th))[..., None] + Z[:, None] * (rr * np.sin(th) * squash)[..., None]
        return co, w, rope, L
    te = tend if isinstance(tend, tuple) else (tend, tend)
    pull = short * (.5 - sum(te) / 2) * .55
    co, w, rope, L = shape(pts, te, rb)
    co2, w2, _, _ = shape(pts2 or pts, (te[0] + pull, te[1] + pull), rb * thick)
    idx = np.arange(n * (ring + 1)).reshape(n, ring + 1)
    f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.from_pydata(co.reshape(-1, 3).tolist(), [], f.tolist())
    me.polygons.foreach_set('use_smooth', [True] * len(f))
    uv = me.uv_layers.new(name='UVMap')
    U = np.stack([np.tile(np.linspace(0, 1, ring + 1), (n, 1)), np.tile((s * L)[:, None], (1, ring + 1))], -1).reshape(-1, 2)
    li = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get('vertex_index', li)
    uv.data.foreach_set('uv', U[li].astype(np.float32).ravel())
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    c = np.stack([np.tile(np.clip(w * 1.5, 0, 1)[:, None], (1, ring + 1)), rope, rope * 0, rope * 0 + 1], -1)
    ca.data.foreach_set('color', c.astype(np.float32).ravel())
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.location = O
    ob.shape_key_add(name='Basis', from_mix=False)
    k = ob.shape_key_add(name='Contract', from_mix=False)
    k.data.foreach_set('co', co2.astype(np.float32).reshape(-1))
    ob.visible_shadow = cast
    return ob


def blob(name, coll, O, c, r, mat, seed, amp=.22, n=40):
    """Soft tissue rock: a smooth lumpy mass."""
    rnd = np.random.default_rng(seed)
    part = ak.uv_sphere(V(0, 0, 0), (1, 1, 1), segs=n, rings=n // 2)
    P = np.array([tuple(v) for v in part['verts']])
    d = np.ones(len(P))
    for f in (1.6, 2.7, 4.6, 8):
        for _ in range(4):
            k = rnd.standard_normal(3)
            d += amp / f * np.sin(P @ (k / np.linalg.norm(k)) * f * 1.7 + rnd.uniform(0, 6))
    P = P * d[:, None] * np.array(r) + np.array(c)
    part['verts'] = [Vector(p) for p in P]
    ob = OV.part_obj(name, coll, part, mat)
    ob.location = O
    return ob


def mat_rock():
    m, nt, N, L, out, p = OV._bsdf_mat('SoftRock')
    a, _ = OV._noise_ramp(N, L, .5, '#b56f5c', '#e8b48e', detail=7)
    tc = N.new('ShaderNodeTexCoord')
    sp = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sp.inputs[0])
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = .5
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    band = math_(N, L, 'SINE', math_(N, L, 'ADD', math_(N, L, 'MULTIPLY', sp.outputs[2], 5.0), math_(N, L, 'MULTIPLY', nz.outputs[0], 14.0)))
    a = mixc(N, L, ramp01(N, L, band, .2, 1, 0, .4), a, ak.lin('#f6dcb8'))
    geo = N.new('ShaderNodeNewGeometry')
    sn = N.new('ShaderNodeSeparateXYZ')
    L.new(geo.outputs['Normal'], sn.inputs[0])
    top = math_(N, L, 'ADD', sn.outputs[2], math_(N, L, 'MULTIPLY', nz.outputs[0], .5))
    a = mixc(N, L, ramp01(N, L, top, .95, 1.12), a, ak.lin('#7fb5a2'))
    L.new(a, p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .85
    L.new(OV._hazed(nt, p.outputs[0], 35, 700, .85, HAZE), out.inputs['Surface'])
    return m


def mat_glow(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = ak.lin(col)
    p.inputs['Emission Color'].default_value = ak.lin(col)
    p.inputs['Emission Strength'].default_value = strength
    return m


def tuft(coll, name, mat, rnd, blades=11, h=.34, curl=.5):
    """A tuft of soft fibres, for scattering."""
    vs, fs = [], []
    for _ in range(blades):
        a, hh, lean = rnd.uniform(0, 6.283), h * rnd.uniform(.6, 1.15), rnd.uniform(.15, .6)
        d, sd = V(math.cos(a), math.sin(a), 0), V(-math.sin(a), math.cos(a), 0)
        o, b = d * rnd.uniform(0, .06), len(vs)
        for i in range(6):
            k = i / 5
            q = o + d * (lean * hh * k ** 1.8) + V(0, 0, hh * (k - curl * lean * k ** 3))
            wd = .011 * (1 - k * .75)
            vs += [q - sd * wd, q + sd * wd]
        fs += [(b + 2 * i, b + 2 * i + 1, b + 2 * i + 3, b + 2 * i + 2) for i in range(5)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([OV.GROW(v) if False else tuple(v) for v in vs], [], fs)
    me.materials.append(mat)
    me.polygons.foreach_set('use_smooth', [True] * len(fs))
    return me


def mat_tuft(name, a, b):
    m, nt, N, L, out, p = OV._bsdf_mat(name)
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Object'], sep.inputs[0])
    L.new(mixc(N, L, ramp01(N, L, sep.outputs[2], 0, .3), ak.lin(a), ak.lin(b)), p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .8
    L.new(OV._hazed(nt, p.outputs[0], 30, 400, .8, HAZE), out.inputs['Surface'])
    return m


def sky():
    wd = OV.world_sky()
    r = next(n for n in wd.node_tree.nodes if n.type == 'VALTORGB').color_ramp
    for e, c in zip(sorted(r.elements, key=lambda e: e.position), ('#d98a66', '#ffcf86', '#f7a56c', '#2f7fbb')):
        e.color = ak.lin(c)
    r.elements[-1].position, r.elements[-2].position = .36, .13
    return wd


# ------------------------------------------------------------------ the set
def build(coll, origin):
    O = Vector(origin)
    rnd = random.Random(8)
    S = dict(O=O, world=sky())
    sun = ak.sun('MuscleSun', (0, 0, 0), energy=3.3, color='#ffe4bc', angle=1.6)
    sun.rotation_euler = SUN_DIR.to_track_quat('-Z', 'Y').to_euler()
    S['sun'] = sun
    # the overlook
    xs, ys = np.arange(-20, 46, .14), np.arange(-30, 18, .14)
    X, Y = np.meshgrid(xs, ys)
    Z = height(X, Y)
    g = OV.heightfield('MuscleGround', coll, xs, ys, Z, mat_ground(), V(0, 0, 0))
    g.location = O
    s, d = path_uv(X, Y)
    uv = g.data.uv_layers.new(name='UVMap')
    li = np.empty(len(g.data.loops), np.int32)
    g.data.loops.foreach_get('vertex_index', li)
    uv.data.foreach_set('uv', np.stack([d.ravel(), s.ravel()], -1)[li].astype(np.float32).ravel())
    S['ridge'] = g
    near = mat_muscle('MuscleNear', 34, .8, 7.0, (30, 500, .82))
    mid = mat_muscle('MuscleMid', 44, .10, 1.6, (40, 520, .80), band=.12)
    far = mat_muscle('MuscleFar', 60, .02, .3, (60, 700, .93), '#b03a4c', '#f58f7c', band=.08)
    rock = mat_rock()
    S['near'] = near
    S['pulse'] = []                                            # (object, period, phase, how much)

    def add(ob, per, ph, amt=1.0):
        S['pulse'].append((ob, per, ph, amt))
        return ob
    def grid(A, x, y):
        i, j = (y - ys[0]) / .14, (x - xs[0]) / .14
        a, b = min(max(int(i), 0), len(ys) - 2), min(max(int(j), 0), len(xs) - 2)
        u, w = i - a, j - b
        return float((A[a, b] * (1 - w) + A[a, b + 1] * w) * (1 - u) + (A[a + 1, b] * (1 - w) + A[a + 1, b + 1] * w) * u)
    hz = lambda x, y: grid(Z, x, y)
    # ---- the Tendon Gate: two soft-rock shoulders, two great tendons that cross above the way in, each pulled by its muscle
    for sd in (-1, 1):
        blob(f'GateRock{sd}', coll, O, (sd * 5.0, -7.3, .2), (2.3, 2.1, 3.3), rock, 20 + sd)
        blob(f'GateFoot{sd}', coll, O, (sd * 3.3, -6.6, -.2), (1.1, 1.0, 1.0), rock, 30 + sd)
        blob(f'GateBack{sd}', coll, O, (sd * 9.4, -13.0, -2.5), (3.6, 3.0, 6.4), rock, 40 + sd)
        add(belly(f'GateTendon{sd}', coll, O, [(sd * 2.5, -6.5, -.5), (sd * 2.55, -6.7, 1.6), (sd * 1.75, -7.0, 3.5), (sd * -.4, -7.2 - .25 * sd, 5.1), (sd * -3.2, -7.4 - .3 * sd, 6.3), (sd * -6.6, -8.4, 7.6)],
                  .74, near, .27, 12, .30, 1, 90, short=.2, thick=1.18), 5.2, 1.3 * sd)
        for i in range(3 if sd < 0 else 0):                     # cords from the shoulder down to the ground
            add(belly(f'GateGuy{sd}{i}', coll, O, [(sd * (4.4 + i * .5), -6.6 + .1 * i, 2.9 - .45 * i), (sd * (3.6 + i * .8), -4.6 + .1 * i, 1.0 - .2 * i), (sd * (3.5 + i * .95), -3.4 + .3 * i, -.35)],
                      .17 - .02 * i, near, .055, 7, .2, 1, 40, thick=1.25), 4.4, i * 1.1 + sd)
    # ---- muscles that rise out of the ground and dive back in, and rocks between them
    arcs = [((-4.4, 3.6), (-8.6, 5.6), 2.1, .52), ((-5.6, .4), (-10.6, 2.6), 2.8, .66), ((-4.6, -2.0), (-8.8, -4.6), 1.5, .42), ((4.6, 5.6), (8.6, 6.9), 1.7, .46), ((9.4, 5.0), (15.2, 6.4), 3.0, .72),
            ((16.5, 5.2), (22.5, 6.2), 2.2, .6), ((-10.4, 5.4), (-13.4, 1.5), 3.6, .7), ((3.4, -3.2), (6.4, -4.2), .9, .26), ((23.5, 4.8), (30, 6.0), 3.2, .8)]
    for i, (a, b, h, r) in enumerate(arcs):
        a, b = V(*a, hz(*a) - .35), V(*b, hz(*b) - .35)
        m, sdv = (a + b) / 2, V(-(b - a).y, (b - a).x, 0).normalized()
        for j in range(3):
            o = sdv * (j - 1) * r * 1.35
            q = [a + o * .55, a.lerp(m, .45) + o + V(0, 0, h * (.72 - .1 * j)), m + o * 1.1 + V(0, 0, h * (1 - .13 * abs(j - 1))), b.lerp(m, .45) + o + V(0, 0, h * (.72 + .05 * j)), b + o * .55]
            add(belly(f'Arc{i}_{j}', coll, O, q, r * (1 - .15 * j), near, r * .24, 11, .17, .92, 60, thick=1.26), 4.6 + .35 * i % 1.6, i * .9 + j * .35)
    for i, (x, y, r) in enumerate(((-3.6, 5.9, .75), (-7.0, 3.6, .9), (-6.4, -3.6, .8), (5.6, 4.6, .55), (12.5, 4.2, .8), (8.4, 6.6, 1.1), (19.5, 6.3, 1.3), (-11.8, 3.6, 1.6), (4.8, -2.4, .4), (26, 3.9, .7))):
        blob(f'Rock{i}', coll, O, (x, y, hz(x, y) + r * .15), (r, r * .9, r * .75), rock, i, n=28)
    # ---- tufts of loose fibre, and teal motor points: buds on stalks that light as a signal reaches them
    ta, tb = mat_tuft('TuftRose', '#c9566a', '#ffd0bc'), mat_tuft('TuftTeal', '#1f7f78', '#a6f0d2')
    kinds = [tuft(coll, f'Tuft{i}', (tb, ta, tb)[i % 3], rnd, 12, .26 + .05 * (i % 4)) for i in range(6)]
    n = 0
    while n < 4200:
        x, y = rnd.uniform(-13, 32), rnd.uniform(-8.5, 8.2)
        z = hz(x, y)
        if abs(grid(d, x, y)) < 1.45 or z < -1.2 or (math.sin(x * 1.1 + 2) * math.cos(y * 1.3) + rnd.uniform(-.6, .6)) < -.35:
            continue
        o = bpy.data.objects.new('TuftI', kinds[rnd.randrange(6)])
        coll.objects.link(o)
        k = rnd.uniform(.6, 1.35)
        o.location, o.scale, o.rotation_euler = O + V(x, y, z - .02), (k, k, k), (rnd.uniform(-.15, .15), rnd.uniform(-.15, .15), rnd.uniform(0, 6.28))
        n += 1
    stalk = OV.mat_plain('BudStalk', '#e9c9a4', .7, (30, 400, .8))
    S['buds'] = []
    for i, (x, y) in enumerate(((-3.1, 3.9), (-3.5, 4.3), (-2.9, 4.6), (4.0, 4.3), (4.4, 4.6), (-4.1, -.9), (-4.5, -.5), (3.4, -2.2), (8.6, 4.4), (9.1, 4.0), (11.8, 4.9), (14.8, 4.5), (15.3, 4.1), (18.2, 4.7), (-6.8, 1.9), (2.9, 6.1), (-2.7, -4.3), (2.8, -4.5))):
        z, h = hz(x, y), rnd.uniform(.32, .7)
        m = mat_glow(f'Bud{i}', '#37d3c2', 1.5)
        mb = ak.MeshBuilder(f'MotorPoint{i}')
        dx, dy = rnd.uniform(-.14, .14), rnd.uniform(-.14, .14)
        mb.add(ak.tube([V(x, y, z - .05), V(x + dx * .3, y + dy * .3, z + h * .55), V(x + dx, y + dy, z + h)], [.024, .015, .013], ring=8), stalk)
        mb.add(ak.uv_sphere(V(x + dx, y + dy, z + h + .05), (.075, .075, .085), segs=16, rings=10), m)
        o = mb.build(coll)
        o.location = O
        S['buds'].append((m, i * .37 + x * .15))
    # ---- the tendon bridge, slack until it is called on, and the crag it runs to
    a, b = BR_A, BR_B
    d = b - a
    sag = lambda h: [a, *(a + d * k + V(0, 0, -h * 4 * k * (1 - k)) for k in (.16, .33, .5, .67, .84)), b]
    S['bridge'] = [belly(f'Bridge{i}', coll, O, [q + V(0, (i - 1) * 1.7, -.3 * abs(i - 1)) for q in sag(9.0)], 1.35, mid, .42, 12, .17, .8, 120,
                         pts2=[q + V(0, (i - 1) * 1.7, -.2 * abs(i - 1)) for q in sag(-2.6)], short=.35, thick=1.4) for i in range(3)]
    for i, (c, r) in enumerate((((a.x - 6, a.y + 1, a.z - 9), (8.5, 7, 11)), ((a.x - 17, a.y + 6, a.z - 12), (11, 9, 17)), ((b.x + 6.5, b.y + 1, b.z - 9), (8.5, 7, 11)), ((b.x + 18, b.y + 6, b.z - 12), (11, 9, 18)))):
        blob(f'Crag{i}', coll, O, c, r, rock, 62 + i, n=56)
    for i in range(5):
        for sd, e in ((-1, a), (1, b)):
            x, y = e.x + sd * 4.5, e.y - 3 + i * 2.2
            add(belly(f'CragArc{sd}{i}', coll, O, [(x - 5, y, e.z - 4), (x - 3, y + .3, e.z + 1.6), (x, y, e.z + 2.6 + .3 * i), (x + 3.4, y + .3, e.z + 1.4), (x + 6, y, e.z - 4)], 1.05, mid, .25, 10, .16, .9, 48), 5, i * .5 + sd)
    # ---- the country: long ridges of muscle lying across the valley, tethered by tendon, breathing in slow waves
    fx, fy = np.linspace(-700, 700, 150), np.linspace(20, 1500, 150)
    FX, FY = np.meshgrid(fx, fy)
    fz = -46 + 9 * np.sin(FX * .021 + 1) * np.cos(FY * .017) + 40 * _s(np.abs(FX), 160, 560)
    fm = OV.mat_plain('ValleyFloor', '#5fae98', .95, (60, 620, .95))
    next(nd for nd in fm.node_tree.nodes if nd.type == 'EMISSION').inputs['Color'].default_value = ak.lin(HAZE)
    OV.heightfield('ValleyFloor', coll, fx, fy, fz, fm, V(0, 0, 0)).location = O
    r2 = random.Random(3)
    for i in range(21):
        y = 92 + i * 34 + i * i * 2.2
        cx = r2.uniform(-60, 60) + (55 if i % 2 else -55) * (1 + i * .05)
        half, r = 95 + i * 13 + r2.uniform(-15, 15), 9 + i * 1.7 + r2.uniform(-2, 3)
        z = -42 + i * .9
        ya = r2.uniform(-.32, .32)
        P = [(cx + half * k, y + half * k * ya + r2.uniform(-6, 6), z + r * .7 * (1 - (abs(k)) ** 1.5) - 6 - 14 * (abs(k) == 1) - 7 * (abs(k) == .55)) for k in (-1, -.55, 0, .55, 1)]
        for j in range(3 if i < 12 else 2):
            q = [(a_ + (j - 1) * 6, b_ + (j - 1) * r * 1.25, c_ + (j == 1) * r * .35) for a_, b_, c_ in P]
            add(belly(f'Hill{i}_{j}', coll, O, q, r * (1 if j == 1 else .8), far, r * .15, 17, .035, .95, 64, cast=i < 8, depth=.15, thick=1.22, short=.2), 4.2 + (i * 7 % 5) * .42, i * .55 + j * .25)
    # upright country at the sides, so the view is framed, not open
    for i, (x, y, h, r) in enumerate(((-60, 74, 54, 7), (-84, 104, 72, 10), (56, 84, 54, 7.5), (86, 120, 78, 11), (-125, 180, 92, 15), (138, 210, 104, 17), (-190, 320, 125, 24), (205, 350, 140, 26))):
        si = 1 if x < 0 else -1
        for j in range(3):
            o = (j - 1) * r * 1.15
            q = [(x + o, y, -50), (x + o * 1.15 - 3 * si, y + 3, -48 + h * .33), (x + o * .85 + 3 * si, y + 5, -48 + h * .68), (x + o * .5 + 14 * si, y + 9, -48 + h * .97), (x + o * .4 + h * .52 * si, y + 22, -48 + h * .86),
                 (x + o * .5 + h * .8 * si, y + 36, -48 + h * .42), (x + o * .6 + h * .98 * si, y + 48, -62)]
            add(belly(f'Tower{i}_{j}', coll, O, q, r, far if y > 100 else mid, r * .17, 14, (.08, .42), 1, 84, depth=.15, thick=1.2, short=.2), 4.8 + j * .3, i * .8 + j * .4)
    pearl = mat_muscle('Cords', 30, .05, .1, (60, 1000, .82))                       # great cords across the gaps
    for i, (a_, b_, s_, r) in enumerate((((-60, 96, 24), (66, 108, 34), 16, 1.5), ((-108, 152, 52), (118, 178, 60), 26, 2.6), ((-66, 94, 14), (-8, 200, -8), 9, 1.3), ((72, 106, 18), (20, 240, -4), 12, 1.6), ((-165, 274, 90), (182, 304, 100), 36, 4))):
        a_, b_ = V(*a_), V(*b_)
        belly(f'Cord{i}', coll, O, [V(a_.x * 1.75, a_.y + 14, -60), V(a_.x * 1.4, a_.y + 8, a_.z * .75), *(a_.lerp(b_, k) - V(0, 0, s_ * 4 * k * (1 - k)) for k in (0, .25, .5, .75, 1)), V(b_.x * (1.4 if b_.x > 40 else 1), b_.y + 8, b_.z * .75 - 8), V(b_.x * (1.75 if b_.x > 40 else 1), b_.y + 14, -60)], r, pearl, r, 9, .3, 1, 60, cast=False, cord=True)
    # ---- the first station, down the path: the gluteals as three platforms, largest to smallest
    for i, (x, r, h) in enumerate(((17.6, 1.35, .55), (20.6, 1.0, .5), (22.9, .7, .45))):
        z = hz(x, 1.8)
        add(belly(f'Glute{i}', coll, O, [(x - r * 1.25, 2.6, z + .15), (x - r * .5, 2.4, z + h), (x + r * .4, 2.3, z + h), (x + r * 1.25, 2.2, z + .1)], r * .75, near, .14, 10, .1, .62, 50, thick=1.15), 5, i)
    m = OV.mat_soft('WarmCloud', '#fff0d8', .8, 1.0)
    for k in range(15):
        w = rnd.uniform(380, 900)
        OV.card(f'WCloud{k}', coll, w, w * rnd.uniform(.26, .4), m, O + V(rnd.uniform(-1700, 1700), rnd.uniform(1700, 2600), rnd.uniform(190, 720)))
    # drifting motes
    gold = mat_glow('Mote', '#ffd98a', 5)
    me = bpy.data.meshes.new('Mote')
    pt = ak.uv_sphere(V(0, 0, 0), (.011, .011, .011), segs=8, rings=6)
    me.from_pydata([tuple(v) for v in pt['verts']], [], pt['faces'])
    me.materials.append(gold)
    S['motes'] = []
    for i in range(110):
        o = bpy.data.objects.new(f'Mote{i}', me)
        coll.objects.link(o)
        o.visible_shadow = False
        S['motes'].append((o, V(rnd.uniform(-7, 16), rnd.uniform(-6, 9), rnd.uniform(.3, 4)), rnd.uniform(0, 6.28)))
    print('MUSCLE MAYHEM built', len(S['pulse']), 'muscles', flush=True)
    return S


def beat(x):
    """One slow contraction per unit: draw in, hold, let go, rest."""
    x %= 1.0
    if x < .32:
        return float(_s(x, 0, .32))
    return 1.0 - float(_s(x, .42, .82))


def animate(S, t):
    for ob, per, ph, amt in S['pulse']:
        ob.data.shape_keys.key_blocks['Contract'].value = amt * beat(t / per + ph * .21)
    for m, ph in S['buds']:
        m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = .7 + 5.5 * max(0.0, math.sin(t * 1.35 - ph * 2)) ** 6
    for o, p, ph in S['motes']:
        o.location = S['O'] + p + V(.5 * math.sin(t * .23 + ph), .4 * math.cos(t * .19 + ph * 2), .35 * math.sin(t * .31 + ph * 3))


def bridge(S, k, t=0.0):
    for i, b in enumerate(S['bridge']):
        b.data.shape_keys.key_blocks['Contract'].slider_max = 1.2
        b.data.shape_keys.key_blocks['Contract'].value = k + .025 * math.sin(t * 1.3 + i)


if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    val = lambda k, d: argv[argv.index(k) + 1] if k in argv else d
    ak.reset()
    ak.setup_render(960, 540, samples=16)
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    S = build(ak.collection('Muscle'), V(0, 0, 0))
    cam = ak.camera('Cam', (0, 0, 0), (0, 0, 0), lens=24)
    cam.data.clip_end = 5000
    sc.camera = cam
    shots = {'vista': ((1.0, 2.5, 3.0), (-6, 120, 4), 22), 'gate': ((-.3, -12.0, 1.9), (-.2, 3, 1.4), 24), 'back': ((1.6, 3.2, 1.5), (-.2, -5, 1.5), 28),
             'side': ((6.0, -4.3, 1.5), (6.2, 3, 1.35), 24), 'bridge': ((.6, -3.4, 1.8), (-3.4, 30, .2), 28), 'talk': ((0, -2.6, 1.5), (0, 3, 1.35), 32)}
    out = os.path.join(HERE, 'renders', 'muscle')
    os.makedirs(out, exist_ok=True)
    for nm in val('--shots', ','.join(shots)).split(','):
        animate(S, float(val('--t', '1.5')))
        bridge(S, 1.0 if nm == 'bridge' else 0)
        cam.location = shots[nm][0]
        ak.look_at(cam, V(*shots[nm][1]))
        cam.data.lens = shots[nm][2]
        sc.render.filepath = os.path.join(out, nm + '.png')
        bpy.ops.render.render(write_still=True)
