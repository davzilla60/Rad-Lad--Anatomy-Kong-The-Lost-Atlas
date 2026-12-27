"""The Loom, the arena of the Plexus Keeper.   blender -b --python tools/muscle/plexus/loom.py -- out.png [samples] [scale%]
The picture is the game's 384 x 224 screen at 3 px a unit. at(x, y, d) gives the point that lands on game pixel (x, y) at depth d (d = 0 is where
the fighters stand, + is further in). The vertebra is the Z-Anatomy / BodyParts3D L3 (cinematic/sets/plexus_tex/parts.npz)."""
import math, os, random, sys
import bpy, numpy as np
from mathutils import Matrix, Vector
A = sys.argv[sys.argv.index('--') + 1:]; OUT, SMP, PC = A[0], int(A[1]) if len(A) > 1 else 32, int(A[2]) if len(A) > 2 else 100
Z = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'cinematic', 'sets', 'plexus_tex', 'parts.npz'))
D = 46.; rnd = random.Random(7)
def at(x, y, d=0.): k = (D + d) / D; return Vector(((x - 192) / 10 * k, d, (112 - y) / 10 * k))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255) ** 2.2) for i in (1, 3, 5))
FOG = '#13203c'


def mat(name, cols, scale=1., bump=.5, rough=.9, emit=0, fog=(14, 90, .92)):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links; N = nt.nodes; p = N['Principled BSDF']; p.inputs['Roughness'].default_value = rough; out = N['Material Output']
    if emit: p.inputs['Base Color'].default_value = (0, 0, 0, 1); p.inputs['Emission Color'].default_value = (*lin(cols[0]), 1); p.inputs['Emission Strength'].default_value = emit
    else:
        co = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .65; r = N.new('ShaderNodeValToRGB')
        r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .33, .7; r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = (*lin(cols[0]), 1), (*lin(cols[1]), 1)
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = scale * 6; n2.inputs['Detail'].default_value = 6; b = N.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .2
        L.new(co.outputs['Object'], n.inputs[0]); L.new(co.outputs['Object'], n2.inputs[0]); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color']); L.new(n2.outputs[0], b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
    # the far parts sink into blue air
    cd = N.new('ShaderNodeCameraData'); mr = N.new('ShaderNodeMapRange'); mr.inputs[1].default_value, mr.inputs[2].default_value, mr.inputs[4].default_value = D + fog[0], D + fog[1], fog[2]; e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(FOG), 1); mx = N.new('ShaderNodeMixShader')
    L.new(cd.outputs['View Z Depth'], mr.inputs[0]); L.new(mr.outputs[0], mx.inputs[0]); L.new(p.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0])
    return m


M = dict(stone=mat('stone', ['#46557a', '#a9b8d4'], .5), bone=mat('bone', ['#4c5070', '#a8a4b4'], .8, .4), stone2=mat('stone2', ['#3a4a72', '#93a2c6'], .6, .5), floor=mat('floor', ['#313f63', '#7f8fb4'], .35, .5), dark=mat('dark', ['#1a2442', '#3b4a74'], .3, .6), wood=mat('wood', ['#3c3350', '#8a7490'], .6, .6),
         gold=mat('gold', ['#ff9a10'], emit=1.15), blue=mat('blue', ['#2e88f4'], emit=1.15), webg=mat('webg', ['#ffb648'], emit=1.0, fog=(300, 400, .5)), webb=mat('webb', ['#8fd0ff'], emit=1.0, fog=(300, 400, .5)), clothg=mat('clothg', ['#5c4a3a', '#b48a50'], 1.2, .3), clothb=mat('clothb', ['#38487a', '#7d98cc'], 1.2, .3), discg=mat('discg', ['#c8741c'], emit=.42), discb=mat('discb', ['#2c70c8'], emit=.5), goldf=mat('goldf', ['#e08a18'], emit=.55), bluef=mat('bluef', ['#2f78d8'], emit=.6), lamp=mat('lamp', ['#ffa030'], emit=2.6), lampb=mat('lampb', ['#409cff'], emit=2.6))


def mesh(name, v, f, m, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(q) for q in v], [], [tuple(q) for q in f]); me.materials.append(m)
    if smooth: me.shade_smooth()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def curve(pts, r, m, taper=None):
    c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; c.materials.append(m); s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 4
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = taper(i / (len(pts) - 1)) if taper else 1
    o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); return o


vme = bpy.data.meshes.new('vert'); vme.from_pydata(Z['vert_v'].tolist(), [], Z['vert_f'].tolist()); vme.materials.append(M['bone']); vme.shade_smooth()
sub = vme
def vert(c, axis, front, s):
    a = Vector(axis).normalized(); y = -Vector(front); y = (y - a * y.dot(a)).normalized(); x = y.cross(a); o = bpy.data.objects.new('v', sub); sc.collection.objects.link(o)
    m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 1
    o.matrix_world = Matrix.Translation(c) @ Matrix((x, y, a)).transposed().to_4x4() @ Matrix.Diagonal((s, s, s * 1.12, 1)); return o


def disc(c, axis, r, h, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=10, location=c); o = bpy.context.object; o.data.shade_smooth(); o.data.materials.append(m); o.scale = (r, r * .8, h); o.rotation_euler = Vector(axis).to_track_quat('Z', 'X').to_euler()


# floor: broad slabs, with threads laid in the joints
gz = at(0, 191).z
def slab(x0, x1, y0, y1, z, m, b=.10):
    h = .5; v = [(x0 + b, y0 + b, z), (x1 - b, y0 + b, z), (x1 - b, y1 - b, z), (x0 + b, y1 - b, z), (x0, y0, z - b), (x1, y0, z - b), (x1, y1, z - b), (x0, y1, z - b), (x0, y0, z - h), (x1, y0, z - h), (x1, y1, z - h), (x0, y1, z - h)]
    f = [(0, 1, 2, 3)] + [(4 + i, 4 + (i + 1) % 4, (i + 1) % 4, i) for i in range(4)] + [(8 + i, 8 + (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]; return mesh('slab', v, f, m, False)
mesh('under', [(-60, -20, gz - .4), (60, -20, gz - .4), (60, 130, gz - .4), (-60, 130, gz - .4)], [(0, 1, 2, 3)], M['dark'], False)
rows = [-9, -2.2, 2.4, 7.5, 13.5, 21, 30, 42, 58, 80, 110]
for a, (y0, y1) in enumerate(zip(rows, rows[1:])):
    for i in range(-13, 13):
        x0 = i * 4.8 + (2.4 if a % 2 else 0); slab(x0 + .05, x0 + 4.75, y0 + .05, y1 - .05, gz + rnd.uniform(-.05, .03), M['floor' if rnd.random() < .7 else 'stone2'])
for i in range(-8, 9):
    if i % 2 == 0 and i: curve([(i * 2.4, 8, gz + .05), (i * 4.8, 30, gz + .05), (i * 6, 90, gz + .05)], .05, M['goldf'] if i < 0 else M['bluef'])
# the loom's posts: a backbone each side, and a beam of backbone across the top
for sd in (-1, 1):
    for i in range(9):
        y = 196 - i * 25.5; x = 192 + sd * (171 + 5 * math.sin(i * .55)); vert(at(x, y, 6), (0, 0, 1), (sd * .35, -1, 0), 4.3); disc(at(x + sd * 6, y - 12.7, 5.2), (0, 0, 1), 1.12, .42, M['discg' if sd < 0 else 'discb'])
    for i in range(12): vert(at(192 + sd * (118 + 3 * math.sin(i * .6)), 184 - i * 15.5, 34), (0, 0, 1), (sd * .3, -1, 0), 4.4); disc(at(192 + sd * (121 + 3 * math.sin(i * .6)), 176 - i * 15.5, 33), (0, 0, 1), 1.1, .4, M['discg' if sd < 0 else 'discb'])
    for i in range(14): vert(at(192 + sd * 80, 178 - i * 12, 74), (0, 0, 1), (sd * .2, -1, 0), 5.2)
for i in range(13): x = 24 + i * 28; vert(at(x, 15 - 9 * math.sin((x - 24) / 336 * math.pi), 8), (1, 0, .0), (0, -1, -.25), 3.7)
# ribs of the hall, going back
for k, d in enumerate((20, 40, 62, 90)):
    for sd in (-1, 1): curve([at(192 + sd * 215, 200, d), at(192 + sd * 190, 90, d), at(192 + sd * 120, 6, d), at(192, -26, d)], 1.0 + .25 * k, M['wood'], lambda u: 1.2 - .5 * u)
# the great window at the back: a ring of backbone with a woven web of light in it
WC, WR, WD = (192, 84), 50, 62
for i in range(20):
    a = (i + .5) / 20 * 6.2832; c = at(WC[0] + math.cos(a) * WR * 1.16, WC[1] + math.sin(a) * WR * 1.16, WD); vert(c, (-math.sin(a), 0, -math.cos(a)), (-math.cos(a), 0, math.sin(a)), 3.9)
for i in range(30):
    a0 = i / 30 * 6.2832
    for sd in (-1, 1):
        P_ = [at(WC[0] + math.cos(a0 + sd * u * 2.0) * WR * (1 - .97 * math.sin(u * math.pi) * .62), WC[1] + math.sin(a0 + sd * u * 2.0) * WR * (1 - .97 * math.sin(u * math.pi) * .62), WD) for u in np.linspace(0, 1, 9)]
        curve(P_, .075, M['webg' if sd < 0 else 'webb'])
gm = bpy.data.materials.new('sky'); gm.use_nodes = True; nt = gm.node_tree; N = nt.nodes; L = nt.links; tc = N.new('ShaderNodeTexCoord'); ln = N.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L.new(tc.outputs['Object'], ln.inputs[0]); cr = N.new('ShaderNodeValToRGB')
for q, (pos, c) in enumerate(((0, '#b8d8f4'), (.16, '#5f9cd6'), (.5, '#22509a'), (1, '#0c1c44'))): e = cr.color_ramp.elements[q] if q < 2 else cr.color_ramp.elements.new(pos); e.position = pos; e.color = (*lin(c), 1)
mr = N.new('ShaderNodeMath'); mr.operation = 'DIVIDE'; mr.inputs[1].default_value = WR / 10 * (D + WD) / D * 1.05; L.new(ln.outputs['Value'], mr.inputs[0]); L.new(mr.outputs[0], cr.inputs[0]); em = N.new('ShaderNodeEmission'); em.inputs[1].default_value = .62; L.new(cr.outputs[0], em.inputs[0]); L.new(em.outputs[0], N['Material Output'].inputs[0])
w = at(*WC, WD + 1); n = 64; rr = WR / 10 * (D + WD) / D * 1.05; o = mesh('sky', [(math.cos(q / n * 6.2832) * rr, 0, math.sin(q / n * 6.2832) * rr) for q in range(n)], [tuple(range(n))], gm, False); o.location = w
mesh('wall', [(-120, WD + 3, -40), (120, WD + 3, -40), (120, WD + 3, 60), (-120, WD + 3, 60)], [(0, 1, 2, 3)], M['dark'], False)
# woven cloth: a band under the beam, warp and weft over and under
for r_ in range(9):
    y = 26 + r_ * 4.6; pts = [at(40 + q * 304 / 60, y + 5 * math.sin(q / 60 * math.pi) * (r_ / 9), 14.6 + .28 * (1 if (q + r_) % 2 else -1)) for q in range(61)]; curve(pts, .13, M['clothb' if r_ % 3 else 'clothg'])
for q in range(61):
    x = 40 + q * 304 / 60; e = 66 + 5 * math.sin(q / 60 * math.pi) + rnd.uniform(2, 13); curve([at(x, 14 + u * (e - 14) / 8, 14.6 - .1 * (1 if (q + u) % 2 else -1)) for u in range(9)], .085, M['clothg' if x < 192 else 'clothb'])
# the warp: nerves from the beam down into the floor behind, gold to the left (the arms) and blue to the right (the legs), parted in the middle
for i in range(46):
    u = (i + .5) / 46; x = 30 + u * 324; off = (x - 192) / 162; gold = i % 2 == 0 if abs(off) < .25 else off < 0
    if abs(off) < .36: continue
    far = rnd.random() < .45; d = 30 if far else 15; m = M[('gold' if gold else 'blue') + ('f' if far or rnd.random() < .3 else '')]
    top = at(x, 8, 9); bot = at(192 + off * 150 + rnd.uniform(-3, 3), 184 if far else 189, d); mid1, mid2 = top.lerp(bot, .35) + Vector((rnd.uniform(-.5, .5), 0, 0)), top.lerp(bot, .7) + Vector((rnd.uniform(-.8, .8), 0, 0))
    curve([top, mid1, mid2, bot], .05 if far else .075, m)
    if rnd.random() < .5: p = top.lerp(bot, rnd.uniform(.25, .8)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.17, location=p, segments=12, ring_count=8); bpy.context.object.data.materials.append(M['gold' if gold else 'blue'])
# side threads that branch out from between the bones of each post, as roots do
for sd in (-1, 1):
    for i in range(8):
        y = 183 - i * 25.5; m = M['gold' if sd < 0 else 'blue']; a = at(192 + sd * 160, y, 5); b = at(192 + sd * (134 - 6 * (i % 3)), y + 14, 9); curve([a, a.lerp(b, .5) + Vector((0, 0, .5)), b, at(192 + sd * (128 - 9 * (i % 3)), y + 44, 12)], .11, m, lambda u: 1.1 - .6 * u)
# lanterns
for sd, m in ((-1, 'lamp'), (1, 'lampb')):
    for x, y, d in ((146, 118, 3), (98, 132, 28)):
        p = at(192 + sd * x, y, d); bpy.ops.mesh.primitive_uv_sphere_add(radius=.38 + d * .012, location=p); bpy.context.object.data.materials.append(M[m]); l = bpy.data.objects.new('l', bpy.data.lights.new('l', 'POINT')); l.data.energy = 900 + d * 60; l.data.color = lin('#ffb050' if sd < 0 else '#60b0ff'); l.data.shadow_soft_size = 1; l.location = p + Vector((0, -1.2, 0)); sc.collection.objects.link(l); curve([p, p + Vector((0, 0, 9))], .04, M['dark'])
# light: a pale shaft down the middle, cool fill
def lamp(kind, e, c, loc, to, size=6):
    o = bpy.data.objects.new('L', bpy.data.lights.new('L', kind)); o.data.energy, o.data.color = e, lin(c); o.location = loc; o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
    if kind == 'AREA': o.data.size = size
    return o
lamp('AREA', 5200, '#bcd2ff', (0, 4, 22), (0, 8, -8), 12); lamp('AREA', 9000, '#6f8fe0', (0, 60, 24), (0, 60, -10), 22); lamp('AREA', 2600, '#cfd6ff', (0, -30, 10), (0, 10, -2), 20)
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value, bg.inputs[1].default_value = (*lin('#1b2c58'), 1), .75
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.location = (0, -D, 0); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.sensor_width = 36; cam.data.lens = 36 * D / 38.4; cam.data.clip_end = 600
sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = SMP; sc.eevee.use_raytracing = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .25
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1152, 672, PC; sc.render.filepath = os.path.abspath(OUT); bpy.ops.render.render(write_still=True); print('DONE')
