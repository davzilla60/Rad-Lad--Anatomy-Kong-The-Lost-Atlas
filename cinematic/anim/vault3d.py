"""The film after 2-3, "The Vault Keeper": Katrina goes to the vault to ask about the Atlas, and gets the tourist version.

  blender -b --python anim/vault3d.py -- --who f [--stills 2,30] [--frames a-b,c-d] [--half] [--samples n] [--step n] [--out dir] [--redo]

Set: sets/vault_gate.py. Clock and lines: voice/vault_schedule.json (vault_mix.py). Katrina is staged as in fineprint3d.py; the Keeper
(lib/keeper_rig.py) is posed by hand here: she hardly moves, and walks like someone with all the time in the world (lib/robe.py: her legs, and the cloth over them). Stills: anim/stills_vk/, frames: anim/frames_vk/.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fineprint3d as FR                            # noqa: E402
import vault_gate as VG                             # noqa: E402
import robe                                         # noqa: E402
import talk_mouth                                   # noqa: E402
import bpy                                          # noqa: E402
from mathutils import Matrix, Vector                # noqa: E402

VV, F, J, C, faces = FR.VV, FR.F, FR.J, FR.C, FR.faces
V, seg, take, lerp, FPS, VOICE = C.V, C.seg, C.take, C.lerp, 24, FR.VOICE
load = lambda n: json.load(open(os.path.join(VOICE, n), encoding='utf-8'))
SCHED = load('vault_schedule.json')
LENGTH, B = SCHED['length'], SCHED['beats']
LINES = [(r['start'], r['end'], r['who'], r['text'], r['mood']) for r in SCHED['lines']]
S_, E_ = [l[0] for l in LINES], [l[1] for l in LINES]
TZ, A_H = VG.TZ, 1.92
IKW = {'kat': {}, 'keeper': {}}
P = 'mixamorig:'
ez = lambda t, a, b: C.ease(seg(t, a, b))

# ------------------------------------------------------------------ the floor plan
px = lambda y: float(VG.path_x(y))
DOOR = V(.05, -1.38, 0)                             # where she raps on it
K1, K2 = V(.40, -1.78, 0), V(-.22, -1.74, 0)        # where she talks; a step nearer
A0, A1 = V(-3.28, -1.62, 0), V(-1.62, -1.70, 0)     # the Keeper: like one more statue; then in front of her
LEGS = [(2.0, 10.6, [V(px(-18.4), -18.4, 0), V(px(-15), -15, 0), V(px(-11.5), -11.5, 0), V(px(-7.9), -7.9, 0)], 1.0),
        (12.7, 17.2, [V(px(-7.9), -7.9, 0), V(0, -5.6, 0), DOOR], 1.0),
        (B['step_out'], B['step_out'] + 1.3, [DOOR, K1], .15),
        (B['plain'] - .15, B['plain'] + .85, [K1, K2], .3)]


def floor_z(y):
    if y >= VG.TOP_Y:
        return TZ
    if y > VG.FOOT_Y - .2:
        return .02 + (TZ - .02) * min(1, (y - VG.FOOT_Y + .2) / (VG.TOP_Y - VG.FOOT_Y + .2))
    return .02


_LEG = {}


def leg_at(i, t):
    """(place, heading, metres, walking 0..1)"""
    t0, t1, pts, turn = LEGS[i]
    if i not in _LEG:
        Q = [q[0] for q in F.ak.catmull(pts, 20)] if len(pts) > 2 else [pts[0].lerp(pts[1], k / 20) for k in range(21)]
        c = [0.0]
        for a, b in zip(Q, Q[1:]):
            c.append(c[-1] + (b - a).length)
        _LEG[i] = Q, c
    Q, c = _LEG[i]
    T, r = t1 - t0, min(.6, (t1 - t0) * .3)
    u = min(max(t - t0, 0), T)
    d = u * u / (2 * r) if u < r else u - r / 2 if u < T - r else T - r - (T - u) ** 2 / (2 * r)
    d *= c[-1] / (T - r)
    w = min(1.0, u / .35, (T - u) / .35) if 0 < u < T else 0.0
    k = next((j for j in range(1, len(c)) if c[j] >= d - 1e-9), len(c) - 1)
    q = (d - c[k - 1]) / max(c[k] - c[k - 1], 1e-9)
    return Q[k - 1].lerp(Q[k], q), C.yaw_to(Q[max(0, k - 3)], Q[min(len(Q) - 1, k + 3)]), d, w


def where(t):
    i = max([j for j in range(len(LEGS)) if t >= LEGS[j][0]], default=0)
    p, h, d, w = leg_at(i, t)
    return p, h, d + i * .4, w, LEGS[i][3]


KW = (B['step_out'] + .22, B['step_out'] + 2.95)                                       # her walk: first step to last


def keeper_walk(t):
    """(0..1 of the way, walking 0..1)"""
    T, r = KW[1] - KW[0], .55
    u = min(max(t - KW[0], 0), T)
    d = u * u / (2 * r) if u < r else u - r / 2 if u < T - r else T - r - (T - u) ** 2 / (2 * r)
    w = min(1.0, u / .3, (T - u) / .3) if 0 < u < T else 0.0
    return d / (T - r), w * w * (3 - 2 * w)


def keeper_at(t):
    return A0.lerp(A1, keeper_walk(t)[0])


def line_at(t, who):
    return next((l for l in LINES if l[2] == who and l[0] - .2 <= t <= l[1] + .35), None)


# ------------------------------------------------------------------ Katrina
GEST = FR.GEST
GEST['rap'] = {'R': (lambda b: b['sR'] + b['F'] * (.40 + .05 * max(0, math.sin((F.STATE.get('t', 0) - B['top']) * 19))) + b['U'] * .04 - b['R'] * .06, lambda b: b['sR'] + b['R'] * .4 - b['U'] * .6, lambda b: b['U'] * .8 + b['F'] * .4)}
GEST['cup'] = {'L': (lambda b: b['sL'] + b['F'] * .19 + b['U'] * .13 + b['R'] * .07, lambda b: b['sL'] - b['R'] * .7 - b['U'] * .3, lambda b: b['U'] * .7 + b['F'] * .5)}
GEST['scare'] = {'R': (lambda b: b['sR'] + b['R'] * .14 + b['F'] * .27 - b['U'] * .02, lambda b: b['sR'] + b['R'] * .4 - b['U'] * .5, lambda b: b['U'] * .8 + b['F'] * .3),
                 'L': (lambda b: b['sL'] - b['R'] * .14 + b['F'] * .27 - b['U'] * .05, lambda b: b['sL'] - b['R'] * .4 - b['U'] * .5, lambda b: b['U'] * .8 + b['F'] * .3)}
GEST['thumb'] = {'R': (lambda b: b['sR'] + b['F'] * .22 + b['R'] * .20 - b['U'] * .02, lambda b: b['sR'] + b['R'] * .4 - b['U'] * .6, lambda b: b['R'] * .8 + b['U'] * .4)}


def kat_yaw(t):
    loc, head, _, walk, turn = where(t)
    fix = lambda p: C.yaw_to(loc, V(*p))
    y = fix((0, 0, 0)) if t > 11 else head
    y = C.ang_lerp(y, C.yaw_to(loc, A0), ez(t, B['spin'] - .25, B['spin'] + .38))
    y = C.ang_lerp(y, C.yaw_to(loc, keeper_at(t)), seg(t, B['step_out'], B['step_out'] + .8))
    y = C.ang_lerp(y, C.yaw_to(loc, V(-.9, 1.2, 0)), .55 * take(t, B['bone'] - .8, B['all'] + 3.4, 1.0))
    k = 0.0
    for t0, t1, _, tn in LEGS:
        k = max(k, tn * take(t, t0 - .2, t1 - .1, .45))
    return C.ang_lerp(y, head, k)


def kat_state(t):
    loc = where(t)[0]
    ik, lean, hx, hz = {}, 1.0, 0.0, 0.0
    k = take(t, 0, 10.4, .8)                                                          # along the path: up and about
    hx -= 6 * k
    hz += 15 * k * math.sin(t * .85)
    k = take(t, 10.2, 13.0, .7)                                                       # what a door
    hx -= 13 * k
    hz += 6 * k * math.sin((t - 10.2) * 1.4)
    ik['cup'] = take(t, S_[1] - .1, E_[1] + .1, .3)
    lean -= 3 * ik['cup']
    ik['rap'] = take(t, B['top'] + .45, B['top'] + 1.75, .3)
    k = take(t, B['top'] + 1.6, B['spin'] - .3, .3)                                   # an ear to it
    lean += 9 * k
    hz -= 20 * k
    ik['scare'] = take(t, B['spin'] - .05, B['spin'] + 1.7, .2)
    lean -= 12 * take(t, B['spin'], B['spin'] + 1.6, .22)
    hx -= 5 * take(t, B['spin'], B['spin'] + 1.2, .2)
    lean += 6 * take(t, S_[3] + .7, S_[3] + 1.7, .3)                                  # gets her breath
    ik['hip'] = take(t, S_[3] + 1.8, S_[4] + 1.0, .4) + take(t, S_[5] + .3, S_[6] + 2.2, .5) + take(t, E_[6] - .6, S_[7] + 2.2, .5) + take(t, S_[8] + .5, S_[9] + 1.0, .5) + take(t, B['stare'] + .4, LENGTH + 9, .7)
    ik['accuse'] = take(t, S_[5] + 2.4, E_[5], .3) * .55 + take(t, B['plain'] - .1, B['what'] - .2, .35) * .75
    ik['thumb'] = take(t, S_[7] + 2.6, E_[7] - .1, .3)
    ik['plead'] = take(t, S_[9] + .8, S_[9] + 3.2, .4) * .7 + take(t, B['what'], B['public'] - .2, .35) * .65
    k = take(t, B['bone'] - .6, B['all'] + 3.2, .6)                                   # up at the signs as they light
    hx -= 17 * k
    hz -= 13 * k * math.cos((t - B['bone']) * .55)
    k = take(t, S_[6] + 6, B['bone'] - .8, .6)                                        # she has heard this before
    hz += 9 * k * math.sin((t - S_[6]) * .8)
    k = take(t, S_[7], E_[7], .4)
    hz += 7 * k
    hx += 4 * take(t, S_[7], S_[7] + 1.2, .25) * abs(math.sin((t - S_[7]) * 4))
    k = take(t, B['public'], LENGTH + 9, 1.0)                                         # low, straight at her
    hx += 4 * k
    lean += 5 * k
    hz += 7 * take(t, B['wait'], B['last'] + 3, .8)                                   # well?
    ln = line_at(t, 'kat')
    mood = ln[4] if ln else ('neutral' if t < 9 else 'awe' if t < S_[0] else 'neutral' if t < B['top'] else 'doubt' if t < B['spin'] - .1 else 'shocked' if t < S_[3] + .8 else 'annoyed' if t < S_[5] else
                             'serious' if t < S_[6] + 5 else 'neutral' if t < B['bone'] else 'awe' if t < B['all'] + 1.5 else 'wry' if t < S_[8] else 'annoyed' if t < S_[9] else 'serious')
    if t > B['wait']:
        mood = 'annoyed'
    p = C.merge(C.REL)
    p['head'] = (hx, hz, 0)
    IKW['kat'] = {g: min(1.0, max(0.0, w)) for g, w in ik.items()}
    return loc, kat_yaw(t), p, lean, mood


def layers(ch, values, t):
    tn = F.STATE.get('tn', t)
    is_arm = F.is_arm
    leg = lambda n: any(n.endswith(x) for x in ('UpLeg', 'Leg', 'Foot', 'ToeBase')) or n == 'Hips'
    out = [(F.CLIPS['Breathing Idle'], tn + 3.1, lambda n: 0.0 if n in ('Neck', 'Head') else 1.0)]
    l = next((l for l in LINES if l[2] == 'kat' and l[0] <= t <= l[1]), None)
    if l and LINES.index(l) not in (0, 1):
        i = LINES.index(l)
        env = min(1.0, (t - l[0]) / .3, (l[1] - t) / .3)
        out.append((F.CLIPS['Talking'], tn - l[0] + 5.0 + 3.3 * i, lambda n: 0.0 if leg(n) else env * .6 if is_arm(n) else env * .28 if 'Spine' in n else 0.0))
    _, _, d, w, _ = where(t)
    if w > 0:
        clip = F.CLIPS['Walking']
        out.append((clip, d / F.mixamo_clip.ground_speed(ch['rig'], clip), lambda n: w))
    return out


def pose_kat(S, t):
    loc, yaw, p, lean, mood = kat_state(t)
    F.place(S.kat, V(loc.x, loc.y, 0), yaw)
    F.pose(S.kat, p)
    F.face(S.kat, 'kat', t, mood)
    return lean


def gather(S, t):
    acc = {}
    for dt, w in F.KERNEL:
        st = min(max(t + dt, 0.0), LENGTH)
        F.STATE['t'] = F.STATE['tn'] = st
        F.STATE['rec'] = {}
        pose_kat(S, st)
        for who, qs in F.STATE['rec'].items():
            acc.setdefault(who, []).append((w, qs))
    F.STATE['rec'] = None
    F.STATE['acc'] = acc


# ------------------------------------------------------------------ the Keeper
KG = {   # hands in the body's frame, as VV.GEST
    'rest': {'R': (lambda b: b['Cc'] + b['F'] * .25 + b['R'] * .045 - b['U'] * .235, lambda b: b['sR'] + b['R'] * .55 - b['U'] * .75 - b['F'] * .1, lambda b: -b['R'] * .9 - b['U'] * .1 + b['F'] * .15),
             'L': (lambda b: b['Cc'] + b['F'] * .27 - b['R'] * .045 - b['U'] * .265, lambda b: b['sL'] - b['R'] * .55 - b['U'] * .75 - b['F'] * .1, lambda b: b['R'] * .9 - b['U'] * .1 + b['F'] * .15)},
    'open': {'R': (lambda b: b['sR'] + b['F'] * .34 + b['R'] * .16 - b['U'] * .22, lambda b: b['sR'] + b['R'] * .5 - b['U'] * .7, lambda b: b['F'] * .8 + b['R'] * .4 + b['U'] * .15)},
    'signs': {'L': (lambda b: b['sL'] + b['F'] * lerp(.10, .34, ez(F.STATE.get('t', 0), B['bone'], B['all'] + 1)) - b['R'] * .40 + b['U'] * .20, lambda b: b['sL'] - b['R'] * .6 - b['U'] * .8, lambda b: -b['R'] * .7 + b['U'] * .6 + b['F'] * .2)},
    'heart': {'R': (lambda b: b['Cc'] + b['F'] * .20 + b['R'] * .02 - b['U'] * .04, lambda b: b['sR'] + b['R'] * .6 - b['U'] * .6, lambda b: -b['R'] * .8 + b['U'] * .3)},
}


def keeper_pose(S, t):
    ch = S.keeper
    a = ch['arm']
    loc = keeper_at(t)
    kat = where(t)[0]
    to_k = C.yaw_to(loc, kat)
    out = C.yaw_to(A0, A0 + V(.25, -1, 0))                                           # on guard: looking out over the stair
    yaw = C.ang_lerp(out, to_k, ez(t, S_[3] + .4, B['step_out'] - .3))                  # she has turned to her while we looked at Katrina
    bob = .008 * math.sin(t * 1.15)
    a.location = V(loc.x, loc.y, TZ + .012 + bob * .3)
    a.rotation_euler = (0, 0, math.radians(yaw))
    a.scale = (ch['rig'].base,) * 3
    bpy.context.view_layer.update()
    k, w = keeper_walk(t)
    ph = ch['robe'].phase(k * (A1 - A0).length)
    ch['robe'].legs(ph, w)
    low = ch['robe'].drop() if w > 0 else 0.0
    a.location.z -= low * ch['rig'].base
    st_ = 2 * math.pi * ph / ch['robe'].clip.duration
    ch['robe'].shape(low, .035 * w * math.sin(st_ - .5))
    bpy.context.view_layer.update()
    still = ez(t, B['stare'], B['stare'] + 1.0)                                       # from here on not even a breath
    br = math.sin(t * 1.45) * (1 - still)
    J.bend(ch['rig'], 1.0 * br + 2.5 * w + .8 * w * math.sin(2 * st_) - 3 * take(t, B['bone'] - .8, B['all'] + 3, .9), bones=('Spine', 'Spine1', 'Spine2'))
    # head: (nod +down, turn +to her left)
    rel = (C.yaw_to(loc, kat) - yaw + 180) % 360 - 180
    turn = max(-62, min(62, rel)) * ez(t, S_[2] - .35, S_[2] + .55) * (1 - .55 * take(t, B['bone'] - .9, B['all'] + 3.0, .8))
    turn += 34 * take(t, B['bone'] - .9, B['all'] + 3.0, .8)
    talk = next((l for l in LINES if l[2] == 'keeper' and l[0] <= t <= l[1]), None)
    nod = 3.0
    if talk:
        env = min(1, (t - talk[0]) / .3, (talk[1] - t) / .3)
        nod += env * (2.2 * math.sin(t * 3.1) + 1.2 * math.sin(t * 5.2))
        turn += env * 2.5 * math.sin(t * 1.3)
    nod -= 7 * take(t, B['bone'] - .9, B['all'] + 3.0, .8)
    tilt = 9 * take(t, S_[8] - .2, B['stare'] + 40, 1.2) * (1 - .0)                    # "I do not know what you mean": her head goes over, and stays there
    J.bend(ch['rig'], turn * .35, bones=('Neck',), axis=(0, 0, 1))
    J.bend(ch['rig'], turn * .65, bones=('Head',), axis=(0, 0, 1))
    J.bend(ch['rig'], nod, bones=('Head',))
    if tilt:
        J.bend(ch['rig'], tilt, bones=('Neck', 'Head'), axis=(0, 1, 0))
    ws = {'signs': take(t, B['bone'] - .9, B['all'] + 2.4, .8), 'open': take(t, S_[6] + 5.0, S_[6] + 11.2, .8) * .9 + take(t, S_[4] + .3, E_[4], .5) * .5 + take(t, S_[8] + 1.5, E_[8] + .2, .5) * .6, 'heart': take(t, B['atlas'] - .3, S_[6] + 4.4, .8)}
    b = VV.body(ch)
    for side in 'RL':
        tw = [(KG[g][side], w) for g, w in ws.items() if side in KG[g] and w > 1e-3]
        free = 1 - min(1, sum(w for _, w in tw))
        tw.append((KG['rest'][side], max(free, 1e-3)))
        tot = sum(w for _, w in tw)
        vec = lambda i: sum((fn[i](b) * w for fn, w in tw), Vector()) / tot
        VV.ik_arm(ch, side, vec(0), vec(1), 1.0, vec(2))
    for s, grip in (('Right', 'relaxed'), ('Left', 'relaxed')):
        ch['hands'].apply(s, F.hands.GRIPS[grip])


# ------------------------------------------------------------------ build
def build():
    S = J.build()
    C.LINES[:] = LINES
    SYNC = load('vault_lipsync.json')
    faces.SYNC = {'f': SYNC, 'm': SYNC}
    faces.MOODS.update({'annoyed': (0, .6, 0), 'angry': (0, 1.0, 0), 'serious': (0, .4, 0), 'sad': (.45, .1, 0), 'doubt': (.35, .3, 0), 'delight': (.75, 0, 1.0), 'soft': (.25, 0, .35), 'awe': (.55, 0, .2)})
    rig = F.tripo_rig.Rig('heroine', VV.K_HEIGHT)
    S.kat = dict(arm=rig.arm, face={}, expressions={}, rig=rig, who='kat')
    S.kat['face3d'] = faces.Face(rig, 'heroine', 'kat')
    S.kat['hands'] = F.hands.Hands(rig)
    talk_mouth.upgrade(S.kat['face3d'], rig, 'heroine')
    FR.soft_mouth()
    S.rig_k = F.light_rig('Kat', '#fff0d8', '#ffd9a0')
    rg = F.tripo_rig.Rig('vault_keeper', A_H)
    S.keeper = dict(arm=rg.arm, rig=rg, who='keeper', hands=F.hands.Hands(rg))
    S.keeper['robe'] = robe.Robe(rg, F.CLIPS['Walking'], 3, (A1 - A0).length)
    print('KEEPER stride', round(S.keeper['robe'].weight, 2), flush=True)
    S.rig_a = F.light_rig('Keeper', '#ffd9b4', '#ffd9b0')
    for tag, col in (('Fill', '#ffd2ae'),):                                          # her mask is old ivory: the green of the jungle is kept off it
        S.rig_a[tag].data.color = F.ak.lin(col)[:3]
    F.HEAD_FIX.update(kat=3.0)
    F.BLINK_SEED['kat'] = 7
    F.GRIP_TIMES.update({('kat', 'R'): [(B['top'] + .3, B['top'] + 1.8, 'fist')], ('kat', 'L'): []})
    F.mixamo_layers = layers
    F.apply_grips = VV.apply_grips
    F.OPEN_ARM = {}
    F.WALKS['kat'] = []
    F.ACTS['kat'] = []
    keep = {S.cam}
    for ch in (S.kat, S.keeper):
        keep.add(ch['arm'])
        keep.update(ch['arm'].children_recursive)
    for lr in (S.rig_k, S.rig_a):
        keep.update(lr.values())
    for o in bpy.context.scene.objects:
        if o not in keep:
            o.hide_render = True
    coll = bpy.data.collections.new('VaultGate')
    bpy.context.scene.collection.children.link(coll)
    S.vg = VG.build(coll)
    S.contact = FR.contact_shadows(coll)
    S.sun0, S.far0, S.world0 = S.vg['sun'].data.energy, S.vg['far'].default_value, S.vg['world'].default_value
    sc = bpy.context.scene
    sc.camera = S.cam
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.view_settings.view_transform, sc.view_settings.look = 'AgX', 'AgX - Medium High Contrast'
    sc.view_settings.exposure = .35
    S.cam.data.clip_start, S.cam.data.clip_end = .04, 300
    S.cam.data.dof.use_dof = True
    print('VAULT KEEPER built', len(LINES), 'lines', LENGTH, 's', flush=True)
    return S


# ------------------------------------------------------------------ camera
def camera(S, t):
    k0 = S.kat['arm'].location.copy()
    kh = S.kat['rig'].world('head') + V(0, 0, .05)
    a0 = S.keeper['arm'].location.copy()
    ah = S.keeper['rig'].world('head') + V(0, 0, .10)
    T = lambda x, y, z: V(x, y, TZ + z)

    def st(loc, to, lens, f=5.6, focus=None):
        C.set_cam(S, loc, to, lens)
        S.cam.data.dof.aperture_fstop = f
        S.cam.data.dof.focus_distance = (Vector(focus if focus is not None else to) - Vector(loc)).length
    if t < B['path']:                                                                # down through the leaves
        k = ez(t, -.8, B['path'] + .8)
        return st(V(lerp(-1.2, -1.9, k), lerp(-22.5, -14.8, k), lerp(8.6, 3.9, k)), V(lerp(-.3, -.6, k), 0, lerp(2.4, 3.1, k)), lerp(27, 26, k), 16)
    if t < B['front']:                                                               # with her, up what is left of the road
        k = seg(t, B['path'], B['front'])
        return st(k0 + V(lerp(.95, .7, k), lerp(-2.7, -2.4, k), lerp(.75, 1.25, k)), V(-.2, -1, lerp(2.7, 3.0, k)), 25, 8, k0 + V(0, 0, 1.2))
    if t < E_[0] + .15:                                                              # her face
        k = seg(t, B['front'], E_[0])
        return st(V(k0.x + lerp(.75, .55, k), max(k0.y, -8.6) + lerp(2.35, 1.75, k), 1.60), kh + V(-.10, 0, -.12), lerp(42, 50, k), 2.8)
    if t < B['top'] + .25:                                                           # up the stair: and there, on the left, somebody has been all along
        k = seg(t, E_[0], B['top'])
        return st(V(lerp(2.75, 2.45, k), lerp(-7.0, -6.3, k), TZ + lerp(.85, 1.2, k)), T(-1.15, -1.2, 1.15), lerp(27, 29, k), 9, k0 + V(0, 0, 1.2))
    if t < B['spin'] + .1:                                                           # she knocks; behind her, a mask
        k = seg(t, B['top'], B['spin'])
        return st(T(lerp(1.38, 1.30, k), lerp(-.62, -.66, k), 1.60), kh.lerp(ah, lerp(.38, .42, k)) + V(0, 0, -.12), 36, 4.0 if t < S_[2] else 5.6, kh if t < S_[2] + .1 else kh.lerp(ah, seg(t, S_[2] + .1, S_[2] + .7)))
    if t < S_[3] - .05:
        return st(k0 + V(.72, -.42, 1.66), ah + V(.15, 0, -.22), 40, 5, ah)
    if t < S_[4] - .55:
        k = seg(t, S_[3], S_[4])
        return st(k0 + V(lerp(-1.45, -1.30, k), lerp(-.42, -.40, k), 1.52), kh + V(0, 0, -.06), 42, 3.2)
    if t < S_[5] - .15:                                                              # she comes forward, three slow steps
        k = ez(t, S_[4] - .6, S_[5])
        return st(T(lerp(1.05, .85, k), lerp(-5.3, -5.1, k), 1.15), T(lerp(-1.25, -.85, k), -1.5, 1.06), 31, 8, a0 + V(0, 0, 1.4))
    if t < S_[6] - .25:
        k = seg(t, S_[5], E_[5])
        return st(a0 + V(-.62, -.62, 1.74), kh + V(-.05, 0, -.08), lerp(40, 43, k), 3.5, kh)
    if t < S_[6] + 5.0:                                                              # the first record of anatomy ever made
        k = seg(t, S_[6], S_[6] + 5.0)
        return st(k0 + V(lerp(-.25, -.42, k), lerp(-.80, -.72, k), 1.60), ah + V(.02, 0, lerp(-.16, -.10, k)), lerp(42, 50, k), 3.2)
    if t < B['bone'] - .15:                                                          # before there were hospitals
        k = seg(t, S_[6] + 5.0, B['bone'])
        return st(T(lerp(-1.6, .1, k), lerp(-5.3, -4.9, k), lerp(1.15, 1.35, k)), T(-.62, -1.4, lerp(1.35, 1.55, k)), 32, 8, T(-.6, -1.7, 1.4))
    for i, (nm, end) in enumerate((('bone', B['muscle']), ('muscle', B['nerve']), ('nerve', B['all']))):          # every bone, every muscle, every nerve
        if t < end - .12:
            c = S.vg['glow'][nm][2]
            k = seg(t, B[nm] - .15, end)
            return st(c + V((.42, -.38, -.42)[i], lerp(-1.75, -1.45, k), -.42), c + V(0, .35, 0), 40, 4)
    if t < S_[6] + 19.6:                                                             # all of it
        k = ez(t, B['all'] - .3, S_[6] + 20.5)
        return st(T(lerp(.35, .1, k), lerp(-4.0, -5.0, k), lerp(.55, .8, k)), T(lerp(-.35, -.3, k), 0, lerp(2.0, 1.9, k)), 23, 9, T(-.6, -1.7, 1.4))
    if t < B['dark'] - .02:                                                          # the light on her face; it does nothing for her
        k = seg(t, S_[6] + 19.6, E_[7])
        return st(k0 + V(lerp(-1.25, -1.05, k), lerp(-.52, -.44, k), 1.57), kh + V(0, 0, -.05), lerp(44, 48, k), 2.8)
    if t < S_[8] - .1:                                                               # out they go
        return st(T(.35, -4.6, 1.0), T(-.25, 0, 1.75), 25, 9, T(-.6, -1.7, 1.4))
    if t < S_[9] - .3:
        k = seg(t, S_[8], E_[8])
        return st(k0 + V(-.40, lerp(-.72, -.66, k), 1.60), ah + V(.02, 0, -.10), lerp(48, 54, k), 2.8)
    if t < B['plain'] - .2:
        k = seg(t, S_[9], B['plain'])
        return st(a0 + V(-.55, -.62, 1.74), kh + V(-.05, 0, -.08), lerp(42, 45, k), 3.5, kh)
    if t < B['what'] - .1:                                                           # a step nearer
        return st(T(-.55, -4.0, 1.42), T(-.80, -1.7, 1.42), 38, 6)
    if t < B['stare'] - .05:
        k = seg(t, B['what'], B['stare'])
        return st(k0 + V(lerp(-.98, -.80, k), lerp(-.42, -.34, k), 1.56), kh + V(0, 0, lerp(-.05, -.02, k)), lerp(48, 56, k), 2.4)
    if t < B['wait']:                                                                # she just looks at her
        k = ez(t, B['push'] - .8, B['wait'] + 1.5)
        return st(ah + V(lerp(1.45, .92, k), lerp(-.60, -.24, k), lerp(-.02, .01, k)), ah + V(0, 0, lerp(-.12, -.01, k)), lerp(44, 58, k), 2.8)
    if t < B['last']:
        k = seg(t, B['wait'], B['last'])
        return st(k0 + V(lerp(-.92, -.86, k), -.30, 1.57), kh + V(0, 0, -.02), 54, 2.4)
    k = seg(t, B['last'], B['black'])                                                # nothing. The dark behind the mask
    st(ah + V(lerp(.80, .62, k), lerp(-.12, -.06, k), .03), ah + V(.05, 0, .025), lerp(72, 84, k), 2.8)


# ------------------------------------------------------------------ per frame
def signs(t):
    down = 1 - seg(t, B['dark'], B['dark'] + .45)
    on = lambda a: (ez(t, a - .15, a + .45) + .55 * math.exp(-((t - a - .35) / .28) ** 2)) * down
    return dict(bone=on(B['bone']), muscle=on(B['muscle']), nerve=on(B['nerve']), band=ez(t, B['all'], B['all'] + 1.4) * down)


_REST = {}


def set_contact(S, t):
    pb, w = S.kat['arm'].pose.bones, S.kat['arm'].matrix_world
    spots = []
    for side in ('Left', 'Right'):
        a, b = (w @ pb[P + side + n].head for n in ('Foot', 'ToeBase'))
        d = V(b.x - a.x, b.y - a.y, 0)
        spots.append((a.lerp(b, .62), .31, .21, math.atan2(d.y, d.x)))
    spots += [(S.keeper['arm'].location, .46, .42, 0), ((spots[0][0] + spots[1][0]) / 2, .62, .55, 0)]
    for i, (o, (c, sx, sy, r)) in enumerate(zip(S.contact, spots)):
        o.location = (c.x, c.y, TZ + .012 + .001 * i)
        o.rotation_euler = (0, 0, r)
        o.scale = (sx, sy, 1)
        o.hide_render = c.y < VG.TOP_Y + .3


def apply(S, t):
    F.SMOOTH = False
    for ch in (S.kat, S.keeper):
        a = ch['arm']
        rest = _REST.setdefault(a.name, {pb.name: pb.matrix_basis.copy() for pb in a.pose.bones})
        for pb in a.pose.bones:
            pb.matrix_basis = rest[pb.name]
    with J.SceneClock():
        F.STATE['acc'] = {}
        gather(S, t)
        F.STATE['t'] = F.STATE['tn'] = t
        F.STATE['rec'] = None
        lean = pose_kat(S, t)
        J.bend(S.kat['rig'], lean)
        F.STATE['acc'] = {}
    a = S.kat['arm']
    a.location.z += floor_z(a.location.y)
    bpy.context.view_layer.update()
    kat_state(t)
    ws = {g: w for g, w in IKW['kat'].items() if w > 1e-3}
    if ws:
        b = VV.body(S.kat)
        for side in 'RL':
            tw = [(GEST[g][side], w) for g, w in ws.items() if side in GEST[g]]
            if tw:
                tot = sum(w for _, w in tw)
                vec = lambda i, fs: sum((fn[i](b) * w for fn, w in fs), Vector()) / sum(w for _, w in fs)
                hd = [x for x in tw if len(x[0]) > 2]
                VV.ik_arm(S.kat, side, vec(0, tw), vec(1, tw), min(1.0, tot), vec(2, hd) if hd else None)
    keeper_pose(S, t)
    bpy.context.view_layer.update()
    set_contact(S, t)
    camera(S, t)
    bpy.context.view_layer.update()
    near = (S.keeper['rig'].world('head') - S.cam.location).length < 2.2 and t > S_[4]      # no stream running in at her ear in the close shots
    for o in bpy.data.objects:
        if o.name.startswith('FallMid'):
            o.hide_render = near
    hush = ez(t, B['hush'], B['hush'] + 3.2)
    VG.set_glow(S.vg, **signs(t))
    VG.animate(S.vg, t, low=hush)
    S.vg['sun'].data.energy = S.sun0 * (1 - .62 * hush)
    S.vg['far'].default_value = S.far0 * (1 - .5 * hush)
    S.vg['world'].default_value = S.world0 * (1 - .35 * hush)
    cam = S.cam.location
    for ch, rig, key in ((S.kat, S.rig_k, 6.0 if S_[3] - .1 < t < S_[4] - .5 or B['what'] - .1 < t < B['stare'] else 9.0), (S.keeper, S.rig_a, 11.0)):
        hd = ch['rig'].world('head')
        F.aim_rig(rig, hd, cam.copy(), key * (1 - .30 * hush))
        far = (hd - cam).length > 9
        for o in rig.values():
            o.hide_render = far
        rig['Fill'].data.energy *= 1.5
    if t < S_[3] + 1.0:                                                               # till she speaks, only the shade knows her
        for o in S.rig_a.values():
            o.data.energy *= .35 + .65 * seg(t, S_[2], S_[3])
    bpy.context.view_layer.update()


def main():
    import time
    S = build()
    sc = bpy.context.scene
    if C.opt('--half'):
        sc.render.resolution_percentage = 50
    if C.val('--samples'):
        sc.eevee.taa_render_samples = int(C.val('--samples'))
    apply(S, 0.0)
    apply(S, S_[5])
    for o in sc.objects:
        if o.type == 'MESH':
            o.hide_viewport = True

    def shot(t, path):
        apply(S, t)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    if C.val('--stills'):
        out = os.path.join(HERE, 'stills_vk')
        os.makedirs(out, exist_ok=True)
        for s in C.val('--stills').split(','):
            t0 = time.time()
            shot(float(s), os.path.join(out, f't{float(s):06.2f}.png'))
            print(f'STILL {s} {time.time() - t0:.1f}s', flush=True)
    if C.val('--frames'):
        out = os.path.join(HERE, C.val('--out') or 'frames_vk')
        os.makedirs(out, exist_ok=True)
        for a, b in (tuple(int(x) for x in r.split('-')) for r in C.val('--frames').split(',')):
            for fr in range(a, b + 1, int(C.val('--step') or 1)):
                p = os.path.join(out, f'f{fr:04d}.png')
                if os.path.exists(p) and not C.opt('--redo'):
                    continue
                shot(fr / FPS, p)
                print(f'FRAME {fr}', flush=True)


if __name__ == '__main__':
    main()
