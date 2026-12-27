"""The arm and forearm for 2-2 (Z-Anatomy / BodyParts3D, CC BY-SA 4.0), from the Rad-Lad Anatomy Viewer's upper arm and forearm.
  blender -b --python arm.py -- arm | fore [brr,sup,...]       writes turn/arm/*.png; arm_pack.py makes assets/muscles/arm_*.webp"""
import math, os, re, sys
import bpy
from mathutils import Vector
A_ = sys.argv[sys.argv.index('--') + 1:]; W = A_[0]; KS = A_[1].split(',') if len(A_) > 1 else ['brr', 'sup', 'pt', 'fdp', 'anc', 'pq']; HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, 'models.py'), encoding='utf-8').read(); g = {}; exec(src[src.index('def mat('):src.index('def flat(')], {'bpy': bpy}, g); mat = g['mat']
R = 'C:/Users/davzi/Downloads/Rad-Lad-Anatomy-Viewer/assets/models/regions/'
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in (['shoulder', 'upper-arm'] if W == 'arm' else ['forearm', 'wrist-hand-right']): bpy.ops.import_scene.gltf(filepath=R + f + '.glb')
PAT = {'bic': r'(Long|Short) head of biceps brachii', 'brach': r'Brachialis muscle', 'tri': r'(Long|Lateral|Medial) head of triceps brachii', 'brr': r'Brachioradialis', 'sup': r'Supinator', 'pt': r'(Superficial|Deep) head of pronator teres', 'fdp': r'Flexor digitorum profundus', 'anc': r'Anconeus', 'pq': r'Pronator quadratus',
       'flx': r'(Flexor carpi radialis|Palmaris longus|.*flexor carpi ulnaris|.*flexor digitorum superficialis|Flexor pollicis longus)', 'ext': r'(Extensor carpi|Extensor digit|Extensor indicis|Extensor pollicis|Abductor pollicis longus|.*extensor carpi ulnaris)'}
BONE = r'(Humerus|Radius|Ulna|Scapula|Clavicle)\.r$' if W == 'arm' else r'(Humerus|Radius|Ulna|(Scaphoid|Lunate|Triquetrum|Pisiform|Trapezium|Trapezoid|Capitate|Hamate) bone|\w+ metacarpal bone|\w+ phalanx of \w+ finger of hand)\.r$'
hot, red, bone = mat('hot', (1, .45, .02), .5, 1), mat('red', (.55, .12, .10), .6, 1), mat('bone', (.62, .54, .40), .65); C2 = {'bic': mat('c1', (1, .45, .02), .5, 1), 'brach': mat('c2', (.02, .55, .6), .5, 1), 'tri': mat('c3', (.36, .16, .95), .5, 1), 'sup': mat('c4', (1, .45, .02), .5, 1), 'pt': mat('c5', (.02, .55, .6), .5, 1), 'pq': mat('c6', (.36, .16, .95), .5, 1)}
ob, seen = [], set()
for o in list(bpy.data.objects):
    if o.type != 'MESH': continue
    nm = re.sub(r'\.\d+$', '', o.name); k = next((k for k, p in PAT.items() if re.match(p, nm, re.I) and nm.endswith('.r') and not re.search('sheath|bursa', nm, re.I)), None); b = re.match(BONE, nm)
    if nm in seen or not (k or b): bpy.data.objects.remove(o); continue
    seen.add(nm); w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); o.data.materials.clear(); o.data.materials.append(red if k else bone); ob.append((o, k, nm))
print('HAVE', sorted((k or 'bone', n) for _, k, n in ob)); bpy.context.view_layer.update()
V = lambda n: [o.matrix_world @ Vector(c) for o, k, m in ob if re.match(n, m) for c in o.bound_box]
P = V(r'Humerus') + (V(r'Radius|Ulna') if W == 'arm' else V(r'(Radius|Ulna)\.r'))
if W != 'arm': P = V(r'(Radius|Ulna)\.r')
lo, hi = [Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)]; mid = (lo + hi) / 2; print('BOX', lo, hi)
if W == 'arm':  # the elbow sits low in the frame; a little of the forearm shows
    h = V('Humerus'); z0, z1 = min(p.z for p in h), max(p.z for p in h); mid.z = (z0 + z1) / 2 - (z1 - z0) * .04; size = (z1 - z0) * 1.32
else: size = (hi - lo).z * 1.34; mid.z -= (hi - lo).z * .04
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.render.image_settings.file_format, sc.render.image_settings.color_mode = 'PNG', 'RGBA'; sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 16
w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type, cam.data.clip_end = 'ORTHO', 100; cam.data.ortho_scale = size; sc.collection.objects.link(cam); sc.camera = cam
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig); rig.location = mid; cam.parent = rig; cam.location = (0, -3, 0); cam.rotation_euler = (math.radians(90), 0, 0)
for rot, e, col in (((50, 0, -38), 3.4, (1, .95, .88)), ((60, 0, 60), 1.3, (.7, .85, 1)), ((-70, 0, 170), 2.0, (1, .8, .7))):
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy, l.data.color, l.data.angle = e, col, .3; l.rotation_euler = [math.radians(x) for x in rot]; l.parent = rig; sc.collection.objects.link(l)
OUT = os.path.join(HERE, 'turn', 'arm'); os.makedirs(OUT, exist_ok=True)
def shot(n, show, lit, ang, px=640, col=None):
    for o, k, nm in ob:
        o.hide_render = bool(k) and k not in show and k not in lit
        if k: o.data.materials[0] = (col or {}).get(k) or (hot if k in lit else red)
    sc.render.resolution_x = sc.render.resolution_y = px; rig.rotation_euler = (0, 0, math.radians(ang)); sc.render.filepath = os.path.join(OUT, n + '.png'); bpy.ops.render.render(write_still=True)
if W == 'arm':
    A = ['bic', 'brach', 'tri']; shot('all', A, A, -60, col=C2); shot('bic', A, ['bic'], -20); shot('brach', ['brach', 'tri'], ['brach'], -25); shot('tri', A, ['tri'], 165); shot('side', A, A, 90, col=C2)
else:
    F = ['brr', 'sup', 'pt', 'fdp', 'anc', 'pq', 'flx', 'ext']; T = ['sup', 'pt', 'pq']; shot('turn3', T, T, 0, col=C2); shot('fall', F, [], 0); shot('ffront', ['flx', 'pt', 'fdp', 'brr'], ['flx'], 0); shot('fback', ['ext', 'anc'], ['ext'], 180)
    for k in KS:
        for i in range(24): shot(f'{k}_{i:02d}', [], [k], i * 15, 300)
print('DONE')
