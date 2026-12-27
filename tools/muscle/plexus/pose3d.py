"""Poses and draws the Tripo Plexus Keeper for the game (no rig file needed).
  blender -b --python tools/muscle/plexus/pose3d.py -- <raw folder> [names,with,commas]       then post3d.py
The Keeper is 1 unit tall and faces -Y. Upper (gold) arms: up + fup; lower (silver) arms: lo + flo; R is -X. Angles in degrees: +Y lowers the L arm and
raises the R one, +X nods forward. Mirror() makes a pose for both sides at once: positive lowers."""
import math, os, sys
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', '..', '..', 'cinematic', 'tripo', 'plexus_keeper')
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; ONLY = A[1].split(',') if len(A) > 1 else None; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(D, 'plexus_keeper_120k.glb'))
ob = next(o for o in bpy.data.objects if o.type == 'MESH'); me = ob.data; ob.matrix_world = Matrix.Identity(4)
if me.has_custom_normals: ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free()
n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); R0 = co.reshape(-1, 3).copy()
if R0[:, 2].min() < -.05: R0 = np.c_[R0[:, 0], -R0[:, 2], R0[:, 1]]
print('BOX', R0.min(0).round(2), R0.max(0).round(2))
X, Y, Z = R0.T; sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def seg(a, b, ax):                              # distance from a line, in the picture plane
    p = np.c_[ax, Z]; a, b = np.array(a), np.array(b); t = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(p - a - t[:, None] * (b - a), axis=1)
W = {}
for s, k in (('R', -1), ('L', 1)):
    ax = X * k; g = np.minimum(seg((.15, .695), (.23, .69), ax), seg((.23, .69), (.41, .74), ax)); l = np.minimum(seg((.105, .64), (.17, .56), ax), seg((.17, .56), (.33, .45), ax))
    up = (g < .055) & (ax > .14) & (g <= l) & (Z < .79); lo = (l < .06) & (ax > .088) & ~up & (Z < .60 + .7 * ax - .02)
    W['up' + s] = np.where(up, sm(ax, .145, .18) * (1 - sm(ax, .215, .255)), 0); W['fup' + s] = np.where(up, sm(ax, .215, .255), 0)
    W['lo' + s] = np.where(lo, sm(ax, .088, .115) * (1 - sm(ax, .155, .195)), 0); W['flo' + s] = np.where(lo, sm(ax, .155, .195), 0)
free = 1 - np.clip(sum(W.values()), 0, 1); hd = free * sm(Z, .765, .80); hd = np.where((Z > .735) & (np.abs(X) > .10), free, hd); W['head'] = hd
r = free - hd; W['chest'] = r * sm(Z, .40, .62); W['hips'] = r - W['chest']
tend = sm(np.abs(X), .07, .30) * (Z > .72) * (hd > .5)
J = dict(hips=(None, (0, 0, .25)), chest=('hips', (0, 0, .50)), head=('chest', (0, .005, .785)), upR=('chest', (-.155, 0, .695)), upL=('chest', (.155, 0, .695)), fupR=('upR', (-.235, 0, .69)), fupL=('upL', (.235, 0, .69)),
         loR=('chest', (-.10, 0, .64)), loL=('chest', (.10, 0, .64)), floR=('loR', (-.175, 0, .56)), floL=('loL', (.175, 0, .56)))
rot = lambda a: Matrix.Rotation(math.radians(a[2]), 4, 'Z') @ Matrix.Rotation(math.radians(a[1]), 4, 'Y') @ Matrix.Rotation(math.radians(a[0]), 4, 'X')
def skin(p):
    B = R0.astype(np.float64).copy(); t = p.get('t', 0) * 2 * math.pi; sg = np.sign(X)
    B[:, 2] += tend * (.030 * np.sin(t + np.abs(X) * 16 + Z * 9) + p.get('tz', 0)); B[:, 0] += sg * tend * .012 * np.cos(t + Z * 20)      # the hair streams
    low = 1 - sm(Z, 0, .5); B[:, 0] += low * (.016 * math.sin(t) + p.get('rx', 0)); B[:, 0] *= 1 + low * (p.get('flare', 0) + .025 * math.cos(t)); B[:, 2] += low * (1 - sm(Z, 0, .08)) * .008 * np.sin(np.arctan2(Y, X) * 5 + t)
    M = {}
    for b, (par, j) in J.items(): T = Matrix.Translation(j); L = T @ rot(p.get(b, (0, 0, 0))) @ T.inverted(); M[b] = M[par] @ L if par else L
    H = np.c_[B, np.ones(n)]; tot = sum(W.values()); out = np.zeros((n, 3))
    for b, w in W.items(): i = w > 1e-4; out[i] += (H[i] @ np.array(M[b])[:3].T) * (w[i] / tot[i])[:, None]
    out[:, 2] *= p.get('sq', 1); e = M['head'] @ Vector((0, -.09, .884)); return out, (e.x, e.z * p.get('sq', 1))
nt = me.materials[0].node_tree; N, L = nt.nodes, nt.links; bs = next(q for q in N if q.type == 'BSDF_PRINCIPLED'); tex = bs.inputs['Base Color'].links[0].from_node
eye = me.attributes.new('eye', 'FLOAT', 'POINT'); eye.data.foreach_set('value', ((np.hypot(X, Z - .884) < .034) & (Y < -.03)).astype(np.float32))
at = N.new('ShaderNodeAttribute'); at.attribute_name = 'eye'; L.new(tex.outputs[0], bs.inputs['Emission Color']); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value, mu.inputs[2].default_value = .8, .06; L.new(at.outputs['Fac'], mu.inputs[0]); L.new(mu.outputs[0], bs.inputs['Emission Strength'])
me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.color_mode = 'RGBA'; sc.eevee.taa_render_samples = 16
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value, bg.inputs[1].default_value = (.50, .58, .80, 1), .55
def sun(e, c, d): o = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); o.data.energy, o.data.color = e, c; o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
sun(2.3, (1, .93, .82), (.6, .8, -.7)); sun(1.5, (1, .68, .3), (.9, -.7, -.1)); sun(1.8, (.4, .68, 1), (-.9, -.7, -.1))          # warm rim on the arms' side, blue on the legs'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
S = lambda t: math.sin(t * 2 * math.pi)
def mir(**k): o = {}; [o.update({b + 'L': v, b + 'R': (v[0], -v[1], -v[2])}) for b, v in k.items()]; return o
P = {}
for i in range(4): t = i / 4; P[f'idle{i}'] = dict(mir(up=(0, 6 + 5 * S(t), 0), fup=(0, -8 + 7 * S(t - .2), 0), lo=(0, 4 * S(t + .4), 0), flo=(0, -6 + 6 * S(t + .2), 0)), t=t, head=(0, 2.5 * S(t), 0), chest=(1.5 * S(t), 0, 0))
P['cast0'] = dict(mir(up=(0, -44, 0), fup=(0, -26, 0), lo=(0, -30, 0), flo=(0, 14, 0)), t=.1, head=(-6, 0, 0), chest=(-4, 0, 0), tz=.03, flare=.06)
P['cast1'] = dict(mir(up=(0, -34, 0), fup=(0, -44, 0), lo=(0, -40, 0), flo=(0, 2, 0)), t=.6, head=(-4, 0, 0), chest=(-3, 0, 0), tz=.045, flare=.08)
P['tap0'] = dict(upR=(0, 10, 0), fupR=(0, 20, 0), upL=(0, -14, 0), fupL=(0, -20, 0), loL=(0, -72, 0), floL=(0, -40, 0), loR=(0, 8, 0), floR=(0, 6, 0), t=.2, chest=(0, -8, 0), head=(0, 4, 0), tz=.02)
P['tap1'] = dict(upR=(0, 34, 0), fupR=(0, 24, 0), upL=(0, 18, 0), fupL=(0, 10, 0), loL=(0, 40, 0), floL=(0, 8, 0), loR=(0, 20, 0), floR=(0, 10, 0), t=.7, hips=(0, 6, 0), chest=(14, 10, 0), head=(6, -2, 0), sq=.93, tz=.05, flare=.12)
for i, q in enumerate((1, -1)): P[f'weave{i}'] = dict(mir(up=(0, -26, 0), fup=(0, -30, 0), lo=(0, -52, 0), flo=(0, -8, 0)), t=.25 + .5 * i, head=(-8, 3 * q, 0), chest=(-5, 2 * q, 0), tz=.05, flare=.10); P[f'weave{i}']['upL'] = (0, -26 - 9 * q, 0); P[f'weave{i}']['upR'] = (0, 26 - 9 * q, 0); P[f'weave{i}']['loL'] = (0, -52 + 9 * q, 0); P[f'weave{i}']['loR'] = (0, 52 + 9 * q, 0)
for i, q in enumerate((1, -1)): P[f'limp{i}'] = dict(mir(up=(0, 58, 0), fup=(0, 34, 0), lo=(0, 30, 0), flo=(0, 24, 0)), t=.1 + .5 * i, hips=(6, 1.5 * q, 0), chest=(16, 2.5 * q, 0), head=(26, 6 * q, 0), sq=.94, tz=-.10, flare=.05)
P['bow'] = dict(upL=(0, 24, 64), fupL=(0, 0, 74), upR=(0, -20, 0), fupR=(0, -10, 0), loL=(0, 10, 0), floL=(0, 6, 0), loR=(0, 0, 0), floR=(0, 10, 0), t=.3, hips=(9, 0, 0), chest=(22, 0, 0), head=(22, 0, 0), tz=-.05)
P['port'] = dict(P['idle0'])
PX, CW, CH = 116, 132, 144                           # world pixels to a unit, and the frame; the hem stands 6 px above its lower edge
for name, p in P.items():
    if ONLY and name not in ONLY: continue
    v, e = skin(p); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.update(); port = name == 'port'
    sc.render.resolution_x, sc.render.resolution_y = (768, 768) if port else (CW * 6, CH * 6); cam.data.ortho_scale = .40 if port else CH / PX
    c = Vector((0, 0, .855)) if port else Vector((0, 0, (CH / 2 - 6) / PX)); f = Vector((.35, .93, 0)).normalized() if port else Vector((0, 1, 0)); cam.location = c - f * 5; cam.rotation_euler = f.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True); print('SPRITE', name, 'EYE', round(e[0] * PX, 1), round(e[1] * PX, 1), flush=True)
