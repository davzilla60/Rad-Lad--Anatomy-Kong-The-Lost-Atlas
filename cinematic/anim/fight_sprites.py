"""The 1-10 boss fight's in-game art, rendered from the film's own set and models.

  blender -b --python anim/fight_sprites.py -- --who f --part kat|mm|bg [--only name,name]

Writes anim/fight_sprites/raw/*.png; tools/fight_sprites_post.py makes assets/sprites/bk_*.png (Katrina),
bm_*.png (Marrow Master) and assets/boss/*.jpg (the two backdrops) from them.
  kat  side view, facing right: idle, run cycle, throw, jump, tuck (spun by the game), hurt, kneel
  mm   front view: float loop, wind-ups, an arm gone (its fist is a sprite of its own, in front), hurt, weak, roar
  bg   the skull chamber, empty: before and after the Heart is used
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv += ['--act', '2']
import boss_act2 as A2                              # noqa: E402
import bpy                                          # noqa: E402
import numpy as np                                  # noqa: E402
from mathutils import Vector                        # noqa: E402

BD, F, J, C, VV, B, O, V = A2.BD, A2.F, A2.J, A2.C, A2.VV, A2.B, A2.O, A2.V
OUT = os.path.join(HERE, 'fight_sprites', 'raw')
os.makedirs(OUT, exist_ok=True)
PART = C.val('--part')
ONLY = (C.val('--only') or '').split(',') if C.val('--only') else None
sc = None                                           # the scene, once it is built


def shot(name):
    sc.render.filepath = os.path.join(OUT, name + '.png')
    bpy.ops.render.render(write_still=True)
    print('SPRITE', name, flush=True)


def want(n):
    return not ONLY or n in ONLY


def studio(keep, sun_e=3.0, world=.6):
    """Only `keep` and a sun, on nothing."""
    sc.render.film_transparent = True
    sc.render.use_compositing = False
    sc.render.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('sprite_world')
    w.use_nodes = True
    bg = w.node_tree.nodes['Background']
    bg.inputs['Color'].default_value, bg.inputs['Strength'].default_value = (.55, .58, .62, 1), world
    sc.world = w
    sun = bpy.data.objects.new('sprite_sun', bpy.data.lights.new('sprite_sun', 'SUN'))
    sun.data.energy, sun.data.color = sun_e, (1, .95, .85)
    sc.collection.objects.link(sun)
    return sun


def only_render(keep):
    for o in sc.objects:
        if o.type != 'CAMERA':
            o.hide_render = o not in keep


def ortho(S, at, d, scale):
    S.cam.data.type, S.cam.data.ortho_scale = 'ORTHO', scale
    S.cam.data.clip_start, S.cam.data.clip_end = .05, 400
    S.cam.location = at - d * 30
    S.cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


# ------------------------------------------------------------------ Katrina
A2.GEST.update({
    'fists': {'R': (lambda b: VV._bf(b, .20, .10, .10), lambda b: b['sR'] + b['R'] * .30 - b['U'] * .6),
              'L': (lambda b: VV._bf(b, .29, -.07, .06), lambda b: b['sL'] - b['R'] * .30 - b['U'] * .6)},
    'windup': {'R': (lambda b: b['sR'] - b['F'] * .20 + b['U'] * .22 + b['R'] * .10, lambda b: b['sR'] - b['F'] * .5 + b['R'] * .4),
               'L': (lambda b: b['sL'] + b['F'] * .36 - b['U'] * .02, lambda b: b['sL'] - b['R'] * .3 - b['U'] * .5)},
    'let_go': {'R': (lambda b: b['sR'] + b['F'] * .42 - b['U'] * .02, lambda b: b['sR'] + b['R'] * .4 - b['U'] * .3),
               'L': (lambda b: b['sL'] - b['F'] * .18 - b['U'] * .22, lambda b: b['sL'] - b['F'] * .5 - b['R'] * .3)},
    'wide': {'R': (lambda b: b['sR'] + b['F'] * .26 + b['U'] * .24 + b['R'] * .1, lambda b: b['sR'] + b['R'] * .5),
             'L': (lambda b: b['sL'] - b['F'] * .20 + b['U'] * .16 - b['R'] * .1, lambda b: b['sL'] - b['R'] * .5)},
    'hug': {'R': (lambda b: b['H'] + b['F'] * .36 + b['U'] * .06 + b['R'] * .04, lambda b: b['sR'] + b['R'] * .4 - b['U'] * .3),
            'L': (lambda b: b['H'] + b['F'] * .36 + b['U'] * .06 - b['R'] * .04, lambda b: b['sL'] - b['R'] * .4 - b['U'] * .3)},
})
legs = lambda n: any(n.endswith(x) for x in ('UpLeg', 'Leg', 'Foot', 'ToeBase'))
RUN, WALK, IDLE = 'Running', 'Walking', 'Breathing Idle'
# name: (code pose, clip layers [(clip, time as a share of it, weight)], arms, lean, head pitch, mood)
KAT = {
    'idle0': ({}, [(IDLE, .1, 1), (WALK, .02, 'legs')], {'fists': 1}, 3, 0, 'wry'),
    'idle1': ({}, [(IDLE, .35, 1), (WALK, .02, 'legs')], {'fists': 1}, 8, 2, 'wry'),
    **{f'run{i}': ({}, [(RUN, i / 8, 1)], {}, 0, 0, 'determined') for i in range(8)},
    'throw0': ({}, [(IDLE, .1, 1), (WALK, .02, 'legs')], {'windup': 1}, -12, 0, 'angry'),
    'throw1': ({}, [(IDLE, .1, 1), (WALK, .02, 'legs')], {'let_go': 1}, 20, -6, 'angry'),
    'jump': ({'thigh.L': (62, 0, 0), 'shin.L': (-85, 0, 0), 'thigh.R': (-8, 0, 0), 'shin.R': (-45, 0, 0)}, [(IDLE, .1, 'top')], {'wide': 1}, 4, 0, 'determined'),
    'tuck': ({'thigh.L': (118, 0, 0), 'shin.L': (-128, 0, 0), 'thigh.R': (112, 0, 0), 'shin.R': (-128, 0, 0)}, [(IDLE, .1, 'top')], {'hug': 1}, 48, 30, 'determined'),
    'hurt': ({}, [(IDLE, .1, 1), (WALK, .52, 'legs')], {'wide': .8}, -20, -16, 'shocked'),
    'kneel': ({'thigh.L': (84, 0, 0), 'shin.L': (-86, 0, 0), 'thigh.R': (-4, 0, 0), 'shin.R': (-92, 0, 0)}, [(IDLE, .1, 'top')], {'onknee': 1}, 15, 14, 'sad'),
}


def chibi(ch):
    """The game's proportions: a big head, big hands and boots on short legs."""
    pbs = ch['arm'].pose.bones
    k = lambda n, v: setattr(pbs[VV.P_ + n], 'scale', v)
    k('Head', (1.85,) * 3)
    for s in ('Left', 'Right'):
        k(s + 'Hand', (1.3,) * 3)
    bpy.context.view_layer.update()


def part_kat(S):
    sun = studio(None, 3.0)
    ch = S.kat
    keep = {ch['arm'], sun} | set(ch['arm'].children_recursive) | set(S.rig_k.values())
    LAY = []
    F.mixamo_layers = lambda c, v, t: LAY
    F.GRIP_TIMES.update({('kat', 'R'): [(-999, 999, 'fist')], ('kat', 'L'): [(-999, 999, 'fist')]})
    F.SMOOTH = False
    sc.render.resolution_x = sc.render.resolution_y = 480
    sc.render.resolution_percentage = 100
    t = 1.0
    F.STATE.update(t=t, tn=t, rec=None, acc={})
    gem = S.gem
    for name, (vals, lays, ik, lean, head, mood) in KAT.items():
        if not want(name):
            continue
        BD.reset_poses(S)
        LAY[:] = []
        for clip, u, w in lays:
            c = F.CLIPS[clip]
            wf = {1: lambda n: 1.0, 'legs': lambda n: .9 if legs(n) else 0.0, 'top': lambda n: 0.0 if legs(n) or n == 'Hips' else 1.0}[w]
            LAY.append((c, u * c.duration, wf))
        p = C.merge(BD.REL)
        p.update(vals)
        p['head'] = (head, 0, 0)
        F.place(ch, O, 0.0)
        F.pose(ch, p)
        if name in ('jump', 'tuck'):
            ch['arm'].location.z = O.z + .1
        bpy.context.view_layer.update()
        J.bend(ch['rig'], lean)
        if name == 'kneel':
            A2.foot(ch, 'Right', 62, -55)
        F.face(ch, 'kat', t, mood)
        BD.IKW['kat'], BD.IKW['hero'] = ik, {}
        bpy.context.view_layer.update()
        BD.ik_arms(S)
        chibi(ch)
        only_render(keep)
        for o, lv in S.lids:
            o.hide_render = True
        gem.hide_render = True
        yaw = ch['arm'].rotation_euler.z
        f = Vector((math.sin(yaw), -math.cos(yaw), 0))
        d = Vector((-f.y, f.x, 0))
        ortho(S, O + V(0, 0, 1.05), (d - f * .35).normalized() if name in ('idle0', 'idle1', 'kneel') else d, 2.5)
        cam_near = O + V(0, 0, .95) - d * 6
        F.aim_rig(S.rig_k, ch['rig'].world('head'), cam_near + f * 2.5, 16.0)
        sun.rotation_euler = (-(-d + f * .5 + V(0, 0, 1.1))).to_track_quat('-Z', 'Y').to_euler()
        shot('k_' + name)


# ------------------------------------------------------------------ Marrow Master
P = dict
WIND = P(arm=(.62, -.10, .78), fore=(.20, -.30, .93), hand=(.05, -.35, .93), curl=62, head=8, lean=-6)
REST = P(arm=(.88, -.30, -.30), fore=(.50, -.66, .30), hand=(.12, -.80, .45), curl=34, head=6, lean=0)
LOW = P(arm=(.84, -.16, -.52), fore=(.50, -.45, -.72), hand=(.2, -.3, -.9), curl=30, head=17, lean=7)
OUCH = P(arm=(.96, .10, .10), fore=(.80, -.10, .58), hand=(.5, -.2, .8), curl=-8, head=-24, lean=-12)
DOWN = P(arm=(.10, -.30, -.95), fore=(0, -.03, -1), hand=(0, -.04, -1), curl=74, head=6, lean=0)


def lerp_pose(a, b, k):
    return {n: tuple(x + (y - x) * k for x, y in zip(a[n], b[n])) if isinstance(a[n], tuple) else a[n] + (b[n] - a[n]) * k for n in a}


# name: (left arm, right arm, moment, what is masked, glow)
MM = {
    **{f'idle{i}': (REST, REST, i * 1.5, None, 1.6) for i in range(4)},
    'windL': (WIND, REST, 0, None, 2.3), 'windR': (REST, WIND, 0, None, 2.3),
    'cutL': (WIND, REST, 0, 'L', 2.0), 'cutR': (REST, WIND, 0, 'R', 2.0),
    'roar': (A2.ROAR, A2.ROAR, 0, None, 3.2), 'hurt': (OUCH, OUCH, 0, None, 4.5), 'weak': (LOW, LOW, 0, None, .8),
    'fist': (DOWN, REST, 0, 'fist', 2.0),
}
FORE = lambda s: [f'{b}.{s}' for b in ('fore', 'hand') + A2.MR.FINGERS]


def part_mm(S):
    sun = studio(None, 3.6, .75)
    ob = S.mm.whole
    names = {g.index: g.name for g in ob.vertex_groups}
    n = len(ob.data.vertices)
    grp = {}
    for s in 'LR':
        ws = set(FORE(s))
        ids = [v.index for v in ob.data.vertices if sum(g.weight for g in v.groups if names.get(g.group) in ws) > .5]
        g = ob.vertex_groups.new(name='FOREARM_' + s)
        g.add(ids, 1.0, 'REPLACE')
        grp[s] = g
        print('MASK', s, len(ids), 'of', n, flush=True)
    mod = ob.modifiers.new('Cut', 'MASK')
    A2.doors_at = lambda t: 0.0
    A2.deep_at = lambda t: 0.0
    A2.shake_at = lambda t: 0.0
    kids = {S.kat['arm']} | set(S.kat['arm'].children_recursive)
    base = A2.LENGTH - 7.0
    U = A2.SCALE
    for name, (l, r, dt, cut, glow) in MM.items():
        if not want(name):
            continue
        A2.mm_state = lambda t, sfx: l if sfx == 'L' else r
        t = base + dt
        mod.show_render = mod.show_viewport = bool(cut)
        if cut:
            mod.vertex_group = 'FOREARM_' + ('L' if cut == 'fist' else cut)
            mod.invert_vertex_group = cut != 'fist'
        A2.apply(S, t)
        S.mm.glow.default_value = glow
        rim = set(S.mm_rim)
        only_render({ob, S.mm.arm, sun, S.mm_l, S.cage_l} | rim | (kids if cut != 'fist' else set()))
        for o, lv in S.lids:
            o.hide_render = True
        S.gem.hide_render = True
        for o, e in zip(S.mm_rim, (900, 1500)):
            o.data.energy = e
        S.mm_l.data.energy = 120 * glow / 2
        S.cage_l.data.energy = 26 * min(glow, 2)
        d = V(0, 1, 0)
        sun.rotation_euler = Vector((.45, 1, -.95)).to_track_quat('-Z', 'Y').to_euler()
        if cut == 'fist':
            a, b = S.mm.world('fore.L'), S.mm.world('f21.L', True)
            mid = (a + b) / 2
            sc.render.resolution_x, sc.render.resolution_y = 560, 720
            ortho(S, V(mid.x, O.y, mid.z), d, .30 * U)
        else:
            sc.render.resolution_x, sc.render.resolution_y = 1500, 1300
            ortho(S, S.mm.arm.location * 1 + V(0, 0, .49 * U) - V(0, 20, 0), d, 1.18 * U)
        sc.render.resolution_percentage = 100
        shot('m_' + name)


# ------------------------------------------------------------------ the chamber
def part_bg(S):
    sc.render.resolution_x, sc.render.resolution_y = 1152, 672
    sc.render.resolution_percentage = 100
    for name, t in (('bg1', .5), ('bg2', A2.LENGTH - 5)):
        if not want(name):
            continue
        A2.apply(S, t)
        gone = {S.mm.whole, S.mm.pieces, S.gem, S.halo, S.field, S.wave, S.sparks if hasattr(S.sparks, 'hide_render') else None}
        for ch in (S.kat, S.hero):
            gone |= {ch['arm']} | set(ch['arm'].children_recursive)
        for o in sc.objects:
            if o in gone or o.name.startswith('Sparks'):
                o.hide_render = True
        cam = S.cam
        cam.data.type, cam.data.lens = 'PERSP', 24
        cam.location = O + V(0, -9.6, 3.0)
        cam.rotation_euler = (O + V(0, 4, 4.9) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        shot(name)


S = A2.build()
sc = bpy.context.scene
{'kat': part_kat, 'mm': part_mm, 'bg': part_bg}[PART](S)
print('DONE', PART, flush=True)
