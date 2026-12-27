"""The scene after the Wild Warden: four of the lieutenants, in shadow, watch the radiographer win on a monitor. Major Tomlin wants to be next.

  blender -b --python anim/lieut3d.py -- [--stills 2,30] [--frames a-b,c-d] [--half] [--samples n] [--step n] [--out dir]

Nobody may be recognisable: every figure is black, lit only from the monitor and from behind. The picture on the monitor is the
real fight, filmed from the game (anim/tv_lt/g*.jpg). Clock and lines: voice/lieut_schedule.json (lieut_mix.py).
"""
import json, math, os, sys
H = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, os.path.join(H, '..', d)) for d in ('lib', 'sets')]
import bpy
import numpy as np
from mathutils import Matrix, Vector
import akcore as ak, faces, tomlin_coat, tripo_rig
V = Vector; P = 'mixamorig:'; FPS = 24; A = sys.argv[sys.argv.index('--') + 1:]; val = lambda k, d=None: A[A.index(k) + 1] if k in A else d
load = lambda n: json.load(open(os.path.join(H, '..', 'voice', n), encoding='utf-8')); D = load('lieut_schedule.json'); B, L, T = D['beats'], D['lines'], D['length']; S_, E_ = [r['start'] for r in L], [r['end'] for r in L]
faces.SYNC['lt'] = load('lieut_lipsync.json')
ss = lambda t, a, b: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, (t - a) / (b - a)))); mixv = lambda a, b, k: a + (b - a) * k; up = lambda: bpy.context.view_layer.update()
rnd = lambda n: (math.sin(n * 127.1 + 3.7) * 43758.55) % 1
bpy.ops.wm.read_factory_settings(use_empty=True); SC = bpy.context.scene; COL = SC.collection
# ------------------------------------------------------------------ materials
def mat(name, col, rough=.8, metal=0, spec=.3, emit=None, k=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = ak.lin(col) if isinstance(col, str) else col
    b.inputs['Roughness'].default_value, b.inputs['Metallic'].default_value, b.inputs['Specular IOR Level'].default_value = rough, metal, spec
    if emit: b.inputs['Emission Color'].default_value = ak.lin(emit); b.inputs['Emission Strength'].default_value = k
    return m
def noisy(m, a, b, scale=1.5, bump=.25):
    nt = m.node_tree; N, K = nt.nodes, nt.links; tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 8; r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = .35, .68
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = ak.lin(a), ak.lin(b); K.new(tc.outputs['Object'], nz.inputs['Vector']); K.new(nz.outputs[0], r.inputs[0]); K.new(r.outputs[0], N['Principled BSDF'].inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; K.new(nz.outputs[0], bp.inputs['Height']); K.new(bp.outputs[0], N['Principled BSDF'].inputs['Normal']); return m
WALL, FLOOR = noisy(mat('Wall', '#2a2433', .9), '#1d1826', '#3a3247', .9, .5), noisy(mat('Floor', '#1c1822', .38, spec=.5), '#15121b', '#2a2433', 1.4, .12)
METAL, CASE, CABLE = noisy(mat('Metal', '#2b2a33', .45, .7), '#1f1e26', '#3b3944', 4, .1), noisy(mat('Case', '#26232d', .55, .2), '#1c1a22', '#33303c', 6, .1), mat('Cable', '#121016', .6)
BLACK, LEATHER = mat('Shadowed', '#07060a', .75, spec=.22), noisy(mat('Leather', '#120d14', .5, spec=.35), '#0d090f', '#1c141d', 7, .15); BRASS = mat('Brass', '#5a4630', .4, .8)
LED = mat('Led', '#000000', emit='#9a4dff', k=7)
def box(n, c, size, m, r=.03, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.name = n; o.scale = size; bpy.ops.object.transform_apply(location=False, scale=True); o.data.materials.append(m)
    if rot: o.rotation_euler = rot
    if r: bv = o.modifiers.new('b', 'BEVEL'); bv.width, bv.segments = r, 3; [setattr(p, 'use_smooth', True) for p in o.data.polygons]
    return o
def built(n, parts):
    mb = ak.MeshBuilder(n) if hasattr(ak, 'MeshBuilder') else MB(n)
    for part, m in parts: mb.add(part, m)
    return mb.build(COL)
MB = next(c for c in vars(ak).values() if isinstance(c, type) and hasattr(c, 'add') and hasattr(c, 'build'))
# ------------------------------------------------------------------ the room: x right, y towards the monitor, z up
box('Floor', (0, 0, -.05), (16, 16, .1), FLOOR, 0); box('BackWall', (0, 4.6, 2.5), (16, .3, 6), WALL, 0); box('RearWall', (0, -5.6, 2.5), (16, .3, 6), WALL, 0); [box('Side', (s * 5.6, 0, 2.5), (.3, 16, 6), WALL, 0) for s in (-1, 1)]; box('Ceiling', (0, 0, 4.6), (16, 16, .2), WALL, 0)
for s in (-1, 1):
    for y in (-3.4, -.6, 2.2, 4.3): box('Rib', (s * 5.3, y, 2.4), (.45, .4, 5), METAL, .05)
    built('Pipe', [(ak.tube([V((s * 5.05, -5, 3.5)), V((s * 5.05, 0, 3.55)), V((s * 5.0, 4.3, 3.5))], [.09] * 3, ring=12, per=4), METAL)])
# the monitor: a big old set hung on the wall, round it the dead screens of other cameras
TVC, TVW, TVH = V((0, 4.12, 2.05)), 2.72, 2.72 * 672 / 1152
box('TvCase', TVC + V((0, .12, 0)), (TVW + .5, .55, TVH + .46), CASE, .1)
for a, b in (((0, -.18, TVH / 2 + .09), (TVW + .34, .1, .16)), ((0, -.18, -TVH / 2 - .09), (TVW + .34, .1, .16)), ((-TVW / 2 - .09, -.18, 0), (.16, .1, TVH + .2)), ((TVW / 2 + .09, -.18, 0), (.16, .1, TVH + .2))): box('Bezel', TVC + V(a), b, METAL, .04)
nx, nz = 24, 14; vs = [((i / nx - .5) * TVW, -.05 * (1 - (2 * i / nx - 1) ** 2) * (1 - (2 * j / nz - 1) ** 2), (j / nz - .5) * TVH) for j in range(nz + 1) for i in range(nx + 1)]
me = bpy.data.meshes.new('Screen'); me.from_pydata(vs, [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]); uvl = me.uv_layers.new()
for l in me.loops: k = l.vertex_index; uvl.data[l.index].uv = (k % (nx + 1) / nx, k // (nx + 1) / nz)
SCREEN = bpy.data.objects.new('Screen', me); SCREEN.location = TVC + V((0, -.17, 0)); COL.objects.link(SCREEN); [setattr(p, 'use_smooth', True) for p in me.polygons]
IMG = bpy.data.images.new('tv', 576, 336); sm = bpy.data.materials.new('Screen'); sm.use_nodes = True; nt = sm.node_tree; nt.nodes.clear(); ti, em, gl, mx, ou = [nt.nodes.new('ShaderNode' + n) for n in ('TexImage', 'Emission', 'BsdfGlossy', 'AddShader', 'OutputMaterial')]
ti.image = IMG; gl.inputs['Roughness'].default_value = .15; gl.inputs['Color'].default_value = (.02, .02, .025, 1); nt.links.new(ti.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[0]); nt.links.new(gl.outputs[0], mx.inputs[1]); nt.links.new(mx.outputs[0], ou.inputs[0]); em.inputs[1].default_value = 1.15; me.materials.append(sm)
for i, (x, z, w, r) in enumerate(((-2.45, 2.75, .8, .05), (-2.5, 1.95, .7, -.04), (-2.35, 1.25, .75, .06), (2.5, 2.7, .75, -.05), (2.4, 1.95, .7, .05), (2.5, 1.2, .8, -.03), (-3.35, 2.35, .7, -.05), (3.35, 2.3, .7, .06))):
    c = V((x, 4.25, z)); box('Small', c, (w, .4, w * .72), CASE, .05, (0, r, 0)); box('SmallGlass', c + V((0, -.2, 0)), (w * .8, .02, w * .52), mat('Glass', '#08070c', .12, spec=.6), .02, (0, r, 0))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.013, location=c + V((w * .36, -.215, -w * .3))); bpy.context.object.data.materials.append(LED)
for i in range(11): x0 = -2.6 + i * .52; built('Cable', [(ak.tube([V((x0, 4.35, 3.1 + .2 * rnd(i))), V((x0 + .15 * (rnd(i + 9) - .5), 4.2, 3.7)), V((x0 * .55, 4.3, 4.6))], [.022 + .015 * rnd(i + 4)] * 3, ring=8, per=8), CABLE)])
box('Console', (0, 3.75, .42), (4.6, .55, .84), METAL, .05)
for i in range(16): box('Key', (-1.9 + i * .25, 3.52, .86), (.13, .09, .03), CASE, .01)
# ------------------------------------------------------------------ five high-backed chairs in a shallow bow; one is empty
SEAT = {'gut': (-2.35, .55, -.42), 'nerve': (-1.12, .05, -.2), 'bone': (.05, -.12, 0), 'tomlin': (1.22, .05, .2), 'blood': (2.45, .55, .42)}
def chair(who):
    x, y, a = SEAT[who]; ps = [box('Seat', (0, 0, .46), (.66, .62, .14), LEATHER, .05), box('Back', (0, -.33, .73), (.68, .12, .62), LEATHER, .06, (.09, 0, 0)), box('Foot', (0, 0, .2), (.5, .46, .4), METAL, .04), box('Crown', (0, -.355, 1.04), (.74, .13, .09), BRASS, .03, (.09, 0, 0))]
    ps += [box('Arm', (s * .37, .02, .72), (.1, .56, .08), LEATHER, .03) for s in (-1, 1)] + [box('Post', (s * .37, .2, .58), (.06, .06, .26), BRASS, .02) for s in (-1, 1)]
    e = bpy.data.objects.new('Chair_' + who, None); COL.objects.link(e); e.location = (x, y, 0); e.rotation_euler.z = a
    for o in ps: o.parent = e
    return e
CH = {k: chair(k) for k in SEAT}
def melt(o, v=.008, n=6):
    m = o.modifiers.new('r', 'REMESH'); m.mode, m.voxel_size, m.use_smooth_shade = 'VOXEL', v, True; q = o.modifiers.new('s', 'SMOOTH'); q.factor, q.iterations = .5, n; return o
# the empty one: a small bone crest on its back rest
def bone(n, par, c, s, m):
    pts = []; q = [(ak.tube([V((-.09 * s, 0, 0)), V((.09 * s, 0, 0))], [.017 * s] * 2, ring=12, per=2), m)] + [(ak.uv_sphere(V((a * .1 * s, 0, b * .02 * s)), (.026 * s,) * 3, segs=14, rings=8), m) for a in (-1, 1) for b in (-1, 1)]
    o = built(n, q); o.parent = par; o.location = c; o.rotation_euler = (.09, math.radians(-35), 0); return o
bone('Crest', CH['bone'], V((0, -.262, .86)), 1.35, mat('Bone', '#d8c9a8', .6))
# ------------------------------------------------------------------ the others: nobody in particular
def seated(who, h, wide, hood, extra=()):
    """head, neck, shoulders, arms along the rests; hood: a cowl. Built facing +y (the monitor)."""
    z = .54; sh = z + h * .60; e = bpy.data.objects.new('Fig_' + who, None); COL.objects.link(e); x, y, a = SEAT[who]; e.location = (x, y, 0); e.rotation_euler.z = a; hd = bpy.data.objects.new('Head_' + who, None); COL.objects.link(hd); hd.parent = e; hd.location = (0, -.06, sh + (.06 if hood else .015))
    ring = lambda zz, rx, ry, yy=-.08: [V((math.cos(t) * rx, yy + math.sin(t) * ry, zz)) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
    body = [(ak.loft([ring(z, .20 * wide, .17), ring(z + h * .25, .165 * wide, .14), ring(z + h * .45, .20 * wide, .15), ring(sh - .03, .215 * wide, .12), ring(sh + .02, .12 * wide, .08), ring(sh + .06, .055, .055)], closed=True, cap_end=True), BLACK), (ak.tube([V((-.20 * wide, -.08, sh - .055)), V((-.09, -.08, sh - .005)), V((0, -.075, sh + .02)), V((.09, -.08, sh - .005)), V((.20 * wide, -.08, sh - .055))], [.055, .056, .062, .056, .055], ring=16, per=6), BLACK), (ak.tube([V((0, -.08, sh - .10)), V((0, -.065, sh + .07))], [.075, .050], ring=16, per=4), BLACK)]
    for s in (-1, 1): body += [(ak.tube([V((s * .19 * wide, -.08, sh - .05)), V((s * (.21 * wide + .08), .0, z + .28)), V((s * .36, .22, .80))], [.06 * wide, .048, .036], ring=14, per=8), BLACK), (ak.uv_sphere(V((s * .36, .27, .79)), (.035, .06, .025), segs=14, rings=8), BLACK), (ak.tube([V((s * .10, .05, z + .06)), V((s * .13, .45, z + .05)), V((s * .13, .50, .1))], [.09 * wide, .075, .05], ring=12, per=6), BLACK)]
    o = melt(built('Body_' + who, body), .012, 8); o.parent = e
    hp = [(ak.tube([V((0, -.01, -.09)), V((0, .01, .09))], [.052, .045], ring=14, per=3), BLACK), (ak.uv_sphere(V((0, .02, .19)), (.083, .10, .118), segs=24, rings=16), BLACK), (ak.uv_sphere(V((0, .068, .115)), (.045, .052, .040), segs=16, rings=10), BLACK)]
    hp += [(ak.tube([V((0, .108, .222)), V((0, .131, .186)), V((0, .112, .176))], [.010, .0105, .010], ring=10, per=5), BLACK), (ak.uv_sphere(V((0, .110, .157)), (.020, .013, .0075), segs=12, rings=8), BLACK), (ak.uv_sphere(V((0, .108, .143)), (.018, .013, .008), segs=12, rings=8), BLACK), (ak.uv_sphere(V((0, .098, .110)), (.019, .016, .015), segs=12, rings=8), BLACK)]
    if hood: hp += [(ak.uv_sphere(V((0, -.015, .19)), (.135, .15, .165), segs=24, rings=14), BLACK), (ak.tube([V((0, -.02, .27)), V((0, -.16, .30))], [.10, .02], ring=14, per=5), BLACK), (ak.tube([V((0, -.02, .16)), V((0, -.03, .04)), V((0, -.05, -.10))], [.128, .150, .215], ring=20, per=5), BLACK)]
    hp += [(q, m) for q, m in extra]; g = melt(built('HeadM_' + who, hp), .0045, 4); g.parent = hd; return e, hd
GUT = seated('gut', .98, 1.45, True); BLOOD = seated('blood', 1.12, .95, True)
bpy.context.view_layer.update()
# ------------------------------------------------------------------ Major Tomlin, all in black but for the vials
rig = tripo_rig.Rig('major_tomlin', 1.92); arm, mesh = rig.arm, rig.mesh; arm.scale = [rig.base * s for s in arm.scale]; up(); FL = -min((mesh.matrix_world @ V(c)).z for c in mesh.bound_box)
FC = faces.Face(rig, 'major_tomlin', 'tomlin'); FC.mouth_obj.hide_render = True; GLOW = tomlin_coat.vials(mesh, 1.0); nt = mesh.data.materials[0].node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
SKIN = bs.inputs['Base Color'].links[0].from_socket; NRM = bs.inputs['Normal'].links[0].from_socket if bs.inputs['Normal'].links else None
[nt.links.remove(l) for k in ('Base Color', 'Metallic', 'Roughness', 'Normal') for l in list(bs.inputs[k].links)]; bs.inputs['Metallic'].default_value = 0; bs.inputs['Roughness'].default_value = .62; bs.inputs['Specular IOR Level'].default_value = .12
SHOW = nt.nodes.new('ShaderNodeMix'); SHOW.data_type = 'RGBA'; SHOW.inputs[6].default_value = ak.lin('#08060a'); nt.links.new(SKIN, SHOW.inputs[7]); nt.links.new(SHOW.outputs[2], bs.inputs['Base Color'])
def aim(n, d):
    pb = arm.pose.bones[P + n]; up(); h = pb.head.copy(); D_ = arm.matrix_world.to_3x3().inverted() @ V(d); q = (pb.tail - pb.head).normalized().rotation_difference(D_.normalized()); pb.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ pb.matrix; up()
def turn(n, x=0, z=0):
    pb = arm.pose.bones[P + n]; up(); h = pb.head.copy(); pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(z), 4, 'Z') @ Matrix.Rotation(math.radians(x), 4, 'X') @ Matrix.Translation(-h) @ pb.matrix; up()
def curl(s, a):
    for f in ('Index', 'Middle', 'Ring', 'Pinky'):
        for i in (1, 2, 3): pb = arm.pose.bones[P + f'{s}Hand{f}{i}']; M = pb.bone.matrix_local.to_3x3(); pb.rotation_quaternion = (M.inverted() @ Matrix.Rotation(math.radians(a), 3, M.col[1].cross(V((0, 0, -1)))) @ M).to_quaternion()
    for i, k in ((2, .5), (3, .6)): pb = arm.pose.bones[P + f'{s}HandThumb{i}']; M = pb.bone.matrix_local.to_3x3(); pb.rotation_quaternion = (M.inverted() @ Matrix.Rotation(math.radians(a * k) * (1 if s == 'Left' else -1), 3, 'Z') @ M).to_quaternion()
def ik(s, w, pole, hand):
    """points are in his own frame: x his left, -y ahead, z up"""
    up(); a, f = arm.pose.bones[P + s + 'Arm'], arm.pose.bones[P + s + 'ForeArm']; M = arm.matrix_world; k = M.to_scale().x; LM = Matrix.LocRotScale(arm.location, arm.rotation_euler, None); w, p = LM @ V(w), LM @ V(pole); O = M @ a.head; l1, l2 = a.length * k, f.length * k; d = w - O; R = min(d.length, (l1 + l2) * .995); d.normalize(); c = (l1 * l1 + R * R - l2 * l2) / (2 * l1 * R); n = (p - O) - (p - O).dot(d) * d; e = O + d * l1 * c + n.normalized() * l1 * math.sqrt(max(0, 1 - c * c)); aim(s + 'Arm', e - O); aim(s + 'ForeArm', O + d * R - e); aim(s + 'Hand', LM.to_3x3() @ V(hand))
bpy.ops.mesh.primitive_uv_sphere_add(radius=1); PLUG = bpy.context.object; PLUG.data.materials.append(BLACK)        # stops the screen shining through his head
# Dr Mellistra: the real one, black, seated. The posing helpers above work on whichever rig `arm` is.
TOM = arm; mel = tripo_rig.Rig('dr_mellistra', 1.76); MEL = mel.arm; MEL.scale = [mel.base * s for s in MEL.scale]; mel.mesh.data.materials.clear(); mel.mesh.data.materials.append(BLACK); up(); MFL = -min((mel.mesh.matrix_world @ V(c)).z for c in mel.mesh.bound_box)
def mellistra(t):
    global arm
    arm = MEL
    for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    x, y, a = SEAT['nerve']; yaw = math.pi + a; F_ = V((math.sin(yaw), -math.cos(yaw), 0)); arm.rotation_euler = (0, 0, yaw); arm.location = V((x, y, MFL - .335)) - F_ * .13
    Rz = Matrix.Rotation(yaw, 3, 'Z'); d = lambda *q: Rz @ V(q); br = math.sin(t * 1.5); o, _ = faces.speech('lt', 'nerve', t)
    for s, m in (('Left', 1), ('Right', -1)): aim(s + 'UpLeg', d(m * .12, -1, -.06)); aim(s + 'Leg', d(m * .02, -.12, -1)); aim(s + 'Foot', d(m * .1, -.85, -.4))
    # toward him (negative z), a touch away on "rather well", back to the screen between
    look = -82 * ss(t, S_[2] - .5, S_[2] + .25) - 34 * ss(t, B['well'] - .5, B['well'] + .2) * (1 - ss(t, S_[2] - 1.6, S_[2] - .8)); z = look + 2.5 * math.sin(t * .5)
    turn('Spine1', x=1.5 + .7 * br, z=z * .12); turn('Spine2', x=.5 * br, z=z * .10); turn('Neck', x=-1, z=z * .28); turn('Head', x=-2.2 * o + 1.2 * math.sin(t * .8 + 2) - 4 * ss(t, B['well'] - .2, B['well'] + .5) * (1 - ss(t, S_[1], S_[1] + .6)), z=z * .50)
    for s, m in (('Left', 1), ('Right', -1)): aim(s + 'Arm', d(m * .42, -.16, -1)); aim(s + 'ForeArm', d(m * .16, -1, -.10)); aim(s + 'Hand', d(0, -1, -.28))
    curl('Left', 22); curl('Right', 22); arm = TOM
SX, SY, SA = SEAT['tomlin']; STAND, LIT = V((.10, 2.05, 0)), V((.06, 1.42, 0)); GAZE = 0.0
def facing(t): return ss(t, B['step'] + .25, B['step'] + .95)
def reveal(t):
    """the blow itself lights him: full colour at once, a flicker, then gone before the set dies"""
    u = t - B['hit']; return 0.0 if u < -.001 else (1 - ss(u, .60, 1.30)) * (1 if u < .12 else .82 + .18 * rnd(int(t * 24) + 31))
def tomlin(t):
    for pb in arm.pose.bones: pb.matrix_basis = Matrix.Identity(4)
    r = ss(t, B['rise'], B['rise'] + 1.05); go = ss(t, B['rise'] + .5, B['up'] + .75); yaw = math.pi + SA
    yaw = mixv(yaw, 2 * math.pi, ss(t, B['up'] - .15, B['up'] + .85)) if go else yaw                 # rises facing the screen, comes round to the camera
    st = math.sin(math.pi * go) * math.sin(3 * math.pi * go); sk = ss(t, B['step'], B['step'] + .95); st += .8 * math.sin(math.pi * sk) * (0 < sk < 1); p = V((SX, SY, 0)).lerp(STAND, go).lerp(LIT, sk); br = math.sin(t * 1.7); sit = 1 - r; F_ = V((math.sin(yaw), -math.cos(yaw), 0))
    arm.rotation_euler = (0, 0, yaw); arm.location = p + V((0, 0, FL - .46 * sit - .03 * abs(st))) - F_ * .10 * sit
    Rz = Matrix.Rotation(yaw, 3, 'Z'); d = lambda *q: Rz @ V(q)
    for s, m, g in (('Left', 1, 1), ('Right', -1, -1)):
        aim(s + 'UpLeg', d(m * (.16 * sit + .10), -1.0 * sit - .42 * st * g, -.12 * sit - 1.0 * r)); aim(s + 'Leg', d(m * .07, .12 * sit + .40 * max(0, -st * g), -1)); aim(s + 'Foot', d(m * .18, -.8, -.42))
    say = next((i for i, l in enumerate(L) if l['who'] == 'tomlin' and l['start'] - .1 <= t <= l['end'] + .1), None); o, w = faces.speech('lt', 'tomlin', t); w1 = ss(t, B['wind'] - .25, B['wind']) * (1 - ss(t, B['hit'] - .13, B['hit'])); hit = ss(t, B['hit'] - .13, B['hit']); ring_ = math.exp(-max(0, t - B['hit']) * 7) * math.sin(max(0, t - B['hit']) * 55) if t >= B['hit'] else 0
    turn('Spine1', x=2 + .8 * br + 9 * (sit) * .4 + 7 * hit - 6 * w1); turn('Spine2', x=1.2 * br * .5 + 5 * hit - 5 * w1); lean = ss(t, B['falls'] - .3, B['falls'] + .3) * (1 - ss(t, B['then'] + .4, B['then'] + 1))
    rv = facing(t); turn('Head', x=(5 * o) - 3 * r + 7 * rv, z=-13 * rv); turn('Head', x=0 + 9 * lean + 6 * hit, z=(3 * math.sin(t * 1.3) if say is not None else 1.5 * math.sin(t * .7)) + 10 * sit * ss(t, S_[1] - .3, S_[1] + .2) * (1 - ss(t, E_[1] + .2, E_[1] + .8)))
    # arms: on the rests; hanging; then up for the blow
    if sit > .02 and t < B['rise'] + 1.05: [(aim(s + 'Arm', d(m * (.30 * sit + .3), -.30 * sit + .05, -1)), aim(s + 'ForeArm', d(m * .08, -1 * sit - .25, -.05 * sit - 1 * r)), aim(s + 'Hand', d(0, -1 * sit - .1, -.12 * sit - 1 * r))) for s, m in (('Left', 1), ('Right', -1))]; cu = 25 + 20 * r
    else: [(aim(s + 'Arm', d(m * .36, .05, -1)), aim(s + 'ForeArm', d(m * .14, -.30, -1)), aim(s + 'Hand', d(m * .05, -.25, -1))) for s, m in (('Left', 1), ('Right', -1))]; cu = 45
    k = ss(t, B['then'] + .35, B['then'] + 1.25)
    if k > 0:
        for s, m in (('Left', 1), ('Right', -1)):
            wr = V((m * .40, -.22, 1.02)).lerp(V((m * .27, -.40, 1.30)), k).lerp(V((m * .52, -.30, 1.36)), w1).lerp(V((m * (.128 + .012 * abs(ring_)), -.42 + .01 * ring_, 1.28 + .006 * ring_)), hit); ik(s, wr, V((m * .75, .05, 1.0 + .25 * w1 + .28 * hit)), V((-m * (.2 + .8 * max(hit, k * .8)), -.35 * (1 - hit), .05)))
        cu = 45 + 42 * k
    curl('Left', cu); curl('Right', cu); FC.set(open_=o, jaw=o * .8, mood=(0, .8 - .25 * reveal(t), .45 * reveal(t) * (1 - w1) * (1 - hit)), blink=faces.blink_at(4, t) * (1 - w1) * (1 - hit) if reveal(t) > .5 else 0); tomlin_coat.settle(arm, sway=(5 * ring_ + 4 * abs(st), 0), flare=3 * hit + 15 * math.exp(-max(0, t - B['hit']) * 4) * (t >= B['hit']))
    GLOW.default_value = (.8 + .25 * math.sin(t * 2.2)) * (1 + 1.6 * ss(t, B['wind'] - .3, B['wind'] + .2) * (t < B['hit']) + 5 * math.exp(-max(0, t - B['hit']) * 1.4) * (t >= B['hit'])) * (1 - ss(t, B['red'] - .7, B['red']))
    return p, yaw
# ------------------------------------------------------------------ light: the monitor, and a little cold rim from behind
def area(n, loc, to, e, c, s, sy=None):
    o = bpy.data.objects.new(n, bpy.data.lights.new(n, 'AREA')); o.data.energy, o.data.color, o.data.size = e, c, s; COL.objects.link(o); o.location = loc; o.rotation_euler = (V(to) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    if sy: o.data.shape = 'RECTANGLE'; o.data.size_y = sy
    return o
TVL = area('TvLight', TVC + V((0, -.32, 0)), (0, 0, 1.0), 60, (.5, .8, 1), TVW, TVH); TVL.data.volume_factor = .10; RIM = [area('RimV', (-4.6, -3.4, 3.8), (-.8, .2, 1.1), 55, (.55, .35, 1), 1.2), area('RimB', (4.6, -3.4, 3.8), (1.2, .2, 1.1), 40, (.45, .5, 1), 1.2)]
VL = bpy.data.objects.new('VialLight', bpy.data.lights.new('VialLight', 'POINT')); VL.data.color = (1, .08, .08); VL.data.shadow_soft_size = .08; COL.objects.link(VL)
KN = bpy.data.objects.new('Knuckle', bpy.data.lights.new('Knuckle', 'POINT')); KN.data.color = (1, .10, .05); KN.data.shadow_soft_size = .05; KN.data.use_custom_distance, KN.data.cutoff_distance = True, 3.0; KN.data.volume_factor = .12; COL.objects.link(KN)
# the pool of light he steps into
SPOT = bpy.data.objects.new('Spot', bpy.data.lights.new('Spot', 'SPOT')); COL.objects.link(SPOT); SPOT.location = (.42, .72, 4.2); SPOT.rotation_euler = (V((.06, 1.30, 0)) - SPOT.location).to_track_quat('-Z', 'Y').to_euler(); SPOT.data.spot_size, SPOT.data.spot_blend = math.radians(19), .35; SPOT.data.color = (1, .86, .68); SPOT.data.shadow_soft_size = .06; SPOT.data.volume_factor = .8
KEY = area('Key', (.95, .25, 2.25), (.06, 1.42, 1.62), 0, (1, .84, .68), .5); KEY.data.volume_factor = 0
# the blow: sparks, a ring and short arcs, all one mesh each, rebuilt every frame
def additive(n, col, k):
    m = bpy.data.materials.new(n); m.use_nodes = True; q = m.node_tree; q.nodes.clear(); e, tr, ad, o = [q.nodes.new('ShaderNode' + x) for x in ('Emission', 'BsdfTransparent', 'AddShader', 'OutputMaterial')]; e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k
    q.links.new(e.outputs[0], ad.inputs[0]); q.links.new(tr.outputs[0], ad.inputs[1]); q.links.new(ad.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'; return m, e.inputs[1]
FXM = {'hot': additive('Hot', (1, .045, .015), 6), 'red': additive('Red', (1, .008, .006), 4), 'ring': additive('Ring', (1, .02, .012), 1)}; FXO = {}
for k_, (m_, _) in FXM.items(): o = bpy.data.objects.new('Fx_' + k_, bpy.data.meshes.new('Fx_' + k_)); o.data.materials.append(m_); o.visible_shadow = False; COL.objects.link(o); FXO[k_] = o
def streak(vs, fs, a, b, w):
    d = b - a; n = d.cross(cam.matrix_world.to_quaternion() @ V((0, 0, 1))); n = n.normalized() * w if n.length > 1e-6 else V((w, 0, 0)); i = len(vs); vs += [a, a.lerp(b, .7) + n, b, a.lerp(b, .7) - n]; fs.append((i, i + 1, i + 2, i + 3))
def sparks(t):
    u = t - B['hit']; geo = {k: ([], []) for k in FXO}; O = KN.location.copy()
    if 0 <= u < 1.4:
        X, Y, Z = [cam.matrix_world.to_quaternion() @ V(q) for q in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]; g = V((0, 0, -4.2)); dr = 2.6
        for i in range(190):
            a = 2 * math.pi * rnd(i); sp = 1.0 + 4.6 * rnd(i + 200) ** 1.6; v = (X * math.cos(a) + Y * (math.sin(a) + .25) + Z * (.7 * rnd(i + 400) - .15)) * sp; life = .28 + .85 * rnd(i + 600)
            if u > life: continue
            at = lambda q: O + v * (1 - math.exp(-dr * max(0, q))) / dr + g * max(0, q) ** 2 / 2; f = 1 - u / life; streak(*geo['hot' if i % 3 == 0 else 'red'], at(u - .045), at(u + .012), (.0016 + .0032 * rnd(i + 800) ** 2) * (.35 + .65 * f))
        if u < .34:                                                             # arcs jump off his knuckles, new ones every frame
            for j in range(9):
                a = 2 * math.pi * rnd(j * 7 + int(t * 24) * 13); L_ = (.16 + .34 * rnd(j + int(t * 24) * 5)) * (1 - u / .5); q = O.copy()
                for s_ in range(6): n = O + (X * math.cos(a) + Y * math.sin(a)) * L_ * (s_ + 1) / 6 + (X * (rnd(j * 31 + s_ + int(t * 24)) - .5) + Y * (rnd(j * 17 + s_ * 3 + int(t * 24)) - .5)) * .07; streak(*geo['red' if j % 2 else 'hot'], q, n + (n - q) * .15, .0034 * (1 - s_ / 8)); q = n
        if u < .4:
            e = 1 - (1 - u / .4) ** 2; vs, fs = geo['ring']; r0, r1 = .04 + 1.15 * e, .04 + 1.15 * e + .030 * (1 - u / .4) + .003
            for i in range(72): c_ = X * math.cos(i / 36 * math.pi) + Y * math.sin(i / 36 * math.pi); vs += [O + c_ * r0, O + c_ * r1]; j = 2 * ((i + 1) % 72); fs.append((2 * i, 2 * i + 1, j + 1, j))
            FXM['ring'][1].default_value = 1.6 * (1 - u / .4) ** 1.5
    for k, (vs, fs) in geo.items(): me = FXO[k].data; me.clear_geometry(); me.from_pydata([tuple(v) for v in vs], [], fs); me.update(); FXO[k].hide_render = not fs
w = bpy.data.worlds.new('w'); SC.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .008, .018, 1)
vm = bpy.data.materials.new('Haze'); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.clear(); vs_, vo = nt.nodes.new('ShaderNodeVolumeScatter'), nt.nodes.new('ShaderNodeOutputMaterial'); vs_.inputs['Density'].default_value = .035; vs_.inputs['Anisotropy'].default_value = .35; nt.links.new(vs_.outputs[0], vo.inputs['Volume']); box('Haze', (0, -.5, 2.2), (10.6, 9.8, 4.5), vm, 0)
# the picture
FR = {}
def shot_tv(t):
    """which frame of the fight is on the screen, and how far in the camera has gone"""
    a = B['on'] + .45; u = t - a
    if u < 2.2: return 880 + u * 24 * 1.15, 1
    if u < 4.3: return 988 + (u - 2.2) * 24, 1
    n = 1062 + (u - 4.3) * 24
    if n > 1098: q = (n - 1098) % 40; n = 1098 - (q if q < 20 else 40 - q)
    return n, 1 + 1.7 * ss(t, E_[0] + .1, E_[0] + .9)                                                    # the watchers zoom in on her
def picture(t):
    n, z = shot_tv(t); i = int(min(1100, max(0, n)))
    if i not in FR:
        if len(FR) > 6: FR.clear()
        im = bpy.data.images.load(os.path.join(H, 'tv_lt', f'g{i:04d}.jpg')); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); FR[i] = a.reshape(im.size[1], im.size[0], 4)[..., :3].copy(); bpy.data.images.remove(im)
    a = FR[i]; h, w_ = a.shape[:2]; yy, xx = np.mgrid[0:336, 0:576].astype(np.float32); u, v = xx / 575, yy / 335; g = np.random.default_rng(int(t * 24)); cx, cy = mixv(.5, .74, min(1, (z - 1) / 1.7)), mixv(.5, .2, min(1, (z - 1) / 1.7)); jit = .0012 * np.sin(yy * .9 + t * 60)
    X = np.clip((cx + (u - .5) / z + jit), 0, 1) * (w_ - 1); Y = np.clip(cy + (v - .5) / z, 0, 1) * (h - 1); o = np.stack([a[Y.astype(int), np.clip(X + s * 1.4, 0, w_ - 1).astype(int), c] for c, s in ((0, -1), (1, 0), (2, 1))], -1)
    o = o ** .92 * 1.12; o *= (.86 + .14 * np.sin(yy * math.pi / 1.5))[..., None]; o += (g.random((336, 576, 1)) - .5) * .05
    fx, fy = .72, .27                                                                                     # a camera's corner marks, and a violet light: recording
    if z > 1.6 and t < B['hit']:
        for sx in (-1, 1):
            for sy in (-1, 1): X0, Y0 = int((.5 + sx * .17) * 576), int((.5 + sy * .30) * 336); o[Y0 - 2:Y0 + 2, min(X0, X0 - sx * 34):max(X0, X0 - sx * 34)] = (.75, .55, 1); o[min(Y0, Y0 - sy * 34):max(Y0, Y0 - sy * 34), X0 - 2:X0 + 2] = (.75, .55, 1)
    if t % 1.2 < .7: o[(xx - 548) ** 2 + (yy - 312) ** 2 < 42] = (.75, .35, 1)
    st = max(1 - ss(t, B['on'] + .1, B['on'] + .6), ss(t, B['hit'] - .01, B['hit'] + .05)) + .5 * (abs(t - (B['on'] + 2.65)) < .06) + .5 * (abs(t - (B['on'] + 4.75)) < .06)
    if st > 0: sn = g.random((336, 576, 1)) ** 1.6; sn = sn * (.75 + .35 * np.sin(yy * .05 - t * 30))[..., None]; o = o * (1 - min(1, st)) + sn * np.array([.85, .92, 1.0]) * min(1, st)
    k = ss(t, B['on'], B['on'] + .18) * (1 - ss(t, B['dark'] - .12, B['dark'])); band = .004 + .5 * ss(t, B['on'] + .08, B['on'] + .3) * (1 - ss(t, B['dark'] - .22, B['dark'] - .08)); o *= k * (np.abs(v - .5) < band)[..., None] * (1 + 1.5 * (band < .3))
    o = np.clip(o, 0, 1.6); IMG.pixels.foreach_set(np.concatenate([o, np.ones((336, 576, 1))], -1).astype(np.float32).ravel()); IMG.update(); m = o.mean((0, 1)); return m
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(cam); SC.camera = cam; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
def camera(t):
    """(from, to, lens, focus, shake)"""
    sh = 0
    if t < E_[0] - 2.35:                                                    # 1: the picture; then back, and back, until we see who is watching
        k = ss(t, B['pull'], S_[0] + 1.9); a, b, l = V((.0, 1.05, 2.02)).lerp(V((-.1, -4.5, 1.75)), k), V((0, 4, 2.04)).lerp(V((0, 3, 1.62)), k), mixv(38, 33, k); return a, b, l, mixv(2.9, 4.4, k), 0
    if t < B['chair'] - .12: q = t - E_[0] + 2.35; return V((-2.45 + .05 * q, -1.75, 1.52)), V((.15, 1.2, 1.40)), 33, 2.6, 0               # 2: along the row from behind her
    if t < S_[2] - .3: q = ss(t, B['chair'] - .12, S_[2]); return V((.62 - .16 * q, 1.75 - .3 * q, 1.18)), V((.05, -.4, .86)), 44, 2.0, 0     # 3: the empty chair
    if t < B['rise'] + .25: q = t - S_[2]; return V((-1.36 + .04 * q, -1.75, 1.26)), V((-.84, 1.4, 1.47)), 48, 1.75, 0                         # 4: her outline on the glow
    if t < B['front']: q = ss(t, B['rise'], B['front']); return V((-.55, -2.9 + .3 * q, 1.30)), V((.42, 1.2, 1.42 + .12 * q)), 34, 3.6, 0        # 5: he gets up, and walks into the light
    q = ss(t, B['front'], B['step'] + .5); m = ss(t, B['step'], B['step'] + 1.25); u = t - B['hit']; s = math.exp(-u * 4.2) if u >= 0 else 0; pu = ss(t, B['step'] + 1.2, B['hit'])          # 6: from below, the screen behind him; he steps into the light, and we go to his face
    a = V((-.12 + .10 * q, .22 + .10 * q, 1.04)).lerp(V((-.10, -.04 + .06 * pu, 1.24)), m); a.y -= .10 * s; return a, V((.09, 2.05, 1.46)).lerp(V((.05, 1.42, 1.535)), m), 29, mixv(1.85, 1.40 - .06 * pu, m), s
def apply(t):
    p, yaw = tomlin(t); m = picture(t); lum = float(m.mean()); TVL.data.energy = 330 * min(.75, lum + .02); c = m / max(m.max(), 1e-3); TVL.data.color = [float(x) for x in c * .75 + .25]
    dk = 1 - ss(t, B['hit'] + .1, B['dark'] + .1); intro = ss(t, B['pull'], S_[0] + 1); fr = .12 + .6 * reveal(t) if t >= B['front'] else 1; RIM[0].data.energy, RIM[1].data.energy = 130 * dk * intro * fr, 100 * dk * intro * fr; LED.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 7 * dk * (.6 + .4 * (t % 1.6 < 1))
    F_ = V((math.sin(yaw), -math.cos(yaw), 0)); R_ = V((F_.y, -F_.x, 0)) * -1; hip = arm.matrix_world @ arm.pose.bones[P + 'Hips'].head; VL.location = hip + F_ * .14 + V((-math.cos(yaw), -math.sin(yaw), 0)) * .34 + V((0, 0, .02)); VL.data.energy = 1.6 * GLOW.default_value
    a, b, l, f, s = camera(t); a = a + V((.012 * math.sin(t * .9), 0, .008 * math.sin(t * 1.3))) + V((rnd(int(t * 24)) - .5, 0, rnd(int(t * 24) + 50) - .5)) * .20 * s
    cam.location = a; cam.rotation_euler = (b - a).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = l; cam.data.dof.focus_distance = f; up()
    hb = arm.pose.bones[P + 'Head']; hm = arm.matrix_world @ hb.matrix; PLUG.matrix_world = Matrix.LocRotScale(hm @ V((0, hb.length * .42, .0)), hm.to_quaternion(), V((.058, .085, .068)))
    KN.location = arm.matrix_world @ ((arm.pose.bones[P + 'LeftHandMiddle1'].head + arm.pose.bones[P + 'RightHandMiddle1'].head) / 2) + F_ * .18; u = t - B['hit']; KN.data.energy = 60 * math.exp(-u * 5) * (1 - .35 * rnd(int(t * 24) + 9)) * (u >= 0) if u >= 0 else 0; sparks(t); r = reveal(t); SHOW.inputs[0].default_value = r; FC.mouth_obj.hide_render = r < .05; pw = (1 if u < 0 else (.35 + .65 * (rnd(int(t * 24) + 70) > .45))) * (1 - ss(t, B['dark'] - .5, B['dark'] - .42)) * (t >= B['front']); SPOT.data.energy = 0; KEY.data.energy = 34 * r
    mellistra(t)
    for (e, hd), sd, who in ((GUT, 2, 'gut'), (BLOOD, 3, 'blood')):
        x, z = 1.2 * math.sin(t * .8 + sd * 2), 3 * math.sin(t * .5 + sd) + {'gut': -14, 'blood': 16}[who] * ss(t, B['rise'] + .5, B['rise'] + 1.2)
        hd.rotation_euler = (math.radians(x), 0, math.radians(z)); e.scale = (1, 1, 1 + .004 * math.sin(t * 1.5 + sd))
SC.render.engine = 'BLENDER_EEVEE'; SC.view_settings.view_transform = 'Standard'; SC.view_settings.exposure = .55; SC.eevee.taa_render_samples = int(val('--samples', 32)); SC.eevee.volumetric_tile_size = '4'; half = '--half' in A; SC.render.resolution_x, SC.render.resolution_y = (640, 360) if half else (1280, 720)
def go(t, path): apply(t); SC.render.filepath = path; bpy.ops.render.render(write_still=True)
if val('--stills'):
    d = os.path.join(H, 'stills_lt'); os.makedirs(d, exist_ok=True)
    for q in val('--stills').split(','): go(float(B[q] if q in B else q), os.path.join(d, f's_{q}.png')); print('STILL', q, flush=True)
if val('--frames'):
    d = os.path.join(H, val('--out', 'frames_lt')); os.makedirs(d, exist_ok=True)
    for r in val('--frames').split(','):
        a, b = (int(x) for x in r.split('-'))
        for i in range(a, b + 1, int(val('--step', 1))):
            p = os.path.join(d, f'f{i:04d}.png')
            if not os.path.exists(p): go(i / FPS, p)
