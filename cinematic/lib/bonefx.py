"""Katrina's bones in Blender: the wolves, the signs about her palm, the ribs, the thigh bone and the spine whip (shapes: bonekit.py, poses: bonewolf.py)."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector

import bonekit as BK
import bonewolf as BW

CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '__pycache__', 'bones')
V = lambda *a: Vector(a)
MAGIC = '#ff7a12'                                      # her light: amber


def mesh(name, prims, h, mat):
    """A smooth mesh with its hollows marked (colour attribute 'cavity'), kept on disk so that it is only worked out once."""
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    import hashlib
    key = hashlib.md5(repr([[np.round(np.asarray(x, float), 6).tolist() if not isinstance(x, str) else x for x in p] for p in prims] + [h]).encode()).hexdigest()[:16]
    f = os.path.join(CACHE, key + '.npz')
    if os.path.exists(f):
        d = np.load(f)
        v, q, c = d['v'], d['q'], d['c']
    else:
        v, q = BK.shape(prims, h)
        n = np.zeros_like(v)
        fn = np.cross(v[q[:, 2]] - v[q[:, 0]], v[q[:, 3]] - v[q[:, 1]])
        for i in range(4):
            np.add.at(n, q[:, i], fn)
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
        e = np.concatenate([q[:, [i, (i + 1) % 4]] for i in range(4)])
        s, k = np.zeros_like(v), np.zeros(len(v))
        np.add.at(s, e[:, 0], v[e[:, 1]])
        np.add.at(k, e[:, 0], 1)
        c = ((s / np.maximum(k, 1)[:, None] - v) * n).sum(1) / h
        for _ in range(6):                             # spread it a little, so that it reads as grime
            s = np.zeros(len(v))
            np.add.at(s, e[:, 0], c[e[:, 1]])
            c = .4 * c + .6 * s / np.maximum(k, 1)
        c = np.clip(.5 + c * 3.2, 0, 1)
        os.makedirs(CACHE, exist_ok=True)
        np.savez(f, v=v, q=q, c=c)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v.tolist(), [], q.tolist())
    me.polygons.foreach_set('use_smooth', np.ones(len(q), bool))
    a = me.color_attributes.new('cavity', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.repeat(c, 4).astype(np.float32))
    me.materials.append(mat)
    return me


def mat_bone(VG, name, glow=0.0, tint=('#f0d09a', '#a06e3a', '#3a2111')):
    """Old bone, dark in its hollows; the light of the magic runs in its cracks. Returns (material, glow socket)."""
    q = VG.N_(name)
    g = q.n('Value')
    g.outputs[0].default_value = glow
    o = q.n('TexCoord').outputs['Object']
    cav = q.n('VertexColor', layer_name='cavity').outputs[0]
    a, b = q.noise(o, 9, 6, .6), q.noise(o, 46, 5, .6)
    col = q.mix(q.ramp(q.math('ADD', q.math('MULTIPLY', a, .7), q.math('MULTIPLY', b, .3)), .38, .66), tint[0], tint[1])
    col = q.mix(q.ramp(cav, .50, .80), col, tint[2])
    vor = q.n('TexVoronoi', feature='DISTANCE_TO_EDGE')
    q.link(q.mix(.12, o, q.n('TexNoise').outputs[1], 'ADD'), vor.inputs['Vector'])
    vor.inputs['Scale'].default_value = 8.5
    crack = q.math('MULTIPLY', q.math('SUBTRACT', 1, q.ramp(vor.outputs[0], .003, .030)), q.ramp(a, .50, .62))
    col = q.mix(q.math('MULTIPLY', crack, .75), col, '#2a1a0e')
    ms = q.n('Value')
    ms.name = 'Moss'
    grown = q.ramp(q.math('ADD', q.math('MULTIPLY', a, .8), q.math('MULTIPLY', b, .35)), q.math('SUBTRACT', 1.02, q.math('MULTIPLY', ms.outputs[0], .75)), q.math('SUBTRACT', 1.14, q.math('MULTIPLY', ms.outputs[0], .75)))
    old = q.mix(q.math('MULTIPLY', ms.outputs[0], .75), col, q.mix(a, '#5d5a4c', '#8d8871'))
    col = q.mix(q.math('MULTIPLY', grown, .88), old, q.mix(b, '#1d3010', '#4f6a28'))
    s = q.n('BsdfPrincipled')
    q.link(col, s.inputs['Base Color'])
    s.inputs['Roughness'].default_value = .62
    s.inputs['Specular IOR Level'].default_value = .32
    q.link(q.bump(q.math('SUBTRACT', q.math('MULTIPLY', b, .5), q.math('MULTIPLY', crack, .8)), .35, .006), s.inputs['Normal'])
    q.put(s.inputs['Emission Color'], MAGIC)
    lit = q.math('ADD', q.math('MULTIPLY', crack, 3.8), q.math('MULTIPLY', q.ramp(cav, .66, .98), .35))
    q.link(q.math('MULTIPLY', lit, g.outputs[0]), s.inputs['Emission Strength'])
    return q.out(s.outputs[0]), g.outputs[0]


def mat_light(VG, name, strength=9.0, col=MAGIC):
    q = VG.N_(name)
    g = q.n('Value')
    g.outputs[0].default_value = strength
    e = q.n('Emission')
    q.put(e.inputs[0], col)
    q.link(g.outputs[0], e.inputs[1])
    return q.out(e.outputs[0]), g.outputs[0]


def ob(coll, name, me):
    o = bpy.data.objects.new(name, me)
    coll.objects.link(o)
    o.rotation_mode = 'QUATERNION'
    return o


class Wolf:
    """Sixty-nine bones and the light between them."""

    def __init__(self, VG, coll, i, size=1.0):
        self.size = size
        self.mat, self.glow = mat_bone(VG, f'WolfBone{i}', 1.0, [('#efcf96', '#a06c38', '#3a2010'), ('#dcb988', '#87592f', '#321d10'), ('#f2d6a0', '#ab783c', '#40250f')][i % 3])
        self.lit, self.eye = mat_light(VG, f'WolfEye{i}', 2.4)
        self.jm, self.joint = mat_light(VG, f'WolfJoint{i}', 1.6)
        self.parts = {}
        for n, w in BW.WOLF.items():
            me = mesh(f'wolf{i}_{n}', w['prims'], .0036 if n in ('skull', 'jaw') else .0050, self.mat)
            self.parts[n] = ob(coll, f'Wolf{i}_{n}', me)
        ball = bpy.data.meshes.get('BoneBall') or self._ball()
        self.balls = []
        for k, c in enumerate(BW.WOLF['skull']['eyes']):
            self._add(coll, ball, self.lit, 'skull', c, .0145, i)
        for n in ('armL', 'armR', 'foreL', 'foreR', 'pawL', 'pawR', 'thighL', 'thighR', 'shinL', 'shinR', 'hockL', 'hockR', 'skull') + tuple(f'back{k:02d}' for k in range(1, 20)):
            self._add(coll, ball, self.jm, n, BW.piv(n), .0195 if n[0] != 'b' else .0150, i)
        l = bpy.data.lights.new(f'WolfLight{i}', 'POINT')
        l.energy, l.color, l.shadow_soft_size, l.use_shadow, l.volume_factor = 9.0, (1.0, .52, .16), .15, False, .3
        self.li = l
        self.light = bpy.data.objects.new(l.name, l)
        coll.objects.link(self.light)

    @staticmethod
    def _ball():
        import bmesh
        me = bpy.data.meshes.new('BoneBall')
        b = bmesh.new()
        bmesh.ops.create_icosphere(b, subdivisions=3, radius=1)
        for f in b.faces:
            f.smooth = True
        b.to_mesh(me)
        b.free()
        me.materials.append(None)
        return me

    def _add(self, coll, ball, mat, part, c, r, i):
        o = ob(coll, f'Wolf{i}_lit{len(self.balls)}', ball)
        o.material_slots[0].link = 'OBJECT'
        o.material_slots[0].material = mat
        self.balls.append((o, part, Matrix.Translation(Vector(c)) @ Matrix.Diagonal((r, r, r, 1))))

    SOLE = None

    def put(self, fn, x, y, yaw, surf, light=1.0, z=None, up=0.0):
        """fn(ground=...) -> pose; stood at x, y on the surface, each paw on whatever lies under it. z: up in the air, no ground."""
        if Wolf.SOLE is None:                          # how far the claws reach below the plane the poses are built on
            Wolf.SOLE = min(float(BK.shape(BW.WOLF[n]['prims'], .005)[0][:, 2].min()) for n in ('pawL', 'footL'))
            print('WOLF sole', round(Wolf.SOLE, 4), flush=True)
        c, s, k = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), self.size
        if z is not None:
            return self.set(fn(ground=None), (x, y, z), yaw, light)
        z0 = surf.level(x, y, .5)

        def ground(a, b):
            X, Y = x + (a * c - b * s) * k, y + (a * s + b * c) * k
            return (surf.under(X + c * .04, Y + s * .04, (c, s), .17, .11) - z0) / k - Wolf.SOLE + .002
        self.set(fn(ground=ground), (x, y, z0 + up), yaw, light)

    def set(self, M, at, yaw, light=1.0, show=True, eye=None):
        """M: from bonewolf; at: the ground under it; yaw: degrees, 0 looks along +x. light 0..1: how much of the magic is in it."""
        W = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Diagonal((self.size,) * 3 + (1,))
        for n, o in self.parts.items():
            o.matrix_world = W @ Matrix(M[n].tolist())
            o.hide_render = not show
        for o, n, L in self.balls:
            o.matrix_world = W @ Matrix(M[n].tolist()) @ L
            o.hide_render = not show or (light < .03 and (eye or 0) < .03)
        self.glow.default_value, self.eye.default_value, self.joint.default_value = light, 2.4 * (light if eye is None else eye), 1.6 * light
        self.li.energy = 9.0 * light * show
        self.light.matrix_world = W @ Matrix(M['back09'].tolist()) @ Matrix.Translation((.08, 0, .72))


class Glyphs:
    """Seven signs turning slowly about a centre."""

    def __init__(self, VG, coll):
        self.mat, self.glow = mat_bone(VG, 'GlyphBone', 1.4)
        self.o = [ob(coll, f'Glyph{i}', mesh(f'glyph{i}', BK.glyph(i), .0012, self.mat)) for i in range(7)]
        q = VG.N_('GlyphHalo', blended=True)
        g = q.n('Value')
        e = q.n('Emission')
        q.put(e.inputs[0], MAGIC)
        q.link(g.outputs[0], e.inputs[1])
        r = q.math('SUBTRACT', 1, q.ramp(q.n('VectorMath', operation='LENGTH').outputs[1], 0, 1))
        ln = r.node.id_data.nodes
        vm = next(n for n in ln if n.bl_idname == 'ShaderNodeVectorMath')
        q.link(q.n('TexCoord').outputs['Object'], vm.inputs[0])
        mx = q.n('MixShader')
        q.link(q.math('MULTIPLY', q.math('POWER', r, 2.6), .42), mx.inputs[0])
        q.link(q.n('BsdfTransparent').outputs[0], mx.inputs[1])
        q.link(e.outputs[0], mx.inputs[2])
        self.hm, self.hg = q.out(mx.outputs[0]), g.outputs[0]
        me = bpy.data.meshes.new('GlyphHalo')
        me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(self.hm)
        self.halo = [ob(coll, f'GlyphHalo{i}', me) for i in range(7)]
        l = bpy.data.lights.new('GlyphLight', 'POINT')
        l.color, l.shadow_soft_size, l.volume_factor = (1.0, .56, .20), .06, .4
        self.li = l
        self.light = bpy.data.objects.new(l.name, l)
        coll.objects.link(self.light)

    def set(self, centre, up, t, cam, k=1.0, r=.155, size=1.0):
        """k 0..1: how far they have come out of her palm."""
        up = Vector(up).normalized()
        a = up.orthogonal().normalized()
        b = up.cross(a)
        e = k * k * (3 - 2 * k)
        for i, (o, h) in enumerate(zip(self.o, self.halo)):
            th = 2 * math.pi * i / 7 + t * .9 + (1 - e) * 3
            p = Vector(centre) + (a * math.cos(th) + b * math.sin(th)) * r * e + up * (.018 * math.sin(t * 1.7 + i * 2.1)) * e
            face = (Vector(cam) - p).normalized()
            q = face.to_track_quat('X', 'Z') @ Matrix.Rotation(.35 * math.sin(t * .8 + i), 4, 'Z').to_quaternion()
            s = size * e * (1 + .05 * math.sin(t * 2.3 + i))
            o.matrix_world = Matrix.LocRotScale(p, q, (max(s, 1e-4),) * 3)
            h.matrix_world = Matrix.LocRotScale(p - face * .02, face.to_track_quat('Z', 'Y'), (max(.075 * s, 1e-4),) * 3)
            o.hide_render = h.hide_render = e < .02
        self.hg.default_value = 1.5 * e
        self.glow.default_value = 1.4 * e
        self.li.energy = 3.2 * e
        self.light.location = Vector(centre) + up * .02


class Whip:
    """The spine: bones of the back strung on a thread of light, big at the grip and small at the tip."""

    def __init__(self, VG, coll, n=82):
        self.mat, self.glow = mat_bone(VG, 'WhipBone', 1.0)
        self.lit, self.thread = mat_light(VG, 'WhipThread', 2.4)
        me = mesh('whip_link', BK.vertebra(), .0036, self.mat)
        self.o = [ob(coll, f'Whip{i}', me) for i in range(n)]
        self.n = n
        self.grip = ob(coll, 'WhipGrip', mesh('whip_grip', BK.long_bone(BK.A(0, 0, -.095), BK.A(0, 0, .105), .0165, 1.55, side=(1, 0, 0), k=.006), .0028, self.mat))
        cu = bpy.data.curves.new('WhipThread', 'CURVE')
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = '3D', .0055, 2
        self.sp = cu.splines.new('POLY')
        self.sp.points.add(n * 3 - 1)
        cu.materials.append(self.lit)
        self.cu = ob(coll, 'WhipThread', cu)

    size = lambda self, i: 1.28 - .82 * i / (self.n - 1)
    step = lambda self, i: .0500 * self.size(i)

    def length(self):
        return sum(self.step(i) for i in range(self.n))

    def scatter(self, frm, k):
        """Each link on its way from frm[i] (4x4) to where set() has just put it: k[i] 0..1."""
        for i, o in enumerate(self.o):
            e = max(0.0, min(1.0, k[i]))
            if e >= 1:
                continue
            a, b = frm[i].decompose(), o.matrix_world.decompose()
            e2 = e * e * (3 - 2 * e)
            p = a[0].lerp(b[0], e2) + V(0, 0, .35 * math.sin(math.pi * e2))
            o.matrix_world = Matrix.LocRotScale(p, a[1].slerp(b[1], e2), b[2] * min(1, .3 + e * 2))
            o.hide_render = e <= 0
            for j in range(3):
                self.sp.points[i * 3 + j].radius = 0.0

    def set(self, path, up=(0, 0, 1), show=1.0):
        """path: points from grip to tip; the links are laid along it at their own spacing."""
        P = [Vector(p) for p in path]
        c = [0.0]
        for a, b in zip(P, P[1:]):
            c.append(c[-1] + (b - a).length)

        def at(s):
            s = min(max(s, 0), c[-1] - 1e-6)
            k = next(i for i in range(1, len(c)) if c[i] >= s)
            return P[k - 1].lerp(P[k], (s - c[k - 1]) / max(c[k] - c[k - 1], 1e-9))
        s, u = 0.0, Vector(up)
        for i, o in enumerate(self.o):
            d = self.step(i)
            p, t = at(s + d / 2), (at(s + d) - at(s)).normalized()
            z = (u - t * u.dot(t)).normalized()
            u = z
            R = Matrix((-t, z.cross(-t), z)).transposed()
            o.matrix_world = Matrix.LocRotScale(p, R.to_quaternion(), (self.size(i),) * 3)
            o.hide_render = i / self.n > show
            for j in range(3):
                q = at(s + d * j / 3) + z * .020 * self.size(i)
                self.sp.points[i * 3 + j].co = (*q, 1)
                self.sp.points[i * 3 + j].radius = self.size(i)
            s += d
        self.cu.hide_render = show < .05
        self.grip.hide_render = show < .02


def thing(VG, coll, name, prims, h=.0036, mat=None):
    return ob(coll, name, mesh(name, prims, h, mat or mat_bone(VG, name + 'Mat', .8)[0]))
