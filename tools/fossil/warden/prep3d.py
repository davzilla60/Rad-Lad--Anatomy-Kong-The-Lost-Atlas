"""Thins the Tripo Wild Warden for posing, stands him on the floor facing -Y, and draws him against a grid to place his joints by.
  blender -b --python tools/fossil/warden/prep3d.py -- <folder for the check pictures>"""
import os, sys, glob
import bpy
import numpy as np
from mathutils import Vector
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
D = os.path.join(ROOT, 'cinematic', 'tripo', 'wild_warden'); OUT = sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=[f for f in glob.glob(os.path.join(D, '*.glb')) if '120k' not in f][0])
obs = [o for o in bpy.data.objects if o.type == 'MESH']
for o in obs: o.select_set(True)
bpy.context.view_layer.objects.active = ob = obs[0]
if len(obs) > 1: bpy.ops.object.join()
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
print('FACES', len(ob.data.polygons))
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.object.mode_set(mode='OBJECT')
m = ob.modifiers.new('D', 'DECIMATE'); m.ratio = min(1, 120000 / len(ob.data.polygons)); bpy.ops.object.modifier_apply(modifier='D')
co = np.array([v.co[:] for v in ob.data.vertices]); lo, hi = co.min(0), co.max(0); s = 1 / (hi[2] - lo[2])
for v in ob.data.vertices: v.co = ((v.co.x - (lo[0] + hi[0]) / 2) * s, v.co.y * s, (v.co.z - lo[2]) * s)
co = np.array([v.co[:] for v in ob.data.vertices]); print('SIZE', len(ob.data.polygons), co.min(0).round(3), co.max(0).round(3))
print('MAT', [(n.type, getattr(getattr(n, 'image', None), 'name', '')) for n in ob.data.materials[0].node_tree.nodes])
bpy.ops.export_scene.gltf(filepath=os.path.join(D, 'wild_warden_120k.glb'), export_format='GLB', export_image_format='JPEG', export_jpeg_quality=92)
sc = bpy.context.scene; w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.7, .7, .75, 1)
l = bpy.data.objects.new('L', bpy.data.lights.new('L', 'SUN')); l.data.energy = 3; l.rotation_euler = (.6, .3, 0); sc.collection.objects.link(l)
c = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.ortho_scale = 1.4
sc.render.resolution_x = sc.render.resolution_y = 1000; sc.view_settings.view_transform = 'Standard'
yc = float((co[:, 1].min() + co[:, 1].max()) / 2); print('YC', yc)
for n, d in (('front', (0, -1, 0)), ('right', (-1, 0, 0)), ('left', (1, 0, 0)), ('back', (0, 1, 0))):
    d = Vector(d); c.location = Vector((0, yc, .5)) + d * 4; c.rotation_euler = (-d).to_track_quat('-Z', 'Z' if 0 else 'Y').to_euler()
    sc.render.filepath = os.path.join(OUT, f'w_{n}.png'); bpy.ops.render.render(write_still=True)
