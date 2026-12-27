"""The limb nerves for the Plexus Keeper fight: Z-Anatomy models, one turning view each (as tools/fossil/nerves/nerves.py).
  blender -b --python tools/muscle/plexus/nerves.py -- roots,sciatic,... <out folder> [--test]     (15 frames each, or only the middle one)
The first eight are solid, for the questions. Those that begin with x are the holograms of the Great Weave: the nerve in gold and the
muscles it works in red. The right side of the body is -X, the front is -Y. The anatomy viewer's models are only read."""
import math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'fossil', 'foramen'))
import view
view.R = os.environ.get('MODELS', os.path.join(HERE, '..', '..', '..', '..', '..', 'Rad-Lad-Anatomy-Viewer', 'assets', 'models', 'regions') + os.sep)
from view import *
A = sys.argv[sys.argv.index('--') + 1:]; KEYS, OUT, TEST = A[0].split(','), A[1], '--test' in A
GOLD, RED = (1, .60, .04), (1, .30, .22)
r = lambda p: '^(' + p + r').*\.r$'
HAND = r'^((Capitate|Hamate|Lunate|Pisiform|Scaphoid|Trapezium|Trapezoid|Triquetrum|First metacarpal|Second metacarpal|Third metacarpal|Fourth metacarpal|Fifth metacarpal) bone|(Distal|Middle|Proximal) phalanx).*\.r$'
FOOT = r'^(Calcaneus|Talus|Navicular bone|Cuboid bone|.*cuneiform bone|.*metatarsal bone).*\.r$'
PLEX = r'^(Roots of brachial plexus|.*trunk of brachial plexus|.*division of .* trunk of brachial plexus|.* cord of brachial plexus|Axillary nerve|Radial nerve|Median nerve|Ulnar nerve|Musculocutaneous nerve|Suprascapular nerve|Long thoracic nerve).*\.r$'
# s: [(region, bones)], n [(region, nerve)], m [(region, muscles)], d camera direction, w width mm, f the point to look at: a fraction of the way through the nerve's own box (or c, in mm), k extra thickness mm
Q = {
 'roots': dict(s=[('brachial-plexus', r'^(Vertebra|Atlas|Axis|First rib.*r$|Clavicle.r|Scapula.r|Humerus.r|Manubrium)')], n=[('brachial-plexus', PLEX)], d=(-.45, -1, .12), w=330, f=(0.62, 0.5, 0.66), k=.4),
 'sciatic': dict(s=[('thigh', r'^(Hip bone|Sacrum|Coccyx|Femur.r|Tibia.r|Fibula.r)')], n=[('thigh', r('Sciatic nerve|Tibial nerve|Common fibular nerve'))], d=(-.35, 1, .05), w=760, f=(0.9, 0.5, 0.56), k=1.6),
 'axil': dict(s=[('shoulder', r'^(Humerus.r|Scapula.r|Clavicle.r)')], n=[('shoulder', r('Axillary nerve|Muscular branches of axillary nerve'))], d=(-.75, 1, .1), w=230, f=(.5, .5, .5), k=.8),
 'radial': dict(s=[('upper-arm', r'^(Humerus.r|Scapula.r|Clavicle.r|Radius.r|Ulna.r)')], n=[('upper-arm', r('Radial nerve'))], d=(-.45, 1, .05), w=400, f=(.5, .5, .55), k=1.2),
 'ulnar': dict(s=[('forearm', r'^(Humerus.r|Radius.r|Ulna.r)')], n=[('forearm', r('Ulnar nerve'))], d=(.95, .75, .1), w=170, c=(-195, 25, 1085), k=.6),
 'median': dict(s=[('wrist-hand-right', HAND + '|^(Radius|Ulna).r')], n=[('wrist-hand-right', r('Median nerve|Common palmar digital branches of median nerve|Proper palmar digital branches of median nerve'))], d=(0, -1, 0), w=235, c=(-285, -60, 790), k=.5),
 'femoral': dict(s=[('thigh', r'^(Hip bone|Sacrum|Coccyx|Femur.r|Patella.r|Tibia.r|Fibula.r)')], n=[('thigh', r('Femoral nerve|Anterior cutaneous branches of femoral nerve')), ('hip', r('Femoral nerve'))], d=(-.4, -1, .08), w=640, f=(0.6, 0.5, 0.42), k=1.3),
 'fibular': dict(s=[('lower-leg', FOOT + '|^(Femur|Tibia|Fibula|Patella).r')], n=[('lower-leg', r('Common fibular nerve|Deep fibular nerve|Superficial fibular nerve'))], d=(-1, -.25, .05), w=330, f=(0.5, 0.5, 0.72), k=1.0),
 'xfoot': dict(h=1, s=[('lower-leg', FOOT + '|^(Femur|Tibia|Fibula|Patella).r')], n=[('lower-leg', r('Common fibular nerve|Deep fibular nerve|Superficial fibular nerve'))], m=[('lower-leg', r('Tibialis anterior|Extensor digitorum longus|Extensor hallucis longus|Fibularis'))], d=(-1, -.55, .05), w=580, f=(0.5, 0.5, 0.47), k=2.2),
 'xwrist': dict(h=1, s=[('forearm', r'^(Humerus|Radius|Ulna).r|' + HAND)], n=[('forearm', r('Radial nerve|Deep branch of radial nerve|Superficial branch of radial nerve'))], m=[('forearm', r('Extensor|Abductor pollicis longus|.*head of extensor carpi ulnaris'))], d=(-.75, 1, .05), w=460, c=(-250, 0, 950), k=1.5),
 'xwing': dict(h=1, s=[('shoulder', r'^(Scapula.r|Clavicle.r|Humerus.r|Vertebra|.* rib|Manubrium|Body of sternum)')], n=[('shoulder', r('Long thoracic nerve'))], m=[('shoulder', r('Serratus anterior'))], d=(-1, -.35, .05), w=400, f=(0.75, 0.5, 0.5), k=1.8),
 'xthigh': dict(h=1, s=[('thigh', r'^(Hip bone|Sacrum|Coccyx|Femur.r|Patella.r|Tibia.r)')], n=[('thigh', r('Obturator nerve|Anterior branch of obturator nerve|Posterior branch of obturator nerve'))], m=[('thigh', r('Adductor longus|Adductor brevis|Adductor magnus|Gracilis'))], d=(-.25, -1, .05), w=640, f=(0.9, 0.5, 0.55), k=2.0),
 'xtoe': dict(h=1, s=[('lower-leg', FOOT + '|^(Femur|Tibia|Fibula|Patella).r')], n=[('lower-leg', r('Tibial nerve'))], m=[('lower-leg', r('.*head of gastrocnemius|Soleus|Calcaneal tendon'))], d=(-.6, 1, .05), w=580, f=(0.5, 0.5, 0.47), k=2.2),
 'xhip': dict(h=1, s=[('hip', r'^(Hip bone|Sacrum|Coccyx|Femur)')], n=[('hip', r('Superior gluteal nerve'))], m=[('hip', r('Gluteus medius|Gluteus minimus'))], d=(-.7, 1, .12), w=330, f=(.6, .5, .3), k=1.4),
 'xelbow': dict(h=1, s=[('upper-arm', r'^(Humerus|Scapula|Clavicle|Radius|Ulna).r')], n=[('upper-arm', r('Musculocutaneous nerve'))], m=[('upper-arm', r('Long head of biceps|Short head of biceps|Brachialis|Coracobrachialis'))], d=(-.35, -1, .05), w=470, f=(0.5, 0.5, 0.6), k=1.6),
 'xfing': dict(h=1, s=[('wrist-hand-right', HAND + '|^(Radius|Ulna).r')], n=[('wrist-hand-right', r('Ulnar nerve|Deep branch of ulnar nerve|Superficial branch of ulnar nerve|.*palmar digital branches of ulnar nerve'))], m=[('wrist-hand-right', r('Dorsal interossei|Palmar interossei|Abductor digiti minimi'))], d=(.1, -1, 0), w=215, c=(-285, -60, 775), k=.9),
}


def solid(c, e=0):
    m = mat(c, .7 if not e else .45); p = m.node_tree.nodes['Principled BSDF']
    if e: p.inputs['Emission Color'].default_value = (*c, 1); p.inputs['Emission Strength'].default_value = e
    return m


def holo(c, lo, hi, pw=2.2):
    m = bpy.data.materials.new('holo'); m.use_nodes = True; m.surface_render_method = 'BLENDED'; m.use_backface_culling = False
    nt = m.node_tree; L = nt.links; e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    w = nt.nodes.new('ShaderNodeLayerWeight'); p = nt.nodes.new('ShaderNodeMath'); p.operation = 'POWER'; p.inputs[1].default_value = pw; g = nt.nodes.new('ShaderNodeMapRange'); g.inputs[3].default_value = lo; g.inputs[4].default_value = hi
    L.new(w.outputs['Facing'], p.inputs[0]); L.new(p.outputs[0], g.inputs[0]); L.new(g.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    return m


for key in KEYS:
    q = Q[key]; H = q.get('h'); regs = {}
    for part in 'snm':
        for reg, pat in q.get(part, []): regs.setdefault(reg, []).append((part, pat))
    bpy.ops.wm.read_factory_settings(use_empty=True); got = dict(s=[], n=[], m=[]); seen = set()
    for reg, L_ in regs.items():
        had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=view.R + reg + '.glb')
        for o in [o for o in bpy.data.objects if o not in had and o.type == 'MESH']:
            w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; base = re.sub(r'\.\d+$', '', o.name)
            hit = next((p for p, pat in L_ if re.search(pat, base) and not (p == 's' and re.search('nerve|muscle|arter|vein|ligament|cartilage|intercost|joint|disc|tubercle of', base))), None)
            if hit and (hit, base) not in seen: seen.add((hit, base)); got[hit].append(o)
            else: bpy.data.objects.remove(o)
    print('PARTS', key, {k: len(v) for k, v in got.items()}, [o.name for o in got['n']], [o.name for o in got['m']], flush=True)
    def put(obs, m):
        for o in obs: o.data.materials.clear(); o.data.materials.append(m); n = len(o.data.polygons); o.data.polygons.foreach_set('use_smooth', [True] * n); o.data.polygons.foreach_set('material_index', [0] * n)
    put(got['s'], holo((.10, .80, 1.0), .02, .42) if H else solid((.66, .57, .43))); put(got['m'], holo(RED, .30, .9, 1.2)); put(got['n'], solid(GOLD, 1.6 if H else .55))
    for o in got['n']: d = o.modifiers.new('fat', 'DISPLACE'); d.strength = q['k'] / 1000 / max(1e-6, o.matrix_world.to_scale()[0]); d.mid_level = 0      # thin threads, seen from far off
    bpy.context.view_layer.update(); lo, hi = bounds(got['n']); mid = Vector(q['c']) / 1000 if 'c' in q else Vector([lo[i] + (hi[i] - lo[i]) * q['f'][i] for i in range(3)]); print('BOX', [round(v * 1000) for v in lo], [round(v * 1000) for v in hi])
    S = 380 if TEST else 460; cam = stage(q['w'] / 1000, (S, S), mid, q['d'], (0, 0, 1)); sc = bpy.context.scene; u = Vector((0, 0, 1))
    rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig); rig.location = mid; bpy.context.view_layer.update()
    for o in [cam] + [o for o in bpy.data.objects if o.type == 'LIGHT']: mw = o.matrix_world.copy(); o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted(); o.matrix_world = mw
    sc.eevee.taa_render_samples = 16 if TEST else 40; os.makedirs(os.path.join(OUT, key), exist_ok=True); rig.rotation_mode = 'AXIS_ANGLE'
    for f in ([7] if TEST else range(15)):
        a = math.radians(q.get('sway', 32)) * math.sin((f - 7) / 7 * math.pi / 2); rig.rotation_axis_angle = (a, u.x, u.y, u.z)
        sc.render.filepath = os.path.join(os.path.abspath(OUT), key, f'{f:02d}.png'); bpy.ops.render.render(write_still=True)
    print('DONE', key, flush=True)
