"""The twelve cranial nerves for the Wild Warden fight: Z-Anatomy models, one turning view each.
  blender -b --python nerves.py -- i,ii,... <out folder> [--test]     (15 frames each, or only the middle one)
I to VIII, XII and the jugular trio are solid cutaways; iv, vi, x and xi are the holograms of the Twelve Pathways.
Run from a working folder that holds ../foramen/view.py (its R points at the anatomy viewer's models, which are only read)."""
import sys, os, re, math
sys.path[:0] = ['.', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'foramen')]
import view
view.R = os.environ.get('MODELS', view.R)
from view import *
import bmesh
A = sys.argv[sys.argv.index('--') + 1:]; KEYS, OUT, TEST = A[0].split(','), A[1], '--test' in A
SKULL = r'^(Occipital bone|Sphenoid bone|Temporal bone|Parietal bone|Frontal bone|Maxilla|Palatine bone|Vomer|Zygomatic bone|Ethmoid bone|Nasal bone|Lacrimal bone)'
BASE = r'^(Occipital bone|Sphenoid bone|Temporal bone|Frontal bone|Ethmoid bone|Parietal bone)'
STEM = r'^(Midbrain|Pons|Medulla oblongata)'
EYE = r'^(Sclera|Cornea)'
GOLD, TEAL, PINK = (1, .60, .04), (.02, .85, .72), (1, .22, .42)
# b bones, x soft parts [(pattern, colour)], n nerves [(pattern, colour)], c centre mm, d camera direction, up, w width mm,
# cut = everything above this z goes; side = bone right of (x below) this goes; h hologram
Q = {
 'i': dict(b=BASE, n=[('^Olfactory nerve', GOLD)], c=(0, -38, 1598), d=(-.12, .42, 1), up=(0, -1, 0), w=88, cut=1611),
 'ii': dict(b=SKULL, x=[(EYE, (.86, .87, .9))], n=[('^Optic (nerve|chiasm|tract)', GOLD)], c=(0, -34, 1598), d=(0, .22, 1), up=(0, -1, 0), w=122, cut=1599.5),
 'iii': dict(b=SKULL, x=[(EYE, (.86, .87, .9)), (r'^(Superior rectus|Inferior rectus|Medial rectus|Inferior oblique|Levator palpebrae).*r$', (.62, .12, .10)), (STEM, (.80, .60, .55))], n=[(r'^Oculomotor nerve.*r$', GOLD)], c=(-20, -33, 1593), d=(-1, -.18, .28), up=(0, 0, 1), w=104, side=-24),
 'v': dict(b=SKULL + '|^Mandible', x=[(STEM, (.80, .60, .55))], n=[(r'^(Trigeminal nerve|Sensory root).*r$', GOLD), (r'^Ophthalmic nerve.r', GOLD), (r'^Maxillary nerve.r', TEAL), (r'^(Anterior division|Posterior division|Inferior alveolar|Lingual|Buccal|Mental nerve).*r$', PINK)], c=(-20, -38, 1568), d=(-1, -.22, .12), up=(0, 0, 1), w=136, side=-21),
 'vii': dict(b=SKULL + '|^Mandible', n=[(r'^Facial nerve.*r$', GOLD)], c=(-30, -26, 1572), d=(-1, -.42, -.04), up=(0, 0, 1), w=158),
 'viii': dict(b=BASE, n=[(r'^Vestibulocochlear nerve.*r$', GOLD)], c=(-17, 10, 1581), d=(.75, .55, .85), up=(0, -.2, 1), w=60, cut=1610),
 'ix': dict(b=SKULL, n=[(r'^Glossopharyngeal nerve.*r$', GOLD), (r'^Vagus nerve.*r$', TEAL), (r'^Accessory nerve.*r$', PINK)], c=(-18, 13, 1560), d=(-.12, .22, -1), up=(0, -1, 0), w=68),
 'xii': dict(b=SKULL, x=[('^Tongue', (.80, .30, .30))], n=[(r'^Hypoglossal nerve.*r$', GOLD)], c=(-14, -26, 1546), d=(-1, -.25, -.22), up=(0, 0, 1), w=124),
 'iv': dict(h=1, b=SKULL, x=[(EYE + '.*r$', (.75, .95, 1)), (r'^(Superior oblique|Trochlea of).*r$', (1, .35, .25)), (STEM, (.35, .75, 1))], n=[(r'^Trochlear nerve.*r$', GOLD)], c=(-18, -30, 1599), d=(-.8, .12, .6), up=(0, 0, 1), w=108),
 'vi': dict(h=1, b=SKULL, x=[(EYE + '.*r$', (.75, .95, 1)), (r'^Lateral rectus.*r$', (1, .35, .25)), (STEM, (.35, .75, 1))], n=[(r'^Abducens nerve.*r$', GOLD)], c=(-18, -30, 1592), d=(-.8, .12, .6), up=(0, 0, 1), w=108),
 'x': dict(h=1, b=SKULL + '|^Mandible', more=('thorax', r'(rib|Rib|Sternum|Manubrium|Body of sternum|Vertebra T)'), more2=('heart', r'.'), n=[(r'^Vagus nerve', GOLD)], c=(0, 0, 1385), d=(-.5, -1, .05), up=(0, 0, 1), w=640),
 'xi': dict(h=1, b=SKULL + '|^Mandible', x=[(r'^(Sternocleidomastoid|.*part of trapezius).*r$', (1, .35, .25))], n=[(r'^Accessory nerve.*r$', GOLD)], c=(-34, 20, 1530), d=(-1, .75, .05), up=(0, 0, 1), w=330),
}


def bis(obs, co, no):
    for o in obs:
        bm = bmesh.new(); bm.from_mesh(o.data); inv = o.matrix_world.inverted()
        g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=inv @ Vector(co), plane_no=o.matrix_world.to_3x3().transposed() @ Vector(no), clear_outer=True)
        bmesh.ops.holes_fill(bm, edges=[e for e in g['geom_cut'] if isinstance(e, bmesh.types.BMEdge)])
        bm.to_mesh(o.data); bm.free()


def glowy(c, e):
    m = mat(c, .45); p = m.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = e
    return m


def holo(c, lo, hi, pw=2.2):
    m = bpy.data.materials.new('holo'); m.use_nodes = True; m.surface_render_method = 'BLENDED'; m.use_backface_culling = False
    nt = m.node_tree; L = nt.links; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    w = nt.nodes.new('ShaderNodeLayerWeight'); p = nt.nodes.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = pw; r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value = lo; r.inputs[4].default_value = hi
    L.new(w.outputs['Facing'], p.inputs[0]); L.new(p.outputs[0], r.inputs[0]); L.new(r.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    return m


for key in KEYS:
    q = Q[key]; pats = [q['b']] + [p for p, _ in q.get('x', []) + q['n']]
    k = load('cranial-nerves', '|'.join('(' + p + ')' for p in pats))
    grp = lambda p: [o for o in k if re.search(p, o.name)]
    ner = [(grp(p), c) for p, c in q['n']]; soft = [(grp(p), c) for p, c in q.get('x', [])]
    used = {o.name for g, _ in ner + soft for o in g}; bon = [o for o in k if o.name not in used]
    for mk in ('more', 'more2'):
        if mk in q:
            had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=view.R + q[mk][0] + '.glb')
            for o in [o for o in bpy.data.objects if o not in had and o.type == 'MESH']:
                w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w
                if mk == 'more2' and not re.search('(ventricle|atrium|Heart|heart|Aorta|aorta)', o.name): bpy.data.objects.remove(o); continue
                if re.search(q[mk][1], o.name) and not re.search('nerve|muscle|artery|vein|intercost', o.name): (bon if mk == 'more' else soft.append(([], (1, .35, .30))) or soft[-1][0]).append(o)
                else: bpy.data.objects.remove(o)
    for o in [o for g, _ in ner for o in g]: print('NERVE', key, o.name)
    if q.get('cut'): bis(bon + [o for g, _ in soft for o in g if re.search(STEM, o.name)], (0, 0, q['cut'] / 1000), (0, 0, 1))
    if q.get('side'): bis(bon, (q['side'] / 1000, 0, 0), (-1, 0, 0))
    H = q.get('h'); bm_ = holo((.10, .80, 1.0), .015, .42) if H else mat((.66, .57, .43), .75)
    if key == 'x': bm_ = holo((.10, .80, 1.0), .03, .5, 1.6)
    def put(obs, m):
        for o in obs: o.data.materials.clear(); o.data.materials.append(m); n = len(o.data.polygons); o.data.polygons.foreach_set('use_smooth', [True] * n); o.data.polygons.foreach_set('material_index', [0] * n)
    put(bon, bm_)
    for g, c in soft: put(g, holo(c, .30 if c == (1, .35, .25) else .16, .9, 1.2) if H else mat(c, .6))
    for g, c in ner:
        put(g, glowy(c, 1.6 if H else .55))
        f = {'x': .0016, 'xi': .0011, 'iv': .0006, 'vi': .0006, 'vii': .0004}.get(key, .0003)
        for o in g: d = o.modifiers.new('fat', 'DISPLACE'); d.strength = f / max(1e-6, o.matrix_world.to_scale()[0]); d.mid_level = 0     # thin threads, seen from far off
    mid = Vector(q['c']) / 1000; S = 380 if TEST else 460; cam = stage(q['w'] / 1000, (S, S), mid, q['d'], q['up']); sc = bpy.context.scene
    d0 = Vector(q['d']).normalized(); u = d0.cross(Vector(q['up']).cross(d0).normalized())
    rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig); rig.location = mid; bpy.context.view_layer.update()
    for o in [cam] + [o for o in bpy.data.objects if o.type == 'LIGHT']: mw = o.matrix_world.copy(); o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted(); o.matrix_world = mw
    sc.eevee.taa_render_samples = 16 if TEST else 40; os.makedirs(os.path.join(OUT, key), exist_ok=True); rig.rotation_mode = 'AXIS_ANGLE'
    for f in ([7] if TEST else range(15)):
        a = math.radians(q.get('sway', 30)) * math.sin((f - 7) / 7 * math.pi / 2); rig.rotation_axis_angle = (a, u.x, u.y, u.z)
        sc.render.filepath = os.path.join(os.path.abspath(OUT), key, f'{f:02d}.png'); bpy.ops.render.render(write_still=True)
    print('DONE', key, flush=True)
