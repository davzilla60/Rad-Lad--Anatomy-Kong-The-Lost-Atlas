"""Pictures of what Katrina brings to the fight, to be approved before it is animated.  blender -b --python anim/duel_look.py -- --who f [--only a,b] [--half]  ->  anim/stills_dl/look_*.png"""
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vault3d as K                                    # noqa: E402
import bonefx as BX                                    # noqa: E402
import bonekit as BK                                   # noqa: E402
import bonewolf as BW                                  # noqa: E402
import bpy                                             # noqa: E402
from mathutils import Matrix, Vector                   # noqa: E402

VV, F, J, C, VG = K.VV, K.F, K.J, K.C, K.VG
V = C.V
gz = lambda x, y: float(VG.height(x, y)) if y < VG.FOOT_Y - .2 else K.floor_z(y)
OUT = os.path.join(HERE, 'stills_dl')


def person(S, at, face, gest, mood, lean=1.0, head=(0, 0), grip=None):
    """Katrina standing at `at`, looking at `face`, hands as {side: (target, pole, direction)} functions of her body."""
    ch, t = S.kat, 70.0
    a = ch['arm']
    rest = K._REST.setdefault(a.name, {pb.name: pb.matrix_basis.copy() for pb in a.pose.bones})
    for pb in a.pose.bones:
        pb.matrix_basis = rest[pb.name]
    F.STATE.update(t=t, tn=t, rec=None, acc={})
    F.GRIP_TIMES[('kat', 'R')] = [(-1, 999, grip.get('R'))] if grip and grip.get('R') else []
    F.GRIP_TIMES[('kat', 'L')] = [(-1, 999, grip.get('L'))] if grip and grip.get('L') else []
    p = C.merge(C.REL)
    p['head'] = (head[0], head[1], 0)
    with J.SceneClock():
        F.place(ch, V(at[0], at[1], 0), C.yaw_to(V(*at), V(*face)))
        F.pose(ch, p)
        F.face(ch, 'kat', 27.3, mood)
        J.bend(ch['rig'], lean)
    a.location.z += gz(at[0], at[1])
    bpy.context.view_layer.update()
    for side, (tg, pole, hd) in gest.items():
        b = VV.body(ch)
        VV.ik_arm(ch, side, tg(b), pole(b), 1.0, hd(b))
    bpy.context.view_layer.update()


PALM = {'R': (lambda b: b['sR'] + b['F'] * .36 + b['R'] * .10 - b['U'] * .10, lambda b: b['sR'] + b['R'] * .5 - b['U'] * .7, lambda b: b['F'] * .8 + b['R'] * .5 + b['U'] * .1)}


def palm_up(S, side='R'):
    """Turns the hand over about its own length, so that the palm looks at the sky. Returns the middle of the palm."""
    a = S.kat['arm']
    pb = a.pose.bones[K.P + ('Right' if side == 'R' else 'Left') + 'Hand']
    ix, pk = (a.pose.bones[K.P + ('Right' if side == 'R' else 'Left') + n] for n in ('HandIndex1', 'HandPinky1'))
    bpy.context.view_layer.update()
    y = (pb.tail - pb.head).normalized()
    across = (ix.head - pk.head)
    up = a.matrix_world.to_3x3().inverted() @ Vector((0, 0, 1))
    n = across.cross(y) if side == 'R' else y.cross(across)          # out of the palm
    n = (n - y * n.dot(y)).normalized()
    want = (up - y * up.dot(y)).normalized()
    ang = math.atan2(n.cross(want).dot(y), n.dot(want))
    pb.matrix = Matrix.Translation(pb.head) @ Matrix.Rotation(ang, 4, y) @ Matrix.Translation(-pb.head) @ pb.matrix
    bpy.context.view_layer.update()
    return a.matrix_world @ ((pb.head + (ix.head + pk.head) / 2) / 2)


def main():
    t0 = time.time()
    S = K.build()
    coll = bpy.data.collections.new('Duel')
    bpy.context.scene.collection.children.link(coll)
    W = [BX.Wolf(VG, coll, i, s) for i, s in enumerate((1.12, 1.0, 1.05))]
    G = BX.Glyphs(VG, coll)
    whip = BX.Whip(VG, coll)
    ribs = [BX.thing(VG, coll, f'RibBlade{i}', BK.rib_blade()) for i in range(3)]
    staff = BX.thing(VG, coll, 'Femur', BK.femur(1.25), .006)
    print('DUEL built', round(time.time() - t0, 1), flush=True)
    sc = bpy.context.scene
    rim, fill = (bpy.data.objects.new(n, bpy.data.lights.new(n, 'AREA')) for n in ('DuelRim', 'DuelFill'))
    for o, e, c, z in ((rim, 420, (1.0, .46, .20), 1.6), (fill, 60, (1.0, .84, .66), 2.2)):
        o.data.energy, o.data.color, o.data.size, o.data.volume_factor = e, c, z, .15
        coll.objects.link(o)
    sc.eevee.taa_render_samples = 32
    if C.opt('--half'):
        sc.render.resolution_percentage = 50
    keep = lambda *q: [setattr(o, 'hide_render', o not in q) for o in (*ribs, staff, *whip.o, whip.cu)]
    K.apply(S, 70.0)                                                                  # the Keeper, waiting at the top of the stair
    a = S.keeper['arm']
    a.location, a.rotation_euler = (0, -2.9, K.TZ + .012), (0, 0, 0)
    only = C.val('--only').split(',') if C.val('--only') else ['pack', 'palm', 'snarl', 'whip', 'blades']
    HER = V(.15, -8.6, 0)

    def shot(nm, loc, to, lens, f, focus, key=9.0):
        C.set_cam(S, V(*loc), V(*to), lens)
        S.cam.data.dof.aperture_fstop, S.cam.data.dof.focus_distance = f, (Vector(focus) - Vector(loc)).length
        hd = S.kat['rig'].world('head')
        F.aim_rig(S.rig_k, hd, Vector(loc), key)
        F.aim_rig(S.rig_a, S.keeper['rig'].world('head'), Vector(loc), 9.0)
        for r in (S.rig_k, S.rig_a):
            for o in r.values():
                o.hide_render = False
        VG.animate(S.vg, 70.0, low=.35)
        S.vg['sun'].data.energy, S.vg['sun'].data.color = S.sun0 * 1.0, (1.0, .50, .24)
        d = (Vector(focus) - Vector(loc)).normalized()                                # a low red sun behind them, and a soft fill from the camera's side
        rim.location = Vector(focus) + d * 3.2 + V(-d.y, d.x, 0) * 2.2 + V(0, 0, 2.4)
        rim.rotation_euler = (Vector(focus) - rim.location).to_track_quat('-Z', 'Y').to_euler()
        fill.location = Vector(loc) + V(-d.y, d.x, 0) * -1.2 + V(0, 0, 1.0)
        fill.rotation_euler = (Vector(focus) - fill.location).to_track_quat('-Z', 'Y').to_euler()
        fill.data.energy = 26 * (Vector(focus) - fill.location).length ** 2 / 9
        bpy.context.view_layer.update()
        sc.render.filepath = os.path.join(OUT, f'look_{nm}.png')
        bpy.ops.render.render(write_still=True)
        print('LOOK', nm, round(time.time() - t0, 1), flush=True)
    fists = {'L': (lambda b: b['sL'] - b['R'] * .16 - b['U'] * .46 + b['F'] * .06, lambda b: b['sL'] - b['R'] * .6 - b['U'] * .3, lambda b: -b['U'] + b['F'] * .2)}
    if {'pack', 'palm', 'snarl'} & set(only):
        keep()
        person(S, HER, (.2, -2.9, 0), {**PALM, **fists}, 'amused', 2.0, (-4, 6), {'L': 'fist'})
        palm = palm_up(S)
        at = [((-1.12, -8.15), 76, BW.pose(**BW.SNARL)), ((1.38, -8.0), 114, BW.pose(**BW.STALK)), ((-.78, -10.4), 82, BW.walk(.3))]
        for w, (p, yaw, M) in zip(W, at):
            w.set(M, (*p, gz(*p)), yaw)
        if 'pack' in only:
            cam = V(-.55, -4.75, 1.55)
            G.set(palm + V(0, 0, .12), (0, .35, 1), 70.0, cam)
            shot('pack', cam, (.08, -8.4, .78), 29, 7.1, HER + V(0, 0, 1.4))
        if 'palm' in only:
            cam = palm + V(-.42, .72, .42)
            G.set(palm + V(0, 0, .135), (-.12, .30, 1), 70.4, cam)
            shot('palm', cam, palm + V(0, 0, .07), 44, 4.5, palm + V(0, 0, .10))
        if 'snarl' in only:
            G.set(palm + V(0, 0, .15), (0, 0, 1), 70.4, V(0, -5, 1.5))
            W[0].set(at[0][2], (-1.40, -7.55, gz(-1.40, -7.55)), 112)
            W[1].set(at[1][2], (1.25, -7.75, gz(1.25, -7.75)), 58)
            h = W[0].parts['skull'].matrix_world @ Vector(BW.piv('skull'))
            shot('snarl', h + V(-1.25, .80, .04), h + V(.16, .02, -.14), 36, 4.0, h + V(-.12, .2, 0))
    if {'whip', 'blades'} & set(only):
        for w in W:
            w.set(BW.pose(), (0, 0, -50), 0, 0, False)
        G.set((0, 0, -50), (0, 0, 1), 0, (0, 0, 0), 0)
        P = V(.1, -4.0 - 4.2, 0)
        up = {'R': (lambda b: b['sR'] + b['R'] * .34 + b['U'] * .30 + b['F'] * .05, lambda b: b['sR'] + b['R'] * .6 - b['U'] * .2 - b['F'] * .3, lambda b: b['U'] * .8 + b['R'] * .4), 'L': (lambda b: b['sL'] + b['F'] * .30 - b['R'] * .06 - b['U'] * .14, lambda b: b['sL'] - b['R'] * .6 - b['U'] * .6, lambda b: b['F'] * .5 + b['U'] * .5)}
        person(S, P, (.2, -2.9, 0), up, 'angry', 6.0, (4, 0), {'R': 'fist', 'L': 'fist'})
        hand = S.kat['rig'].arm.matrix_world @ S.kat['rig'].arm.pose.bones[K.P + 'RightHandMiddle1'].head
        if 'whip' in only:
            keep(*whip.o, whip.cu)
            z0 = gz(*P[:2])
            path = [q[0] for q in F.ak.catmull([hand + V(0, 0, -.10), hand + V(0, 0, .10), hand + V(.22, -.10, .34), hand + V(.60, -.05, .22), hand + V(.72, .10, -.35), hand + V(.42, .35, -.95), hand + V(-.15, .60, -1.22), hand + V(-.85, .80, -1.10), hand + V(-1.35, .95, -.62), hand + V(-1.55, 1.10, -.15), hand + V(-1.30, 1.2, .15)], 14)]
            whip.set(path, (0, 1, .3))
            shot('whip', (-.35, -4.35, 1.05), (.12, -8.2, 1.18), 36, 5.6, P + V(0, 0, 1.3))
        if 'blades' in only:
            keep(*ribs, staff)
            person(S, P, (.2, -2.9, 0), {'R': up['R'], 'L': (lambda b: b['sL'] - b['R'] * .34 + b['F'] * .26 - b['U'] * .30, lambda b: b['sL'] - b['R'] * .6 - b['U'] * .6, lambda b: b['F'] * .9 - b['R'] * .2)}, 'angry', 6.0, (4, 0), {'R': 'fist', 'L': 'fist'})
            for i, (o, p, r) in enumerate(zip(ribs, (hand + V(-.05, .55, .10), hand + V(.42, .95, -.12), hand + V(.72, .55, .22)), (20, 75, 140))):
                o.matrix_world = Matrix.Translation(p) @ Matrix.Rotation(.5, 4, 'X') @ Matrix.Rotation(math.radians(r), 4, 'Y') @ Matrix.Translation((0, 0, -.10))
            l = S.kat['rig'].arm.matrix_world @ S.kat['rig'].arm.pose.bones[K.P + 'LeftHandMiddle1'].head
            staff.matrix_world = Matrix.Translation(l) @ Matrix.Rotation(-.42, 4, 'Y') @ Matrix.Rotation(-.12, 4, 'X') @ Matrix.Translation((0, 0, -.50))
            shot('blades', (.15, -4.6, 1.15), (.12, -8.2, 1.18), 38, 6.3, P + V(0, .4, 1.3))


main()
