"""Look test: the rigged Tripo characters in the vault set, rendered two ways.

  blender --background --python anim/look_test.py

Writes anim/look_test/<shot>_pixel.png (through lib/pixel.py) and
<shot>_smooth.png (Eevee with shadows and anti-aliasing) for each shot.
"""
import glob
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path[:0] = [os.path.join(ROOT, 'lib'), os.path.join(ROOT, 'characters'), os.path.join(ROOT, 'sets')]

import bpy                       # noqa: E402
from mathutils import Vector, Matrix  # noqa: E402
import akcore as ak              # noqa: E402
import pixel                     # noqa: E402
import vault                     # noqa: E402
import smooth_look               # noqa: E402

OUT = os.path.join(HERE, 'look_test')
os.makedirs(OUT, exist_ok=True)
W, H = 640, 360
HEIGHT = {'dr_dissection': 1.86, 'heroine': 1.68}


def yaw_to(src, dst):
    d = Vector(dst) - Vector(src)
    return math.atan2(d.x, -d.y)


def aim(arm, name, target):
    """Point a bone along a direction in armature space (the rest pose is a T)."""
    pb = next(b for b in arm.pose.bones if b.name.split(':')[-1] == name)
    bpy.context.view_layer.update()
    head = pb.head.copy()
    q = (pb.tail - pb.head).normalized().rotation_difference(Vector(target).normalized())
    pb.matrix = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ pb.matrix
    bpy.context.view_layer.update()


def load(who):
    fbx = glob.glob(os.path.join(ROOT, 'tripo', who, 'rigged', '*.fbx'))[0]
    before = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=fbx, use_anim=False, ignore_leaf_bones=False)
    new = set(bpy.data.objects) - before
    arm = next(o for o in new if o.type == 'ARMATURE')
    me = next(o for o in new if o.type == 'MESH')
    bb = [me.matrix_world @ Vector(c) for c in me.bound_box]
    h = max(v.z for v in bb) - min(v.z for v in bb)
    arm.scale = arm.scale * (HEIGHT[who] / h)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='POSE')
    aim(arm, 'LeftArm', (0.32, 0.04, -0.95))
    aim(arm, 'RightArm', (-0.32, 0.04, -0.95))
    aim(arm, 'LeftForeArm', (0.18, -0.3, -0.93))
    aim(arm, 'RightForeArm', (-0.18, -0.3, -0.93))
    bpy.ops.object.mode_set(mode='OBJECT')
    return arm


def head_pos(arm):
    pb = next(b for b in arm.pose.bones if b.name.split(':')[-1] == 'Head')
    return arm.matrix_world @ pb.head


def smooth(sc, path):
    r = sc.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = W * 2, H * 2, 100
    r.film_transparent = False
    r.filter_size = 1.5
    sc.eevee.taa_render_samples = 48
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGB'
    r.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    ak.reset()
    sc = ak.setup_render(W * 2, H * 2, samples=48)
    S = vault.build(ak.collection('Vault Set'))
    doc, hero = load('dr_dissection'), load('heroine')
    doc_at, hero_at = Vector((-0.85, 38.55, 0)), Vector((2.0, 36.5, 0))
    doc.location, hero.location = doc_at, hero_at
    doc.rotation_euler.z = yaw_to(doc_at, hero_at)
    hero.rotation_euler.z = yaw_to(hero_at, doc_at)
    bpy.context.view_layer.update()
    dh, hh = head_pos(doc), head_pos(hero)
    mid = (doc_at + hero_at) / 2
    shots = {
        'two_shot': (mid + Vector((-3.1, -3.1, 1.6)), mid + Vector((0, 0, 1.05)), 30),
        'wide': (Vector((5.6, 34.0, 3.4)), Vector((-0.4, 39.8, 1.2)), 22),
        'doc_close': (doc_at + Vector((1.25, -1.15, 1.72)), dh + Vector((0, 0, 0.02)), 55),
        'hero_close': (hero_at + Vector((-1.2, 1.05, 1.55)), hh + Vector((0, 0, 0.02)), 55),
    }
    smooth_look.apply(S)
    smooth_look.character_light('Doc', doc_at, doc.rotation_euler.z)
    smooth_look.character_light('Hero', hero_at, hero.rotation_euler.z)
    cam = ak.camera('LookCam', (0, 30, 2), (0, 40, 2), lens=30)
    cam.data.clip_end = 120
    sc.camera = cam
    vault.aim_sprites(cam)
    for name, (loc, tgt, lens) in shots.items():
        cam.location = loc
        ak.look_at(cam, tgt)
        cam.data.lens = lens
        smooth(sc, os.path.join(OUT, f'{name}_dev.png'))
        print('SHOT', name, flush=True)


main()
