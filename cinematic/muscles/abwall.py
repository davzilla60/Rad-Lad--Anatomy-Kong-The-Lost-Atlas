"""The abdominal wall for 2-3, layer by layer (Z-Anatomy / BodyParts3D, CC BY-SA 4.0), from the Rad-Lad Anatomy Viewer's abdomen.
  blender -b --python abwall.py        writes turn/abwall/*.png; then abwall_pack.py -> assets/muscles/ab_hl.webp"""
import math, os, re
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, 'models.py'), encoding='utf-8').read(); g = {}; exec(src[src.index('def mat('):src.index('def flat(')], {'bpy': bpy}, g); mat = g['mat']
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='C:/Users/davzi/Downloads/Rad-Lad-Anatomy-Viewer/assets/models/regions/abdomen.glb')
PAT = {'eo': 'External abdominal oblique', 'io': 'Internal abdominal oblique', 'ta': 'Transversus abdominis', 'ra': 'Rectus abdominis', 'la': 'Linea alba'}
COL = {'eo': (1.0, .27, .04), 'io': (.02, .55, .60), 'ta': (.36, .16, .95), 'ra': (1.0, .55, .03), 'la': (.85, .80, .68)}
M = {k: mat(k, c, .55, 1) for k, c in COL.items()}; bone = mat('bone', (.62, .54, .40), .65); ob = []
for o in list(bpy.data.objects):
    if o.type != 'MESH': continue
    nm = re.sub(r'\.\d+$', '', o.name); k = next((k for k, p in PAT.items() if nm.startswith(p)), None)
    if not k and not re.match(r'(\w+ rib\.|Hip bone|Sacrum|Vertebra L)', nm): bpy.data.objects.remove(o); continue
    w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons)); o.data.materials.clear(); o.data.materials.append(M[k] if k else bone); ob.append((o, k, nm))
print('HAVE', sorted({n for _, k, n in ob if k})); bpy.context.view_layer.update()
P = [o.matrix_world @ Vector(c) for o, k, _ in ob if k for c in o.bound_box]; lo, hi = [Vector([f(p[i] for p in P) for i in range(3)]) for f in (min, max)]; mid = (lo + hi) / 2
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.render.film_transparent = True; sc.render.image_settings.file_format, sc.render.image_settings.color_mode = 'PNG', 'RGBA'; sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 24; sc.render.resolution_x = sc.render.resolution_y = 640
w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .75, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type, cam.data.clip_end = 'ORTHO', 100; cam.data.ortho_scale = max((hi - lo).z, (hi - lo).x) * 1.08; sc.collection.objects.link(cam); sc.camera = cam
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig); rig.location = mid; cam.parent = rig; cam.location = (0, -3, 0); cam.rotation_euler = (math.radians(90), 0, 0)
for rot, e, col in (((50, 0, -38), 3.4, (1, .95, .88)), ((60, 0, 60), 1.3, (.7, .85, 1)), ((-70, 0, 170), 2.0, (1, .8, .7))):
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy, l.data.color, l.data.angle = e, col, .3; l.rotation_euler = [math.radians(x) for x in rot]; l.parent = rig; sc.collection.objects.link(l)
OUT = os.path.join(HERE, 'turn', 'abwall'); os.makedirs(OUT, exist_ok=True)
def shot(n, show, ang):
    for o, k, nm in ob: o.hide_render = bool(k) and not (k in show or (k + nm[-1]) in show)
    rig.rotation_euler = (0, 0, math.radians(ang)); sc.render.filepath = os.path.join(OUT, n + '.png'); bpy.ops.render.render(write_still=True)
# the body's right is on the viewer's left. 'cut' peels one layer at a time: all of it on the left side, deeper ones on the right
shot('eo', ['eo', 'ra', 'la'], -28); shot('io', ['io', 'ra', 'la'], -28); shot('ta', ['ta', 'ra', 'la'], -28); shot('ra', ['ra', 'la', 'ta'], 0)
shot('all', ['eo', 'io', 'ta', 'ra', 'la'], 0); shot('cut', ['eor', 'iol', 'ra', 'la', 'ta'], 0); shot('eo_f', ['eo', 'la'], 0); shot('io_f', ['io', 'la'], 0)
print('DONE')
