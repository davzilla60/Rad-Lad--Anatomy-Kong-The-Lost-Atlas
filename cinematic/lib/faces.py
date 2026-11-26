"""Talking faces for the Tripo rigs, which come with no jaw bone and no shape keys:
their features are painted on.

Built at load time from the landmarks in faces.json (armature space, rest pose):
  shape keys  Jaw (the chin swings down about a hinge behind the mouth),
              Blink (each painted eye squeezed to a line), BrowUp, BrowDown
              (inner brows down and in: a frown), Smile (mouth corners up and out)
  Mouth       a small patch laid on the lips, following the skin. A shader opens a
              dark mouth in it (teeth along the top, tongue low) by Open and Wide.

Each frame: the line being spoken drives Open/Wide and the Jaw from the voice's
per-character timing (lipsync.json); the line's mood sets the brows and smile;
blinks come every few seconds.
"""
import json
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
P = 'mixamorig:'
with open(os.path.join(HERE, 'faces.json'), encoding='utf-8') as f:
    MARKS = json.load(f)
SYNC_PATH = os.path.join(HERE, '..', 'voice', 'lipsync.json')
SYNC = json.load(open(SYNC_PATH, encoding='utf-8')) if os.path.exists(SYNC_PATH) else {}

# mouth shape per letter: (open, wide)
VIS = {}
for chars, v in (('a', (1.0, .75)), ('e', (.62, .9)), ('i', (.45, .95)), ('o', (.85, .4)), ('u', (.55, .3)),
                 ('y', (.45, .85)), ('mbp', (0.0, .55)), ('fv', (.14, .7)), ('w', (.3, .3)), ('r', (.38, .5)),
                 ('lndt', (.34, .65)), ('szcx', (.24, .8)), ('kgqh', (.45, .6)), ('j', (.3, .45))):
    for c in chars:
        VIS[c] = v
REST = (0.0, .55)
# moods: (BrowUp, BrowDown, Smile)
MOODS = {'calculating': (0, .45, .2), 'amused': (.35, 0, .65), 'victorious': (.5, 0, .9), 'shouting': (.2, .8, 0),
         'shocked': (1.0, 0, 0), 'wry': (.25, .1, .45), 'determined': (0, .45, 0), 'neutral': (0, 0, .1)}


def _smooth(x, a, b):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the mouth's material
def mouth_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links

    def val(n, v):
        x = N.new('ShaderNodeValue')
        x.name = n
        x.outputs[0].default_value = v
        return x.outputs[0]

    def mth(op, a, b=None):
        n = N.new('ShaderNodeMath')
        n.operation = op
        for i, s in enumerate((a, b)):
            if s is None:
                continue
            if isinstance(s, (int, float)):
                n.inputs[i].default_value = s
            else:
                L.new(s, n.inputs[i])
        return n.outputs[0]

    op, wd = val('Open', 0.0), val('Wide', .55)
    uv = N.new('ShaderNodeTexCoord').outputs['UV']
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(uv, sep.inputs[0])
    u, v = mth('SUBTRACT', sep.outputs[0], .5), mth('SUBTRACT', sep.outputs[1], .5)
    a = mth('ADD', .2, mth('MULTIPLY', wd, .2))                       # half width (uv)
    b = mth('MULTIPLY', op, .36)                                      # half height
    cy = mth('MULTIPLY', b, -.45)                                     # opens mostly downward
    dv = mth('SUBTRACT', v, cy)
    e = mth('ADD', mth('POWER', mth('DIVIDE', u, a), 2.0), mth('POWER', mth('DIVIDE', dv, mth('MAXIMUM', b, .002)), 2.0))
    inside = mth('MULTIPLY', mth('LESS_THAN', e, 1.0), mth('MINIMUM', mth('MULTIPLY', mth('SUBTRACT', 1.0, e), 9.0), 1.0))
    inside = mth('MULTIPLY', inside, mth('GREATER_THAN', op, .03))
    # colour: dark throat, teeth along the top edge, tongue at the bottom
    rel = mth('DIVIDE', dv, mth('MAXIMUM', b, .002))                  # -1 bottom .. 1 top
    mix_t = N.new('ShaderNodeMix')
    mix_t.data_type = 'RGBA'
    mix_t.inputs[6].default_value = (.035, .006, .008, 1)
    mix_t.inputs[7].default_value = (.78, .72, .64, 1)
    L.new(mth('MULTIPLY', mth('GREATER_THAN', rel, .5), mth('GREATER_THAN', op, .25)), mix_t.inputs[0])
    mix_g = N.new('ShaderNodeMix')
    mix_g.data_type = 'RGBA'
    L.new(mix_t.outputs[2], mix_g.inputs[6])
    mix_g.inputs[7].default_value = (.32, .06, .07, 1)
    L.new(mth('MULTIPLY', mth('LESS_THAN', rel, -.45), .8), mix_g.inputs[0])
    bsdf = N.new('ShaderNodeBsdfPrincipled')
    L.new(mix_g.outputs[2], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = .45
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    L.new(inside, mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(bsdf.outputs[0], mx.inputs[2])
    out = N.new('ShaderNodeOutputMaterial')
    L.new(mx.outputs[0], out.inputs['Surface'])
    for attr, val_ in (('surface_render_method', 'DITHERED'), ('blend_method', 'HASHED')):
        if hasattr(m, attr):
            try:
                setattr(m, attr, val_)
            except Exception:
                pass
    return m


# ------------------------------------------------------------------ building
class Face:
    def __init__(self, rig, folder, who):
        self.rig, self.who = rig, who
        mk = MARKS[folder]
        arm, mesh = rig.arm, rig.mesh
        V = lambda a: Vector(a)
        mouth, hw = V(mk['mouth']), mk['mouth_hw']
        eyes = [(V(e['c']), e['hw'], e['hh']) for e in mk['eyes']]
        brows = [V(b) for b in mk['brows']]
        corners = [V(c) for c in mk['corners']]
        es = (eyes[0][0] - eyes[1][0]).length                          # eye spacing: the face's size
        M = arm.matrix_world.inverted() @ mesh.matrix_world             # mesh -> armature
        Mi = M.inverted().to_3x3()
        hg = {g.index for g in mesh.vertex_groups if g.name in (P + 'Head', P + 'Neck', P + 'HeadTop_End')}
        co = [M @ v.co for v in mesh.data.vertices]
        head_w = [sum(g.weight for g in v.groups if g.group in hg) for v in mesh.data.vertices]
        front_y = mouth.y + es * .9                                     # skin in front of this is face
        if not mesh.data.shape_keys:
            mesh.shape_key_add(name='Basis', from_mix=False)
        keys = {}

        def key(name, fn):
            sk = mesh.shape_key_add(name=name, from_mix=False)
            for i, p in enumerate(co):
                if head_w[i] < .3 or p.y > front_y:
                    continue
                d = fn(p)
                if d is not None and d.length_squared > 1e-14:
                    sk.data[i].co = mesh.data.vertices[i].co + Mi @ (d * head_w[i])
            sk.value = 0
            keys[name] = sk

        # the jaw: chin down and a touch back, hinged behind and just above the mouth
        pivot = Vector((mouth.x, mouth.y + es * .75, mouth.z + es * .12))
        ang = math.radians(11)
        R = Matrix.Rotation(ang, 3, 'X')

        def jaw(p):
            below = _smooth(mouth.z - p.z, -es * .02, es * .28)
            side = 1 - _smooth(abs(p.x - mouth.x), hw * 1.6, hw * 3.2)
            w = below * side
            if w <= 0:
                return None
            return (R @ (p - pivot) + pivot - p) * w
        key('Jaw', jaw)

        def blink(p):
            d = Vector()
            for c, ehw, ehh in eyes:
                rx = (p.x - c.x) / (ehw * 1.35)
                rz = (p.z - c.z) / (ehh * 2.1)
                r = math.hypot(rx, rz)
                if r < 1 and abs(p.y - c.y) < es * .35:
                    w = (1 - r) ** .6
                    d += Vector((0, 0, (c.z - ehh * .15 - p.z) * .92 * w))
            return d
        key('Blink', blink)

        def brow(lift, inward):
            def f(p):
                d = Vector()
                for k, b in enumerate(brows):
                    r = (p - b).length / (es * .42)
                    if r < 1:
                        w = (1 - r * r) ** 2
                        inner = 1 - _smooth(abs(p.x - mouth.x), es * .1, es * .45)
                        if inward:
                            d += Vector(((mouth.x - p.x) * .12, 0, -es * .09 * (.4 + .6 * inner))) * w
                        else:
                            d += Vector((0, 0, es * lift)) * w
                return d
            return f
        key('BrowUp', brow(.13, False))
        key('BrowDown', brow(0, True))

        def smile(p):
            d = Vector()
            for k, c in enumerate(corners):
                r = (p - c).length / (hw * 1.1)
                if r < 1:
                    w = (1 - r * r) ** 2
                    out = 1 if c.x > mouth.x else -1
                    d += Vector((out * es * .035, es * .015, es * .07)) * w
            return d
        key('Smile', smile)
        self.keys = keys
        self.mouth_obj, self.mouth_mat = self._mouth(arm, mesh, M, co, mouth, hw, es)
        self.es = es

    def _mouth(self, arm, mesh, M, co, mouth, hw, es):
        """A patch of skin-shaped surface over the lips, parented to the head bone."""
        bvh = BVHTree.FromPolygons(co, [tuple(p.vertices) for p in mesh.data.polygons])
        nx, nz = 14, 10
        w, h = hw * 2.3, hw * 1.7
        verts, faces, uvs = [], [], []
        fwd = Vector((0, -1, 0))
        for j in range(nz + 1):
            for i in range(nx + 1):
                u, v = i / nx, j / nz
                p = mouth + Vector(((u - .5) * w, -es, (v - .55) * h))
                hit = bvh.ray_cast(p, -fwd, es * 3)
                q = hit[0] if hit[0] is not None else mouth + Vector(((u - .5) * w, 0, (v - .55) * h))
                verts.append(q + fwd * es * .028)
                uvs.append((u, v))
        for j in range(nz):
            for i in range(nx):
                a = j * (nx + 1) + i
                faces.append((a, a + 1, a + nx + 2, a + nx + 1))
        me = bpy.data.meshes.new(f'Mouth_{self.who}')
        me.from_pydata([tuple(v) for v in verts], [], faces)
        uvl = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices:
                uvl.data[li].uv = uvs[me.loops[li].vertex_index]
        mat = mouth_mat(f'Mouth_{self.who}')
        me.materials.append(mat)
        ob = bpy.data.objects.new(f'Mouth_{self.who}', me)
        for c in mesh.users_collection:
            c.objects.link(ob)
        ob.visible_shadow = False
        bone = arm.data.bones[P + 'Head']
        ob.parent = arm
        ob.parent_type = 'BONE'
        ob.parent_bone = P + 'Head'
        ob.matrix_parent_inverse = Matrix.Identity(4)
        ob.matrix_basis = (bone.matrix_local @ Matrix.Translation((0, bone.length, 0))).inverted()
        return ob, mat

    # ------------------------------------------------ per frame
    def set(self, open_=0.0, wide=.55, jaw=0.0, blink=0.0, mood=(0, 0, 0)):
        k = self.keys
        k['Jaw'].value = jaw
        k['Blink'].value = blink
        k['BrowUp'].value, k['BrowDown'].value, k['Smile'].value = mood
        n = self.mouth_mat.node_tree.nodes
        n['Open'].outputs[0].default_value = open_
        n['Wide'].outputs[0].default_value = wide


# ------------------------------------------------------------------ what drives them
def speech(film, who, tn):
    """(open, wide) for `who` at film time tn, from the voice's letter timings."""
    for ln in SYNC.get(film, []):
        if ln['who'] != who:
            continue
        tau = tn - ln['start']
        if tau < -.15 or tau > ln['t1'][-1] + .2:
            continue
        o = w = tot = 0.0
        inbr = False
        for ch, a, b in zip(ln['chars'], ln['t0'], ln['t1']):
            if ch == '[':
                inbr = True
            if inbr:
                inbr = ch != ']'
                continue
            mid = (a + b) / 2
            g = math.exp(-((tau - mid) / .055) ** 2)
            if g < 1e-3:
                continue
            vo, vw = VIS.get(ch.lower(), REST)
            o += vo * g
            w += vw * g
            tot += g
        if tot > 0:
            k = min(tot, 1.0)
            return (o / tot) * k, (w / tot) * k + REST[1] * (1 - k)
    return REST


def blink_at(seed, tn):
    """A blink every 2.6-4.6 s, the same every render."""
    t, i = 0.0, 0
    while t < tn + 1:
        r = (math.sin((i + 1) * 12.9898 + seed * 78.233) * 43758.5453) % 1.0
        t += 2.6 + 2.0 * r
        d = tn - t
        if abs(d) < .09:
            return 1 - abs(d) / .09
        i += 1
    return 0.0
