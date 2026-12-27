"""The path inside the giant's skull where the Nerve Gate stands (gate3d.py), and the gate itself.

Local coordinates: the path runs along +Y (the way on, to the daylight), the floor is z 0. The gate is in the right-hand wall and
faces -X. It is not Dr Dissection's violet swirl: twelve strands of light, one for each cranial nerve, come out of twelve small
openings in the bone, run to the rim and weave it, and the rim opens on a deep turquoise place where nerve cells drift.
"""
import math
import os
import random

import bpy
import numpy as np
from mathutils import Vector

import akcore as ak
import cranium as CR
import jungle as JG
import overlook as OV
from portal3d import NB, blended, OCTA_V, OCTA_F, _mesh, _clones

V = OV.V
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cheat_tex')
G = V(3.35, 1.3, 1.78)                   # the middle of the gate's mouth
RY, RZ = 1.02, 1.36                      # its half width and half height
TUBE = .105                              # how thick the woven rim is
Y0, Y1 = -19.0, 25.0
SUN_TO = V(-.42, .50, .92).normalized()
CRACKS = [(V(-1.2, 5.5, 0), 2.6, .8, .3), (V(-1.6, -5.5, 0), 2.4, .7, 1.2), (V(.9, 12.5, 0), 2.4, .9, 2.2), (V(-.4, -12.5, 0), 2.0, .6, .5), (V(-2.4, 0.2, 0), 1.5, .45, 1.9)]
_sm = CR._sm
PAIR = None                              # two colour ramps instead of one: (first, second, where the second starts), for plexus_gate.py


def on_rim(s, a, d):
    """s: 1 on the rim (more is further out), a: angle, d: metres out of the wall toward the path."""
    return V(G.x - d, G.y + s * RY * math.cos(a), G.z + s * RZ * math.sin(a))


# ------------------------------------------------------------------ the passage
def wall(a, y):
    w = 4.05 + .35 * np.sin(y * .42 + 1) + .22 * np.sin(y * 1.07 + 2 * a) + .5 * _sm(np.abs(y - 1.3), 3, 9) * .4
    h = 4.7 + .5 * np.sin(y * .31) + .25 * np.sin(y * .9 + 3 * a)
    n = 2.5
    p = lambda v: np.sign(v) * np.abs(v) ** (2 / n)
    k = 1 + .02 * np.sin(5 * a + 1.7 * y) + .014 * np.sin(9 * a - 2.3 * y)
    # ribs of bone arching over the path
    rib = sum(np.exp(-((y - c) / .42) ** 2) for c in (-15.5, -9.2, -3.6, 6.4, 11.8, 17.6, 22.5))
    k = k * (1 - .085 * rib)
    return w * p(np.cos(a)) * k, .9 + h * p(np.sin(a)) * k


def floor_z(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    c = .35 * np.sin(y * .33)
    e = _sm(np.abs(x - c), 1.9, 4.4)
    near = np.exp(-((y - G.y) / 1.7) ** 2) * (x > 0)
    return e * (.75 - .55 * near) + .05 * np.sin(x * 2.1 + y) * e + .02 * np.sin(y * 1.3 + x * 3)


def passage(coll, O, M):
    a = np.linspace(-.17 * np.pi, 1.17 * np.pi, 260)
    y = np.linspace(Y0, Y1, 420)
    A, Y = np.meshgrid(a, y)
    X, Z = wall(A, Y)
    cut = np.full(X.shape, 9.0)
    for n, (fp, la, lb, turn) in enumerate(CRACKS):
        s = 5.0 / SUN_TO.z
        c = fp + SUN_TO * s
        u = (X - c.x) * math.cos(turn) + (Y - c.y) * math.sin(turn)
        v = -(X - c.x) * math.sin(turn) + (Y - c.y) * math.cos(turn)
        v = v - .2 * la * np.sin(u / la * 3 + n)
        q = np.hypot(u / la, v / lb) / CR.jag(np.arctan2(v / lb, u / la), 60 + n, .34) - 1
        cut = np.where(Z > 3.4, np.minimum(cut, q), cut)
    q = np.hypot((Y - G.y) / RY, (Z - G.z) / RZ) - 1.35                                    # room for the gate
    cut = np.where(X > 0, np.minimum(cut, q), cut)
    ob = CR.grid_obj('SkullPath', coll, O, X, Y, Z, A / 2.6 + .3, Y / 11 + .5, M['wall'], cut=cut)
    so = ob.modifiers.new('Thick', 'SOLIDIFY')
    so.thickness, so.offset = .7, -1
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))      # worked out once, not on every frame
    ob.modifiers.clear()
    ob.data = me
    XX, YY = np.meshgrid(np.linspace(-5.2, 5.2, 110), np.linspace(Y0, Y1 + 12, 420))
    fl = CR.grid_obj('PathFloor', coll, O, XX, YY, floor_z(XX, YY), .5 + XX / 26, .5 + YY / 40, M['floor'])
    # the bone swells up round the gate, and its throat turns inward
    aa = np.linspace(0, 2 * np.pi, 160, endpoint=False)
    s = np.concatenate([np.linspace(.90, 1.0, 6), np.linspace(1.03, 2.15, 40)])
    AA, SS = np.meshgrid(aa, s)
    wob = 1 + .035 * np.sin(3 * AA + 1) + .025 * np.sin(7 * AA) * (SS > 1.05)
    YY, ZZ = G.y + SS * RY * np.cos(AA) * wob, G.z + SS * RZ * np.sin(AA) * wob
    wx = wall(np.arcsin(np.clip((ZZ - .9) / 4.9, -.6, .95)), YY)[0]
    lip = G.x + .10 * np.cos((SS - 1.0) * 5) * 0 + .55 * _sm(SS, 1.0, .88)
    XX = np.where(SS <= 1.0, lip, G.x - .04 + (np.maximum(wx, G.x) - G.x + .35) * _sm(SS, 1.10, 2.1) ** 1.2 + .035 * np.sin(5 * AA + SS * 9) * _sm(SS, 1.1, 1.4))
    collar = CR.grid_obj('GateCollar', coll, O, XX, YY, ZZ, AA / 6.283 * 2, SS * .45, M['wall'], wrap=True, flip=True)
    for o in (ob, collar):
        o.visible_shadow = True
    return ob, fl, collar


def daylight(name, col, strength):
    return CR.mat_emit(name, col, strength)


# ------------------------------------------------------------------ the gate's materials
def strand_mat():
    """U: how far along its strand; W: which strand. T time, G grown 0..1, P the strength of the pulses, S a surge."""
    m = bpy.data.materials.new('NerveStrand')
    b = NB(m)
    T = b.time()
    vals = {}
    for k in 'GPS':
        n = b.N.new('ShaderNodeValue')
        n.name = k
        vals[k] = n.outputs[0]
    sep = b.N.new('ShaderNodeSeparateXYZ')
    b.L.new(b.N.new('ShaderNodeTexCoord').outputs['UV'], sep.inputs[0])
    u, w = sep.outputs[0], b.math('FLOOR', sep.outputs[1])
    ph = b.math('FRACT', b.math('MULTIPLY', w, .6180))
    f = b.math('FRACT', b.math('ADD', b.math('SUBTRACT', b.math('MULTIPLY', u, 2.4), b.math('MULTIPLY', T, .62)), ph))
    pulse = b.math('POWER', b.math('SUBTRACT', 1.0, b.math('ABSOLUTE', b.math('SUBTRACT', b.math('MULTIPLY', f, 2.0), 1.0))), 14.0)
    f2 = b.math('FRACT', b.math('ADD', b.math('SUBTRACT', b.math('MULTIPLY', u, 5.0), b.math('MULTIPLY', T, 1.9)), ph))
    surge = b.math('MULTIPLY', b.math('POWER', f2, 5.0), vals['S'])
    # the growing tip burns brightest
    gone = b.math('SUBTRACT', b.math('ADD', vals['G'], b.math('MULTIPLY', b.math('SUBTRACT', vals['G'], 1.0), b.math('MULTIPLY', ph, .22))), u)
    tip = b.math('MULTIPLY', b.math('EXPONENT', b.math('MULTIPLY', b.math('MAXIMUM', gone, 0.0), -38.0)), b.math('LESS_THAN', vals['G'], .999))
    hot = b.math('ADD', b.math('ADD', b.math('MULTIPLY', pulse, vals['P']), surge), b.math('MULTIPLY', tip, 2.0))
    base = b.ramp(ph, [(0.0, '#e8a000'), (.35, '#ffc400'), (.65, '#f2b000'), (1.0, '#ffd23c')])
    if PAIR:
        base = b.mixrgb('MIX', b.ramp(ph, PAIR[0]), b.ramp(ph, PAIR[1]), b.math('GREATER_THAN', w, PAIR[2]))
    white = b.mixrgb('MIX', '#ffd870', '#a4dcff', b.math('GREATER_THAN', w, PAIR[2])) if PAIR else '#fff3cf'
    col = b.mixrgb('MIX', base, white, b.math('MINIMUM', hot, 1.0))
    st = b.math('ADD', b.math('ADD', .45, b.math('MULTIPLY', vals['P'], .45 if not PAIR else .2)), b.math('MULTIPLY', hot, 3.2 if not PAIR else 1.5))
    lw = b.N.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = .5
    core = b.math('SUBTRACT', 1.0, b.math('MULTIPLY', lw.outputs['Facing'], .75))
    b.out(b.see_through(b.math('MULTIPLY', b.math('GREATER_THAN', gone, 0.0), core), b.emission(col, st)))
    return m, {k: m.node_tree.nodes[k].outputs[0] for k in 'TGPS'}


def tunnel_mat():
    """The walls of the place beyond: a web of nerve fibres flowing away from us."""
    m = bpy.data.materials.new('GateTunnel')
    m.use_backface_culling = False
    b = NB(m)
    T = b.time()
    sep = b.N.new('ShaderNodeSeparateXYZ')
    b.L.new(b.N.new('ShaderNodeTexCoord').outputs['UV'], sep.inputs[0])
    a, d = b.math('MULTIPLY', sep.outputs[0], 6.28318), sep.outputs[1]
    tw = b.math('ADD', a, b.math('ADD', b.math('MULTIPLY', d, 1.3), b.math('MULTIPLY', T, .10)))
    fl = b.math('SUBTRACT', b.math('MULTIPLY', d, 5.0), b.math('MULTIPLY', T, .55))
    vec = b.combine(b.math('MULTIPLY', b.math('COSINE', tw), 1.5), b.math('MULTIPLY', b.math('SINE', tw), 1.5), fl)
    wn = b.N.new('ShaderNodeTexNoise')
    b.L.new(vec, wn.inputs['Vector'])
    wn.inputs['Scale'].default_value = 1.3
    wm = b.N.new('ShaderNodeVectorMath')
    wm.operation = 'MULTIPLY_ADD'
    b.L.new(wn.outputs['Color'], wm.inputs[0])
    wm.inputs[1].default_value = (.7, .7, .7)
    b.L.new(vec, wm.inputs[2])

    def web(scale, k):
        v = b.N.new('ShaderNodeTexVoronoi')
        v.feature = 'DISTANCE_TO_EDGE'
        v.inputs['Scale'].default_value = scale
        b.L.new(wm.outputs[0], v.inputs['Vector'])
        return b.math('EXPONENT', b.math('MULTIPLY', v.outputs['Distance'], -k))
    w1, w2 = web(1.25, 26.0), web(3.1, 34.0)
    mist = b.noise(vec, .8, 5.0, .6, .4)
    col = b.ramp(mist, [(.30, '#000910'), (.50, '#01222e'), (.68, '#045568'), (.88, '#15a0ac')])
    run = b.math('POWER', b.math('MAXIMUM', b.math('SINE', b.math('ADD', b.math('MULTIPLY', fl, 2.6), b.math('MULTIPLY', a, 2.0))), 0.0), 6.0)
    fib = b.mixrgb('MIX', '#12c8d8', '#ffb545', run)
    col = b.mixrgb('ADD', col, fib, b.math('MULTIPLY', w1, b.math('ADD', .9, b.math('MULTIPLY', run, 2.4))))
    col = b.mixrgb('ADD', col, '#1fa8a8', b.math('MULTIPLY', w2, .5))
    far = b.math('POWER', d, 5.0)
    col = b.mixrgb('ADD', col, '#aefcf0', b.math('MULTIPLY', far, 1.3))
    b.out(b.emission(col, b.math('ADD', .8, b.math('MULTIPLY', far, .5))))
    return m


def skin_mat():
    """A film of light over the mouth, like still water: slow rings, and one great ring as it opens (K: 0 shut .. 1 open)."""
    m = bpy.data.materials.new('GateSkin')
    blended(m)
    m.use_backface_culling = False
    b = NB(m)
    T = b.time()
    kn = b.N.new('ShaderNodeValue')
    kn.name = 'K'
    K = kn.outputs[0]
    oc = b.N.new('ShaderNodeTexCoord').outputs['Object']
    sep = b.N.new('ShaderNodeSeparateXYZ')
    b.L.new(oc, sep.inputs[0])
    y, z = b.math('DIVIDE', sep.outputs[1], RY), b.math('DIVIDE', sep.outputs[2], RZ)
    r = b.math('SQRT', b.math('ADD', b.math('MULTIPLY', y, y), b.math('MULTIPLY', z, z)))
    n = b.noise(b.combine(b.math('MULTIPLY', y, 1.4), b.math('MULTIPLY', z, 1.8), b.math('MULTIPLY', T, .25)), 1.6, 4.0, .55, .8)
    rip = b.math('SINE', b.math('SUBTRACT', b.math('ADD', b.math('MULTIPLY', r, 17.0), b.math('MULTIPLY', n, 9.0)), b.math('MULTIPLY', T, 2.1)))
    rip = b.math('POWER', b.math('MAXIMUM', rip, 0.0), 9.0)
    caus = b.math('POWER', b.math('MAXIMUM', b.math('SUBTRACT', 1.0, b.math('ABSOLUTE', b.math('MULTIPLY', b.math('SUBTRACT', n, .5), 9.0))), 0.0), 3.0)
    lip = b.math('POWER', b.math('MINIMUM', r, 1.0), 12.0)
    a = b.math('ADD', b.math('ADD', b.math('MULTIPLY', rip, .10), b.math('MULTIPLY', caus, .07)), b.math('MULTIPLY', lip, .55))
    # opening: the light tears back from the middle, with a bright edge
    e = b.math('SUBTRACT', b.math('ADD', r, b.math('MULTIPLY', b.math('SUBTRACT', n, .5), .55)), b.math('SUBTRACT', b.math('MULTIPLY', K, 1.9), .42))
    wn = b.N.new('ShaderNodeValue')                                              # how solid the shut film is (a gate that stands in the open is clear before it wakes)
    wn.name = 'W'
    wn.outputs[0].default_value = 1.0
    shut = b.math('MULTIPLY', b.math('MULTIPLY', b.math('GREATER_THAN', e, 0.0), b.math('LESS_THAN', K, .995)), wn.outputs[0])
    edge = b.math('MULTIPLY', b.math('MULTIPLY', b.math('EXPONENT', b.math('MULTIPLY', b.math('ABSOLUTE', e), -16.0)), b.math('LESS_THAN', K, .97)), b.math('GREATER_THAN', K, .003))
    al = b.math('MAXIMUM', b.math('MINIMUM', b.math('ADD', a, b.math('MULTIPLY', edge, .95)), 1.0), shut)
    lit = b.mixrgb('MIX', '#38dcea', '#ffe6a8', b.math('MINIMUM', b.math('ADD', edge, b.math('MULTIPLY', rip, .5)), 1.0))
    dark = b.mixrgb('ADD', '#02090c', '#0b6f72', b.math('MULTIPLY', caus, b.math('MULTIPLY', K, 1.0)))
    col = b.mixrgb('MIX', lit, dark, b.math('MULTIPLY', shut, b.math('SUBTRACT', 1.0, b.math('MINIMUM', edge, 1.0))))
    b.out(b.see_through(al, b.emission(col, b.math('ADD', 1.0, b.math('MULTIPLY', edge, 3.0)))))
    return m


def halo_mat():
    m = bpy.data.materials.new('GateHalo')
    blended(m)
    b = NB(m)
    T = b.time()
    kn = b.N.new('ShaderNodeValue')
    kn.name = 'K'
    sep = b.N.new('ShaderNodeSeparateXYZ')
    b.L.new(b.N.new('ShaderNodeTexCoord').outputs['Object'], sep.inputs[0])
    y, z = b.math('DIVIDE', sep.outputs[1], RY), b.math('DIVIDE', sep.outputs[2], RZ)
    r = b.math('SQRT', b.math('ADD', b.math('MULTIPLY', y, y), b.math('MULTIPLY', z, z)))
    fall = b.math('EXPONENT', b.math('MULTIPLY', b.math('ABSOLUTE', b.math('SUBTRACT', r, 1.02)), -6.5))
    out = b.math('MULTIPLY', fall, b.math('MULTIPLY', kn.outputs[0], b.math('ADD', .26, b.math('MULTIPLY', b.math('SINE', b.math('MULTIPLY', T, 1.571)), .04))))
    out = b.math('MULTIPLY', out, b.math('ADD', .12, b.math('MULTIPLY', b.math('GREATER_THAN', r, 1.0), .88)))
    b.out(b.see_through(out, b.emission('#35cfe6', 1.3)))
    return m


def cell_mat(name, c0, c1, k):
    """A nerve cell: glowing at its edges, clearer in the middle, with light running out along its branches."""
    m = bpy.data.materials.new(name)
    b = NB(m)
    T = b.time()
    lw = b.N.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = .45
    ln = b.N.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    b.L.new(b.N.new('ShaderNodeTexCoord').outputs['Object'], ln.inputs[0])
    run = b.math('POWER', b.math('MAXIMUM', b.math('SINE', b.math('SUBTRACT', b.math('MULTIPLY', ln.outputs['Value'], 7.0), b.math('MULTIPLY', T, 3.1416))), 0.0), 8.0)
    col = b.mixrgb('MIX', c0, c1, lw.outputs['Facing'])
    col = b.mixrgb('MIX', col, '#fff4d0', run)
    b.out(b.emission(col, b.math('ADD', k, b.math('MULTIPLY', run, 3.0))))
    return m


# ------------------------------------------------------------------ the gate's shapes
def tube_grid(pts, rad, ring=8):
    """(verts n x ring x 3, faces) for a tube along pts (n x 3)."""
    P = np.asarray(pts, float)
    t = np.gradient(P, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
    ref = np.tile([1.0, 0, 0], (len(P), 1))
    u = np.cross(t, ref)
    ln = np.linalg.norm(u, axis=1, keepdims=True)
    u = np.where(ln > .05, u / np.maximum(ln, 1e-9), [0, 0, 1.0])
    v = np.cross(t, u)
    a = np.linspace(0, 2 * np.pi, ring, endpoint=False)
    return P[:, None] + np.asarray(rad)[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None])


def strands(coll, O, holes):
    """Twelve strands: out of its opening, over the bone, then twice round the rim, wound about each other."""
    n, ring = 420, 6
    verts, faces, uv = [], [], []
    r = np.random.default_rng(5)
    for i, (sa, ss), f in ((i, h, f) for i, h in enumerate(holes) for f in range(4)):
        a_end = sa + (1 if i % 2 else -1) * .75                                              # where it meets the rim
        dr = 1 if i % 2 else -1
        q = np.linspace(0, 1, n)
        k1 = .22
        pts = np.zeros((n, 3))
        for j, x in enumerate(q):
            if x < k1:
                g = x / k1
                e = g * g * (3 - 2 * g)
                a = sa + (a_end - sa) * g ** 1.3
                s = ss + (1.0 - ss) * e
                d = -.10 + .30 * math.sin(math.pi * min(1, g * 1.05)) ** .8 + .06 * math.sin(g * 9 + i) * math.sin(math.pi * g)
                w = e ** 3
            else:
                g = (x - k1) / (1 - k1)
                a = a_end + dr * g * (math.pi * 2 * 1.35)
                s, d, w = 1.0, 0.0, 1.0
            th = a * (7.0 if i % 2 else -7.0) + i / 12 * 6.283 * 2 + f * 1.571
            rr = (TUBE * (.62 + .38 * math.sin(a * 2 + i + f)) - .022) * w + .022
            p = on_rim(s, a, d + rr * math.sin(th) + .05 * w)
            out = V(0, math.cos(a), math.sin(a))
            p = p + out * (rr * math.cos(th))
            pts[j] = p
        rad = np.interp(q, [0, .05, k1, .93, 1], [.017, .015, .014, .014, .003]) * r.uniform(.6, 1.25)
        g = tube_grid(pts, rad, ring)
        b = len(verts)
        verts += g.reshape(-1, 3).tolist()
        uv += [(x, i * 4 + f + .5) for x in q for _ in range(ring)]
        faces += [(b + j * ring + c, b + j * ring + (c + 1) % ring, b + (j + 1) * ring + (c + 1) % ring, b + (j + 1) * ring + c) for j in range(n - 1) for c in range(ring)]
    m, vals = strand_mat()
    ob = _mesh('GateStrands', coll, None, verts, faces, m, uv)
    ob.location = O
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob, vals


def branches(coll, O, holes):
    """What comes out of the openings when Jasper speaks of nerves: a spray of branching fibres from each, bending toward the path."""
    n, ring = 46, 6
    verts, faces, uv = [], [], []
    r = np.random.default_rng(11)

    def add(p0, d0, L, w, u0, u1, depth, sid):
        d = np.array(d0, float)
        P = [np.array(p0, float)]
        bend = r.normal(size=3) * .9
        for j in range(n):
            d += (bend + np.array([-.1, 0, .35])) / n + r.normal(size=3) * .05
            d /= np.linalg.norm(d)
            P.append(P[-1] + d * L / n)
        P = np.array(P)
        q = np.linspace(0, 1, n + 1)
        g = tube_grid(P, w * (1 - .8 * q), ring)
        b = len(verts)
        verts.extend(g.reshape(-1, 3).tolist())
        uv.extend([(u0 + (u1 - u0) * x, sid + .5) for x in q for _ in range(ring)])
        faces.extend([(b + j * ring + c, b + j * ring + (c + 1) % ring, b + (j + 1) * ring + (c + 1) % ring, b + (j + 1) * ring + c) for j in range(n) for c in range(ring)])
        if depth:
            for f in ((.35, .62) if depth > 1 else (.5,)):
                j = int(f * n)
                t = P[j + 1] - P[j]
                t /= np.linalg.norm(t)
                add(P[j], t + r.normal(size=3) * .55, L * r.uniform(.5, .7), w * (1 - .8 * f) * .8, u0 + (u1 - u0) * f, u1, depth - 1, sid)
    for i, (a, s) in enumerate(holes):
        p = on_rim(s, a, -.05)
        out = V(-1, .45 * math.cos(a), .45 * math.sin(a) + .1).normalized()
        for k in range(2):
            add(p, np.array(out) + r.normal(size=3) * .25, r.uniform(.55, .85), .015, 0, .97, 2, i)
    m, vals = strand_mat()
    ob = _mesh('GateBranches', coll, None, verts, faces, m, uv)
    ob.location = O
    return ob, vals


def nerve_cell(rnd, size):
    """A star-shaped cell body with branching arms and one long axon."""
    parts = [ak.uv_sphere(V(0, 0, 0), (size * .17, size * .15, size * .16), segs=18, rings=12)]

    def arm(p, d, L, r, deep):
        pts, q = [p], V(*p)
        d = V(*d).normalized()
        for _ in range(4):
            d = (d + V(rnd.gauss(0, .28), rnd.gauss(0, .28), rnd.gauss(0, .28))).normalized()
            q = q + d * L / 4
            pts.append(q)
        parts.append(ak.tube(pts, [r, r * .75, r * .55, r * .4, r * .15], ring=7, per=4))
        if deep:
            for k in (2, 3):
                arm(pts[k], d + V(rnd.gauss(0, .7), rnd.gauss(0, .7), rnd.gauss(0, .7)), L * .55, r * .5, deep - 1)
    for i in range(7):
        z = 1 - 2 * (i + .5) / 7
        a = i * 2.4
        d = V(math.cos(a) * math.sqrt(1 - z * z), math.sin(a) * math.sqrt(1 - z * z), z)
        arm(d * size * .12, d, size * rnd.uniform(.5, .8), size * .052, 2)
    arm(V(0, 0, 0), V(rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)), size * 1.8, size * .04, 1)
    return ak.merge_parts(*parts)


class Gate:
    def __init__(self, coll, O, M, holes=None):
        """holes: a free-standing gate brings its own openings [(angle, how far out)], and has no bone to cut them in."""
        self.O = O
        rnd = random.Random(8)
        r = np.random.default_rng(3)
        # twelve openings in the bone, at uneven places round it
        self.holes = [(i / 12 * 6.283 + r.uniform(-.13, .13) + .2, r.uniform(1.42, 1.72)) for i in range(12)]
        self.holes = [(a, s if math.sin(a) > -.55 else min(s, 1.48)) for a, s in self.holes]
        if holes:
            self.holes = holes
        dark = CR.mat_bone('HoleDark', '#0a0604', '#140c07')
        rims = []
        for i, (a, s) in enumerate([] if holes else self.holes):
            c = on_rim(s, a, 0)
            x = self._collar_x(s, a)
            rr = r.uniform(.085, .13)
            w = [1 + .12 * math.sin(3 * q + i) for q in np.linspace(0, 6.283, 24, endpoint=False)]
            ring = [V(x - .015, c.y + rr * w[k] * math.cos(q), c.z + rr * 1.15 * w[k] * math.sin(q)) for k, q in enumerate(np.linspace(0, 6.283, 24, endpoint=False))]
            rims.append(ak.loop_tube(ring, .048, ring=10))
            OV.part_obj(f'Hole{i}', coll, dict(verts=[V(x - .022, c.y, c.z)] + [V(x - .022, p.y, p.z) for p in ring], faces=[(0, 1 + (k + 1) % 24, 1 + k) for k in range(24)]), dark).location = O
        if rims:
            OV.part_obj('HoleRims', coll, ak.merge_parts(*rims), CR.mat_bone('HoleRim', '#7d6440', '#b2945f', 6, .5)).location = O
        self.strand, self.sv = strands(coll, O, self.holes)
        self.branch, self.bv = branches(coll, O, self.holes)
        # the place beyond
        a, d = np.linspace(0, 2 * np.pi, 97), np.linspace(0, 1, 60)
        A, D = np.meshgrid(a, d)
        w = 1.0 + 1.1 * _sm(D, 0, .35) - 2.09 * _sm(D, .4, 1.0)
        X = G.x + .10 + D * 11
        self.tm = tunnel_mat()
        self.tunnel = CR.grid_obj('GateTunnel', coll, O, X, G.y + w * RY * np.cos(A) + .5 * np.sin(D * 3), G.z + w * RZ * np.sin(A) + .3 * np.sin(D * 4), A / 6.28318, D, self.tm)
        back = CR.grid_obj('GateBack', coll, O, G.x + .12 + D * 13, G.y + (1.25 + 2.4 * _sm(D, .06, .3)) * RY * np.cos(A), G.z + (1.25 + 1.9 * _sm(D, .06, .3)) * RZ * np.sin(A), A, D, CR.mat_emit('GateBack', '#010304', .3))
        lid = OV.part_obj('GateBackLid', coll, ak.uv_sphere(V(G.x + 13, G.y, G.z), (.2, 4.5, 4.5), segs=20, rings=10), back.data.materials[0])
        lid.location = O
        cm = [cell_mat('CellTeal', '#0fb8b4', '#5ff5e0', 1.1), cell_mat('CellGold', '#ff8410', '#ffc850', 1.2), cell_mat('CellBlue', '#2a8cff', '#8fd4ff', 1.1)]
        self.cells = []
        for i in range(15):
            dep = [.9, 1.5, 2.0, 2.6, 3.1, 3.7, 4.3, 5.0, 5.8, 6.5, 7.3, 1.2, 2.3, 3.4, 4.7][i]
            an, q = i * 2.4 + .6, rnd.uniform(.45, .85) * (1 + min(dep, 3) * .22)
            ob = OV.part_obj(f'Cell{i}', coll, nerve_cell(rnd, rnd.uniform(.32, .5) if dep < 1.6 else rnd.uniform(.5, .95)), cm[i % 3])
            self.cells.append((ob, V(G.x + dep, G.y + q * RY * math.cos(an), G.z + q * RZ * math.sin(an)), V(rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)).normalized(), rnd.uniform(0, 6)))
        # the film of light over the mouth, and the glow round it
        def disc(name, k, x, mat, n=96):
            ring = [(0, k * RY * math.cos(q), k * RZ * math.sin(q)) for q in np.linspace(0, 6.2832, n, endpoint=False)]
            o = _mesh(name, coll, None, [(0, 0, 0)] + ring, [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)], mat)
            o.location = O + V(G.x + x, G.y, G.z)
            return o
        self.km, self.hm = skin_mat(), halo_mat()
        self.skin, self.halo = disc('GateSkin', 1.0, .03, self.km), disc('GateHalo', 2.2, -.36, self.hm)
        # motes drift OUT of it, slowly, and up
        N = 170
        self.mo = dict(T=r.uniform(4.5, 8, N), ph=r.random(N), a=r.uniform(0, 6.283, N), s=np.sqrt(r.random(N)) * .95, L=r.uniform(.8, 3.0, N), up=r.uniform(-.1, .9, N), sz=r.uniform(.006, .015, N), w=r.uniform(.6, 1.7, N))
        self.motes = [_clones(f'GateMotes{j}', coll, None, OCTA_V, OCTA_F, N // 2, CR.mat_emit(f'GateMote{j}', c, 3.0)) for j, c in enumerate(('#38e6e6', '#ffc020'))]
        self.burst = _clones('GateBurst', coll, None, OCTA_V, OCTA_F, 220, CR.mat_emit('GateSpark', '#ffc028', 3.0))
        self.bu = dict(a=r.uniform(0, 6.283, 220), v=r.uniform(.5, 2.6, 220), o=r.uniform(.2, 2.2, 220), sz=r.uniform(.006, .017, 220), l=r.uniform(.7, 1.7, 220))
        for o in (*self.motes, self.burst):
            o.location = O
        li = bpy.data.lights.new('GateLight', 'AREA')
        li.shape, li.size, li.size_y, li.color, li.volume_factor = 'ELLIPSE', RY * 2.2, RZ * 2.0, ak.lin('#d4ecff')[:3], .12
        self.light = bpy.data.objects.new('GateLight', li)
        self.light.location = O + V(G.x - .30, G.y, G.z)
        self.light.rotation_euler = (0, math.radians(90), 0)                                   # shines toward -X
        lg = bpy.data.lights.new('GateGold', 'POINT')
        lg.color, lg.shadow_soft_size, lg.volume_factor = ak.lin('#ffc05a')[:3], .7, .4
        self.gold = bpy.data.objects.new('GateGold', lg)
        self.gold.location = O + V(G.x - .8, G.y, G.z + .3)
        for o in (self.light, self.gold):
            coll.objects.link(o)
        self.inner = [self.tunnel] + [c[0] for c in self.cells]
        for o in (*self.inner, self.strand, self.branch, self.skin, self.halo, *self.motes, self.burst):
            o.visible_shadow = False

    def _collar_x(self, s, a):
        y, z = G.y + s * RY * math.cos(a), G.z + s * RZ * math.sin(a)
        wx = float(wall(np.arcsin(np.clip((z - .9) / 4.9, -.6, .95)), np.float64(y))[0])
        return G.x - .04 + (max(wx, G.x) - G.x + .35) * float(_sm(s, 1.10, 2.1)) ** 1.2

    def update(self, t, wake, weave, opened, branch, surge, since_open, eye):
        """wake 0..1 the openings glimmer; weave 0..1 the strands grow; opened 0..1; branch 0..1; surge 0..1; since_open seconds."""
        O = self.O
        g = .075 * wake + .925 * weave
        for v, gr, p, s in ((self.sv, g, .35 + .65 * opened, surge), (self.bv, branch, 1.0, surge)):
            v['T'].default_value, v['G'].default_value, v['P'].default_value, v['S'].default_value = t, gr if gr < 1 else 1.3, p, s
        self.strand.hide_render = g <= 0
        self.branch.hide_render = branch <= 0
        for m in (self.tm, self.km, self.hm, *{c[0].data.materials[0] for c in self.cells}):
            m.node_tree.nodes['T'].outputs[0].default_value = t
        self.km.node_tree.nodes['K'].outputs[0].default_value = opened
        self.hm.node_tree.nodes['K'].outputs[0].default_value = max(.35 * weave, opened) * (1 + .8 * math.exp(-max(0, since_open) * 2.5) * (since_open > 0))
        for o in self.inner:
            o.hide_render = opened <= 0
        for o, p, ax, ph in self.cells:
            o.location = O + p + V(.12 * math.sin(t * .35 + ph), .10 * math.sin(t * .5 + ph * 2), .13 * math.sin(t * .42 + ph))
            o.hide_render = opened <= 0 or (o.location - eye).length < 1.15                           # none right on the lens
            o.rotation_mode = 'AXIS_ANGLE'
            o.rotation_axis_angle = (t * .12 + ph, *ax)
        m, N = self.mo, len(self.mo['T'])
        u = np.mod(t / m['T'] + m['ph'], 1)
        d = m['L'] * (1 - (1 - u) ** 1.6)
        c = np.stack([G.x - .02 - d, G.y + RY * m['s'] * np.cos(m['a']) * (1 + .5 * u) + .10 * np.sin(t * m['w'] + m['ph'] * 9), G.z + RZ * m['s'] * np.sin(m['a']) * (1 + .3 * u) + m['up'] * u + .07 * np.sin(t * m['w'] * 1.3)], -1)
        sz = m['sz'] * np.clip(np.sin(np.pi * u) * 1.5, 0, 1) * np.clip(opened * 1.2 - .2, 0, 1) * np.clip((since_open - m['ph'] * 2.0) / 1.0, 0, 1)
        sz = sz * np.clip((np.linalg.norm(c - np.array(eye - O), axis=1) - .7) / .8, 0, 1)          # none on the lens
        for j, o in enumerate(self.motes):
            self._put(o, c[j::2], sz[j::2])
            o.hide_render = opened <= 0
        b = self.bu
        q = np.clip(since_open / b['l'], 0, 1)
        e = 1 - (1 - q) ** 2.5
        c = np.stack([G.x - .05 - b['o'] * e, G.y + RY * np.cos(b['a']) * (1 + b['v'] * e * .8), G.z + RZ * np.sin(b['a']) * (1 + b['v'] * e * .6) - .5 * q * q], -1)
        self._put(self.burst, c, b['sz'] * (1 - q) * (since_open > 0))
        self.burst.hide_render = not 0 < since_open < 1.8
        fl = 1 + .06 * math.sin(t * math.pi) + .04 * math.sin(t * math.pi * 2.5)
        self.light.data.energy = 165 * opened * fl + 600 * math.exp(-max(0, since_open) * 3.2) * (since_open > 0)
        self.gold.data.energy = (26 * wake + 8 * weave + 14 * surge) * fl

    @staticmethod
    def _put(ob, c, s):
        v = OCTA_V[None] * s[:, None, None]
        ob.data.vertices.foreach_set('co', (c[:, None, :] + v).reshape(-1).astype(np.float32))
        ob.data.update()


# ------------------------------------------------------------------ his screen
def screen(coll):
    """A floating page, 1.05 m wide; it faces -Y of its root. Returns dict(root, levels, hot)."""
    root = bpy.data.objects.new('CheatScreen', None)
    coll.objects.link(root)
    w, h = 1.05, 1.05 * 1200 / 1920
    im = [bpy.data.images.load(os.path.join(TEX, n), check_existing=True) for n in ('screen.png', 'screen_on.png')]
    m, lv = CR.mat_screen('CheatPage', im[0], '#ffffff', 1.0, .96)
    N, L = m.node_tree.nodes, m.node_tree.links
    t0 = next(n for n in N if n.type == 'TEX_IMAGE')
    mu = t0.outputs[0].links[0].to_node
    t1, mx, hot = N.new('ShaderNodeTexImage'), N.new('ShaderNodeMix'), N.new('ShaderNodeValue')
    t1.image, mx.data_type = im[1], 'RGBA'
    L.new(hot.outputs[0], mx.inputs[0])
    L.new(t0.outputs[0], mx.inputs[6])
    L.new(t1.outputs[0], mx.inputs[7])
    L.new(mx.outputs[2], mu.inputs[6])
    page = OV.card('CheatPage', coll, w, h, m, V(0, 0, 0))
    e, el = CR.mat_screen('CheatEdge', None, '#7ffbee', 3.0, 1.0)
    ring = [V(x, 0, z) for x, z in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    fr = OV.part_obj('CheatFrame', coll, ak.loop_tube([ring[i // 12].lerp(ring[(i // 12 + 1) % 4], (i % 12) / 12) for i in range(48)], .006, ring=6), e)
    li = bpy.data.lights.new('CheatLight', 'AREA')
    li.shape, li.size, li.size_y, li.color, li.volume_factor = 'RECTANGLE', w, h, ak.lin('#8ffcf0')[:3], .2
    lo = bpy.data.objects.new('CheatLight', li)
    lo.rotation_euler = (math.radians(90), 0, 0)
    lo.location = (0, -.03, 0)
    coll.objects.link(lo)
    for o in (page, fr, lo):
        o.parent = root
        o.visible_shadow = False
    return dict(root=root, levels=(lv, el), hot=hot.outputs[0], light=li, obs=[page, fr, lo])


def set_screen(D, k, hot, t):
    k = min(1, max(0, k))
    D['root'].scale = (.12 + .88 * min(1, k * 2), 1, max(.01, min(1, k * 2 - .75)))
    fl = k * (1 - .03 * (math.sin(t * 40) > .9))
    D['levels'][0].default_value, D['levels'][1].default_value = fl, fl
    D['hot'].default_value = hot
    D['light'].energy = 7 * fl
    for o in D['obs']:
        o.hide_render = k <= .01


# ------------------------------------------------------------------ all of it
def build(coll, origin):
    O = Vector(origin)
    rnd = random.Random(31)
    M = dict(wall=CR.mat_painted('SkullPathBone', 'vault', .8, .35, tint='#e2d2b4'), floor=CR.mat_painted('SkullPathFloor', 'floor', .7, .25, .9), jg=JG.materials())
    S = dict(O=O, M=M)
    S['wall'], S['floor'], S['collar'] = passage(coll, O, M)
    S['gate'] = Gate(coll, O, M)
    S['screen'] = screen(coll)
    J = M['jg']
    protos = [JG.make_fern(coll, rnd, .8, f'NrFern{i}', J) for i in range(3)] + [JG.make_big_leaf(coll, rnd, .8, f'NrLeaf{i}', J) for i in range(2)]
    S['plants'] = []
    for n in range(150):
        y = rnd.uniform(Y0 + 1, Y1 - 1)
        sd = rnd.choice((-1, 1))
        x = sd * rnd.uniform(2.35, 3.7)
        if sd > 0 and abs(y - G.y) < 2.6 or sd < 0 and abs(y - 1) < 6 and x > -2.9:
            continue
        S['plants'].append(JG.place(coll, {'O': O}, rnd.choice(protos), x, y, float(floor_z(x, y)) - .04, rnd.uniform(0, 6.28), rnd.uniform(.45, 1.15), f'NrPlant{n}'))
    for n in range(34):                                                                    # the jungle beyond the way out
        y = rnd.uniform(Y1 - 3, Y1 + 9)
        x = rnd.choice((-1, 1)) * rnd.uniform(1.9 if y < Y1 else 1.2, 5.5)
        S['plants'].append(JG.place(coll, {'O': O}, rnd.choice(protos), x, y, .1, rnd.uniform(0, 6.28), rnd.uniform(1.4, 3.4), f'NrFar{n}'))
    # ivy hanging from the breaks and the arches
    mb = ak.MeshBuilder('NrIvy')
    for k in range(64):
        y = rnd.uniform(Y0 + 2, Y1 - 2)
        a = rnd.uniform(.25, .75) * math.pi
        x, z = (float(v) for v in wall(np.float64(a), np.float64(y)))
        L = rnd.uniform(.5, 2.0) * (.6 if abs(y) < 4 else 1)
        if x > 1 and abs(y - G.y) < 2.4:
            continue
        pts = [V(x + math.sin(q * 5 + k) * .1, y + math.cos(q * 4 + k) * .08, z - L * q) for q in (0, .25, .5, .75, 1)]
        mb.add(ak.tube(pts, [.03, .027, .024, .018, .01], ring=5, per=4), J['vine'])
        for q in range(int(L * 9)):
            f = q / (L * 9)
            i = min(3, int(f * 4))
            an, s = rnd.uniform(0, 6.28), rnd.uniform(.10, .2)
            mb.add(JG.big_leaf(pts[i].lerp(pts[i + 1], f * 4 - i), V(math.cos(an), math.sin(an), 0), s, s * .42, rnd.uniform(.3, 1.0)), J['leaf'][q % 3 + 1])
    mb.build(coll).location = O
    # loose stones and bone along the edges
    st = []
    for k in range(70):
        y, sd = rnd.uniform(Y0, Y1), rnd.choice((-1, 1))
        x, r = sd * rnd.uniform(1.9, 3.6), rnd.uniform(.05, .2)
        if sd > 0 and abs(y - G.y) < 1.8:
            continue
        st.append(ak.uv_sphere(V(x, y, float(floor_z(x, y)) + r * .3), (r * rnd.uniform(.8, 1.4), r, r * .7), segs=10, rings=7))
    OV.part_obj('NrStones', coll, ak.merge_parts(*st), CR.mat_bone('NrStone', '#8f7a58', '#d6c49a', 3, .4)).location = O
    # the day: outside, and at the far end where the path leaves for the heart of the island
    sky = OV.part_obj('NrSky', coll, ak.uv_sphere(O, 90.0, segs=32, rings=20), CR.mat_emit('NrSky', '#cfe6f2', 2.6))
    sky.visible_shadow = sky.visible_diffuse = sky.visible_volume_scatter = False
    l = bpy.data.lights.new('NrSun', 'SUN')
    l.energy, l.angle, l.color, l.volume_factor = 9.5, math.radians(.9), ak.lin('#fff0d2')[:3], 1.8
    S['sun'] = bpy.data.objects.new('NrSun', l)
    S['sun'].rotation_euler = (-SUN_TO).to_track_quat('-Z', 'Y').to_euler()
    coll.objects.link(S['sun'])
    S['fills'] = []
    for nm, loc, e, col, r in (('NrA', (-1, -11, 3.6), 210, '#ffe6bc', 2), ('NrB', (-1.6, -2.5, 3.8), 190, '#ffe9c8', 2), ('NrC', (-1.2, 7, 3.6), 210, '#ffe6bc', 2), ('NrD', (0, 16, 3.4), 260, '#ffe6bc', 2),
                               ('NrCool', (-2.6, 1, 1.6), 60, '#b9cdea', 1.5), ('NrEnd', (0, 23, 2.6), 500, '#e8f2ff', 2)):
        l = bpy.data.lights.new(nm, 'POINT')
        l.energy, l.color, l.shadow_soft_size, l.use_shadow, l.volume_factor = e * 1.55, ak.lin(col)[:3], r, False, 0.0
        o = bpy.data.objects.new(nm, l)
        o.location = O + V(*loc)
        coll.objects.link(o)
        S['fills'].append(o)
    me = bpy.data.meshes.new('NrHaze')
    x, y0, y1, z0, z1 = 4.6, Y0 + 1, Y1 + 3, -.2, 6.2
    me.from_pydata([(-x, y0, z0), (x - 1.0, y0, z0), (x - 1.0, y1, z0), (-x, y1, z0), (-x, y0, z1), (x - 1.0, y0, z1), (x - 1.0, y1, z1), (-x, y1, z1)], [],
                   [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    v = bpy.data.materials.new('NrHaze')
    v.use_nodes = True
    v.node_tree.nodes.clear()
    o_, pv = v.node_tree.nodes.new('ShaderNodeOutputMaterial'), v.node_tree.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Density'].default_value, pv.inputs['Anisotropy'].default_value = .014, .35
    pv.inputs['Color'].default_value = (.95, .9, .8, 1)
    v.node_tree.links.new(pv.outputs[0], o_.inputs['Volume'])
    me.materials.append(v)
    hz = bpy.data.objects.new('NrHaze', me)
    hz.location = O
    coll.objects.link(hz)
    return S
