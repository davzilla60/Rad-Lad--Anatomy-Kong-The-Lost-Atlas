"""What it looks like when the Vault Keeper bends time: after-images, rings like a clock face, dust, leaves that hang in the air. All of it worked out from the clock, so it can stop and run backwards."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

V = lambda *a: Vector(a)
GOLD = '#ffa63c'


def _tube_mesh(name, loops, r, mat, seg=6):
    """loops: closed or open lists of points -> one thin tube mesh"""
    vs, fs = [], []
    for pts, closed in loops:
        n, k0 = len(pts), len(vs)
        for i, p in enumerate(pts):
            a, b = (pts[(i - 1) % n], pts[(i + 1) % n]) if closed else (pts[max(0, i - 1)], pts[min(n - 1, i + 1)])
            t = (b - a).normalized()
            u = V(0, 0, 1)
            w = t.cross(u).normalized()
            for j in range(seg):
                c = 2 * math.pi * j / seg
                vs.append(p + w * math.cos(c) * r + u * math.sin(c) * r)
        for i in range(n if closed else n - 1):
            for j in range(seg):
                q = (i + 1) % n
                fs.append((k0 + i * seg + j, k0 + i * seg + (j + 1) % seg, k0 + q * seg + (j + 1) % seg, k0 + q * seg + j))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    return me


class Clock:
    """A ring of light with twelve strokes and two hands, one metre in radius, lying in its own x-y plane."""

    def __init__(self, VG, coll, name):
        q = VG.N_('Clock' + name, blended=True)
        self.k = q.n('Value').outputs[0]
        e = q.n('Emission')
        q.put(e.inputs[0], GOLD)
        e.inputs[1].default_value = 2.0
        mx = q.n('MixShader')
        q.link(self.k, mx.inputs[0])
        q.link(q.n('BsdfTransparent').outputs[0], mx.inputs[1])
        q.link(e.outputs[0], mx.inputs[2])
        m = q.out(mx.outputs[0])
        cir = lambda r, n=72: ([V(math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, 0) for i in range(n)], True)
        ray = lambda a, r0, r1: ([V(math.cos(a), math.sin(a), 0) * r for r in (r0, (r0 + r1) / 2, r1)], False)
        face = [cir(1.0), cir(.93), cir(.60)] + [ray(math.pi * i / 6, .74 if i % 3 else .66, .90) for i in range(12)] + [ray(math.pi * i / 30, .87, .93) for i in range(60) if i % 5]
        mk = lambda nm, loops, r: self._ob(coll, f'Clock{name}_{nm}', _tube_mesh(f'Clock{name}_{nm}', loops, r, m))
        self.face, self.big, self.small = mk('face', face, .0085), mk('big', [ray(0, -.10, .82)], .013), mk('small', [ray(0, -.10, .52)], .016)

    @staticmethod
    def _ob(coll, n, me):
        o = bpy.data.objects.new(n, me)
        o.visible_shadow = False
        coll.objects.link(o)
        return o

    def set(self, c=(0, 0, -50), normal=(0, 0, 1), r=1.0, turn=0.0, k=0.0):
        """turn: how many times the big hand has been round"""
        self.k.default_value = max(0.0, min(1.0, k))
        q = Vector(normal).to_track_quat('Z', 'Y')
        for o, a in ((self.face, turn * .35), (self.big, -turn * 2 * math.pi), (self.small, -turn * 2 * math.pi / 12 - 1)):
            o.matrix_world = Matrix.LocRotScale(Vector(c), q @ Quaternion((0, 0, 1), a), (max(r, 1e-4),) * 3)
            o.hide_render = k < .01


class Ghosts:
    """After-images: the body as it stood a moment ago, thin as breath."""

    def __init__(self, VG, coll, n=4):
        self.coll, self.o, self.ks = coll, [], []
        for i in range(n):
            q = VG.N_(f'Ghost{i}', blended=True)
            q.m.use_transparency_overlap = False
            k = q.n('Value').outputs[0]
            lw = q.n('LayerWeight')
            lw.inputs[0].default_value = .35
            e = q.n('Emission')
            q.put(e.inputs[0], '#ffb866')
            e.inputs[1].default_value = 1.15
            mx = q.n('MixShader')
            q.link(q.math('MULTIPLY', q.math('ADD', .07, q.math('MULTIPLY', lw.outputs[1], .80)), k), mx.inputs[0])
            q.link(q.n('BsdfTransparent').outputs[0], mx.inputs[1])
            q.link(e.outputs[0], mx.inputs[2])
            m = q.out(mx.outputs[0])
            o = bpy.data.objects.new(f'Ghost{i}', bpy.data.meshes.new(f'Ghost{i}'))
            o.visible_shadow = False
            coll.objects.link(o)
            o['mat'] = m.name
            self.o.append(o)
            self.ks.append(k)

    def clear(self):
        for o in self.o:
            o.hide_render = True

    def take(self, i, mesh, k):
        """Keep `mesh` (an armature-deformed object) as it is posed now."""
        was = mesh.hide_viewport
        mesh.hide_viewport = False
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(mesh.evaluated_get(dg))
        mesh.hide_viewport = was
        me.materials.clear()
        me.materials.append(bpy.data.materials[self.o[i]['mat']])
        me.polygons.foreach_set('material_index', np.zeros(len(me.polygons), np.int32))
        old = self.o[i].data
        self.o[i].data = me
        bpy.data.meshes.remove(old)
        self.o[i].matrix_world = mesh.matrix_world.copy()
        self.o[i].hide_render = False
        self.ks[i].default_value = k


TET = np.array([(0, 0, 1), (.94, 0, -.33), (-.47, .82, -.33), (-.47, -.82, -.33)])


class Dust:
    """Bursts of grit and sparks. add(...) once each; set(u) draws them all as they are at world time u."""

    def __init__(self, coll, name, mat):
        self.name, self.coll, self.mat, self.b, self.ob = name, coll, mat, [], None

    def add(self, u0, pts, vel, life, size, drag=2.5, fall=1.2, seed=0):
        """pts, vel: (n, 3); sizes shrink to nothing over life"""
        n = len(pts)
        r = np.random.default_rng(seed)
        self.b.append((u0 + r.uniform(0, .12, n), np.asarray(pts, float), np.asarray(vel, float), life * r.uniform(.5, 1, n), size * r.uniform(.3, .85, n), drag, fall))

    def build(self):
        self.t0, self.p, self.v, self.l, self.s = (np.concatenate([b[i] for b in self.b]) for i in range(5))
        self.d, self.g = (np.concatenate([np.full(len(b[1]), b[i]) for b in self.b]) for i in (5, 6))
        n = len(self.p)
        f = []
        for i in range(n):
            k = 4 * i
            f += [(k, k + 1, k + 2), (k, k + 2, k + 3), (k, k + 3, k + 1), (k + 1, k + 3, k + 2)]
        me = bpy.data.meshes.new(self.name)
        me.from_pydata([(0, 0, -50)] * (4 * n), [], f)
        me.materials.append(self.mat)
        self.ob = bpy.data.objects.new(self.name, me)
        self.ob.visible_shadow = False
        self.coll.objects.link(self.ob)

    def set(self, u, floor=None):
        a = u - self.t0
        on = (a > 0) & (a < self.l)
        a = np.clip(a, 0, None)
        k = (1 - np.exp(-self.d * a)) / self.d
        p = self.p + self.v * k[:, None]
        p[:, 2] -= .5 * self.g * a * a
        if floor is not None:
            p[:, 2] = np.maximum(p[:, 2], floor + .01)
        s = np.where(on, self.s * np.clip(1 - a / self.l, 0, 1) ** .6, 0)
        q = np.where(on[:, None], p, (0, 0, -50))
        self.ob.data.vertices.foreach_set('co', (q[:, None] + TET[None] * s[:, None, None]).astype(np.float32).ravel())
        self.ob.data.update()


class Leaves:
    """A few leaves always on their way down; when the world stops, they stop."""

    def __init__(self, coll, mats, n=70, box=((-4.5, 5.0), (-11.0, -.9), (.2, 6.0)), seed=4):
        r = np.random.default_rng(seed)
        self.n, self.box = n, box
        self.b = np.stack([r.uniform(*box[0], n), r.uniform(*box[1], n), r.uniform(0, 1, n)], 1)
        self.ph, self.sp, self.sz = r.uniform(0, 6.28, n), r.uniform(.28, .55, n), r.uniform(.028, .055, n)
        me = bpy.data.meshes.new('FallLeaf')
        me.from_pydata([(-1, 0, 0), (-.35, .42, .10), (.45, .34, .08), (1.1, 0, -.05), (.45, -.34, .08), (-.35, -.42, .10), (0, 0, -.03)], [], [(0, 1, 6), (1, 2, 6), (2, 3, 6), (3, 4, 6), (4, 5, 6), (5, 0, 6)])
        self.o = []
        for i in range(n):
            m = me if i == 0 else me.copy()
            if not m.materials:
                m.materials.append(mats[i % len(mats)])
            else:
                m.materials[0] = mats[i % len(mats)]
            o = bpy.data.objects.new(f'FallLeaf{i}', m)
            o.rotation_mode = 'QUATERNION'
            coll.objects.link(o)
            self.o.append(o)

    def set(self, u, cam, floor):
        z0, z1 = self.box[2]
        for i, o in enumerate(self.o):
            k = (self.b[i, 2] - u * self.sp[i] / (z1 - z0)) % 1
            w = u * 1.5 + self.ph[i]
            p = V(self.b[i, 0] + .28 * math.sin(w), self.b[i, 1] + .22 * math.sin(w * .8 + 1), z0 + (z1 - z0) * k)
            o.location = p
            o.rotation_quaternion = Quaternion((1, 0, 0), .8 * math.sin(w + .6)) @ Quaternion((0, 1, 0), .7 * math.cos(w * .9)) @ Quaternion((0, 0, 1), w * .7 + self.ph[i])
            o.scale = (self.sz[i],) * 3
            o.hide_render = (p - cam).length < 1.5 or p.z < floor(p.x, p.y) + .03
