"""Jasper's in-game art, rendered from his 3D model: the side-on sprites for the
tutorial level and the head-and-shoulders portrait for the dialogue bubble.

  blender --background --python anim/jasper_sprites.py -- --who f

Writes anim/jasper_sprites/raw/*.png (transparent, full size); tools/jasper_sprites_post.py
trims them, scales them to the hero sprites' size, inks the outline and saves
assets/sprites/jas_*.png for the build.
  walk0..5  one walk cycle (the scene's own walk, cane and all), facing right
  idle0..1  standing, a breath apart
  port0..3  portrait: mouth closed, half, open, and a blink
"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jasper3d as J  # noqa: E402

F, C, V = J.F, J.C, J.V
OUT = os.path.join(J.HERE, 'jasper_sprites', 'raw')
os.makedirs(OUT, exist_ok=True)


def keep(S):
    """Everything but Jasper, his props and the lights is hidden."""
    mine = {S.jas['arm'], S.cane, S.mug} | set(S.jas['arm'].children_recursive) | set(S.rig_j.values())
    mine |= set(S.cane.children_recursive) | set(S.mug.children_recursive)
    mine.add(S.sprite_sun)
    for o in bpy.context.scene.objects:
        if o.type == 'CAMERA':
            continue
        o.hide_render = o not in mine


def pose(S, t, at=None):
    """Jasper as he is at scene time t, moved to `at` (his world spot stays the scene's otherwise)."""
    J.apply(S, t)
    a = S.jas['arm']
    if at is not None:
        a.location.x, a.location.y = at.x, at.y
    bpy.context.view_layer.update()
    J.place_cane(S)
    J.place_mug(S)
    bpy.context.view_layer.update()
    keep(S)
    return a


def side_cam(S, a, scale):
    """Orthographic, from his left, so he faces screen right."""
    yaw = a.rotation_euler.z
    f = Vector((math.sin(yaw), -math.cos(yaw), 0))     # the way he faces
    d = Vector((-f.y, f.x, 0))                         # the camera looks along d: screen right = d x up = f
    base = Vector((a.location.x, a.location.y, 0))
    cam = S.cam
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = scale
    cam.location = base - d * 6 + V(0, 0, .86)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    F.aim_rig(S.rig_j, S.jas['rig'].world('head'), cam.location.copy() + f * 2.5, 22.0)
    sun_from(S, -d + f * .5 + V(0, 0, 1.1))


def sun_from(S, v):
    S.sprite_sun.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


def walk_period(S):
    """One stride cycle of his walk clip, from the left foot's swing (s)."""
    ts = [8.0 + i / 48 for i in range(150)]
    xs = []
    for t in ts:
        pose(S, t)
        a = S.jas['arm']
        foot = a.matrix_world @ a.pose.bones['mixamorig:LeftFoot'].head
        hip = a.matrix_world @ a.pose.bones['mixamorig:Hips'].head
        yaw = a.rotation_euler.z
        xs.append((foot - hip).dot(Vector((math.sin(yaw), -math.cos(yaw), 0))))
    m = sum(xs) / len(xs)
    xs = [x - m for x in xs]
    best, per = -1e9, 1.0
    for lag in range(24, 110):                         # 0.5 .. 2.3 s
        c = sum(xs[i] * xs[i + lag] for i in range(len(xs) - lag)) / (len(xs) - lag)
        if c > best:
            best, per = c, lag / 48
    print('WALK period', round(per, 3), flush=True)
    return per


def shot(path):
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('SPRITE', os.path.basename(path), flush=True)


def main():
    S = J.build()
    sc = bpy.context.scene
    sc.render.film_transparent = True
    sc.render.use_compositing = False
    sc.render.image_settings.color_mode = 'RGBA'
    # a plain, bright daylight studio (the vault's haze and dark world would fill the alpha and sink him)
    w = bpy.data.worlds.new('sprite_world'); w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (.55, .58, .62, 1)
    w.node_tree.nodes['Background'].inputs['Strength'].default_value = .6
    sc.world = w
    sun = bpy.data.objects.new('sprite_sun', bpy.data.lights.new('sprite_sun', 'SUN'))
    sun.data.energy = 3.2
    sun.data.color = (1, .95, .85)
    bpy.context.collection.objects.link(sun)
    S.sprite_sun = sun
    spot = J.J_SPOT
    # side sprites at 4x the game's scale (the hero is 81 px tall at 1.7 m: ~190 px/m here)
    sc.render.resolution_x, sc.render.resolution_y = 480, 480
    sc.render.resolution_percentage = 100
    per = walk_period(S)
    t0 = 9.0
    for i in range(6):
        a = pose(S, t0 + per * i / 6, spot)
        side_cam(S, a, 2.5)
        shot(os.path.join(OUT, f'walk{i}.png'))
    her = next(l for l in J.LINES if l[2] == 'hero' and l[0] > 20)   # he listens, standing
    for i in range(2):
        a = pose(S, her[0] + .4 + i * 1.3, spot)
        side_cam(S, a, 2.5)
        shot(os.path.join(OUT, f'idle{i}.png'))
    # the portrait: head and shoulders, three-quarter, warm
    a = pose(S, her[0] + .4, spot)
    yaw = a.rotation_euler.z
    f = Vector((math.sin(yaw), -math.cos(yaw), 0))
    side = Vector((f.y, -f.x, 0))
    head = S.jas['rig'].world('head')
    cam = S.cam
    cam.data.type = 'PERSP'
    cam.data.lens = 85
    cam.location = head + f * 1.25 + side * .55 + V(0, 0, .02)
    cam.rotation_euler = (head + V(0, 0, -.05) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    F.aim_rig(S.rig_j, head, cam.location.copy(), 22.0)
    sun_from(S, (cam.location - head).normalized() + side * .6 + V(0, 0, .8))
    S.sprite_sun.data.energy = 2.4
    sc.render.resolution_x, sc.render.resolution_y = 480, 480
    fc = S.jas['face3d']
    mood = J.faces.MOODS['amused']
    for i, (o, bl) in enumerate([(0, 0), (.45, 0), (.9, 0), (0, 1)]):
        fc.set(open_=o, wide=.55, jaw=o * .9, blink=bl, mood=mood)
        bpy.context.view_layer.update()
        shot(os.path.join(OUT, f'port{i}.png'))


main()
