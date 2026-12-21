"""Fossil Falls, after level 3: "An Unwelcome Visitor". Katrina Stone on her crag above the
valley; Dr Dissection steps out of a portal behind her; the radiographer is only in the opening
shot, running the jungle path far below.

  blender -b --python anim/visitor3d.py -- --who f|m [--stills 2,30,50] [--frames a-b] [--out frames_uv] [--redo]

Built on the overlook (overlook3d.build: the rigs, faces, hands, the Fossil Falls set), with
Jasper and his props hidden, Katrina (tripo/heroine) added, and the crag and the path
(sets/crag.py) added to the set. Clock, lines and beats: voice/visitor_schedule.json
(visitor_mix.py), from Downloads/Anatomy_Kong_Fossil_Fails_An_Unwelcome_Visitor.docx.

Only the opening shot shows the radiographer close enough to tell which one it is: frames
before OPENING_END are rendered per radiographer (frames_uv/f, frames_uv/m), the rest once
(frames_uv/f), and encode_uv.py splices them.

Spoiler guardrails: the pouch is never opened, nothing glows from it; the bones never move.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'sets'))
import overlook3d as OL                         # noqa: E402
import crag as CR                               # noqa: E402
import jungle as JG                             # noqa: E402
import bpy                                      # noqa: E402
from mathutils import Matrix, Quaternion, Vector    # noqa: E402

J, F, C, faces = OL.J, OL.F, OL.C, OL.faces
OV = OL.OV
WHO = F.WHO
V = C.V
FPS = 24

VOICE = os.path.join(HERE, '..', 'voice')
with open(os.path.join(VOICE, 'visitor_schedule.json'), encoding='utf-8') as f:
    SCHED = json.load(f)
LENGTH, B = SCHED['length'], SCHED['beats']
ROWS = SCHED['lines']
LINES = [(r['start'], r['end'], r['who'], r['text'], r['mood']) for r in ROWS]
with open(os.path.join(VOICE, 'visitor_lipsync.json'), encoding='utf-8') as f:
    SYNC_LINES = json.load(f)
FADES = [(0.0, 1.2, 'in'), (LENGTH - 1.6, LENGTH, 'out')]
O = OL.O
OPENING_END = 17.5                  # the cut from the pullback to behind Katrina
FILM_START = 7.0                    # the finished film starts here (encode_uv.py TRIM): the run-in before is cut
PULL0 = 10.0                        # the tracking shot of the run ends, the rise to Katrina begins
TRACK_SIDE = float(os.environ.get('TRACK_SIDE', '-1'))      # -1: the downhill side of the path
K_HEIGHT = 1.70
faces.MOODS.update({'annoyed': (0, .6, 0), 'angry': (0, 1.0, 0), 'serious': (0, .45, .0), 'sad': (.4, .1, 0)})


def line_at(t, who=None, pad=(.25, .5)):
    for i, (a, b, w, text, mood) in enumerate(LINES):
        if a - pad[0] <= t <= b + pad[1] and (who is None or w == who):
            return i, a, b, w, text, mood
    return None


def line_n(t):
    """The line being spoken (or the last one before t)."""
    n = -1
    for i, l in enumerate(LINES):
        if l[0] - .2 <= t:
            n = i
    return n


# ------------------------------------------------------------------ build
def build():
    S = OL.build()
    C.LINES[:] = LINES
    faces.SYNC = {'f': SYNC_LINES, 'm': SYNC_LINES}
    # Jasper, his props and lights stay out of this one
    for o in [S.jas['arm']] + list(S.jas['arm'].children_recursive) + [S.cane, S.mug] + list(S.rig_j.values()) + \
             list(S.port_rig.values()) + S.spark['obs'] + [S.spark['light']]:
        o.hide_render = True
    S.hidden_always = set([S.jas['arm']] + list(S.jas['arm'].children_recursive) + [S.cane, S.mug])
    # Doc is back
    for o in [S.doc['arm']] + list(S.doc['arm'].children_recursive) + list(S.rig_d.values()):
        o.hide_render = False
    # the crag and the path
    coll = bpy.data.collections['Overlook']
    CR.build(coll, S.ov)
    # plants that would sit in front of a camera or on its lens (found once by uv_clear.py)
    cp = os.path.join(HERE, 'uv_clear.json')
    if os.path.exists(cp):
        with open(cp, encoding='utf-8') as fh:
            for nm in json.load(fh):
                o = bpy.data.objects.get(nm)
                if o is not None:
                    o.hide_render = True
                    o['keep_hidden'] = True
    S.set_obs = list(coll.objects)
    # Katrina
    rig = F.tripo_rig.Rig('heroine', K_HEIGHT)
    S.kat = dict(arm=rig.arm, face={}, expressions={}, rig=rig, who='kat')
    S.kat['face3d'] = faces.Face(rig, 'heroine', 'kat')
    S.kat['hands'] = F.hands.Hands(rig)
    S.rig_k = F.light_rig('Kat', '#fff0dc', '#d8c8ff')
    F.HEAD_FIX.update({'kat': 3.0, 'doc': 4.2})
    F.BLINK_SEED['kat'] = 7
    # the clips: the hero's run, Doc's strolls, nobody else walks
    F.WALKS['hero'] = [(-1.0, OPENING_END, 'Running', lambda: trail_world(0.0), 'all'),
                       (OPENING_END, HERO_GONE, 'Jogging', lambda: trail_world(0.0), 'all')]
    F.WALKS['doc'] = [(B['doc_out'] - .1, B['doc_out'] + 1.3, 'Walking', lambda: doc_spot('portal'), 'all'),
                      (B['to_edge'], B['to_edge'] + 2.6, 'Walking', lambda: doc_spot('out'), 'all'),
                      (B['step_in'] - .1, B['step_in'] + 1.0, 'Walking Backwards', lambda: doc_spot('edge2'), 'legs')]
    F.WALKS['kat'] = [(LINES[35][0] - .1, LINES[35][0] + .6, 'Walking', lambda: K_STAND(), 'legs')]
    F.ACTS.update({'hero': [], 'doc': [], 'kat': []})
    F.GRIP_TIMES.update({
        ('doc', 'R'): [(B['coat'] - .1, B['coat'] + 1.3, 'pinch'), (B['flick'] - .1, B['flick'] + .9, 'point'),
                       (B['bow'] - .2, B['bow'] + 1.6, 'flat')],
        ('doc', 'L'): [(B['coat'] - .1, B['coat'] + 1.3, 'pinch')],
        ('kat', 'R'): [(B['pouch'] - .3, B['pouch_end'] + .2, 'flat'), (B['pouch2'] - .2, B['pouch2_end'] + .1, 'flat')],
        ('kat', 'L'): [],
        ('hero', 'R'): [(-1, 999, 'fist')], ('hero', 'L'): [(-1, 999, 'fist')]})
    F.mixamo_layers = mixamo_layers
    F.OPEN_ARM = {}                              # the opening film's book-reading arm: not here
    F.apply_grips = apply_grips
    S.cam.data.clip_end = 6000
    # the portal: violet light on them and the rock
    pl = S.portal['light']
    pl.data.color = (.62, .3, 1.0)
    pl.data.use_shadow = False
    pl.data.shadow_soft_size = .6
    for o in (S.portal['glow'], S.portal['core']) + tuple(S.portal['rings']):
        o.hide_render = True
    S.hidden_always.update([S.portal['glow'], S.portal['core']] + list(S.portal['rings']))
    print('VISITOR built', len(LINES), 'lines', LENGTH, 's', flush=True)
    return S


# ------------------------------------------------------------------ where things are
_SV = {}


def crag_pt(along, across=0.0):
    return CR.crag_point(_SV['ov'], along, across)


def K_STAND():
    return _SV['k_stand']


def setup_marks(S):
    ov = S.ov
    _SV['ov'] = ov
    f = CR.LOOK.copy()
    s = V(-f.y, f.x, 0)                      # her left, looking out
    _SV['f'], _SV['s'] = f, s
    _SV['k_stand'] = crag_pt(10.0, 0.0)
    _SV['k_step'] = crag_pt(10.0, -.45)      # "Useful?": half a step toward him
    _SV['portal'] = crag_pt(5.6, 2.1)        # behind her, to her left: he appears over her shoulder
    _SV['doc_in'] = crag_pt(6.8, 1.9)        # a step out of it
    _SV['doc_edge'] = crag_pt(11.2, 2.7)     # at the lip beside her
    away = _SV['doc_edge'] - _SV['k_stand']
    away.z = 0
    away.normalize()
    _SV['portal2'] = _SV['doc_edge'] + away * 1.7  # the way out: right behind him as he faces her
    _SV['portal2'].z = _SV['doc_edge'].z
    _SV['hero_len'] = CR.trail_length()


def doc_spot(name):
    return {'portal': _SV['portal'], 'out': _SV['doc_in'], 'edge2': _SV['doc_edge']}[name]


HERO_SPEED = 3.3
HERO_GONE = 26.5                             # into the trees, out of sight


def trail_world(k):
    p, d = CR.trail_at(k)
    gz = CR.path_z(_SV['ov'], p.x, p.y)
    return V(O.x + p.x, O.y + p.y, gz)


RUN_SPEED = 4.6                              # the opening shot: a real run (the Running clip's stride and cadence)


def hero_k(t):
    if t < OPENING_END:                          # from where she is at the film's start, at a run; after the cut,
        d = HERO_SPEED * FILM_START + RUN_SPEED * (t - FILM_START)   # (far off and tiny) the old pace, unchanged
        return min(.98, .04 + d / _SV['hero_len'])
    return min(.98, .04 + HERO_SPEED * max(t, 0.0) / _SV['hero_len'])


# ------------------------------------------------------------------ the clips, minus the opening film's book
def mixamo_layers(ch, values, t):
    who = ch['who']
    free = {s: values.get(f'upper_arm.{s}') == C.REL.get(f'upper_arm.{s}') for s in 'LR'}
    side = lambda n: 'L' if n.startswith('Left') else 'R'
    is_arm = F.is_arm

    def idle_w(n):
        if is_arm(n):
            return 1.0 if free[side(n)] else 0.0
        return 0.0 if n in ('Neck', 'Head') else 1.0

    offset = {'doc': 1.7, 'kat': 3.1}.get(who, 0.0)
    tn = F.STATE.get('tn', t)
    layers = [(F.CLIPS['Breathing Idle'], tn + offset, idle_w)]
    line = F.line_now(who, t)
    if line:
        env = min(1.0, (t - line[0]) / .3, (line[1] - t) / .3)
        amt = .55 if who == 'kat' else 1.0       # she talks with her arms folded: less of the body

        def talk_w(n, env=env):
            if is_arm(n):
                return env if free[side(n)] else 0.0
            return env * .45 * amt if 'Spine' in n else 0.0
        layers.append((F.CLIPS['Talking'], tn - line[0] + (3.0 if who == 'doc' else 9.0), talk_w))
    for a, b, name, start, parts in F.WALKS.get(who, []):
        if a <= t < b + .3:
            env = min(1.0, (t - a) / .2, (b + .3 - t) / .3)
            clip = F.CLIPS[name]
            here, s0 = ch['arm'].location.copy(), start().copy()     # (copies: the marks must keep their height)
            here.z = s0.z = 0
            dist = (here - s0).length
            if who == 'hero':
                dist = hero_k(t) * _SV['hero_len']
            ct = dist / F.mixamo_clip.ground_speed(ch['rig'], clip)

            def walk_w(n, env=env, parts=parts):
                if parts == 'legs' and (is_arm(n) or 'Spine' in n):
                    return 0.0
                return env
            layers.append((clip, ct, walk_w))
    return layers


def apply_grips(ch, values, t):
    hs = ch.get('hands')
    if hs is None or ch.get('small'):
        return
    who = ch['who']
    for s, side in (('L', 'Left'), ('R', 'Right')):
        free = values.get(f'upper_arm.{s}') == C.REL.get(f'upper_arm.{s}')
        if not free or F.GRIP_TIMES.get((who, s)):
            hs.apply(side, F.grip_at(who, s, t))
    bpy.context.view_layer.update()


# ------------------------------------------------------------------ poses
REL = C.REL
# arm gestures are reached with two-bone IK (ik_arms) after the clips: hand targets in the body's frame
#   frame: H hips, Cc chest, sR/sL shoulders, F forward, R her/his right, U up
GEST = {
    # arms folded, sized to her short arms (upper .21, fore .19): elbows in at the ribs, forearms
    # stacked across the chest (right over left), the right hand round the left upper arm, the left
    # tucked in under the right
    'foldR': {'R': (lambda b: _bf(b, .155, -.02, -.075), lambda b: _bf(b, .06, .17, -.11),
                    lambda b: -b['R'] * .8 - b['F'] * .35 - b['U'] * .05)},
    'foldL': {'L': (lambda b: _bf(b, .12, .03, -.12), lambda b: _bf(b, .05, -.16, -.14),
                    lambda b: b['R'] * .8 - b['F'] * .45 - b['U'] * .05)},
    'pouch': {'R': (lambda b: b['H'] + b['R'] * .14 + b['F'] * .13 - b['U'] * .07,
                    lambda b: b['sR'] + b['R'] * .3 - b['U'] * .3 - b['F'] * .35,
                    lambda b: -b['U'] * .85 + b['F'] * .3 - b['R'] * .15)},
    'coat': {'R': (lambda b: b['Cc'] + b['F'] * .14 + b['R'] * .08 + b['U'] * .05,
                   lambda b: b['sR'] + b['R'] * .3 - b['U'] * .4),
             'L': (lambda b: b['Cc'] + b['F'] * .14 - b['R'] * .08 + b['U'] * .05,
                   lambda b: b['sL'] - b['R'] * .3 - b['U'] * .4)},
    'spread': {'R': (lambda b: b['sR'] + b['R'] * .5 + b['F'] * .28 - b['U'] * .02,
                     lambda b: b['sR'] + b['R'] * .2 - b['U'] * .5 - b['F'] * .2),
               'L': (lambda b: b['sL'] - b['R'] * .5 + b['F'] * .28 - b['U'] * .02,
                     lambda b: b['sL'] - b['R'] * .2 - b['U'] * .5 - b['F'] * .2)},
    'surrender': {'R': (lambda b: b['sR'] + b['R'] * .2 + b['F'] * .3 - b['U'] * .04,
                        lambda b: b['sR'] + b['R'] * .3 - b['U'] * .5),
                  'L': (lambda b: b['sL'] - b['R'] * .2 + b['F'] * .3 - b['U'] * .04,
                        lambda b: b['sL'] - b['R'] * .3 - b['U'] * .5)},
    'flick': {'R': (lambda b: b['sR'] + b['R'] * .24 + b['F'] * .34 + b['U'] * .2,
                    lambda b: b['sR'] + b['R'] * .35 - b['U'] * .5)},
    'bow': {'R': (lambda b: b['H'] + b['U'] * .24 + b['F'] * .2 - b['R'] * .04,
                  lambda b: b['sR'] + b['R'] * .35 - b['U'] * .3)},
}
IKW = {'kat': {}, 'doc': {}}


def _bf(b, f, r, u):
    """A point in the body's frame: f forward, r to her right, u up, from the chest."""
    return b['Cc'] + b['F'] * f + b['R'] * r + b['U'] * u
P_ = 'mixamorig:'


def body(ch):
    a = ch['arm']
    pb = a.pose.bones
    mw = a.matrix_world
    g = lambda n: mw @ pb[P_ + n].head
    yaw = a.rotation_euler.z
    F_ = V(math.sin(yaw), -math.cos(yaw), 0)
    sR, sL = g('RightArm'), g('LeftArm')
    R_ = (sR - sL)
    R_.z = 0
    R_.normalize()
    return dict(H=g('Hips'), Cc=g('Spine2'), sR=sR, sL=sL, F=F_, R=R_, U=V(0, 0, 1))


def _turn(pb, head, frm, to, w):
    q = frm.rotation_difference(to)
    q = Quaternion().slerp(q, w)
    M = pb.matrix.copy()
    pb.matrix = Matrix.Translation(head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-head) @ M


def ik_arm(ch, side, target, pole, w, hand_dir=None):
    """Two-bone IK: the upper arm and forearm turned so the wrist reaches `target` (world),
    the elbow bending toward `pole`; w blends from the pose already there."""
    if w <= 1e-3:
        return
    a = ch['arm']
    mi = a.matrix_world.inverted()
    S_ = 'Right' if side == 'R' else 'Left'
    up, lo, hd = (a.pose.bones[P_ + S_ + n] for n in ('Arm', 'ForeArm', 'Hand'))
    bpy.context.view_layer.update()
    sh, el, wr = up.head.copy(), lo.head.copy(), hd.head.copy()
    L1, L2 = (el - sh).length, (wr - el).length
    T, Pp = mi @ target, mi @ pole
    d = T - sh
    reach = min(d.length, (L1 + L2) * .985)
    dn = d.normalized()
    T = sh + dn * reach
    pv = (Pp - sh) - dn * (Pp - sh).dot(dn)          # the elbow: in the plane of shoulder, target and pole
    pv = pv.normalized() if pv.length > 1e-6 else Vector((0, 0, -1))
    ca = (L1 * L1 + reach * reach - L2 * L2) / (2 * L1 * reach)
    ca = max(-1.0, min(1.0, ca))
    E = sh + dn * (L1 * ca) + pv * (L1 * math.sqrt(max(0.0, 1 - ca * ca)))
    _turn(up, sh, (el - sh).normalized(), (E - sh).normalized(), w)
    bpy.context.view_layer.update()
    el2, wr2 = lo.head.copy(), hd.head.copy()
    _turn(lo, el2, (wr2 - el2).normalized(), (T - el2).normalized(), w)
    bpy.context.view_layer.update()
    if hand_dir is not None:
        hd_ = (a.matrix_world.inverted().to_3x3() @ hand_dir).normalized()
        y = hd.matrix.to_3x3().col[1].normalized()
        _turn(hd, hd.head.copy(), y, hd_, w)
        bpy.context.view_layer.update()


def ik_arms(S):
    for who, ch in (('kat', S.kat), ('doc', S.doc)):
        ws = IKW.get(who, {})
        if not any(v > 1e-3 for v in ws.values()):
            continue
        b = body(ch)
        for side in 'RL':
            tw = [(GEST[g][side], w) for g, w in ws.items() if w > 1e-3 and side in GEST[g]]
            if not tw:
                continue
            tot = sum(w for _, w in tw)
            tgt = sum((fn[0](b) * w for fn, w in tw), Vector()) / tot
            pol = sum((fn[1](b) * w for fn, w in tw), Vector()) / tot
            hds = [(fn[2](b), w) for fn, w in tw if len(fn) > 2]
            hdir = sum((d * w for d, w in hds), Vector()) / sum(w for _, w in hds) if hds else None
            ik_arm(ch, side, tgt, pol, min(1.0, tot), hdir)


def kat_state(t):
    """(location, yaw, code pose, lean, mood)"""
    f, s = _SV['f'], _SV['s']
    k = _SV['k_stand']
    loc = k.copy()
    out = C.yaw_to(k, k + f)
    down = C.yaw_to(k, trail_world(hero_k(min(t, HERO_GONE))))
    d_at = doc_pos(t)
    to_doc = C.yaw_to(k, d_at)
    yaw = C.ang_lerp(out, down, .55)
    p = C.merge(REL)
    ik = {'fold': 1.0, 'pouch': 0.0}
    head = [10.0, 0.0, 0.0]                                   # looking down the valley
    lean = 0.0
    # she tilts her head as the hero disappears
    kk = C.take(t, B['tilt'], B['front'] - .6, .6)
    head[1] += 9 * kk
    # the portal behind her: she knows the sound, doesn't turn -- eyes up, chin up
    kk = C.seg(t, B['spark'] + .4, B['spark'] + 1.2)
    head[0] = C.lerp(head[0], 2.0, kk)
    # "Dissection." a quarter turn of the head, no more
    kk = C.take(t, LINES[4][0] - .3, LINES[6][1] + .3, .5)
    head[2] += 18 * kk
    # two-shot onwards: turned toward him, more when she confronts him
    k2 = C.seg(t, LINES[8][0] + 1.4, LINES[8][0] + 2.4)
    yaw = C.ang_lerp(yaw, C.ang_lerp(out, to_doc, .7), k2)
    head[0] = C.lerp(head[0], 0.0, k2)
    # the bones: she looks out across the island
    kk = C.take(t, B['look_out'] - .3, LINES[26][1] + .4, .8)
    yaw = C.ang_lerp(yaw, C.yaw_to(k, k + (f * .3 + s * 1.0)), kk)
    head[0] = C.lerp(head[0], -2.0, kk)
    # she squares her shoulders: arms come down, chest up
    sq = C.seg(t, B['square'], B['square'] + .7)
    ik['fold'] = 1 - sq
    lean -= 4 * C.take(t, B['square'], LINES[31][0], .6)
    # the pouch: her right hand settles over it (closed), held, let go
    kk = C.take(t, B['pouch'] - .2, B['pouch_end'], .45)
    ik['pouch'] = kk
    # "Useful?": half a step toward him
    kk = C.seg(t, LINES[35][0] - .1, LINES[35][0] + .6)
    loc = loc.lerp(_SV['k_step'], kk)
    # alone: where he stood, then back toward the path, then the bones
    if t > B['gone']:
        spot = _SV['portal2']
        yaw = C.ang_lerp(yaw, C.yaw_to(k, spot), C.seg(t, B['gone'], B['gone'] + 1.0) * (1 - C.seg(t, LINES[37][1], LINES[37][1] + 1.2)))
        yaw = C.ang_lerp(yaw, C.ang_lerp(out, down, .4), C.seg(t, LINES[37][1], LINES[37][1] + 1.2))
        kk = C.take(t, B['pouch2'], B['pouch2_end'], .45)
        ik['pouch'] = max(ik['pouch'], kk)
        yaw = C.ang_lerp(yaw, C.yaw_to(k, k + (f * .5 + s * .8)), C.seg(t, B['pouch2_end'], B['pouch2_end'] + 1.5))
    IKW['kat'] = {'foldL': ik['fold'], 'foldR': ik['fold'] * (1 - ik['pouch']), 'pouch': ik['pouch']}
    p['head'] = tuple(head)
    ln = line_at(t, 'kat')
    mood = ln[5] if ln else ('wry' if t < B['spark'] else 'annoyed' if t < B['gone'] else 'serious')
    return loc, yaw, p, lean, mood


def doc_pos(t):
    if t < B['doc_out']:
        return _SV['portal']
    if t < B['to_edge']:
        return _SV['portal'].lerp(_SV['doc_in'], C.ease(C.seg(t, B['doc_out'], B['doc_out'] + 1.3)))
    if t < B['step_in']:
        return _SV['doc_in'].lerp(_SV['doc_edge'], C.ease(C.seg(t, B['to_edge'], B['to_edge'] + 2.6)))
    return _SV['doc_edge'].lerp(_SV['portal2'], C.seg(t, B['step_in'], B['step_in'] + 1.0) * .8)


def doc_state(t):
    f, s = _SV['f'], _SV['s']
    loc = doc_pos(t)
    k = _SV['k_stand']
    to_k = C.yaw_to(loc, k)
    out = C.yaw_to(loc, loc + f)
    if t < B['to_edge']:
        yaw = C.yaw_to(_SV['portal'], _SV['doc_in'])
        yaw = C.ang_lerp(yaw, C.ang_lerp(to_k, out, .5), C.seg(t, B['coat'] + 1.2, B['coat'] + 2.0))
    elif t < B['to_edge'] + 2.6:
        yaw = C.yaw_to(_SV['doc_in'], _SV['doc_edge'])
        yaw = C.ang_lerp(yaw, out, C.seg(t, B['to_edge'] + 2.0, B['to_edge'] + 2.8))
    else:
        yaw = out
    p = C.merge(REL)
    head = [14.0 if B['to_edge'] + 2 < t < LINES[8][0] else 4.0, 0, 0]
    # he turns to her once she asks him something; looks down the valley again for "our young friend"
    k2 = C.seg(t, LINES[8][0] + 1.2, LINES[8][0] + 2.2) * (1 - C.take(t, B['doc_close'] - .3, LINES[16][1], .8))
    if t >= B['to_edge'] + 2.6:
        yaw = C.ang_lerp(out, to_k, .8 * k2)
        head[0] = C.lerp(16.0, 4.0, k2)
    if t > B['open2'] - .6:
        yaw = to_k
        head[0] = 2.0
    lean = 0.0
    ik = {}
    # out of the portal: the coat straightened; arms out at the view; hands up, "very well"
    ik['coat'] = C.take(t, B['coat'], B['coat'] + 1.1, .3)
    ik['spread'] = C.take(t, LINES[3][0] + .4, LINES[3][0] + 3.4, .5)
    ik['surrender'] = C.take(t, LINES[29][0] + .2, LINES[29][0] + 2.0, .4)
    # the flick, the bow
    ik['flick'] = C.take(t, B['flick'] - .25, B['flick'] + .7, .25)
    kk = C.take(t, B['bow'] - .3, B['bow'] + 1.0, .35)
    ik['bow'] = kk
    lean += 46 * kk                                  # a theatrical little bow
    IKW['doc'] = ik
    p['head'] = tuple(head)
    ln = line_at(t, 'doc')
    mood = ln[5] if ln else ('amused' if t < B['half_smile'] else 'calculating')
    return loc, yaw, p, lean, mood


def hero_state(t):
    k = hero_k(t)
    loc = trail_world(k)
    p, d = CR.trail_at(min(.99, k + .01))
    yaw = C.yaw_to(loc, loc + d)
    return loc, yaw, C.merge(REL, {'head': (-4, 0, 0)}), 'determined'


def pose_chars(S, t):
    h, d, k = S.hero, S.doc, S.kat
    leans = {}
    if t < HERO_GONE + .5:
        loc, yaw, p, mood = hero_state(t)
        F.place(h, loc, yaw)
        F.pose(h, p)
        F.face(h, 'hero', t, mood)
    loc, yaw, p, lean, mood = doc_state(t)
    F.place(d, loc, yaw)
    F.pose(d, p)
    F.face(d, 'doc', t, mood)
    leans['doc'] = lean
    loc, yaw, p, lean, mood = kat_state(t)
    F.place(k, loc, yaw)
    F.pose(k, p)
    F.face(k, 'kat', t, mood)
    leans['kat'] = lean
    return leans


def gather(S, t):
    acc = {}
    for dt, w in F.KERNEL:
        st = min(max(t + dt, 0.0), LENGTH)
        F.STATE['t'] = F.STATE['tn'] = st
        F.STATE['rec'] = {}
        pose_chars(S, st)
        for who, qs in F.STATE['rec'].items():
            acc.setdefault(who, []).append((w, qs))
    F.STATE['rec'] = None
    F.STATE['acc'] = acc


# ------------------------------------------------------------------ the portal
def portal_k(t):
    """(scale x, scale z, light 0..1, where) -- the first portal (in) and the second (out)."""
    if t < B['spark'] - .05:
        return None
    if t < B['seal'] + .6:
        grow = C.seg(t, B['spark'], B['open'])
        grow = C.ease(grow) ** 1.4
        shut = C.seg(t, B['seal'] - .1, B['seal'] + .35)
        sx = max(.04, 1.12 * grow * (1 - shut))
        sz = max(.04, 1.12 * grow * (1 - shut ** 3))
        flash = math.exp(-((t - B['seal'] - .35) / .12) ** 2)
        return sx, sz, (grow * (1 - shut)) + 1.6 * flash, 'portal'
    if B['open2'] - .05 <= t < B['gone'] + .3:
        grow = C.ease(C.seg(t, B['open2'], B['open2'] + 1.0))
        shut = C.seg(t, B['close2'], B['close2'] + .4)           # to a slit, a flash, gone
        sx = max(.03, 1.12 * grow * (1 - shut))
        sz = 1.12 * grow * (1 - C.seg(t, B['close2'] + .35, B['close2'] + .5))
        flash = math.exp(-((t - B['close2'] - .42) / .1) ** 2)
        if sz < .03:
            return None
        return sx, sz, grow * (1 - shut) + 1.8 * flash, 'portal2'
    return None


def place_portal(S, t):
    pr = S.portal
    k = portal_k(t)
    if k is None:
        pr['root'].scale = (.001, .001, .001)
        pr['light'].data.energy = 0.0
        S.portal3d.update(t)
        return
    sx, sz, li, where = k
    c = _SV[where]
    face = _SV['k_stand'] if where == 'portal' else _SV['doc_edge']
    pr['root'].location = c + V(0, 0, 1.18 * sz)
    pr['root'].rotation_euler = (0, 0, math.radians(C.yaw_to(c, face)))
    pr['root'].scale = (sx, sx, sz)
    pr['light'].location = c + V(0, 0, 1.3) + (face - c).normalized() * .5
    pr['light'].data.energy = 900.0 * li
    pr['light'].hide_render = False
    S.portal_w.default_value = t * .55
    S.portal3d.update(t)


def doc_visible(t):
    return B['doc_out'] - .25 <= t < B['close2'] + .1


# ------------------------------------------------------------------ camera
def headw(ch, up=0.0):
    return ch['rig'].world('head') + V(0, 0, .08 + up)


def bez(a, b, c, d, k):
    u = 1 - k
    return a * u ** 3 + b * 3 * u * u * k + c * 3 * u * k * k + d * k ** 3


def camera(S, t):
    f, s = _SV['f'], _SV['s']
    kh, dh = headw(S.kat, -.1), headw(S.doc, -.12)
    k0 = _SV['k_stand']
    dk = S.doc['arm'].location.copy()
    set_ = C.set_cam
    if t < OPENING_END:                              # shot 1: behind the runner, then the long pull back and up to her
        # The film starts at FILM_START (the old run-in behind her is cut): a low tracking shot from
        # ahead and to the side, so the run reads, then the rise up and away to Katrina.
        hp = S.hero['arm'].location.copy()
        _, d = CR.trail_at(min(.99, hero_k(t) + .01))
        d = V(d.x, d.y, 0).normalized()
        r = V(d.y, -d.x, 0)
        far = O + V(-58, 342, 14)                    # high over the valley floor, across from the crag
        sd = TRACK_SIDE * (-1 if r.dot(far - hp) > 0 else 1)      # the side away from where the camera goes
        lead = C.lerp(3.4, 1.2, C.ease(C.seg(t, FILM_START, PULL0)))  # she runs up past the lens
        near = hp + d * lead + r * sd * 3.3 + V(0, 0, 1.05)
        ctrl1 = near + V(0, 0, 9) - d * 4
        ctrl2 = far + V(-10, -40, 30)
        k = C.seg(t, PULL0, B['pull1'])
        k = k * k * (3 - 2 * k)
        pos = bez(near, ctrl1, ctrl2, far, k)
        aim = hp + V(0, 0, .95) + d * .4
        aim = aim.lerp(k0 + V(0, 0, 1.2), C.ease(C.seg(t, PULL0 + 1.2, B['pull1'])))
        pos = pos + (k0 - far).normalized() * 3.0 * C.seg(t, B['pull1'], OPENING_END)     # a last slow drift in
        gz = max(CR.path_z(S.ov, pos.x + dx - O.x, pos.y + dy - O.y) for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        pos.z = max(pos.z, gz + 1.0)                 # never into the slope beside the path
        set_(S, pos, aim, C.lerp(32, 70, C.ease(C.seg(t, PULL0 + 1.6, B['pull1']))))
        return
    if t < B['front']:                               # shot 2: behind her, waist up, the island and the path beyond
        k = C.seg(t, OPENING_END, B['front'])
        tgt = trail_world(hero_k(min(t, HERO_GONE)))
        dirn = (tgt - k0).normalized()
        flat = V(dirn.x, dirn.y, 0).normalized()
        side = V(-flat.y, flat.x, 0)
        set_(S, k0 - flat * C.lerp(1.55, 1.3, k) + side * .42 + V(0, 0, 1.6), k0 + flat * 22 + V(0, 0, -4.0), 38)
        return
    n = line_n(t)
    if t < B['two_shot']:                            # shot 3: her face; the tear opens behind her; he steps out
        k = C.seg(t, B['front'], B['two_shot'])
        cam = k0 + f * 2.5 - s * .45 + V(0, 0, 1.48)
        aim = kh.lerp(_SV['portal'] + V(0, 0, 1.3), C.seg(t, B['spark'] - .3, B['doc_out'] + 1.4) * .4)
        set_(S, cam, aim, C.lerp(36, 33, k))
        return
    # inserts
    if B['pouch'] - .15 <= t < B['pouch_end'] + .45:
        b = body(S.kat)
        hip = b['H'] + b['R'] * .14 + b['F'] * .12 - b['U'] * .06
        set_(S, hip + b['F'] * 1.05 + b['R'] * .45 + V(0, 0, .22), hip, 45)
        return
    if B['bones'] <= t < B['bones_end']:            # the resting giant, far off
        skull = O + OV.SKULL_C + V(0, 0, -10)
        k = C.seg(t, B['bones'], B['bones_end'])
        cam = k0 + V(0, 0, 3.0) + (skull - k0).normalized() * C.lerp(0, 8, k)
        set_(S, cam, skull.lerp(O + V(-40, 420, -40), .35), 42)
        return
    if B['pouch2'] - .1 <= t < B['pouch2_end'] + .4:
        set_(S, k0 + f * 2.4 + s * .9 + V(0, 0, 1.15), k0 + V(0, 0, .95), 38)
        return
    if t >= B['wide']:                              # behind her, wide: a silhouette against Fossil Falls
        # then up and back over her left shoulder: the trail off the crag, through the jungle and
        # under the ribs, to the skull's eye -- the way on
        k = C.ease(C.seg(t, B['wide'], LENGTH - .4))
        look = (f * .6 + s * .55).normalized()
        p0, a0 = k0 - look * 6.5 + V(0, 0, 2.2), k0 + look * 40 + V(0, 0, -8)
        p1 = k0 + V(-14, -16, 26)
        a1 = k0.lerp(O + V(*JG.ROUTE_CTRL[-2][:2], 0), .28) + V(0, 0, -30)
        set_(S, p0.lerp(p1, k), a0.lerp(a1, k), C.lerp(30, 18, k))
        return
    if B['gone'] <= t < B['wide']:                  # alone: on her
        set_(S, k0 + f * 2.2 - s * .3 + V(0, 0, 1.5), kh, 40)
        return
    # the conversation: two-shot, singles over the shoulder
    to_d = (dk - k0)
    to_d.z = 0
    to_d.normalize()
    perp = V(-to_d.y, to_d.x, 0)
    if perp.dot(f) < 0:
        perp = -perp                                 # the valley side of the line between them
    if (B['two_shot'] <= t < LINES[8][0] + .2) or (B['square'] <= t < LINES[31][0]) or (B['flick'] - .6 <= t < LINES[33][0]) \
            or (B['bow'] - .4 <= t < B['gone']):
        # two-shot, Katrina foregrounded: from behind her shoulder, the valley on one side
        set_(S, k0 - to_d * 1.7 + perp * 1.0 + V(0, 0, 1.55), dh.lerp(kh, .25), 32)
        return
    if B['doc_close'] <= t < LINES[16][1] + .3:     # drifting closer to him as he peers down the valley
        k = C.seg(t, B['doc_close'], LINES[16][1])
        fd = f
        set_(S, dk + fd * C.lerp(2.4, 1.6, k) - to_d * .6 + V(0, 0, 1.6), dh, C.lerp(38, 44, k))
        return
    who = LINES[n][2] if n >= 0 else 'kat'
    if n in (21,):                                   # "No." -- tight on her
        set_(S, k0 - to_d * -1.3 + perp * .35 + V(0, 0, 1.52), kh, 58)
        return
    if who == 'kat':                                 # over his shoulder onto her
        set_(S, dk - (-to_d) * -.0 + to_d * .0 - (k0 - dk).normalized() * 1.15 + perp * .42 + V(0, 0, 1.68), kh, 44)
    else:                                            # over her shoulder onto him
        set_(S, k0 - to_d * 1.1 + perp * .42 + V(0, 0, 1.52), dh, 44)


# ------------------------------------------------------------------ lights and the per-frame setup
def lights(S, t):
    cam = S.cam.location
    for ch, rig, key in ((S.hero, S.rig_h, 5.0), (S.doc, S.rig_d, 7.0), (S.kat, S.rig_k, 7.0)):
        F.aim_rig(rig, ch['rig'].world('head'), cam.copy(), key)
        far = (ch['rig'].world('head') - cam).length > 25
        for o in rig.values():
            o.hide_render = far
    for o in S.rig_j.values():
        o.hide_render = True


def feet_down(S, chs):
    """The poses keep the feet at z 0: lift each onto the ground under it (crag top or path)."""
    for ch in chs:
        a = ch['arm']
        p = a.location
        ob = S.ov['path_obs'][0] if ch is S.hero else S.ov['crag_top']
        mi = ob.matrix_world.inverted()
        ok, loc, n, i = ob.ray_cast(mi @ V(p.x, p.y, 400.0), mi.to_3x3() @ V(0, 0, -1))
        if ok:
            a.location.z += (ob.matrix_world @ loc).z


_REST = {}
DRIFT = []


def reset_poses(S):
    """Every frame starts from the pose as built, as a fresh Blender would: the IK writes bone
    matrices outright, and over a long run that built up (Katrina's hand swelled by the end)."""
    worst = 0.0
    for ch in (S.hero, S.doc, S.kat):
        a = ch['arm']
        rest = _REST.setdefault(a.name, {pb.name: pb.matrix_basis.copy() for pb in a.pose.bones})
        for pb in a.pose.bones:
            r = rest[pb.name]
            if DRIFT is not None:
                worst = max(worst, max(abs(x - y) for x, y in zip(pb.matrix_basis.to_scale(), r.to_scale())))
            pb.matrix_basis = r
    DRIFT.append(worst)


def apply(S, t):
    F.SMOOTH = False
    reset_poses(S)
    with J.SceneClock():
        F.STATE['acc'] = {}
        gather(S, t)
        F.STATE['t'] = F.STATE['tn'] = t
        F.STATE['rec'] = None
        leans = pose_chars(S, t)
        J.bend(S.doc['rig'], leans['doc'], bones=('Spine', 'Spine1', 'Spine2', 'Neck'))
        J.bend(S.kat['rig'], leans['kat'])
        F.STATE['acc'] = {}
    bpy.context.view_layer.update()
    feet_down(S, (S.hero, S.doc, S.kat))
    bpy.context.view_layer.update()
    kat_state(t)                                     # (the gesture weights for this exact moment)
    doc_state(t)
    ik_arms(S)
    for o in [S.hero['arm']] + list(S.hero['arm'].children_recursive):
        o.hide_render = t >= HERO_GONE
    dv = doc_visible(t)
    for o in [S.doc['arm']] + list(S.doc['arm'].children_recursive):
        o.hide_render = not dv
    place_portal(S, t)
    OV.flow(S.ov, t)
    camera(S, t)
    lights(S, t)
    for o in S.hidden_always:
        o.hide_render = True
    bpy.context.view_layer.update()


def render(S, t, path):
    apply(S, t)
    sc = bpy.context.scene
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def main():
    S = build()
    setup_marks(S)
    OL.set_world_visible(S, True)
    for o in S.hidden_always:
        o.hide_render = True
    if C.opt('--half'):
        bpy.context.scene.render.resolution_percentage = 50
    if C.val('--stills'):
        out = os.path.join(HERE, 'stills_uv', WHO)
        os.makedirs(out, exist_ok=True)
        for s in C.val('--stills').split(','):
            t = float(s)
            render(S, t, os.path.join(out, f't{t:06.2f}.png'))
            print(f'STILL {t}', flush=True)
    if C.val('--frames'):
        spans = [tuple(int(x) for x in r.split('-')) for r in C.val('--frames').split(',')]
        out = os.path.join(HERE, C.val('--out') or 'frames_uv', WHO)
        os.makedirs(out, exist_ok=True)
        for a, b in spans:
            for fr in range(a, b + 1):
                p = os.path.join(out, f'f{fr:04d}.png')
                if os.path.exists(p) and not C.opt('--redo'):
                    continue
                render(S, fr / FPS, p)
                print(f'FRAME {fr}', flush=True)


if __name__ == '__main__':
    main()
