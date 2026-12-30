"""Rigs the Vault Keeper from her Tripo export: 5 million faces down to 70,000, Dr Dissection's Mixamo skeleton moved onto her joints.
The robe hangs from the hips (lib/robe.py shapes it as she walks); her shoes and ankles under it follow the leg bones; the wide sleeves go with the forearms.
  blender -b --python lib/keeper_rig.py        writes tripo/vault_keeper/rigged/vault_keeper.fbx"""
import glob
import os

import bpy
import numpy as np
from mathutils import Vector

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tripo')
P, HOME = 'mixamorig:', os.path.join(ROOT, 'vault_keeper')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(HOME, 'mesh', 'vault_keeper.glb'))
ob = next(o for o in bpy.data.objects if o.type == 'MESH')
ob.name = 'vault_keeper'
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM')
bpy.ops.object.transform_apply()
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.mesh.remove_doubles(threshold=1e-6)
bpy.ops.object.mode_set(mode='OBJECT')
d = ob.modifiers.new('d', 'DECIMATE')
d.ratio = 70000 / len(ob.data.polygons)
bpy.ops.object.modifier_apply(modifier='d')
me = ob.data
for i in bpy.data.images:
    if i.size[0] > 2048:
        i.scale(2048, 2048)
        i.pack()
bpy.ops.import_scene.fbx(filepath=glob.glob(os.path.join(ROOT, 'dr_dissection', 'rigged', '*.fbx'))[0], use_anim=False, ignore_leaf_bones=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for o in list(bpy.data.objects):
    if o not in (ob, arm):
        bpy.data.objects.remove(o)
arm.animation_data_clear()
C = {'Hips': ((0, -.015, .545), (0, -.015, .60)), 'Spine': ((0, -.015, .60), (0, -.015, .655)), 'Spine1': ((0, -.015, .655), (0, -.008, .71)), 'Spine2': ((0, -.008, .71), (0, .004, .79)),
     'Neck': ((0, .004, .79), (0, -.004, .838)), 'Head': ((0, -.004, .838), (0, -.010, .92)), 'HeadTop_End': ((0, -.010, .92), (0, -.012, 1.0))}
S = {'UpLeg': ((.040, -.010, .535), (.046, -.010, .300)), 'Leg': ((.046, -.010, .300), (.050, -.004, .055)), 'Foot': ((.050, -.004, .055), (.053, -.055, .018)), 'ToeBase': ((.053, -.055, .018), (.054, -.080, .012)), 'Toe_End': ((.054, -.080, .012), (.055, -.095, .010)),
     'Shoulder': ((.018, .004, .782), (.080, .014, .774)), 'Arm': ((.080, .014, .774), (.232, .020, .772)), 'ForeArm': ((.232, .020, .772), (.388, .024, .776)), 'Hand': ((.388, .024, .776), (.428, .022, .772))}
for f, (x0, y0), (x1, y1) in (('Index', (.434, .005), (.483, .000)), ('Middle', (.438, .019), (.487, .019)), ('Ring', (.436, .030), (.480, .034)), ('Pinky', (.428, .040), (.452, .056))):
    p = [Vector((x0 + (x1 - x0) * i / 4, y0 + (y1 - y0) * i / 4, .773 - .006 * i / 4)) for i in range(5)]
    for i in range(4):
        S[f'Hand{f}{i + 1}'] = (p[i], p[i + 1])
p = [Vector((.408 + .030 * i / 4, -.002 - .026 * i / 4, .770 - .012 * i / 4)) for i in range(5)]
for i in range(4):
    S[f'HandThumb{i + 1}'] = (p[i], p[i + 1])
J = {P + k: v for k, v in C.items()}
for k, (a, b) in S.items():
    for s, m in (('Left', 1), ('Right', -1)):
        J[P + s + k] = tuple(Vector((q[0] * m, q[1], q[2])) for q in (a, b))
zax = {b.name: b.matrix_local.to_3x3().col[2].copy() for b in arm.data.bones}
bpy.ops.object.select_all(action='DESELECT')
bpy.context.view_layer.objects.active = arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
eb = arm.data.edit_bones
for b in eb:
    b.use_connect = False
for b in list(eb):
    if b.name in J:
        b.head, b.tail = J[b.name]
        b.align_roll(zax[b.name])
    else:
        print('NO JOINT', b.name)
bpy.ops.object.mode_set(mode='OBJECT')
print('REST', arm.matrix_world.to_scale()[:], ob.matrix_world.to_scale()[:])

names = [b.name for b in arm.data.bones]
ni = {k: i for i, k in enumerate(names)}
R = np.array([v.co[:] for v in me.vertices])
X, Y, Z = R.T
A = np.abs(X)
sm = lambda x, a, b: (lambda k: k * k * (3 - 2 * k))(np.clip((x - a) / (b - a), 0, 1))
W = np.zeros((len(R), len(names)))


def put(name, w):
    W[:, ni[P + name]] += w


out = sm(A, .070, .118) * np.maximum(sm(Z, .655, .690), sm(A, .125, .165) * (Z > .45))                       # out along the arm (the leaves that hang on the chest stay with the chest)
fore = sm(A, .195, .268)
hand = (A > .391) + (A > .380) * (np.hypot(Y - .024, Z - .775) < .021)      # the cuff ends at .390: none of it may follow the fingers
hand = np.clip(hand, 0, 1).astype(float)
tor = 1 - out
hd = sm(Z, .806, .850) * (A < .10)
nk = sm(Z, .780, .806) * (A < .06) * (1 - hd)
t = tor * (1 - hd) * (1 - nk)
k1, k2, k3 = sm(Z, .55, .62), sm(Z, .63, .69), sm(Z, .69, .75)
put('Head', tor * hd)
put('Neck', tor * (1 - hd) * nk)
put('Hips', t * (1 - k1))
put('Spine', t * k1 * (1 - k2))
put('Spine1', t * k2 * (1 - k3))
put('Spine2', t * k3)
segs = {f'{f}{i}': S[f'Hand{f}{i}'] for f in ('Index', 'Middle', 'Ring', 'Pinky', 'Thumb') for i in (1, 2, 3)}
for side, on in (('Left', X > 0), ('Right', X <= 0)):
    sh = 1 - sm(A, .085, .135)
    put(side + 'Shoulder', on * out * sh * .5)
    put('Spine2', on * out * sh * .1)
    put(side + 'Arm', on * out * (1 - fore) * (1 - sh * .6))
    f_ = on * out * fore
    put(side + 'ForeArm', f_ * (1 - hand))
    D = {'Hand': np.where((A < .432) & (Y > -.004), 0, 1e3)}
    q = np.stack([A, Y, Z], 1)
    ds = []
    for nm, (a, b) in segs.items():
        a, b = np.array(a), np.array(b)
        u = np.clip(((q - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
        ds.append(np.linalg.norm(q - a - u[:, None] * (b - a), axis=1))
    ds = np.stack(ds, 1)
    near = np.argmin(ds, 1)
    isf = np.maximum(sm(A, .430, .442), (Y < .002) * sm(-Y, .000, .008) * (A > .404))
    put(side + 'Hand', f_ * hand * (1 - isf))
    for i, nm in enumerate(segs):
        put(side + 'Hand' + nm, f_ * hand * isf * (near == i))
e = np.array([x.vertices[:] for x in me.edges])
axis = np.hypot(A - .050, Y - .002)                                # shoes and ankles: whatever joins on to the soles, close about the shin
may = ((Z < .034) & (A < .098) & (A > .015) & (Y > -.112) & (Y < .036)) | ((Z >= .034) & (Z < .33) & (axis < .040))
leg = (Z < .012) & may
for _ in range(400):
    nx = leg.copy()
    nx[e[:, 0]] |= leg[e[:, 1]]
    nx[e[:, 1]] |= leg[e[:, 0]]
    nx &= may
    if (nx == leg).all():
        break
    leg = nx
print('LEGS', int(leg.sum()), 'top', round(float(Z[leg].max()), 3))
W[leg] = 0
for side, on in (('Left', X > 0), ('Right', X <= 0)):
    toe, sh_ = sm(-Y, .035, .068) * (Z < .05), sm(Z, .045, .085)
    th = sm(Z, .27, .33)
    put(side + 'ToeBase', on * leg * toe * (1 - sh_))
    put(side + 'Foot', on * leg * (1 - toe) * (1 - sh_))
    put(side + 'Leg', on * leg * sh_ * (1 - th))
    put(side + 'UpLeg', on * leg * sh_ * th)
print('BARE', int((W.sum(1) < 1e-4).sum()))
W[W.sum(1) < 1e-4, ni[P + 'Spine2']] = 1
W /= W.sum(1, keepdims=True)
e = np.array([x.vertices[:] for x in me.edges])                   # ease the joins along the cloth, not the fingers
soft = (hand < .5) & ~leg
for _ in range(5):
    acc, n = np.zeros_like(W), np.zeros(len(R))
    np.add.at(acc, e[:, 0], W[e[:, 1]])
    np.add.at(acc, e[:, 1], W[e[:, 0]])
    np.add.at(n, e.ravel(), 1)
    n = np.maximum(n, 1)
    W = np.where(soft[:, None], .5 * W + .5 * acc / n[:, None], W)
k = np.sort(W, 1)[:, -4][:, None]
W[W < k] = 0
W /= W.sum(1, keepdims=True)
ob.vertex_groups.clear()
for j, nm in enumerate(names):
    v = np.flatnonzero(W[:, j] > 1e-3)
    if len(v):
        g = ob.vertex_groups.new(name=nm)
        for q in v:
            g.add([int(q)], float(W[q, j]), 'REPLACE')
for b in arm.data.bones:
    b.use_deform = not b.name.endswith('_End')
ob.parent = arm
m = ob.modifiers.new('Armature', 'ARMATURE')
m.object = arm
to = os.path.join(HOME, 'rigged', 'vault_keeper.fbx')
os.makedirs(os.path.dirname(to), exist_ok=True)
bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.fbx(filepath=to, use_selection=True, add_leaf_bones=False, path_mode='COPY', embed_textures=True, bake_anim=False, object_types={'ARMATURE', 'MESH'}, apply_scale_options='FBX_SCALE_ALL')
print('WROTE', to, round(os.path.getsize(to) / 1e6, 1), 'MB')
