"""Outside the Grand Vault: the entrance in the jungle, late in the day ("The Vault Keeper", anim/vault3d.py).

A round bronze door in a carved stone arch, two great stone hands, a wide stair, a giant fig whose roots come down over
the stones, a waterfall in two drops on the left and jungle all round. Original design (tripo/vault_keeper/vault_view.jpg).

Local frame: the vault faces -Y. The terrace before the door is at z TZ, the ground at z 0, the stair runs down along -Y.
On the arch are eleven carvings; three of them (bone, muscle, nerve) can light: set_glow(). Lanterns, water, motes: animate().
  blender -b --python sets/vault_gate.py -- <folder> [shots]      test pictures
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector, noise

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, '..', 'lib')):
    if p not in sys.path:
        sys.path.insert(0, p)
import akcore as ak             # noqa: E402
import overlook as OV           # noqa: E402
import stonework as sw          # noqa: E402

V = OV.V
TZ = 1.50                                          # the terrace
TOP_Y, STEPS, RUN = -3.3, 9, .40                   # the stair's top edge
FOOT_Y = TOP_Y - STEPS * RUN
DC = V(0, 0, TZ + 1.98)                            # the middle of the door
ARCH0, ARCH1, FRONT = 2.28, 3.02, -.52             # the carved arch: inner and outer radius, its face
SUN = V(.70, .36, -.62).normalized()               # which way the light travels: from the left, in front, high
TEX = os.path.join(HERE, 'vault_gate_tex')
POOL = V(-7.0, -4.3, 0)


# ------------------------------------------------------------------ little node helper
class N_:
    def __init__(self, name, blended=False):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        self.m, self.nt = m, m.node_tree
        self.nt.nodes.clear()
        if blended:
            OV._blend(m)

    def n(self, kind, **kw):
        x = self.nt.nodes.new('ShaderNode' + kind)
        for k, v in kw.items():
            setattr(x, k, v)
        return x

    def link(self, a, b):
        self.nt.links.new(a, b)

    def put(self, sock, v):
        if isinstance(v, bpy.types.NodeSocket):
            self.link(v, sock)
        elif isinstance(v, str):
            sock.default_value = ak.lin(v)
        else:
            sock.default_value = v

    def math(self, op, a, b=0.0, c=None):
        x = self.n('Math', operation=op)
        self.put(x.inputs[0], a)
        self.put(x.inputs[1], b)
        if c is not None:
            self.put(x.inputs[2], c)
        return x.outputs[0]

    def ramp(self, x, a, b, lo=0.0, hi=1.0):
        r = self.n('MapRange', interpolation_type='SMOOTHSTEP')
        for i, v in enumerate((x, a, b, lo, hi)):
            self.put(r.inputs[i], v)
        return r.outputs[0]

    def mix(self, k, a, b, blend='MIX'):
        x = self.n('Mix', data_type='RGBA', blend_type=blend)
        self.put(x.inputs[0], k)
        self.put(x.inputs[6], a)
        self.put(x.inputs[7], b)
        return x.outputs[2]

    def noise(self, vec, scale, detail=5.0, rough=.55):
        x = self.n('TexNoise')
        if vec is not None:
            self.link(vec, x.inputs['Vector'])
        x.inputs['Scale'].default_value, x.inputs['Detail'].default_value, x.inputs['Roughness'].default_value = scale, detail, rough
        return x.outputs[0]

    def pos(self, sx=1, sy=1, sz=1):
        g = self.n('NewGeometry').outputs['Position']
        if (sx, sy, sz) == (1, 1, 1):
            return g
        x = self.n('Mapping')
        x.inputs['Scale'].default_value = (sx, sy, sz)
        self.link(g, x.inputs[0])
        return x.outputs[0]

    def bump(self, h, strength, dist, under=None):
        x = self.n('Bump')
        self.put(x.inputs['Height'], h)
        x.inputs['Strength'].default_value, x.inputs['Distance'].default_value = strength, dist
        if under is not None:
            self.link(under, x.inputs['Normal'])
        return x.outputs[0]

    def out(self, sh, vol=None):
        o = self.n('OutputMaterial')
        self.link(sh, o.inputs['Surface'])
        return self.m


def mat_stone(name, a='#6d5f45', b='#a8956a', moss=.5, wet=0.0, carve=None):
    """Old sandstone: stained, cracked, mossy where it faces up. carve: a picture cut into it (white is cut), which can glow."""
    q = N_(name)
    p = q.pos()
    big, mid, fine = q.noise(p, .55, 4), q.noise(p, 3.2, 6, .62), q.noise(p, 26, 4, .7)
    col = q.mix(q.ramp(q.math('ADD', q.math('MULTIPLY', big, .55), q.math('MULTIPLY', mid, .45)), .34, .66), a, b)
    run = q.noise(q.pos(2.6, 2.6, .28), 1.5, 5)                                             # rain has run down it
    col = q.mix(q.math('MULTIPLY', q.ramp(run, .50, .68), .55), col, '#3b352a')
    ao = q.n('AmbientOcclusion', samples=6)
    ao.inputs['Distance'].default_value = .35
    dirt = q.ramp(ao.outputs['AO'], .25, .85)
    col = q.mix(q.math('MULTIPLY', q.math('SUBTRACT', 1.0, dirt), .75), col, '#221f16')
    vo = q.n('TexVoronoi', feature='DISTANCE_TO_EDGE')
    wob = q.n('VectorMath', operation='ADD')
    q.link(p, wob.inputs[0])
    nz = q.n('TexNoise')
    q.link(p, nz.inputs['Vector'])
    nz.inputs['Scale'].default_value = 2.0
    q.link(nz.outputs[1], wob.inputs[1])
    q.link(wob.outputs[0], vo.inputs['Vector'])
    vo.inputs['Scale'].default_value = 1.15
    crack = q.math('MULTIPLY', q.ramp(vo.outputs[0], .0, .022, 1, 0), q.ramp(big, .5, .6))
    col = q.mix(q.math('MULTIPLY', crack, .8), col, '#1d1a13')
    gm = q.n('NewGeometry')
    nzs = q.n('SeparateXYZ')
    q.link(gm.outputs['Normal'], nzs.inputs[0])
    up = q.math('ADD', q.math('MULTIPLY', nzs.outputs[2], .62), q.math('MULTIPLY', q.noise(p, 1.6, 6, .65), 1.0))
    k = q.math('MULTIPLY', q.ramp(up, 1.12 - moss * .55, 1.30 - moss * .55), .92)
    k = q.math('MAXIMUM', k, q.math('MULTIPLY', q.math('SUBTRACT', 1.0, dirt), q.ramp(big, .42, .62, 0, .8 * min(1, moss * 1.6))))
    mcol = q.mix(q.ramp(q.noise(p, 9, 4), .35, .65), '#24390f', '#5f7d22')
    glow = None
    h = q.math('ADD', q.math('MULTIPLY', mid, .5), q.math('MULTIPLY', fine, .16))
    h = q.math('SUBTRACT', h, q.math('MULTIPLY', crack, .5))
    h = q.math('ADD', h, q.math('MULTIPLY', k, q.math('MULTIPLY', q.noise(p, 60, 3, .8), .55)))
    if carve:
        im = q.n('TexImage')
        im.image = bpy.data.images.load(os.path.join(TEX, carve), check_existing=True)
        im.image.colorspace_settings.name = 'Non-Color'
        im.extension = 'EXTEND'
        q.link(q.n('TexCoord').outputs['UV'], im.inputs[0])
        cut = im.outputs[0]
        k = q.math('MULTIPLY', k, q.math('SUBTRACT', 1.0, q.math('MULTIPLY', cut, .8)))
        col = q.mix(q.math('MULTIPLY', cut, .72), col, '#2a2318')
        h = q.math('SUBTRACT', h, q.math('MULTIPLY', cut, 1.5))
        glow = q.n('Value')
        glow.name = 'Glow'
        glow.outputs[0].default_value = 0.0
    col = q.mix(k, col, mcol)
    s = q.n('BsdfPrincipled')
    q.link(col, s.inputs['Base Color'])
    q.put(s.inputs['Roughness'], q.math('SUBTRACT', .92 - .5 * wet, q.math('MULTIPLY', fine, .15)))
    q.link(q.bump(h, .85, .035), s.inputs['Normal'])
    if carve:
        e = q.math('MULTIPLY', q.math('POWER', cut, 1.5), glow.outputs[0])
        q.put(s.inputs['Emission Color'], '#ffb13c')
        q.link(e, s.inputs['Emission Strength'])
    return q.out(s.outputs[0])


def mat_bark(name, a='#2f2418', b='#6e5638', moss=.35):
    q = N_(name)
    p = q.pos()
    st = q.noise(q.pos(5, 5, .9), 1.6, 6, .6)
    fi = q.noise(p, 22, 4, .7)
    col = q.mix(q.ramp(st, .34, .66), a, b)
    gm, s_ = q.n('NewGeometry'), q.n('SeparateXYZ')
    q.link(gm.outputs['Normal'], s_.inputs[0])
    k = q.ramp(q.math('ADD', q.math('MULTIPLY', s_.outputs[2], .5), q.noise(p, 1.3, 6, .65)), 1.02 - moss * .5, 1.2 - moss * .5)
    ao = q.n('AmbientOcclusion', samples=6)
    ao.inputs['Distance'].default_value = .4
    col = q.mix(q.math('MULTIPLY', k, .9), col, q.mix(q.ramp(fi, .3, .7), '#26380f', '#5c7a24'))
    col = q.mix(q.math('MULTIPLY', q.ramp(ao.outputs['AO'], .8, .25), .7), col, '#120e09')
    s = q.n('BsdfPrincipled')
    q.link(col, s.inputs['Base Color'])
    s.inputs['Roughness'].default_value = .9
    q.link(q.bump(q.math('ADD', st, q.math('MULTIPLY', fi, .3)), .9, .06), s.inputs['Normal'])
    return q.out(s.outputs[0])


def mat_leaf(name, a, b, vein='#a9c46a', ribs=9, gloss=.42, through=.45, cards=False):
    """A leaf with its veins (UV: u across, v along), light coming through it."""
    q = N_(name)
    q.m.use_backface_culling = False
    uv = q.n('SeparateXYZ')
    q.link(q.n('TexCoord').outputs['UV'], uv.inputs[0])
    u = q.math('ABSOLUTE', q.math('SUBTRACT', uv.outputs[0], .5))
    rnd = q.n('ObjectInfo').outputs['Random']
    col = q.mix(q.ramp(q.math('ADD', q.math('MULTIPLY', q.noise(q.pos(), 2.3, 3), .7), q.math('MULTIPLY', rnd, .5)), .3, .8), a, b)
    mid = q.ramp(u, .0, .028, 1, 0)
    side = q.math('PINGPONG', q.math('ADD', q.math('MULTIPLY', uv.outputs[1], ribs), q.math('MULTIPLY', u, -ribs * .55)), .5)
    sv = q.math('MULTIPLY', q.ramp(side, .0, .09, 1, 0), .5) if ribs else 0.0
    k = q.math('MAXIMUM', mid, sv)
    col = q.mix(q.math('MULTIPLY', k, .45), col, vein)
    s = q.n('BsdfPrincipled')
    q.link(col, s.inputs['Base Color'])
    s.inputs['Roughness'].default_value = gloss
    s.inputs['Specular IOR Level'].default_value = .35
    q.link(q.bump(q.math('SUBTRACT', q.math('MULTIPLY', side, .8) if ribs else 0.0, k), .5, .02), s.inputs['Normal'])
    t = q.n('BsdfTranslucent')
    q.link(q.mix(.5, col, '#9ab52a'), t.inputs[0])
    mx = q.n('MixShader')
    mx.inputs[0].default_value = through
    q.link(s.outputs[0], mx.inputs[1])
    q.link(t.outputs[0], mx.inputs[2])
    return q.out(mx.outputs[0])


def mat_ground():
    q = N_('GateGround')
    p = q.pos()
    big, mid, fine = q.noise(p, .5, 5), q.noise(p, 5, 6, .65), q.noise(p, 34, 4, .75)
    earth = q.mix(q.ramp(mid, .35, .65), '#231a10', '#4d3b24')
    leafy = q.n('TexVoronoi')
    q.link(p, leafy.inputs['Vector'])
    leafy.inputs['Scale'].default_value = 9
    sc = q.n('SeparateColor')
    q.link(leafy.outputs['Color'], sc.inputs[0])
    earth = q.mix(q.math('MULTIPLY', q.ramp(sc.outputs[0], .55, .6), .7), earth, q.mix(sc.outputs[1], '#5b4322', '#7d5a26'))           # fallen leaves
    moss = q.mix(q.ramp(fine, .3, .7), '#203510', '#4f6d20')
    col = q.mix(q.ramp(q.math('ADD', q.math('MULTIPLY', big, .7), q.math('MULTIPLY', mid, .3)), .44, .56), earth, moss)
    s = q.n('BsdfPrincipled')
    q.link(col, s.inputs['Base Color'])
    s.inputs['Roughness'].default_value = .88
    q.link(q.bump(q.math('ADD', q.math('ADD', mid, q.math('MULTIPLY', fine, .4)), q.math('MULTIPLY', leafy.outputs[0], -.8)), .8, .05), s.inputs['Normal'])
    return q.out(s.outputs[0])


def mat_bronze(name, a='#3d281a', b='#8a6038'):
    """The door: bronze gone brown and green."""
    q = N_(name)
    p = q.pos()
    n1, n2, n3 = q.noise(p, 2.2, 6, .6), q.noise(p, 11, 5, .7), q.noise(q.pos(3, 3, .4), 1.6, 5)
    col = q.mix(q.ramp(n2, .35, .65), a, b)
    ao = q.n('AmbientOcclusion', samples=6)
    ao.inputs['Distance'].default_value = .18
    pat = q.math('MAXIMUM', q.math('MULTIPLY', q.ramp(n3, .52, .68), .7), q.math('MULTIPLY', q.ramp(ao.outputs['AO'], .9, .4), .8))
    col = q.mix(pat, col, q.mix(q.ramp(n2, .4, .6), '#24443a', '#4f7f6a'))
    s = q.n('BsdfPrincipled')
    q.link(col, s.inputs['Base Color'])
    q.put(s.inputs['Metallic'], q.math('SUBTRACT', .95, q.math('MULTIPLY', pat, .8)))
    q.put(s.inputs['Roughness'], q.ramp(n1, .3, .7, .34, .62))
    q.link(q.bump(q.math('ADD', n2, n1), .3, .02), s.inputs['Normal'])
    return q.out(s.outputs[0])


def mat_water():
    q = N_('GateWater')
    w = q.n('Value')
    w.name = 'T'
    a, b = q.n('TexNoise', noise_dimensions='4D'), q.n('TexNoise', noise_dimensions='4D')
    for x, sc, sp in ((a, 2.6, .55), (b, 9.0, 1.1)):
        q.link(q.pos(), x.inputs['Vector'])
        q.link(q.math('MULTIPLY', w.outputs[0], sp), x.inputs['W'])
        x.inputs['Scale'].default_value, x.inputs['Detail'].default_value = sc, 2
    s = q.n('BsdfPrincipled')
    q.put(s.inputs['Base Color'], '#0d2f30')
    s.inputs['Roughness'].default_value = .06
    s.inputs['Specular IOR Level'].default_value = .8
    q.link(q.bump(q.math('ADD', a.outputs[0], q.math('MULTIPLY', b.outputs[0], .35)), .45, .05), s.inputs['Normal'])
    return q.out(s.outputs[0]), w.outputs[0]


def mat_fall(strength=.55):
    """Falling water: threads that run down (T, seconds), thin at the sides."""
    q = N_('GateFall', blended=True)
    t = q.n('Value')
    t.name = 'T'
    uv = q.n('SeparateXYZ')
    q.link(q.n('TexCoord').outputs['UV'], uv.inputs[0])
    ks = []
    for fx, fy, sp in ((14, .8, 2.3), (34, 1.7, 3.1), (5, .5, 1.9)):
        c = q.n('CombineXYZ')
        q.link(q.math('MULTIPLY', uv.outputs[0], fx), c.inputs[0])
        q.link(q.math('SUBTRACT', q.math('MULTIPLY', uv.outputs[1], fy), q.math('MULTIPLY', t.outputs[0], sp * fy)), c.inputs[1])     # v runs down the fall: minus, or it climbs
        ks.append(q.noise(c.outputs[0], 1.0, 2, .6))
    f = q.math('ADD', q.math('MULTIPLY', ks[0], .5), q.math('ADD', q.math('MULTIPLY', ks[1], .28), q.math('MULTIPLY', ks[2], .3)))
    col = q.mix(q.ramp(f, .42, .68), '#4d7d78', '#f4f8ea')
    e = q.n('Emission')
    q.link(col, e.inputs[0])
    e.inputs[1].default_value = strength
    d = q.n('BsdfDiffuse')
    q.link(col, d.inputs[0])
    ad = q.n('MixShader')
    ad.inputs[0].default_value = .45
    q.link(e.outputs[0], ad.inputs[1])
    q.link(d.outputs[0], ad.inputs[2])
    edge = q.math('MULTIPLY', q.ramp(q.math('PINGPONG', uv.outputs[0], .5), .0, .16), q.ramp(f, .30, .55, .45, 1))
    mx = q.n('MixShader')
    q.link(edge, mx.inputs[0])
    q.link(q.n('BsdfTransparent').outputs[0], mx.inputs[1])
    q.link(ad.outputs[0], mx.inputs[2])
    return q.out(mx.outputs[0]), t.outputs[0]


def mat_emit(name, col, strength):
    q = N_(name)
    e = q.n('Emission')
    q.put(e.inputs[0], col)
    e.inputs[1].default_value = strength
    return q.out(e.outputs[0]), e.inputs[1]


# ------------------------------------------------------------------ meshes
class MB:
    """Vertices, faces, UVs and materials gathered into one object."""

    def __init__(self, name):
        self.name, self.v, self.f, self.uv, self.mi, self.mats = name, [], [], [], [], []

    def add(self, verts, faces, mat, uv=None):
        k = len(self.v)
        self.v += [tuple(p) for p in verts]
        self.f += [tuple(i + k for i in f) for f in faces]
        self.uv += [tuple(q) for q in uv] if uv is not None else [(0, 0)] * len(verts)
        if mat not in self.mats:
            self.mats.append(mat)
        self.mi += [self.mats.index(mat)] * len(faces)

    def part(self, p, mat):
        self.add(p['verts'], p['faces'], mat)

    def build(self, coll, smooth=True):
        me = bpy.data.meshes.new(self.name)
        me.from_pydata(self.v, [], self.f)
        uv = me.uv_layers.new(name='UVMap')
        li = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get('vertex_index', li)
        uv.data.foreach_set('uv', np.asarray(self.uv, np.float32)[li].ravel())
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set('material_index', self.mi)
        me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
        me.update()
        ob = bpy.data.objects.new(self.name, me)
        coll.objects.link(ob)
        return ob


def leaf(mb, mat, base, out, L, W, rise=.2, droop=.5, n=8, shape='heart', fold=.25, twist=0.0, wave=0.0):
    """One leaf from its stalk's end: a strip five points wide, folded along the midrib, arching over."""
    out = Vector(out).normalized()
    side0 = out.cross(V(0, 0, 1))
    side0 = side0.normalized() if side0.length > 1e-4 else V(1, 0, 0)
    verts, uv, faces = [], [], []
    for j in range(n + 1):
        t = j / n
        c = base + out * (L * t) + V(0, 0, L * (rise * math.sin(t * math.pi * .55) - droop * t * t))
        if shape == 'heart':
            w = math.sin(math.pi * min(1, .20 + .80 * t)) ** .75 * (1 + .25 * (1 - t))
        elif shape == 'blade':
            w = math.sin(math.pi * min(1, .06 + .94 * t)) ** .55
        else:                                                                              # strap
            w = min(1, .5 + 3 * t) * (1 - t ** 3)
        w = max(w, .015) * W
        sd = side0
        if twist:
            sd = Matrix.Rotation(twist * t, 3, out) @ side0
        up = sd.cross(out)
        for u in (-1, -.5, 0, .5, 1):
            z = fold * abs(u) * w + (wave * w * math.sin(9 * t + 2 * u) * abs(u) if wave else 0)
            back = -out * (.22 * L * max(0, .22 - t) * 4 * abs(u)) if shape == 'heart' else V(0, 0, 0)
            verts.append(c + sd * (u * w) + up * z + back)
            uv.append((.5 + u / 2, t))
    for j in range(n):
        for k in range(4):
            a = j * 5 + k
            faces.append((a, a + 1, a + 6, a + 5))
    mb.add(verts, faces, mat, uv)


def stalk(mb, mat, pts, r0, r1, ring=6, per=4):
    mb.part(ak.tube([Vector(p) for p in pts], [r0 + (r1 - r0) * i / (len(pts) - 1) for i in range(len(pts))], ring=ring, per=per), mat)


def hide(ob):
    ob['keep_hidden'] = True
    ob.hide_render = True
    ob.location = (0, 0, -3000)
    return ob


def polar(a, r=1.0):
    return V(math.cos(a) * r, math.sin(a) * r, 0)


def make_fern(coll, rnd, name, M, L=1.1):
    """Real fronds: a stem with twenty pairs of leaflets."""
    mb = MB(name)
    n = rnd.randint(9, 13)
    for i in range(n):
        o = polar(i * 2 * math.pi / n + rnd.uniform(-.25, .25))
        l_, rise, droop = L * rnd.uniform(.75, 1.15), rnd.uniform(.7, 1.05), rnd.uniform(.55, .95)
        P = [o * (l_ * t) + V(0, 0, l_ * (rise * math.sin(t * math.pi * .62) - droop * t * t)) for t in np.linspace(0, 1, 7)]
        stalk(mb, M['stem'], P, .010 * L, .003 * L, 4, 2)
        side = V(-o.y, o.x, 0)
        S = [q[0] for q in ak.catmull(P, 4)]
        for j in range(3, len(S) - 1):
            t = j / (len(S) - 1)
            ln = .30 * L * math.sin(math.pi * (.10 + .88 * t)) ** .8
            d = (S[j + 1] - S[j]).normalized()
            for s in (-1, 1):
                dr = (side * s + d * .55).normalized()
                nrm = d.cross(side).normalized()
                c = S[j]
                w = ln * .15 + .008
                tip = c + dr * ln + V(0, 0, -.18 * ln)
                m_ = c + dr * ln * .45 - V(0, 0, .02 * ln)
                mb.add([c, m_ - d * w + nrm * .1 * w, tip, m_ + d * w + nrm * .1 * w, m_ - nrm * .12 * w], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], M['fern'][i % 2], [(.5, 0), (0, .5), (.5, 1), (1, .5), (.5, .5)])
    return hide(mb.build(coll))


def make_bigleaf(coll, rnd, name, M, s=1.3):
    mb = MB(name)
    n = rnd.randint(6, 9)
    for i in range(n):
        o = polar(i * 2 * math.pi / n + rnd.uniform(-.4, .4))
        h = s * rnd.uniform(.45, 1.0)
        tip = o * s * rnd.uniform(.22, .42) + V(0, 0, h)
        stalk(mb, M['stem'], [(0, 0, 0), o * s * .08 + V(0, 0, h * .6), tip], .022 * s, .012 * s)
        leaf(mb, M['big'][i % 2], tip, o + V(0, 0, -rnd.uniform(.1, .5)), s * rnd.uniform(.5, .72), s * rnd.uniform(.20, .28), .1, .35, 9, 'heart', .18, wave=.08)
    return hide(mb.build(coll))


def make_banana(coll, rnd, name, M, s=2.6):
    mb = MB(name)
    stalk(mb, M['stem'], [(0, 0, -.1), (0, 0, s * .25), (0, 0, s * .45)], .10 * s / 2.6, .06 * s / 2.6, 8)
    for i in range(8):
        o = polar(i * 2.4 + rnd.uniform(-.3, .3)) + V(0, 0, rnd.uniform(.5, 1.5))
        leaf(mb, M['paddle'][i % 2], V(0, 0, s * .42), o, s * rnd.uniform(.6, .9), s * rnd.uniform(.085, .12), .15, rnd.uniform(.35, .7), 12, 'blade', .3, wave=.12)
    return hide(mb.build(coll))


def make_strap(coll, rnd, name, M, s=.9):
    """A rosette of long leaves."""
    mb = MB(name)
    n = 20
    for i in range(n):
        o = polar(i * 2.4 + rnd.uniform(-.2, .2)) + V(0, 0, .45 + 1.6 * i / n)
        leaf(mb, M['paddle'][i % 2], V(0, 0, .02), o, s * rnd.uniform(.7, 1.1), s * .055, .15, rnd.uniform(.4, .9), 7, 'strap', .5)
    return hide(mb.build(coll))


def make_shrub(coll, rnd, name, M, s=1.0, leaves=130):
    mb = MB(name)
    tips = []
    for i in range(9):
        o = polar(i * .7 + rnd.uniform(-.2, .2), rnd.uniform(.25, .75) * s) + V(0, 0, s * rnd.uniform(.5, 1.0))
        stalk(mb, M['stem'], [(0, 0, 0), o * .5 + V(0, 0, .1 * s), o], .014 * s, .006 * s, 5, 2)
        tips.append(o)
    for i in range(leaves):
        o = tips[i % 9]
        p = V(0, 0, 0).lerp(o, rnd.uniform(.45, 1.02)) + V(rnd.gauss(0, .07), rnd.gauss(0, .07), rnd.gauss(0, .06)) * s
        d = V(p.x, p.y, 0).normalized() * .8 + V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.5, .5))
        leaf(mb, M['small'][i % 3], p, d, s * rnd.uniform(.14, .24), s * rnd.uniform(.045, .07), .1, .3, 4, 'blade', .25)
    return hide(mb.build(coll))


def make_canopy(coll, rnd, name, M, s=1.0, leaves=260):
    """A bough: twigs and a flattened cloud of leaves."""
    mb = MB(name)
    ends = [polar(i * .9, rnd.uniform(.5, 1.5) * s) + V(0, 0, rnd.uniform(-.15, .35) * s) for i in range(7)]
    for e in ends:
        stalk(mb, M['bark'], [(0, 0, -.25 * s), e * .5 + V(0, 0, .05 * s), e], .035 * s, .010 * s, 5, 2)
    for i in range(leaves):
        e = ends[i % 7]
        p = V(0, 0, 0).lerp(e, rnd.uniform(.4, 1.1)) + V(rnd.gauss(0, .24), rnd.gauss(0, .24), rnd.gauss(0, .13)) * s
        d = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.6, .15)) + V(e.x, e.y, 0) * .4
        leaf(mb, M['small'][i % 3], p, d, s * rnd.uniform(.22, .38), s * rnd.uniform(.065, .10), .08, .3, 3, 'blade', .22)
    return hide(mb.build(coll))


def make_ivy(coll, rnd, name, M, n=46, r=.55):
    """Leaves lying on a wall that faces -Y."""
    mb = MB(name)
    for i in range(n):
        a, q = rnd.uniform(0, 6.28), r * math.sqrt(rnd.random())
        p = V(math.cos(a) * q, -.02 - .05 * rnd.random(), math.sin(a) * q * 1.3 - q * .3)
        d = V(rnd.uniform(-.8, .8), -.25, -rnd.uniform(.3, 1))
        leaf(mb, M['small'][i % 3], p, d, rnd.uniform(.10, .19), rnd.uniform(.045, .075), .25, .1, 4, 'heart', .2)
    return hide(mb.build(coll))


def make_orchid(coll, rnd, name, M, petal):
    mb = MB(name)
    for i in range(5):
        a = i * 1.3
        leaf(mb, M['paddle'][0], V(0, 0, 0), polar(a) + V(0, 0, .5), .38, .05, .2, .5, 6, 'strap', .4)
    for s_ in range(3):
        o = polar(s_ * 2.1 + .4)
        P = [V(0, 0, 0), o * .10 + V(0, 0, .30), o * .26 + V(0, 0, .46), o * .44 + V(0, 0, .43)]
        stalk(mb, M['stem'], P, .007, .004, 5, 4)
        S = [q[0] for q in ak.catmull(P, 4)][5:]
        for c in S:
            f = (o * .5 + V(rnd.uniform(-.5, .5), rnd.uniform(-1.0, .1), rnd.uniform(-.1, .4))).normalized()
            sd = f.cross(V(0, 0, 1)).normalized()
            up = sd.cross(f)
            c = c + f * .02
            for k in range(5):
                an = math.pi / 2 + k * 2 * math.pi / 5
                r_ = .062 if k in (1, 4) else .055
                d = sd * math.cos(an) + up * math.sin(an)
                w = d.cross(f) * (.034 if k in (1, 4) else .022)
                O_ = [c] + [c + d * (r_ * (.56 - .46 * math.cos(q))) + w * math.sin(q) * (1.0 if abs(q - 3.14) > .1 else .8) + f * (.010 * math.sin(q) ** 2) for q in np.linspace(.35, 5.93, 11)]
                mb.add([c + d * r_ * .5 + f * .002] + O_, [(0, 1 + j, 1 + (j + 1) % 12) for j in range(12)], petal, [(.5, .5)] * 13)
            mb.part(ak.uv_sphere(c + f * .012 - up * .012, (.012, .012, .014), segs=6, rings=5), M['eye'])
    return hide(mb.build(coll))


def strand(mb, rnd, M, pts, r=.022, leaves=6.0, size=.16):
    """A liana through pts with leaves on it."""
    stalk(mb, M['liana'], pts, r, r * .75, 6, 6)
    S = [q[0] for q in ak.catmull([Vector(p) for p in pts], 8)]
    L = sum((b - a).length for a, b in zip(S, S[1:]))
    for i in range(int(L * leaves)):
        k = rnd.uniform(0, len(S) - 1.01)
        p = S[int(k)].lerp(S[int(k) + 1], k % 1)
        d = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), -rnd.uniform(.3, 1.4))
        leaf(mb, M['small'][i % 3], p, d, size * rnd.uniform(.7, 1.3), size * .36, .1, .15, 4, 'heart', .2)


def boulder(name, coll, mat, c, r, seed, amp=.28, sub=4):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    off = V(seed * 7.3, seed * 3.1, seed * 5.7)
    for v in bm.verts:
        d = v.co.normalized()
        k = 1 + amp * noise.noise(d * 1.3 + off) + amp * .55 * noise.noise(d * 3.1 + off) + amp * .22 * noise.noise(d * 8 + off)
        v.co = Vector(c) + Vector((d.x * r[0], d.y * r[1], d.z * r[2])) * k
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.shade_smooth()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def lathe_y(profile, seg=96):
    """Turn (radius, y) points round the door's axis."""
    rings = [[V(math.cos(2 * math.pi * k / seg) * r, y, math.sin(2 * math.pi * k / seg) * r) for k in range(seg)] for r, y in profile]
    return ak.fix_normals(ak.loft(rings))


def bevelled(name, coll, verts, faces, mats, w=.03, seg=2, uv=None, face_mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for m in mats:
        me.materials.append(m)
    if face_mat:
        me.polygons.foreach_set('material_index', face_mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    b = ob.modifiers.new('b', 'BEVEL')
    b.width, b.segments, b.limit_method, b.angle_limit = w, seg, 'ANGLE', .5
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = new
    if uv:
        la = new.uv_layers.new(name='UVMap')
        for l in new.loops:
            la.data[l.index].uv = uv(new.vertices[l.vertex_index].co)
    new.shade_auto_smooth(angle=.7) if hasattr(new, 'shade_auto_smooth') else None
    return ob


# ------------------------------------------------------------------ the ground
def height(x, y):
    """The forest floor: level along the path, dipping to the pool on the left, rising to the sides."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    pth = np.exp(-(x - path_x(y)) ** 2 / 2.6)
    z = .22 * np.sin(x * .55 + 1.3) * np.cos(y * .43) + .10 * np.sin(x * 1.7 + y * 1.1)
    z = z * (1 - pth) + .0
    z = z + 1.7 * OV._smooth(np.abs(x) - 7.5 + .8 * np.sin(y * .5), 0, 9) * np.where(x < 0, OV._smooth(np.hypot(x - POOL.x, y - POOL.y), 3.5, 7), 1)
    d = np.hypot((x - POOL.x) / 1.15, (y - POOL.y) / 1.35)
    z = z - 1.0 * (1 - OV._smooth(d, 1.5, 3.0))
    st = np.abs(y + 9.6 + .7 * np.sin(x * .6) + .10 * x)                                   # the stream runs across, under the last slab of the path
    return z - .62 * (1 - OV._smooth(st, .45, 1.25)) * OV._smooth(-x, -13, -7)


def path_x(y):
    y = np.asarray(y, float)
    return np.where(y < FOOT_Y, 1.25 * np.sin((y - FOOT_Y) * .16) * -1, 0.0)


def ground(coll, M):
    xs, ys = np.linspace(-26, 26, 261), np.linspace(-34, 14, 241)
    X, Y = np.meshgrid(xs, ys)
    ob = OV.heightfield('GateGround', coll, xs, ys, height(X, Y), M['ground'], V(0, 0, 0))
    return ob


# ------------------------------------------------------------------ the vault's front
def masonry(coll, M, rnd):
    st = [M['st0'], M['st1'], M['st2']]
    # the facade: big courses, broken along the top
    mb = ak.MeshBuilder('GateWall')
    X0, X1 = -5.4, 8.6
    top = lambda x: 7.0 - .9 * max(0, abs(x - .6) - 3.8) ** .8 + .45 * math.sin(x * 2.1 + 1)
    hole = lambda u, v: math.hypot(u + X0, v - DC.z) < ARCH0 + .12 or (v > top(u + X0))
    sw.ashlar_wall(mb, V(X0, .12, 0), V(1, 0, 0), V(0, -1, 0), X1 - X0, 7.6, st, M['dark'], rnd, hole=hole, rows=(.46, .56, .66), lengths=(.8, 1.7), depth=.5, gap=.035, proud=.05, missing=.012, chipped=.10, cracked=.10)
    mb.build(coll)
    mb = ak.MeshBuilder('GateSides')                                                       # its left end turns back into the hill
    sw.ashlar_wall(mb, V(X0, 5.0, 0), V(0, -1, 0), V(-1, 0, 0), 4.9, 6.4, st, M['dark'], rnd, hole=lambda u, v: v > 4.2 + u * .45, rows=(.46, .56, .66), lengths=(.8, 1.6), depth=.5, gap=.035, proud=.05)
    mb.build(coll)
    # terrace and stair
    mb = ak.MeshBuilder('GateTerrace')
    y = TOP_Y
    while y < .5:                                                                          # flags
        d = rnd.uniform(.62, .95)
        x = -3.95
        while x < 3.95:
            w = min(rnd.uniform(.7, 1.35), 3.95 - x)
            if w > .2:
                mb.add(sw.chamfer_box(V(x + w / 2, y + d / 2, TZ - .10 + rnd.uniform(-.008, .008)), (w - .025, d - .025, .2), ch=.025), rnd.choice(st))
            x += w
        y += d
    for k in range(STEPS):
        z, yy = TZ - (k + 1) * TZ / STEPS, TOP_Y - (k + 1) * RUN
        x = -2.15
        while x < 2.15:
            w = min(rnd.uniform(.8, 1.6), 2.15 - x)
            if 2.15 - x - w < .3:
                w = 2.15 - x
            mb.add(sw.chamfer_box(V(x + w / 2, yy + RUN / 2 + .04 + rnd.uniform(-.012, .012), z / 2 - .1), (w - .018, RUN + .10, z + .2 + rnd.uniform(-.008, .008)), ch=.028), rnd.choice(st))
            x += w
    for sd in (-1, 1):                                                                     # the terrace's front wall, then the stair's cheeks
        x = 2.75
        while x < 4.1:
            for z in (.32, .82, 1.27):
                mb.add(sw.chamfer_box(V(sd * (x + .32), TOP_Y - .02, z - .05), (.62, .5, .46), ch=.035), rnd.choice(st))
            x += .65
        for z in (.32, .82, 1.27):
            for y in np.arange(TOP_Y + .4, .3, .8):
                mb.add(sw.chamfer_box(V(sd * 4.0, y, z - .05), (.45, .78, .46), ch=.035), rnd.choice(st))
        mb.add(sw.chamfer_box(V(sd * 3.4, TOP_Y - .06, TZ + .06), (1.55, .62, .2), ch=.04), rnd.choice(st))
    mb.build(coll)
    for sd in (-1, 1):                                                                     # sloping balustrades
        x0, x1 = 2.15, 2.68
        L = STEPS * RUN
        n = 5
        for i in range(n):
            a, b = i / n, (i + 1) / n - .008
            top_ = lambda t: TZ + .30 - (TZ + .02) * t
            vs = [V(sd * x, TOP_Y - L * t, z) for t in (a, b) for x in (x0, x1) for z in (-.2, top_(t))]
            fs = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (1, 3, 7, 5), (0, 4, 6, 2)]
            part = ak.fix_normals(dict(verts=vs, faces=fs))
            bevelled(f'Cheek{sd}{i}', coll, part['verts'], part['faces'], [st[(i + sd) % 3]], .035)
        mb2 = ak.MeshBuilder(f'Newel{sd}')
        mb2.add(sw.chamfer_box(V(sd * 2.42, FOOT_Y - .12, .28), (.78, .66, .76), ch=.05), M['st1'])
        mb2.build(coll)
    # the arch: eleven carved stones
    names = ['glyph0', 'glyph1', 'bone', 'glyph3', 'glyph7', 'muscle', 'glyph2', 'glyph5', 'nerve', 'glyph6', 'glyph4']
    A0, A1 = math.radians(196), math.radians(-16)
    glow = {}
    for i, nm in enumerate(names):
        a, b = A0 + (A1 - A0) * i / 11, A0 + (A1 - A0) * (i + 1) / 11
        a, b = a - .006, b + .006
        key = nm == 'muscle'
        r0, r1, fy = (ARCH0 - .03, ARCH1 + .20, FRONT - .10) if key else (ARCH0, ARCH1 + rnd.uniform(-.03, .03), FRONT + rnd.uniform(-.02, .02))
        m = mat_stone('Carve_' + nm, '#76684a', '#b5a274', .28, carve=nm + '.png')
        k = 6
        vs = [DC + V(math.cos(a + (b - a) * j / k) * r, yv, math.sin(a + (b - a) * j / k) * r) for yv in (fy, .35) for r in (r0, r1) for j in range(k + 1)]
        at = lambda y_, r_, j: y_ * 2 * (k + 1) + r_ * (k + 1) + j
        fs = [(tuple(at(0, 0, j) for j in range(k + 1)) + tuple(at(0, 1, j) for j in range(k, -1, -1))), tuple(at(1, 0, j) for j in range(k + 1)) + tuple(at(1, 1, j) for j in range(k, -1, -1))]
        for j in range(k):
            fs += [(at(0, 0, j), at(0, 0, j + 1), at(1, 0, j + 1), at(1, 0, j)), (at(0, 1, j), at(0, 1, j + 1), at(1, 1, j + 1), at(1, 1, j))]
        fs += [(at(0, 0, 0), at(0, 1, 0), at(1, 1, 0), at(1, 0, 0)), (at(0, 0, k), at(0, 1, k), at(1, 1, k), at(1, 0, k))]
        part = ak.fix_normals(dict(verts=vs, faces=fs))
        half, rm, wd = (a + b) / 2, (r0 + r1) / 2, (r1 - r0)

        def uv(c, half=half, rm=rm, wd=wd):
            d = c - DC
            an, r = math.atan2(d.z, d.x), math.hypot(d.x, d.z)
            an = an + 2 * math.pi if an < -math.pi / 2 else an
            return .5 + (half - an) * rm / (wd * 1.02), .5 + (r - rm) / (wd * 1.02)
        bevelled('Arch_' + nm, coll, part['verts'], part['faces'], [m], .035, uv=uv)
        if nm in ('bone', 'muscle', 'nerve'):
            c = DC + V(math.cos(half) * rm, fy - .35, math.sin(half) * rm)
            li = bpy.data.lights.new('Glow_' + nm, 'POINT')
            li.color, li.energy, li.shadow_soft_size = ak.lin('#ffb347')[:3], 0.0, .2
            lo = bpy.data.objects.new('Glow_' + nm, li)
            lo.location = c
            coll.objects.link(lo)
            glow[nm] = (m.node_tree.nodes['Glow'].outputs[0], li, c)
    # inside the arch: stepped rings, the carved band, the door
    for r0, r1, y0 in ((2.02, 2.34, -.18), (1.80, 2.06, -.02)):
        part = lathe_y([(r1, y0), (r0 + .03, y0), (r0, y0 + .03), (r0, .7), (r1, .7)])
        for i, v in enumerate(part['verts']):
            part['verts'][i] = v + DC
        ob = MB('ArchRing')
        ob.part(part, M['st1' if r0 > 2 else 'st2'])
        ob.build(coll)
    band = mat_stone('CarveBand', '#6a5c40', '#a08c60', .12, carve='band.png')
    mb = MB('DoorBand')
    seg = 128
    vs, uv, fs = [], [], []
    for j in range(seg + 1):
        a = 2 * math.pi * j / seg
        for r, v_ in ((1.38, 0), (1.80, 1)):
            vs.append(DC + V(math.cos(a) * r, .13, math.sin(a) * r))
            uv.append((j / seg, v_))
    for j in range(seg):
        fs.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
    mb.add(vs, fs, band, uv)
    o = mb.build(coll)
    glow['band'] = (band.node_tree.nodes['Glow'].outputs[0], None, DC)
    # the jambs below the springing: plinth, great hand, capital
    for sd in (-1, 1):
        mb = ak.MeshBuilder(f'Jamb{sd}')
        x = sd * 2.72
        for k, z in enumerate((.24, .76, 1.28, 1.80)):
            for xx, w in ((1.52 + .10 * (k % 2), .62), (2.22 + .10 * (k % 2), .74), (3.0, .84)):
                if k == 0 or xx > 2 or math.hypot(xx, TZ + z - DC.z) > 1.95:
                    mb.add(sw.chamfer_box(V(sd * xx, .02, TZ + z), (w, .62, .50), ch=.035), M['st%d' % ((k + int(xx * 3)) % 3)])
        mb.add(sw.chamfer_box(V(x, -.52, TZ + .16), (.98, .98, .32), ch=.05), M['st0'])
        mb.add(sw.chamfer_box(V(x, -.50, TZ + .43), (.84, .84, .24), ch=.05), M['st1'])
        mb.build(coll)
        stone_hand(coll, M['hand'], V(x, -.56, TZ + .53), sd)
    return glow


def door(coll, M):
    """The bronze door: rings, twelve spokes, a hub with a keyhole nobody has a key for."""
    mb = MB('GateDoor')
    y = .20
    part = lathe_y([(0, y - .05), (.20, y - .05), (.23, y - .02), (.23, y + .02), (.36, y + .02), (.38, y - .06), (.50, y - .06), (.52, y + .01), (.78, y + .01), (.80, y - .05), (.90, y - .05), (.92, y + .02),
                    (1.20, y + .02), (1.22, y - .08), (1.38, y - .08), (1.41, y - .04), (1.41, y + .3)])
    mb.part(dict(verts=[v + DC for v in part['verts']], faces=part['faces']), M['bronze'])
    for k in range(4):
        a = k * math.pi / 2
        d = V(math.cos(a), 0, math.sin(a))
        stalk(mb, M['bronze_lt'], [DC + d * .20 + V(0, y - .05, 0), DC + d * .7 + V(0, y - .06, 0), DC + d * 1.26 + V(0, y - .06, 0)], .034, .034, 10, 1)
    for k in range(8):
        a = (k + .5) * math.pi / 4
        d = V(math.cos(a), 0, math.sin(a))
        stalk(mb, M['bronze_lt'], [DC + d * .92 + V(0, y, 0), DC + d * 1.21 + V(0, y, 0)], .022, .022, 8, 1)
    for k in range(24):
        a = (k + .5) * math.pi / 12
        mb.part(ak.uv_sphere(DC + V(math.cos(a) * 1.30, y - .085, math.sin(a) * 1.30), .032, segs=10, rings=7), M['bronze_lt'])
    for r in (.43, .85):
        mb.part(ak.loop_tube([DC + V(math.cos(a) * r, y - .065, math.sin(a) * r) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)], .020, ring=7), M['bronze_lt'])
    mb.part(ak.uv_sphere(DC + V(0, y - .06, 0), (.15, .08, .15), segs=24, rings=12), M['bronze_lt'])
    mb.part(ak.uv_sphere(DC + V(0, y - .125, .025), (.032, .03, .032), segs=12, rings=8), M['dark'])
    mb.part(ak.tube([DC + V(0, y - .13, .01), DC + V(0, y - .125, -.065)], [.012, .022], ring=8, per=1), M['dark'])
    return mb.build(coll)


def stone_hand(coll, mat, base, sd):
    """A forearm and an open hand, palm out, in worn stone. sd -1: on the left as you face the door; the thumbs point inward."""
    mb = MB('HandRaw')
    P = lambda x, y, z: base + V(-sd * x, y, z)                                             # x toward the door
    tube = lambda pts, rr, ring=18: mb.part(ak.tube([P(*p) for p in pts], rr, ring=ring, per=5), mat)
    tube([(0, 0, -.05), (0, 0, .25), (0, .0, .62), (0, 0, .98), (0, 0, 1.12)], [(.29, .27), (.27, .25), (.23, .20), (.175, .14), (.18, .135)])
    tube([(0, 0, 1.02), (.0, 0, 1.18), (.0, -.005, 1.40), (0, 0, 1.56)], [(.17, .12), (.235, .115), (.27, .105), (.255, .09)])
    mb.part(ak.uv_sphere(P(.13, -.07, 1.24), (.10, .075, .15), segs=16, rings=10), mat)       # the ball of the thumb, and the heel of the hand
    mb.part(ak.uv_sphere(P(-.13, -.055, 1.24), (.09, .07, .16), segs=16, rings=10), mat)
    for x, L, lean in ((.185, .46, .06), (.066, .55, .015), (-.058, .51, -.03), (-.178, .39, -.08)):   # index to little finger
        a = V(x, 0, 1.52)
        pts = [(x + lean * L * t, -.02 * math.sin(t * 3) - .035 * t * t, 1.50 + L * t) for t in (0, .33, .62, .86, 1.0)]
        tube(pts, [.068, .062, .057, .051, .042], 14)
        for t in (.36, .68):                                                                  # joints
            mb.part(ak.uv_sphere(P(x + lean * L * t, -.018, 1.50 + L * t), (.064, .06, .045), segs=12, rings=8), mat)
    tube([(.13, -.04, 1.20), (.25, -.055, 1.34), (.335, -.06, 1.49), (.375, -.055, 1.62), (.388, -.05, 1.70)], [.090, .076, .066, .060, .045], 14)
    ob = mb.build(coll)
    ob.name = f'StoneHand{sd}'
    r = ob.modifiers.new('r', 'REMESH')
    r.mode, r.voxel_size = 'VOXEL', .018
    s = ob.modifiers.new('s', 'SMOOTH')
    s.factor, s.iterations = .5, 7
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = me
    me.shade_smooth()
    return ob


def fig(coll, M, rnd):
    """The giant fig on top, its roots poured over the stones."""
    mb = MB('FigTree')
    tr = V(1.3, 1.9, 7.0)
    stalk(mb, M['fig'], [tr + V(0, 0, -.6), tr + V(.0, .1, 1.2), tr + V(-.3, .2, 3.6), tr + V(-.1, .4, 6.5), tr + V(.6, .6, 10)], 1.35, .8, 26, 6)
    F = FRONT
    roots = [  # (points, radius at the top, at the foot)
        ([(.6, 1.2, 8.2), (-.6, .3, 7.35), (-1.7, -.42, 6.9), (-2.75, -.62, 6.0), (-3.42, -.62, 4.7), (-3.62, -.70, 3.3), (-3.72, -.75, 2.0), (-3.95, -1.1, 1.0), (-4.5, -1.7, .25), (-5.1, -2.1, -.2)], .36, .15),
        ([(1.6, 1.0, 8.6), (2.4, .1, 7.7), (3.05, -.55, 6.7), (3.62, -.66, 5.5), (3.72, -.66, 4.3), (3.9, -.72, 3.0), (4.25, -.9, 1.7), (4.9, -1.5, .7), (5.6, -2.1, -.15)], .42, .17),
        ([(1.9, 1.0, 8.2), (3.4, .3, 7.4), (4.8, -.25, 6.3), (5.5, -.32, 4.9), (5.65, -.36, 3.4), (6.1, -.6, 1.9), (6.7, -1.2, .7), (7.3, -1.7, -.1)], .34, .13),
        ([(.2, 1.1, 8.0), (-.5, .1, 7.2), (-.85, -.62, 6.62), (-1.25, -.72, 6.1)], .20, .07),
        ([(1.3, .8, 8.0), (1.05, 0, 7.2), (.9, -.66, 6.60), (1.3, -.70, 6.15), (1.55, -.66, 5.9)], .20, .06),
        ([(-.2, 1.3, 8.0), (-2.2, .4, 7.2), (-3.7, -.18, 6.1), (-4.35, -.26, 4.8), (-4.55, -.30, 3.2), (-4.8, -.5, 1.6), (-5.3, -.9, .2)], .26, .09),
        ([(3.62, -.66, 5.5), (4.25, -.42, 4.6), (4.55, -.40, 3.6), (4.8, -.6, 2.4), (5.3, -1.0, 1.1), (5.9, -1.5, 0)], .15, .07),
        ([(-3.42, -.62, 4.7), (-3.95, -.45, 4.0), (-4.05, -.45, 3.0), (-4.3, -.7, 1.9), (-4.7, -1.2, .6)], .13, .06),
        ([(-2.75, -.62, 6.0), (-3.2, -.45, 5.9), (-3.75, -.35, 5.2), (-3.9, -.38, 4.5)], .10, .04),
        ([(4.8, -.25, 6.3), (5.0, -.30, 5.5), (4.75, -.34, 4.8), (4.9, -.34, 4.1)], .09, .04)]
    for pts, r0, r1 in roots:
        pts = [Vector(p) for p in pts]
        S = [q[0] for q in ak.catmull(pts, 5)]
        S = [p + V(noise.noise(p * 1.3), noise.noise(p * 1.3 + V(9, 0, 0)) * .35, noise.noise(p * 1.1 + V(0, 5, 0))) * .13 for p in S]
        R = [(r0 + (r1 - r0) * (i / (len(S) - 1)) ** .8) * (1 + .16 * noise.noise(V(i * .7, r0 * 30, 0))) for i in range(len(S))]
        mb.part(ak.tube(S, R, ring=14, per=2), M['fig'])
    for i in range(16):                                                                     # rootlets feeling their way down
        x = rnd.uniform(-3.2, 7.5)
        z = 6.7 - .5 * max(0, abs(x - .6) - 3.2)
        if abs(x) < 1.6:
            continue
        p = V(x, -.30, z)
        pts = [p]
        for k in range(5):
            p = p + V(rnd.uniform(-.25, .25), rnd.uniform(-.03, .03), -rnd.uniform(.3, .7))
            pts.append(p)
        stalk(mb, M['fig'], pts, rnd.uniform(.03, .055), .012, 7, 4)
    return mb.build(coll)


def lantern(coll, M, at, name):
    mb = MB(name)
    c = Vector(at)
    stalk(mb, M['iron'], [c + V(0, .42, .42), c + V(0, .2, .46), c + V(0, 0, .40), c + V(0, 0, .22)], .012, .012, 6, 4)
    mb.part(ak.tube([c + V(0, 0, .20), c + V(0, 0, .13)], [.03, .115], ring=6, per=1), M['iron'])
    for z in (.125, -.13):
        mb.part(ak.tube([c + V(0, 0, z - .012), c + V(0, 0, z + .012)], .10, ring=6, per=1, cap_rings=1), M['iron'])
    for k in range(6):
        d = polar(k * math.pi / 3 + .0, .092)
        stalk(mb, M['iron'], [c + d + V(0, 0, -.13), c + d + V(0, 0, .125)], .008, .008, 5, 1)
    ob = mb.build(coll, smooth=False)
    m, s = mat_emit(name + 'Fire', '#ffa23a', 9.0)
    g = MB(name + 'Glass')
    g.part(ak.uv_sphere(c + V(0, 0, -.02), (.042, .042, .085), segs=14, rings=10), m)
    go = g.build(coll)
    go.visible_shadow = False
    li = bpy.data.lights.new(name, 'POINT')
    li.color, li.energy, li.shadow_soft_size = ak.lin('#ff9a3c')[:3], 26.0, .09
    lo = bpy.data.objects.new(name + 'Light', li)
    lo.location = c + V(0, -.02, 0)
    coll.objects.link(lo)
    return dict(ob=ob, s=s, li=li)


# ------------------------------------------------------------------ water
def sheet(coll, mat, name, pts, w0, w1, n=30, bow=.10):
    P = [q[0] for q in ak.catmull([Vector(p) for p in pts], 8)]
    mb = MB(name)
    vs, uv, fs = [], [], []
    m = 24
    L = 0
    for i, p in enumerate(P):
        t = i / (len(P) - 1)
        L += (p - P[i - 1]).length if i else 0
        w = w0 + (w1 - w0) * t
        for j in range(m + 1):
            u = j / m
            vs.append(p + V((u - .5) * w, -bow * math.sin(math.pi * u) + .05 * math.sin(7 * u + 2.3 * t * 3), 0))
            uv.append((u, L))
    for i in range(len(P) - 1):
        for j in range(m):
            a = i * (m + 1) + j
            fs.append((a, a + 1, a + m + 2, a + m + 1))
    mb.add(vs, fs, mat, uv)
    ob = mb.build(coll)
    ob.visible_shadow = False
    return ob


def water(coll, M, rnd):
    S = {}
    for nm, c, r in (('Pool', (POOL.x, POOL.y, -.14), 4.6),):
        me = bpy.data.meshes.new(nm)
        me.from_pydata([(c[0] - r, c[1] - r, c[2]), (c[0] + r, c[1] - r, c[2]), (c[0] + r, c[1] + r, c[2]), (c[0] - r, c[1] + r, c[2])], [], [(0, 1, 2, 3)])
        me.materials.append(M['water'])
        coll.objects.link(bpy.data.objects.new(nm, me))
    me = bpy.data.meshes.new('Stream')
    me.from_pydata([(-9, -12.4, -.23), (15, -14.5, -.23), (15, -6.2, -.23), (-9, -7.2, -.23)], [], [(0, 1, 2, 3)])
    me.materials.append(M['water'])
    coll.objects.link(bpy.data.objects.new('Stream', me))
    m, S['fall_t'] = mat_fall()
    sheet(coll, m, 'FallHigh', [(-6.9, 1.35, 6.15), (-6.9, 1.02, 6.12), (-6.92, .72, 5.5), (-6.95, .45, 4.2), (-7.0, .25, 2.35)], .95, 1.30)
    sheet(coll, m, 'FallMid', [(-7.0, .75, 2.90), (-7.25, -.55, 2.82), (-7.35, -1.55, 2.66), (-7.4, -2.05, 1.9), (-7.42, -2.25, .9), (-7.42, -2.40, -.40)], 1.2, 1.7)
    mist = OV.mat_soft('GateMist', '#d5e2cc', .30, .60)
    mist.use_transparency_overlap = True
    S['mist'] = []
    for i in range(12):
        p = V(-7.4 + rnd.uniform(-1, 1), -2.7 + rnd.uniform(-.4, .2), rnd.uniform(-.1, .35)) if i < 8 else V(-7.0 + rnd.uniform(-.5, .5), .0, 2.85)
        S['mist'].append((OV.card(f'Mist{i}', coll, 1.7, 1.0, mist, p), p, rnd.uniform(0, 6)))
    # the rock it falls down
    k = 0
    for c, r in (((-8.6, 2.0, 4.0), (1.35, 1.5, 2.6)), ((-5.25, 2.2, 3.6), (.95, 1.5, 2.9)), ((-7.0, 2.7, 3.7), (1.7, 1.6, 2.5)), ((-7.3, 1.1, 1.1), (1.75, 1.75, 1.62)), ((-9.3, .3, 1.3), (1.5, 1.9, 2.1)), ((-5.7, .0, .8), (.9, 1.3, 1.25)),
                 ((-10.6, 2.0, 3.0), (2.2, 2.2, 3.6)), ((-9.2, -2.4, .1), (.9, .9, .75)), ((-6.2, -2.2, -.05), (.7, .6, .5)), ((-5.1, -4.6, -.05), (.6, .75, .42)), ((-9.4, -5.4, .0), (.85, .8, .6)), ((-5.6, -6.6, -.05), (.7, .55, .4)),
                 ((4.9, -4.6, .1), (.75, .65, .55)), ((3.9, -6.9, .0), (.5, .45, .35)), ((6.4, -7.4, .1), (1.0, .8, .7)), ((-3.6, -8.2, -.02), (.5, .42, .33)), ((3.1, -10.4, -.1), (.55, .5, .36)), ((-2.6, -10.7, -.1), (.6, .45, .35)), ((9.5, 1.2, 1.6), (2.2, 2.0, 3.6)), ((12.5, -1.0, 1.0), (2.2, 2.6, 2.6))):
        boulder(f'Rock{k}', coll, M['rock'], c, r, k + 1)
        k += 1
    return S


# ------------------------------------------------------------------ what grows
def planting(coll, M, rnd):
    P = dict(fern=[make_fern(coll, rnd, f'VFern{i}', M, s) for i, s in enumerate((.8, 1.1, 1.5))], big=[make_bigleaf(coll, rnd, f'VBig{i}', M, s) for i, s in enumerate((.9, 1.3, 1.8))],
             ban=[make_banana(coll, rnd, f'VBan{i}', M, s) for i, s in enumerate((2.4, 3.3))], strap=[make_strap(coll, rnd, f'VStrap{i}', M, s) for i, s in enumerate((.6, .95))],
             shrub=[make_shrub(coll, rnd, f'VShrub{i}', M, s) for i, s in enumerate((.8, 1.3))], canopy=[make_canopy(coll, rnd, f'VCan{i}', M) for i in range(3)],
             ivy=[make_ivy(coll, rnd, f'VIvy{i}', M) for i in range(3)], orw=[make_orchid(coll, rnd, 'VOrW', M, M['petal_w'])], orr=[make_orchid(coll, rnd, 'VOrR', M, M['petal_r'])])
    out, cnt = [], [0]

    def put(kind, x, y, z=None, s=1.0, yaw=None, i=None, tilt=0.0):
        pr = P[kind][rnd.randrange(len(P[kind])) if i is None else i]
        ob = pr.copy()
        ob.name = f'G_{kind}{cnt[0]}'
        cnt[0] += 1
        if 'keep_hidden' in ob:
            del ob['keep_hidden']
        ob.hide_render = False
        coll.objects.link(ob)
        ob.location = (x, y, float(height(x, y)) - .03 if z is None else z)
        ob.rotation_euler = (tilt, 0, rnd.uniform(0, 6.28) if yaw is None else yaw)
        ob.scale = (s, s, s)
        out.append(ob)
        return ob
    # by hand: what frames the front
    for a in ((('ban', -5.0, -.9, None, .8), ('fern', -4.7, -2.4, None, 1.0), ('big', -4.6, -3.7, None, .75), ('strap', -3.3, -4.2, None, 1.0), ('fern', -3.3, -5.4, None, .8), ('strap', -3.2, -6.7, None, .7),
               ('fern', 3.2, -4.2, None, .8), ('big', 4.6, -3.4, None, 1.0), ('fern', 5.6, -3.0, None, 1.2), ('ban', 7.0, -2.2, None, 1.0), ('strap', 3.3, -5.6, None, .9), ('fern', 4.2, -5.9, None, .9), ('big', 5.6, -5.8, None, 1.1),
               ('ban', 8.4, -5.0, None, 1.1), ('fern', 3.2, -7.6, None, .7), ('big', -8.9, -1.3, .9, .9), ('fern', -5.6, 1.0, 2.0, 1.0), ('ban', -9.3, 1.6, 2.8, 1.0), ('fern', -8.6, .6, 3.0, .9), ('strap', -6.0, -.5, 1.85, 1.1),
               ('fern', -8.5, 1.7, 6.0, 1.1), ('strap', -5.4, 1.9, 6.1, 1.2), ('big', -9.6, -3.7, None, 1.2), ('big', -4.0, -7.9, None, .8))):
        put(*a)
    for x, y, z, k in ((-3.45, -3.05, TZ + .15, 'orw'), (-3.1, -3.2, TZ + .13, 'orw'), (-4.3, -2.9, None, 'orr'), (-3.75, -2.95, TZ + .15, 'orr'), (3.3, -3.15, TZ + .13, 'orw'), (3.65, -3.0, TZ + .15, 'orr'), (4.5, -3.0, .5, 'orr'), (4.75, -2.7, .6, 'orw'),
                       (-1.35, -.35, 6.65, 'orw'), (-.85, -.45, 6.75, 'orw'), (2.0, -.45, 6.7, 'orw'), (3.05, -5.0, None, 'orw'), (-2.95, -4.9, None, 'orw')):
        put(k, x, y, z, rnd.uniform(.95, 1.35), yaw=rnd.uniform(-.8, .8))
    for i in range(46):                                                                     # ferns and leaves along the top of the wall
        x = rnd.uniform(-5.2, 8.4)
        z = 6.95 - .9 * max(0, abs(x - .6) - 3.8) ** .8 + .45 * math.sin(x * 2.1 + 1)
        put(rnd.choice(('fern', 'fern', 'strap', 'shrub', 'big')), x, rnd.uniform(-.1, .9), z - .25, rnd.uniform(.5, .95))
    for i in range(58):                                                                     # ivy on the stones, never on the carvings
        x, z = rnd.uniform(-5.2, 8.4), rnd.uniform(.6, 6.8)
        r = math.hypot(x, z - DC.z)
        if r < ARCH1 + .55 or (abs(x) < 3.5 and z < TZ + 2.5):
            continue
        put('ivy', x, -.16, z, rnd.uniform(.7, 1.5), yaw=0.0)
    for x, z in ((-3.62, 3.4), (-3.5, 4.6), (3.85, 3.6), (3.75, 5.0), (3.0, 6.55), (-2.9, 6.15)):
        put('ivy', x, -.86, z, rnd.uniform(.5, .8), yaw=0.0)
    # by the hundred: the forest floor, thicker away from the path
    n = 0
    while n < 620:
        x, y = rnd.uniform(-21, 21), rnd.uniform(-31, 7)
        dp = abs(x - float(path_x(y)))
        if (y > FOOT_Y - .3 and abs(x) < 4.9) or dp < 1.35 or (y > -1 and -11 < x < 9.5) or math.hypot((x - POOL.x) / 1.1, (y - POOL.y) / 1.3) < 2.6:
            continue
        if abs(y + 9.6) < 1.5 and x > -8 and rnd.random() < .8:
            continue
        n += 1
        k = rnd.random()
        near = dp < 3.4
        kind = ('fern' if k < .45 else 'strap' if k < .7 else 'fern') if near else ('shrub' if dp < 5.5 and k >= .86 else 'fern' if k < .34 else 'big' if k < .56 else 'shrub' if k < .76 else 'strap' if k < .86 else 'ban')
        put(kind, x, y, None, rnd.uniform(.45, .8) if near else rnd.uniform(.8, 1.5))
    # trees
    tb = MB('GateTrunks')
    tr = [(-11.5, -7.5, .5), (-13.5, -2.0, .7), (-10.5, -13.5, .55), (-6.8, -17.5, .45), (-15, -11, .6), (10.2, -8.5, .6), (8.0, -13.5, .5), (13.5, -4.0, .75), (14.5, -12, .6), (6.2, -20, .5), (-9, -23, .6), (11, -20, .7), (-3.5, -26, .5), (4.0, -28, .6),
          (-17, 3, .8), (16.5, 3, .8), (-13, 7, .7), (12.5, 7, .7), (-4.5, 9.5, .8), (6.5, 9.5, .9), (-18, -18, .8), (18, -18, .8), (0.5, -32, .8), (-12, -30, .8), (13, -29, .8)]
    for x, y, r in tr:
        z = float(height(x, y))
        ln = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)
        stalk(tb, M['bark'], [V(x, y, z - .5), V(x, y, z + 3) + ln * .1, V(x, y, z + 8) + ln * .6, V(x, y, z + 16) + ln * 1.6], r, r * .55, 16, 5)
        for k in range(5):
            o = polar(k * 1.257 + rnd.uniform(-.3, .3))
            stalk(tb, M['bark'], [V(x, y, z + 1.5 * r / .5) + o * r * .5, V(x, y, z + .5) + o * r * 1.4, V(x, y, z - .25) + o * r * 3.2], r * .45, r * .12, 8, 4)
        for k in range(rnd.randint(5, 8)):
            o = polar(rnd.uniform(0, 6.28), rnd.uniform(.6, 3.4))
            put('canopy', x + o.x, y + o.y, z + rnd.uniform(7, 12), rnd.uniform(1.4, 2.5))
    tb.build(coll)
    for i in range(70):                                                                     # the roof, left open where the light comes in
        x, y = rnd.uniform(-19, 19), rnd.uniform(-30, 11)
        z = rnd.uniform(9, 13.5)
        g = V(x, y, z) - V(0, -4, 2.5)                                                      # is it between the sun and the front?
        off = (g - (-SUN) * g.dot(-SUN)).length
        if g.dot(-SUN) > 0 and off < 7.5 and rnd.random() < .90:
            continue
        put('canopy', x, y, z, rnd.uniform(1.8, 3.0))
    for x, y, z, s in ((-3.4, -14.2, 6.4, 1.3), (3.9, -14.0, 6.8, 1.2), (-6.5, -12.5, 6.2, 1.4), (7.0, -11.5, 6.6, 1.3)):        # boughs that hang into the top of the wide view
        put('canopy', x, y, z, s)
    # lianas
    lb = MB('GateLianas')
    for p in ([(-6.5, -7.5, 9), (-5.9, -7.3, 5.4), (-5.2, -7.2, 4.5), (-4.5, -7.1, 5.6), (-4.2, -7.0, 9)], [(-4.4, -7.0, 9), (-3.9, -6.9, 6.0), (-3.4, -6.8, 5.1), (-2.8, -6.7, 6.2), (-2.6, -6.6, 9)],
              [(5.4, -5.0, 9.2), (5.5, -5.1, 6.5), (5.35, -5.0, 4.2)], [(6.6, -4.4, 9.2), (6.5, -4.5, 6.0), (6.7, -4.4, 3.3)], [(-9.5, -5.5, 9), (-9.3, -5.4, 6), (-9.5, -5.6, 3.4)], [(4.2, -8.4, 9), (4.9, -8.2, 6.4), (6.0, -8.0, 5.6), (7.3, -7.8, 7.0), (7.8, -7.7, 9)],
              [(-7.5, -12, 10), (-6.2, -12, 6.3), (-4.6, -12.2, 5.7), (-3.0, -12.4, 6.9), (-2.2, -12.4, 10)], [(2.6, -13, 10), (2.8, -13, 7.5), (2.7, -13.1, 5.2)], [(5.0, -.5, 6.3), (5.1, -.55, 5.0), (5.0, -.5, 3.7)], [(-4.6, -.4, 5.9), (-4.7, -.45, 4.6), (-4.6, -.4, 3.4)]):
        strand(lb, rnd, M, p, rnd.uniform(.018, .034), 7)
    lb.build(coll)
    return out


def paving(coll, M, rnd):
    """What is left of the road to the stair: worn slabs, and the wide flat ones over the stream."""
    mb = ak.MeshBuilder('GateRoad')
    y = FOOT_Y - .45
    while y > -31:
        d = rnd.uniform(.55, .9)
        c = float(path_x(y))
        x = -1.15
        while x < 1.15:
            w = min(rnd.uniform(.6, 1.2), 1.2 - x)
            over = abs(y + 9.6 + .10 * c) < 1.5
            if w > .22 and (over or rnd.random() > .10 + .012 * (FOOT_Y - y)):
                px = c + x + w / 2
                rot = Matrix.Rotation(rnd.uniform(-.05, .05), 3, 'Z') @ Matrix.Rotation(rnd.uniform(-.025, .025), 3, 'X') @ Matrix.Rotation(rnd.uniform(-.025, .025), 3, 'Y')
                mb.add(sw.chamfer_box(V(px, y - d / 2, (.0 if over else float(height(px, y - d / 2))) - .055 + rnd.uniform(-.012, .012)), (w - .05, d - .05, .24 if over else .2), ch=.035, rot=rot), rnd.choice([M['st0'], M['st1'], M['st2']]))
            x += w
        y -= d
    return mb.build(coll)


def motes(coll, rnd, n=260):
    """Dust and pollen turning in the light."""
    m, s = mat_emit('GateMote', '#ffe2a0', 2.2)
    base = np.array([(rnd.uniform(-9, 7), rnd.uniform(-13, -.6), rnd.uniform(.3, 7.5)) for _ in range(n)])
    ph = np.array([rnd.uniform(0, 6.28) for _ in range(n)])
    sz = np.array([rnd.uniform(.004, .011) for _ in range(n)])
    f = []
    for i in range(n):
        k = 4 * i
        f += [(k, k + 1, k + 2), (k, k + 2, k + 3), (k, k + 3, k + 1), (k + 1, k + 3, k + 2)]
    me = bpy.data.meshes.new('GateMotes')
    me.from_pydata([(0, 0, 0)] * (4 * n), [], f)
    me.materials.append(m)
    ob = bpy.data.objects.new('GateMotes', me)
    ob.visible_shadow = False
    coll.objects.link(ob)
    tet = np.array([(0, 0, 1), (.94, 0, -.33), (-.47, .82, -.33), (-.47, -.82, -.33)])

    def move(t):
        p = base + np.stack([.35 * np.sin(t * .23 + ph), .3 * np.cos(t * .19 + ph * 2), .28 * np.sin(t * .31 + ph * 3)], 1)
        me.vertices.foreach_set('co', (p[:, None] + tet[None] * (sz * np.clip((np.linalg.norm(p - np.array(bpy.context.scene.camera.matrix_world.translation), axis=1) - 1.6) / 2.5, 0, 1))[:, None, None]).astype(np.float32).ravel())
        me.update()
    return move


# ------------------------------------------------------------------ light and air
def backdrop(coll):
    """The far jungle: a shell of green dusk, golden where the sun stands."""
    q = N_('GateFar')
    d = q.n('VectorMath', operation='NORMALIZE')
    q.link(q.pos(), d.inputs[0])
    dt = q.n('VectorMath', operation='DOT_PRODUCT')
    q.link(d.outputs[0], dt.inputs[0])
    dt.inputs[1].default_value = V(-.72, .52, .42).normalized()
    s = q.n('SeparateXYZ')
    q.link(d.outputs[0], s.inputs[0])
    col = q.mix(q.ramp(s.outputs[2], -.05, .55), '#0c1a12', '#2b4a34')
    leafy = q.noise(d.outputs[0], 16, 7, .72)
    col = q.mix(q.ramp(leafy, .42, .62, 0, .75), col, '#0a140d')
    g = q.math('POWER', q.math('MAXIMUM', dt.outputs['Value'], 0.0), 5.0)
    col = q.mix(q.math('MULTIPLY', g, q.ramp(leafy, .66, .38, .35, 1)), col, '#ffd98a')
    e = q.n('Emission')
    q.link(col, e.inputs[0])
    e.inputs[1].default_value = 1.1
    m = q.out(e.outputs[0])
    ob = OV.part_obj('GateFar', coll, ak.uv_sphere(V(0, -8, 0), 46.0, segs=48, rings=28), m)
    ob.visible_shadow = False
    ob.visible_diffuse = ob.visible_volume_scatter = False
    return e.inputs[1]


def light(coll):
    S = {}
    l = bpy.data.lights.new('GateSun', 'SUN')
    l.energy, l.angle, l.color, l.volume_factor = 11.0, math.radians(1.2), ak.lin('#ffcf86')[:3], 1.0
    S['sun'] = bpy.data.objects.new('GateSun', l)
    S['sun'].rotation_euler = SUN.to_track_quat('-Z', 'Y').to_euler()
    coll.objects.link(S['sun'])
    S['fills'] = []
    for nm, loc, e, col, r in (('SkyFill', (-2, -9, 9), 760, '#c3d2bf', 4.0), ('BackFill', (3, -20, 8), 1000, '#bccbb0', 5.0), ('LeftGlow', (-10, 3.5, 7.5), 700, '#ffd48a', 2.5), ('RightFill', (9, -6, 5), 380, '#8fb7b0', 3.0)):
        l = bpy.data.lights.new(nm, 'POINT')
        l.energy, l.color, l.shadow_soft_size, l.use_shadow, l.volume_factor = e, ak.lin(col)[:3], r, False, 0.0
        o = bpy.data.objects.new(nm, l)
        o.location = loc
        coll.objects.link(o)
        S['fills'].append((l, e))
    q = N_('GateAir')
    pv = q.n('VolumePrincipled')
    pv.inputs['Density'].default_value, pv.inputs['Anisotropy'].default_value = .013, .55
    pv.inputs['Color'].default_value = (.98, .90, .70, 1)
    o_ = q.n('OutputMaterial')
    q.link(pv.outputs[0], o_.inputs['Volume'])
    me = bpy.data.meshes.new('GateAir')
    x, y0, y1, z0, z1 = 24, -33, 10, -1.5, 15
    me.from_pydata([(-x, y0, z0), (x, y0, z0), (x, y1, z0), (-x, y1, z0), (-x, y0, z1), (x, y0, z1), (x, y1, z1), (-x, y1, z1)], [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.materials.append(q.m)
    ob = bpy.data.objects.new('GateAir', me)
    coll.objects.link(ob)
    S['air'] = pv.inputs['Density']
    return S


def world():
    sc = bpy.context.scene
    w = bpy.data.worlds.new('GateWorld')
    w.use_nodes = True
    bg = w.node_tree.nodes.get('Background')
    bg.inputs[0].default_value = ak.lin('#86a08c')
    bg.inputs[1].default_value = .55
    sc.world = w
    return bg.inputs[1]


def eevee(sc):
    e = sc.eevee
    for k, v in (('volumetric_start', .5), ('volumetric_end', 55.0), ('volumetric_tile_size', '8'), ('volumetric_samples', 64), ('use_volumetric_shadows', True), ('volumetric_shadow_samples', 16), ('use_raytracing', False), ('use_shadows', True)):
        try:
            setattr(e, k, v)
        except Exception as x:
            print('eevee', k, x)


def build(coll, origin=(0, 0, 0)):
    rnd = random.Random(11)
    M = dict(st0=mat_stone('GateStone0', '#5f5440', '#978660', .42), st1=mat_stone('GateStone1', '#6d5f45', '#a8956a', .48), st2=mat_stone('GateStone2', '#574e3e', '#877a5c', .55), hand=mat_stone('GateHand', '#7a6b4c', '#b9a779', .30),
             rock=mat_stone('GateRock', '#3c3a31', '#6b6654', .72, wet=.5), dark=OV.mat_plain('GateDark', '#12100b', .95), ground=mat_ground(), bark=mat_bark('GateBark'), fig=mat_bark('GateFig', '#4a3823', '#93764c', .16),
             stem=OV.mat_plain('GateStem', '#3f5a22', .7), liana=mat_bark('GateLiana', '#33291a', '#5f5030', .4), iron=OV.mat_plain('GateIron', '#1c1813', .5),
             fern=[mat_leaf('LFern0', '#28561b', '#5d9130', ribs=0), mat_leaf('LFern1', '#1f4a1b', '#477d2a', ribs=0)], big=[mat_leaf('LBig0', '#1d4d20', '#3f7f30', ribs=9), mat_leaf('LBig1', '#174321', '#2f6b34', ribs=9)],
             paddle=[mat_leaf('LPad0', '#2b5d1e', '#5f9432', ribs=26), mat_leaf('LPad1', '#214f20', '#4a8230', ribs=26)], small=[mat_leaf('LSm0', '#1e4a18', '#417427', ribs=6), mat_leaf('LSm1', '#28571b', '#568a2c', ribs=6), mat_leaf('LSm2', '#183f1a', '#336526', ribs=6)],
             petal_w=mat_leaf('LPetW', '#e9dcea', '#fbf6fb', '#d9a3cf', 0, .5, .3), petal_r=mat_leaf('LPetR', '#a3123f', '#d62a63', '#ff9fc0', 0, .5, .3), eye=OV.mat_plain('GateEye', '#e8b32a', .5),
             bronze=mat_bronze('GateBronze'), bronze_lt=mat_bronze('GateBronzeLt', '#7a4c22', '#c98d48'))
    M['water'], wt = mat_water()
    S = dict(M=M, water_t=wt, O=Vector(origin))
    S['ground'] = ground(coll, M)
    S['glow'] = masonry(coll, M, rnd)
    door(coll, M)
    fig(coll, M, rnd)
    S['lanterns'] = [lantern(coll, M, (sd * 2.05, -.62, TZ + 2.02), f'Lantern{sd}') for sd in (-1, 1)]
    S.update(water(coll, M, rnd))
    paving(coll, M, rnd)
    S['plants'] = planting(coll, M, rnd)
    S['motes'] = motes(coll, rnd)
    S['far'] = backdrop(coll)
    S.update(light(coll))
    S['world'] = world()
    eevee(bpy.context.scene)
    return S


def set_glow(S, bone=0.0, muscle=0.0, nerve=0.0, band=0.0):
    for k, v in (('bone', bone), ('muscle', muscle), ('nerve', nerve), ('band', band)):
        sock, li, _ = S['glow'][k]
        sock.default_value = v * (7.0 if li else 1.6)
        if li:
            li.energy = 26.0 * v


def animate(S, t, low=0.0):
    """Water, motes, lanterns. low 0..1: the lanterns burn down."""
    S['water_t'].default_value = t
    S['fall_t'].default_value = t
    S['motes'](t)
    for i, l in enumerate(S['lanterns']):
        f = 1 + .10 * math.sin(t * 9.1 + i * 2) + .07 * math.sin(t * 15.7 + i * 5)
        k = f * (1 - .86 * low)
        l['li'].energy, l['s'].default_value = 26.0 * k, 9.0 * (.25 + .75 * k)
    cam = bpy.context.scene.camera
    if cam:
        for o, p, ph in S['mist']:
            o.location = p + V(.15 * math.sin(t * .5 + ph), 0, .10 * math.sin(t * .7 + ph * 2))
            d = cam.matrix_world.translation - o.location
            o.rotation_euler = (0, 0, math.atan2(d.x, -d.y))


if __name__ == '__main__':
    av = sys.argv[sys.argv.index('--') + 1:]
    ak.reset()
    ak.setup_render(960, 540, samples=24)
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = .35
    S = build(ak.collection('Gate'))
    cam = ak.camera('Cam', (0, 0, 0), (0, 0, 0), lens=28)
    cam.data.clip_end = 300
    sc.camera = cam
    shots = dict(front=((-1.3, -13.5, 2.3), (.1, 0, 3.0), 27), door=((-.9, -4.6, 3.1), (.1, 0, 3.7), 24), side=((3.6, -6.4, 2.0), (-1.6, .2, 3.0), 26), back=((.6, -.9, 3.2), (-.6, -12, 1.4), 26), falls=((-3.2, -7.2, 1.8), (-7.2, 1, 2.6), 28), hand=((-1.0, -3.4, 2.9), (-2.6, -.5, 3.2), 28), high=((-3, -21, 8.5), (0, 0, 2.6), 28))
    for nm in (av[1].split(',') if len(av) > 1 else shots):
        loc, to, lens = shots[nm]
        cam.location = loc
        cam.data.lens = lens
        cam.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        set_glow(S, *((1, 1, 1, .6) if nm == 'side' else (0, 0, 0, 0)))
        animate(S, 3.0)
        sc.render.filepath = os.path.join(os.path.abspath(os.path.join(HERE, '..', av[0])), f'vg_{nm}.png')
        bpy.ops.render.render(write_still=True)
        print('SHOT', nm, flush=True)
