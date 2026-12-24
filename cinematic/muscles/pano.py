"""Backdrop and muscle sprites for the World 2 tutorial level, from the film's own set (sets/muscle.py).
  blender -b --python pano.py -- pano|belly [--test]      -> muscles/render/"""
import os, sys, math
import bpy
from mathutils import Vector
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'sets'), os.path.join(H, '..', 'lib')]
import akcore as ak, muscle as M
V = M.V; what = sys.argv[sys.argv.index('--') + 1]; test = '--test' in sys.argv
ak.reset(); out = os.path.join(H, 'render'); os.makedirs(out, exist_ok=True)
if what == 'pano':
    W, HH = (1152, 336) if test else (2592, 756)
    ak.setup_render(W, HH, samples=16 if test else 48); sc = bpy.context.scene
    sc.view_settings.view_transform, sc.view_settings.look = 'AgX', 'AgX - Medium High Contrast'
    S = M.build(ak.collection('Muscle'), V(0, 0, 0)); M.animate(S, 1.5); M.bridge(S, 0)
    cam = ak.camera('Cam', (0, 0, 0), (0, 0, 0), lens=24); cam.data.clip_end = 5000; sc.camera = cam
    for nm, p, q, l in (('panoA', (1.0, 4.5, 5.0), (-3, 120, 12), 17), ('panoB', (8, -7, 3.2), (6, 120, 14), 15)):
        cam.location = p; ak.look_at(cam, V(*q)); cam.data.lens = l
        sc.render.filepath = os.path.join(out, nm + '.png'); bpy.ops.render.render(write_still=True)
else:
    ak.setup_render(1200, 300, samples=32); sc = bpy.context.scene
    sc.view_settings.view_transform, sc.view_settings.look = 'AgX', 'AgX - Medium High Contrast'
    sc.render.film_transparent = True; sc.render.image_settings.color_mode = 'RGBA'
    M.sky(); s = ak.sun('S', (0, 0, 0), energy=3.6, color='#ffe9cc', angle=3); s.rotation_euler = V(.35, .75, -.75).to_track_quat('-Z', 'Y').to_euler()
    mat = M.mat_muscle('B', 30, .8, 7.0, (3000, 5000, .0))
    b = M.belly('B', ak.collection('B'), V(0, 0, 0), [(-5, 0, 0), (-2.5, 0, 0), (0, 0, 0), (2.5, 0, 0), (5, 0, 0)], .62, mat, tend=.2)
    cam = ak.camera('Cam', (0, -20, 1.2), (0, 0, 0), lens=50); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 10.2; ak.look_at(cam, V(0, 0, 0)); sc.camera = cam
    b.data.shape_keys.key_blocks['Contract'].slider_max = 1.3
    for i in range(6):
        b.data.shape_keys.key_blocks['Contract'].value = 1.15 * i / 5
        sc.render.filepath = os.path.join(out, f'belly{i}.png'); bpy.ops.render.render(write_still=True)
