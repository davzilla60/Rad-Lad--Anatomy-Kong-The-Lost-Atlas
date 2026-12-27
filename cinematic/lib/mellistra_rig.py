"""Rigs Dr Mellistra from her Tripo export: 2 million faces down to 60,000, Dr Dissection's Mixamo skeleton moved onto her joints, heat weights.
The coat's skirt follows her thighs, which is right for sitting; for walking she will need coat panels as Major Tomlin has (tomlin_rig.py).
  blender -b --python lib/mellistra_rig.py        writes tripo/dr_mellistra/rigged/dr_mellistra.fbx"""
import glob, os
import bpy
import numpy as np
from mathutils import Vector
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tripo'); P = 'mixamorig:'; HOME = os.path.join(ROOT, 'dr_mellistra')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(HOME, 'mesh', 'dr_mellistra.glb'))
ob = next(o for o in bpy.data.objects if o.type == 'MESH'); ob.name = 'dr_mellistra'; bpy.context.view_layer.objects.active = ob; ob.select_set(True)
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.object.mode_set(mode='OBJECT')
d = ob.modifiers.new('d', 'DECIMATE'); d.ratio = 60000 / len(ob.data.polygons); bpy.ops.object.modifier_apply(modifier='d'); me = ob.data
for i in bpy.data.images:
    if i.size[0] > 2048: i.scale(2048, 2048); i.pack()
bpy.ops.import_scene.fbx(filepath=glob.glob(os.path.join(ROOT, 'dr_dissection', 'rigged', '*.fbx'))[0], use_anim=False, ignore_leaf_bones=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for o in list(bpy.data.objects):
    if o not in (ob, arm): bpy.data.objects.remove(o)
arm.animation_data_clear()
C = {'Hips': ((0, .0, .555), (0, .0, .61)), 'Spine': ((0, .0, .61), (0, -.005, .675)), 'Spine1': ((0, -.005, .675), (0, -.005, .74)), 'Spine2': ((0, -.005, .74), (0, .0, .82)),
     'Neck': ((0, .002, .825), (0, -.006, .868)), 'Head': ((0, -.006, .868), (0, -.010, .93)), 'HeadTop_End': ((0, -.010, .93), (0, -.012, 1.0))}
S = {'UpLeg': ((.052, .0, .545), (.070, .004, .305)), 'Leg': ((.070, .004, .305), (.078, .018, .080)), 'Foot': ((.078, .018, .080), (.084, -.045, .020)), 'ToeBase': ((.084, -.045, .020), (.086, -.072, .014)), 'Toe_End': ((.086, -.072, .014), (.087, -.09, .012)),
     'Shoulder': ((.022, .004, .808), (.082, .010, .798)), 'Arm': ((.082, .010, .798), (.185, .006, .776)), 'ForeArm': ((.185, .006, .776), (.292, .0, .770)), 'Hand': ((.292, .0, .770), (.328, -.004, .764))}
for f, y, x0, x1 in (('Index', -.022, .335, .384), ('Middle', -.010, .337, .390), ('Ring', .001, .335, .383), ('Pinky', .010, .330, .370)):
    p = [Vector((x0 + (x1 - x0) * i / 4, y, .763 - .010 * i / 4)) for i in range(5)]
    for i in range(4): S[f'Hand{f}{i + 1}'] = (p[i], p[i + 1])
p = [Vector(q) for q in ((.302, -.018, .762), (.316, -.028, .756), (.327, -.034, .751), (.336, -.038, .747), (.343, -.041, .744))]
for i in range(4): S[f'HandThumb{i + 1}'] = (p[i], p[i + 1])
J = {P + k: v for k, v in C.items()}
for k, (a, b) in S.items():
    for s, m in (('Left', 1), ('Right', -1)): J[P + s + k] = tuple(Vector((q[0] * m, q[1], q[2])) for q in (a, b))

zax = {b.name: b.matrix_local.to_3x3().col[2].copy() for b in arm.data.bones}
bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones
for b in eb: b.use_connect = False
for b in list(eb):
    if b.name in J: b.head, b.tail = J[b.name]; b.align_roll(zax[b.name])
    else: print('NO JOINT', b.name)
bpy.ops.object.mode_set(mode='OBJECT')
for b in arm.data.bones: b.use_deform = not b.name.endswith(('_End', '4'))
ob.select_set(True); bpy.context.view_layer.objects.active = arm; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
names = [b.name for b in arm.data.bones]; ni = {k: i for i, k in enumerate(names)}; n = len(me.vertices); W = np.zeros((n, len(names))); gn = {g.index: g.name for g in ob.vertex_groups}; R = np.array([v.co[:] for v in me.vertices]); X, Y, Z = R.T
for v in me.vertices:
    for g in v.groups: W[v.index, ni[gn[g.group]]] = g.weight
bad = np.flatnonzero(W.sum(1) < 1e-4); good = np.flatnonzero(W.sum(1) >= 1e-4); print('HEAT unweighted', len(bad), 'of', n)
if len(good) == 0: raise SystemExit('heat weights failed')
from mathutils.kdtree import KDTree
kd = KDTree(len(good)); [kd.insert(R[i], i) for i in good]; kd.balance()
for v in bad: W[v] = W[kd.find(R[v])[1]]
arms = [ni[k] for k in names if any(t in k for t in ('Arm', 'Hand', 'Shoulder'))]; leg = {s: [ni[P + s + k] for k in ('UpLeg', 'Leg', 'Foot', 'ToeBase')] for s in ('Left', 'Right')}
W[np.ix_(Z < .66, arms)] = 0; W[np.ix_(Z > .62, leg['Left'] + leg['Right'])] = 0; W[np.ix_(X < -.015, leg['Left'])] = 0; W[np.ix_(X > .015, leg['Right'])] = 0
W[W.sum(1) < 1e-4, ni[P + 'Hips']] = 1; W /= W.sum(1, keepdims=True)
hd = np.clip((Z - .845) / .018, 0, 1)[:, None] * (np.abs(X) < .09)[:, None]; one = np.zeros_like(W); one[:, ni[P + 'Head']] = 1; W = W * (1 - hd) + one * hd       # hair, glasses and earrings are all her head's
k = np.sort(W, 1)[:, -4][:, None]; W[W < k] = 0; W /= W.sum(1, keepdims=True)
ob.vertex_groups.clear()
for j, nm in enumerate(names):
    v = np.flatnonzero(W[:, j] > 1e-3)
    if len(v):
        g = ob.vertex_groups.new(name=nm)
        for q in v: g.add([int(q)], float(W[q, j]), 'REPLACE')
for b in arm.data.bones: b.use_deform = not b.name.endswith('_End')
out = os.path.join(HOME, 'rigged', 'dr_mellistra.fbx'); os.makedirs(os.path.dirname(out), exist_ok=True); bpy.ops.object.select_all(action='SELECT')
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, add_leaf_bones=False, path_mode='COPY', embed_textures=True, bake_anim=False, object_types={'ARMATURE', 'MESH'}, apply_scale_options='FBX_SCALE_ALL'); print('WROTE', out, round(os.path.getsize(out) / 1e6, 1), 'MB')
