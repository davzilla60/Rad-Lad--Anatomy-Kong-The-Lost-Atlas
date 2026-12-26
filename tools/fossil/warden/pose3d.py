"""Poses and draws the Tripo Wild Warden for the game: joints, tail, ears, cloak and face are all moved here (no rig file needed).
  blender -b --python tools/fossil/warden/pose3d.py -- <raw folder> [names,with,commas]       then post3d.py
His front is -Y, his right (the skull shoulder) is -X; he is 1 unit tall. Angles are degrees about the world axes:
+X leans or nods forward, +Y lowers his left arm (-Y his right), +Z swings his right arm forward (-Z his left)."""
import os, sys, math
import bpy, bmesh
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', '..', '..', 'cinematic', 'tripo', 'wild_warden')
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; ONLY = A[1].split(',') if len(A) > 1 else None
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(D, 'wild_warden_120k.glb'))
ob = next(o for o in bpy.data.objects if o.type == 'MESH'); me = ob.data; ob.matrix_world = Matrix.Identity(4)
if me.has_custom_normals: ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.mesh.customdata_custom_splitnormals_clear()
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free()      # the file splits him along the texture's seams
n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); R0 = co.reshape(-1, 3).copy()
if np.ptp(R0[:, 1]) > np.ptp(R0[:, 2]) * 1.05 or R0[:, 2].min() < -.05: R0 = np.c_[R0[:, 0], -R0[:, 2], R0[:, 1]]
print('BOX', R0.min(0).round(2), R0.max(0).round(2))
# colour of each vertex, to tell leaf from fur
mat = me.materials[0]; nt = mat.node_tree; N = nt.nodes; bs = next(x for x in N if x.type == 'BSDF_PRINCIPLED')
tex = bs.inputs['Base Color'].links[0].from_node; im = tex.image; w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)
uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) % 1; vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
col = np.zeros((n, 3), np.float32); col[vi] = px[(uv[:, 1] * (h - 1)).astype(int), (uv[:, 0] * (w - 1)).astype(int), :3]
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
X, Y, Z = R0.T; green = col[:, 1] > col[:, 0] * 1.02; fur = (col[:, 0] > col[:, 1] * 1.25)
tail = fur & (Z > .19) & (Y > np.where((Z > .42) & (Z < .62), -.004, -.03)) & (X < .12)
cloak = green & (Z < .53) & (Y > -.14) & ~tail
plume = green & (Z > .66) & (Y > -.10)
ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); deg = np.maximum(np.bincount(ed.ravel(), minlength=n), 1)
def calm(m, k=6):                                # evens a mask out over the surface, so no single stray point is left behind
    v = m.astype(np.float64)
    for _ in range(k): v = (v + (np.bincount(ed[:, 0], v[ed[:, 1]], n) + np.bincount(ed[:, 1], v[ed[:, 0]], n)) / deg) / 2
    return v > .5
tail, cloak = calm(tail, 4), calm(cloak, 4) & ~calm(tail, 4)
bone = calm((X < -.125) & (X > -.32) & (Z > .53) & (Z < .69) & (Y < -.05) & (Y > -.29) & ((col[:, 0] < col[:, 1] * 1.5) | (col[:, 0] < .34)) & ~green, 5)
lamp = (Y < -.318) & (np.abs(X - .027) < .06) & (Z > .27) & (Z < .52)
bulb = calm((col[:, 0] > .75) & (col[:, 1] > .62) & (col[:, 2] < .55) & lamp, 3)
print('MASKS', tail.sum(), cloak.sum(), bone.sum(), lamp.sum(), bulb.sum())
# the tail and the shoulder skull are fused to him where they touch: cut them free, so nothing stretches between them
fv = vi.reshape(-1, 3); fz = Z[fv].mean(1); t3, b3 = tail[fv].sum(1), bone[fv].sum(1)
cut = ((t3 > 0) & (t3 < 3) & (fz > .33)) | ((b3 > 0) & (b3 < 3)); print('CUT', cut.sum())
# weights: each part's share, then what is left goes down to the chest and hips
W = {}
side = {'R': -1, 'L': 1}
for s, k in side.items():
    ax = X * k; arm = ~tail & ~cloak & (Z > .43) & (Z < .64) & (Y < -.03) & ~bone
    W['arm' + s] = np.where(arm, sm(ax, .17, .25), 0) * (1 - sm(ax, .27, .33)); W['fore' + s] = np.where(arm, sm(ax, .27, .33), 0)
    leg = ~tail & ~cloak & (Z < .24); W['leg' + s] = np.where(leg, sm(ax, .05, .13) * (1 - sm(Z, .06, .20)), 0)
    W['ear' + s] = np.where(fur & (Z > .83) & (Y > -.215) & (ax > .02), sm(Z, .85, .93), 0)
used = sum(W.values()); W['tail'] = tail.astype(np.float32); W['cloak'] = cloak.astype(np.float32)
used = np.clip(used, 0, 1); free = np.where(tail | cloak, 0, 1 - used)
hd = sm(Z, .575, .655) * np.where(green & (Z < .68), .25, 1); hd = np.where(bone | lamp, 0, hd); hd = np.where(plume, .55, hd)
W['head'] = free * hd; r = free * (1 - hd); up = np.where(lamp, 1, sm(Z, .30, .44)); W['chest'] = r * up; W['hips'] = r * (1 - up)
J = dict(hips=(None, (0, -.17, .20)), chest=('hips', (0, -.15, .34)), head=('chest', (0, -.14, .61)), earR=('head', (-.10, -.15, .86)), earL=('head', (.12, -.15, .86)),
         armR=('chest', (-.19, -.17, .545)), foreR=('armR', (-.30, -.17, .55)), armL=('chest', (.20, -.17, .545)), foreL=('armL', (.31, -.17, .55)),
         legR=(None, (-.17, -.17, .17)), legL=(None, (.17, -.17, .17)), tail=('hips', (-.10, .02, .27)), cloak=('chest', (0, -.05, .55)))
H = {k: np.c_[R0, np.ones(n)] for k in ('x',)}['x']
def rot(a): return (Matrix.Rotation(math.radians(a[2]), 4, 'Z') @ Matrix.Rotation(math.radians(a[1]), 4, 'Y') @ Matrix.Rotation(math.radians(a[0]), 4, 'X'))
def turn(P, c, ang, axis):                       # a different angle for every vertex
    q = P - c; s, k = np.sin(ang), np.cos(ang); i, j = ((1, 2), (2, 0), (0, 1))[axis]; o = q.copy(); o[:, i] = q[:, i] * k - q[:, j] * s; o[:, j] = q[:, i] * s + q[:, j] * k; return o + c
def skin(p):
    B = R0.copy().astype(np.float64)
    c = np.array(J['tail'][1]); d = np.linalg.norm(B - c, axis=1); g = sm(d, .03, .62); t = p.get('tail', (0, 0, 0))       # the tail bends more the further out it is
    m = tail; q = B[m]
    for ax in range(3): q = turn(q, c, np.radians(t[ax]) * g[m], ax)
    B[m] = q; c = np.array(J['cloak'][1]); m = cloak; q = B[m]; k = p.get('cloak', (0, 0)); g = sm(.55 - q[:, 2], 0, .5); q = turn(q, c, np.radians(k[0]) * g, 0); q[:, 0] *= 1 + k[1] * g; B[m] = q
    M = {}
    for b, (par, j) in J.items():
        T = Matrix.Translation(j); L = T @ rot(p.get(b, (0, 0, 0)) if b not in ('tail', 'cloak') else (0, 0, 0)) @ T.inverted(); M[b] = (M[par] @ L) if par else (Matrix.Translation(p.get('up', (0, 0, 0))) @ L if b == 'hips' else Matrix.Translation(p.get('feet', (0, 0, 0))) @ L)
    B1 = np.c_[B, np.ones(n)]; tot = sum(W.values()); out = np.zeros((n, 3))
    for b, wt in W.items():
        i = wt > 1e-4; out[i] += (B1[i] @ np.array(M[b])[:3].T) * (wt[i] / tot[i])[:, None]
    out *= np.array(p.get('sq', (1, 1, 1)))
    Rm = np.array((Matrix.Translation((0, -.15, .45)) @ rot(p.get('all', (0, 0, 0))) @ Matrix.Translation((0, .15, -.45)))); return np.c_[out, np.ones(n)] @ Rm[:3].T + np.array(p.get('off', (0, 0, 0)))
# the face: a picture laid over it from the front (faces.py draws them), and a glow on the lantern and the glyph
at = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', R0.astype(np.float32).ravel())
gl = me.attributes.new('glow', 'FLOAT', 'POINT'); gl.data.foreach_set('value', bulb.astype(np.float32))
L = nt.links; new = lambda t, **k: (lambda q: [setattr(q, a, b) for a, b in k.items()] and q or q)(N.new(t))
ar = new('ShaderNodeAttribute', attribute_name='rest'); sp = new('ShaderNodeSeparateXYZ'); L.new(ar.outputs['Vector'], sp.inputs[0])
def mth(op, a, b): q = new('ShaderNodeMath', operation=op); [L.new(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return q.outputs[0]
u = mth('ADD', mth('DIVIDE', sp.outputs[0], .4), .5 - .008 / .4); v = mth('DIVIDE', mth('SUBTRACT', sp.outputs[2], .55), .4); cb = new('ShaderNodeCombineXYZ'); L.new(u, cb.inputs[0]); L.new(v, cb.inputs[1])
fi = new('ShaderNodeTexImage', extension='CLIP'); L.new(cb.outputs[0], fi.inputs[0]); front = mth('LESS_THAN', sp.outputs[1], -.20)
mix = new('ShaderNodeMix', data_type='RGBA'); L.new(mth('MULTIPLY', fi.outputs['Alpha'], front), mix.inputs['Factor']); L.new(tex.outputs[0], mix.inputs[6]); L.new(fi.outputs[0], mix.inputs[7]); L.new(mix.outputs[2], bs.inputs['Base Color'])
sc_ = new('ShaderNodeSeparateColor'); L.new(tex.outputs[0], sc_.inputs[0]); cy = mth('MULTIPLY', mth('GREATER_THAN', mth('SUBTRACT', sc_.outputs[2], sc_.outputs[0]), .22), .9); ga = new('ShaderNodeAttribute', attribute_name='glow')
L.new(tex.outputs[0], bs.inputs['Emission Color']); L.new(mth('ADD', cy, mth('MULTIPLY', ga.outputs['Fac'], .38)), bs.inputs['Emission Strength'])
FACE = {k: bpy.data.images.load(os.path.join(OUT, f'face_{k}.png')) for k in ('calm', 'shut', 'angry', 'shout', 'ouch')}
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(cut)], context='FACES_ONLY')
UV = np.zeros((n, 2)); UV[vi] = uv; pick = lambda want, m: UV[np.flatnonzero(m)[np.abs(col[m] - want).sum(1).argmin()]]
lay = bm.loops.layers.uv.active; bm.verts.ensure_lookup_table()
for m, c in ((tail, (.60, .24, .10)), (bone, (.10, .05, .04))):      # cap the openings: fur in the tail, dark in the skull
    e = [q for q in bm.edges if q.is_boundary and m[q.verts[0].index] and m[q.verts[1].index]]
    f = bmesh.ops.holes_fill(bm, edges=e, sides=0)['faces']
    print('CAPS', len(e), len(f)); t = pick(np.array(c), m if m is tail else (Y < -.24) & (Z > .72) & (Z < .775) & (np.abs(np.abs(X - .008) - .08) < .02))
    for q in f:
        q.smooth = True
        for l in q.loops: l[lay].uv = t
bm.to_mesh(me); bm.free()
me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.color_mode = 'RGBA'; sc.eevee.taa_render_samples = 24
wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value, bg.inputs[1].default_value = (.62, .66, .74, 1), .72
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'
def sun(e, c, d): o = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); o.data.energy, o.data.color = e, c; o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
YAW = 42                                          # how far he is turned towards us from a pure side view
ca, sa = math.cos(math.radians(YAW)), math.sin(math.radians(YAW)); view = Vector((ca, sa, 0)); right = Vector((sa * 1, -ca, 0))       # view: from the camera to him; right: the picture's right
sun(2.6, (1, .95, .86), view * .8 - right * .45 + Vector((0, 0, -.9))); sun(1.7, (.72, .9, 1), -view * .8 + right * .3 + Vector((0, 0, -.5)))
AR = lambda y=-68, z=10, x=0: (x, y, z)
S = lambda t: math.sin(t * 2 * math.pi); C = lambda t: math.cos(t * 2 * math.pi)
REST = dict(armR=(0, -58, 24), foreR=(0, -22, 50), armL=(0, 58, -24), foreL=(0, 22, -50))
P = {}
for i in range(6): t = i / 6; P[f'idle{i}'] = dict(REST, chest=(1.6 * S(t), 0, 0), head=(-2 * S(t - .12), 0, 1.5 * S(t)), tail=(5 * S(t), 4 * C(t), 7 * S(t - .15)), earR=(4 * C(t), 0, 0), earL=(-3 * C(t), 0, 0), cloak=(-3 - 2 * S(t), 0), sq=(1, 1, 1 + .012 * S(t)))
P['blink'] = dict(P['idle0'], face='shut')
wind = dict(hips=(10, 0, -12), chest=(8, 0, -22), head=(-8, 0, 26), armR=(-30, 30, -48), foreR=(0, 60, 20), armL=(0, 10, -72), foreL=(0, 0, -20), legR=(0, 0, 0), sq=(1.02, 1.02, .94), face='angry', cloak=(-8, .06))
P['tell0'] = dict(wind, tail=(-14, 0, 6), earR=(-14, 0, 0), earL=(-14, 0, 0)); P['tell1'] = dict(wind, tail=(-9, 6, -6), earR=(-8, 0, 0), earL=(-10, 0, 0), chest=(10, 0, -25), head=(-10, 0, 29))
P['throw0'] = dict(hips=(4, 0, 0), chest=(4, 0, 6), head=(-4, 0, -4), armR=(0, 30, 30), foreR=(0, 25, 10), armL=(0, 30, 10), foreL=(0, 10, 0), tail=(10, 0, -8), face='shout', cloak=(-22, .1))
P['throw1'] = dict(hips=(12, 0, 14), chest=(14, 0, 26), head=(-20, 0, -34), armR=(0, 24, 66), foreR=(0, 10, 10), armL=(0, 34, 26), foreL=(0, 12, 0), tail=(12, 0, 8), face='shout', cloak=(-30, .12))
for i, q in enumerate((3, -3)): P[f'shout{i}'] = dict(armR=(0, -2 + q, 66), foreR=(0, 0, 14), armL=(0, 52, -10), foreL=(0, 50, -60), chest=(5 + q, 0, 12), head=(-8 - q, 0, -10), tail=(q * 2, q, q * 2), earR=(-8, 0, 0), earL=(-8, 0, 0), face='shout', cloak=(-12 - q, .05))
for i in range(8): P[f'spin{i}'] = dict(all=(6, 0, i * 45), armR=(0, 6, 10), armL=(0, -6, -10), head=(4, 0, 14), tail=(-14, 0, 34), cloak=(-34, .22), legR=(0, 10, 0), legL=(0, -10, 0), face='angry', off=(0, 0, .02))
for i in range(4): t = i / 4; P[f'cast{i}'] = dict(armR=(0, 34 + 5 * S(t), 30), foreR=(0, 22, 16), armL=(0, -34 - 5 * S(t), -30), foreL=(0, -22, -16), chest=(-6 + 2 * S(t), 0, 0), head=(-6, 0, 3 * S(t)), tail=(8 * S(t), 5 * C(t), 8 * C(t)), cloak=(-20 - 6 * S(t), .14), legR=(10, 6, 0), legL=(-6, -6, 0), earR=(5 * C(t), 0, 0), earL=(5 * S(t), 0, 0), face='angry')
P['leap'] = dict(all=(14, 0, 0), hips=(0, 0, 0), armR=(0, 40, 40), foreR=(0, 10, 20), armL=(0, -40, -40), foreL=(0, -10, -20), legR=(52, 0, 0), legL=(34, 0, 0), head=(-14, 0, 0), tail=(22, 0, 0), cloak=(-46, .15), earR=(-20, 0, 0), earL=(-20, 0, 0), face='calm', off=(0, 0, .06))
P['dive'] = dict(all=(54, 0, 0), armR=(-10, 10, 74), foreR=(0, 0, 6), armL=(-10, -10, -74), foreL=(0, 0, -6), legR=(48, 0, 0), legL=(38, 0, 0), head=(-30, 0, 0), tail=(-62, 0, 0), cloak=(-30, .1), earR=(-26, 0, 0), earL=(-26, 0, 0), face='angry', off=(0, 0, -.02))
for i, q in enumerate((1, -1)): P[f'dizzy{i}'] = dict(armR=(0, -66, 10), foreR=(0, -14, 20), armL=(0, 66, -10), foreL=(0, 14, -20), hips=(6, 5 * q, 0), chest=(9, 6 * q, 0), head=(12, 12 * q, 6 * q), tail=(-20, 6 * q, 4 * q), earR=(12, -16, 0), earL=(12, 22, 0), sq=(1.03, 1.03, .93), face='ouch', cloak=(0, 0))
P['port'] = dict(REST, head=(-3, 0, 4), chest=(0, 0, 0))
mid = Vector((0, -.15, .5))
for name, p in P.items():
    if ONLY and name not in ONLY: continue
    me.vertices.foreach_set('co', skin(p).astype(np.float32).ravel()); me.update(); fi.image = FACE[p.get('face', 'calm')]
    port = name == 'port'; sc.render.resolution_x, sc.render.resolution_y = (768, 768) if port else (212 * 4, 136 * 4); cam.data.ortho_scale = .62 if port else 212 / 108
    f = view if not port else Vector((math.cos(math.radians(62)), math.sin(math.radians(62)), 0)); c = mid if not port else Vector((0, -.16, .76)); cam.location = c - f * 5; cam.rotation_euler = f.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True); print('SPRITE', name, flush=True)
