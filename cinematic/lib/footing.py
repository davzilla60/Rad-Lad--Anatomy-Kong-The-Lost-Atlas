"""Where the ground really is: the top of whatever stone, step or soil lies under a point, so that boots and paws stand ON it."""
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree


class Surface:
    def __init__(self, names):
        """names: beginnings of the names of the objects one can stand on"""
        vs, fs, n = [], [], 0
        dg = bpy.context.evaluated_depsgraph_get()
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.name.startswith(tuple(names)):
                e = o.evaluated_get(dg)
                me = e.to_mesh()
                mw = o.matrix_world
                vs += [mw @ v.co for v in me.vertices]
                fs += [[i + n for i in p.vertices] for p in me.polygons]
                n += len(me.vertices)
                e.to_mesh_clear()
        self.tree = BVHTree.FromPolygons(vs, fs)
        self.x0, self.y0, self.g = -5.2, -15.0, .03
        nx, ny = int(10.4 / self.g) + 1, int(14.8 / self.g) + 1
        dn = Vector((0, 0, -1))
        h = np.zeros((nx, ny))
        for i in range(nx):
            for j in range(ny):
                q = self.tree.ray_cast(Vector((self.x0 + i * self.g, self.y0 + j * self.g, 2.2)), dn)[0]
                h[i, j] = q.z if q else 0.0

        def ring(a, f, r=3):                                                            # the cracks between the slabs are filled: no foot, and no body, dips as it crosses one
            for ax in (0, 1):
                p = np.pad(a, [(r, r) if k == ax else (0, 0) for k in (0, 1)], mode='edge')
                a = f(np.stack([np.take(p, range(k, k + a.shape[ax]), ax) for k in range(2 * r + 1)]), axis=0)
            return a
        self.h = ring(ring(h, np.max), np.min)

        def blur(a, s):
            r = int(3 * s / self.g)
            w = np.exp(-.5 * (np.arange(-r, r + 1) * self.g / s) ** 2)
            w /= w.sum()
            for ax in (0, 1):
                p = np.pad(a, [(r, r) if k == ax else (0, 0) for k in (0, 1)], mode='edge')
                a = sum(w[k] * np.take(p, range(k, k + a.shape[ax]), ax) for k in range(2 * r + 1))
            return a
        self.soft, self.near = blur(self.h, .20), blur(self.h, .05)

    def _at(self, f, x, y):
        a = min(max((x - self.x0) / self.g, 0), f.shape[0] - 1.001)
        b = min(max((y - self.y0) / self.g, 0), f.shape[1] - 1.001)
        i, j = int(a), int(b)
        a, b = a - i, b - j
        return float((f[i, j] * (1 - a) + f[i + 1, j] * a) * (1 - b) + (f[i, j + 1] * (1 - a) + f[i + 1, j + 1] * a) * b)

    def point(self, x, y):
        return self._at(self.h, x, y)

    def under(self, x, y, d=(0, 1), length=.22, width=.07):
        """The highest ground under a foot that points along d and is centred on x, y."""
        l, r = Vector((d[0], d[1])).normalized(), Vector((d[1], -d[0])).normalized()
        return max(self.point(x + l.x * a * length / 2 + r.x * b * width / 2, y + l.y * a * length / 2 + r.y * b * width / 2) for a in (-1, -.33, .33, 1) for b in (-1, 1))

    def level(self, x, y, r=.45, n=9):
        """The ground as a body feels it: smooth, over steps and slabs alike."""
        return self._at(self.soft if r > .25 else self.near, x, y)
