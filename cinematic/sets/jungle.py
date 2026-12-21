"""The valley's west wall as jungle, for "An Unwelcome Visitor": Katrina's crag is a lookout
off a trail that runs along the wall, under the giant's ribs, and straight into the skull's
left eye socket -- the way on into Fossil Falls.

  blender -b --python sets/crag.py -- --shots ...      (crag.build calls jungle.build)

The wall: one heightfield over the valley's west side. Uphill of the trail (to its left as you
walk toward the skull) the land climbs into jungle hills; downhill (right) it falls away in rock
to the valley floor. The trail is a level, worn bench; at the crag it meets the crag's top, so
the crag is part of the hillside rather than a pillar on its own.
The plants: prototype meshes (tall emergent trees with buttress roots and hanging vines,
broadleaf trees, palms, tree ferns, ferns, elephant-ear plants, bushes) placed as linked copies,
dense near the crag and along the trail; small ferns as particles over the ground.
All positions local to the overlook's origin O (overlook.py).
"""
import math
import random

import bmesh
import bpy
import numpy as np
from mathutils import Vector

import overlook as OV
import akcore as ak

V = OV.V

# the trail, crag to skull: (x, y, z) local. It passes just west of the crag's top (its bench at
# the crag's height), turns north along the wall under the ribs, and drops to the left eye socket.
ROUTE_CTRL = [(-139, 262, 37.9), (-147, 287, 37.6), (-158, 325, 36.6), (-172, 372, 35.0), (-178, 430, 32.0),
              (-172, 490, 27.5), (-153, 545, 22.0), (-124, 588, 15.5), (-95, 621, 9.0), (-72, 642, 4.0),
              (-58, 656, 1.2), (-51, 671, -.6)]
BOUNDS = (-330.0, -30.0, 196.0, 700.0)        # x0, x1, y0, y1 of the wall heightfield
STEP = 1.5
BENCH = 2.3                                    # the trail's half width (level ground)
CRAG_C, CRAG_R, CRAG_Z = V(-128.0, 286.0, 0), (13.0, 9.5), 38.0
CRAG_YAW = math.atan2(.55, 1.0)
PATCH_C, PATCH_R = V(-80.0, 352.0, 0), 54.0


# ------------------------------------------------------------------ the route
def _catmull(pts, per=8):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (np.array(P[k], float) for k in (i - 1, i, i + 1, i + 2))
        for k in range(per):
            t = k / per
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(np.array(P[-2], float))
    return np.array(out)


ROUTE = _catmull(ROUTE_CTRL)
_SEG_A, _SEG_B = ROUTE[:-1, :2], ROUTE[1:, :2]
_SEG_L = np.linalg.norm(_SEG_B - _SEG_A, axis=1)
_SEG_S = np.concatenate([[0], np.cumsum(_SEG_L)])[:-1]
ROUTE_LEN = float(_SEG_L.sum())


def route_query(X, Y):
    """For points (arrays): signed distance d from the trail (+ to its right: downhill), the
    distance s along it, and the trail's height there. The first and last stretches run on
    as straight lines, so the land beyond the ends has no seam."""
    P = np.stack([np.asarray(X, float), np.asarray(Y, float)], -1)
    shp = P.shape[:-1]
    P = P.reshape(-1, 2)
    best = np.full(len(P), 1e9)
    bd = np.zeros(len(P))
    bs = np.zeros(len(P))
    bz = np.zeros(len(P))
    n = len(_SEG_A)
    for i in range(n):
        a, b = _SEG_A[i], _SEG_B[i]
        ab = b - a
        L2 = ab @ ab
        t = ((P - a) @ ab) / L2
        lo = -np.inf if i == 0 else 0.0
        hi = np.inf if i == n - 1 else 1.0
        t = np.clip(t, lo, hi)
        q = a + t[:, None] * ab
        dv = P - q
        dist = np.linalg.norm(dv, axis=1)
        m = dist < best
        cross = ab[0] * dv[:, 1] - ab[1] * dv[:, 0]
        best[m] = dist[m]
        bd[m] = np.where(cross[m] > 0, -dist[m], dist[m])          # left of travel (uphill) negative
        bs[m] = _SEG_S[i] + t[m] * _SEG_L[i]
        za, zb = ROUTE[i, 2], ROUTE[i + 1, 2]
        slope = (zb - za) / _SEG_L[i]
        bz[m] = za + t[m] * _SEG_L[i] * slope
    return bd.reshape(shp), bs.reshape(shp), bz.reshape(shp)


def route_at(k):
    """World-local point k (0..1) along the trail and its direction (for cameras)."""
    s = k * ROUTE_LEN
    i = int(np.clip(np.searchsorted(_SEG_S, s) - 1, 0, len(_SEG_A) - 1))
    t = (s - _SEG_S[i]) / _SEG_L[i]
    p = ROUTE[i] + (ROUTE[i + 1] - ROUTE[i]) * t
    d = ROUTE[i + 1] - ROUTE[i]
    return V(*p), V(d[0], d[1], 0).normalized()


def crag_local(X, Y):
    """(along, across, superellipse radius) of points relative to the crag's top."""
    cs, sn = math.cos(CRAG_YAW), math.sin(CRAG_YAW)
    dx, dy = X - CRAG_C.x, Y - CRAG_C.y
    al = dx * cs + dy * sn
    ac = -dx * sn + dy * cs
    r = (np.abs(al / CRAG_R[0]) ** 3 + np.abs(ac / CRAG_R[1]) ** 3) ** (1 / 3)
    return al, ac, r


def _sm(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ the wall
def wall_heights(field, nrnd):
    x0, x1, y0, y1 = BOUNDS
    xs = np.arange(x0, x1 + .01, STEP)
    ys = np.arange(y0, y1 + .01, STEP)
    X, Y = np.meshgrid(xs, ys)
    land = np.vectorize(lambda x, y: OV.land_z(field, x, y))(X, Y)
    d, s, zr = route_query(X, Y)
    n1 = OV._noise2(nrnd, X.shape, 14, octaves=5)
    n2 = OV._noise2(nrnd, X.shape, 40, octaves=3)
    u = np.abs(d) - BENCH
    # the trail: level across, a little worn
    z = zr - .1 * (1 - _sm(np.abs(d), 0, BENCH))
    # uphill: jungle hills climbing about 34 m above the trail, lumpy
    up = (34 + 14 * (n2 - .5)) * (1 - np.exp(-np.maximum(u, 0) / 26)) + (n1 - .5) * 5 * _sm(u, 1, 9)
    # downhill: rock dropping to the valley floor (steep, broken)
    dn = -np.maximum(u, 0) * (2.0 + 1.2 * n2) + (n1 - .5) * 4 * _sm(u, 1, 6)
    z = np.where(d < 0, z + up, z + dn)
    # the crag: its top stays clear (the crag's own turf is there); behind it, the trail's bench
    # runs right up to its edge, so it reads as a lookout off the trail
    al, ac, r = crag_local(X, Y)
    out_m = (r - 1) * 9.5
    apron = (al < 4) & (out_m > -.5) & (out_m < 6)
    z = np.where(apron, np.maximum(z, CRAG_Z - .35 - .25 * np.maximum(out_m, 0)), z)
    z = np.where(r < 1.0, np.minimum(z, CRAG_Z - .6), z)
    # at the socket: no hill inside the skull, just the floor the trail runs in on
    near_end = _sm(s, ROUTE_LEN - 40, ROUTE_LEN - 12)
    z = np.where(d < 0, z * (1 - near_end) + (zr + 1.5 * _sm(-d, BENCH, 30)) * near_end, z)
    # down to the land where it is lower; the edges of the patch fade into the land
    z = np.maximum(z, land - .6)
    e = np.minimum.reduce([X - x0, x1 - X, Y - y0, y1 - Y])
    fade = _sm(e, 0, 30)
    z = land - .6 + (z - land + .6) * fade
    # the hero's path (its own ground): stay under it
    pr = np.hypot(X - PATCH_C.x, Y - PATCH_C.y)
    z = np.where(pr < PATCH_R + 4, np.minimum(z, land - .6), z)
    return xs, ys, z.astype(np.float32), d, s, land


def mat_wall():
    """Jungle floor (dark greens and leaf litter), the trail's packed earth from the vertex
    colour (R), bare rock where it is steep."""
    m, nt, N, L, out, p = OV._bsdf_mat('JungleWall')
    floor, _ = OV._noise_ramp(N, L, .25, '#2f5a1d', '#4f7a28', detail=6)
    litter, _ = OV._noise_ramp(N, L, 1.4, '#4a3f22', '#6b5a30', detail=4)
    lm = N.new('ShaderNodeMix')
    lm.data_type = 'RGBA'
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = .7
    L.new(nz.outputs[0], lm.inputs[0])
    L.new(floor, lm.inputs[6])
    L.new(litter, lm.inputs[7])
    dirt, _ = OV._noise_ramp(N, L, 1.6, '#7a5230', '#a8763f')
    col = N.new('ShaderNodeAttribute')
    col.attribute_name = 'Col'
    sep = N.new('ShaderNodeSeparateColor')
    L.new(col.outputs['Color'], sep.inputs[0])
    edge = N.new('ShaderNodeTexNoise')
    edge.inputs['Scale'].default_value = 3.0
    mr = N.new('ShaderNodeMath')
    mr.operation = 'MULTIPLY_ADD'
    L.new(sep.outputs[0], mr.inputs[0])
    mr.inputs[1].default_value = 1.6
    L.new(edge.outputs[0], mr.inputs[2])
    sub = N.new('ShaderNodeMapRange')
    sub.inputs['From Min'].default_value, sub.inputs['From Max'].default_value = 1.2, 1.5
    L.new(mr.outputs[0], sub.inputs['Value'])
    mix = N.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    L.new(sub.outputs[0], mix.inputs[0])
    L.new(lm.outputs[2], mix.inputs[6])
    L.new(dirt, mix.inputs[7])
    rock0, _ = OV._noise_ramp(N, L, .09, '#5d5a4c', '#8f8a74', detail=7)
    moss, _ = OV._noise_ramp(N, L, .5, '#29501d', '#46732a', detail=6)
    mz = N.new('ShaderNodeTexNoise')
    mz.inputs['Scale'].default_value = .16
    mz.inputs['Detail'].default_value = 6.0
    mmr = N.new('ShaderNodeMapRange')
    mmr.inputs['From Min'].default_value, mmr.inputs['From Max'].default_value = .6, .5
    L.new(mz.outputs[0], mmr.inputs['Value'])
    rmx = N.new('ShaderNodeMix')
    rmx.data_type = 'RGBA'
    L.new(mmr.outputs[0], rmx.inputs[0])
    L.new(rock0, rmx.inputs[6])
    L.new(moss, rmx.inputs[7])
    rock = rmx.outputs[2]
    geo = N.new('ShaderNodeNewGeometry')
    sz = N.new('ShaderNodeSeparateXYZ')
    L.new(geo.outputs['Normal'], sz.inputs[0])
    steep = N.new('ShaderNodeMapRange')
    steep.inputs['From Min'].default_value, steep.inputs['From Max'].default_value = .5, .72
    steep.inputs['To Min'].default_value, steep.inputs['To Max'].default_value = 1.0, 0.0
    L.new(sz.outputs[2], steep.inputs['Value'])
    rm = N.new('ShaderNodeMix')
    rm.data_type = 'RGBA'
    L.new(steep.outputs[0], rm.inputs[0])
    L.new(mix.outputs[2], rm.inputs[6])
    L.new(rock, rm.inputs[7])
    L.new(rm.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .93
    bump = N.new('ShaderNodeBump')
    bn = N.new('ShaderNodeTexNoise')
    bn.inputs['Scale'].default_value = 1.1
    bn.inputs['Detail'].default_value = 8.0
    L.new(bn.outputs[0], bump.inputs['Height'])
    bump.inputs['Strength'].default_value = .35
    L.new(bump.outputs[0], p.inputs['Normal'])
    L.new(OV._hazed(nt, p.outputs[0], 70, 1100, .88), out.inputs['Surface'])
    return m


def build_wall(coll, S, nrnd):
    O = S['O']
    xs, ys, z, d, s, land = wall_heights(S['field'], nrnd)
    col = np.zeros(z.shape + (4,), np.float32)
    col[..., 0] = np.clip(1 - np.abs(d) / (BENCH * .75), 0, 1) * (z > land - .3)
    col[..., 3] = 1
    ob = OV.heightfield('JungleWall', coll, xs, ys, z, mat_wall(), O, col)
    # ground cover where it is not too steep, not on the trail, and not far from the crag or the trail
    gy, gx = np.gradient(z, STEP)
    slope = np.hypot(gx, gy)
    X, Y = np.meshgrid(xs, ys)
    near = np.maximum(1 - _sm(np.hypot(X - CRAG_C.x, Y - CRAG_C.y), 70, 110), 1 - _sm(np.abs(d), 14, 26))
    w = _sm(np.abs(d), 1.1, 2.2) * (1 - _sm(slope, .9, 1.4)) * near * (z > land - .3)
    vg = ob.vertex_groups.new(name='cover')
    flat = w.ravel()
    for k in np.nonzero(flat > .02)[0]:
        vg.add([int(k)], float(flat[k]), 'REPLACE')
    S['wall'] = ob
    S['wall_grid'] = (xs, ys, z, land)
    return ob


def wall_z(S, x, y):
    """Ground height (local) at (x, y): the wall, or the land where that is higher."""
    xs, ys, z, land = S['wall_grid']
    if not (xs[0] <= x <= xs[-1] and ys[0] <= y <= ys[-1]):
        return OV.land_z(S['field'], x, y)
    i = int(np.clip((x - xs[0]) / STEP, 0, len(xs) - 2))
    j = int(np.clip((y - ys[0]) / STEP, 0, len(ys) - 2))
    tx, ty = (x - xs[i]) / STEP, (y - ys[j]) / STEP
    a = z[j, i] * (1 - tx) + z[j, i + 1] * tx
    b = z[j + 1, i] * (1 - tx) + z[j + 1, i + 1] * tx
    return max(float(a * (1 - ty) + b * ty), OV.land_z(S['field'], x, y))


def wall_slope(S, x, y):
    e = .9
    return math.hypot(wall_z(S, x + e, y) - wall_z(S, x - e, y), wall_z(S, x, y + e) - wall_z(S, x, y - e)) / (2 * e)


# ------------------------------------------------------------------ plants (built at the origin)
def frond(base, out, L, w, rise, droop, n=9, serr=True, lift=.05):
    """A fern/palm frond: a strip with a raised midrib, arching up then drooping; serrated edges."""
    out = Vector(out).normalized()
    side = V(-out.y, out.x, 0)
    verts, faces = [], []
    for j in range(n + 1):
        t = j / n
        c = base + out * (L * t) + V(0, 0, rise * math.sin(t * math.pi * .7) - droop * t * t)
        ww = w * math.sin(math.pi * min(1, t * 1.1 + .04)) ** .7 + .01
        if serr and 0 < j < n:
            ww *= 1.0 if j % 2 else .62
        verts += [c - side * ww + V(0, 0, -lift * ww), c + V(0, 0, lift * ww * .6), c + side * ww + V(0, 0, -lift * ww)]
    for j in range(n):
        a = j * 3
        faces += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    return dict(verts=verts, faces=faces)


def big_leaf(tip, out, L, w, tilt):
    """An elephant-ear leaf from a stem tip: heart-shaped, folded a little along the midrib, drooping."""
    out = Vector(out).normalized()
    side = V(-out.y, out.x, 0)
    n = 8
    verts, faces = [], []
    for j in range(n + 1):
        t = j / n
        c = tip + out * (L * t * math.cos(tilt)) + V(0, 0, -L * t * math.sin(tilt) - .25 * L * t * t)
        ww = w * (math.sin(math.pi * min(1, .18 + t * .9)) ** .8) * (1.2 if t < .2 else 1.0)
        back = -out * (.18 * L * max(0, .25 - t) * 4)               # the heart's two lobes, behind the stem
        verts += [c - side * ww + back + V(0, 0, -.12 * ww), c + V(0, 0, .03 * w), c + side * ww + back + V(0, 0, -.12 * ww)]
    for j in range(n):
        a = j * 3
        faces += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]
    return dict(verts=verts, faces=faces)


def proto(mb, coll):
    ob = mb.build(coll)
    ob['keep_hidden'] = True
    ob.hide_render = True
    ob.location = (0, 0, -3000)
    return ob


def make_tall_tree(coll, rnd, h, name, M):
    """A rainforest emergent: a tall straight trunk on buttress roots, a wide flat crown of clumps,
    vines hanging from it."""
    mb = ak.MeshBuilder(name)
    k = h / 22
    lean = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0) * .9 * k
    pts = [lean * (i / 5) ** 2 + V(0, 0, h * .74 * i / 5) for i in range(6)]
    mb.add(ak.tube(pts, [.62 * k, .5 * k, .42 * k, .36 * k, .3 * k, .25 * k], ring=12, per=3), M['trunk'])
    for b in range(5):                                              # buttress roots
        a = b * 2 * math.pi / 5 + rnd.uniform(-.3, .3)
        o = V(math.cos(a), math.sin(a), 0)
        rp = [V(0, 0, h * .14) + o * .25 * k, V(0, 0, h * .05) + o * 1.0 * k, o * 2.2 * k + V(0, 0, -.3)]
        mb.add(ak.tube(rp, [(.12 * k, .55 * k), (.1 * k, .4 * k), (.06 * k, .12 * k)], ring=8, per=2,
                       up=[V(0, 0, 1)] * 3), M['trunk'])
    top = pts[-1]
    crown = []
    for c in range(rnd.randint(7, 10)):
        a = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(.2, 1.0) * h * .26
        cc = top + V(math.cos(a) * rr, math.sin(a) * rr, rnd.uniform(.02, .16) * h - rr * .15)
        crown.append(cc)
        mb.add(ak.tube([top + (cc - top) * .2, cc - V(0, 0, h * .02)], [.16 * k, .08 * k], ring=6, per=2), M['trunk'])
        r = h * rnd.uniform(.12, .17)
        p = ak.uv_sphere(cc, (r, r, r * .55), segs=12, rings=7)
        for i, v in enumerate(p['verts']):
            p['verts'][i] = v + (v - cc).normalized() * rnd.uniform(-.1, .1) * r
        mb.add(p, M['leaf'][c % len(M['leaf'])])
    for v in range(rnd.randint(2, 5)):                              # vines
        cc = crown[v % len(crown)]
        a = rnd.uniform(0, 2 * math.pi)
        st = cc + V(math.cos(a), math.sin(a), 0) * h * .1 + V(0, 0, -h * .04)
        ln = h * rnd.uniform(.25, .5)
        vp = [st + V(math.sin(i * 1.3) * .25, math.cos(i * .9) * .25, -ln * i / 5) for i in range(6)]
        mb.add(ak.tube(vp, [.05 * k] * 6, ring=5, per=2), M['vine'])
    return proto(mb, coll)


def make_broadleaf(coll, rnd, h, name, M):
    mb = ak.MeshBuilder(name)
    lean = V(rnd.uniform(-.5, .5), rnd.uniform(-.5, .5), 0)
    pts = [lean * (i / 4) ** 2 + V(0, 0, h * .6 * i / 4) for i in range(5)]
    mb.add(ak.tube(pts, [.3 * h / 10, .25 * h / 10, .21 * h / 10, .18 * h / 10, .15 * h / 10], ring=10, per=3), M['trunk'])
    top = pts[-1]
    for c in range(rnd.randint(6, 9)):
        o = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.2, .7)) * h * .22
        r = h * rnd.uniform(.15, .23)
        cc = top + o + V(0, 0, h * .1)
        p = ak.uv_sphere(cc, (r, r, r * .75), segs=12, rings=8)
        for i, v in enumerate(p['verts']):
            p['verts'][i] = v + (v - cc).normalized() * rnd.uniform(-.09, .09) * r
        mb.add(p, M['leaf'][c % len(M['leaf'])])
    return proto(mb, coll)


def make_palm(coll, rnd, h, name, M):
    ob = OV.palm(coll, rnd, V(0, 0, 0), (rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0), h, name, (M['palm_trunk'], M['frond'][0]))
    ob['keep_hidden'] = True
    ob.hide_render = True
    ob.location = (0, 0, -3000)
    return ob


def make_tree_fern(coll, rnd, h, name, M):
    mb = ak.MeshBuilder(name)
    lean = V(rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), 0)
    pts = [lean * (i / 3) ** 2 + V(0, 0, h * i / 3) for i in range(4)]
    mb.add(ak.tube(pts, [.17, .14, .13, .12], ring=8, per=3), M['fern_trunk'])
    top = pts[-1]
    for f in range(13):
        a = f * 2 * math.pi / 13 + rnd.uniform(-.15, .15)
        mb.add(frond(top, (math.cos(a), math.sin(a), 0), rnd.uniform(1.9, 2.6), .32, .45, rnd.uniform(.9, 1.4), n=10),
               M['frond'][f % len(M['frond'])])
    return proto(mb, coll)


def make_fern(coll, rnd, size, name, M, grow=False):
    """A ground fern: arching fronds from one crown. grow: author it +Y up (for hair particles)."""
    mb = ak.MeshBuilder(name)
    parts = []
    for f in range(rnd.randint(7, 11)):
        a = f * 2 * math.pi / 9 + rnd.uniform(-.25, .25)
        L = size * rnd.uniform(.8, 1.2)
        parts.append((frond(V(0, 0, .02), (math.cos(a), math.sin(a), 0), L, .17 * size, .55 * size, .7 * size, n=8),
                      M['frond'][f % len(M['frond'])]))
    for p, m in parts:
        if grow:
            p['verts'] = [Vector(OV.GROW(v)) for v in p['verts']]
        mb.add(p, m)
    return proto(mb, coll)


def make_big_leaf(coll, rnd, size, name, M):
    mb = ak.MeshBuilder(name)
    for s in range(rnd.randint(4, 7)):
        a = rnd.uniform(0, 2 * math.pi)
        o = V(math.cos(a), math.sin(a), 0)
        hgt = size * rnd.uniform(.55, 1.0)
        tip = o * size * .25 + V(0, 0, hgt)
        mb.add(ak.tube([V(0, 0, 0), o * size * .08 + V(0, 0, hgt * .6), tip], [.03 * size, .025 * size, .02 * size], ring=5, per=3),
               M['stem'])
        mb.add(big_leaf(tip, o, size * rnd.uniform(.5, .7), size * rnd.uniform(.22, .3), rnd.uniform(.3, .8)), M['bigleaf'][s % 2])
    return proto(mb, coll)


def make_bush(coll, rnd, r, name, M):
    ob = OV.bush(coll, rnd, V(0, 0, 0), r, M['bush'], name)
    ob['keep_hidden'] = True
    ob.hide_render = True
    ob.location = (0, 0, -3000)
    return ob


def materials():
    leaf = lambda n, a, b: OV_leaf(n, a, b)
    return dict(
        trunk=OV.mat_plain('JTrunk', '#5a4836', .9), palm_trunk=OV.mat_plain('JPalmTrunk', '#76563a', .85),
        fern_trunk=OV.mat_plain('JFernTrunk', '#3e3024', .95), vine=OV.mat_plain('JVine', '#3f5a24', .8),
        stem=OV.mat_plain('JStem', '#4f7d2c', .7), bush=OV.mat_plain('JBush', '#2c6622', .85),
        leaf=[leaf('JLeaf0', '#1d4a17', '#2f6a20'), leaf('JLeaf1', '#265a1b', '#448426'), leaf('JLeaf2', '#2f5f1c', '#55882b'),
              leaf('JLeaf3', '#1b4219', '#2b5f22')],
        frond=[leaf('JFrond0', '#2f7224', '#4f9a30'), leaf('JFrond1', '#27621f', '#3f8a2a'), leaf('JFrond2', '#3a7a26', '#62a33a')],
        bigleaf=[leaf('JBig0', '#2a6e26', '#4c9a38'), leaf('JBig1', '#1f5a20', '#3a8030')])


def OV_leaf(name, c0, c1):
    m, nt, N, L, out, p = OV._bsdf_mat(name)
    col, _ = OV._noise_ramp(N, L, 1.2, c0, c1, detail=4)
    L.new(col, p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .7
    m.use_backface_culling = False
    L.new(OV._hazed(nt, p.outputs[0], 60, 1100, .85), out.inputs['Surface'])
    return m


def build_protos(coll, rnd):
    M = materials()
    P = dict(
        tall=[make_tall_tree(coll, rnd, h, f'JTall{i}', M) for i, h in enumerate((20, 24, 27, 22))],
        broad=[make_broadleaf(coll, rnd, h, f'JBroad{i}', M) for i, h in enumerate((9, 11, 13))],
        palm=[make_palm(coll, rnd, h, f'JPalm{i}', M) for i, h in enumerate((7.5, 9.5, 11.5))],
        tfern=[make_tree_fern(coll, rnd, h, f'JTreeFern{i}', M) for i, h in enumerate((2.6, 3.6))],
        fern=[make_fern(coll, rnd, s, f'JFern{i}', M) for i, s in enumerate((.9, 1.2, 1.5))],
        bigleaf=[make_big_leaf(coll, rnd, s, f'JBigLeaf{i}', M) for i, s in enumerate((1.4, 1.9, 2.4))],
        bush=[make_bush(coll, rnd, r, f'JBush{i}', M) for i, r in enumerate((.9, 1.4))],
    )
    P['cover'] = make_fern(coll, rnd, .55, 'JCoverFern', M, grow=True)
    return P


# ------------------------------------------------------------------ placing them
class Spacer:
    def __init__(self, cell=2.0):
        self.cell, self.g = cell, {}

    def ok(self, x, y, r):
        c = self.cell
        i, j = int(x // c), int(y // c)
        k = int(r // c) + 2
        for a in range(i - k, i + k + 1):
            for b in range(j - k, j + k + 1):
                for (px, py, pr) in self.g.get((a, b), ()):
                    if (px - x) ** 2 + (py - y) ** 2 < (min(r, pr) * .8 + max(r, pr) * .25) ** 2:
                        return False
        return True

    def add(self, x, y, r):
        self.g.setdefault((int(x // self.cell), int(y // self.cell)), []).append((x, y, r))


def place(coll, S, protos, x, y, z, yaw, s, name):
    pr = protos
    ob = pr.copy()
    ob.name = name
    if 'keep_hidden' in ob:
        del ob['keep_hidden']
    ob.hide_render = False
    coll.objects.link(ob)
    ob.location = S['O'] + V(x, y, z)
    ob.rotation_euler = (0, 0, yaw)
    ob.scale = (s, s, s)
    return ob


def plant(coll, S, P, rnd):
    """Trees over the wall; the understory near the crag and along the trail."""
    x0, x1, y0, y1 = BOUNDS
    sp = Spacer(3.0)
    obs = []
    skull = OV.SKULL_C
    clear = []                                     # the crag top's working space (characters, portal, cameras)

    def blocked(x, y, r):
        if float(crag_local(np.array(x), np.array(y))[2]) < 1.06:
            return True                            # the crag top is planted separately
        if math.hypot(x - PATCH_C.x, y - PATCH_C.y) < PATCH_R + 6:
            return True
        if (V(x, y, 0) - V(skull.x, skull.y, 0)).length < OV.SKULL_R * .95:
            return True
        return False

    n = 0

    def put(kind, x, y, r, s, z=None):
        nonlocal n
        if z is None:
            rr = {'tall': 2.2, 'broad': 1.0, 'palm': .6}.get(kind, .5) * s
            z = min([wall_z(S, x, y)] + [wall_z(S, x + math.cos(a) * rr, y + math.sin(a) * rr) for a in (0, 1.57, 3.14, 4.71)]) - .2
        if z < OV.LAKE_Z + 1.5:
            return
        pr = P[kind][rnd.randrange(len(P[kind]))] if isinstance(P[kind], list) else P[kind]
        obs.append(place(coll, S, pr, x, y, z - .15 * s, rnd.uniform(0, 2 * math.pi), s, f'J_{kind}{n}'))
        sp.add(x, y, r)
        n += 1

    # the big trees: all over the wall, thick uphill, a few clinging to the drop
    cx = np.array([rnd.uniform(x0 + 6, x1 - 4) for _ in range(26000)])
    cy = np.array([rnd.uniform(y0 + 4, y1 - 4) for _ in range(26000)])
    cd = route_query(cx, cy)[0]
    for x, y, d in zip(cx.tolist(), cy.tolist(), cd.tolist()):
        if abs(d) < BENCH + 3.5 or blocked(x, y, 4):
            continue
        z = wall_z(S, x, y)
        land = OV.land_z(S['field'], x, y)
        on_wall = z > land + .2
        sl = wall_slope(S, x, y)
        if d > 0 and on_wall and sl > 1.1 and (sl > 4.0 or rnd.random() > .75):
            continue                                # the rock face: a few things cling on
        if not on_wall and (x > -120 or rnd.random() > .5):
            continue                                # the valley floor: thinner, and none in front of the crag
        r = rnd.uniform(4.5, 6.5)
        if not sp.ok(x, y, r):
            continue
        k = rnd.random()
        if sl > .75 and k < .42:
            k = .5                                  # steep ground: smaller trees only
        if sl > 1.1:
            put('bush' if rnd.random() < .5 else 'broad', x, y, r * .5, rnd.uniform(.6, .9))
            continue
        if abs(d) < 13 and k < .42:
            k = .6                                  # no big crowns over the trail: it shows as a cut through the trees
        if k < .42:
            put('tall', x, y, r, rnd.uniform(.8, 1.2))
        elif k < .78:
            put('broad', x, y, r * .75, rnd.uniform(.85, 1.25))
        else:
            put('palm', x, y, r * .6, rnd.uniform(.85, 1.15))
    # the understory: near the crag, and edging the trail all the way to the skull
    cand = []
    for _ in range(60000):
        if rnd.random() < .5:
            a = rnd.uniform(0, 2 * math.pi)
            rr = 70 * math.sqrt(rnd.random())
            cand.append((CRAG_C.x + math.cos(a) * rr, CRAG_C.y + math.sin(a) * rr))
        else:
            p, dv = route_at(rnd.random())
            side = rnd.choice((-1, 1))
            off = BENCH + .4 + rnd.expovariate(1 / 4.0)
            cand.append((p.x - dv.y * off * side, p.y + dv.x * off * side))
    cx, cy = np.array(cand).T
    cd = route_query(cx, cy)[0]
    for x, y, d in zip(cx.tolist(), cy.tolist(), cd.tolist()):
        if not (x0 + 4 < x < x1 - 2 and y0 + 4 < y < y1 - 2):
            continue
        if abs(d) < BENCH + .3 or blocked(x, y, 1):
            continue
        z = wall_z(S, x, y)
        if z < OV.land_z(S['field'], x, y) + .2 or wall_slope(S, x, y) > 1.15:
            continue
        k = rnd.random()
        if k < .3:
            kind, r, sc = 'fern', 1.2, rnd.uniform(.8, 1.3)
        elif k < .55:
            kind, r, sc = 'bigleaf', 1.6, rnd.uniform(.8, 1.25)
        elif k < .72:
            kind, r, sc = 'tfern', 2.2, rnd.uniform(.85, 1.2)
        elif k < .9:
            kind, r, sc = 'bush', 1.7, rnd.uniform(.8, 1.4)
        else:
            kind, r, sc = 'palm', 3.0, rnd.uniform(.7, 1.0)
        if abs(d) < BENCH + 1.5 and kind in ('tfern', 'palm', 'bush'):
            continue                                # only low things right at the trail's edge
        if not sp.ok(x, y, r):
            continue
        put(kind, x, y, r, sc)
    return obs


def plant_crag_top(coll, S, P, rnd, crag_point):
    """Plants on the crag's top: round its back and sides, clear of where they stand and the camera works."""
    obs = []
    spots = [(-10.5, -6.5, 'tfern', 1.0), (-11.5, 4.5, 'palm', .9), (-7.5, 7.8, 'bigleaf', 1.1), (-3.5, 8.6, 'fern', 1.2),
             (-12.0, -1.5, 'bigleaf', 1.2), (-6.0, -8.2, 'fern', 1.1), (1.0, -8.6, 'bigleaf', .9), (-1.5, 8.9, 'tfern', .85),
             (-9.0, 1.5, 'fern', 1.0), (4.0, 8.4, 'fern', .9), (-4.5, -8.0, 'bush', 1.0), (6.5, -8.0, 'fern', .8),
             (-12.5, 2.0, 'tfern', 1.15), (-8.5, -3.5, 'bigleaf', 1.0),
             (8.5, -8.0, 'bigleaf', .8), (11.0, -7.2, 'fern', .9), (9.0, 8.2, 'bigleaf', .85), (11.5, 7.0, 'fern', .8),
             (-2.0, -9.0, 'tfern', .9), (2.0, 9.0, 'bigleaf', 1.0), (-6.5, 4.5, 'fern', .9), (-5.0, -5.0, 'fern', .8),
             (-10.0, 6.5, 'bush', 1.1), (-13.0, -4.5, 'palm', .8), (5.5, -8.8, 'bush', .8), (-0.5, -7.0, 'fern', .75)]
    for k, (al, ac, kind, sc) in enumerate(spots):
        p = crag_point(al, ac)
        pr = P[kind][k % len(P[kind])]
        ob = place(coll, S, pr, 0, 0, 0, rnd.uniform(0, 6.28), sc, f'J_crag_{kind}{k}')
        ob.location = p + V(0, 0, -.1)
        obs.append(ob)
    return obs


def dense_canopy(coll, S, rnd):
    """The valley's slopes under unbroken jungle (the overlook's own canopy is sparse): crowns in
    clumps, three greens, bigger and simpler further off."""
    mats = [bpy.data.materials['Canopy%d' % i] for i in range(3)] + [OV.mat_plain('Canopy3', '#24561f', .9, (120, 1500, .85))]
    mb = ak.MeshBuilder('DenseCanopy')
    field = S['field']
    x0, x1, y0, y1 = BOUNDS
    sk = OV.SKULL_C
    placed = 0
    for _ in range(60000):
        x, y = rnd.uniform(-620, 620), rnd.uniform(60, 1150)
        if x0 + 8 < x < x1 - 4 and y0 + 6 < y < y1 - 4:
            continue                                     # the wall has its own trees
        if math.hypot(x - PATCH_C.x, y - PATCH_C.y) < PATCH_R + 10 or math.hypot(x - CRAG_C.x, y - CRAG_C.y) < 40:
            continue
        if math.hypot((x - sk.x) / 1.1, y - sk.y) < OV.SKULL_R * 1.05:
            continue
        if abs(x) < 50 and y > sk.y - 260:
            continue
        z = OV.land_z(field, x, y)
        if z < OV.LAKE_Z + 2.5 or y < 40 + abs(x) * .0:
            continue
        far = min(1.0, max(0.0, (math.hypot(x - CRAG_C.x, y - CRAG_C.y) - 80) / 500))
        r = rnd.uniform(5, 9) * (1 + far * 1.2)
        c = V(x, y, z + r * .35)
        mb.add(ak.uv_sphere(c, (r, r, r * .8), segs=10 if far < .4 else 8, rings=7 if far < .4 else 5), mats[rnd.randrange(4)])
        placed += 1
        if placed >= 9000:
            break
    ob = mb.build(coll)
    ob.location = S['O']
    ob.visible_shadow = False
    return ob


def ribbons(paths, widths, outs):
    """Strips of foliage along paths of points (moss and vine curtains), facing `outs`."""
    verts, faces = [], []
    for pts, w, o in zip(paths, widths, outs):
        base = len(verts)
        for j, p in enumerate(pts):
            nxt = pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]
            side = nxt.cross(o).normalized() if nxt.length > 1e-6 else V(1, 0, 0)
            ww = w * (1 - .55 * j / max(1, len(pts) - 1)) * (1.0 if j % 2 else .7)
            verts += [p - side * ww, p + side * ww]
        for j in range(len(pts) - 1):
            a = base + 2 * j
            faces.append((a, a + 1, a + 3, a + 2))
    return dict(verts=verts, faces=faces)


def drape(coll, S, rnd, crag_rock):
    """Moss and vines down the wall's drops and the crag's faces."""
    O = S['O']
    paths, widths, outs = [], [], []
    xs, ys, z, land = S['wall_grid']
    # the wall: start just over the edge of the drop, follow the slope down
    for _ in range(9000):
        if len(paths) >= 1800:
            break
        x, y = rnd.uniform(xs[0] + 10, xs[-1] - 4), rnd.uniform(ys[0] + 10, ys[-1] - 4)
        d = float(route_query(np.array([x]), np.array([y]))[0][0])
        if not (BENCH + 1.5 < d < BENCH + 14):
            continue
        if wall_slope(S, x, y) < 1.0 or float(crag_local(np.array(x), np.array(y))[2]) < 1.3:
            continue
        if math.hypot(x - PATCH_C.x, y - PATCH_C.y) < PATCH_R + 6:
            continue
        pts = []
        L = rnd.uniform(6, 22)
        px, py = x, y
        for k in range(14):
            zz = wall_z(S, px, py)
            if zz < OV.land_z(S['field'], px, py) + .3 or zz < OV.LAKE_Z:
                break
            pts.append(O + V(px, py, zz + .12))
            e = .9
            gx = (wall_z(S, px + e, py) - wall_z(S, px - e, py)) / (2 * e)
            gy = (wall_z(S, px, py + e) - wall_z(S, px, py - e)) / (2 * e)
            g = math.hypot(gx, gy)
            if g < .3:
                break
            step = L / 13
            px, py = px - gx / g * step / math.sqrt(1 + g * g), py - gy / g * step / math.sqrt(1 + g * g)
        if len(pts) >= 3:
            o = (pts[0] - pts[-1])
            o = V(-o.x, -o.y, 0).normalized() if o.xy.length > 1e-3 else V(1, 0, 0)
            paths.append(pts)
            widths.append(rnd.uniform(.35, 1.1))
            outs.append(o)
    # the crag: from its lip, down its faces (ray-cast in from outside)
    mi = crag_rock.matrix_world.inverted()
    cs, sn = math.cos(CRAG_YAW), math.sin(CRAG_YAW)
    for k in range(160):
        a = rnd.uniform(0, 2 * math.pi)
        o = V(math.cos(a) * cs - math.sin(a) * sn, math.cos(a) * sn + math.sin(a) * cs, 0)
        L = rnd.uniform(5, 26)
        pts = []
        for j in range(12):
            zz = CRAG_Z - .3 - L * j / 11
            far = O + CRAG_C + o * 40 + V(0, 0, zz)
            ok, loc, n, i = crag_rock.ray_cast(mi @ far, mi.to_3x3() @ -o)
            if not ok:
                break
            pts.append(crag_rock.matrix_world @ loc + o * .12)
        if len(pts) >= 3:
            paths.append(pts)
            widths.append(rnd.uniform(.4, 1.2))
            outs.append(o)
    mb = ak.MeshBuilder('Drapes')
    m = OV_leaf('JDrape', '#2c5a1f', '#4c8a2a')
    mb.add(ribbons(paths, widths, outs), m)
    ob = mb.build(coll, smooth=False)
    ob.visible_shadow = False
    return ob


def narrow_left_fall(S):
    """The left eye's fall, a little narrower and toward the nose, so the ledge in at its outer corner is dry."""
    for ob in S['falls']:
        if ob.name != 'Fall-1':
            continue
        cx = -.33 * OV.SKULL_R
        for v in ob.data.vertices:
            v.co.x = cx + 7 + (v.co.x - cx) * .66


def build(coll, S):
    rnd = random.Random(404)
    nrnd = np.random.default_rng(404)
    build_wall(coll, S, nrnd)
    narrow_left_fall(S)
    # the far canopy's blobs give way to real trees on the wall
    cb = S['canopy']
    bm = bmesh.new()
    bm.from_mesh(cb.data)
    x0, x1, y0, y1 = BOUNDS
    kill = [v for v in bm.verts if x0 + 10 < v.co.x < x1 and y0 + 10 < v.co.y < y1 - 5]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(cb.data)
    bm.free()
    P = build_protos(coll, rnd)
    S['jungle_protos'] = P
    S['jungle'] = plant(coll, S, P, rnd)
    OV.scatter(S['wall'], P['cover'], 26000, 61, 1.0, .5, group='cover', name='CoverFerns')
    S['dense_canopy'] = dense_canopy(coll, S, rnd)
    if 'crag_rock' in S:
        S['drapes'] = drape(coll, S, rnd, S['crag_rock'])

    print('JUNGLE', len(S['jungle']), 'plants, trail', round(ROUTE_LEN), 'm', flush=True)
    return S
