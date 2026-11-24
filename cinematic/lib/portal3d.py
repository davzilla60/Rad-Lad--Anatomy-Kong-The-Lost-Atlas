"""Dr Dissection's portal as a gateway, not a decal.

  Tunnel   a funnel that recedes behind the ring, its walls swirling inward and
           warping, with a light far down at the end: it has real depth, so the
           centre shifts against the ring as the camera moves.
  Lens     a thin sheet across the mouth with fine shimmering streaks.
  Rim      a hot ring at the lip.
  Particles, all moved by time alone (any frame renders on its own):
           sparks spiralling in, drifting motes, smoky wisps, streaks of purple
           energy, and black fragments being pulled into the centre.

Everything lives in the portal root's space (local -Y faces out of it), so the
timeline's open/close scaling carries it.
"""
import math
import bpy
import numpy as np
from mathutils import Vector
import akcore as ak

RX, RZ = 0.75, 1.15          # the ring, as extras.portal()
DEPTH = 1.1                  # how far the tunnel runs back
NA, NJ = 72, 22              # tunnel segments round and deep


# ------------------------------------------------------------------ node helpers
class NB:
    def __init__(self, m):
        ak._use_nodes(m)
        self.nt = m.node_tree
        self.nt.nodes.clear()
        self.N, self.L = self.nt.nodes, self.nt.links

    def link(self, a, sock):
        if isinstance(a, (int, float)):
            sock.default_value = a
        elif isinstance(a, str):
            sock.default_value = ak.lin(a)
        else:
            self.L.new(a, sock)

    def math(self, op, a, b=None, c=None):
        n = self.N.new('ShaderNodeMath')
        n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is not None:
                self.link(v, n.inputs[i])
        return n.outputs[0]

    def combine(self, x, y, z):
        n = self.N.new('ShaderNodeCombineXYZ')
        for i, v in enumerate((x, y, z)):
            self.link(v, n.inputs[i])
        return n.outputs[0]

    def noise(self, vec, scale, detail=4.0, rough=.55, distort=0.0):
        n = self.N.new('ShaderNodeTexNoise')
        self.L.new(vec, n.inputs['Vector'])
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail
        n.inputs['Roughness'].default_value = rough
        n.inputs['Distortion'].default_value = distort
        return n.outputs['Fac']

    def ramp(self, fac, stops):
        n = self.N.new('ShaderNodeValToRGB')
        self.L.new(fac, n.inputs['Fac'])
        els = n.color_ramp.elements
        while len(els) < len(stops):
            els.new(0.5)
        for e, (p, c) in zip(els, stops):
            e.position, e.color = p, ak.lin(c) if isinstance(c, str) else (c, c, c, 1.0)
        return n.outputs['Color']

    def mixrgb(self, op, a, b, fac=1.0):
        n = self.N.new('ShaderNodeMix')
        n.data_type, n.blend_type = 'RGBA', op
        self.link(fac, n.inputs[0])
        for sock, v in ((n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(v, str):
                sock.default_value = ak.lin(v)
            elif isinstance(v, (int, float)):
                sock.default_value = (v, v, v, 1.0)
            else:
                self.L.new(v, sock)
        return n.outputs[2]

    def time(self):
        n = self.N.new('ShaderNodeValue')
        n.name = 'T'
        return n.outputs[0]

    def out(self, surface):
        o = self.N.new('ShaderNodeOutputMaterial')
        self.L.new(surface, o.inputs['Surface'])

    def emission(self, col, strength):
        e = self.N.new('ShaderNodeEmission')
        self.link(col, e.inputs['Color'])
        self.link(strength, e.inputs['Strength'])
        return e.outputs[0]

    def see_through(self, alpha, surface):
        tr = self.N.new('ShaderNodeBsdfTransparent')
        mx = self.N.new('ShaderNodeMixShader')
        self.link(alpha, mx.inputs[0])
        self.L.new(tr.outputs[0], mx.inputs[1])
        self.L.new(surface, mx.inputs[2])
        return mx.outputs[0]


def blended(m):
    for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
        if hasattr(m, attr):
            try:
                setattr(m, attr, val)
            except Exception:
                pass


# ------------------------------------------------------------------ materials
def tunnel_mat():
    """A tunnel painted on the mouth, seen in perspective: the walls swirl inward and flow
    away down it, and the far end slides against the rim as the view angle changes."""
    m = bpy.data.materials.new('PortalTunnel')
    b = NB(m)
    T = b.time()
    tc = b.N.new('ShaderNodeTexCoord')
    sep = b.N.new('ShaderNodeSeparateXYZ')
    b.L.new(tc.outputs['Object'], sep.inputs[0])
    x0 = b.math('DIVIDE', sep.outputs[0], RX)
    z0 = b.math('DIVIDE', sep.outputs[2], RZ)
    r0 = b.math('SQRT', b.math('ADD', b.math('MULTIPLY', x0, x0), b.math('MULTIPLY', z0, z0)))
    # parallax: the deeper a point lies, the further the view direction shifts it
    geo = b.N.new('ShaderNodeNewGeometry')
    vt = b.N.new('ShaderNodeVectorTransform')
    vt.vector_type, vt.convert_from, vt.convert_to = 'VECTOR', 'WORLD', 'OBJECT'
    b.L.new(geo.outputs['Incoming'], vt.inputs[0])
    isep = b.N.new('ShaderNodeSeparateXYZ')
    b.L.new(vt.outputs[0], isep.inputs[0])
    iy = b.math('MAXIMUM', b.math('ABSOLUTE', isep.outputs[1]), .35)
    deep = b.math('MULTIPLY', b.math('POWER', b.math('MAXIMUM', b.math('SUBTRACT', 1.0, r0), 0.0), 1.4), .55)
    x = b.math('SUBTRACT', x0, b.math('MULTIPLY', b.math('DIVIDE', b.math('DIVIDE', isep.outputs[0], RX), iy), deep))
    z = b.math('SUBTRACT', z0, b.math('MULTIPLY', b.math('DIVIDE', b.math('DIVIDE', isep.outputs[2], RZ), iy), deep))
    r = b.math('MAXIMUM', b.math('SQRT', b.math('ADD', b.math('MULTIPLY', x, x), b.math('MULTIPLY', z, z))), .02)
    v = b.math('SUBTRACT', 1.0, b.math('MINIMUM', r, 1.0))           # 0 at the lip, 1 far down
    ang = b.math('ARCTAN2', z, x)
    dist = b.math('DIVIDE', .5, b.math('ADD', r, .06))               # distance down the tunnel
    ang = b.math('ADD', ang, b.math('MULTIPLY', dist, 1.6))          # a spiral that tightens
    ang = b.math('ADD', ang, b.math('MULTIPLY', T, 1.7))             # turning
    rad = 1.0
    flow = b.math('SUBTRACT', b.math('MULTIPLY', dist, 1.4), b.math('MULTIPLY', T, 1.3))   # drawn inward
    vec = b.combine(b.math('MULTIPLY', b.math('COSINE', ang), rad), b.math('MULTIPLY', b.math('SINE', ang), rad), flow)
    big = b.noise(vec, 1.9, 6.0, .58, distort=.9)                                        # warping bands
    sh = b.combine(b.math('MULTIPLY', b.math('COSINE', ang), 3.0), b.math('MULTIPLY', b.math('SINE', ang), 3.0),
                   b.math('SUBTRACT', b.math('MULTIPLY', dist, 2.6), b.math('MULTIPLY', T, 2.6)))
    fine = b.noise(sh, 3.2, 3.0, .5)                                                      # shimmer
    n = b.math('ADD', big, b.math('MULTIPLY', b.math('SUBTRACT', fine, .5), .45))
    col = b.ramp(n, [(.34, '#05010c'), (.46, '#250a48'), (.57, '#6a24b8'), (.66, '#b85cf0'), (.73, '#ff9cec'), (.8, '#fff2ff')])
    # bright at the lip, deep and dim in the throat, a light far down at the end
    lip = b.math('POWER', b.math('SUBTRACT', 1.0, v), 2.2)
    shade = b.math('ADD', .22, b.math('MULTIPLY', lip, 1.2))
    col = b.mixrgb('MULTIPLY', col, shade)
    end = b.math('POWER', b.math('MAXIMUM', b.math('SUBTRACT', v, .72), 0.0), 2.0)
    col = b.mixrgb('ADD', col, '#d8a8ff', b.math('MULTIPLY', end, 22.0))
    b.out(b.emission(col, 1.7))
    return m


def lens_mat():
    """A thin sheet over the mouth: fine bright streaks turning against the tunnel."""
    m = bpy.data.materials.new('PortalLens')
    blended(m)
    m.use_backface_culling = False
    b = NB(m)
    T = b.time()
    oc = b.N.new('ShaderNodeTexCoord').outputs['Object']
    sep = b.N.new('ShaderNodeSeparateXYZ')
    b.L.new(oc, sep.inputs[0])
    x = b.math('DIVIDE', sep.outputs[0], RX)
    z = b.math('DIVIDE', sep.outputs[2], RZ)
    r = b.math('SQRT', b.math('ADD', b.math('MULTIPLY', x, x), b.math('MULTIPLY', z, z)))
    a = b.math('ARCTAN2', z, x)
    a2 = b.math('ADD', a, b.math('ADD', b.math('MULTIPLY', T, -2.1), b.math('MULTIPLY', b.math('LOGARITHM', b.math('MAXIMUM', r, .05), 2.718), 3.0)))
    vec = b.combine(b.math('MULTIPLY', b.math('COSINE', a2), 2.0), b.math('MULTIPLY', b.math('SINE', a2), 2.0), b.math('MULTIPLY', T, .6))
    n = b.noise(vec, 2.4, 5.0, .6, distort=.4)
    streak = b.math('POWER', b.math('MAXIMUM', b.math('SUBTRACT', n, .58), 0.0), 1.0)
    streak = b.math('MULTIPLY', streak, 5.0)
    edge = b.math('MULTIPLY', b.math('SUBTRACT', 1.0, b.math('POWER', b.math('MINIMUM', r, 1.0), 6.0)),
                  b.math('MINIMUM', b.math('MULTIPLY', r, 2.5), 1.0))
    alpha = b.math('MINIMUM', b.math('MULTIPLY', streak, edge), .5)
    b.out(b.see_through(alpha, b.emission('#c49aff', 2.0)))
    return m


def rim_mat():
    m = bpy.data.materials.new('PortalLip')
    b = NB(m)
    T = b.time()
    oc = b.N.new('ShaderNodeTexCoord').outputs['Object']
    sep = b.N.new('ShaderNodeSeparateXYZ')
    b.L.new(oc, sep.inputs[0])
    a = b.math('ARCTAN2', sep.outputs[2], sep.outputs[0])
    vec = b.combine(b.math('COSINE', b.math('ADD', a, T)), b.math('SINE', b.math('ADD', a, T)), b.math('MULTIPLY', T, 1.3))
    n = b.noise(vec, 3.0, 2.0)
    col = b.ramp(n, [(.35, '#6a22d0'), (.6, '#c060ff'), (.78, '#ffb8f4')])
    b.out(b.emission(col, 2.4))
    return m


def halo_mat():
    """Violet light spilling past the rim, fading out into the room."""
    m = bpy.data.materials.new('PortalHalo')
    blended(m)
    m.use_backface_culling = False
    b = NB(m)
    T = b.time()
    oc = b.N.new('ShaderNodeTexCoord').outputs['Object']
    sep = b.N.new('ShaderNodeSeparateXYZ')
    b.L.new(oc, sep.inputs[0])
    x = b.math('DIVIDE', sep.outputs[0], RX)
    z = b.math('DIVIDE', sep.outputs[2], RZ)
    r = b.math('SQRT', b.math('ADD', b.math('MULTIPLY', x, x), b.math('MULTIPLY', z, z)))
    out = b.math('MAXIMUM', b.math('SUBTRACT', r, .95), 0.0)
    fall = b.math('EXPONENT', b.math('MULTIPLY', out, -5.0))
    pulse = b.math('ADD', .85, b.math('MULTIPLY', b.math('SINE', b.math('MULTIPLY', T, 5.3)), .15))
    alpha = b.math('MULTIPLY', b.math('MULTIPLY', fall, .45), pulse)
    b.out(b.see_through(b.math('MULTIPLY', alpha, b.math('LESS_THAN', .97, r)), b.emission('#9a50ff', 1.6)))
    return m


def glow_mat(name, col, strength):
    m = bpy.data.materials.new(name)
    b = NB(m)
    b.out(b.emission(col, strength))
    return m


def shard_mat():
    m = bpy.data.materials.new('PortalShard')
    b = NB(m)
    p = b.N.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = ak.lin('#07040c')
    p.inputs['Roughness'].default_value = .35
    p.inputs['Emission Color'].default_value = ak.lin('#7a30d0')
    p.inputs['Emission Strength'].default_value = .12
    b.out(p.outputs[0])
    return m


def wisp_mat():
    """Smoke: soft violet-grey, thin at both ends and broken up along its length."""
    m = bpy.data.materials.new('PortalWisp')
    blended(m)
    m.use_backface_culling = False
    b = NB(m)
    T = b.time()
    uv = b.N.new('ShaderNodeTexCoord').outputs['UV']
    sep = b.N.new('ShaderNodeSeparateXYZ')
    b.L.new(uv, sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    along = b.math('SINE', b.math('MULTIPLY', u, math.pi))
    across = b.math('SUBTRACT', 1.0, b.math('POWER', b.math('ABSOLUTE', b.math('SUBTRACT', b.math('MULTIPLY', v, 2.0), 1.0)), 2.0))
    n = b.noise(b.combine(b.math('MULTIPLY', u, 4.0), b.math('MULTIPLY', v, 1.5), b.math('MULTIPLY', T, .7)), 2.0, 4.0)
    alpha = b.math('MULTIPLY', b.math('MULTIPLY', along, across), b.math('MULTIPLY', b.math('MAXIMUM', b.math('SUBTRACT', n, .25), 0.0), 1.8))
    b.out(b.see_through(b.math('MINIMUM', alpha, .75), b.emission(b.ramp(n, [(.3, '#3a2060'), (.7, '#b48ce8')]), 1.1)))
    return m


# ------------------------------------------------------------------ particle meshes
OCTA_V = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], np.float32)
OCTA_F = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
TET_V = np.array([(1, .2, -.4), (-.7, .9, -.3), (-.4, -1, -.5), (.1, .1, 1.1)], np.float32)
TET_F = [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)]


def _mesh(name, coll, root, verts, faces, mat, uvs=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs is not None:
        uv = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices:
                uv.data[li].uv = uvs[me.loops[li].vertex_index]
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.parent = root
    ob.visible_shadow = False
    return ob


def _clones(name, coll, root, shape_v, shape_f, k, mat):
    nv = len(shape_v)
    faces = [tuple(i + c * nv for i in f) for c in range(k) for f in shape_f]
    return _mesh(name, coll, root, np.zeros((k * nv, 3)), faces, mat)


def _ribbons(name, coll, root, k, segs, mat):
    verts, faces, uvs = [], [], []
    for c in range(k):
        b = c * (segs + 1) * 2
        for s in range(segs + 1):
            verts += [(0, 0, 0), (0, 0, 0)]
            uvs += [(s / segs, 0.0), (s / segs, 1.0)]
        faces += [(b + 2 * s, b + 2 * s + 2, b + 2 * s + 3, b + 2 * s + 1) for s in range(segs)]
    return _mesh(name, coll, root, verts, faces, mat, uvs)


def ellipse(r, a, y):
    return np.stack([r * RX * np.cos(a), y, r * RZ * np.sin(a)], -1)


class Portal:
    def __init__(self, pr, coll):
        self.pr, root = pr, pr['root']
        rng = np.random.default_rng(23)
        self.mats = []
        # the tunnel: painted on the mouth (real depth would run back through the altar)
        tv = [(0, 0, 0)] + [(RX * math.cos(a), 0, RZ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, NA, endpoint=False)]
        tm = tunnel_mat()
        self.tunnel = _mesh('PortalTunnel', coll, root, tv, [(0, 1 + k, 1 + (k + 1) % NA) for k in range(NA)], tm)
        # the lens across the mouth
        lv = [(0, -.012, 0)] + [(RX * math.cos(a), -.012, RZ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)]
        lm = lens_mat()
        self.lens = _mesh('PortalLens', coll, root, lv, [(0, 1 + k, 1 + (k + 1) % 64) for k in range(64)], lm)
        # the hot lip
        ring = [Vector((math.cos(a) * RX, -.004, math.sin(a) * RZ)) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)]
        rm = rim_mat()
        lip = ak.loop_tube(ring, .045, ring=8)
        self.lip = _mesh('PortalLip', coll, root, lip['verts'], lip['faces'], rm)
        # particles
        self.spark = dict(n=80, T=rng.uniform(.9, 1.7, 80), ph=rng.random(80), a0=rng.uniform(0, 2 * math.pi, 80),
                          dir=rng.choice([-1, 1], 80, p=[.25, .75]), r0=rng.uniform(1.25, 1.75, 80), sz=rng.uniform(.008, .016, 80))
        self.mote = dict(n=110, T=rng.uniform(4.0, 7.5, 110), ph=rng.random(110), a0=rng.uniform(0, 2 * math.pi, 110),
                         r0=rng.uniform(1.4, 2.5, 110), y0=rng.uniform(-1.1, -.1, 110), sz=rng.uniform(.009, .02, 110),
                         w=rng.uniform(.6, 1.6, 110))
        self.shard = dict(n=46, T=rng.uniform(2.0, 3.4, 46), ph=rng.random(46), a0=rng.uniform(0, 2 * math.pi, 46),
                          r0=rng.uniform(1.4, 2.3, 46), y0=rng.uniform(-.9, -.2, 46), sz=rng.uniform(.018, .045, 46),
                          axis=rng.normal(size=(46, 3)), w=rng.uniform(3, 9, 46))
        self.shard['axis'] /= np.linalg.norm(self.shard['axis'], axis=1, keepdims=True)
        self.streak = dict(n=30, T=rng.uniform(.8, 1.4, 30), ph=rng.random(30), a0=rng.uniform(0, 2 * math.pi, 30),
                           dir=rng.choice([-1, 1], 30, p=[.2, .8]), r0=rng.uniform(1.15, 1.5, 30), segs=12, w=rng.uniform(.01, .022, 30))
        self.wisp = dict(n=16, T=rng.uniform(3.0, 5.0, 16), ph=rng.random(16), a0=rng.uniform(0, 2 * math.pi, 16),
                         r0=rng.uniform(1.3, 1.8, 16), segs=16, w=rng.uniform(.12, .22, 16), y=rng.uniform(-.25, -.05, 16))
        sm, mm, km, stm, wm = (glow_mat('PortalSpark', '#ffd6fb', 9.0), glow_mat('PortalMote', '#b57cff', 5.0),
                               shard_mat(), glow_mat('PortalStreak', '#a050ff', 7.0), wisp_mat())
        self.o_spark = _clones('PortalSparks', coll, root, OCTA_V, OCTA_F, self.spark['n'], sm)
        self.o_mote = _clones('PortalMotes', coll, root, OCTA_V, OCTA_F, self.mote['n'], mm)
        self.o_shard = _clones('PortalShards', coll, root, TET_V, TET_F, self.shard['n'], km)
        self.o_streak = _ribbons('PortalStreaks', coll, root, self.streak['n'], self.streak['segs'], stm)
        self.o_wisp = _ribbons('PortalWisps', coll, root, self.wisp['n'], self.wisp['segs'], wm)
        # arcs of energy racing round the rim, in and out of it
        self.arc = dict(n=10, T=rng.uniform(.7, 1.3, 10), ph=rng.random(10), a0=rng.uniform(0, 2 * math.pi, 10),
                        dir=np.array([1, -1] * 5), r0=rng.uniform(1.03, 1.16, 10), segs=24, w=rng.uniform(.012, .022, 10),
                        y=-.03 - .012 * np.arange(10))
        self.o_arc = _ribbons('PortalArcs', coll, root, self.arc['n'], self.arc['segs'], glow_mat('PortalArc', '#e2b4ff', 6.0))
        hm = halo_mat()
        hv = [(1.9 * RX * math.cos(a), .02, 1.9 * RZ * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)]
        self.halo = _mesh('PortalHalo', coll, root, [(0, .02, 0)] + hv, [(0, 1 + k, 1 + (k + 1) % 64) for k in range(64)], hm)
        self.timed = [tm, lm, rm, wm, hm]
        self.obs = [self.halo, self.tunnel, self.lens, self.lip, self.o_spark, self.o_mote, self.o_shard, self.o_streak, self.o_wisp, self.o_arc]

    # ------------------------------------------------ per frame
    def update(self, t):
        on = self.pr['root'].scale.x > .02
        self.pr['core'].hide_render = True                 # the old flat disc
        for r in self.pr['rings']:                         # and its painted-looking arcs
            r.hide_render = True
        for o in self.obs:
            o.hide_render = not on
        if not on:
            return
        for m in self.timed:
            m.node_tree.nodes['T'].outputs[0].default_value = t
        self._sparks(t)
        self._motes(t)
        self._shards(t)
        self._streaks(t)
        self._wisps(t)
        self._arcs(t)

    def _arcs(self, t):
        p = self.arc
        segs = p['segs']
        s = np.arange(segs + 1)[None, :] / segs
        head = self._life(p, t)[:, None]
        a = p['a0'][:, None] + p['dir'][:, None] * (head * 2 * math.pi * 1.5 - s * (1.2 + 1.0 * np.sin(np.pi * head)))
        r = p['r0'][:, None] + .03 * np.sin(a * 3 + t * 4)
        pts = ellipse(r, a, p['y'][:, None] * np.ones_like(a))
        w = p['w'][:, None] * np.sin(np.pi * s) * np.sin(np.pi * head) ** .4
        self._set_ribbons(self.o_arc, pts, w)

    @staticmethod
    def _life(p, t):
        return np.mod(t / p['T'] + p['ph'], 1.0)

    def _put(self, ob, centres, sizes, shape, rot=None):
        v = shape[None, :, :] * sizes[:, None, None]
        if rot is not None:
            v = np.einsum('kij,knj->kni', rot, v)
        co = (centres[:, None, :] + v).reshape(-1)
        ob.data.vertices.foreach_set('co', co.astype(np.float32))
        ob.data.update()

    def _sparks(self, t):
        p = self.spark
        u = self._life(p, t)
        r = p['r0'] * (1 - u ** 1.6) + .04
        a = p['a0'] + p['dir'] * (1.2 * u + 2.4 * u ** 2.5)
        y = -.28 * (1 - u) ** 2 + .25 * u ** 6
        size = p['sz'] * np.sin(np.pi * u) ** .6
        self._put(self.o_spark, ellipse(r, a, y), size, OCTA_V)

    def _motes(self, t):
        p = self.mote
        u = self._life(p, t)
        r = p['r0'] * (1 - .55 * u) + .06 * np.sin(t * p['w'] + p['a0'])
        a = p['a0'] + .9 * u + .25 * np.sin(t * .5 * p['w'] + p['ph'] * 6)
        y = p['y0'] * (1 - u) + .04 * np.sin(t * p['w'] * 1.3)
        c = ellipse(r, a, y)
        c[:, 2] += .08 * np.sin(t * .8 * p['w'] + p['ph'] * 9)
        size = p['sz'] * np.clip(np.sin(np.pi * u) * 1.6, 0, 1)
        self._put(self.o_mote, c, size, OCTA_V)

    def _shards(self, t):
        p = self.shard
        u = self._life(p, t)
        r = p['r0'] * (1 - u ** 2.2)
        a = p['a0'] + 1.6 * u ** 2
        y = p['y0'] * (1 - u) ** 1.5 + .5 * u ** 5
        size = p['sz'] * (1 - u ** 4) * np.clip(u * 6, 0, 1)
        ang = t * p['w'] + p['ph'] * 10
        k = p['axis']
        K = np.zeros((p['n'], 3, 3))
        K[:, 0, 1], K[:, 0, 2], K[:, 1, 2] = -k[:, 2], k[:, 1], -k[:, 0]
        K[:, 1, 0], K[:, 2, 0], K[:, 2, 1] = k[:, 2], -k[:, 1], k[:, 0]
        s, c = np.sin(ang)[:, None, None], np.cos(ang)[:, None, None]
        R = np.eye(3)[None] + s * K + (1 - c) * (K @ K)
        self._put(self.o_shard, ellipse(r, a, y), size, TET_V, R)

    def _ribbon_pts(self, p, t, lag, rfun, afun, yfun):
        segs = p['segs']
        u = self._life(p, t)[:, None] - lag * np.arange(segs + 1)[None, :]
        u = np.clip(u, 0, 1)
        return ellipse(rfun(u), afun(u), yfun(u)), u

    def _set_ribbons(self, ob, pts, width):
        tan = np.gradient(pts, axis=1)
        side = np.cross(tan, np.array([0, 1.0, 0]))
        side /= np.linalg.norm(side, axis=2, keepdims=True) + 1e-9
        half = side * width[..., None] * .5
        co = np.stack([pts - half, pts + half], 2).reshape(-1)
        ob.data.vertices.foreach_set('co', co.astype(np.float32))
        ob.data.update()

    def _streaks(self, t):
        p = self.streak
        r0, a0, d = p['r0'][:, None], p['a0'][:, None], p['dir'][:, None]
        pts, u = self._ribbon_pts(p, t, .02, lambda u: r0 * (1 - u ** 1.3) + .05,
                                  lambda u: a0 + d * 3.4 * u ** 1.2, lambda u: -.05 - .06 * (1 - u))
        taper = 1 - np.arange(p['segs'] + 1)[None, :] / p['segs']
        head = self._life(p, t)[:, None]
        w = p['w'][:, None] * taper * np.sin(np.pi * np.clip(head, 0, 1)) ** .5
        self._set_ribbons(self.o_streak, pts, w)

    def _wisps(self, t):
        p = self.wisp
        r0, a0, yy = p['r0'][:, None], p['a0'][:, None], p['y'][:, None]
        pts, u = self._ribbon_pts(p, t, .035, lambda u: r0 * (1 - .7 * u) + .1,
                                  lambda u: a0 + 2.2 * u, lambda u: yy * (1 - u))
        head = self._life(p, t)[:, None]
        w = p['w'][:, None] * np.sin(np.pi * np.clip(head, 0, 1)) * np.ones((1, p['segs'] + 1))
        self._set_ribbons(self.o_wisp, pts, w)
