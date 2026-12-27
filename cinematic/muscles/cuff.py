"""The rotator cuff for Muscle Mayhem 2-1, from the Rad-Lad Anatomy Viewer's shoulder (Z-Anatomy / BodyParts3D, CC BY-SA 4.0).

  blender -b --python cuff.py -- [--only turn,hl,big] [--size 420]
turn/cuff/all_NN.png   the four muscles (+ teres major in grey) turning, 24 frames
turn/cuff/hl_*.png     one muscle lit, the others pale: ss is tm sc, and min / maj for the teres lesson
turn/cuff/big_*.png    the bare bones and muscles, large, for the scenery
"""
import math, os, re, sys
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda k, d: A[A.index(k) + 1] if k in A else d
SIZE, ONLY = int(opt('--size', 420)), opt('--only', 'hl,turn,big').split(',')
src = open(os.path.join(HERE, 'models.py'), encoding='utf-8').read()
g = {}; exec(src[src.index('def mat('):src.index('def flat(')], {'bpy': bpy}, g); mat = g['mat']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='C:/Users/davzi/Downloads/Rad-Lad-Anatomy-Viewer/assets/models/regions/shoulder.glb')
COL = {'ss': (1.0, .50, .03), 'is': (.02, .62, .52), 'tm': (1.0, .13, .30), 'sc': (.36, .16, .95), 'maj': (.30, .33, .40)}
PAT = {'ss': 'Supraspinatus muscle', 'is': 'Infraspinatus muscle', 'tm': 'Teres minor muscle', 'sc': 'Subscapularis muscle', 'maj': 'Teres major muscle'}
M = {k: mat(k, c, .5, 1) for k, c in COL.items()}; bone = mat('bone', (.62, .54, .40), .65); pale = mat('pale', (.50, .40, .36), .7, 1); red = mat('red', (.50, .12, .10), .6, 1)
ob, tm_ = {}, []
for o in [o for o in bpy.data.objects]:
    if o.type != 'MESH': continue
    nm = re.sub(r'\.\d+$', '', o.name); k = next((k for k, p in PAT.items() if nm == p + '.r'), None) or (nm[:-2] if nm in ('Humerus.r', 'Scapula.r', 'Clavicle.r') else None)
    if not k: bpy.data.objects.remove(o); continue
    w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); ob[k] = o
print('HAVE', sorted(ob)); bpy.context.view_layer.update()
def box(ks):
    P = [ob[k].matrix_world @ Vector(c) for k in ks for c in ob[k].bound_box]; return [Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)]
lo, hi = box(['ss', 'is', 'tm', 'sc', 'maj']); mid, rad = (lo + hi) / 2, max(hi.z - lo.z, (hi - lo).xy.length) / 2 * 1.08
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.render.image_settings.file_format, sc.render.image_settings.color_mode = 'PNG', 'RGBA'
sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 24
w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type, cam.data.ortho_scale, cam.data.clip_end = 'ORTHO', rad * 2, 100; sc.collection.objects.link(cam); sc.camera = cam
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig); rig.location = mid; cam.parent = rig; cam.location = (0, -3, .35); cam.rotation_euler = (math.radians(90) - math.atan2(.35, 3), 0, 0)
for rot, e, col in (((50, 0, -38), 3.6, (1, .95, .88)), ((60, 0, 60), 1.3, (.7, .85, 1)), ((-70, 0, 170), 2.0, (1, .8, .7))):
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy, l.data.color, l.data.angle = e, col, .3; l.rotation_euler = [math.radians(x) for x in rot]; l.parent = rig; sc.collection.objects.link(l)
OUT = os.path.join(HERE, 'turn', 'cuff'); os.makedirs(OUT, exist_ok=True)
def dress(lit, hide=()):
    for k, o in ob.items():
        o.data.materials.clear(); o.data.materials.append(bone if k in ('Humerus', 'Scapula', 'Clavicle') else M[k] if k in lit else pale); o.hide_render = k in hide
def shot(name, ang, size):
    rig.rotation_euler = (0, 0, math.radians(ang)); sc.render.resolution_x = sc.render.resolution_y = size; sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True)
ALL = ['ss', 'is', 'tm', 'sc', 'maj']
if 'hl' in ONLY:      # angle: 0 is the front, 180 the back; the right shoulder is on the viewer's left from the front
    for n, lit, hide, a in (('ss', ['ss'], ['maj'], 165), ('is', ['is'], ['maj'], 185), ('tm', ['tm'], ['maj'], 185), ('sc', ['sc'], ['maj'], 0), ('min', ['tm'], ['ss', 'is', 'sc'], 185), ('maj', ['maj'], ['ss', 'is', 'sc'], 0), ('both', ['tm', 'maj'], ['ss', 'is', 'sc'], 200), ('bothf', ['tm', 'maj'], ['ss', 'is', 'sc'], 335)):
        dress(lit, hide); shot('hl_' + n, a, SIZE)
if 'turn' in ONLY:
    dress(ALL[:4], ['maj'])
    for n in range(24): shot(f'all_{n:02d}', 180 + n * 15, SIZE)
if 'big' in ONLY:
    cam.data.ortho_scale = rad * 2.3
    for k, o in ob.items(): o.hide_render = False; o.data.materials.clear(); o.data.materials.append(bone if k in ('Humerus', 'Scapula', 'Clavicle') else red)
    shot('big_back', 180, 900); shot('big_front', 0, 900)
print('DONE')
