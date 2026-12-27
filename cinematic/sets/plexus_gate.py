"""The Plexus Gate (plexus3d.py): a ring of twenty-four stone vertebrae standing by the path in Muscle Mayhem.

The nerves come out between the bones, as they do in the spine, and weave the rim: gold on one side for the arms, silver blue on
the other for the legs. It is built on the Nerve Gate's woven light (nerve_road.py), in the same local frame: the path runs along
+Y, the floor is z 0, the gate stands at NR.G and faces -X. World 2 (muscle.py) is laid round it, turned to fit.
In its mouth a figure of light can appear: the bones, then the nerves of the arms, then the nerves of the legs (plexus_parts.py).
  blender -b --python sets/plexus_gate.py -- <folder>      test pictures
"""
import math
import os
import random
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, '..', 'lib')):
    if p not in sys.path:
        sys.path.insert(0, p)
import akcore as ak             # noqa: E402
import cranium as CR            # noqa: E402
import muscle as MU             # noqa: E402
import nerve_road as NR         # noqa: E402
import overlook as OV           # noqa: E402
from portal3d import NB, blended, _mesh          # noqa: E402

V = OV.V
G = NR.G
N, SR = 24, 1.37                                      # how many bones, and how far out their middles stand (1 is the rim)
AT = V(8.5, .9, 0)                                    # where in muscle.py's country this frame's origin is
GOLD = [(0.0, '#d97800'), (.35, '#ffa400'), (.65, '#ee8c00'), (1.0, '#ffb814')]
SILVER = [(0.0, '#1668d8'), (.35, '#3d9cf5'), (.65, '#2480e4'), (1.0, '#74bcff')]


def ground(x, y):
    """The floor's height at a local point."""
    return MU.height(np.asarray(AT.x - np.asarray(y, float)), np.asarray(AT.y + np.asarray(x, float)))


def ring_angles():
    """Angles that space the bones evenly along the ellipse, the first gap at the very bottom."""
    a = np.linspace(-math.pi / 2, 1.5 * math.pi, 4001)
    d = np.hypot(np.diff(NR.RY * np.cos(a)), np.diff(NR.RZ * np.sin(a)))
    s = np.r_[0, np.cumsum(d)]
    return np.interp((np.arange(N) + .5) / N * s[-1], s, a), np.interp(np.arange(N) / N * s[-1], s, a)


def mouth_only(m, O):
    """The place beyond is only there through the gate's mouth."""
    nt = m.node_tree
    N_, L = nt.nodes, nt.links
    out = next(n for n in N_ if n.type == 'OUTPUT_MATERIAL')
    src = out.inputs[0].links[0].from_socket
    b = NB.__new__(NB)
    b.nt, b.N, b.L = nt, N_, L
    sep = N_.new('ShaderNodeSeparateXYZ')
    L.new(N_.new('ShaderNodeNewGeometry').outputs['Position'], sep.inputs[0])
    y = b.math('DIVIDE', b.math('SUBTRACT', sep.outputs[1], O.y + G.y), NR.RY * 1.03)
    z = b.math('DIVIDE', b.math('SUBTRACT', sep.outputs[2], O.z + G.z), NR.RZ * 1.03)
    mx, tr = N_.new('ShaderNodeMixShader'), N_.new('ShaderNodeBsdfTransparent')
    L.new(b.math('GREATER_THAN', b.math('ADD', b.math('MULTIPLY', y, y), b.math('MULTIPLY', z, z)), 1.0), mx.inputs[0])
    L.new(src, mx.inputs[1])
    L.new(tr.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs[0])


def figure_mat(name, col, strength, solid, rim):
    """Light that is brightest at the edges. K fades it in; R is how far (m) from C it has grown."""
    m = bpy.data.materials.new(name)
    blended(m)
    m.use_backface_culling = False
    b = NB(m)
    vals = {}
    for k in ('K', 'R'):
        n = b.N.new('ShaderNodeValue')
        n.name = k
        vals[k] = n.outputs[0]
    lw = b.N.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = .5
    at = b.N.new('ShaderNodeAttribute')
    at.attribute_name = 'far'
    gone = b.math('SUBTRACT', vals['R'], at.outputs['Fac'])
    tip = b.math('EXPONENT', b.math('MULTIPLY', b.math('ABSOLUTE', gone), -26.0))
    a = b.math('MULTIPLY', b.math('ADD', solid, b.math('MULTIPLY', b.math('POWER', lw.outputs['Facing'], 1.6), rim)), b.math('MULTIPLY', vals['K'], b.math('GREATER_THAN', gone, 0.0)))
    b.out(b.see_through(b.math('MINIMUM', a, 1.0), b.emission(col, b.math('ADD', strength, b.math('MULTIPLY', tip, 4.0)))))
    return vals


class Figure:
    """A standing figure of light, 2.05 m tall, facing the path."""

    def __init__(self, coll, D):
        self.root = bpy.data.objects.new('NerveFigure', None)
        coll.objects.link(self.root)
        self.k = 1.40
        self.v, self.obs = {}, []
        mats = {'bone': ('#b8c6d8', .55, .13, .80, (0, .03, 1.5)), 'arm': ('#ff9c0a', 1.5, .95, .2, (0, .03, 1.44)), 'leg': ('#2f98ff', 1.5, .95, .2, (0, .03, 1.06))}
        for key, (col, st, solid, rim, c) in mats.items():
            v, f = D[key + '_v'].copy(), D[key + '_f']
            far = np.linalg.norm(v - np.array(c), axis=1)
            if key != 'bone':                                                           # fatter than life, or they would be lost at this size
                me0 = bpy.data.meshes.new('t')
                me0.from_pydata(v.tolist(), [], f.tolist())
                n = np.empty(len(v) * 3, np.float32)
                me0.vertices.foreach_get('normal', n)
                v = v + n.reshape(-1, 3) * .0045
            me = bpy.data.meshes.new('Fig_' + key)
            me.from_pydata((v - np.array([0, .03, .80])).tolist(), [], f.tolist())
            me.attributes.new('far', 'FLOAT', 'POINT').data.foreach_set('value', far.astype(np.float32))
            me.shade_smooth()
            o = bpy.data.objects.new('Fig_' + key, me)
            coll.objects.link(o)
            self.v[key] = figure_mat('Fig_' + key, col, st, solid, rim)
            me.materials.append(bpy.data.materials['Fig_' + key])
            o.parent, o.visible_shadow = self.root, False
            self.obs.append(o)
        m = bpy.data.materials.new('FigBack')                                           # a dark glass behind it, so it reads against the light
        blended(m)
        b = NB(m)
        n = b.N.new('ShaderNodeValue')
        n.name = 'K'
        ln = b.N.new('ShaderNodeVectorMath')
        ln.operation = 'LENGTH'
        b.L.new(b.N.new('ShaderNodeTexCoord').outputs['Object'], ln.inputs[0])
        edge = b.math('SUBTRACT', 1.0, b.math('POWER', b.math('MINIMUM', ln.outputs['Value'], 1.0), 8.0))
        b.out(b.see_through(b.math('MULTIPLY', b.math('MULTIPLY', edge, n.outputs[0]), .86), b.emission('#03101f', 1.0)))
        self.back_k = n.outputs[0]
        r = [(0, math.cos(q), math.sin(q)) for q in np.linspace(0, 2 * math.pi, 96, endpoint=False)]
        self.back = _mesh('FigBack', coll, None, [(0, 0, 0)] + r, [(0, 1 + j, 1 + (j + 1) % 96) for j in range(96)], m)
        self.back.scale, self.back.visible_shadow = (1, NR.RY * .985, NR.RZ * .985), False
        self.obs.append(self.back)

    def update(self, O, t, on, arm, leg):
        """on 0..1 the figure; arm, leg 0..1 how far those nerves have grown."""
        for o in self.obs:
            o.hide_render = on <= 0
        if on <= 0:
            return
        self.root.location = O + V(G.x - .10, G.y, G.z)
        self.root.rotation_euler = (0, 0, math.radians(-90 + 16 * math.sin(t * .55)))
        self.root.scale = (self.k,) * 3
        self.back.location = O + V(G.x - .005, G.y, G.z)
        self.back_k.default_value = on
        self.v['bone']['K'].default_value, self.v['bone']['R'].default_value = on, 9
        for key, k, reach in (('arm', arm, .86), ('leg', leg, 1.14)):
            self.v[key]['K'].default_value, self.v[key]['R'].default_value = float(k > 0) * on, reach * k + (1 if k >= 1 else 0)


class Gate:
    def __init__(self, coll, O):
        self.O = O
        D = np.load(os.path.join(HERE, 'plexus_tex', 'parts.npz'))
        mid, gap = ring_angles()
        rnd = random.Random(4)
        # ---- the ring: each bone's axis along the ring, its front to the middle, its spine outward
        stone = CR.mat_bone('GateStone', '#4a5876', '#98a7c6', 5.0, .55)
        me = bpy.data.meshes.new('GateVertebra')
        me.from_pydata(D['vert_v'].tolist(), [], D['vert_f'].tolist())
        me.shade_smooth()
        me.materials.append(stone)
        self.bones = []
        for i, a in enumerate(mid):
            c = V(G.x + .06, G.y + SR * NR.RY * math.cos(a), G.z + SR * NR.RZ * math.sin(a))
            tan = V(0, -NR.RY * math.sin(a), NR.RZ * math.cos(a)).normalized()
            out = V(0, tan.z, -tan.y)
            if out.dot(V(0, math.cos(a), math.sin(a))) < 0:
                out = -out
            side = out.cross(tan)
            M3 = Matrix((side, out, tan)).transposed()                                   # columns: its X, Y (spine), Z (axis)
            o = bpy.data.objects.new(f'GateBone{i}', me)
            coll.objects.link(o)
            o.matrix_world = Matrix.Translation(O + c) @ (M3 @ Matrix.Rotation(rnd.uniform(-.07, .07), 3, 'Z')).to_4x4() @ Matrix.Diagonal((.66, .62, .72 + rnd.uniform(-.03, .03), 1))
            self.bones.append(o)
        # ---- the discs between them, which light one after another
        self.discs = []
        for i, a in enumerate(gap):
            c = V(G.x + .06, G.y + SR * NR.RY * math.cos(a), G.z + SR * NR.RZ * math.sin(a))
            m = CR.mat_emit(f'GateDisc{i}', '#ff8400' if math.cos(a) < 0 else '#1f7cf0', 0.0)
            o = OV.part_obj(f'GateDisc{i}', coll, ak.uv_sphere(V(0, 0, 0), (.155, .13, .062), segs=20, rings=10), m)
            tan = V(0, -NR.RY * math.sin(a), NR.RZ * math.cos(a)).normalized()
            o.rotation_euler = tan.to_track_quat('Z', 'X').to_euler()
            o.location, o.visible_shadow = O + c, False
            em = next(n for n in m.node_tree.nodes if n.type == 'EMISSION')
            self.discs.append((em.inputs['Strength'], abs(math.atan2(math.sin(a + math.pi / 2), math.cos(a + math.pi / 2))) / math.pi))
        # ---- its foot: old stones, half sunk
        st = []
        for k in range(26):
            y = G.y + rnd.uniform(-1.7, 1.7)
            r = rnd.uniform(.10, .30)
            x = G.x + rnd.uniform(-.55, .75)
            if abs(y - G.y) < .75 and x < G.x + .1:
                r *= .55
            st.append(ak.uv_sphere(V(x, y, float(ground(x, y)) + r * .12), (r * rnd.uniform(.8, 1.4), r * rnd.uniform(.8, 1.3), r * .62), segs=12, rings=8))
        OV.part_obj('GateFootStones', coll, ak.merge_parts(*st), stone).location = O
        # ---- the woven light, from every other gap: six on the arms' side, then six on the legs'
        g = sorted(((a, SR - .16) for a in gap[::2]), key=lambda q: (math.cos(q[0]) > 1e-6, q[0]))
        keep, NR.PAIR = NR.PAIR, (GOLD, SILVER, 23.5)
        self.lit = NR.Gate(coll, O, None, holes=g)
        NR.PAIR = keep
        self.lit.gold.location = O + V(G.x - .9, G.y - .9, G.z + .2)
        for n in ('GateBack', 'GateBackLid'):                                            # nothing stands behind this one: it is all squeezed into the ring
            o = bpy.data.objects[n]
            bpy.data.objects.remove(o)
        for m in (self.lit.tm, *{c[0].data.materials[0] for c in self.lit.cells}):
            mouth_only(m, O)
        tn = self.lit.tunnel
        self.t0 = np.empty(len(tn.data.vertices) * 3, np.float32)
        tn.data.vertices.foreach_get('co', self.t0)
        self.t0 = self.t0.reshape(-1, 3)
        self.fig = Figure(coll, D)

    def squeeze(self, eye):
        """Draws everything beyond the mouth in toward the eye until it fits inside the ring. Along each line of sight nothing moves, so it looks as deep as ever."""
        E = np.array(eye - self.O)
        h = max(.05, G.x - E[0])
        d = self.t0[:, 0] - G.x
        e = .10 + .60 * (1 - np.exp(-np.maximum(d - .10, 0) / 1.2))
        self.lit.tunnel.data.vertices.foreach_set('co', (E + (self.t0 - E) * ((h + e) / (h + d))[:, None]).astype(np.float32).ravel())
        self.lit.tunnel.data.update()
        order = sorted(self.lit.cells, key=lambda c: c[1].x)
        for i, (o, p, *_) in enumerate(order):
            near = max(.05, p.x - G.x - .32)
            k = min(1, (h + .035 + .004 * i) / (h + near))
            o.location = eye + (o.location - eye) * k
            o.scale = (k,) * 3

    def update(self, t, wake, weave, opened, branch, surge, since_open, eye, on=0.0, arm=0.0, leg=0.0):
        self.lit.update(t, wake, weave, opened, branch, surge, since_open, eye)
        self.lit.km.node_tree.nodes['W'].outputs[0].default_value = min(1, max(0, weave * 1.6 - .5))
        self.lit.skin.hide_render = weave <= .3
        self.squeeze(eye)
        for s, u in self.discs:                                                          # up both sides from the foot to the crown
            k = min(1, max(0, (wake * 1.35 - u) / .22))
            s.default_value = k * (.62 + .2 * opened + .15 * math.sin(t * 2.2 - u * 7)) + 2 * math.exp(-((wake * 1.35 - u) / .10) ** 2) * (0 < wake < 1)
        self.fig.update(self.O, t, on, arm, leg)
        for o, *_ in self.lit.cells:                                                     # the drifting cells make way for the figure
            o.hide_render = o.hide_render or on > .5


def build(coll, origin):
    """The country, turned so that its path runs along +Y here, and the gate beside it."""
    O = Vector(origin)
    S = dict(O=O)
    sub = bpy.data.collections.new('MuscleRound')
    coll.children.link(sub)
    S['mu'] = MU.build(sub, V(0, 0, 0))
    rock, far = bpy.data.objects['Rock0'].data.materials[0], bpy.data.objects['Hill0_0'].data.materials[0]      # the near side of the road: the film looks back that way, the menu picture never did
    for i, (x, y, r, h) in enumerate(((-34, -52, 11, 13), (-13, -78, 15, 19), (13, -60, 9, 10), (41, -84, 18, 22), (62, -46, 12, 14), (-66, -40, 14, 15))):
        MU.blob(f'BackCrag{i}', sub, V(0, 0, 0), (x, y, -5), (r, r * .8, h), rock, 90 + i, n=40)
    for i, (x, y, r, h) in enumerate(((-24, -40, 9, 8), (1, -46, 12, 11), (27, -38, 8, 7), (50, -58, 13, 12), (-48, -60, 13, 12))):
        z = -4.0                                                                         # (they rise out of the ravine beyond the road)
        for j in range(3):
            MU.belly(f'BackArc{i}_{j}', sub, V(0, 0, 0), [(x - r, y + 2.6 * j, z - 1.5), (x - r * .55, y + 2.4 * j, z + h * .75), (x, y + 2.2 * j, z + h), (x + r * .55, y + 2.4 * j, z + h * .75), (x + r, y + 2.6 * j, z - 1.5)], h * .24, far, h * .05, 12, .17, .92, 48, cast=False)
    root = bpy.data.objects.new('MuscleRoot', None)
    sub.objects.link(root)
    for o in [*sub.all_objects, S['mu']['sun']]:
        if o is not root and o.parent is None:
            o.parent = root
    root.matrix_world = Matrix.Translation(O) @ Matrix.Rotation(-math.pi / 2, 4, 'Z') @ Matrix.Translation(-AT)
    for o in list(sub.all_objects):                                                      # nothing growing where the gate and the people stand
        if o.name.startswith(('TuftI', 'MotorPoint', 'Rock')):
            p = o.location if not o.name.startswith(('MotorPoint', 'Rock')) else None
            if p is None:
                q = [o.matrix_world @ Vector(c) for c in o.bound_box]
                c = sum((Vector(c) for c in o.bound_box), Vector()) / 8 + o.location
                p = c
            lx, ly = p.y - AT.y, AT.x - p.x
            if -1.2 < lx < 4.6 and abs(ly - G.y) < (2.0 if o.name.startswith('TuftI') else 2.9):
                bpy.data.objects.remove(o)
    S['mu']['buds'] = [b for b in S['mu']['buds']]
    S['floor'] = S['mu']['ridge']
    S['gate'] = Gate(coll, O)
    S['bg'] = next(n for n in S['mu']['world'].node_tree.nodes if n.type == 'BACKGROUND')
    S['day'] = (S['bg'].inputs[1].default_value, S['mu']['sun'].data.energy)
    return S


def dusk(S, k):
    """The light of the day draws back as the gate wakes."""
    S['bg'].inputs[1].default_value = S['day'][0] * (1 - .62 * k)
    S['mu']['sun'].data.energy = S['day'][1] * (1 - .60 * k)
    S['mu']['sun'].data.color = [a + (b - a) * k for a, b in zip(ak.lin('#ffe4bc')[:3], ak.lin('#ffb98a')[:3])]


if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--') + 1]
    ak.reset()
    ak.setup_render(960, 540, samples=16)
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    S = build(ak.collection('Plexus'), V(0, 0, 0))
    cam = ak.camera('Cam', (0, 0, 0), (0, 0, 0), lens=28)
    cam.data.clip_end = 5000
    sc.camera = cam
    MU.animate(S['mu'], 3.0)
    for name, loc, to, lens, a in (('asleep', (-3.2, -4.6, 1.9), (2.2, 1.2, 1.5), 26, (1, 0, 0, 0, 0, -1, 0, 0, 0)), ('wake', (-2.4, -1.2, 1.7), (3.2, 1.3, 1.7), 26, (3, .6, .1, 0, 0, -1, 0, 0, 0)),
                                   ('open', (-1.6, -.5, 1.6), (3.3, 1.3, 1.75), 26, (12, 1, 1, 1, .2, 5, 0, 0, 0)), ('wide', (-4.2, 5.4, 2.0), (2.2, .6, 1.5), 26, (12, 1, 1, 1, 0, 5, 0, 0, 0)),
                                   ('arms', (-.6, 1.25, 2.1), (3.3, 1.3, 2.15), 28, (20, 1, 1, 1, .2, 9, 1, 1, 0)), ('legs', (-1.3, 1.2, 1.5), (3.3, 1.3, 1.65), 28, (22, 1, 1, 1, .2, 9, 1, 1, 1))):
        t, wake, weave, op, su, so, on, arm, leg = a
        cam.location = loc
        cam.data.lens = lens
        cam.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        dusk(S, max(wake * .4, op))
        bpy.context.view_layer.update()
        S['gate'].update(t, wake, weave, op, 0, su, so, cam.location, on, arm, leg)
        sc.render.filepath = os.path.join(out, f'gate_{name}.png')
        bpy.ops.render.render(write_still=True)
        print('SHOT', name, flush=True)
