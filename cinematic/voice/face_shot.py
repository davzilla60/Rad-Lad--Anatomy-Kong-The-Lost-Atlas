"""Front orthographic shot of a rig's head, for picking face landmarks (landmarks.py).

  blender --background --python face_shot.py -- jasper [cx cz size]

Writes face_<who>.png (1000 px). With no frame given it centres on the head bone;
the frame used is printed so it can go into landmarks.PICKS.
"""
import glob
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', 'tripo')
a = sys.argv[sys.argv.index('--') + 1:]
who = a[0]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=glob.glob(os.path.join(ROOT, who, 'rigged', '*.fbx'))[0])
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
if len(a) >= 4:
    cx, cz, size = (float(x) for x in a[1:4])
else:
    hb = arm.data.bones['mixamorig:Head']
    h = arm.matrix_world @ hb.head_local
    t = arm.matrix_world @ hb.tail_local
    cx, cz, size = h.x, (h.z + t.z) / 2 + (t.z - h.z) * .15, (t - h).length * 1.6
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
bpy.context.collection.objects.link(cam)
cam.data.type = 'ORTHO'
cam.data.ortho_scale = size
cam.location = (cx, -3, cz)
cam.rotation_euler = (1.5707963, 0, 0)
sc = bpy.context.scene
sc.camera = cam
w = bpy.data.worlds.new('w')
w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Strength'].default_value = 1.6
sc.world = w
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = sc.render.resolution_y = 1000
sc.view_settings.view_transform = 'Standard'
sc.render.filepath = os.path.join(HERE, f'face_{who}.png')
bpy.ops.render.render(write_still=True)
print('FRAME', round(cx, 4), round(cz, 4), round(size, 4))
