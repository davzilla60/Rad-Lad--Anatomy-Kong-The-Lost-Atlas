"""Marrow Master: the Tripo model (marrow_prep.py) on joints of its own.

Tripo's own rigger only knows people, so the joints are placed here from the model's front view, and every vertex
goes to the nearest one, blended a little across each joint. All bones are free of each other in Blender; the chain is
worked out in pose(). For the assembly there is a second copy cut into one hard piece per bone, each of which can fly.

Model space: metres for a 0.9 m figure, facing -Y, arms out along X (+X is its left). scale: how big it stands.
"""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

V = Vector
GLB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tripo', 'marrow_master', 'rigged', 'marrow_master_140k.glb')
# bone: (parent, head (x, z), tail (x, z)); the left side, mirrored to the right
MID = {'chest': (None, (0, .47), (0, .64)), 'head': ('chest', (0, .645), (0, .77)), 'halo': ('head', (0, .70), (0, .88)),
       'waist': ('chest', (0, .45), (0, .37)), 'pelvis': ('waist', (0, .37), (0, .25)), 'tail1': ('pelvis', (0, .245), (0, .185)),
       'tail2': ('tail1', (0, .18), (0, .115)), 'tail3': ('tail2', (0, .11), (0, .068)), 'tail4': ('tail3', (0, .064), (0, 0))}
SIDE = {'pauldron': ('chest', (.10, .575), (.22, .59)), 'arm': ('chest', (.172, .54), (.27, .54)), 'fore': ('arm', (.272, .54), (.36, .535)),
        'hand': ('fore', (.363, .535), (.405, .53)),
        'thumb1': ('hand', (.398, .552), (.413, .577)), 'thumb2': ('thumb1', (.413, .577), (.437, .599)),
        'f11': ('hand', (.412, .541), (.457, .534)), 'f12': ('f11', (.457, .534), (.498, .513)),
        'f21': ('hand', (.417, .522), (.452, .498)), 'f22': ('f21', (.452, .498), (.474, .472)),
        'f31': ('hand', (.403, .510), (.429, .483)), 'f32': ('f31', (.429, .483), (.417, .453)),
        'f41': ('hand', (.387, .515), (.395, .478)), 'f42': ('f41', (.395, .478), (.370, .456)),
        'charm': ('pauldron', (.128, .515), (.128, .40)), 'cloth': ('pelvis', (.05, .33), (.055, .17)), 'cloth2': ('cloth', (.055, .17), (.06, .03))}
DOOR = ('rib.L', 'rib.R')                            # the front of the ribcage, split down the breastbone: each half swings on its side
HINGE = (.086, -.006)                                # x, y of the left one
FINGERS = ('thumb1', 'thumb2', 'f11', 'f12', 'f21', 'f22', 'f31', 'f32', 'f41', 'f42')
BONES = {n: v for n, v in MID.items()}
for _s, _sg in (('L', 1), ('R', -1)):
    for _n, (_p, _a, _b) in SIDE.items():
        BONES[f'{_n}.{_s}'] = (f'{_p}.{_s}' if _p in SIDE else _p, (_sg * _a[0], _a[1]), (_sg * _b[0], _b[1]))

for _s, _sg in (('L', 1), ('R', -1)):
    BONES[f'rib.{_s}'] = ('chest', (_sg * HINGE[0], .47), (_sg * HINGE[0], .59))


TRI = (.0345, .5755, .502)                             # the emblem on his breastbone: half its width, its top, its point


def _emblem(bm, fd):
    """A triangle, point down, over the heart the model came with: a raised bone frame round a cut amber stone, built as
    two closed halves so that it parts with the ribs. Slots: 2 bone, 3 stone, 4 the cut face."""
    w, zt, zb = TRI
    slope = math.hypot(w, zt - zb)
    miter = (slope + w) / (zt - zb)                         # how far a top corner runs out for each unit the edges move out
    point = slope / w                                       # and the lower point
    rings = [(.0066, -.024), (.0082, -.003), (.0074, .0026), (.0050, .0052), (.0024, .0040), (.0004, .0002), (-.0006, -.0042),
             (-.0016, -.0040), (-.0032, .0004), (-.0080, .0020), (-.0088, -.0020), (-.0098, -.0020), (-.0116, .0024)]
    n1, n2 = 12, 22
    front = lambda x, z: -.079 - .016 * (zt - z) / (zt - zb) + 4 * x * x
    for v in bm.verts:                                      # the old heart sinks in behind it
        x, y, z = abs(v.co.x), v.co.y, v.co.z
        if y < -.045 and zb - .004 < z < zt + .003 and x < w * (z - zb + .004) / (zt - zb + .004) + .003:
            v.co.y = max(y, front(x, z) + .013)
    for g, d in ((1, 1), (-1, 2)):
        V_ = []
        for off, h in rings:
            r = len(V_)
            c = (w + off * miter, zt + off)
            e = (0, zb - off * point)
            pts = [(c[0] * i / n1, c[1]) for i in range(n1)] + [(c[0] + (e[0] - c[0]) * i / n2, c[1] + (e[1] - c[1]) * i / n2) for i in range(n2 + 1)]
            row = []
            for i, (x, z) in enumerate(pts):
                if r < 6:                                    # the frame is bone: knuckled, uneven, drawn out to thorns at its corners
                    k = (1, 1, 1, .8, .5, .15)[r]
                    b = .0011 * math.sin(i * 1.35 + .6) + .0008 * math.sin(i * 2.9 + 1.7)
                    if i < n1:
                        z += b * k
                    elif i < n1 + n2:
                        x += b * k
                    th = math.exp(-abs(i - n1) / 1.1) * k
                    x, z = x + .0075 * th, z + .0085 * th
                    z -= .0075 * math.exp(-(n1 + n2 - i) / 1.2) * k
                    h_ = h + .0009 * math.sin(i * 1.9) * (r in (2, 3)) - .003 * th
                else:
                    h_ = h
                row.append(bm.verts.new((g * x, front(x, z) - h_, z)))
            V_.append(row)
        zc = zt - (zt - zb) * .30
        top = bm.verts.new((0, front(0, zc) - .0062, zc))
        new = []
        for r, (a, b) in enumerate(zip(V_, V_[1:])):
            for i in range(len(a) - 1):
                f = bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]) if g > 0 else (b[i], b[i + 1], a[i + 1], a[i]))
                f.material_index, f.smooth = (2, True) if r < 6 else (3, False)
                new.append(f)
        a = V_[-1]
        for i in range(len(a) - 1):
            f = bm.faces.new((a[i], a[i + 1], top) if g > 0 else (top, a[i + 1], a[i]))
            f.material_index, f.smooth = 3, False
            new.append(f)
        f = bm.faces.new([v[0] for v in V_] + [top] + [v[-1] for v in reversed(V_)])
        f.material_index = 4
        new.append(f)
        for f in new:
            f[fd] = d


def _emblem_mats():
    """(bone for the frame, amber stone, the stone's light)."""
    out = []
    for name, col, rough in (('EmblemBone', (.40, .20, .085, 1), .42), ('EmblemStone', (.46, .19, .02, 1), .22)):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        N, L = m.node_tree.nodes, m.node_tree.links
        p = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
        p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value = col, rough
        tc, nz = N.new('ShaderNodeTexCoord'), N.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value, nz.inputs['Detail'].default_value = (70, 5) if name == 'EmblemBone' else (30, 3)
        L.new(tc.outputs['Object'], nz.inputs['Vector'])
        mx = N.new('ShaderNodeMix')
        mx.data_type = 'RGBA'
        L.new(nz.outputs[0], mx.inputs[0])
        if name == 'EmblemBone':
            mx.inputs[6].default_value, mx.inputs[7].default_value = (.26, .115, .045, 1), (.52, .29, .135, 1)
            L.new(mx.outputs[2], p.inputs['Base Color'])
            bp = N.new('ShaderNodeBump')
            bp.inputs['Strength'].default_value, bp.inputs['Distance'].default_value = .35, .002
            L.new(nz.outputs[0], bp.inputs['Height'])
            L.new(bp.outputs[0], p.inputs['Normal'])
        else:
            mx.inputs[6].default_value, mx.inputs[7].default_value = (1, .27, .012, 1), (1, .50, .05, 1)
            L.new(mx.outputs[2], p.inputs['Emission Color'])
            lv = p.inputs['Emission Strength']
        out.append(m)
    cut = out[0].copy()                                          # where it parts: raw bone with a little of the light in it
    p = next(n for n in cut.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = (1, .33, .04, 1), .03
    p.inputs['Roughness'].default_value = .85
    for n in cut.node_tree.nodes:                                # coarse, porous, darker than his skin of polished bone
        if n.type == 'TEX_NOISE':
            n.inputs['Scale'].default_value, n.inputs['Detail'].default_value, n.inputs['Roughness'].default_value = 130, 8, .75
            r = cut.node_tree.nodes.new('ShaderNodeMapRange')
            r.inputs[1].default_value, r.inputs[2].default_value = .38, .62
            outs = [l.to_socket for l in n.outputs[0].links]
            cut.node_tree.links.new(n.outputs[0], r.inputs[0])
            for q in outs:
                cut.node_tree.links.new(r.outputs[0], q)
        elif n.type == 'MIX':
            n.inputs[6].default_value, n.inputs[7].default_value = (.035, .012, .005, 1), (.26, .12, .045, 1)
        elif n.type == 'BUMP':
            n.inputs['Strength'].default_value, n.inputs['Distance'].default_value = .9, .004
    return out[0], out[1], cut, lv


class Glow:
    """One level for several sockets."""
    def __init__(self, *sockets):
        self.s = sockets

    @property
    def default_value(self):
        return self.s[0].default_value

    @default_value.setter
    def default_value(self, v):
        for q, k in zip(self.s, (1.0, .27)):
            q.default_value = v * k


def _cut_doors(me):
    """Cuts the breastbone in two and frees the front of the ribs above and below; round the sides they stay joined on.
    The cut faces are capped with a glowing material (slot 1). Vertex layer 'door': 1 left, 2 right."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(me)

    def front(f):
        c = f.calc_center_median()
        return c.y < .004 and abs(c.x) < .099 and .4575 + .10 * max(0, .03 - abs(c.x)) * 0 < c.z < .5935 and not (abs(c.x) < .03 and c.z < .475 and c.y > -.0605)
    fs = [f for f in bm.faces if front(f)]
    geom = list({v for f in fs for v in f.verts}) + list({e for f in fs for e in f.edges}) + fs
    bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=(0, 0, 0), plane_no=(1, 0, 0))
    fd = bm.faces.layers.int.new('door')
    for f in bm.faces:
        if front(f):
            f[fd] = 1 if f.calc_center_median().x > 0 else 2
    seam = [e for e in bm.edges if len({f[fd] for f in e.link_faces}) > 1 and
            ({f[fd] for f in e.link_faces} == {1, 2} or max(v.co.y for v in e.verts) < -.012)]
    bmesh.ops.split_edges(bm, edges=seam)
    for d in (1, 2):
        es = [e for e in bm.edges if e.is_boundary and e.link_faces[0][fd] == d and all(abs(v.co.x) < 2e-5 for v in e.verts)]
        r = bmesh.ops.triangle_fill(bm, use_beauty=True, edges=es)
        for f in r['geom']:
            if isinstance(f, bmesh.types.BMFace):
                f.material_index, f[fd] = 1, d
    _emblem(bm, fd)
    vd = bm.verts.layers.int.new('door')
    for v in bm.verts:
        ds = {f[fd] for f in v.link_faces}
        v[vd] = max(ds) if ds else 0
    bm.to_mesh(me)
    bm.free()
    m = bpy.data.materials.new('SplitBone')
    m.use_nodes = True
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (.5, .2, .04, 1)
    p.inputs['Emission Color'].default_value = (1, .45, .08, 1)
    p.inputs['Emission Strength'].default_value = 2.5
    me.materials.append(m)
    bone, stone, cut, lv = _emblem_mats()
    for q in (bone, stone, cut):
        me.materials.append(q)
    out = np.empty(len(me.vertices), np.int32)
    me.attributes['door'].data.foreach_get('value', out) if me.attributes['door'].domain == 'POINT' else None
    return out, lv


def _segd(P, a, b):
    a, b = np.array(a), np.array(b)
    d = b - a
    k = np.clip((P - a) @ d / (d @ d), 0, 1)
    return np.linalg.norm(P - a - k[:, None] * d, axis=1)


def _colours(me):
    """The base colour under each vertex (to tell cloth from bone)."""
    im = next(n.image for n in me.materials[0].node_tree.nodes if n.type == 'TEX_IMAGE' and 'basecolor' in n.image.name.lower())
    w, h = im.size
    px = np.empty(w * h * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    uv = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get('uv', uv)
    uv = uv.reshape(-1, 2) % 1
    vi = np.empty(len(me.loops), np.int64)
    me.loops.foreach_get('vertex_index', vi)
    out = np.zeros((len(me.vertices), 3), np.float32)
    out[vi] = px[(uv[:, 1] * (h - 1)).astype(int), (uv[:, 0] * (w - 1)).astype(int), :3]
    return out


def _weights(co, col):
    """(names, weights n x bones)."""
    names = list(BONES)
    ix = {n: i for i, n in enumerate(names)}
    x, z = co[:, 0], co[:, 2]
    ax, P = np.abs(x), np.stack([np.abs(x), co[:, 2]], 1)
    D = np.full((len(co), len(names)), 9.0)
    red = (col[:, 0] > 1.75 * col[:, 1]) & (col[:, 0] < .75)
    cloth_lo = red & (z < .335) & (ax > .028) & (ax < .12)
    charm = ((z < .522) & (ax > .098) & (ax < .2) & (z > .34)) | (red & (ax > .118) & (z < .48) & (ax < .21) & (z > .2))
    r = np.hypot(x, z - .70)
    halo = ((r > .103) & (z > .683)) | ((ax < .014) & (z > .775))
    head = ~halo & (z > .628) & (ax < .085)
    limb = (ax > .165) & ~charm & ~((z > .562) & (ax < .245)) & (z > .4)
    paul = ~limb & ~charm & ~halo & ~head & (ax > .092) & (z > .5)
    rest = ~(cloth_lo | charm | halo | head | limb | paul)

    def put(mask, group, sided):
        for n in group:
            a, b = (SIDE if sided else MID)[n][1:]
            d = _segd(P, a, b)
            for sfx, m in ((('.L', x >= 0), ('.R', x < 0)) if sided else (('', mask),)):
                k = mask & m
                D[k, ix[n + sfx]] = d[k]
    put(cloth_lo, ('cloth', 'cloth2'), True)
    put(charm & ~cloth_lo, ('charm',), True)
    put(halo, ('halo',), False)
    put(head & ~halo, ('head', 'chest'), False)
    put(paul, ('pauldron',), True)
    put(limb, ('arm', 'fore', 'hand') + FINGERS, True)
    k = rest & (z > .43)
    put(k, ('chest', 'waist'), False)
    D[k & (z > .47), ix['waist']] = 9
    k = rest & (z <= .43) & (ax > .035)
    D[k, ix['pelvis']] = 0
    put(rest & (z <= .43) & (ax <= .035), ('waist', 'pelvis', 'tail1', 'tail2', 'tail3', 'tail4'), False)
    D -= D.min(1, keepdims=True)
    W = np.exp(-(D / .0045))
    W[W < .04] = 0
    return names, W / W.sum(1, keepdims=True)


class Marrow:
    def __init__(self, coll, scale):
        self.scale = scale
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=GLB)
        new = list(set(bpy.data.objects) - before)
        ob = next(o for o in new if o.type == 'MESH')
        ob.data.transform(ob.matrix_world)
        ob.parent = None
        ob.matrix_world = Matrix.Identity(4)
        me = ob.data
        door, stone = _cut_doors(me)
        n = len(me.vertices)
        co = np.empty(n * 3, np.float32)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        names, W = _weights(co, _colours(me))
        own = W.argmax(1)                                                    # (for the pieces: the doors fly as part of the chest)
        for i, b in enumerate(DOOR):
            k = np.where(door == i + 1, np.clip((.004 - co[:, 1]) / .034, 0, 1), 0)
            k = k * k * (3 - 2 * k)
            W *= (1 - k)[:, None]
            W[:, names.index(b)] += k
        # joints: depth from the vertices round each
        def depth(p):
            d = np.hypot(co[:, 0] - p[0], co[:, 2] - p[1])
            y = co[d < max(.012, np.partition(d, 60)[60]), 1]
            return float((y.min() + y.max()) / 2)
        self.head, self.tail = ({n: V((BONES[n][k][0], depth(BONES[n][k]), BONES[n][k][1])) for n in names} for k in (1, 2))
        for b in DOOR:
            self.head[b].y = self.tail[b].y = HINGE[1]
        ad = bpy.data.armatures.new('Marrow')
        self.arm = bpy.data.objects.new('Marrow', ad)
        coll.objects.link(self.arm)
        bpy.context.view_layer.objects.active = self.arm
        bpy.ops.object.mode_set(mode='EDIT')
        for b in names:
            e = ad.edit_bones.new(b)
            e.head, e.tail = self.head[b], self.tail[b]
        bpy.ops.object.mode_set(mode='OBJECT')
        for pb in self.arm.pose.bones:
            pb.rotation_mode = 'QUATERNION'
        self.rest = {b.name: b.matrix_local.copy() for b in ad.bones}
        self.rinv = {k: m.inverted() for k, m in self.rest.items()}
        hard = ob.copy()                                                     # the copy in pieces
        hard.data = me.copy()
        hard.name = 'MarrowPieces'
        self.whole, self.pieces = ob, hard
        import bmesh
        bm = bmesh.new()
        bm.from_mesh(hard.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if len({int(own[v.index]) for v in f.verts}) > 1], context='FACES_ONLY')
        bm.to_mesh(hard.data)
        bm.free()
        for o, w in ((ob, W), (hard, np.eye(len(names), dtype=np.float32)[own])):
            for c in list(o.users_collection):
                c.objects.unlink(o)
            coll.objects.link(o)
            for i, b in enumerate(names):
                g = o.vertex_groups.new(name=b)
                k = np.nonzero(w[:, i])[0]
                v = np.round(w[k, i], 2)
                for q in np.unique(v):
                    if q > 0:
                        g.add(k[v == q].tolist(), float(q), 'REPLACE')
            o.parent = self.arm
            m = o.modifiers.new('Rig', 'ARMATURE')
            m.object = self.arm
        for o in new:
            if o is not ob and o.name in bpy.data.objects:
                bpy.data.objects.remove(o, do_unlink=True)
        self.names = names
        self.counts = {b: int((own == i).sum()) for i, b in enumerate(names)}
        self.glow = Glow(self._material(me.materials[0]), stone)
        self.arm.scale = (scale,) * 3

    def _material(self, m):
        """Its yellow parts (heart, eyes, stars) shine. Returns (level, warm light all over) sockets."""
        nt = m.node_tree
        N, L = nt.nodes, nt.links
        p = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
        tex = next(n for n in N if n.type == 'TEX_IMAGE' and 'basecolor' in n.image.name.lower())
        s = N.new('ShaderNodeSeparateColor')
        L.new(tex.outputs[0], s.inputs[0])

        def mth(op, a, b, clamp=False):
            n = N.new('ShaderNodeMath')
            n.operation, n.use_clamp = op, clamp
            for i, v in enumerate((a, b)):
                if isinstance(v, (int, float)):
                    n.inputs[i].default_value = v
                else:
                    L.new(v, n.inputs[i])
            return n.outputs[0]
        ratio = mth('DIVIDE', s.outputs[2], mth('MAXIMUM', s.outputs[1], .01))        # blue / green: low is yellow
        a = mth('MULTIPLY', mth('SUBTRACT', .27, ratio), 6.0, True)
        b = mth('MULTIPLY', mth('SUBTRACT', s.outputs[1], .16), 5.0, True)
        lv = N.new('ShaderNodeValue')
        lv.outputs[0].default_value = 1.0
        e = mth('MULTIPLY', mth('MULTIPLY', a, b), lv.outputs[0])
        p.inputs['Emission Color'].default_value = (1.0, .52, .09, 1)
        L.new(e, p.inputs['Emission Strength'])
        return lv.outputs[0]

    # ------------------------------------------------ posing
    def pose(self, turn, fly=None):
        """turn: {bone: rotation (Matrix/Quaternion) about its joint, in the model's axes, on top of its parent's}.
        fly: {bone: 4x4 in model space, applied after} for pieces still on their way."""
        D = {}
        for b in self.names:
            par = BONES[b][0]
            M = D[par] if par else Matrix.Identity(4)
            q = turn.get(b)
            if q is not None:
                h = self.head[b]
                M = M @ Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h)
            D[b] = M
        for b in self.names:
            M = D[b]
            if fly and b in fly:
                M = fly[b] @ M
            self.arm.pose.bones[b].matrix_basis = self.rinv[b] @ M @ self.rest[b]
        self.D = D
        return D

    def doors(self, turn, k):
        """Opens the front of his ribcage: 0 shut, 1 wide open."""
        for b, g in zip(DOOR, (1, -1)):
            turn[b] = Quaternion((0, 0, 1), math.radians(g * 92 * k)) @ Quaternion((0, 1, 0), math.radians(-g * 7 * k))

    def aim(self, turn, b, d, twist=0.0):
        """Points bone b along model direction d (whatever its parent did); twist: degrees about itself."""
        chain, p = [], BONES[b][0]
        while p:
            chain.append(p)
            p = BONES[p][0]
        P = Quaternion()
        for c in reversed(chain):
            if c in turn:
                P = P @ turn[c]
        r = (self.tail[b] - self.head[b]).normalized()
        d = V(d).normalized()
        turn[b] = P.inverted() @ (Quaternion(d, math.radians(twist)) @ r.rotation_difference(d))

    def curl(self, turn, side, a, thumb=None):
        """Bends the fingers toward the palm (forward at rest): a degrees a joint."""
        for f in ('f1', 'f2', 'f3', 'f4', 'thumb'):
            k = (thumb if thumb is not None else a * .7) if f == 'thumb' else a
            for j in '12':
                b = f'{f}{j}.{side}'
                r = (self.tail[b] - self.head[b]).normalized()
                turn[b] = Quaternion(r.cross(V((0, -1, 0))).normalized(), math.radians(k))

    def world(self, b, tail=False):
        return self.arm.matrix_world @ (self.D[b] @ (self.tail if tail else self.head)[b])


if __name__ == '__main__':                                                  # a look at the joints: blender -b --python lib/marrow_rig.py -- out
    import sys
    out = sys.argv[sys.argv.index('--') + 1]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    M = Marrow(sc.collection, 1.0)
    print('PIECES', M.counts)
    print('JOINTY', {k: round(v.y, 3) for k, v in M.head.items() if not k.endswith('.R')})
    w = bpy.data.worlds.new('W')
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.12, .12, .15, 1)
    l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'SUN'))
    l.data.energy, l.rotation_euler = 3, (.8, .3, 0)
    sc.collection.objects.link(l)
    c = bpy.data.objects.new('C', bpy.data.cameras.new('C'))
    sc.collection.objects.link(c)
    sc.camera = c
    sc.render.resolution_x, sc.render.resolution_y = 900, 760

    def shot(name, at, to, lens):
        c.location = at
        c.rotation_euler = (V(to) - V(at)).to_track_quat('-Z', 'Y').to_euler()
        c.data.lens = lens
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(out, name)
        bpy.ops.render.render(write_still=True)
    M.pieces.hide_render = True
    t = {'head': Quaternion((1, 0, 0), .25), 'tail1': Quaternion((1, 0, 0), -.25), 'tail2': Quaternion((1, 0, 0), -.25), 'tail3': Quaternion((1, 0, 0), -.3)}
    for s, g in (('L', 1), ('R', -1)):
        M.aim(t, f'arm.{s}', (g * .75, -.35, -.35))
        M.aim(t, f'fore.{s}', (g * .25, -.75, .55))
        M.aim(t, f'hand.{s}', (g * .1, -.8, .6))
        M.curl(t, s, 28)
    M.pose(t)
    shot('rig_front.png', (0, -1.9, .4), (0, 0, .47), 45)
    shot('rig_side.png', (1.4, -1.3, .75), (0, 0, .47), 45)
    M.pieces.hide_render, M.whole.hide_render = False, True
    fly = {}
    for b in M.names:
        m = (M.head[b] + M.tail[b]) / 2
        m = m - V((0, 0, .5))
        fly[b] = Matrix.Translation(m * .7)
    M.pose({}, fly)
    shot('rig_pieces.png', (0, -3.1, .5), (0, 0, .5), 45)
