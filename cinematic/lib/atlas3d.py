"""The Atlas as a book that opens: a hinged front cover, leaves that turn, and
loose pages that bend as they fly.

Book space matches vault.atlas(): spine on -X, height along Z, the front cover
faces -Y. The root empty is posed by the film; open(t) moves the parts.
"""
import math
import bpy
from mathutils import Matrix, Vector


def V(*a):
    return Vector(a[0] if len(a) == 1 else a)
import vault
import akcore as ak

W, H, D, BT = 0.24, 0.32, 0.07, 0.012
HX = -W / 2 + 0.006                 # the spine line
HY = -D / 2 + BT / 2                # the front board's mid-plane
TOP = -D / 2 + BT                   # the first page, facing -Y
LEAVES, SEGS = 6, 12
LEAF_W, LEAF_H = W - 0.03, H - 0.03


def _grid_leaf(name, coll, mat):
    me = bpy.data.meshes.new(name)
    verts = [(0, 0, 0)] * ((SEGS + 1) * 2)
    faces = [(k, k + 1, SEGS + 1 + k + 1, SEGS + 1 + k) for k in range(SEGS)]
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new(name='UVMap')
    for poly in me.polygons:
        for li in poly.loop_indices:
            vi = me.loops[li].vertex_index
            uv.data[li].uv = ((vi % (SEGS + 1)) / SEGS, vi // (SEGS + 1))
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


class Book:
    def __init__(self, coll, M):
        self.root = bpy.data.objects.new('AtlasBook', None)
        coll.objects.link(self.root)
        back = vault.UVBuilder('AtlasBack')
        back.add(vault.box((0.006, D / 2 - BT / 2, 0), (W, BT, H)), M['leather'])
        back.add(vault.box((0.01, 0, 0), (W - 0.02, D - 2 * BT, H - 0.016)), M['pages'])
        back.addq(vault.quad(V(0.012, TOP - 0.0004, 0), V(1, 0, 0), V(0, 0, 1), W - 0.034, H - 0.03), M['page'])
        back.add(ak.tube([V(HX, 0, -H / 2), V(HX, 0, H / 2)], (0.012, D / 2), ring=12, per=1), M['leather'])
        for sz in (1, -1):
            back.add(vault.box((W / 2 - 0.012, D / 2 - BT / 2, sz * (H / 2 - 0.018)), (0.034, BT + 0.004, 0.034)), M['corner'])
        back.add(vault.box((W / 2 + 0.004, 0.006, 0), (0.012, D - BT, 0.05)), M['corner'])         # the clasp's catch
        self.back = back.build(coll)
        front = vault.UVBuilder('AtlasFront')
        front.add(vault.box((0.006, HY, 0), (W, BT, H)), M['leather'])
        front.addq(vault.quad(V(0.012, HY - BT / 2 - 0.001, 0), V(1, 0, 0), V(0, 0, 1), W - 0.03, H - 0.03), M['cover'])
        front.addq(vault.quad(V(0.006, HY + BT / 2 + 0.0006, 0), V(-1, 0, 0), V(0, 0, 1), W - 0.02, H - 0.02), M['pages'])
        for sz in (1, -1):
            front.add(vault.box((W / 2 - 0.012, HY, sz * (H / 2 - 0.018)), (0.034, BT + 0.004, 0.034)), M['corner'])
        front.add(vault.box((W / 2 + 0.004, HY - 0.002, 0), (0.012, BT + 0.006, 0.05)), M['corner'])   # the clasp
        self.front = front.build(coll)
        self.front.data.transform(Matrix.Translation(V((-HX, -HY, 0))))
        self.front.location = (HX, HY, 0)
        self.leaves = [_grid_leaf(f'AtlasLeaf{i}', coll, M['page']) for i in range(LEAVES)]
        for o in [self.back, self.front] + self.leaves:
            o.parent = self.root
        self.parts = [self.back, self.front] + self.leaves
        self.open(0.0, [0.0] * LEAVES)

    def show(self, on):
        for o in self.parts:
            o.hide_render = not on

    def open(self, cover, leaves):
        """cover: 0 shut .. 1 flat open (may overshoot); leaves: each 0 .. 1 turned."""
        self.front.rotation_euler = (0, 0, -math.pi * cover)
        for i, (o, p) in enumerate(zip(self.leaves, leaves)):
            p = max(0.0, min(1.0, p))
            y0 = TOP - 0.0008 * (i + 1)
            y1 = -D / 2 - 0.0008 * (LEAVES - i)          # turned leaves pile up on the open cover
            hx, hy = HX + 0.006, y0 + (y1 - y0) * p
            lag = 1.2 * math.sin(math.pi * p)             # the free edge trails the turn
            x, y = hx, hy
            pts = [(x, y)]
            for k in range(SEGS):
                a = -math.pi * p + lag * (k + .5) / SEGS
                x += math.cos(a) * LEAF_W / SEGS
                y += math.sin(a) * LEAF_W / SEGS
                pts.append((x, y))
            co = [(px, py, -LEAF_H / 2) for px, py in pts] + [(px, py, LEAF_H / 2) for px, py in pts]
            o.data.vertices.foreach_set('co', [c for v in co for c in v])
            o.data.update()

    def page_spot(self):
        """World matrix of a page lying on the open right-hand page."""
        return self.root.matrix_world @ Matrix.Translation(V((0.012, TOP - 0.004, 0)))


# ------------------------------------------------------------------ loose pages that bend
class Flutter:
    """Swaps each loose page's flat quads for a grid that can ripple."""

    def __init__(self, obs, nx=7, nz=8):
        self.obs, self.rest = obs, []
        for ob in obs:
            src = ob.data
            uvl = src.uv_layers.active
            quads = []
            for poly in src.polygons:
                lo = list(poly.loop_indices)
                quads.append([(src.vertices[src.loops[li].vertex_index].co.copy(), uvl.data[li].uv.copy()) for li in lo])
            verts, faces, uvs = [], [], []
            for q in quads:
                (p0, u0), (p1, u1), (p2, u2), (p3, u3) = q
                b = len(verts)
                for j in range(nz + 1):
                    for i in range(nx + 1):
                        s, t = i / nx, j / nz
                        verts.append((p0 * (1 - s) + p1 * s) * (1 - t) + (p3 * (1 - s) + p2 * s) * t)
                        uvs.append((u0 * (1 - s) + u1 * s) * (1 - t) + (u3 * (1 - s) + u2 * s) * t)
                for j in range(nz):
                    for i in range(nx):
                        a = b + j * (nx + 1) + i
                        faces.append((a, a + 1, a + nx + 2, a + nx + 1))
            me = bpy.data.meshes.new(ob.name + '_flex')
            me.from_pydata([tuple(v) for v in verts], [], faces)
            uv = me.uv_layers.new(name='UVMap')
            for poly in me.polygons:
                for li in poly.loop_indices:
                    uv.data[li].uv = uvs[me.loops[li].vertex_index]
            for m in src.materials:
                me.materials.append(m)
            ob.data = me
            self.rest.append([V(v) for v in verts])

    def bend(self, i, t, amp=1.0, bow=0.0):
        """Ripple page i at time t. bow: extra curve across the width (m at the middle)."""
        ob, rest = self.obs[i], self.rest[i]
        ph = i * 1.7
        w1, w2 = 7.0 + (i % 5), 4.0 + (i % 3)
        co = []
        for v in rest:
            u, s = v.x / 0.2, v.z / 0.26                   # -0.5 .. 0.5 across, up
            dy = amp * (0.02 * math.sin(1.7 * math.pi * s + w1 * t + ph) * (0.4 + u + 0.5)
                        + 0.03 * u * u * math.sin(w2 * t + ph * 1.3))
            dy += bow * (1 - 4 * u * u)
            co.extend((v.x, v.y + dy, v.z))
        ob.data.vertices.foreach_set('co', co)
        ob.data.update()
