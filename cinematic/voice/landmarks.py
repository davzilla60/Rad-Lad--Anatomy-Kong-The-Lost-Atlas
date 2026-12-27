"""Face landmarks for each rig, picked on front orthographic shots of the heads
(1000 px, framed as face_shot.py frames them) and dropped onto the skin by ray.

  blender --background --python landmarks.py      writes lib/faces.json (armature space, rest pose)
"""
import bpy, glob, json, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', 'tripo')
# frame (cx, cz, size) and picks in image pixels: mouth centre + half width, eyes (x, y, half w, half h), brows
PICKS = {
    'dr_dissection': dict(frame=(0.0, .903, .1716), mouth=(500, 706, 70), eyes=[(368, 486, 46, 17), (612, 486, 46, 17)],
                          brows=[(385, 418), (615, 412)]),
    'radiographer_f': dict(frame=(-.0182, .8775, .2374), mouth=(568, 782, 80), eyes=[(465, 622, 55, 34), (688, 616, 55, 34)],
                           brows=[(470, 550), (680, 544)]),
    'radiographer_m': dict(frame=(-.001, .9036, .1717), mouth=(505, 713, 95), eyes=[(385, 520, 55, 22), (618, 520, 55, 22)],
                           brows=[(390, 440), (628, 442)]),
    # mouth under the moustache; eyes behind the round glasses (face_shot.py -- jasper -0.0057 0.775 0.20)
    'jasper': dict(frame=(-.0057, .775, .20), mouth=(530, 628, 85), eyes=[(383, 357, 55, 25), (655, 360, 55, 25)],
                   brows=[(385, 205), (650, 205)]),
    # Katrina (tripo/heroine), framed tight on the face (face_shot.py -- heroine)
    'heroine': dict(frame=(.0019, .8795, .103), mouth=(490, 783, 175), eyes=[(282, 388, 90, 38), (706, 386, 95, 38)],
                    brows=[(330, 262), (690, 258)]),
    # Major Tomlin (face_shot.py -- major_tomlin 0 .905 .16): the mouth sits just under the moustache
    'major_tomlin': dict(frame=(0.0, .905, .16), mouth=(497, 764, 98), eyes=[(375, 522, 54, 25), (621, 522, 54, 25)],
                         brows=[(382, 462), (622, 460)]),
}
out = {}
for who, P in PICKS.items():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=glob.glob(os.path.join(ROOT, who, 'rigged', '*.fbx'))[0])
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
    M = arm.matrix_world.inverted() @ mesh.matrix_world
    vs = [M @ v.co for v in mesh.data.vertices]
    bvh = BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in mesh.data.polygons])
    Mw = arm.matrix_world.inverted()
    cx, cz, size = P['frame']

    def px(x, y):
        return cx + (x / 1000 - .5) * size, cz + (.5 - y / 1000) * size

    def hit(x, y):
        wx, wz = px(x, y)
        o = Mw @ Vector((wx, -3, wz))
        d = (Mw.to_3x3() @ Vector((0, 1, 0))).normalized()
        loc, nor, _, _ = bvh.ray_cast(o, d, 10)
        return loc, nor

    unit = size / 1000 * Mw.to_scale().x
    mx, my, mhw = P['mouth']
    m, mn = hit(mx, my)
    rec = dict(mouth=list(m), mouth_n=list(mn), mouth_hw=mhw * unit,
               corners=[list(hit(mx - mhw, my)[0]), list(hit(mx + mhw, my)[0])],
               chin=list(hit(mx, my + mhw * 1.3)[0]),
               eyes=[dict(c=list(hit(x, y)[0]), hw=hw * unit, hh=hh * unit) for x, y, hw, hh in P['eyes']],
               brows=[list(hit(x, y)[0]) for x, y in P['brows']])
    hb = arm.data.bones['mixamorig:Head']
    rec['head'] = list(hb.head_local)
    out[who] = rec
    print('FACE', who, [round(v, 4) for v in m], round(rec['mouth_hw'], 4), [round(v, 3) for v in mn])
with open(os.path.join(HERE, '..', 'lib', 'faces.json'), 'w', encoding='utf-8') as f:
    json.dump(out, f, indent=1)
