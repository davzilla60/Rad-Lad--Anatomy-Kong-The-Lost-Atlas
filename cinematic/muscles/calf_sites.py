"""Where the calf and shin muscles start and end, for 2-5 (Z-Anatomy / BodyParts3D, CC BY-SA 4.0, from the Rad-Lad Anatomy Viewer).
  blender -b --python calf_sites.py -- [gm_o,ac_i,...]
Like thigh_sites.py, but a muscle can touch more than one bone. Writes assets/xray/ff_at_*.jpg and turn/sites/*.json; calf_sites_pack.py adds the outlines to films.json."""
import json, math, os, re, sys
import bpy, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view
KS = sys.argv[sys.argv.index('--') + 1].split(','); HERE = os.path.dirname(os.path.abspath(__file__)); R = 'C:/Users/davzi/Downloads/Rad-Lad-Anatomy-Viewer/assets/models/regions/'
src = open(os.path.join(HERE, 'models.py'), encoding='utf-8').read(); g = {}; exec(src[src.index('def mat('):src.index('def flat(')], {'bpy': bpy}, g); mat = g['mat']
MU = {'gm': 'Medial head of gastrocnemius', 'gl': 'Lateral head of gastrocnemius', 'so': 'Soleus muscle', 'ac': 'Calcaneal tendon', 'ta': 'Tibialis anterior muscle', 'ehl': 'Extensor hallucis longus', 'edl': 'Extensor digitorum longus', 'edt': 'Tendon of extensor digitorum longus', 'pt': 'Fibularis tertius muscle'}
TOE1 = 'Distal phalanx of (first|great|big) (toe|finger)'
#        bones, touching distance (m), which part counts, camera angle (0 front, -90 outer side, 180 back), picture height (m), tilt (looking down on the foot)
SITE = {'gm_o': ('Femur', .006, lambda p: p.z > .41 and p.y > .02, 165, .20, 0), 'gl_o': ('Femur', .006, lambda p: p.z > .41 and p.y > .02, 200, .20, 0), 'so_o': ('Tibia|Fibula', .006, lambda p: p.z > .20, 185, .46, 0),
        'ac_i': ('Calcaneus', .005, lambda p: p.y > .06, 200, .20, 0), 'ta_o': ('Tibia', .005, lambda p: p.z > .18, -50, .46, 0), 'ta_i': ('Medial cuneiform bone|First metatarsal bone', .005, lambda p: True, 70, .20, 0),
        'ehl_o': ('Fibula', .006, lambda p: p.z > .1, -20, .46, 0), 'ehl_i': (TOE1, .016, lambda p: True, 20, .22, 45), 'edl_o': ('Tibia|Fibula', .005, lambda p: p.z > .21, -65, .46, 0), 'pt_i': ('Fifth metatarsal bone', .006, lambda p: True, -45, .22, 40)}
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in ('lower-leg', 'ankle'): bpy.ops.import_scene.gltf(filepath=R + f + '.glb')
bone = mat('bone', (.62, .54, .40), .65); nt = bone.node_tree; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'hot'
mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; A = [s for s in mx.inputs if s.type == 'RGBA']; A[0].default_value = (.62, .54, .40, 1); A[1].default_value = (1, .36, .01, 1); nt.links.new(at.outputs['Fac'], mx.inputs[0]); nt.links.new([s for s in mx.outputs if s.type == 'RGBA'][0], bs.inputs['Base Color'])
red = mat('red', (.62, .13, .11), .6, 1); red.node_tree.nodes
ghost = bpy.data.materials.new('ghost'); ghost.use_nodes = True; n = ghost.node_tree; b = next(q for q in n.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (.75, .12, .10, 1); b.inputs['Roughness'].default_value = .6; b.inputs['Alpha'].default_value = .30; ghost.surface_render_method = 'BLENDED'; ghost.show_transparent_back = False
ob = {}
for o in sorted(bpy.data.objects, key=lambda o: -o.dimensions.z):
    nm = re.sub(r'(\.r)(\.\d+)?$', '', o.name); ok = o.type == 'MESH' and re.search(r'\.r(\.\d+)?$', o.name) and nm not in ob and (nm in MU.values() or re.match(r'(Femur|Patella|Tibia|Fibula|Talus|Calcaneus|Navicular bone|Cuboid bone|.*cuneiform bone|\w+ metatarsal bone|\w+ phalanx of \w+ (finger|toe)( of foot)?)$', nm, re.I))
    if not ok: bpy.data.objects.remove(o); continue
    w = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(w); o.matrix_world.identity(); me = o.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.polygons.foreach_set('material_index', [0] * len(me.polygons)); me.materials.clear(); m = nm in MU.values(); me.materials.append(ghost if m else bone); ob[nm] = o
    if not m:
        bpy.context.view_layer.objects.active = o; w = o.modifiers.new('w', 'WELD'); w.merge_threshold = .00001; q = o.modifiers.new('s', 'SUBSURF'); q.levels = 2 if nm != 'Patella' else 1
        for t in ('w', 's'): bpy.ops.object.modifier_apply(modifier=t)
        o.data.attributes.new('hot', 'FLOAT', 'POINT')
sc = bpy.context.scene; sc.render.engine = 'BLENDER_EEVEE'; sc.view_settings.view_transform = 'Standard'; sc.eevee.taa_render_samples = 24; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.resolution_x = sc.render.resolution_y = 640
w = sc.world = bpy.data.worlds.new('w'); w.use_nodes = True; B = w.node_tree.nodes['Background']; B.inputs[0].default_value = (.03, .045, .07, 1); B.inputs[1].default_value = 1
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.data.type, cam.data.clip_end = 'ORTHO', 100; sc.collection.objects.link(cam); sc.camera = cam
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig); cam.parent = rig; cam.location = (0, -3, 0); cam.rotation_euler = (math.radians(90), 0, 0)
for rot, e, col in (((50, 0, -38), 3.2, (1, .95, .88)), ((60, 0, 60), 1.4, (.7, .85, 1)), ((-70, 0, 170), 1.6, (1, .8, .7))):
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy, l.data.color, l.data.angle = e, col, .3; l.rotation_euler = [math.radians(x) for x in rot]; l.parent = rig; sc.collection.objects.link(l)
OUT = os.path.join(HERE, 'turn', 'sites'); os.makedirs(OUT, exist_ok=True)
print('BONES', sorted(n for n in ob if n not in MU.values()))
for k in KS:
    tgt, near, ok, ang, span, tilt = SITE[k]; m = k.split('_')[0]
    for nm, o in ob.items(): o.hide_render = nm in MU.values() and nm != MU[m]
    mo = ob[MU[m]].data; tree = BVHTree.FromPolygons([v.co for v in mo.vertices], [tuple(p.vertices) for p in mo.polygons])
    for nm, o in ob.items():
        if nm not in MU.values(): o.data.attributes['hot'].data.foreach_set('value', [0.0] * len(o.data.vertices))
    site = []
    for nm in [n for n in ob if re.fullmatch(tgt + '( of foot)?', n, re.I) and n not in MU.values()]:
        me = ob[nm].data; h = np.zeros(len(me.vertices))
        for i, v in enumerate(me.vertices):
            d = tree.find_nearest(v.co)[3]
            if d is not None and d < near * 1.3 and ok(v.co): h[i] = min(1, max(0, (near * 1.3 - d) / (near * .6)))
        me.attributes['hot'].data.foreach_set('value', h); site += [me.vertices[i].co.copy() for i in np.nonzero(h > .5)[0]]
    print('SITE', k, len(site), [round(x, 3) for x in np.mean([tuple(p) for p in site], 0)] if site else '')
    if not site: continue
    c = sum(site, Vector()) / len(site) if span < .4 else Vector((-.085, .02, .26)); rig.location = c; rig.rotation_euler = (math.radians(-tilt), 0, math.radians(ang)); cam.data.ortho_scale = span; bpy.context.view_layer.update()
    sc.render.filepath = os.path.join(HERE, '..', '..', 'assets', 'xray', f'ff_at_{k}.jpg'); bpy.ops.render.render(write_still=True)
    dep = bpy.context.evaluated_depsgraph_get(); trees = [BVHTree.FromPolygons([v.co for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]) for nm, o in ob.items() if nm not in MU.values()]; cd = (cam.matrix_world.translation - c).normalized(); pts = []
    for p in site:
        if all(t.ray_cast(p + cd * .002, cd)[0] is None for t in trees): q = world_to_camera_view(sc, cam, p); pts.append([round(q.x * 640, 1), round((1 - q.y) * 640, 1)])
    print('SEEN', k, len(pts)); json.dump(pts, open(os.path.join(OUT, k + '.json'), 'w'))
print('DONE')
