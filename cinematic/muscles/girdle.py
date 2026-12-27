"""Where the muscles round the shoulder girdle attach, for the end of 2-1 (Z-Anatomy / BodyParts3D, CC BY-SA 4.0).

  blender -b --python girdle.py -- [--only delt,lat]
Each picture shows the bones with one muscle lit, and the attachment asked about is worked out from the models: the part of the
muscle that touches the target bone, projected into the picture. Writes assets/xray/ff_at_*.jpg and turn/girdle/sites.json (girdle_pack.py adds them to films.json).
"""
import json, math, os, re, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
ONLY = A[A.index('--only') + 1].split(',') if '--only' in A else None
src = open(os.path.join(HERE, 'models.py'), encoding='utf-8').read(); g = {}; exec(src[src.index('def mat('):src.index('def flat(')], {'bpy': bpy}, g); mat = g['mat']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='C:/Users/davzi/Downloads/Rad-Lad-Anatomy-Viewer/assets/models/regions/shoulder.glb')
#        muscle parts, target bones, camera angle (0 front, 180 back), tilt, how near counts as touching (m)
MUS = {'delt': (['Acromial part of deltoid', 'Clavicular part of deltoid', 'Scapular spinal part of deltoid'], ['Humerus.r'], 305, 0),
       'trap': (['Ascending part of trapezius', 'Descending part of trapezius', 'Transverse part of trapezius'], ['Scapula.r', 'Clavicle.r'], 190, 25),
       'pmaj': (['pectoralis major'], ['Humerus.r'], 340, 0), 'pmin': (['Pectoralis minor'], ['Scapula.r'], 335, 5),
       'serr': (['Serratus anterior'], ['Scapula.r'], 215, 0), 'lat': (['Latissimus dorsi'], ['Humerus.r'], 345, 0)}
bone = mat('bone', (.62, .54, .40), .65); red = mat('red', (.62, .13, .11), .6, 1); hot = mat('hot', (1, .62, .04), .5)
BONES = re.compile(r'^(Humerus\.r|Scapula\.r|Clavicle\.r|Manubrium of sternum|Body of sternum|(First|Second|Third|Fourth|Fifth|Sixth|Seventh) rib\.r|Costal cartilage of \w+ rib\.r|Vertebra .*)$')
ob = {}
for o in list(bpy.data.objects):
    if o.type != 'MESH': continue
    nm = re.sub(r'\.\d+$', '', o.name); k = next((k for k, v in MUS.items() if 'muscle' in nm and nm.endswith(('.r', ').r')) and any(p in nm for p in v[0]) and 'bursa' not in nm.lower()), None)
    if not k and not BONES.match(nm): bpy.data.objects.remove(o); continue
    w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
    o.data.materials.clear(); o.data.materials.append(red if k else bone); ob[nm] = (o, k)
bpy.context.view_layer.update(); print('HAVE', sorted((n, k) for n, (o, k) in ob.items() if k))
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = False; sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 24
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.resolution_x = sc.render.resolution_y = 640
w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; B = w.node_tree.nodes['Background']; B.inputs[0].default_value = (.03, .045, .07, 1); B.inputs[1].default_value = 1
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type, cam.data.clip_end = 'ORTHO', 100; sc.collection.objects.link(cam); sc.camera = cam
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig); cam.parent = rig; cam.location = (0, -3, 0); cam.rotation_euler = (math.radians(90), 0, 0)
for rot, e, col in (((50, 0, -38), 3.6, (1, .95, .88)), ((60, 0, 60), 1.6, (.7, .85, 1)), ((-70, 0, 170), 1.6, (1, .8, .7))):
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy, l.data.color, l.data.angle = e, col, .3; l.rotation_euler = [math.radians(x) for x in rot]; l.parent = rig; sc.collection.objects.link(l)
def verts(o): return [o.matrix_world @ v.co for v in o.data.vertices]
H = verts(ob['Humerus.r'][0]); S_ = verts(ob['Scapula.r'][0]); unit = max(v.z for v in H) - min(v.z for v in H); print('humerus length', unit)      # about 0.3 m in life
near = unit * .012
OUT = os.path.join(HERE, 'turn', 'girdle'); os.makedirs(OUT, exist_ok=True); sites = {}
P0 = [v for v in S_] + [v for v in H if v.z > min(p.z for p in S_) - unit * .12]
lo, hi = [Vector([f(p[i] for p in P0) for i in range(3)]) for f in (min, max)]
for k, (parts, tgt, ang, tilt) in MUS.items():
    if ONLY and k not in ONLY: continue
    for n, (o, q) in ob.items(): o.hide_render = bool(q) and q != k
    trees = [BVHTree.FromPolygons(verts(ob[t][0]), [tuple(p.vertices) for p in ob[t][0].data.polygons]) for t in tgt]
    pts, tot = [], 0
    for n, (o, q) in ob.items():
        if q != k: continue
        o.data.materials.clear(); o.data.materials.append(red); o.data.materials.append(hot); V = verts(o); tot += len(V); d = []
        for v in V: d.append(min((t.find_nearest(v)[3] or 9) for t in trees))
        d = np.array(d); touch = d < near; pts += [v for v, t in zip(V, touch) if t]
    print(k, 'touching', len(pts), 'of', tot)
    # keep the largest cluster (muscles also brush past bones they don't attach to)
    pts = np.array([tuple(p) for p in pts]); left = set(range(len(pts))); best = []
    while left:
        s0 = [left.pop()]; grp = list(s0)
        while s0:
            c = s0.pop(); L = np.array(list(left), int)
            if not len(L): break
            nb = L[np.linalg.norm(pts[L] - pts[c], axis=1) < unit * .03]; [left.discard(int(i)) for i in nb]; s0 += [int(i) for i in nb]; grp += [int(i) for i in nb]
        if len(grp) > len(best): best = grp
        print('   cluster', len(grp), pts[grp].mean(0).round(3) if len(grp) > 5 else '')
    site = pts[best]
    if k == 'delt': site = site[site[:, 2] < site[:, 2].min() + unit * .19]                                             # the deltoid tuberosity: higher up it only brushes past the bone
    if k == 'serr':                                                                                                    # the medial border of the scapula
        Sx = np.array([tuple(v) for v in S_]); site = np.array([p for p in site if p[0] > Sx[abs(Sx[:, 2] - p[2]) < unit * .012][:, 0].max() - unit * .045])
    m = Vector(site.mean(0)); c = (lo + hi) / 2; rig.location = c; rig.rotation_euler = (math.radians(-tilt), 0, math.radians(ang)); cam.data.ortho_scale = max((hi - lo).z, (hi - lo).xy.length) * (1.5 if k == 'trap' else 1.12)
    if k == 'trap': rig.location = c + Vector((.05, 0, .06))
    bpy.context.view_layer.update(); sc.render.filepath = os.path.join(HERE, '..', '..', 'assets', 'xray', 'ff_at_' + k + '.jpg'); bpy.ops.render.render(write_still=True)
    sites[k] = [[round(p.x * 640, 1), round((1 - p.y) * 640, 1)] for p in (world_to_camera_view(sc, cam, Vector(v)) for v in site)]
J = os.path.join(OUT, 'sites.json'); sites = {**(json.load(open(J)) if os.path.exists(J) else {}), **sites}; json.dump(sites, open(os.path.join(OUT, 'sites.json'), 'w')); print('DONE')
