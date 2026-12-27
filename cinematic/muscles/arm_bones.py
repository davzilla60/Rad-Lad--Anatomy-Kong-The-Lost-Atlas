"""The giant arms of 2-2, as game pieces (Z-Anatomy / BodyParts3D, CC BY-SA 4.0): right arm bones from the Rad-Lad Anatomy Viewer.
  blender -b --python arm_bones.py      writes turn/bones/*.png + pts.json; arm_bones_pack.py lines them up into assets/muscles/arm_b_*.webp
side: seen from the outside, front of the body to the right. roll: seen from the outside and a little from the front, the radius and hand turning about the line from
the head of the radius to the head of the ulna, from palm forward (0) to palm back (8)."""
import json, math, os, re
import bpy
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, 'models.py'), encoding='utf-8').read(); g = {}; exec(src[src.index('def mat('):src.index('def flat(')], {'bpy': bpy}, g)
R = 'C:/Users/davzi/Downloads/Rad-Lad-Anatomy-Viewer/assets/models/regions/'; PX = 1500; SPAN = .62
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in ('forearm', 'wrist-hand-right'): bpy.ops.import_scene.gltf(filepath=R + f + '.glb')
HAND = r'((Scaphoid|Lunate|Triquetrum|Pisiform|Trapezium|Trapezoid|Capitate|Hamate) bone|\w+ metacarpal bone|\w+ phalanx of \w+ finger of hand)\.r$'
bone = g['mat']('bone', (.66, .56, .41), .7); ob = {}
for o in list(bpy.data.objects):
    if o.type != 'MESH': continue
    nm = re.sub(r'\.\d+$', '', o.name); k = 'hand' if re.match(HAND, nm) else {'Humerus.r': 'hum', 'Radius.r': 'rad', 'Ulna.r': 'uln'}.get(nm)
    if not k or nm in ob: bpy.data.objects.remove(o); continue
    w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); o.data.materials.clear(); o.data.materials.append(bone); ob[nm] = (o, k)
bpy.context.view_layer.update(); print('BONES', len(ob))
V = lambda n: [ob[n][0].matrix_world @ v.co for v in ob[n][0].data.vertices]
def end(n, top, f):      # the middle of the top or bottom slice of a bone
    v = V(n); z0, z1 = min(p.z for p in v), max(p.z for p in v); c = [p for p in v if (p.z > z1 - (z1 - z0) * f if top else p.z < z0 + (z1 - z0) * f)]; return sum(c, Vector()) / len(c)
sh, el, rh, uh = end('Humerus.r', 1, .1), end('Humerus.r', 0, .06), end('Radius.r', 1, .06), end('Ulna.r', 0, .05); lu = V('Lunate bone.r'); wr = sum(lu, Vector()) / len(lu); tip = min(V('Distal phalanx of third finger of hand.r'), key=lambda p: p.z)
print('POINTS', sh, el, wr, tip)
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.render.image_settings.file_format, sc.render.image_settings.color_mode = 'PNG', 'RGBA'; sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 24; sc.render.resolution_x = sc.render.resolution_y = PX
w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .60, .72, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .7
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type, cam.data.clip_end = 'ORTHO', 100; cam.data.ortho_scale = SPAN; sc.collection.objects.link(cam); sc.camera = cam
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig); cam.parent = rig; cam.location = (0, -3, 0); cam.rotation_euler = (math.radians(90), 0, 0)
for rot, e, col in (((50, 0, -38), 3.2, (1, .95, .86)), ((60, 0, 60), 1.2, (.72, .8, 1)), ((-70, 0, 170), 1.6, (1, .78, .7))):
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy, l.data.color, l.data.angle = e, col, .3; l.rotation_euler = [math.radians(x) for x in rot]; l.parent = rig; sc.collection.objects.link(l)
OUT = os.path.join(HERE, 'turn', 'bones'); os.makedirs(OUT, exist_ok=True); PT = {}
def shot(n, show, ang, at, pts):
    for o, k in ob.values(): o.hide_render = k not in show
    rig.location, rig.rotation_euler = at, (0, 0, math.radians(ang)); bpy.context.view_layer.update(); sc.render.filepath = os.path.join(OUT, n + '.png'); bpy.ops.render.render(write_still=True)
    PT[n] = [[round(c.x * PX, 1), round((1 - c.y) * PX, 1)] for c in (world_to_camera_view(sc, cam, p) for p in pts)]
low = (el + tip) / 2; mid = (sh + el) / 2
shot('hum', ['hum'], -90, mid, [el, sh]); shot('fore', ['rad', 'uln'], -90, low, [el, wr]); shot('hand', ['hand'], -90, low, [wr, tip])
ax = (uh - rh).normalized(); st = {n: o.matrix_world.copy() for n, (o, k) in ob.items() if k in ('rad', 'hand')}
for i in range(9):
    M = Matrix.Translation(rh) @ Matrix.Rotation(math.radians(-i * 20), 4, ax) @ Matrix.Translation(-rh)
    for n, m in st.items(): ob[n][0].matrix_world = M @ m
    shot(f'roll{i}', ['rad', 'uln', 'hand'], -62, low, [el, uh])
json.dump(PT, open(os.path.join(OUT, 'pts.json'), 'w')); print('DONE', PT)
