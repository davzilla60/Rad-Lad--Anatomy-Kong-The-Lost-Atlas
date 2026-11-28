"""The Fossil Falls overlook (tutorial Scenes 7-8): a grassy ridge where the tutorial
path comes out, and the view from it across Fossil Falls, an island grown over the
remains of one colossal giant.

  build(coll, origin) -> dict of the set's parts; everything is placed relative to `origin`
  blender --background --python sets/overlook.py -- [--still out.png]   a test render on its own

Local frame: the characters stand near (0, 0, 0) on the ridge, looking out along +Y.
  the ridge        x -34..34, y -26..9; flat-ish near the middle, the path crossing it
                   from behind left and running down off the front right edge
  the valley       below and beyond (y 9..1100), floor about 70 m down, hills either side
  the giant        lying face up along the valley, head away from us: a buried spine
                   down the valley floor, ribs arching out of the hills either side, and
                   at the far end the skull, mossy on top, waterfalls pouring from its eye
                   sockets into the lake at its chin ("the Falls")
Far things fade into a warm haze (a mix toward the sky colour by distance), as in the
game's painted backdrops. The sky is the world shader plus a few cloud cards.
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
import akcore as ak          # noqa: E402

V = lambda *a: Vector(a)
HAZE = '#cfe3ee'             # the far air
SKY_TOP, SKY_LOW = '#3d86d6', '#cbe6f6'
SUN_DIR = V(-.42, .62, -.66).normalized()     # light travels this way: from behind the camera, left, high
SKULL_C = V(0, 760, 20)       # the skull's centre (local)
SKULL_R = 120.0
LAKE_Z = -64.0
GROW = lambda v: (v.x, v.z, -v.y)    # hair instances line the object's +Y up with the hair
PATH = [V(-30, -22, 0), V(-14, -10, 0), V(-4, -2.5, 0), V(1.5, 1.2, 0), V(6.5, 5.5, 0), V(10, 9.5, 0)]


# ------------------------------------------------------------------ noise
def _noise2(rnd, shape, cell, octaves=5, gain=.5):
    """Smooth value noise on a grid of `shape`, about `cell` samples per feature."""
    h, w = shape
    out = np.zeros(shape, np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = max(1.0, cell / 2 ** o)
        gh, gw = int(h / c) + 3, int(w / c) + 3
        g = rnd.random((gh, gw)).astype(np.float32)
        ys = np.linspace(0, gh - 3, h)
        xs = np.linspace(0, gw - 3, w)
        y0, x0 = np.floor(ys).astype(int), np.floor(xs).astype(int)
        fy, fx = (ys - y0)[:, None], (xs - x0)[None, :]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        a = g[y0][:, x0]
        b = g[y0][:, x0 + 1]
        c_ = g[y0 + 1][:, x0]
        d = g[y0 + 1][:, x0 + 1]
        out += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c_ * (1 - fx) + d * fx) * fy)
        tot += amp
        amp *= gain
    return out / tot


def _smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _sm(x, a, b):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def path_dist(x, y):
    """Distance (m) from (x, y) to the path's centre line."""
    best = 1e9
    for a, b in zip(PATH, PATH[1:]):
        ab = b - a
        ab.z = 0
        L2 = ab.length_squared
        k = max(0.0, min(1.0, ((x - a.x) * ab.x + (y - a.y) * ab.y) / L2))
        dx, dy = x - (a.x + ab.x * k), y - (a.y + ab.y * k)
        best = min(best, math.hypot(dx, dy))
    return best


# ------------------------------------------------------------------ materials
def _bsdf_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    p = nt.nodes.new('ShaderNodeBsdfPrincipled')
    return m, nt, nt.nodes, nt.links, out, p


def _hazed(nt, shader, near, far, amount=1.0, col=HAZE):
    """Mix `shader` toward the sky's colour with distance from the camera."""
    N, L = nt.nodes, nt.links
    cam = N.new('ShaderNodeCameraData')
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = near, far
    mr.inputs['To Max'].default_value = amount
    mr.interpolation_type = 'SMOOTHSTEP'
    L.new(cam.outputs['View Distance'], mr.inputs['Value'])
    em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = ak.lin(col)
    em.inputs['Strength'].default_value = 1.0
    mx = N.new('ShaderNodeMixShader')
    L.new(mr.outputs[0], mx.inputs[0])
    L.new(shader, mx.inputs[1])
    L.new(em.outputs[0], mx.inputs[2])
    return mx.outputs[0]


def _noise_ramp(N, L, scale, c0, c1, detail=5.0, coord='Object', lo=.3, hi=.7):
    tc = N.new('ShaderNodeTexCoord')
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = detail
    L.new(tc.outputs[coord], nz.inputs['Vector'])
    r = N.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = lo, hi
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = ak.lin(c0), ak.lin(c1)
    L.new(nz.outputs[0], r.inputs['Fac'])
    return r.outputs[0], nz


def mat_ground():
    """Ridge turf: two greens mottled, the path's packed earth from the vertex colour (R)."""
    m, nt, N, L, out, p = _bsdf_mat('OverlookGround')
    grass, _ = _noise_ramp(N, L, .35, '#4f8f2c', '#7cb83e')
    dirt, _ = _noise_ramp(N, L, 1.6, '#8a5a32', '#b07a46')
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
    L.new(grass, mix.inputs[6])
    L.new(dirt, mix.inputs[7])
    L.new(mix.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .92
    L.new(_hazed(nt, p.outputs[0], 60, 900, .9), out.inputs['Surface'])
    return m


def mat_land():
    """The valley's jungle slopes from far off: greens, a little rock where it is steep."""
    m, nt, N, L, out, p = _bsdf_mat('OverlookLand')
    green, _ = _noise_ramp(N, L, .012, '#2f6e2a', '#5f9a34', detail=6)
    geo = N.new('ShaderNodeNewGeometry')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(geo.outputs['Normal'], sep.inputs[0])
    steep = N.new('ShaderNodeMapRange')
    steep.inputs['From Min'].default_value, steep.inputs['From Max'].default_value = .78, .55
    L.new(sep.outputs[2], steep.inputs['Value'])
    mix = N.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    L.new(steep.outputs[0], mix.inputs[0])
    L.new(green, mix.inputs[6])
    mix.inputs[7].default_value = ak.lin('#8c7a62')
    L.new(mix.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = 1.0
    L.new(_hazed(nt, p.outputs[0], 90, 1500, .88), out.inputs['Surface'])
    return m


def mat_bone(name='FossilBone', moss_amt=.55, haze=(120, 1600, .82)):
    """Old bone: warm ivory, darker in the grain, moss on what faces up."""
    m, nt, N, L, out, p = _bsdf_mat(name)
    bone, _ = _noise_ramp(N, L, .05, '#bfae8c', '#efe4c8', detail=6)
    moss, _ = _noise_ramp(N, L, .09, '#3d7a2c', '#6fa83a', detail=4)
    geo = N.new('ShaderNodeNewGeometry')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(geo.outputs['Normal'], sep.inputs[0])
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = .03
    nz.inputs['Detail'].default_value = 4
    add = N.new('ShaderNodeMath')
    add.operation = 'MULTIPLY_ADD'
    L.new(nz.outputs[0], add.inputs[0])
    add.inputs[1].default_value = .7
    L.new(sep.outputs[2], add.inputs[2])
    up = N.new('ShaderNodeMapRange')
    up.inputs['From Min'].default_value, up.inputs['From Max'].default_value = 1.05 - moss_amt * .5, 1.25 - moss_amt * .5
    L.new(add.outputs[0], up.inputs['Value'])
    mix = N.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    L.new(up.outputs[0], mix.inputs[0])
    L.new(bone, mix.inputs[6])
    L.new(moss, mix.inputs[7])
    L.new(mix.outputs[2], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .8
    L.new(_hazed(nt, p.outputs[0], *haze), out.inputs['Surface'])
    return m


def mat_dark(name, col='#1d1a16'):
    m, nt, N, L, out, p = _bsdf_mat(name)
    p.inputs['Base Color'].default_value = ak.lin(col)
    p.inputs['Roughness'].default_value = 1.0
    L.new(_hazed(nt, p.outputs[0], 150, 1700, .7), out.inputs['Surface'])
    return m


def mat_water(name='FallsLake'):
    m, nt, N, L, out, p = _bsdf_mat(name)
    p.inputs['Base Color'].default_value = ak.lin('#3c8fb0')
    p.inputs['Roughness'].default_value = .08
    p.inputs['Coat Weight'].default_value = .4 if 'Coat Weight' in p.inputs else 0
    L.new(_hazed(nt, p.outputs[0], 150, 1600, .75), out.inputs['Surface'])
    return m


def mat_fall():
    """Falling water: white streaks that run down (value 'Flow' moves them, set per frame)."""
    m = bpy.data.materials.new('FallsWater')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial')
    flow = N.new('ShaderNodeValue')
    flow.name = 'Flow'
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['UV'], sep.inputs[0])
    vadd = N.new('ShaderNodeMath')
    vadd.operation = 'ADD'
    L.new(sep.outputs[1], vadd.inputs[0])
    L.new(flow.outputs[0], vadd.inputs[1])
    comb = N.new('ShaderNodeCombineXYZ')
    mulx = N.new('ShaderNodeMath')
    mulx.operation = 'MULTIPLY'
    L.new(sep.outputs[0], mulx.inputs[0])
    mulx.inputs[1].default_value = 9.0
    L.new(mulx.outputs[0], comb.inputs[0])
    L.new(vadd.outputs[0], comb.inputs[1])
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 2.2
    nz.inputs['Detail'].default_value = 3
    L.new(comb.outputs[0], nz.inputs['Vector'])
    ramp = N.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = .38, .62
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = ak.lin('#7fc2dc'), ak.lin('#ffffff')
    L.new(nz.outputs[0], ramp.inputs['Fac'])
    em = N.new('ShaderNodeEmission')
    L.new(ramp.outputs[0], em.inputs['Color'])
    em.inputs['Strength'].default_value = 1.25
    # thin at the edges of the sheet
    edge = N.new('ShaderNodeMath')
    edge.operation = 'PINGPONG'
    L.new(sep.outputs[0], edge.inputs[0])
    edge.inputs[1].default_value = .5
    ew = N.new('ShaderNodeMapRange')
    ew.inputs['From Min'].default_value, ew.inputs['From Max'].default_value = 0.0, .18
    L.new(edge.outputs[0], ew.inputs['Value'])
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    L.new(ew.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(_hazed(nt, em.outputs[0], 200, 1800, .6), mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    _blend(m)
    return m, flow


def mat_soft(name, col, alpha_scale=1.0, strength=1.0):
    """A soft round puff (mist, clouds): emission fading out from the card's centre."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputMaterial')
    tc = N.new('ShaderNodeTexCoord')
    sub = N.new('ShaderNodeVectorMath')
    sub.operation = 'SUBTRACT'
    L.new(tc.outputs['UV'], sub.inputs[0])
    sub.inputs[1].default_value = (.5, .5, 0)
    ln = N.new('ShaderNodeVectorMath')
    ln.operation = 'LENGTH'
    L.new(sub.outputs[0], ln.inputs[0])
    nz = N.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 4.0
    nz.inputs['Detail'].default_value = 4
    L.new(tc.outputs['UV'], nz.inputs['Vector'])
    wob = N.new('ShaderNodeMath')
    wob.operation = 'MULTIPLY_ADD'
    L.new(nz.outputs[0], wob.inputs[0])
    wob.inputs[1].default_value = .22
    L.new(ln.outputs[1], wob.inputs[2])
    fall = N.new('ShaderNodeMapRange')
    fall.inputs['From Min'].default_value, fall.inputs['From Max'].default_value = .5, .2
    fall.inputs['To Max'].default_value = alpha_scale
    L.new(wob.outputs[0], fall.inputs['Value'])
    em = N.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = ak.lin(col)
    em.inputs['Strength'].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent')
    mx = N.new('ShaderNodeMixShader')
    L.new(fall.outputs[0], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1])
    L.new(em.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], out.inputs['Surface'])
    _blend(m)
    return m


def _blend(m):
    for attr, val in (('surface_render_method', 'BLENDED'), ('blend_method', 'BLEND')):
        if hasattr(m, attr):
            try:
                setattr(m, attr, val)
            except Exception:
                pass
    if hasattr(m, 'use_transparency_overlap'):
        m.use_transparency_overlap = False


def mat_plain(name, col, rough=.7, haze=(40, 900, .8)):
    m, nt, N, L, out, p = _bsdf_mat(name)
    p.inputs['Base Color'].default_value = ak.lin(col)
    p.inputs['Roughness'].default_value = rough
    L.new(_hazed(nt, p.outputs[0], *haze), out.inputs['Surface'])
    return m


def mat_blade():
    """Grass blades: dark at the root, bright at the tip (the blade's own Z)."""
    m, nt, N, L, out, p = _bsdf_mat('GrassBlade')
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Generated'], sep.inputs[0])
    r = N.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = ak.lin('#2f6a1e'), ak.lin('#9ccf4a')
    L.new(sep.outputs[2], r.inputs['Fac'])
    L.new(r.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = .7
    p.inputs['Subsurface Weight'].default_value = .0
    L.new(_hazed(nt, p.outputs[0], 40, 400, .8), out.inputs['Surface'])
    return m


# ------------------------------------------------------------------ geometry helpers
def heightfield(name, coll, xs, ys, z, mat, origin, colors=None):
    """A grid mesh over xs x ys with heights z[iy, ix]."""
    nx, ny = len(xs), len(ys)
    X, Y = np.meshgrid(xs, ys)
    verts = np.stack([X + origin.x, Y + origin.y, z + origin.z], -1).reshape(-1, 3)
    idx = np.arange(nx * ny).reshape(ny, nx)
    a, b = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel()
    c, d = idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
    faces = np.stack([a, b, c, d], -1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set('co', verts.astype(np.float32).ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set('vertex_index', faces.astype(np.int32).ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set('loop_start', np.arange(0, faces.size, 4, dtype=np.int32))
    me.polygons.foreach_set('loop_total', np.full(len(faces), 4, np.int32))
    me.update(calc_edges=True)
    me.validate()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.materials.append(mat)
    if colors is not None:
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        ca.data.foreach_set('color', colors.astype(np.float32).reshape(-1, 4).ravel())
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def part_obj(name, coll, part, mat, smooth=True):
    mb = ak.MeshBuilder(name)
    mb.add(part, mat)
    return mb.build(coll, smooth=smooth)


def card(name, coll, w, h, mat, loc, face_to=None, rot=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='UVMap')
    for li, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[li].uv = (u, v)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.location = loc
    if face_to is not None:
        d = Vector(face_to) - Vector(loc)
        d.z = 0
        ob.rotation_euler = (0, 0, math.atan2(d.x, -d.y) if d.length else 0)
    if rot is not None:
        ob.rotation_euler = rot
    ob.visible_shadow = False
    return ob


# ------------------------------------------------------------------ the ridge
def ridge_height(x, y, n):
    """z of the ridge at local (x, y); n: a noise value 0..1 there."""
    z = (n - .5) * .5 * _sm(math.hypot(x, y), 3.0, 10.0)     # level where they stand
    z += -.05 * max(0.0, 3 - path_dist(x, y)) / 3            # the path is a little worn in
    back = _sm(-y, 6, 26) * 2.2 + _sm(abs(x), 14, 34) * 2.6   # rising a little behind and to the sides
    z += back
    lip = _sm(y, 3.5, 9.0)                                    # the edge: the land falls away
    z -= lip * lip * 10.0
    # where the path goes down, the edge is a slope, not a drop
    dp = path_dist(x, y)
    if y > 2:
        z = z * (1 - math.exp(-(dp / 3.5) ** 2) * .6) - math.exp(-(dp / 3.5) ** 2) * (y - 2) * .35 * (1 - lip * .4)
    return z


def build_ridge(coll, O, rnd):
    xs = np.linspace(-34, 34, 137)
    ys = np.linspace(-26, 9, 71)
    nz = _noise2(rnd, (len(ys), len(xs)), 9)
    z = np.zeros((len(ys), len(xs)), np.float32)
    col = np.zeros((len(ys), len(xs), 4), np.float32)
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            z[j, i] = ridge_height(x, y, nz[j, i])
            d = path_dist(x, y)
            col[j, i] = (max(0.0, 1 - d / 1.25), 0, 0, 1)
    ob = heightfield('RidgeGround', coll, xs, ys, z, mat_ground(), O, col)
    # grass density: none on the path or on the drop
    vg = ob.vertex_groups.new(name='grass')
    w = []
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            d = path_dist(x, y)
            w.append(float(_sm(d, .9, 1.8) * (1 - _sm(y, 6.5, 8.5))))
    for k, val in enumerate(w):
        if val > .02:
            vg.add([k], val, 'REPLACE')
    return ob


def tuft(coll, mat, rnd, name='GrassTuft'):
    """One clump of 9 curved blades, about 0.3 m tall (for the grass particles)."""
    verts, faces = [], []
    for b in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        lean = rnd.uniform(.15, .55)
        h = rnd.uniform(.18, .34)
        wdt = rnd.uniform(.012, .02)
        ox, oy = rnd.uniform(-.04, .04), rnd.uniform(-.04, .04)
        d = V(math.cos(a), math.sin(a), 0)
        s = V(-d.y, d.x, 0)
        base = len(verts)
        segs = 4
        for k in range(segs + 1):
            t = k / segs
            c = V(ox, oy, 0) + d * (lean * h * t * t) + V(0, 0, h * t)
            ww = wdt * (1 - t * .92)
            verts += [c - s * ww, c + s * ww]
        for k in range(segs):
            i0 = base + 2 * k
            faces.append((i0, i0 + 1, i0 + 3, i0 + 2))
    me = bpy.data.meshes.new(name)
    me.from_pydata([GROW(v) for v in verts], [], faces)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob.hide_render = True                       # only its instances show
    ob.location = (0, 0, -500)
    return ob


def flower(coll, rnd, col, name):
    stem = ak.tube([V(0, 0, 0), V(.01, 0, .12), V(0, 0, .22)], [.004, .004, .003], ring=5, per=2)
    mb = ak.MeshBuilder(name)
    mb.add(stem, mat_plain(name + 'Stem', '#3f7a24'))
    petal_m = mat_plain(name + 'Petal', col, .6)
    for k in range(5):
        a = k * 2 * math.pi / 5
        p = ak.uv_sphere(V(math.cos(a) * .028, math.sin(a) * .028, .225), (.026, .018, .006), segs=8, rings=5)
        mb.add(p, petal_m)
    mb.add(ak.uv_sphere(V(0, 0, .228), .012, segs=8, rings=5), mat_plain(name + 'Eye', '#ffd23a', .5))
    for i, v in enumerate(mb.verts):
        mb.verts[i] = Vector(GROW(v))               # as the grass
    ob = mb.build(coll)
    ob.hide_render = True
    ob.location = (0, 0, -500)
    return ob


def scatter(ground, inst, count, seed, size, size_rand=.4, group='grass', name='Grass'):
    ps = ground.modifiers.new(name, 'PARTICLE_SYSTEM').particle_system
    st = ps.settings
    st.type = 'HAIR'
    st.use_advanced_hair = True
    st.count = count
    st.hair_length = 1.0
    st.render_type = 'OBJECT'
    st.instance_object = inst
    st.particle_size = size
    st.size_random = size_rand
    st.use_rotations = True
    st.rotation_mode = 'NOR'
    st.phase_factor_random = 2.0
    st.use_emit_random = True
    st.distribution = 'RAND'
    ps.seed = seed
    ps.vertex_group_density = group
    st.display_percentage = 5
    return ps


def rock(coll, mat, rnd, c, r, name):
    p = ak.uv_sphere(V(0, 0, 0), (r * rnd.uniform(.9, 1.3), r * rnd.uniform(.8, 1.1), r * rnd.uniform(.55, .8)), segs=14, rings=9)
    for i, v in enumerate(p['verts']):
        p['verts'][i] = v * (1 + rnd.uniform(-.13, .13))
    ob = part_obj(name, coll, p, mat)
    ob.location = c
    ob.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
    return ob


def palm(coll, rnd, base, lean_dir, h, name, mats):
    trunk_m, frond_m = mats
    d = Vector(lean_dir).normalized()
    pts = [base + d * (h * .35 * (k / 5) ** 2) + V(0, 0, h * k / 5) for k in range(6)]
    radii = [.24, .2, .17, .15, .14, .13]
    mb = ak.MeshBuilder(name)
    mb.add(ak.tube(pts, radii, ring=12, per=4), trunk_m)
    # rings of bark
    for k in range(1, 16):
        s = k / 16
        i = min(4, int(s * 5))
        t = s * 5 - i
        c = pts[i].lerp(pts[i + 1], t)
        mb.add(ak.loop_tube([c + V(math.cos(a) * (radii[i] + .02), math.sin(a) * (radii[i] + .02), 0)
                             for a in np.linspace(0, 2 * math.pi, 12, endpoint=False)], .025, ring=5), trunk_m)
    top = pts[-1]
    for k in range(9):
        a = k * 2 * math.pi / 9 + rnd.uniform(-.2, .2)
        out = V(math.cos(a), math.sin(a), 0)
        side = V(-out.y, out.x, 0)
        L = rnd.uniform(2.2, 3.0)
        droop = rnd.uniform(.9, 1.5)
        rings = []
        for j in range(9):
            t = j / 8
            c = top + out * (L * t) + V(0, 0, .5 * math.sin(t * math.pi * .8) - droop * t * t)
            w = .38 * math.sin(math.pi * min(1, t * 1.15 + .05)) + .02
            rings.append([c - side * w + V(0, 0, -.06 * w), c, c + side * w + V(0, 0, -.06 * w)])
        verts, faces = [], []
        for j, r_ in enumerate(rings):
            verts += r_
        for j in range(8):
            a0 = j * 3
            faces += [(a0, a0 + 1, a0 + 4, a0 + 3), (a0 + 1, a0 + 2, a0 + 5, a0 + 4)]
        mb.add(dict(verts=verts, faces=faces), frond_m)
    mb.add(ak.uv_sphere(top + V(0, 0, -.12), .2, segs=10, rings=6), trunk_m)
    return mb.build(coll)


def bush(coll, rnd, c, r, mat, name):
    mb = ak.MeshBuilder(name)
    for k in range(5):
        o = V(rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0, .6)) * r * .6
        rr = r * rnd.uniform(.5, .8)
        p = ak.uv_sphere(c + o + V(0, 0, rr * .5), (rr, rr, rr * .8), segs=14, rings=9)
        for i, v in enumerate(p['verts']):
            p['verts'][i] = v + (v - (c + o)).normalized() * rnd.uniform(-.05, .05) * rr
        mb.add(p, mat)
    return mb.build(coll)


def signpost(coll, at, yaw_deg, mats):
    wood, bone = mats
    mb = ak.MeshBuilder('Signpost')
    mb.add(ak.rounded_box(V(0, 0, .75), (.12, .12, 1.5), r=.03), wood)
    # the arrow board, pointing along local +X
    verts = [V(-.45, -.04, 1.15), V(.35, -.04, 1.15), V(.55, -.04, 1.33), V(.35, -.04, 1.51), V(-.45, -.04, 1.51),
             V(-.45, .04, 1.15), V(.35, .04, 1.15), V(.55, .04, 1.33), V(.35, .04, 1.51), V(-.45, .04, 1.51)]
    faces = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)]
    mb.add(dict(verts=verts, faces=faces), wood)
    # a bone painted on it, facing both ways
    for y in (-.05, .05):
        mb.add(ak.tube([V(-.25, y, 1.33), V(.22, y, 1.33)], [.03, .03], ring=8, per=1), bone)
        for x in (-.27, .24):
            for dz in (-.035, .035):
                mb.add(ak.uv_sphere(V(x, y, 1.33 + dz), .04, segs=8, rings=6), bone)
    ob = mb.build(coll, smooth=False)
    ob.location = at
    ob.rotation_euler = (0, 0, math.radians(yaw_deg))
    return ob


# ------------------------------------------------------------------ the valley and the giant
def land_height(X, Y, rnd):
    """The valley floor and hills, local metres."""
    nz = _noise2(rnd, X.shape, 7, octaves=6)
    nz2 = _noise2(rnd, X.shape, 22, octaves=3)
    # the valley runs along +Y; it widens toward the skull
    width = 70 + Y * .12
    valley = _smooth(np.abs(X + 12 * np.sin(Y / 160)), width * .5, width * 1.9)
    z = -72 + valley * (60 + 70 * nz2) + (nz - .5) * 26
    # near the ridge the land climbs up to meet it
    near = 1 - _smooth(Y, 6, 120)
    z = z * (1 - near) + near * (-14 - (Y - 6) * .55 + (nz - .5) * 6)
    # far hills ring the skull
    z += _smooth(Y, 900, 1150) * 140
    return z


def build_land(coll, O, rnd):
    xs = np.concatenate([np.linspace(-900, -200, 30), np.linspace(-195, 195, 80), np.linspace(200, 900, 30)])
    ys = np.concatenate([np.linspace(6, 60, 28), np.linspace(64, 1200, 120)])
    X, Y = np.meshgrid(xs, ys)
    z = land_height(X, Y, rnd)
    # bury the skull's chin in the lake: flatten the basin in front of it
    basin = np.exp(-(((X) / 170) ** 2 + ((Y - (SKULL_C.y - 150)) / 110) ** 2))
    z = z * (1 - basin) + basin * (LAKE_Z - 6)
    return heightfield('ValleyLand', coll, xs, ys, z.astype(np.float32), mat_land(), O), (xs, ys, z)


def land_z(field, x, y):
    xs, ys, z = field
    i = int(np.clip(np.searchsorted(xs, x) - 1, 0, len(xs) - 2))
    j = int(np.clip(np.searchsorted(ys, y) - 1, 0, len(ys) - 2))
    tx = (x - xs[i]) / (xs[i + 1] - xs[i])
    ty = (y - ys[j]) / (ys[j + 1] - ys[j])
    a = z[j, i] * (1 - tx) + z[j, i + 1] * tx
    b = z[j + 1, i] * (1 - tx) + z[j + 1, i + 1] * tx
    return float(a * (1 - ty) + b * ty)


def vertebra(c, s, yaw=0.0):
    """One huge vertebra lying in the valley: body, arch, spine and two wings. s: body radius."""
    R = Matrix.Rotation(yaw, 3, 'Z')
    parts = [ak.uv_sphere(c, (s * 1.1, s * .75, s * .8), segs=20, rings=12, axis=(0, 1, 0))]
    parts.append(ak.tube([c + R @ V(0, 0, s * .5), c + R @ V(0, .1 * s, s * 1.5), c + R @ V(0, -.3 * s, s * 2.3)],
                         [s * .38, s * .3, s * .16], ring=12, per=3))
    for sd in (-1, 1):
        parts.append(ak.tube([c + R @ V(sd * s * .7, 0, s * .55), c + R @ V(sd * s * 1.7, .1 * s, s * .9),
                              c + R @ V(sd * s * 2.4, .2 * s, s * .7)], [s * .3, s * .24, s * .14], ring=10, per=3))
    return ak.merge_parts(*parts)


def rib(base, side, span, rise, lean, r, broken=1.0):
    """A rib rising out of a hillside and curving up and in over the valley, as a ribcage
    would over a giant lying on its back (side = -1 left, +1 right). The tip ends short
    (`broken` of the full arc): they never meet. Flattened like a real rib."""
    pts, radii = [], []
    n = 10
    for k in range(n + 1):
        t = k / n * broken
        ang = t * math.pi * .62
        x = -side * (1 - math.cos(ang)) * span
        z = math.sin(ang) * rise
        y = lean * t * span * .25
        pts.append(base + V(x, y, z))
        radii.append((r * (1.0 - .45 * t), r * .55 * (1.0 - .35 * t)))
    up = [V(0, 1, 0)] * len(pts)
    return ak.tube(pts, radii, ring=14, per=4, up=up)


def skull_part(rnd):
    """The skull as one deformed sphere, facing -Y (toward the ridge), with sockets cut by booleans later."""
    p = ak.uv_sphere(V(0, 0, 0), 1.0, segs=80, rings=56)
    out = []
    for v in p['verts']:
        x, y, z = v.x, v.y, v.z
        y *= 1.18                                            # longer front to back
        front = _sm(-y, .2, 1.0)                             # 0 at the back, 1 at the face
        if z < .05:                                          # below the brow: the face narrows, the cranium doesn't
            k = _sm(-z, .05, .95) * front
            x *= 1 - .34 * k
        if z < -.35:                                         # the upper jaw: a narrower, rounded muzzle
            k = _sm(-z, .35, .95)
            x *= 1 - .22 * k
            y = y * (1 - .3 * k * (1 - front)) - .06 * k * front
        if -.2 < z < .25 and abs(x) > .7:                    # the temples, a little hollow
            x *= .96
        if y < -.8:                                          # a flatter face
            y = -.8 - (-y - .8) * .4
        if z > .25:                                          # the dome, high
            z = .25 + (z - .25) * 1.1
        bump = 1 + (rnd.random() - .5) * .01
        out.append(V(x, y, z) * bump)
    p['verts'] = out
    return p


def squircle(c, r, rot=None, p=.45):
    """A closed, rounded-box-like blob (a sphere pushed out toward its box)."""
    sp = ak.uv_sphere(V(0, 0, 0), 1.0, segs=32, rings=20)
    out = []
    for v in sp['verts']:
        q = V(*(math.copysign(abs(a) ** p, a) for a in v))
        q = V(q.x * r[0], q.y * r[1], q.z * r[2])
        out.append(c + (rot @ q if rot is not None else q))
    sp['verts'] = out
    return sp


def cutter(coll, c, r, name, mat):
    ob = part_obj(name, coll, ak.uv_sphere(c, r, segs=24, rings=14), mat)
    ob.hide_render = True
    ob.hide_viewport = True
    return ob


def build_skull(coll, O, mats):
    bone, dark = mats
    rnd = random.Random(11)
    p = skull_part(rnd)
    s = SKULL_R
    for i, v in enumerate(p['verts']):
        p['verts'][i] = SKULL_C + v * s
    sk = part_obj('GiantSkull', coll, p, bone)
    sk.location = O
    # sockets, the nose, deep and dark
    cuts = []
    for sd in (-1, 1):
        box = squircle(SKULL_C + V(sd * .32, -.92, -.03) * s, (.21 * s, .35 * s, .18 * s),
                       Matrix.Rotation(sd * math.radians(-10), 3, 'Y'))
        c = part_obj(f'SocketCut{sd}', coll, box, dark)
        c.hide_render = c.hide_viewport = True
        cuts.append(c)
    for sd in (-1, 1):                                       # the nose: an upside-down heart
        cuts.append(cutter(coll, SKULL_C + V(sd * .055, -.92, -.33) * s, (.075 * s, .3 * s, .13 * s), f'NoseCut{sd}', dark))
    for c in cuts:
        c.location = O
        mod = sk.modifiers.new(c.name, 'BOOLEAN')
        mod.operation = 'DIFFERENCE'
        mod.object = c
        mod.solver = 'EXACT'
        if hasattr(mod, 'material_mode'):
            mod.material_mode = 'TRANSFER'
    bpy.context.view_layer.objects.active = sk
    for mname in [m.name for m in sk.modifiers]:
        bpy.ops.object.modifier_apply(modifier=mname)
    for c in cuts:
        bpy.data.objects.remove(c)
    # brow ridges and cheekbones
    mb = ak.MeshBuilder('SkullBrows')
    for sd in (-1, 1):
        brow = [SKULL_C + V(sd * x, -.88 + .14 * (x - .3) ** 2 * 4, .22 - .25 * (x - .33) ** 2) * s
                for x in (.06, .2, .33, .48, .6)]
        mb.add(ak.tube(brow, [.045 * s, .06 * s, .065 * s, .055 * s, .035 * s], ring=12, per=3), bone)
        cheek = [SKULL_C + V(sd * x, -.78 + .7 * (x - .42), -.3 + .06 * (x - .42)) * s for x in (.42, .58, .74, .86)]
        mb.add(ak.tube(cheek, [.065 * s, .07 * s, .055 * s, .045 * s], ring=12, per=3), bone)
    # teeth along the upper jaw, the lake at their roots
    for k in range(-5, 6):
        a = k * .12
        c = SKULL_C + V(math.sin(a) * .4, -math.cos(a) * .86 - .04, -.6) * s
        mb.add(ak.rounded_box(c, (.068 * s, .08 * s, .15 * s), r=.022 * s, rot=Matrix.Rotation(-a, 3, 'Z')), bone)
    # the upper jaw's ridge the teeth sit in
    jaw = [SKULL_C + V(math.sin(a) * .42, -math.cos(a) * .82 - .02, -.5) * s for a in np.linspace(-.85, .85, 9)]
    mb.add(ak.tube(jaw, [.06 * s] * 9, ring=12, per=3), bone)
    br = mb.build(coll)
    br.location = O
    return sk, br


def build_falls(coll, O, mat):
    """Two falls from the eye sockets' lower lids down the face into the lake."""
    s = SKULL_R
    obs = []
    for sd in (-1, 1):
        top = SKULL_C + V(sd * .33, -.86, -.2) * s
        pts = [top, top + V(0, -14, -14), top + V(0, -22, -40), V(top.x, top.y - 30, LAKE_Z - 1)]
        w0 = 40.0
        verts, faces, uvs = [], [], []
        n = 24
        for i in range(n + 1):
            t = i / n
            # cubic through the points
            k = t * (len(pts) - 1)
            j = min(int(k), len(pts) - 2)
            f = k - j
            c = pts[j].lerp(pts[j + 1], f)
            w = w0 * (1 + t * .6)
            verts += [c + V(-w / 2, 0, 0), c + V(w / 2, 0, 0)]
            uvs += [(0, t * 4), (1, t * 4)]
        for i in range(n):
            a = 2 * i
            faces.append((a, a + 1, a + 3, a + 2))
        me = bpy.data.meshes.new(f'Fall{sd}')
        me.from_pydata([tuple(v) for v in verts], [], faces)
        uv = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices:
                u, v = uvs[me.loops[li].vertex_index]
                uv.data[li].uv = (u, -v)
        me.materials.append(mat)
        ob = bpy.data.objects.new(f'Fall{sd}', me)
        coll.objects.link(ob)
        ob.location = O
        ob.visible_shadow = False
        obs.append(ob)
    return obs


def build_valley_trees(coll, O, field, rnd, n=900):
    """Blobby jungle canopy on the valley slopes (far, so simple): one mesh of many crowns."""
    mats = [mat_plain('Canopy%d' % i, c, .9, (120, 1500, .85)) for i, c in enumerate(('#2c6a28', '#3e7f2c', '#4f9234'))]
    mb = ak.MeshBuilder('ValleyCanopy')
    placed = 0
    tries = 0
    while placed < n and tries < n * 8:
        tries += 1
        x = rnd.uniform(-420, 420)
        y = rnd.uniform(30, 900)
        if abs(x) < 50 and y > SKULL_C.y - 260:
            continue                                     # leave the lake clear
        z = land_z(field, x, y)
        if z < LAKE_Z + 2:
            continue
        r = rnd.uniform(4, 9) * (1 + y / 600)
        c = V(x, y, z + r * .4)
        mb.add(ak.uv_sphere(c, (r, r, r * .8), segs=8, rings=6), mats[rnd.randrange(3)])
        placed += 1
    ob = mb.build(coll)
    ob.location = O
    for o in [ob]:
        o.visible_shadow = False
    return ob


def build_lake(coll, O):
    p = dict(verts=[V(-420, SKULL_C.y - 380, LAKE_Z), V(420, SKULL_C.y - 380, LAKE_Z), V(420, SKULL_C.y + 60, LAKE_Z),
                    V(-420, SKULL_C.y + 60, LAKE_Z)], faces=[(0, 1, 2, 3)])
    ob = part_obj('FallsLake', coll, p, mat_water(), smooth=False)
    ob.location = O
    return ob


def build_clouds(coll, O, rnd):
    m = mat_soft('Cloud', '#ffffff', .95, 1.6)
    obs = []
    for k in range(14):
        x = rnd.uniform(-1500, 1500)
        y = rnd.uniform(1500, 2600)
        z = rnd.uniform(160, 620)
        w = rnd.uniform(380, 900)
        ob = card(f'Cloud{k}', coll, w, w * rnd.uniform(.3, .45), m, O + V(x, y, z))
        ob.rotation_euler = (math.radians(rnd.uniform(-4, 4)), 0, 0)
        obs.append(ob)
    return obs


def world_sky():
    sc = bpy.context.scene
    wd = bpy.data.worlds.new('OverlookSky')
    wd.use_nodes = True
    nt = wd.node_tree
    nt.nodes.clear()
    N, L = nt.nodes, nt.links
    out = N.new('ShaderNodeOutputWorld')
    tc = N.new('ShaderNodeTexCoord')
    sep = N.new('ShaderNodeSeparateXYZ')
    norm = N.new('ShaderNodeVectorMath')
    norm.operation = 'NORMALIZE'
    L.new(tc.outputs['Generated'], norm.inputs[0])
    L.new(norm.outputs[0], sep.inputs[0])
    ramp = N.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = .0, ak.lin('#9bbf8a')            # below the horizon: the land's bounce
    e[1].position, e[1].color = .55, ak.lin(SKY_TOP)
    e.new(.04).color = ak.lin(SKY_LOW)
    e.new(.18).color = ak.lin('#88bfea')
    mr = N.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value, mr.inputs['From Max'].default_value = -.02, 1.0
    L.new(sep.outputs[2], mr.inputs['Value'])
    L.new(mr.outputs[0], ramp.inputs['Fac'])
    bg = N.new('ShaderNodeBackground')
    L.new(ramp.outputs[0], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.0
    L.new(bg.outputs[0], out.inputs['Surface'])
    sc.world = wd
    return wd


def build(coll, origin):
    O = Vector(origin)
    rnd = random.Random(23)
    nrnd = np.random.default_rng(23)
    S = {}
    S['world'] = world_sky()
    sun = ak.sun('OverlookSun', (0, 0, 0), energy=4.2, color='#fff1d6', angle=1.5)
    sun.rotation_euler = SUN_DIR.to_track_quat('-Z', 'Y').to_euler()
    S['sun'] = sun
    S['ridge'] = build_ridge(coll, O, nrnd)
    blade = mat_blade()
    S['tuft'] = tuft(coll, blade, rnd)
    scatter(S['ridge'], S['tuft'], 60000, 3, 1.0, .45)
    for i, c in enumerate(('#ff7fb0', '#ffffff', '#ffcf3f')):
        f = flower(coll, rnd, c, f'Flower{i}')
        scatter(S['ridge'], f, 260, 10 + i, 1.0, .3, name=f'Flowers{i}')
    rock_m = mat_plain('RidgeRock', '#8f8a80', .9)
    S['rocks'] = [rock(coll, rock_m, rnd, O + c, r, f'Rock{k}') for k, (c, r) in enumerate((
        (V(-5.2, 4.6, -.2), .55), (V(-4.4, 5.3, -.5), .35), (V(4.2, -2.6, .05), .3), (V(9.5, 3.0, -.1), .7),
        (V(-11, -1.5, .1), .5), (V(3.1, 6.4, -1.4), .45)))]
    trunk_m = mat_plain('PalmTrunk', '#7a5636', .85)
    frond_m = mat_plain('PalmFrond', '#3f8a2a', .7)
    S['palms'] = [palm(coll, rnd, O + V(-7.5, 3.4, ridge_height(-7.5, 3.4, .5)), (-.3, .5, 0), 7.5, 'PalmL', (trunk_m, frond_m)),
                  palm(coll, rnd, O + V(-10.5, -4.5, ridge_height(-10.5, -4.5, .5)), (-.5, -.2, 0), 8.5, 'PalmL2', (trunk_m, frond_m)),
                  palm(coll, rnd, O + V(8.0, 3.8, ridge_height(8.0, 3.8, .5)), (.5, .4, 0), 6.8, 'PalmR', (trunk_m, frond_m))]
    bush_m = mat_plain('Bush', '#3a7f2a', .85)
    S['bushes'] = [bush(coll, rnd, O + V(x, y, ridge_height(x, y, .5) - .2), r, bush_m, f'Bush{k}') for k, (x, y, r) in enumerate((
        (-6.4, 2.2, 1.0), (-9.0, 1.0, 1.3), (-13, -3, 1.6), (10.8, 2.0, 1.2), (12.5, -2.5, 1.5), (7.0, 5.6, .8),
        (-16, 2.5, 1.8), (15.5, 1.5, 1.7)))]
    wood = mat_plain('SignWood', '#9a6a3c', .8)
    bone_paint = mat_plain('SignBone', '#f3ead2', .6)
    S['sign'] = signpost(coll, O + V(3.4, 2.0, ridge_height(3.4, 2.0, .5) - .05), 40, (wood, bone_paint))
    S['land'], field = build_land(coll, O, nrnd)
    S['lake'] = build_lake(coll, O)
    bone = mat_bone()
    dark = mat_dark('SkullDark', '#211c18')
    skull_bone = mat_bone('SkullBone', .7, haze=(300, 2600, .55))
    S['skull'] = build_skull(coll, O, (skull_bone, dark))
    fall_m, S['flow'] = mat_fall()
    S['falls'] = build_falls(coll, O, fall_m)
    mist = mat_soft('FallsMist', '#f2fbff', .8, 1.3)
    S['mist'] = []
    for sd in (-1, 1):
        for k in range(3):
            c = O + V(sd * .33 * SKULL_R + rnd.uniform(-14, 14), SKULL_C.y - SKULL_R * .86 - 36 + rnd.uniform(-6, 6),
                      LAKE_Z + rnd.uniform(3, 10))
            S['mist'].append(card(f'Mist{sd}{k}', coll, rnd.uniform(55, 80), rnd.uniform(22, 32), mist, c))
    # the spine down the valley, the ribs out of the hills
    mb = ak.MeshBuilder('GiantSpine')
    for k in range(13):
        y = SKULL_C.y - 300 - k * 46
        if y < 120:
            break
        x = -12 * math.sin(y / 160)
        z = land_z(field, x, y)
        s = 15 - k * .3
        mb.add(vertebra(V(x, y, z - s * .55), s, yaw=math.radians(rnd.uniform(-8, 8))), bone)
    spine = mb.build(coll)
    spine.location = O
    mb = ak.MeshBuilder('GiantRibs')
    rr = random.Random(5)
    for k in range(5):
        y = 250 + k * 72
        for sd in (-1, 1):
            if k == 1 and sd == 1:
                continue                                # one missing: they are old
            x = sd * (125 + y * .05) - 12 * math.sin(y / 160)
            z = land_z(field, x, y)
            mb.add(rib(V(x, y, z - 14), sd, 120 - k * 4, 175 - k * 9, .35, 11 - k * .6,
                       broken=rr.uniform(.72, .95)), bone)
    ribs = mb.build(coll)
    ribs.location = O
    S['spine'], S['ribs'] = spine, ribs
    S['canopy'] = build_valley_trees(coll, O, field, rnd)
    S['clouds'] = build_clouds(coll, O, rnd)
    S['field'] = field
    S['O'] = O
    return S


def ground_z(x, y):
    """The ridge's height at local (x, y) (the characters' feet)."""
    return ridge_height(x, y, .5)


def flow(S, t):
    S['flow'].outputs[0].default_value = t * .35


# ------------------------------------------------------------------ test render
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
    S = build(ak.collection('Overlook'), O)
    cam = ak.camera('Cam', (0, 0, 0), (0, 0, 0), lens=24)
    cam.data.clip_end = 5000
    sc.camera = cam
    shots = {'vista': ((1.2, -6.5, 2.0), (0, 400, -30), 22), 'ridge': ((6, -7, 1.7), (-1, 2, .9), 28),
             'falls': ((0, 0, 2), (0, 760, -20), 55), 'grass': ((0.5, -3, .45), (0, 2, .1), 30)}
    out = argv[argv.index('--still') + 1] if '--still' in argv else os.path.join(HERE, 'renders', 'overlook')
    names = argv[argv.index('--shots') + 1].split(',') if '--shots' in argv else list(shots)
    for n in names:
        loc, tgt, lens = shots[n]
        cam.location = V(*loc)
        ak.look_at(cam, V(*tgt))
        cam.data.lens = lens
        flow(S, 0)
        sc.render.filepath = f'{out}_{n}.png'
        bpy.ops.render.render(write_still=True)
        print('STILL', n, flush=True)
