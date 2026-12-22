"""Thins the Tripo Marrow Master (1.9M triangles) for animation and draws it with a grid, to place its joints by.
  blender -b --python lib/marrow_prep.py"""
import os, sys, math
import bpy
import numpy as np
from mathutils import Vector
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tripo', 'marrow_master')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(D, 'marrow_master_tripo_h31.glb'))
obs = [o for o in bpy.data.objects if o.type == 'MESH']
print('OBJ', [(o.name, len(o.data.polygons), tuple(round(v, 3) for v in o.dimensions), [m.name for m in o.data.materials]) for o in obs])
ob = obs[0]
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
m = ob.modifiers.new('D', 'DECIMATE')
m.ratio = 140000 / len(ob.data.polygons)
bpy.ops.object.modifier_apply(modifier='D')
co = np.array([v.co[:] for v in ob.data.vertices])
print('SIZE', len(ob.data.polygons), co.min(0).round(3), co.max(0).round(3))
print('MAT', [(n.type, getattr(getattr(n, 'image', None), 'name', '')) for n in ob.data.materials[0].node_tree.nodes])
bpy.ops.export_scene.gltf(filepath=os.path.join(D, 'rigged', 'marrow_master_140k.glb'), export_format='GLB', export_image_format='JPEG', export_jpeg_quality=92)
sc = bpy.context.scene
w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .5, .55, 1)
l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'SUN')); l.data.energy = 3; l.rotation_euler = (.6, .3, 0); sc.collection.objects.link(l)
c = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(c); sc.camera = c
c.data.type = 'ORTHO'; c.data.ortho_scale = 1.1
sc.render.resolution_x, sc.render.resolution_y = 1400, 1400
mid = Vector((co.min(0) + co.max(0)) / 2)
print('MID', mid)
for n, d in (('ny', (0, -1, 0)), ('px', (1, 0, 0)), ('py', (0, 1, 0))):
    d = Vector(d)
    c.location = mid + d * 3
    c.rotation_euler = (-d).to_track_quat('-Z', 'Z').to_euler()
    sc.render.filepath = os.path.join(D, f'view_{n}.png')
    bpy.ops.render.render(write_still=True)
