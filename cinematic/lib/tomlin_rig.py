"""Rigs Major Tomlin (Tripo's own rigger refused him): Dr Dissection's Mixamo skeleton, moved onto his joints, and six coat panels.
  blender -b --python lib/tomlin_rig.py        writes tripo/major_tomlin/rigged/major_tomlin.fbx"""
import glob, os
import bpy, bmesh
import numpy as np
from mathutils import Vector
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tripo'); P = 'mixamorig:'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=glob.glob(os.path.join(ROOT, 'major_tomlin', 'mesh', '**', '*.fbx'), recursive=True)[0])
ob = next(o for o in bpy.data.objects if o.type == 'MESH'); me = ob.data; ob.name = 'major_tomlin'
bpy.ops.import_scene.fbx(filepath=glob.glob(os.path.join(ROOT, 'dr_dissection', 'rigged', '*.fbx'))[0], use_anim=False, ignore_leaf_bones=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for o in list(bpy.data.objects):
    if o not in (ob, arm): bpy.data.objects.remove(o)
arm.animation_data_clear()
# ------------------------------------------------------------------ joints (his left; the right is the mirror)
C = {'Hips': ((0, -.022, .505), (0, -.022, .565)), 'Spine': ((0, -.024, .565), (0, -.026, .64)), 'Spine1': ((0, -.026, .64), (0, -.026, .715)), 'Spine2': ((0, -.026, .715), (0, -.022, .80)),
     'Neck': ((0, -.018, .815), (0, -.024, .85)), 'Head': ((0, -.024, .85), (0, -.03, .915)), 'HeadTop_End': ((0, -.03, .915), (0, -.034, .98))}
S = {'UpLeg': ((.066, -.030, .492), (.090, -.034, .283)), 'Leg': ((.090, -.034, .283), (.110, -.006, .080)), 'Foot': ((.110, -.006, .080), (.121, -.078, .018)), 'ToeBase': ((.121, -.078, .018), (.127, -.112, .016)), 'Toe_End': ((.127, -.112, .016), (.132, -.146, .016)),
     'Shoulder': ((.034, -.018, .785), (.108, -.020, .762)), 'Arm': ((.108, -.020, .762), (.255, -.023, .745)), 'ForeArm': ((.255, -.023, .745), (.378, -.040, .735)), 'Hand': ((.378, -.040, .735), (.436, -.050, .723))}
for f, y, x0, x1 in (('Index', -.077, .442, .499), ('Middle', -.058, .444, .501), ('Ring', -.038, .441, .488), ('Pinky', -.019, .436, .472)):
    p = [Vector((x0 + (x1 - x0) * i / 4, y + .002 * i / 4, .722 - .017 * i / 4)) for i in range(5)]
    for i in range(4): S[f'Hand{f}{i + 1}'] = (p[i], p[i + 1])
p = [Vector(q) for q in ((.398, -.066, .718), (.416, -.085, .706), (.428, -.095, .696), (.436, -.102, .689), (.443, -.108, .683))]
for i in range(4): S[f'HandThumb{i + 1}'] = (p[i], p[i + 1])
J = {P + k: v for k, v in C.items()}
for k, (a, b) in S.items():
    for s, m in (('Left', 1), ('Right', -1)): J[P + s + k] = tuple(Vector((q[0] * m, q[1], q[2])) for q in (a, b))
zax = {b.name: b.matrix_local.to_3x3().col[2].copy() for b in arm.data.bones}
bpy.context.view_layer.objects.active = arm; arm.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); eb = arm.data.edit_bones
for b in eb: b.use_connect = False
miss = [b.name for b in eb if b.name not in J]; print('MISSING', miss)
for b in eb:
    if b.name in J: b.head, b.tail = J[b.name]; b.align_roll(zax[b.name])
# the coat: front, side and back panels each side, two bones each, hung from the hips
PANEL = {'F': ((.070, -.085, .545), (.115, -.080, .375), (.165, -.078, .19)), 'S': ((.098, -.015, .545), (.145, .0, .375), (.200, .02, .20)), 'B': ((.045, .050, .545), (.060, .088, .375), (.085, .125, .20))}
for k, q in PANEL.items():
    for s, m in (('L', 1), ('R', -1)):
        par = eb[P + 'Hips']
        for i in (0, 1): b = eb.new(f'coat{k}{i + 1}.{s}'); b.head, b.tail = [Vector((v[0] * m, v[1], v[2])) for v in q[i:i + 2]]; b.parent = par; b.align_roll(Vector((0, -1, 0))); b.use_deform = True; par = b
bpy.ops.object.mode_set(mode='OBJECT')
# ------------------------------------------------------------------ weights
# weld the seams for the maths; the real mesh takes its weights back by position
n = len(me.vertices); co = np.array([v.co[:] for v in me.vertices]); key = {}; idx = np.array([key.setdefault(tuple(np.round(c, 5)), len(key)) for c in co]); m = len(key); R = np.zeros((m, 3)); R[idx] = co
fc = [list(dict.fromkeys(idx[list(p.vertices)].tolist())) for p in me.polygons]; ed = np.array(sorted({(min(a, b), max(a, b)) for f in fc for a, b in zip(f, f[1:] + f[:1])}))
im = next(x for x in me.materials[0].node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].links[0].from_node.image; w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)
uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) % 1; vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi)
col = np.zeros((m, 3)); col[idx[vi]] = px[(uv[:, 1] * (h - 1)).astype(int), (uv[:, 0] * (w - 1)).astype(int), :3]
bpy.ops.object.select_all(action='DESELECT')
tm = bpy.data.meshes.new('t'); tm.from_pydata(R.tolist(), [], [f for f in fc if len(f) > 2]); to = bpy.data.objects.new('t', tm); bpy.context.collection.objects.link(to)
for b in arm.data.bones: b.use_deform = not b.name.startswith('coat') and not b.name.endswith(('_End', '4'))
to.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm; bpy.ops.object.parent_set(type='ARMATURE_AUTO')
names = [b.name for b in arm.data.bones]; ni = {k: i for i, k in enumerate(names)}; WT = np.zeros((m, len(names))); gn = {g.index: g.name for g in to.vertex_groups}
for v in tm.vertices:
    for g in v.groups: WT[v.index, ni[gn[g.group]]] = g.weight
print('HEAT unweighted', int((WT.sum(1) < 1e-4).sum()), 'of', m)
adj = [[] for _ in range(m)]
for a, b in ed: adj[a].append(b); adj[b].append(a)
def flood(seed, ok):
    st = list(np.flatnonzero(seed & ok)); on = np.zeros(m, bool); on[st] = True
    while st:
        for y in adj[st.pop()]:
            if ok[y] and not on[y]: on[y] = True; st.append(y)
    return on
X, Y, Z = R.T; ZC = .50
coat = flood((Z > .155) & (Z < .215) & ((np.abs(X) > .165) | (Y > .075)), Z < ZC); legs = flood(Z < .10, Z < ZC)
red = (col[:, 0] > .3) & (col[:, 1] < .16) & (col[:, 2] < .22); head = flood(Z > .93, (Z > .835) & ~red)
vial = ~flood(Z > .93, np.ones(m, bool)); vial &= (Z > .45) & (Z < .62)   # the three stimulant vials are loose pieces
print('COAT', coat.sum(), 'LEGS', legs.sum(), 'BOTH', (coat & legs).sum(), 'HEAD', head.sum(), 'head reach', np.abs(X[head]).max().round(3), Y[head].max().round(3), 'VIAL', vial.sum(), R[vial].min(0).round(2) if vial.any() else '', R[vial].max(0).round(2) if vial.any() else '')
ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)); only = lambda msk, nm: (WT.__setitem__((msk, slice(None)), 0), WT.__setitem__((msk, ni[P + nm]), 1))
bad = np.flatnonzero(WT.sum(1) < 1e-4); good = np.flatnonzero(WT.sum(1) >= 1e-4)
for v in bad: WT[v] = WT[good[((R[good] - R[v]) ** 2).sum(1).argmin()]]
WT /= WT.sum(1, keepdims=True)
# nothing below the hips follows an arm, nothing above the chest follows a leg, no leg follows the other
arms = [ni[k] for k in names if any(t in k for t in ('Arm', 'Hand', 'Shoulder'))]; leg = {s: [ni[P + s + k] for k in ('UpLeg', 'Leg', 'Foot', 'ToeBase')] for s in ('Left', 'Right')}
WT[np.ix_(Z < .60, arms)] = 0; WT[np.ix_(Z > .60, leg['Left'] + leg['Right'])] = 0; WT[np.ix_(X < -.02, leg['Left'])] = 0; WT[np.ix_(X > .02, leg['Right'])] = 0
z0 = WT.sum(1) < 1e-4; WT[z0, ni[P + 'Hips']] = 1; WT /= WT.sum(1, keepdims=True)
only(coat | vial, 'Hips'); only(head, 'Head')
E0, E1 = ed.T; deg = np.bincount(np.r_[E0, E1], minlength=m)[:, None]
def smooth(msk, it):
    global WT
    for _ in range(it):
        A = np.zeros_like(WT); np.add.at(A, E0, WT[E1]); np.add.at(A, E1, WT[E0]); WT = np.where(msk[:, None], .5 * WT + .5 * A / np.maximum(deg, 1), WT)
smooth((Z > .47) & (Z < .60) & ~vial & ~coat, 8); smooth((Z > .815) & (Z < .86) & ~(head & (Z > .85)), 3)
# the coat: angle round him picks the panel, height picks the bone
c = np.flatnonzero(coat); th = np.degrees(np.arctan2(np.abs(X[c]), -(Y[c] - .0))); s2 = ss((.42 - Z[c]) / .10); top = ss((.50 - Z[c]) / .07)
wB = ss((th - 100) / 45); wF = 1 - ss((th - 70) / 35); wS = np.clip(1 - wB - wF, 0, 1)
WT[c] = 0; WT[c, ni[P + 'Hips']] = 1 - top
for k, w0 in (('F', wF), ('S', wS), ('B', wB)):
    for s, mk in (('L', X[c] >= 0), ('R', X[c] < 0)):
        for i, a in ((1, 1 - s2), (2, s2)): WT[c, ni[f'coat{k}{i}.{s}']] = top * w0 * a * mk
k = np.sort(WT, 1)[:, -4][:, None]; WT[WT < k] = 0; WT /= WT.sum(1, keepdims=True)
bpy.data.objects.remove(to)
# close the pinholes the simplifier left: walk each ring of edges that only one face uses (seams welded)
from collections import Counter, defaultdict
E = Counter(tuple(sorted(e)) for f in fc for e in zip(f, f[1:] + f[:1])); nxt = defaultdict(list)
for f in fc:
    for a, b in zip(f, f[1:] + f[:1]):
        if E[tuple(sorted((a, b)))] % 2 and a not in nxt[b]: nxt[b].append(a); nxt[a].append(b)   # some faces are wound backwards, so ignore direction
rings, used, stuck = [], set(), 0
for a0 in list(nxt):
    for b0 in nxt[a0]:
        path, b = [a0], b0                                    # walk on, and cut a ring off whenever the walk meets itself
        if (a0, b0) in used: continue
        used.update(((a0, b0), (b0, a0)))
        for _ in range(4000):
            if b in path:
                i = path.index(b); ring = path[i:]; path = path[:i + 1]
                if 3 <= len(ring) <= 12: rings.append(ring)
                if len(path) == 1 and not [q for q in nxt[b] if (b, q) not in used]: break
            else: path.append(b)
            c_ = [q for q in nxt[path[-1]] if (path[-1], q) not in used]
            if not c_: stuck += len(path) > 1; break
            b = c_[0]; used.update(((path[-1], b), (b, path[-1])))
print('walks that ended open', stuck)
orig = defaultdict(list); [orig[int(k)].append(i) for i, k in enumerate(idx)]
vf = defaultdict(list); [vf[q].append(k) for k, f in enumerate(fc) for q in f]
CN = [c.vector.copy() for c in me.corner_normals]; vn = np.zeros((m, 3)); np.add.at(vn, idx[vi], np.array([c[:] for c in CN]))
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); ul = bm.loops.layers.uv.active; made = 0
for r in rings:
    vs = [bm.verts[orig[k][0]] for k in r]; 
    try: f = bm.faces.new(vs)
    except ValueError: continue
    f.normal_update(); f.smooth = True; made += 1
    if Vector(vn[r].sum(0)).dot(f.normal) < 0: f.normal_flip()
    # carry the texture on from the biggest face beside it, held close to that face's middle so it can't stray off its island
    rs = set(r); near = [me.polygons[k] for k in {k for q in r for k in vf[q]} if len(rs & set(fc[k])) >= 2]; nb_ = max(near, key=lambda q: q.area)
    P3 = np.array([me.vertices[k].co[:] for k in nb_.vertices]); U2 = np.array([uv[l] for l in nb_.loop_indices]); A3 = np.c_[P3 - P3.mean(0)]; T = np.linalg.pinv(A3, rcond=.05) @ (U2 - U2.mean(0))
    ext = np.abs(U2 - U2.mean(0)).max(0)
    for l in f.loops: l[ul].uv = U2.mean(0) + np.clip(((np.array(l.vert.co[:]) - R[r].mean(0)) @ T) * .5, -ext * .6, ext * .6)
print('HOLES closed', made, 'of', len(rings)); bm.to_mesh(me); bm.free()
me.normals_split_custom_set([CN[l.index] if l.index < len(CN) else Vector(vn[idx[l.vertex_index]]).normalized() for l in me.loops])
ob.parent = arm; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = arm
for j, nm in enumerate(names):
    v = np.flatnonzero(WT[idx, j] > 1e-3)
    if len(v):
        g = ob.vertex_groups.new(name=nm)
        for q in v: g.add([int(q)], float(WT[idx[q], j]), 'REPLACE')
for b in arm.data.bones: b.use_deform = not b.name.endswith('_End')
OUT = os.path.join(ROOT, 'major_tomlin', 'rigged'); os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); arm.select_set(True)
bpy.ops.export_scene.fbx(filepath=os.path.join(OUT, 'major_tomlin.fbx'), use_selection=True, object_types={'ARMATURE', 'MESH'}, add_leaf_bones=False, bake_anim=False, path_mode='COPY', embed_textures=True, apply_scale_options='FBX_SCALE_ALL')
print('WROTE', len(ob.vertex_groups), 'groups')
