"""Jasper's freestanding antique chalkboard: pops up folded, unfolds, writes on itself, flips down a second panel, and
rolls up like a blind into a scroll. One mesh, bent by update(); the chalk comes from chalk_art.py (muscle_tex/*.npy).

  B = build(coll, at, yaw)      update(B, t, beats)
Local frame: front toward -Y, feet at z 0.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import akcore as ak
import muscle as MU

HERE = os.path.dirname(os.path.abspath(__file__))
W2, Z0, Z1 = 1.30, .90, 2.59                    # the slate: half width, bottom, top
HZ = (Z0 + Z1) / 2                              # the fold
PX0, PX1, PH = .06, 1.12, .54                   # the little panel under the right-hand end
FR = .075


def _img(name, a, w, h):
    im = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True)
    im.colorspace_settings.name = 'Non-Color'
    px = np.ones((h, w, 4), np.float32)
    px[..., :a.shape[2]] = a[::-1]
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def mat_slate(name, tex):
    d = np.load(os.path.join(HERE, 'muscle_tex', tex + '.npy'))
    h, w = d.shape[:2]
    c = d[..., :3]
    lin = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']
    uv = N.new('ShaderNodeUVMap')
    tx = []
    for k, a in (('c', lin), ('t', d[..., 3:5])):
        n = N.new('ShaderNodeTexImage')
        n.image, n.extension = _img(f'{name}_{k}', a, w, h), 'EXTEND'
        L.new(uv.outputs[0], n.inputs[0])
        tx.append(n)
    sep = N.new('ShaderNodeSeparateColor')
    L.new(tx[1].outputs[0], sep.inputs[0])
    T = N.new('ShaderNodeValue')
    T.name = 'T'
    on = MU.ramp01(N, L, MU.math_(N, L, 'SUBTRACT', T.outputs[0], sep.outputs[1]), 0.0, .05)
    k = MU.math_(N, L, 'MULTIPLY', on, sep.outputs[0])
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = 3.0, 6
    L.new(uv.outputs[0], nz.inputs['Vector'])
    base = MU.mixc(N, L, MU.ramp01(N, L, nz.outputs[0], .35, .75), ak.lin('#1d2b2c'), ak.lin('#3b4b49'))      # rubbed-out chalk, faintly
    col = MU.mixc(N, L, k, base, tx[0].outputs[0])
    L.new(col, p.inputs['Base Color'])
    L.new(col, p.inputs['Emission Color'])
    L.new(MU.math_(N, L, 'MULTIPLY', k, .45), p.inputs['Emission Strength'])
    p.inputs['Roughness'].default_value = .9
    p.inputs['Specular IOR Level'].default_value = .15
    return m, T


def mat_wood():
    m = bpy.data.materials.new('BoardWood')
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    p = N['Principled BSDF']
    at = N.new('ShaderNodeUVMap')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(at.outputs[0], sep.inputs[0])
    s = MU.streaks(N, L, sep.outputs[0], sep.outputs[1], 26, 2.2, 5)
    L.new(MU.mixc(N, L, MU.ramp01(N, L, s, .3, .7), ak.lin('#6d3a1c'), ak.lin('#c07a3e')), p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .45
    p.inputs['Coat Weight'].default_value = .25
    return m


def build(coll, at, yaw=0.0):
    vs, fs, mi, uv, grp = [], [], [], [], []

    def box(x0, x1, y0, y1, z0, z1, mat, g, nz=1, uvf=None, front=None):
        """A box cut along z so it can bend. front: material of its -Y face."""
        zs = np.linspace(z0, z1, nz + 1)
        b = len(vs)
        for z in zs:
            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                vs.append((x, y, z))
                grp.append(g)
        tall = (z1 - z0) > (x1 - x0)

        def add(f, m, face_uv=None):
            fs.append(f)
            mi.append(m)
            uv.append(face_uv or [((vs[i][0] + vs[i][1] * 1.7 + .3 * b, vs[i][2]) if tall else (vs[i][2] + vs[i][1] * 1.7 + .3 * b, vs[i][0])) for i in f])
        for i in range(nz):
            a = b + 4 * i
            for k in range(4):
                f = (a + k, a + (k + 1) % 4, a + 4 + (k + 1) % 4, a + 4 + k)
                add(f, front if k == 0 and front is not None else mat, [uvf(*vs[j]) for j in f] if k == 0 and uvf else None)
        add((b + 3, b + 2, b + 1, b), mat)
        e = b + 4 * nz
        add((e, e + 1, e + 2, e + 3), mat)
    WOOD, SLATE, SMALL, BRASS = 0, 1, 2, 3
    suv = lambda x, y, z: ((x + W2) / (2 * W2), (z - Z0) / (Z1 - Z0))
    for g, a, b in ((0, Z0, HZ), (1, HZ, Z1)):
        box(-W2, W2, -.022, .022, a, b, WOOD, g, 34, suv, SLATE)
        for sd in (-1, 1):
            x = sd * (W2 + FR / 2)
            box(x - FR / 2, x + FR / 2, -.045, .04, a - (.075 if g == 0 else 0), b + (.075 if g == 1 else 0), WOOD, g, 34)
        z = Z0 - FR if g == 0 else Z1
        box(-W2, W2, -.045, .04, z, z + FR, WOOD, g, 3)
    box(-W2 - .1, W2 + .1, -.12, .0, Z0 - FR - .03, Z0 - FR, WOOD, 0, 1)                         # chalk ledge
    for x, l in ((-.7, .09), (-.55, .06), (.45, .1)):
        box(x, x + l, -.09, -.07, Z0 - FR, Z0 - FR + .02, 4, 0, 1)
    for sd in (-1, 1):                                                                           # posts, feet, brass
        x = sd * (W2 + FR + .05)
        box(x - .04, x + .04, -.035, .035, .06, HZ + .02, WOOD, 2, 50)
        box(x - .05, x + .05, -.42, .42, .03, .10, WOOD, 2, 2)
        box(x - .055, x + .055, -.05, .05, HZ - .06, HZ + .05, BRASS, 2, 3)
        for y in (-.38, .38):
            box(x - .035, x + .035, y - .035, y + .035, .0, .05, BRASS, 2, 1)
    box(-W2 - FR, W2 + FR, -.02, .02, .22, .29, WOOD, 2, 2)
    pz1 = Z0 - FR - .05
    pz0 = pz1 - PH
    puv = lambda x, y, z: ((x - PX0) / (PX1 - PX0), (z - pz0) / PH)
    box(PX0, PX1, -.015, .015, pz0, pz1, WOOD, 3, 16, puv, SMALL)
    for x in (PX0 - .02, PX1 + .02):
        box(x - .025, x + .025, -.028, .026, pz0 - .03, pz1 + .02, WOOD, 3, 16)
    for z in (pz0 - .035, pz1 - .01):
        box(PX0, PX1, -.028, .026, z, z + .045, WOOD, 3, 2)
    me = bpy.data.meshes.new('ChalkBoard')
    me.from_pydata(vs, [], fs)
    ul = me.uv_layers.new(name='UVMap')
    ul.data.foreach_set('uv', np.array([q for f in uv for q in f], np.float32).ravel())
    slate, T1 = mat_slate('Slate', 'board')
    small, T2 = mat_slate('SlateSmall', 'panel')
    brass = bpy.data.materials.new('BoardBrass')
    brass.use_nodes = True
    q = brass.node_tree.nodes['Principled BSDF']
    q.inputs['Base Color'].default_value, q.inputs['Metallic'].default_value, q.inputs['Roughness'].default_value = ak.lin('#d9a441'), 1.0, .3
    chalk = MU.OV.mat_plain('ChalkStick', '#f6f1e2')
    for m in (mat_wood(), slate, small, brass, chalk):
        me.materials.append(m)
    me.polygons.foreach_set('material_index', mi)
    ob = bpy.data.objects.new('ChalkBoard', me)
    coll.objects.link(ob)
    return dict(ob=ob, co=np.array(vs, float), grp=np.array(grp), T=(T1, T2), at=Vector(at), yaw=yaw, pz1=pz1)


def spring(x, f=2.6, d=5.5):
    """0 -> 1 with a bounce; x in seconds."""
    return 0.0 if x <= 0 else 1 - math.exp(-d * x) * math.cos(2 * math.pi * f * x)


def _rx(co, z0, y0, ang):
    """Turn about a line along X through (y0, z0)."""
    y, z = co[:, 1] - y0, co[:, 2] - z0
    c, s = math.cos(ang), math.sin(ang)
    co[:, 1], co[:, 2] = y0 + y * c - z * s, z0 + y * s + z * c


def update(B, t, b):
    """b: beats pop, unfold, open, panel, roll, rolled, gone. Returns the scroll's middle (world) while it is one."""
    ob = B['ob']
    on = b['pop'] <= t < b['gone']
    ob.hide_render = not on
    M = Matrix.Translation(B['at']) @ Matrix.Rotation(B['yaw'], 4, 'Z')
    if not on:
        return None
    co, g = B['co'].copy(), B['grp']
    m = g == 1                                                                 # the top half, folded forward over the bottom one
    q = co[m]
    _rx(q, HZ, -.05, math.radians(178) * (1 - spring(t - b['unfold'], 1.5, 5.0)))
    co[m] = q
    m = g == 3                                                                 # the small panel, up behind until it is needed
    q = co[m]
    a = 1 - spring(t - b['panel'], 1.5, 3.2)
    _rx(q, B['pz1'] + .01, .06, -math.radians(176) * a)
    co[m] = q
    s = max(.001, spring(t - b['pop'], 2.4, 7.0))                                # pop: up out of nothing, tall then wide
    co *= np.array([s * (1 - .12 * (s - 1)), s, s ** 1.15])[None]
    k = min(1.0, max(0.0, (t - b['roll']) / (b['rolled'] - b['roll'])))
    k = k * k * (3 - 2 * k)
    c = None
    if k > 0:                                                                  # rolled up from the feet, toward us
        R, top = .115, Z1 + FR
        zr = -.12 + (top + .12) * k
        lift = .10 * k
        l = zr - co[:, 2]
        m = l > 1e-6
        an = l[m] / R
        r = R + .006 * an.max(initial=0.0) - .006 * an + co[m, 1] * .5
        co[m, 1] = -R + r * np.cos(an) - 0
        co[m, 2] = zr - r * np.sin(an)
        co[:, 2] += lift
        u = max(0.0, (t - b['rolled']) / (b['gone'] - b['rolled']))
        c = np.array([0, -R, zr + lift])
        if t > b['rolled']:                                                     # a scroll: it shrinks, turning, and drops toward his stick
            sc = 1 - .86 * u ** .7
            ang = 12.4 * u
            q = (co - c) * sc
            co = np.stack([q[:, 0] * math.cos(ang) + q[:, 2] * math.sin(ang), q[:, 1], -q[:, 0] * math.sin(ang) + q[:, 2] * math.cos(ang)], 1)
            c = c + np.array([.95 * u, -.4 * u, -.85 * u])
            co = co + c
    ob.data.vertices.foreach_set('co', co.astype(np.float32).ravel())
    ob.data.update()
    ob.matrix_world = M
    for n in B['T']:
        n.outputs[0].default_value = t
    return M @ Vector(c) if c is not None else None


def word_at(B, px, py):
    """World place of a spot on the big slate, in chalk_art's pixels (2400 x 1560)."""
    return Matrix.Translation(B['at']) @ Matrix.Rotation(B['yaw'], 4, 'Z') @ Vector((-W2 + 2 * W2 * px / 2400, -.03, Z1 - (Z1 - Z0) * py / 1560))
