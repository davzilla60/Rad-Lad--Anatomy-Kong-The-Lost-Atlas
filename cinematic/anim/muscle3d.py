"""World 2's opening film, "What's in a Name?": Jasper meets the radiographer inside the Tendon Gate of Muscle Mayhem.

  blender -b --python anim/muscle3d.py -- --who f [--stills 2,30] [--frames a-b,c-d] [--half] [--step n] [--out dir] [--redo]

The set is sets/muscle.py, the board sets/chalkboard.py (chalk: sets/chalk_art.py). Clock, lines and beats:
voice/muscle_schedule.json (muscle_mix.py). Rigs, faces, stick and mug are the earlier Jasper films'; her mouth is
lib/talk_mouth.py. Stills go to anim/stills_m1/, frames to anim/frames_m1/.
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ('.', '../sets', '../lib'):
    sys.path.insert(0, os.path.join(HERE, d))
if '--mixamo' not in sys.argv:
    sys.argv.append('--mixamo')
import visitor3d as VV                              # noqa: E402  (arm IK)
import overlook3d as OF                             # noqa: E402  (his stick hand: arm_to)
import muscle as MU                                 # noqa: E402
import chalkboard as CB                             # noqa: E402
import talk_mouth                                   # noqa: E402
import bpy                                          # noqa: E402
from mathutils import Vector                        # noqa: E402

F, J, C, faces = VV.F, VV.J, VV.C, VV.faces
V, seg, take, lerp = C.V, C.seg, C.take, C.lerp
FPS = 24
VOICE = os.path.join(HERE, '..', 'voice')
with open(os.path.join(VOICE, 'muscle_schedule.json'), encoding='utf-8') as f:
    SCHED = json.load(f)
LENGTH, B, W = SCHED['length'], SCHED['beats'], SCHED['words']
LINES = [(r['start'], r['end'], r['who'], r['text'], r['mood']) for r in SCHED['lines']]
B['look_back'] = LINES[16][0] - .15                  # he turns back to her as he says it
S_, E_ = [l[0] for l in LINES], [l[1] for l in LINES]
with open(os.path.join(VOICE, 'muscle_lipsync.json'), encoding='utf-8') as f:
    SYNC = json.load(f)
O = V(900.0, 0.0, 0.0)
BOARD = V(0, 3.0, 0)
BRIDGE = V(-4, 35, -1)
GATE = V(-.1, -5, 0)
IKW = {'hero': {}, 'jasper': {}}

# (from, to, points, how much the walk turns the body the way it goes)
LEGS = {
    'hero': [(1.6, B['stop'], [(-.3, -11.6), (-.15, -6.5), (-.35, -2.5), (-.75, .1)], 1.0),
             (B['pop'] + .15, B['pop'] + 1.35, [(-.75, .1), (-1.75, .55)], .35),
             (E_[18] - .6, B['walk_end'] + .4, [(-1.75, .55), (1.0, .35), (5, 1.0), (12.1, 1.5)], 1.0)],
    'jasper': [(B['step'], B['jstop'], [(.25, -3.5), (.5, -1.7), (.95, .35)], 1.0),
               (B['aside'], B['aside_end'], [(.95, .35), (1.95, 1.55)], .55),
               (B['go'], B['walk_end'] + .4, [(1.95, 1.55), (4, 1.05), (8, 1.35), (14.4, 1.6)], 1.0)]}


def line_n(t):
    n = -1
    for i, l in enumerate(LINES):
        if l[0] - .2 <= t:
            n = i
    return n


def line_at(t, who):
    for l in LINES:
        if l[2] == who and l[0] - .2 <= t <= l[1] + .4:
            return l
    return None


# ------------------------------------------------------------------ where they are
_LEG = {}


def leg_at(who, i, t):
    """(place, heading, metres gone, walking 0..1) on leg i."""
    t0, t1, pts, turn = LEGS[who][i]
    if (who, i) not in _LEG:
        import akcore as ak
        P = [q[0] for q in ak.catmull([V(*p, 0) for p in pts], 20)]
        c = [0.0]
        for a, b in zip(P, P[1:]):
            c.append(c[-1] + (b - a).length)
        _LEG[who, i] = P, c
    P, c = _LEG[who, i]
    T, r = t1 - t0, min(.6, (t1 - t0) * .3)                                   # an even pace, eased at both ends
    u = min(max(t - t0, 0), T)
    d = u * u / (2 * r) if u < r else u - r / 2 if u < T - r else T - r - (T - u) ** 2 / (2 * r)
    d *= c[-1] / (T - r)
    k = next((j for j in range(1, len(c)) if c[j] >= d - 1e-9), len(c) - 1)
    w = (d - c[k - 1]) / max(c[k] - c[k - 1], 1e-9)
    a, b = P[max(0, k - 3)], P[min(len(P) - 1, k + 3)]
    return P[k - 1].lerp(P[k], w), C.yaw_to(a, b), d, min(1.0, u / .35, (T - u) / .35) if 0 < u < T else 0.0


def where(who, t):
    """(place, heading, metres, walking, how far it turns the body)"""
    out = None
    for i, (t0, t1, pts, turn) in enumerate(LEGS[who]):
        if t >= t0 or out is None:
            p, h, d, w = leg_at(who, i, t)
            out = p, h, d + i * .4, w, turn
    return out


def look_keys(who):
    j, h = (lambda t: where('jasper', t)[0]), (lambda t: where('hero', t)[0])
    fix = lambda *p: (lambda t: V(*p))
    if who == 'hero':
        return [(0, fix(-.4, 20, 0), .1), (B['turn'], fix(.0, -6, 0), 1.0), (S_[0] + .8, j, .8), (B['look'], fix(-1.5, 20, 0), .9), (E_[5] - .5, j, .8), (B['sweep'] + .5, lambda t: BRIDGE, .9), (B['sweep_end'] - .3, j, .9),
                (B['knock2'], fix(.3, 3, 0), .5), (B['open'] + .4, fix(.9, 2.5, 0), .8), (S_[13] - .3, j, .4), (B['look_board'], fix(.6, 2.8, 0), .8), (B['look_back'] + .3, j, .6), (B['flick'], fix(.4, 2.9, 0), .5),
                (B['gone'] + .4, j, .7)]
    return [(0, h, .1), (B['sweep'] - .1, lambda t: BRIDGE + V(6, 0, 0), .8), (B['sweep_end'] - .2, h, .8), (S_[8] + 4, lambda t: h(t) + V(.5, -1.0, 0), 1.2), (B['aside_end'] - .2, fix(-1.3, -.3, 0), .7),
            (S_[13], fix(-.9, 1.2, 0), .5), (B['stop_talk'], h, .25), (B['look_board'], fix(-.6, 3.6, 0), .6), (B['look_back'], h, .6), (B['flick'] - .2, fix(-.6, 1.6, 0), .5), (B['gone'] + .2, h, .6)]


def yaw_of(who, t):
    loc, head, _, walk, turn = where(who, t)
    y = None
    for t0, at, d in look_keys(who):
        if y is not None and t < t0:
            break
        a = C.yaw_to(loc, at(t))
        y = a if y is None else C.ang_lerp(y, a, seg(t, t0, t0 + d))
    k = 0.0
    for t0, t1, _, tn in LEGS[who]:
        k = max(k, tn * take(t, t0 - .25, t1 - .15, .5))
    return C.ang_lerp(y, head, k)


# ------------------------------------------------------------------ build
def build():
    S = J.build()
    C.LINES[:] = LINES
    faces.SYNC = {'f': SYNC, 'm': SYNC}
    faces.MOODS.update({'delight': (.75, 0, 1.0), 'awe': (.9, 0, .45), 'cross': (0, .8, 0)})
    keep = {S.cane, S.mug, S.cam}
    for ch in (S.hero, S.jas):
        keep.add(ch['arm'])
        keep.update(ch['arm'].children_recursive)
    for lr in (S.rig_h, S.rig_j):
        keep.update(lr.values())
    for o in bpy.context.scene.objects:
        if o not in keep:
            o.hide_render = True
    coll = bpy.data.collections.new('MuscleMayhem')
    bpy.context.scene.collection.children.link(coll)
    S.mu = MU.build(coll, O)
    S.bd = CB.build(coll, O + BOARD, 0.0)
    S.ground_bvh = S.mu['ridge']
    talk_mouth.upgrade(S.hero['face3d'], S.hero['rig'], 'radiographer_f')
    for who in ('hero', 'jasper'):
        F.WALKS[who], F.ACTS[who] = [], []
    F.GRIP_TIMES.update({('jasper', 'R'): [(-1, 999, 'fist')], ('jasper', 'L'): [], ('hero', 'R'): [(S_[15] - .3, E_[15] + .5, 'fist')], ('hero', 'L'): [(S_[15] - .3, E_[15] + .5, 'fist')]})
    F.mixamo_layers = layers
    F.apply_grips = VV.apply_grips
    F.OPEN_ARM = {}
    F.HEAD_FIX['jasper'] = 3.0
    for lr, key in ((S.rig_h, '#dde6ff'), (S.rig_j, '#fff6ea')):                   # the air is warm enough
        lr['Key'].data.color = F.ak.lin(key)[:3]
        lr['Fill'].data.color = F.ak.lin('#e8ecff')[:3]
    li = bpy.data.lights.new('MagicLight', 'POINT')
    li.color, li.energy, li.shadow_soft_size = (1.0, .72, .28), 0.0, .15
    S.magic, S.no_jas = bpy.data.objects.new('MagicLight', li), False
    coll.objects.link(S.magic)
    S.puffs = [puffs(coll, i) for i in range(3)]
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    S.cam.data.clip_start, S.cam.data.clip_end = .05, 5000
    print('MUSCLE film built', len(LINES), 'lines', LENGTH, 's', flush=True)
    return S


def puffs(coll, i):
    """A comic little cloud of chalk dust."""
    m = MU.OV.mat_soft(f'Dust{i}', '#fff6e4', 0.0, 1.15)
    fall = next(n for n in m.node_tree.nodes if n.type == 'MAP_RANGE')
    r = random.Random(i)
    obs = []
    for k in range(16):
        a = k / 16 * 6.283 + r.uniform(-.2, .2)
        o = MU.OV.card(f'Dust{i}_{k}', coll, 1, 1, m, V(0, 0, 0))
        o.hide_render = True
        q = (.15 + .3 * r.random()) if k % 3 == 0 else r.uniform(.6, 1.1)
        obs.append((o, V(math.cos(a) * q, r.uniform(-.5, .1), math.sin(a) * q * .9), r.uniform(.7, 1.2)))
    return fall, obs


def puff(S, i, at, u, size):
    fall, obs = S.puffs[i]
    on = 0 < u < 1
    fall.inputs['To Max'].default_value = .85 * (1 - u) ** 1.3 if on else 0
    e = 1 - (1 - min(max(u, 0), 1)) ** 3
    for o, d, r in obs:
        o.hide_render = not on
        if on:
            o.location = at + d * size * e + V(0, 0, .15 * u * size)
            to = S.cam.location - o.location
            o.rotation_euler = to.to_track_quat('-Y', 'Z').to_euler()
            o.scale = (size * r * (.45 + .6 * e),) * 3


# ------------------------------------------------------------------ clips
def layers(ch, values, t):
    who = ch['who']
    tn = F.STATE.get('tn', t)
    is_arm = F.is_arm
    stick = lambda n: who == 'jasper' and is_arm(n) and n.startswith('Right')
    out = [(F.CLIPS['Breathing Idle'], tn + {'jasper': 2.3}.get(who, 0), lambda n: 0.0 if n in ('Neck', 'Head') or stick(n) else 1.0)]
    l = next((l for l in LINES if l[2] == who and l[0] <= t <= l[1]), None)
    if l:
        env = min(1.0, (t - l[0]) / .3, (l[1] - t) / .3)
        amt = .9 if who == 'jasper' else .7
        out.append((F.CLIPS['Talking'], tn - l[0] + 5.0 + 3.3 * LINES.index(l), lambda n: 0.0 if stick(n) else env * amt if is_arm(n) else env * .4 * amt if 'Spine' in n else 0.0))
    _, _, d, w, _ = where(who, t)
    if w > 0:
        clip = F.CLIPS['Walking']
        out.append((clip, d / F.mixamo_clip.ground_speed(ch['rig'], clip), lambda n: 0.0 if stick(n) else w))
    return out


# ------------------------------------------------------------------ gestures
_bf = VV._bf
GEST = {
    'show': {'L': (lambda b: b['sL'] + b['F'] * .24 - b['R'] * .20 - b['U'] * .10, lambda b: b['sL'] - b['R'] * .5 - b['U'] * .6, lambda b: b['F'] * .5 - b['R'] * .6 + b['U'] * .5)},
    'secret': {'L': (lambda b: b['sL'] + b['F'] * .25 - b['R'] * .10 + b['U'] * .02, lambda b: b['sL'] - b['R'] * .5 - b['U'] * .7, lambda b: b['U'] + b['F'] * .25)},
    'finger': {'L': (lambda b: b['sL'] + b['F'] * .29 - b['R'] * .16 - b['U'] * .05, lambda b: b['sL'] - b['R'] * .4 - b['U'] * .7, lambda b: b['U'])},
    'hips': {'R': (lambda b: b['H'] + b['R'] * .185 + b['U'] * .10 - b['F'] * .01, lambda b: b['sR'] + b['R'] * .9 - b['U'] * .25 - b['F'] * .35, lambda b: -b['R'] * .45 - b['U'] * .75 + b['F'] * .45),
             'L': (lambda b: b['H'] - b['R'] * .185 + b['U'] * .10 - b['F'] * .01, lambda b: b['sL'] - b['R'] * .9 - b['U'] * .25 - b['F'] * .35, lambda b: b['R'] * .45 - b['U'] * .75 + b['F'] * .45)},
    'shrug': {'R': (lambda b: b['sR'] + b['F'] * .20 + b['R'] * .20 - b['U'] * .24, lambda b: b['sR'] + b['R'] * .4 - b['U'] * .8, lambda b: b['F'] * .5 + b['R'] * .7),
              'L': (lambda b: b['sL'] + b['F'] * .20 - b['R'] * .20 - b['U'] * .24, lambda b: b['sL'] - b['R'] * .4 - b['U'] * .8, lambda b: b['F'] * .5 - b['R'] * .7)},
    'stop': {'R': (lambda b: b['sR'] + b['F'] * .34 - b['U'] * .10, lambda b: b['sR'] + b['R'] * .4 - b['U'] * .7, lambda b: b['U'] * .9 + b['F'] * .3)},
    'fists': {'R': (lambda b: b['H'] + b['R'] * .25 - b['F'] * .06 + b['U'] * .02, lambda b: b['sR'] + b['R'] * .4 - b['F'] * .6 - b['U'] * .4, lambda b: -b['U']),
              'L': (lambda b: b['H'] - b['R'] * .25 - b['F'] * .06 + b['U'] * .02, lambda b: b['sL'] - b['R'] * .4 - b['F'] * .6 - b['U'] * .4, lambda b: -b['U'])},
    'reach': {'R': (lambda b: b['sR'] + b['F'] * .38 - b['U'] * .08, lambda b: b['sR'] + b['R'] * .3 - b['U'] * .7, lambda b: b['F'] + b['U'] * .35)},
}


def ik_arms(S):
    for who, ch in (('hero', S.hero), ('jasper', S.jas)):
        ws = {g: w for g, w in IKW[who].items() if w > 1e-3}
        if not ws:
            continue
        b = VV.body(ch)
        for side in 'RL':
            tw = [(GEST[g][side], w) for g, w in ws.items() if side in GEST[g]]
            if not tw:
                continue
            tot = sum(w for _, w in tw)
            vec = lambda i: sum((fn[i](b) * w for fn, w in tw), Vector()) / tot
            VV.ik_arm(ch, side, vec(0), vec(1), min(1.0, tot), vec(2))


# what his stick points at on the board as he says it (chalk_art's pixels)
SPOTS = [(W['maximus'] - .15, (420, 225)), (W['minimus'] - .15, (340, 325)), (W['medialis'] - .15, (400, 470)), (W['lateralis'] - .15, (400, 570)), (W['rectus'] - .15, (1900, 235)), (W['longus'] - .15, (1880, 345)),
         (W['brevis'] - .15, (1850, 470)), (W['biceps'] - .15, (300, 735)), (W['triceps'] - .1, (700, 735)), (W['flexor'] - .1, (1150, 850)), (W['extensor'] - .1, (1500, 850)), (W['sternocleidomastoid'] - .1, (1900, 640)),
         (W['sternocleidomastoid'] + 1.4, (1850, 960)), (W['sternocleidomastoid'] + 2.4, (1960, 1260)), (W['attachments'] + .1, (1880, 1440)), (S_[14] + .3, (1500, 1700)), (W['fibre orientation'], (1300, 1750)), (W['origin'], (1450, 2000)),
         (W['insertion'], (2000, 2000))]


def aim_at(t):
    """(world point his stick points to, how much it points)"""
    k = take(t, B['sweep'], B['sweep_end'], .6)
    if k > 0:
        a = (t - B['sweep']) / (B['sweep_end'] - B['sweep'])
        return O + V(lerp(14, -7, C.ease(min(1, a * 1.7))), 34, 3.0 + 1.5 * seg(t, B['bridge'], B['bridge'] + 1.8)), k
    k = take(t, SPOTS[0][0] - .3, B['stop_talk'] + .3, .4)
    if k > 0:
        p = CB.word_at(S_BD, *SPOTS[0][1])
        for i, (t0, xy) in enumerate(SPOTS):
            if t >= t0:
                p = p.lerp(CB.word_at(S_BD, *xy), seg(t, t0, t0 + .30))
        jig = .035 * seg(t, W['triceps'], W['sternocleidomastoid'])
        p = p + V(math.sin(t * 11) * jig, 0, math.sin(t * 8.3) * jig)
        # between the slow ones he drops it a little and turns to her
        rest = 0.0
        for a, b in zip(SPOTS[:6], SPOTS[1:7]):
            rest = max(rest, take(t, a[0] + 1.25, b[0] - .05, .3))
        return p, k * (1 - .75 * rest)
    k = take(t, B['flick'] - .15, B['flick'] + 1.3, .28)
    if k > 0:
        u = seg(t, B['flick'], B['flick'] + .25)
        return O + V(lerp(1.2, -.2, u), 2.6, lerp(.6, 3.4, u)), k
    return O, 0.0


S_BD = None


def knock(t):
    """(how far the stick is lifted, the weight of the blow) for the two taps that call the board."""
    up = hit = 0.0
    for T in (B['tap3'], B['knock1'], B['knock2']):
        u = t - T
        if -.34 < u < 0:
            up = max(up, .55 * seg(u, -.34, -.12) * (1 - C.clamp((u + .11) / .11) ** 2))
        elif 0 <= u < .5:
            hit = max(hit, 1 - seg(u, .02, .4))
    return up, hit


# ------------------------------------------------------------------ poses
def hero_state(t):
    loc = where('hero', t)[0]
    ik, lean = {}, 1.5
    hx, hz = 0.0, 0.0
    # through the gate: her head goes up and round at it all
    up = take(t, 4.0, 13.2, 1.6)
    hx -= 13 * up
    hz += up * 20 * math.sin((t - 4) * .95)
    ik['hips'] = take(t, S_[3] - .3, E_[4] - 6.2, .5) + take(t, E_[9] - 2.4, B['knock1'], .5)
    k = take(t, B['look'], E_[5] + .1, .5)
    hx -= 7 * k
    hz += 22 * k * math.sin((t - B['look']) * 1.5)
    ik['shrug'] = take(t, S_[7] - .15, E_[7] + .35, .3) + take(t, S_[18] - .05, E_[18] + .1, .3)
    hx -= 9 * take(t, B['pop'], B['open'] + .8, .3)
    lean -= 8 * take(t, B['pop'], B['pop'] + 1.0, .25)                          # she starts back
    k = take(t, W['rectus'], W['biceps'], .8)                                    # trying to keep up with it
    hz += 14 * k * math.sin(t * 1.9)
    k = take(t, W['biceps'], S_[13] - .2, .3)
    hz += 17 * k * math.sin(t * 5.2)
    hx += 5 * k * math.sin(t * 6.7)
    ik['stop'] = take(t, S_[13] - .2, S_[15] - .3, .35) * .95
    k = take(t, S_[15] - .22, E_[15] + .5, .16)
    ik['fists'] = k
    lean += 13 * k
    hx -= 10 * k
    ik['hips'] += take(t, B['look_board'] + .2, B['flick'], .5)
    hz += 8 * take(t, S_[16], S_[16] + 1.5, .4) * math.sin(t * 6)               # a slow shake of the head
    ik['reach'] = take(t, S_[18] - .1, E_[18] - .1, .3) * .8
    if ik['reach'] > 0:
        ik['shrug'] = 0
    ln = line_at(t, 'hero')
    mood = ln[4] if ln else None
    if not ln:
        mood = 'awe' if t < 13.9 else 'shocked' if t < S_[0] + .5 else 'delight' if t < S_[2] else 'amused' if t < S_[5] - .5 else 'awe' if B['sweep'] < t < B['sweep_end'] else 'neutral' if t < B['pop'] else \
            'awe' if t < W['longus'] else 'shocked' if t < S_[15] - .5 else 'wry' if t < B['flick'] else 'shocked' if t < B['gone'] + .6 else 'amused'
    elif LINES.index(ln) in (1, 3):
        mood = 'delight'
    elif LINES.index(ln) == 15:
        mood = 'cross'
    p = C.merge(C.REL)
    p['head'] = (hx, 0, hz)
    IKW['hero'] = ik
    return loc, yaw_of('hero', t), p, lean, mood


def jasper_state(t):
    loc, _, d, walk, _ = where('jasper', t)
    ik, lean = {}, 7.0
    hx, hz = 3.0, 0.0
    p = C.merge(C.REL, J.CANE_R)
    if walk > 0:                                                                # a hobble: he dips on one side
        lean += walk * (3 + 2.2 * math.sin(d * 5.0))
        hz += walk * 5 * math.sin(d * 5.0 + 1)
    ik['show'] = take(t, B['tap3'] + .1, E_[0], .35) + take(t, S_[2] + 1.4, E_[2], .4) + take(t, S_[6] + 5, E_[6], .4) * .9 + take(t, S_[9] - .1, E_[9], .4) * .8 + take(t, S_[17] + .1, S_[17] + 2.4, .4) + take(t, S_[17] + 3.3, E_[17] - .6, .4)
    k = take(t, B['confide'], E_[4] + .1, .5)
    ik['secret'] = k
    lean += 8 * k
    # "where it is, how big it is, what shape it has, what it does": he counts them off
    a, b = S_[8] + (E_[8] - S_[8]) * .44, E_[8]
    ik['finger'] = take(t, a, b, .4) + take(t, S_[8] + .2, S_[8] + 2.2, .4) * .8
    lean += 2.5 * take(t, a, b, .4) * math.sin((t - a) * 3.4)
    ptd = aim_at(t)[1]
    if S_[10] - .3 < t < B['stop_talk']:                                         # one eye on the board, one on her
        hz -= 34 * ptd
        fr = seg(t, W['triceps'], W['sternocleidomastoid'])
        lean += -3 + fr * 3.5 * math.sin(t * 7.0)
        ik['show'] += (1 - .3 * fr) * take(t, S_[10], B['stop_talk'], .4) * (.55 + .45 * math.sin(t * (1.6 + 2.4 * fr)))
    k = take(t, B['stop_talk'], S_[16] + 1.5, .2)                                # caught
    lean -= 8 * k
    hx -= 6 * take(t, B['look_board'], B['look_back'], .4)
    up, hit = knock(t)
    lean += -4 * up + 4 * hit
    hx += 5 * hit
    ln = line_at(t, 'jasper')
    mood = ln[4] if ln else ('amused' if t < B['stop_talk'] or t > B['look_back'] + 2 else 'shocked')
    if ln and LINES.index(ln) in (0, 6, 10, 11, 12, 14):
        mood = 'delight'
    p['head'] = (hx, 0, hz)
    IKW['jasper'] = {g: min(1.0, max(0.0, w)) for g, w in ik.items()}
    return loc, yaw_of('jasper', t), p, lean, mood


def pose_chars(S, t):
    leans = {}
    for ch, who, fn in ((S.hero, 'hero', hero_state), (S.jas, 'jasper', jasper_state)):
        loc, yaw, p, lean, mood = fn(t)
        F.place(ch, O + loc, yaw)
        F.pose(ch, p)
        F.face(ch, who, t, mood)
        leans[who] = lean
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


# ------------------------------------------------------------------ the stick
def place_cane(S, t):
    pt, k = aim_at(t)
    ch, L_ = S.jas, S.cane['L']
    ahead, right = OF.facing(S)
    if k > 0:
        b = VV.body(ch)
        d = (pt - b['sR']).normalized()
        VV.ik_arm(ch, 'R', b['sR'] + d * .40 - V(0, 0, .05), b['sR'] + right * .5 - V(0, 0, .8), k, d)
    c, n, _, a = ch['hands'].palm('Right')
    top = c + n * .026
    _, _, gone, walk, _ = where('jasper', t)
    ph = gone * 5.0                                                              # it swings forward and is planted, a step at a time
    tip = V(top.x, top.y, OF.feet_z(S, top)) + ahead * (.1 + .11 * walk * math.cos(ph)) + V(0, 0, .055 * walk * max(0.0, math.sin(ph)))
    axis = top - tip
    up, hit = knock(t)
    if up > 0:
        ln = axis.length
        top1 = top + V(0, 0, .30 * up) + ahead * (.08 * up)
        OF.arm_to(S, 'Right', top1 - n * .026, n, a, right * .9 - ahead * .5 - V(0, 0, .5))
        c, n, _, a = ch['hands'].palm('Right')
        top = c + n * .026
        tip = top - axis.normalized() * ln
        axis = top - tip
    if k > 0:                                                                    # held near its top, out along the arm
        d = (pt - top).normalized()
        dr = ((tip - top).normalized().lerp(d, k)).normalized()
        ln = lerp(axis.length, L_ * .88, k)
        tip, top = top + dr * ln, top - dr * (L_ * .12 * k)
        axis = top - tip
    S.cane.location = tip
    S.cane.rotation_euler = axis.to_track_quat('Z', 'Y').to_euler()
    S.cane.scale = (1, 1, axis.length / L_)
    return tip


# ------------------------------------------------------------------ camera
def headw(ch, up=0.0):
    return ch['rig'].world('head') + V(0, 0, .08 + up)


def camera(S, t):
    hh, jh = headw(S.hero, -.1), headw(S.jas, -.12)
    h, j = O + where('hero', t)[0], O + where('jasper', t)[0]
    st = lambda p, a, l: C.set_cam(S, p, a, l)
    n = line_n(t)
    if t < B['gate']:                                                            # the country, breathing
        k = seg(t, -1.5, B['gate'] + 1.5)
        return st(O + V(lerp(3.0, -1.6, k), lerp(4.6, 5.4, k), lerp(4.6, 3.3, k)), O + V(lerp(4, -6, k), 120, lerp(-2, 6, k)), lerp(21, 24, k))
    if t < B['awe']:                                                             # at her back, through the Tendon Gate and out
        k = seg(t, B['gate'], B['awe'])
        return st(h + V(lerp(.75, .5, k), lerp(-3.0, -3.7, k), lerp(1.15, 2.1, k)), h + V(lerp(-.1, -.3, k), 5, lerp(2.3, 1.5, k)), lerp(24, 23, k))
    if t < B['form'] - .5:                                                       # her face; a tap behind her, and something glitters
        k = seg(t, B['awe'], B['form'])
        return st(O + V(-.75, .1, 0) + V(lerp(.65, .5, k), lerp(2.1, 1.7, k), 1.47), hh + V(.12, 0, 0), 38)
    if n < 1:                                                                    # past her shoulder: gold dust, and there he is
        return st(h + V(.45, 1.85, 1.62), (O + V(.75, -3.4, 1.05)).lerp(jh + V(.25, 0, -.2), .5), lerp(38, 33, seg(t, B['formed'], B['jstop'])))
    if n == 1:
        return st(h + V(.75, -1.55, 1.48), hh, 42)
    if n == 2:
        return st(h + V(-.45, -.75, 1.6), jh + V(0, 0, -.06), 38)
    if n == 3:
        return st(h + V(1.05, -1.3, 1.48), hh, 44)
    if n == 4 and t < B['confide']:                                              # the two of them, the world behind
        return st(O + V(.1, -3.0, 1.35), O + V(.1, .3, 1.2), 33)
    if n == 4:
        k = seg(t, B['confide'], E_[4])
        return st(j + V(lerp(-1.45, -1.25, k), lerp(-1.0, -.85, k), 1.40), jh, 42)
    if n == 5 and t < B['sweep'] - .15:
        return st(h + V(.35, 1.7, 1.5), hh, 38)
    if t < B['sweep_end'] + .1:                                                  # his stick sweeps out; the bridge draws tight and rises
        k = seg(t, B['sweep'], B['sweep_end'])
        return st(O + V(lerp(.7, .35, k), lerp(-3.5, -2.9, k), 1.72), O + V(-2.6, 30, lerp(-.2, 1.4, k)), lerp(27, 30, k))
    if n == 7:
        return st(h + V(1.05, -1.3, 1.48), hh, 44)
    if n == 6:
        return st(j + V(-1.0, -1.35, 1.42), jh, 42)
    if n == 8:
        k = seg(t, S_[8], E_[8])
        if t < S_[8] + (E_[8] - S_[8]) * .42:
            return st(O + V(-.1 + .3 * k, -2.9 + .5 * k, 1.38), O + V(.15, .3, 1.22), 34)
        return st(j + V(lerp(-.7, -.5, k), lerp(-1.75, -1.3, k), 1.4), jh + V(0, 0, -.04), 40)
    if n == 9 and t < B['knock1'] - .45:
        return st(j + V(-.95, -1.25, 1.42), jh, 44)
    wide = lambda k: st(O + V(.05, lerp(-3.2, -2.5, k), 1.5), O + V(.05, 3, lerp(1.28, 1.42, k)), 27)
    talk = lambda k: st(O + V(.75, lerp(-1.15, -.75, k), 1.66), O + V(.55, 3, 1.62), 30)
    if n < 10 or t < W['maximus'] - .3:                                          # two taps, and POP
        return wide(seg(t, B['knock1'] - .4, W['maximus']))
    if t < W['medialis'] - .25:
        return talk(seg(t, W['maximus'], W['medialis']))
    if t < W['rectus'] - .2:                                                     # the left of the board
        k = seg(t, W['medialis'], W['rectus'])
        return st(O + V(-.40, lerp(.55, .9, k), 2.03), O + V(-.36, 3, 2.05), 33)
    if t < W['biceps'] - .25:                                                    # the right of it
        k = seg(t, W['rectus'], W['biceps'])
        return st(O + V(.62, lerp(.7, .95, k), 2.12), O + V(.62, 3, 2.1), 32)
    if t < W['extensor'] + .75:                                                  # down and along, hurrying
        k = seg(t, W['triceps'] - .2, W['extensor'] + .3)
        return st(O + V(lerp(-.72, .15, k), .75, 1.62), O + V(lerp(-.72, .15, k), 3, 1.55), 34)
    if t < W['sternocleidomastoid'] + .9:
        return talk(1)
    if t < B['panel'] - .35:                                                     # the last corner
        k = seg(t, W['sternocleidomastoid'] + .9, B['panel'])
        return st(O + V(.75, lerp(.55, .8, k), 1.5), O + V(.80, 3, 1.48), 32)
    if n <= 12:                                                                  # another panel drops down
        return st(O + V(.45, -.95, 1.05), O + V(.55, 3, 1.18), 30)
    if n in (13, 14) and t < S_[14] + .42:
        return st(h + V(1.35, -.5, 1.48), hh, 42)
    if n <= 14 and t < S_[15] - .15:                                             # closer and closer on him
        k = seg(t, S_[14], S_[15])
        return st(j + V(lerp(-1.5, -1.05, k), lerp(-1.15, -.8, k), 1.42), jh, 40)
    if t < E_[15] + .12:
        return st(h + V(1.1, -.55, 1.46), hh, 40)
    if t < B['look_board'] + .5:
        return st(j + V(-1.25, -1.0, 1.42), jh, 42)
    if t < S_[16] - .1 + 0:                                                      # the state of it
        return st(O + V(.05, -2.15, 1.5), O + V(.05, 3, 1.36), 28)
    if n == 16 and t < B['flick'] - .45:
        k = seg(t, S_[16], E_[16])
        return st(j + V(-1.3, lerp(-1.1, -.95, k), 1.42), jh, 43)
    if t < S_[17] - .2:                                                          # up it rolls
        return wide(.15 * seg(t, B['flick'], B['gone']))
    if t < E_[17] - .15:
        k = seg(t, S_[17], E_[17])
        return st(O + V(.35, -.75, 1.45), jh.lerp(O + V(2.2, 1.55, 1.4), .3), lerp(34, 36, k))
    if t < B['side']:
        return st(h + V(1.5, -.8, 1.47), hh, 40)
    # the side-on view of the game: along the ridge with them, then back to see where they are
    a = O + where('jasper', t)[0] * .62 + where('hero', t)[0] * .38
    k = C.ease(C.clamp((t - B['title'] + 3.0) / 4.6))
    st(V(a.x + .5 + 1.6 * k, lerp(-4.1, -9.2, k), lerp(1.42, 2.6, k)), V(a.x + .6 + 1.6 * k, 1.4, lerp(1.22, 1.25, k)), lerp(26, 25, k))


# ------------------------------------------------------------------ per frame
_REST = {}


def apply(S, t):
    global S_BD
    S_BD = S.bd
    F.SMOOTH = False
    for ch in (S.hero, S.jas):
        a = ch['arm']
        rest = _REST.setdefault(a.name, {pb.name: pb.matrix_basis.copy() for pb in a.pose.bones})
        for pb in a.pose.bones:
            pb.matrix_basis = rest[pb.name]
    with J.SceneClock():
        F.STATE['acc'] = {}
        gather(S, t)
        F.STATE['t'] = F.STATE['tn'] = t
        F.STATE['rec'] = None
        leans = pose_chars(S, t)
        J.bend(S.hero['rig'], leans['hero'])
        J.bend(S.jas['rig'], leans['jasper'])
        F.STATE['acc'] = {}
    for ch in (S.hero, S.jas):
        ch['arm'].location.z += OF.feet_z(S, ch['arm'].location)
    bpy.context.view_layer.update()
    ik_arms(S)
    bpy.context.view_layer.update()
    place_cane(S, t)
    J.place_mug(S)
    MU.animate(S.mu, t)
    k = seg(t, B['bridge'], B['bridge'] + 2.0)
    MU.bridge(S.mu, k + .10 * math.exp(-1.6 * max(0, t - B['bridge'] - 2.0)) * math.sin((t - B['bridge'] - 2.0) * 5.5) * (t > B['bridge'] + 2.0), t)
    at = CB.update(S.bd, t, B)
    if at is not None:
        S.scroll = at
    camera(S, t)
    puff(S, 0, O + BOARD + V(0, -.3, 1.4), (t - B['pop']) / 1.0, 1.35)
    puff(S, 1, O + BOARD + V(-.1, -.35, 1.3), (t - B['roll'] - .1) / 1.5, .9)
    puff(S, 2, getattr(S, 'scroll', None) or O + BOARD + V(.9, -.5, 1.9), (t - B['gone'] + .04) / .9, .42)
    for ob in [S.jas['arm'], *S.jas['arm'].children_recursive, S.cane, S.mug]:
        ob.hide_render = t < B['form'] - .01 or S.no_jas
    k = take(t, B['dust'], B['step'] + .5, .7)                                      # the dust lights the path
    S.magic.location = O + V(.25, -3.45, .25 + 1.3 * seg(t, B['form'], B['formed']))
    S.magic.data.energy = 28 * k * (1 + .2 * math.sin(t * 23)) + 90 * math.exp(-max(0, t - B['tap3']) * 6) * (t >= B['tap3'])
    cam = S.cam.location
    for o, _, _ in S.mu['motes']:                                                 # none right on the lens
        o.hide_render = (o.location - cam).length < 2.4
    for ch, rig in ((S.hero, S.rig_h), (S.jas, S.rig_j)):
        hd = ch['rig'].world('head')
        F.aim_rig(rig, hd, cam.copy(), 6.5)
        far = (hd - cam).length > 14 or (ch is S.jas and (t < B['form'] or S.no_jas))
        for o in rig.values():
            o.hide_render = far
    bpy.context.view_layer.update()


def main():
    import time
    S = build()
    plant, q = [], None                                 # when his stick meets the ground as he walks, for the sound
    for i in range(int(LENGTH * 120)):
        d, w = where('jasper', i / 120)[2:4]
        p = math.floor((d * 5.0 / math.pi + 1) / 2)
        if w > .3 and q is not None and p != q:
            plant.append(round(i / 120, 3))
        q = p
    with open(os.path.join(VOICE, 'muscle_steps.json'), 'w') as f:
        json.dump(plant, f)
    sc = bpy.context.scene
    if C.opt('--half'):
        sc.render.resolution_percentage = 50
    if C.val('--samples'):
        sc.eevee.taa_render_samples = int(C.val('--samples'))

    apply(S, 0.0)                                       # (the body's shape for the arms is measured on the first pass)
    # posing needs only the bones: keep every mesh out of the viewport's own evaluation (the render has its own)
    for o in sc.objects:
        if o.type == 'MESH' and o is not S.ground_bvh:
            o.hide_viewport = True

    def shot(t, path):
        apply(S, t)
        if B['dust'] - .1 <= t <= B['step'] + .8:             # his entrance: encode_m1.py forms him out of gold dust, from a frame without him
            d = os.path.join(os.path.dirname(path), 'gone')
            os.makedirs(d, exist_ok=True)
            g = os.path.join(d, os.path.basename(path))
            with open(g[:-4] + '.json', 'w') as f:
                json.dump(OF.where(S), f)
            if B['form'] - .01 <= t <= B['formed'] + .15:
                S.no_jas = True
                apply(S, t)
                sc.render.filepath = g
                bpy.ops.render.render(write_still=True)
                S.no_jas = False
                apply(S, t)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    if C.opt('--profile'):
        import cProfile
        import pstats
        apply(S, 30.0)
        pr = cProfile.Profile()
        pr.runcall(apply, S, 30.1)
        pstats.Stats(pr).sort_stats('tottime').print_stats(9)
        e = sc.eevee
        print('samples', e.taa_render_samples, 'volumes', [o.name for o in sc.objects if not o.hide_render and o.type == 'LIGHT'], 'rt', getattr(e, 'use_raytracing', None))
        for k in (64, 24, 24):
            e.taa_render_samples = k
            apply(S, 30.2 + k / 100)
            n0 = time.time()
            bpy.ops.render.render()
            print('RENDER', k, time.time() - n0)
        return
    if C.val('--stills'):
        out = os.path.join(HERE, 'stills_m1')
        os.makedirs(out, exist_ok=True)
        for s in C.val('--stills').split(','):
            t0 = time.time()
            shot(float(s), os.path.join(out, f't{float(s):06.2f}.png'))
            print(f'STILL {s} {time.time() - t0:.1f}s', flush=True)
    if C.val('--frames'):
        out = os.path.join(HERE, C.val('--out') or 'frames_m1')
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
