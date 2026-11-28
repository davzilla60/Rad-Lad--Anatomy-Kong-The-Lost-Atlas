"""Import check for Jasper's rigged Tripo model: stats + posed stills.

  blender --background --python anim/jasper_test.py

Writes anim/jasper_test/sheet.png: T-pose front, then a relaxed / gesturing pose
from the front, side and back, so the skin weights (cape over the arms, satchel,
coat tails) can be checked before he goes into a scene.
"""
import glob
import math
import os

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, 'jasper_test')
os.makedirs(OUT, exist_ok=True)
HEIGHT = 1.62                       # an elderly man, a head shorter than Doc (1.86)
P = 'mixamorig:'

bpy.ops.wm.read_factory_settings(use_empty=True)
fbx = glob.glob(os.path.join(ROOT, 'tripo', 'jasper', 'rigged', '*.fbx'))[0]
bpy.ops.import_scene.fbx(filepath=fbx, use_anim=False, ignore_leaf_bones=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
mesh = next(o for o in bpy.data.objects if o.type == 'MESH')
bb = [mesh.matrix_world @ Vector(c) for c in mesh.bound_box]
h0 = max(v.z for v in bb) - min(v.z for v in bb)
arm.scale = [s * HEIGHT / h0 for s in arm.scale]
bpy.context.view_layer.update()
bb = [mesh.matrix_world @ Vector(c) for c in mesh.bound_box]
arm.location.z -= min(v.z for v in bb)
groups = {g.name for g in mesh.vertex_groups}
weighted = sum(1 for v in mesh.data.vertices if v.groups)
print('JASPER bones', len(arm.data.bones), 'fingers', sum('Hand' in b.name and b.name[-1].isdigit() for b in arm.data.bones),
      'verts', len(mesh.data.vertices), 'weighted', weighted, 'groups', len(groups),
      'imported height', round(h0, 3), 'materials', [m.name for m in mesh.data.materials])

for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'


def aim(name, target):
    """Turn a bone so it points along target (armature space)."""
    pb = arm.pose.bones[P + name]
    bpy.context.view_layer.update()
    head = pb.head.copy()
    q = (pb.tail - pb.head).normalized().rotation_difference(Vector(target).normalized())
    pb.matrix = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ pb.matrix
    bpy.context.view_layer.update()


def rest():
    for pb in arm.pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    bpy.context.view_layer.update()


def gesture():
    """Left arm relaxed at his side, right arm out in a welcoming 'let me help' gesture."""
    rest()
    s = 1 if arm.pose.bones[P + 'LeftArm'].head.x > 0 else -1   # which side is +x
    aim('LeftArm', (s * .28, .05, -1))
    aim('LeftForeArm', (s * .2, -.25, -1))
    aim('RightArm', (-s * .75, -.45, -.45))
    aim('RightForeArm', (-s * .55, -.8, .05))
    aim('Spine2', (0, -.08, 1))
    aim('Head', (0, -.15, 1))


# a plain studio: grey floor, key / fill / rim
bpy.ops.mesh.primitive_plane_add(size=20)
floor = bpy.context.object
fm = bpy.data.materials.new('floor'); fm.use_nodes = True
fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.18, .17, .19, 1)
floor.data.materials.append(fm)
world = bpy.data.worlds.new('w'); world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (.08, .075, .09, 1)
bpy.context.scene.world = world
for name, loc, power, size in [('key', (2.2, -3, 3.2), 900, 1.5), ('fill', (-3, -2, 1.8), 300, 3), ('rim', (0, 3, 3), 600, 1)]:
    L = bpy.data.lights.new(name, 'AREA'); L.energy = power; L.size = size
    o = bpy.data.objects.new(name, L); bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()

cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
bpy.context.collection.objects.link(cam)
cam.data.lens = 50
sc = bpy.context.scene
sc.camera = cam
sc.render.engine = 'BLENDER_EEVEE_NEXT' if 'BLENDER_EEVEE_NEXT' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 520, 720
sc.view_settings.view_transform = 'AgX'

# which way does he face? the mesh front is where the face is: -y in Blender for Tripo
shots = [('tpose_front', rest, -90), ('gesture_front', gesture, -90), ('gesture_side', gesture, 0), ('gesture_back', gesture, 90)]
paths = []
for name, setup, az in shots:
    setup()
    a = math.radians(az)
    d = 4.6
    cam.location = (d * math.cos(a), d * math.sin(a), 1.0)
    cam.rotation_euler = (Vector((0, 0, .85)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    if name == 'tpose_front':
        cam.location *= 1.25
    p = os.path.join(OUT, name + '.png')
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    paths.append(p)

# contact sheet
imgs = [bpy.data.images.load(p) for p in paths]
W, H = imgs[0].size
sheet = bpy.data.images.new('sheet', W * len(imgs), H)
import numpy as np  # noqa: E402
buf = np.zeros((H, W * len(imgs), 4), np.float32)
for i, im in enumerate(imgs):
    buf[:, i * W:(i + 1) * W] = np.array(im.pixels[:], np.float32).reshape(H, W, 4)
sheet.pixels[:] = buf.ravel()
sheet.filepath_raw = os.path.join(OUT, 'sheet.png'); sheet.file_format = 'PNG'; sheet.save()
print('JASPER sheet', sheet.filepath_raw)
