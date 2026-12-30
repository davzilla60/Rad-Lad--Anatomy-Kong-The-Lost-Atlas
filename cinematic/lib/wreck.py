"""Two bone wolves meet at full tilt. Every bone is worked out from the world's clock, so the crash can hang in the air and then come down.

The front of each wolf stops first and the rest of it runs on into the wreck: long bones snap in two, splinters fly, the stone under them cracks,
and one skull bounces, slides and comes to rest with its eyes going out."""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector

import bonewolf as BW

V = lambda *a: Vector(a)
G = 9.0
SNAP = ('arm', 'fore', 'thigh', 'shin', 'hock', 'blade', 'rib')


def ez(x, a, b):
    k = min(1, max(0, (x - a) / max(b - a, 1e-9)))
    return k * k * (3 - 2 * k)


def halves(me, rnd):
    """The two ends of a snapped bone, broken slantwise, each with its raw face closed."""
    co = np.array([v.co for v in me.vertices])
    c = co.mean(0)
    ax = Vector(np.linalg.svd(co[:: max(1, len(co) // 800)] - c, full_matrices=False)[2][0])
    L = np.ptp((co - c) @ np.array(ax))
    n = (ax + V(*(rnd.uniform(-.55, .55) for _ in range(3)))).normalized()
    p = Vector(c) + ax * L * rnd.uniform(-.14, .14)
    out = []
    for s in (1, -1):
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=p, plane_no=n * s, clear_inner=True)
        e = [e for e in b.edges if e.is_boundary]
        if e:
            bmesh.ops.holes_fill(b, edges=e, sides=0)
        m = bpy.data.meshes.new(me.name + '_half')
        b.to_mesh(m)
        b.free()
        for q in me.materials:
            m.materials.append(q)
        if len(m.vertices) > 8:
            out.append((m, Vector(np.mean([v.co for v in m.vertices], 0))))
    return out


def sliver(rnd, L, w):
    """A splinter: a long crooked wedge."""
    vs = [(rnd.uniform(-1, 1) * w * .3, rnd.uniform(-1, 1) * w * .3, -L * .5)]
    for z, k in ((-.18, 1.0), (.12, .8)):
        vs += [(math.cos(a) * w * k * rnd.uniform(.5, 1.1), math.sin(a) * w * k * rnd.uniform(.4, .9), L * (z + rnd.uniform(-.06, .06))) for a in (0, 1.6, 3.1, 4.7)]
    vs.append((rnd.uniform(-1, 1) * w * .4, 0, L * .5))
    fs = [(0, 1 + (i + 1) % 4, 1 + i) for i in range(4)] + [(1 + i, 1 + (i + 1) % 4, 5 + (i + 1) % 4, 5 + i) for i in range(4)] + [(5 + i, 5 + (i + 1) % 4, 9) for i in range(4)]
    me = bpy.data.meshes.new('Sliver')
    me.from_pydata(vs, [], fs)
    return me


def chunk(rnd, s):
    b = bmesh.new()
    bmesh.ops.create_icosphere(b, subdivisions=1, radius=s)
    for v in b.verts:
        v.co *= rnd.uniform(.6, 1.15)
        v.co.z *= .62
    me = bpy.data.meshes.new('Chunk')
    b.to_mesh(me)
    b.free()
    return me


JAW = 26


def jaw_at(deg):
    c = Vector(BW.piv('jaw'))
    return Matrix.Translation(c) @ Matrix.Rotation(math.radians(deg), 4, 'Y') @ Matrix.Translation(-c)


class Body:
    """One flying piece."""

    def __init__(self, o, M0, c, v, run, td, spin, gone, big, size, floor, wall):
        self.o, self.c, self.run, self.td, self.gone, self.size = o, Vector(c), run, td, gone, size
        self.q0, self.p0 = M0.to_quaternion(), M0 @ Vector(c)
        self.ax, self.sp, self.v, self.wall = spin[0], spin[1], v, wall
        s = self.p0 + run * td
        self.s = s
        fl = floor(s.x, s.y)
        for _ in range(3):                                # where it first comes down
            self.fl = fl + big
            self.tl = (v.z + math.sqrt(v.z ** 2 + 2 * G * max(0, s.z - self.fl))) / G
            fl = floor(s.x + v.x * self.tl, min(wall, s.y + v.y * self.tl))
        self.rest = None

    def at(self, T):
        """(place, turn) T seconds after the crash"""
        q = T - self.td
        if q <= 0:                                        # it has not heard yet
            return self.p0 + self.run * T, 0.0
        v, tl = self.v, self.tl
        if q < tl:
            return self.s + V(v.x, v.y, 0) * q + V(0, 0, v.z * q - G * q * q / 2), self.sp * q
        r = q - tl
        vz = (G * tl - v.z) * .30
        tb = 2 * vz / G
        z = self.fl + (max(0, vz * r - G * r * r / 2) if r < tb else 0)
        k = tl + (1 - math.exp(-4.5 * r)) / 4.5 * .65
        return V(self.s.x + v.x * k, self.s.y + v.y * k, z), self.sp * (tl + (1 - math.exp(-6 * r)) / 6)

    def set(self, T):
        p, a = self.at(T)
        p.y = min(p.y, self.wall)
        s = self.size * (1 - ez(T, self.gone, self.gone + .35))
        q = Quaternion(self.ax, a) @ self.q0
        if self.rest is not None:                         # the one the camera waits for ends the right way up
            qf, te = self.rest
            k = max(0, 1 - T / te)
            q = Quaternion(self.ax, 11 * k ** 1.4) @ qf
            q = self.q0.slerp(q, ez(T, 0, .16))
        m = Matrix.LocRotScale(V(0, 0, 0), q, (max(s, 1e-4),) * 3)
        self.o.matrix_world = Matrix.Translation(p - m @ self.c) @ m
        self.o.hide_render = s < .01
        return m


class Wreck:
    def __init__(self, coll, OV, stone, at, floor, wall, hero_to):
        """at: where they meet, on the floor. floor(x, y): height. wall: nothing flies past this y. hero_to: where the skull comes to rest."""
        self.coll, self.at, self.floor, self.wall, self.hero_to = coll, Vector(at), floor, wall, Vector(hero_to)
        self.stone = stone
        self.b = {}
        rnd = random.Random(4)
        # cracks in the stone
        vs, fs = [], []

        def strip(p, a, L, w):
            pts, n = [p], max(3, int(L / .13))
            for _ in range(n):
                a += rnd.uniform(-.55, .55)
                pts.append(pts[-1] + V(math.cos(a), math.sin(a), 0) * L / n)
            k0 = len(vs)
            for i, q in enumerate(pts):
                d = (pts[min(n, i + 1)] - pts[max(0, i - 1)]).normalized()
                s = V(-d.y, d.x, 0) * w * (1 - i / n) ** .7 * rnd.uniform(.6, 1.2)
                for e in (q + s, q - s):
                    vs.append(e)
                if i:
                    j = k0 + 2 * i
                    fs.append((j - 2, j - 1, j + 1, j))
            return pts, a
        for i in range(12):
            a = i * 2 * math.pi / 12 + rnd.uniform(-.2, .2)
            pts, b = strip(V(math.cos(a), math.sin(a), 0) * rnd.uniform(.0, .06), a, rnd.uniform(.55, 1.35), rnd.uniform(.011, .020))
            for _ in range(rnd.randint(1, 2)):
                strip(pts[rnd.randint(1, len(pts) - 2)], b + rnd.choice((-1, 1)) * rnd.uniform(.5, 1.0), rnd.uniform(.2, .5), .008)
        me = bpy.data.meshes.new('CrashCracks')
        me.from_pydata([(p.x, p.y, 0) for p in vs], [], fs)
        me.materials.append(OV.mat_plain('CrashCrack', '#0d0906', 1.0))
        self.crack = bpy.data.objects.new('CrashCracks', me)
        coll.objects.link(self.crack)
        self.vs = vs
        for v in me.vertices:
            x, y = self.at.x + v.co.x, min(wall, self.at.y + v.co.y)
            v.co = (x - self.at.x, y - self.at.y, floor(x, y) - self.at.z + .006)
        # dust
        m = OV.mat_soft('CrashDust', '#c8a273', 1.0, .55)
        m.use_transparency_overlap = True
        self.haze = next(n for n in m.node_tree.nodes if n.type == 'MAP_RANGE').inputs['To Max']
        self.puffs = []
        for i in range(18):
            a, r = rnd.uniform(0, 6.28), rnd.uniform(.3, 1.35)
            self.puffs.append((OV.card(f'CrashPuff{i}', coll, 1, .8, m, V(0, 0, -50)), V(math.cos(a) * r * 1.25, math.sin(a) * r * .7, rnd.uniform(.0, .65)), rnd.uniform(.8, 1.6), rnd.uniform(0, 6)))
        l = bpy.data.lights.new('CrashFlash', 'POINT')
        l.color, l.shadow_soft_size, l.volume_factor = (1.0, .56, .20), .12, .5
        self.flash = bpy.data.objects.new('CrashFlash', l)
        coll.objects.link(self.flash)
        self.flash.location = self.at + V(0, -.12, .95)
        self.rock = []
        for i in range(26):
            o = bpy.data.objects.new(f'CrashChunk{i}', chunk(rnd, rnd.uniform(.018, .060)))
            o.data.materials.append(stone)
            coll.objects.link(o)
            a, r = rnd.uniform(0, 6.28), rnd.uniform(.05, .45)
            d = V(math.cos(a), math.sin(a), 0)
            p = self.at + d * r
            v = d * rnd.uniform(.6, 2.6) + V(0, -.4, rnd.uniform(1.6, 4.4))
            self.rock.append(Body(o, Matrix.Translation(p), (0, 0, 0), v, V(0, 0, 0), .0, (V(*(rnd.gauss(0, 1) for _ in range(3))).normalized(), rnd.uniform(4, 12)), 99, .015, 1.0, floor, wall))
        self.hide()

    def break_up(self, i, wf, head, speed):
        """Take the wolf as it stands, at the moment of the crash. head: which way it was running."""
        rnd = random.Random(20 + i)
        X = self.at + V(0, 0, .98)
        run = Vector(head).normalized() * speed
        bodies = []

        def push(p0):
            d = p0 - X
            far = abs(d.x)
            u = V(d.x * .5 + rnd.gauss(0, .5), rnd.gauss(-.18, .62), d.z * .5 + rnd.uniform(.0, .8)).normalized()
            s = rnd.uniform(1.4, 4.6) * (1.15 - .35 * min(1, far))
            return u * s + run * rnd.uniform(-.12, .42) + V(0, 0, rnd.uniform(.9, 3.2)), min(.17, far / 8.5)
        axis = lambda: V(*(rnd.gauss(0, 1) for _ in range(3))).normalized()
        self.hero = getattr(self, 'hero', None)
        for n, o in wf.parts.items():
            M0 = o.matrix_world.copy()
            k = M0.to_scale().x
            if n.startswith(SNAP) and o.data.vertices:
                hs = halves(o.data, rnd)
                for j, (me, c) in enumerate(hs):
                    q = bpy.data.objects.new(f'{o.name}_half{j}', me)
                    self.coll.objects.link(q)
                    v, td = push(M0 @ c)
                    bodies.append(Body(q, M0, c, v, run, td, (axis(), rnd.uniform(5, 17)), rnd.uniform(1.7, 2.8), .022, k, self.floor, self.wall))
                continue
            c = Vector(np.mean([v.co for v in o.data.vertices], 0))
            v, td = push(M0 @ c)
            b = Body(o, M0, c, v, run, td, (axis(), rnd.uniform(3, 12)), rnd.uniform(1.7, 2.8), .055 if n in ('skull', 'hips') else .025, k, self.floor, self.wall)
            if n == 'skull' and i == 1:
                qf = Quaternion((0, 0, 1), math.radians(-142)) @ Quaternion((1, 0, 0), math.radians(30)) @ Quaternion((0, 1, 0), math.radians(-4))      # on its cheek
                R = qf.to_matrix()
                J = jaw_at(JAW)
                low = min(min((R @ (v_.co - c)).z for v_ in o.data.vertices), min((R @ (J @ v_.co - c)).z for v_ in wf.parts['jaw'].data.vertices)) * k
                tl = .60
                b.td, b.s, b.tl, b.fl = 0.0, b.p0, tl, self.hero_to.z - low
                h = (self.hero_to - b.p0) / (tl + .65 / 4.5)
                b.v = V(h.x, h.y, (G * tl * tl / 2 - (b.p0.z - b.fl)) / tl)
                b.rest, b.gone = (qf, 1.02), 3.2
                b.ax = V(.75, .6, .25).normalized()
                self.hero = (wf, b, k)
            bodies.append(b)
        sm = bpy.data.materials.get(f'WolfBone{i}') or wf.mat
        for j in range(46):
            o = bpy.data.objects.new(f'Splinter{i}_{j}', sliver(rnd, rnd.uniform(.035, .12), rnd.uniform(.004, .011)))
            o.data.materials.append(sm)
            self.coll.objects.link(o)
            src = rnd.choice([b for b in bodies if b.o.name.count('half')]) if j % 3 else None
            p = src.p0 if src else X + V(rnd.gauss(0, .10), rnd.gauss(0, .10), rnd.gauss(0, .12))
            v, td = push(p)
            bodies.append(Body(o, Matrix.Translation(p), (0, 0, 0), v * rnd.uniform(1.0, 1.55), run, td, (axis(), rnd.uniform(8, 26)), rnd.uniform(1.5, 2.6), .008, 1.0, self.floor, self.wall))
        self.b[i] = bodies

    def hide(self):
        for o in [self.crack, self.flash] + [p[0] for p in self.puffs] + [b.o for b in self.rock]:
            o.hide_render = True
        for i, bs in self.b.items():
            for b in bs:
                if '_half' in b.o.name or b.o.name.startswith('Splinter'):
                    b.o.hide_render = True

    def set(self, i, wf, T):
        for n, o in wf.parts.items():
            if n.startswith(SNAP):
                o.hide_render = True
        for b in self.b[i]:
            b.set(T)
        for o, n, L in wf.balls:
            o.hide_render = True
        wf.glow.default_value = 2.6 * math.exp(-T * 5) + .9 * math.exp(-T * 1.1)
        wf.li.energy = 0
        if i == 1:                                        # its jaw hangs, its eyes gutter
            _, b, k = self.hero
            m = b.o.matrix_world
            o = wf.parts['jaw']
            o.matrix_world = m @ jaw_at(36 + (JAW - 36) * ez(T, .60, 1.0))
            o.hide_render = b.o.hide_render
            e = max(0.0, 1 - ez(T, .98, 1.24)) * (1 if not .86 < T < .91 else .25)
            for o, n, L in wf.balls[:2]:
                o.matrix_world = m @ L
                o.hide_render = e < .02
            wf.eye.default_value = 2.8 * e

    def ground(self, T, cam):
        """The stone, the dust and the flash."""
        if T < 0:
            return self.hide()
        self.crack.hide_render = False
        self.crack.location = self.at
        k = max(.02, 1 - math.exp(-T * 26))
        self.crack.scale = (k, k, 1)
        for b in self.rock:
            b.set(T)
        a = min(1, T / .05) * math.exp(-T * 1.5) * (1 - ez(T, 1.2, 2.2)) * .62
        self.haze.default_value = a
        for o, d, s, ph in self.puffs:
            o.hide_render = a < .01
            g = 1 - math.exp(-T * 4.2)
            o.location = self.at + V(d.x * g, d.y * g, .18 + d.z * g + .10 * T)
            o.scale = (s * (.25 + .95 * g),) * 3
            q = cam - o.location
            o.rotation_euler = (0, 0, math.atan2(q.x, -q.y))
        self.flash.data.energy = 900 * math.exp(-T * 30) + 95 * math.exp(-T * 5)
        self.flash.hide_render = T > 1.2
