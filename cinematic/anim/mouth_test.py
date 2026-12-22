"""Close-ups of the radiographer's mouth at several openings: blender -b --python anim/mouth_test.py -- <out dir> [--new]"""
import os, sys
H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(H, '..', 'lib')); sys.path.insert(0, H)
import bpy
from mathutils import Vector
import tripo_rig, faces
out = sys.argv[sys.argv.index('--') + 1]
WHO = 'heroine' if '--kat' in sys.argv else 'radiographer_f'
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
rig = tripo_rig.Rig(WHO, 1.0)
fc = faces.Face(rig, WHO, 'hero')
if '--new' in sys.argv:
    import talk_mouth
    fc = talk_mouth.upgrade(fc, rig, WHO)
sc = bpy.context.scene
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.9, .9, .9, 1)
c = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(c); sc.camera = c
c.data.type = 'ORTHO'; c.data.ortho_scale = .16
sc.render.resolution_x = sc.render.resolution_y = 420
rig.arm.location = (0, 0, 0); bpy.context.view_layer.update()
m = rig.arm.matrix_world @ Vector((0, -.09, .868 if WHO == 'heroine' else .825))
c.data.ortho_scale = .16 * rig.arm.matrix_world.to_scale().x
c.data.clip_start = .001
for n, (o, wd, ox) in enumerate(((0, .55, 0), (.3, .7, 0), (.6, .9, 0), (1, .75, 0), (.55, .3, 0), (1, .75, 1))):
    fc.set(open_=o, wide=wd, jaw=o * .9)
    c.location = m + Vector((ox * 1.2, -1.5, 0)); c.rotation_euler = (m - c.location).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(out, f'mt{n}.png'); bpy.ops.render.render(write_still=True)
