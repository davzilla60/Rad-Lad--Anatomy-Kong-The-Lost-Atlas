"""Katrina's crag and the forest path below it, added to the Fossil Falls set (overlook.py).

  blender -b --python sets/crag.py -- [--shots top,path,wide,down] [--still ABS_PREFIX]

The crag: a rocky outcrop high on the valley's west wall, a grassy top with a lip of rock
over the drop, looking east across the giant's ribs and down onto the jungle path the
radiographer runs along (the opening shot of "An Unwelcome Visitor").
The path patch: a human-scale strip of the valley floor (turf, a worn path, palms, broadleaf
trees, bushes, grass), the valley's far-off canopy cleared from around it.
All positions are local to the overlook's origin O, as in overlook.py.
"""
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
import overlook as OV                       # noqa: E402
import akcore as ak                         # noqa: E402

V = OV.V
CRAG = V(-128.0, 286.0, 0)      # the crag's top centre (x, y): out on the valley's west slope
CRAG_TOP = 38.0                 # its top (local z): well above the plateau behind (~+10) and the path (~-74)
CRAG_R = (13.0, 9.5)            # its top's half size (x toward the valley, y along it)
LOOK = V(1.0, .55, 0).normalized()      # the way it looks: across the ribs toward the skull, the path below
TRAIL = [V(-92, 300, 0), V(-80, 318, 0), V(-71, 340, 0), V(-67, 364, 0), V(-69, 388, 0), V(-77, 410, 0)]   # the hero's path
PATCH = (V(-80, 352, 0), 54.0)  # the human-scale patch around it (centre, radius)


def trail_dist(x, y):
    best = 1e9
    for a, b in zip(TRAIL, TRAIL[1:]):
        ab = b - a
        t = max(0.0, min(1.0, ((x - a.x) * ab.x + (y - a.y) * ab.y) / ab.length_squared))
        px, py = a.x + ab.x * t, a.y + ab.y * t
        best = min(best, math.hypot(x - px, y - py))
    return best


def trail_at(k):
    """A point k (0..1) along the trail (by length) and its direction."""
    segs = list(zip(TRAIL, TRAIL[1:]))
    total = sum((b - a).length for a, b in segs)
    d = k * total
    for a, b in segs:
        L = (b - a).length
        if d <= L:
            return a.lerp(b, d / L), (b - a).normalized()
        d -= L
    a, b = segs[-1]
    return b.copy(), (b - a).normalized()


def trail_length():
    return sum((b - a).length for a, b in zip(TRAIL, TRAIL[1:]))


# ------------------------------------------------------------------ materials
def mat_rock():
    """Weathered cliff rock: grey-tan in bands, darker in the cracks, lichen where it faces up."""
    m, nt, N, L, out, p = OV._bsdf_mat('CragRock')
    base, _ = OV._noise_ramp(N, L, .09, '#6f675c', '#a39886', detail=7)
    tc = N.new('ShaderNodeTexCoord')
    band = N.new('ShaderNodeTexWave')
    band.wave_type = 'BANDS'
    band.bands_direction = 'Z'
    band.inputs['Scale'].default_value = .018
    band.inputs['Distortion'].default_value = 14.0
    band.inputs['Detail'].default_value = 4.0
    L.new(tc.outputs['Object'], band.inputs['Vector'])
    mx = N.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.blend_type = 'MULTIPLY'
    mx.inputs[0].default_value = .35
    L.new(base, mx.inputs[6])
    L.new(band.outputs['Color'], mx.inputs[7])
    geo = N.new('ShaderNodeNewGeometry')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(geo.outputs['Normal'], sep.inputs[0])
    up = N.new('ShaderNodeMapRange')
    up.inputs['From Min'].default_value, up.inputs['From Max'].default_value = .55, .85
    L.new(sep.outputs[2], up.inputs['Value'])
    moss = N.new('ShaderNodeMix')
    moss.data_type = 'RGBA'
    L.new(up.outputs[0], moss.inputs[0])
    L.new(mx.outputs[2], moss.inputs[6])
    moss.inputs[7].default_value = ak.lin('#5d7f33')
    L.new(moss.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .95
    bump = N.new('ShaderNodeBump')
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = .8
    nz.inputs['Detail'].default_value = 8.0
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    L.new(nz.outputs[0], bump.inputs['Height'])
    bump.inputs['Strength'].default_value = .5
    L.new(bump.outputs[0], p.inputs['Normal'])
    L.new(OV._hazed(nt, p.outputs[0], 120, 1500, .85), out.inputs['Surface'])
    return m


def mat_leaf(name, c0, c1):
    m, nt, N, L, out, p = OV._bsdf_mat(name)
    col, _ = OV._noise_ramp(N, L, 1.2, c0, c1, detail=4)
    L.new(col, p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .75
    L.new(OV._hazed(nt, p.outputs[0], 60, 900, .85), out.inputs['Surface'])
    return m


# ------------------------------------------------------------------ the crag
def superellipse(a, rx, ry, n=3.0):
    c, s = math.cos(a), math.sin(a)
    return (rx * math.copysign(abs(c) ** (2 / n), c), ry * math.copysign(abs(s) ** (2 / n), s))


def build_crag(coll, O, field, rnd):
    """(top object, rock object, top height (local z))."""
    cx, cy = CRAG.x, CRAG.y
    top = CRAG_TOP
    # the rock: rings from the lip down to below the land, widening, every vertex pushed about
    NA = 72
    rings = []
    yaw = math.atan2(LOOK.y, LOOK.x)
    cs, sn = math.cos(yaw), math.sin(yaw)
    prof = [rnd.uniform(-.09, .09) for _ in range(NA)]              # the same buttresses all the way down
    for i in range(NA):
        prof[i] = (prof[i - 1] + prof[i] + prof[(i + 1) % NA]) / 3
    levels = ((-.05, 1.0), (-.7, 1.05), (-2.5, 1.03), (-5, 1.08), (-8, 1.04), (-12, 1.12), (-17, 1.09), (-23, 1.2),
              (-30, 1.16), (-38, 1.3), (-47, 1.28), (-57, 1.45), (-68, 1.6), (-82, 1.9), (-98, 2.4), (-118, 3.1))
    for j, (dz, grow) in enumerate(levels):
        ring = []
        depth = j / (len(levels) - 1)
        ledge = rnd.uniform(-.05, .07)                                 # strata: each band juts or recedes
        for i in range(NA):
            a = i * 2 * math.pi / NA
            x, y = superellipse(a, CRAG_R[0], CRAG_R[1])
            jag = 1 + prof[i] * 2.2 * min(1, j / 2) + .05 * math.sin(a * 11 + j * 1.7) + rnd.uniform(-.035, .035)
            if j > 0:
                jag += ledge
            x, y = x * grow * jag, y * grow * jag
            if x < 0:                                                  # the back slumps into the hillside behind
                x *= 1 + 5.0 * depth ** 1.3
                y *= 1 + 1.2 * depth
            wx, wy = cx + x * cs - y * sn, cy + x * sn + y * cs
            z = top + dz + (rnd.uniform(-.5, .5) if j > 1 else 0)
            ring.append(V(wx, wy, z))
        rings.append(ring)
    rock_m = mat_rock()
    part = ak.loft(rings, closed=True)
    rock = OV.part_obj('CragRock', coll, part, rock_m, smooth=False)
    rock.location = O
    # the top: turf over the footprint, a little uneven, dropping to the lip at the edge
    xs = np.linspace(-CRAG_R[0] * 1.05, CRAG_R[0] * 1.05, 70)
    ys = np.linspace(-CRAG_R[1] * 1.05, CRAG_R[1] * 1.05, 52)
    nz = OV._noise2(np.random.default_rng(11), (len(ys), len(xs)), 6)
    z = np.zeros((len(ys), len(xs)), np.float32)
    col = np.zeros((len(ys), len(xs), 4), np.float32)
    keep = np.zeros((len(ys), len(xs)), bool)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            r = (abs(x / CRAG_R[0]) ** 3 + abs(y / CRAG_R[1]) ** 3) ** (1 / 3)
            keep[j, i] = r <= 1.0
            z[j, i] = (nz[j, i] - .5) * .35 * OV._sm(math.hypot(x - 7, y), 2.5, 7) - .05 * OV._sm(r, .82, 1.0) + .02 * (1 - r)
            # a worn bare patch where she stands, near the lip
            col[j, i] = (max(0.0, 1 - math.hypot(x - 10, y) / 2.6) * .8, 0, 0, 1)
    top_ob = OV.heightfield('CragTop', coll, xs, ys, z, OV.mat_ground(), V(0, 0, 0), col)
    # drop the faces outside the footprint, then place it (rotated to LOOK) on the rock
    bm = bmesh.new()
    bm.from_mesh(top_ob.data)
    kill = [v for v in bm.verts if (abs(v.co.x / CRAG_R[0]) ** 3 + abs(v.co.y / CRAG_R[1]) ** 3) ** (1 / 3) > 1.0]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(top_ob.data)
    bm.free()
    top_ob.location = O + V(cx, cy, top)
    top_ob.rotation_euler = (0, 0, yaw)
    vg = top_ob.vertex_groups.new(name='grass')
    for v in top_ob.data.vertices:
        x, y = v.co.x, v.co.y
        r = (abs(x / CRAG_R[0]) ** 3 + abs(y / CRAG_R[1]) ** 3) ** (1 / 3)
        w = OV._sm(math.hypot(x - 10, y), 1.4, 3.0) * (1 - OV._sm(r, .9, 1.0))
        if w > .02:
            vg.add([v.index], w, 'REPLACE')
    return top_ob, rock, top


def crag_point(S, along, across=0.0):
    """World point on the crag top: `along` metres out toward the lip from the centre, `across` to the side."""
    yaw = math.atan2(LOOK.y, LOOK.x)
    cs, sn = math.cos(yaw), math.sin(yaw)
    O = S['O']
    x, y = along, across
    p = O + V(CRAG.x + x * cs - y * sn, CRAG.y + x * sn + y * cs, S['crag_z'] + 3.0)
    ob = S['crag_top']
    mi = ob.matrix_world.inverted()
    ok, loc, n, i = ob.ray_cast(mi @ p, mi.to_3x3() @ V(0, 0, -1))
    if ok:
        return ob.matrix_world @ loc
    return V(p.x, p.y, O.z + S['crag_z'])


# ------------------------------------------------------------------ the path
def broadleaf(coll, rnd, base, h, name, mats):
    trunk_m, leaf_ms = mats
    mb = ak.MeshBuilder(name)
    lean = V(rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), 0)
    pts = [base + lean * (k / 4) ** 2 + V(0, 0, h * .62 * k / 4) for k in range(5)]
    mb.add(ak.tube(pts, [.32 * h / 9, .26 * h / 9, .22 * h / 9, .19 * h / 9, .16 * h / 9], ring=10, per=3), trunk_m)
    top = pts[-1]
    for k in range(rnd.randint(6, 9)):
        o = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.2, .7)) * h * .22
        r = h * rnd.uniform(.16, .24)
        p = ak.uv_sphere(top + o + V(0, 0, h * .12), (r, r, r * .72), segs=12, rings=8)
        for i, v in enumerate(p['verts']):
            p['verts'][i] = v + (v - (top + o)).normalized() * rnd.uniform(-.08, .08) * r
        mb.add(p, leaf_ms[k % len(leaf_ms)])
    return mb.build(coll)


def build_path(coll, O, field, rnd, nrnd):
    c, rad = PATCH
    xs = np.linspace(c.x - rad, c.x + rad, 120)
    ys = np.linspace(c.y - rad, c.y + rad, 120)
    nz = OV._noise2(nrnd, (len(ys), len(xs)), 8)
    z = np.zeros((len(ys), len(xs)), np.float32)
    col = np.zeros((len(ys), len(xs), 4), np.float32)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            d = trail_dist(x, y)
            z[j, i] = OV.land_z(field, x, y) + .35 + (nz[j, i] - .5) * .6 - .08 * max(0.0, 1.5 - d) / 1.5
            col[j, i] = (max(0.0, 1 - d / 1.1), 0, 0, 1)
    ob = OV.heightfield('PathGround', coll, xs, ys, z, OV.mat_ground(), O, col)
    vg = ob.vertex_groups.new(name='grass')
    k = 0
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            r = math.hypot(x - c.x, y - c.y) / rad
            w = OV._sm(trail_dist(x, y), .8, 1.6) * (1 - OV._sm(r, .85, 1.0))
            if w > .02:
                vg.add([k], w, 'REPLACE')
            k += 1
    tf = OV.tuft(coll, OV.mat_blade(), rnd, name='PathTuft')
    OV.scatter(ob, tf, 70000, 41, 1.1, .5, name='PathGrass')
    trunk_m = OV.mat_plain('JungleTrunk', '#5e4630', .9)
    leaves = [mat_leaf('JungleLeaf%d' % i, a, b) for i, (a, b) in enumerate((('#25611f', '#3f8a2a'), ('#2f7024', '#5aa034'),
                                                                               ('#1f5420', '#337a26')))]
    palm_ms = (OV.mat_plain('PathPalmTrunk', '#7a5636', .85), OV.mat_plain('PathPalmFrond', '#3f8a2a', .7))
    bush_m = OV.mat_plain('PathBush', '#2f7224', .85)
    obs = [ob]
    placed = 0
    for n in range(260):
        x = c.x + rnd.uniform(-rad, rad) * .95
        y = c.y + rnd.uniform(-rad, rad) * .95
        if math.hypot(x - c.x, y - c.y) > rad * .95:
            continue
        d = trail_dist(x, y)
        if d < 2.6:
            continue
        gz = OV.land_z(field, x, y) + .3
        base = O + V(x, y, gz)
        kind = rnd.random()
        if d < 6 and kind < .55:
            obs.append(OV.bush(coll, rnd, base, rnd.uniform(.6, 1.3), bush_m, f'PathBush{n}'))
        elif kind < .3:
            obs.append(OV.palm(coll, rnd, base, (rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0), rnd.uniform(6, 9.5), f'PathPalm{n}', palm_ms))
        elif kind < .8 and d > 4:
            obs.append(broadleaf(coll, rnd, base, rnd.uniform(7, 13), f'PathTree{n}', (trunk_m, leaves)))
        else:
            obs.append(OV.bush(coll, rnd, base, rnd.uniform(.8, 1.8), bush_m, f'PathBush{n}'))
        placed += 1
    return obs


def clear_canopy(S, c, r):
    """Remove the far-off canopy's blobs where the human-scale patch is."""
    ob = S['canopy']
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    O = S['O']
    kill = [v for v in bm.verts if math.hypot(v.co.x - c.x, v.co.y - c.y) < r]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()


def build(coll, S):
    """Add the crag and the path to an overlook set S (from overlook.build)."""
    O = S['O']
    rnd = random.Random(77)
    nrnd = np.random.default_rng(77)
    field = S['field']
    clear_canopy(S, PATCH[0], PATCH[1] + 8)
    clear_canopy(S, CRAG, 48)
    S['crag_top'], S['crag_rock'], S['crag_z'] = build_crag(coll, O, field, rnd)
    tf = OV.tuft(coll, OV.mat_blade(), rnd, name='CragTuft')
    OV.scatter(S['crag_top'], tf, 5500, 51, 1.0, .45, name='CragGrass')
    rock_m = bpy.data.materials['CragRock']
    S['crag_rocks'] = []
    for k, (al, ac, r) in enumerate(((11.0, -5.5, .7), (11.6, 4.2, .5), (-4, 6.5, 1.1), (-8, -5.0, .9), (2.5, -7.4, .6))):
        p = crag_point(dict(O=O, crag_top=S['crag_top'], crag_z=S['crag_z']), al, ac)
        S['crag_rocks'].append(OV.rock(coll, rock_m, rnd, p + V(0, 0, -r * .25), r, f'CragStone{k}'))
    bush_m = OV.mat_plain('CragBush', '#3a7a2a', .85)
    for k, (al, ac, r) in enumerate(((-6, -6.5, 1.3), (-9.5, 3.5, 1.6), (0, 7.8, 1.0))):
        p = crag_point(dict(O=O, crag_top=S['crag_top'], crag_z=S['crag_z']), al, ac)
        OV.bush(coll, rnd, p + V(0, 0, -.25), r, bush_m, f'CragBushes{k}')
    S['path_obs'] = build_path(coll, O, field, rnd, nrnd)
    # the valley's west wall as jungle: the crag joins the trail along it, the trail runs into the skull
    import jungle as JG
    JG.build(coll, S)
    S2 = dict(O=O, crag_top=S['crag_top'], crag_z=S['crag_z'])
    S['jungle'] += JG.plant_crag_top(coll, S, S['jungle_protos'], rnd, lambda al, ac: crag_point(S2, al, ac))
    OV.scatter(S['crag_top'], S['jungle_protos']['cover'], 1800, 52, .9, .5, name='CragFerns')
    return S


def path_z(S, x, y):
    """Ground height (world) of the path patch at local (x, y)."""
    ob = S['path_obs'][0]
    O = S['O']
    mi = ob.matrix_world.inverted()
    ok, loc, n, i = ob.ray_cast(mi @ (O + V(x, y, 200)), V(0, 0, -1))
    return (ob.matrix_world @ loc).z if ok else O.z + OV.land_z(S['field'], x, y)


# ------------------------------------------------------------------ test stills
if __name__ == '__main__':
    argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    ak.reset()
    ak.setup_render(1280, 720, samples=24)
    sc = bpy.context.scene
    sc.view_settings.view_transform = 'AgX'
    try:
        sc.view_settings.look = 'AgX - Medium High Contrast'
    except TypeError:
        pass
    O = V(0, 0, 0)
    coll = ak.collection('Overlook')
    S = OV.build(coll, O)
    build(coll, S)
    cam = ak.camera('Cam', (0, 0, 0), (0, 0, 0), lens=24)
    cam.data.clip_end = 5000
    sc.camera = cam
    S2 = dict(O=O, crag_top=S['crag_top'], crag_z=S['crag_z'])
    stand = crag_point(S2, 10.0, 0)
    p0, d0 = trail_at(.45)
    gz = path_z(S, p0.x, p0.y)
    shots = {
        'top': (stand - LOOK * 4.5 + V(0, 0, 1.6), stand + LOOK * 30 + V(0, 0, -8), 30),
        'front': (stand + LOOK * 3.2 + V(0, 0, 1.4), stand + V(0, 0, 1.3), 35),
        'path': (V(p0.x, p0.y, gz) - d0 * 4 + V(0, 0, 1.6), V(p0.x, p0.y, gz) + d0 * 8 + V(0, 0, 1.0), 30),
        'wide': (V(p0.x, p0.y, gz) - d0 * 120 + V(-60, 0, 90), stand, 28),
        'down': (stand - LOOK * 2.5 + V(0, 0, 1.7), V(p0.x, p0.y, gz), 30),
        'pull': (V(p0.x, p0.y, gz) - d0 * 60 + V(30, -40, 70), stand + V(0, 0, -20), 24),
        'trail': (stand + V(-6, 4, 2.2), V(-60, 660, 0), 26),
        'behind': (stand - LOOK * 1.5 + V(0, 0, 1.6), stand + LOOK * 22 + V(0, 0, -4), 38),
        'face': (stand + LOOK * 3.0 + V(0, 0, 1.5), stand + V(0, 0, 1.3), 38),
        'final': (stand - LOOK * 8 + V(-2, -3, 3.5), V(-20, 640, -10), 30),
        'far': (V(-58, 342, 14), stand + V(0, 0, -20), 30),
        'map': (V(-120, 470, 700), V(-120, 471, 0), 18),
        'cr4': (stand + V(-26, -14, 30), V(-120, 520, 0), 22),
        'cr5': (stand + V(-34, -6, 24), V(-125, 480, 8), 22),
        'cr6': (stand + V(-20, -22, 40), V(-110, 520, -10), 20),
        'cr1': (stand - V(.55, .83, 0) * 12 + V(0, 0, 9), stand.lerp(V(-58, 656, 0), .35) + V(0, 0, -6), 26),
        'cr2': (stand - V(.3, .95, 0) * 20 + V(-6, 0, 18), stand.lerp(V(-58, 656, 0), .4) + V(0, 0, -10), 24),
        'cr3': (stand + V(-14, -16, 26), stand.lerp(V(-58, 656, 0), .45) + V(0, 0, -12), 22),
    }
    print('CRAG top z', S['crag_z'], 'stand', tuple(round(v, 1) for v in stand), 'path', tuple(round(v, 1) for v in p0), round(gz, 1), flush=True)
    out = argv[argv.index('--still') + 1] if '--still' in argv else os.path.join(HERE, 'renders', 'crag')
    names = argv[argv.index('--shots') + 1].split(',') if '--shots' in argv else list(shots)
    for n in names:
        loc, tgt, lens = shots[n]
        cam.location = loc
        ak.look_at(cam, tgt)
        cam.data.lens = lens
        OV.flow(S, 0)
        sc.render.filepath = f'{out}_{n}.png'
        bpy.ops.render.render(write_still=True)
        print('STILL', n, flush=True)
