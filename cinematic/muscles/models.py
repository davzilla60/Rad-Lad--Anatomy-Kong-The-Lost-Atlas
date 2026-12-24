"""Turntables of the ten tutorial muscles, from the Rad-Lad Anatomy Viewer's models (Z-Anatomy / BodyParts3D, CC BY-SA 4.0).

  blender -b --python models.py -- [--only gmax,vl] [--n 24] [--size 420] [--probe]      frames into turn/<id>/
Each frame is drawn twice: once in colour, once as a flat map of which muscle is where (id_*.png), for taps and letters.
"""
import math, os, re, sys
import bpy
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = 'C:/Users/davzi/Downloads/Rad-Lad-Anatomy-Viewer/assets/models/regions/'
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
opt = lambda k, d: A[A.index(k) + 1] if k in A else d
N, SIZE = int(opt('--n', 24)), int(opt('--size', 420))
TEAL, GOLD, VIOL = (.02, .62, .52), (1.0, .50, .03), (.36, .16, .95)
LEGB = r'^(Femur|Patella|Tibia|Fibula|Hip bone|Sacrum|Coccyx)'
ARMB = r'^(Humerus|Scapula|Clavicle|Radius|Ulna)'
# id: model, side, bones, other muscles shown in red, [(name, pattern, colour, moved apart by)], start angle (0 front, + turns the camera to the body's left), (centre height 0..1 of the target box, zoom)
Q = {
 'gmax': ('hip', 'r', r'^(Hip bone|Sacrum|Coccyx|Femur)', None, [('Gluteus maximus', r'^Gluteus maximus', GOLD, (.015, .085, -.03)), ('Gluteus medius', r'^Gluteus medius', TEAL, (-.02, .02, .075)), ('Gluteus minimus', r'^Gluteus minimus', VIOL, (-.045, -.02, -.01))], 205, 1.0),
 'vl': ('thigh', 'r', LEGB, r'^(Sartorius|Gracilis|Adductor|Pectineus|Vastus intermedius|Semi|Long head|Short head)', [('Vastus lateralis', r'^Vastus lateralis', TEAL, None), ('Vastus medialis', r'^Vastus medialis', GOLD, None), ('Rectus femoris', r'^Rectus femoris', VIOL, None)], 345, 1.05),
 'biceps': ('upper-arm', 'l', ARMB, None, [('Biceps brachii', r'^(Long|Short) head of biceps brachii', TEAL, None)], 10, 1.25),
 'rf': ('thigh', 'r', LEGB, r'^(Gracilis|Adductor (magnus|brevis)|Pectineus|Vastus)', [('Rectus femoris', r'^Rectus femoris', GOLD, None), ('Sartorius', r'^Sartorius', VIOL, None), ('Adductor longus', r'^Adductor longus', TEAL, None)], 5, 1.05),
 'deltoid': ('shoulder', 'r', r'^(Humerus|Scapula|Clavicle|.* rib|Manubrium|Body of sternum)', None, [('Deltoid', r'^(Acromial|Clavicular|Scapular spinal) part of deltoid', TEAL, None)], 290, 1.35),
 'triceps': ('upper-arm', 'l', ARMB, None, [('Triceps brachii', r'^(Long|Lateral|Medial) head of triceps brachii', TEAL, None)], 170, 1.25),
 'scm': ('neck', '', r'^(Mandible|Manubrium|Clavicle|First rib|Atlas|Axis|Occipital|Temporal bone|Hyoid|.*vertebra|C\d|Intervertebral|.*\(C\d\)|Sphenoid|Parietal|Frontal|Maxilla|Zygomatic|Nasal|Palatine|Vomer|Ethmoid)', None, [('Sternocleidomastoid', r'^Sternocleidomastoid muscle', TEAL, None)], 325, 1.5),
 'addm': ('thigh', 'r', LEGB, None, [('Adductor magnus', r'^Adductor magnus', VIOL, None), ('Adductor longus', r'^Adductor longus', GOLD, None), ('Adductor brevis', r'^Adductor brevis', TEAL, None)], 35, 1.1),
 'gastroc': ('lower-leg', 'r', r'^(Femur|Tibia|Fibula|Patella|Calcaneus|Talus|Cuboid|Navicular|.*metatarsal|.*cuneiform|.*phalan)', r'^(Soleus)', [('Gastrocnemius', r'^(Lateral|Medial) head of gastrocnemius|^Calcaneal tendon', TEAL, None)], 160, 1.1),
 'vm': ('thigh', 'r', LEGB, None, [('Vastus medialis', r'^Vastus medialis', VIOL, None), ('Vastus lateralis', r'^Vastus lateralis', GOLD, None), ('Rectus femoris', r'^Rectus femoris', TEAL, None)], 20, 1.05),
}


def mat(name, col, rough=.55, stripe=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    if 'Sheen Weight' in b.inputs:
        b.inputs['Sheen Weight'].default_value = .15
    if stripe:                                              # faint fibres
        nt = m.node_tree
        c, sc, n, r = nt.nodes.new('ShaderNodeTexCoord'), nt.nodes.new('ShaderNodeMapping'), nt.nodes.new('ShaderNodeTexNoise'), nt.nodes.new('ShaderNodeMix')
        sc.inputs['Scale'].default_value = (90, 90, 7)
        n.inputs['Scale'].default_value = 2.2
        r.data_type = 'RGBA'
        r.inputs[6].default_value = (*[x * .55 for x in col], 1)
        r.inputs[7].default_value = (*[min(1, x * 1.25 + .03) for x in col], 1)
        nt.links.new(c.outputs['Object'], sc.inputs[0]); nt.links.new(sc.outputs[0], n.inputs['Vector'])
        nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[2], b.inputs['Base Color'])
    return m


def flat(col):
    m = bpy.data.materials.new('id')
    m.use_nodes = True
    nt = m.node_tree
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*col, 1)
    nt.links.new(e.outputs[0], nt.nodes['Material Output'].inputs[0])
    return m


def run(k):
    f, side, bones, other, targets, start, pad = Q[k]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=SRC + f + '.glb')
    red, bone = mat('red', (.42, .075, .06), .6, 1), mat('bone', (.62, .54, .40), .65)
    tm = [mat(t[0], t[2], .5, 1) for t in targets]
    keep, tobj = [], []
    for o in [o for o in bpy.data.objects if o.type == 'MESH']:
        nm = re.sub(r'\.\d+$', '', o.name)
        base, s = (nm[:-2], nm[-1]) if re.search(r'\.[lr]$', nm) else (nm, '')
        i = next((i for i, t in enumerate(targets) if re.search(t[1], base)), None)
        ok = (not side or s in ('', side)) and not (i is None and re.search(r'nerve|arter|vein|ligament|tonsil|fascia|region|Deltoid|Scapular spinal|capsule|muscle|membrane|labrum', base) and not (other and re.search(other, base)))
        if k in ('gmax',) and re.search(r'^(Hip bone)', base):
            ok = True
        if k == 'deltoid' and base != 'Humerus' and re.search(bones, base) and not re.search('Scapula|Clavicle', base):
            ok = not re.search('fascia|ligament|region|arter|vein|nerve', base)
        w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w
        if i is not None and ok:
            m, idc = tm[i], (((1, 0, 0), (0, 1, 0), (0, 0, 1))[i])
            if targets[i][3]:
                o.location += Vector(targets[i][3])
            tobj.append(o)
        elif re.search(bones, base) and ok:
            m, idc = bone, (0, 0, 0)
        elif other and re.search(other, base) and ok:
            m, idc = red, (0, 0, 0)
        else:
            bpy.data.objects.remove(o)
            continue
        o.data.materials.clear(); o.data.materials.append(m)
        for p in o.data.polygons:
            p.material_index = 0
        o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
        keep.append((o, m, flat(idc)))
    if '--probe' in A:
        print('PROBE', k, [o.name for o, _, _ in keep])
    bpy.context.view_layer.update()
    P = [o.matrix_world @ Vector(c) for o in tobj for c in o.bound_box]
    lo, hi = [Vector([fn(p[i] for p in P) for i in range(3)]) for fn in (min, max)]
    mid, rad = (lo + hi) / 2, max(hi.z - lo.z, (hi - lo).xy.length) / 2 * pad
    sc = bpy.context.scene
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.film_transparent = True
    sc.render.image_settings.file_format, sc.render.image_settings.color_mode = 'PNG', 'RGBA'
    w = sc.world = bpy.data.worlds.new('w')
    w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .62, .75, 1)
    w.node_tree.nodes['Background'].inputs[1].default_value = .55
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    cam.data.type, cam.data.ortho_scale = 'ORTHO', rad * 2
    cam.data.clip_end = 100
    sc.collection.objects.link(cam); sc.camera = cam
    rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig); rig.location = mid
    cam.parent = rig; cam.location = (0, -3, .35); cam.rotation_euler = (math.radians(90) - math.atan2(.35, 3), 0, 0)
    for rot, e, col in (((50, 0, -38), 3.6, (1, .95, .88)), ((60, 0, 60), 1.3, (.7, .85, 1)), ((-70, 0, 170), 2.0, (1, .8, .7))):
        l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
        l.data.energy, l.data.color, l.data.angle = e, col, .3
        l.rotation_euler = [math.radians(x) for x in rot]; l.parent = rig
        sc.collection.objects.link(l)
    out = os.path.join(HERE, 'turn', k); os.makedirs(out, exist_ok=True)
    for idp in (0, 1):
        for o, m, i in keep:
            o.data.materials[0] = i if idp else m
        sc.view_settings.view_transform = 'Raw' if idp else 'Standard'
        sc.render.filter_size = .01 if idp else 1.3
        sc.eevee.taa_render_samples = 1 if idp else 24
        sc.render.resolution_x = sc.render.resolution_y = SIZE // 3 if idp else SIZE
        for n in range(N):
            rig.rotation_euler = (0, 0, math.radians(start + 360 * n / N))
            sc.render.filepath = os.path.join(out, ('id_' if idp else 'f') + f'{n:02d}.png')
            bpy.ops.render.render(write_still=True)
    print('DONE', k, flush=True)


for k in (opt('--only', '') or ','.join(Q)).split(','):
    run(k)
