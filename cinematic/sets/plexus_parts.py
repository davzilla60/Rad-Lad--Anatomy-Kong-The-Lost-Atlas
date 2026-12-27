"""Real shapes for the Plexus Gate (sets/plexus_gate.py), taken once from the Rad-Lad Anatomy Viewer's models (Z-Anatomy / BodyParts3D, CC BY-SA 4.0).

  blender -b --python sets/plexus_parts.py        writes sets/plexus_tex/parts.npz

'vert'  one lumbar vertebra (L3), thinned; its axis is Z, its front -Y, 1 unit across.
'bone_*', 'arm_*', 'leg_*'  the spine, arms and legs with the brachial and the lumbar and sacral nerves, in metres, for the picture in the gate.
"""
import os
import re

import bpy
import numpy as np

R = 'C:/Users/davzi/Downloads/Rad-Lad-Anatomy-Viewer/assets/models/regions/'
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = {}


key_nerve = lambda p: 'nerve' in p or 'Roots' in p or 'radial' in p


def grab(region, pat, ratio):
    """All the parts of a region whose names match, thinned and joined: (verts, tris)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=R + region + '.glb')
    vs, fs, n = [], [], 0
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and re.search(pat, o.name) and (key_nerve(pat) or not re.search(r'arter|vein|nerve|ligament|tend|muscle|branch|gland|sinus|arch|cartilage|capsule|sheath|bursa|node|perfor|plantar|superficial', o.name, re.I))]:
        m = o.modifiers.new('D', 'DECIMATE')
        m.ratio = min(1, max(ratio, 160 / max(1, len(o.data.polygons))))
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        me.calc_loop_triangles()
        v = np.array([o.matrix_world @ q.co for q in me.vertices], np.float32)
        f = np.array([t.vertices[:] for t in me.loop_triangles], np.int32)
        if len(v) and len(f):
            vs.append(v)
            fs.append(f + n)
            n += len(v)
        print(region, o.name, len(f), flush=True)
    return np.concatenate(vs), np.concatenate(fs)


def many(key, items):
    V, F, n = [], [], 0
    for region, pat, ratio in items:
        v, f = grab(region, pat, ratio)
        V.append(v)
        F.append(f + n)
        n += len(v)
    OUT[key + '_v'], OUT[key + '_f'] = np.concatenate(V), np.concatenate(F)


v, f = grab('lumbar-spine', r'^Vertebra L3$', .35)
v = v - (v.min(0) + v.max(0)) / 2
OUT['vert_v'], OUT['vert_f'] = v / np.ptp(v[:, 0]), f
many('bone', [('brachial-plexus', r'^Vertebra (C|T)', .12), ('thoracic-spine', r'^Vertebra T([3-9]|1[01])$', .10), ('lumbar-spine', r'^(Vertebra (L|T12)|Sacrum)', .12), ('shoulder', r'^(Scapula|Clavicle)', .10),
              ('upper-arm', r'^Humerus', .10), ('forearm', r'^(Radius|Ulna)\.', .10), ('hip', r'^(Femur\.|Ilium|Ischium|Pubis|Hip bone)', .10), ('lower-leg', r'^(Tibia|Fibula)\.', .10),
              ('head', r'^(Occipital bone|Sphenoid bone|Temporal bone|Parietal bone|Frontal bone|Maxilla|Zygomatic bone|Nasal bone|Mandible)', .05), ('thorax', r'(^|\s)[Rr]ib[ .(]|^(Sternum|Manubrium|Body of sternum)', .06),
              ('wrist-hand', r'(etacarpal|halanx|caphoid|unate|riquetr|isiform|rapezi|apitate|amate) ?.*bone|^(Scaphoid|Lunate|Triquetrum|Capitate|Hamate)|halanx', .06), ('ankle', r'(etatarsal|halanx|Calcaneus|Talus|Navicular|Cuboid|uneiform)', .06)])
many('arm', [('brachial-plexus', r'^(Roots of brachial|Posterior cord|Axillary nerve|Radial nerve|Musculocutaneous|Suprascapular nerve|Lateral pectoral|Long thoracic)', .30), ('upper-arm', r'^(Median|Ulnar|Radial|Musculocutaneous|Axillary) nerve', .30),
             ('forearm', r'^(Deep branch of radial|Superficial branch of radial)', .3)])
many('leg', [('lumbar-spine', r'^(Femoral|Obturator|Sciatic) nerve|^Lateral femoral cut', .30), ('thigh', r'^(Sciatic|Tibial|Common fibular|Femoral|Obturator|Saphenous) nerve|branch of obturator', .30), ('lower-leg', r'^(Tibial|Deep fibular|Superficial fibular) nerve', .30)])
os.makedirs(os.path.join(HERE, 'plexus_tex'), exist_ok=True)
np.savez_compressed(os.path.join(HERE, 'plexus_tex', 'parts.npz'), **OUT)
for k, a in OUT.items():
    print(k, a.shape, a.min(0).round(3) if k.endswith('_v') else '', a.max(0).round(3) if k.endswith('_v') else '')
