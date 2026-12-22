"""Level 10, the Katrina Stone boss films, inside the giant's cranium (sets/cranium.py).

  blender -b --python anim/boss3d.py -- --who f --act 1 [--stills 2,30,50] [--frames a-b] [--half] [--step n] [--redo]

Clock, lines and beats: voice/boss<act>_schedule.json (boss_mix.py). Stills go to anim/stills_b<act>/,
frames to anim/frames_b<act>/. The rigs, faces and hands are the opening film's (film3d.build); the arm
gestures are two-bone IK as in visitor3d.py. This file stages act 1; act 2 is boss_act2.py, on top of it; act 3 is
voiced but not staged yet.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', 'sets'))
if '--mixamo' not in sys.argv:
    sys.argv.append('--mixamo')
import visitor3d as VV                              # noqa: E402  (its IK; builds nothing on import)
import cranium as CR                                # noqa: E402
import bpy                                          # noqa: E402
from mathutils import Vector                        # noqa: E402

F, J, C, faces = VV.F, VV.J, VV.C, VV.faces
V, seg, take = C.V, C.seg, C.take
FPS = 24
ACT = int(C.val('--act', '1'))
VOICE = os.path.join(HERE, '..', 'voice')
with open(os.path.join(VOICE, f'boss{ACT}_schedule.json'), encoding='utf-8') as f:
    SCHED = json.load(f)
LENGTH, B = SCHED['length'], SCHED['beats']
LINES = [(r['start'], r['end'], r['who'], r['text'], r['mood']) for r in SCHED['lines']]
with open(os.path.join(VOICE, f'boss{ACT}_lipsync.json'), encoding='utf-8') as f:
    SYNC = json.load(f)
O = V(600.0, 0.0, 0.0)                              # well away from the vault the rigs come from
REL = C.REL
IKW = {'kat': {}, 'hero': {}}

# marks (local)
HERO_STOP = V(-.25, -1.3, 0)
K_PED = V(1.0, 4.35, 0)                             # beside the stone, her back to the way in
K_MID = V(.1, 2.0, 0)                               # between the radiographer and the pages
RUN = 4.15                                          # m/s
STOP = B.get('stop', -99.0)                          # (only act 1 opens on the run)
SLOW0, SLOW1 = STOP - 1.9, STOP
TUNNEL_BACK = 4.5                                   # in the tunnel shot she is this much further back: the cut to the vault skips it


def line_at(t, who=None, pad=(.25, .5)):
    for l in LINES:
        if l[0] - pad[0] <= t <= l[1] + pad[1] and (who is None or l[2] == who):
            return l
    return None


def line_n(t):
    n = -1
    for i, l in enumerate(LINES):
        if l[0] - .2 <= t:
            n = i
    return n


# ------------------------------------------------------------------ build
def build():
    S = F.build()
    F.load_clips()
    C.LINES[:] = LINES
    faces.SYNC = {'f': SYNC, 'm': SYNC}
    faces.MOODS.update({'annoyed': (0, .6, 0), 'angry': (0, 1.0, 0), 'serious': (0, .4, 0), 'sad': (.45, .1, 0),
                        'doubt': (.35, .3, 0)})
    rig = F.tripo_rig.Rig('heroine', VV.K_HEIGHT)
    S.kat = dict(arm=rig.arm, face={}, expressions={}, rig=rig, who='kat')
    S.kat['face3d'] = faces.Face(rig, 'heroine', 'kat')
    S.kat['hands'] = F.hands.Hands(rig)
    S.rig_k = F.light_rig('Kat', '#fff0dc', '#ffe0b0')
    F.HEAD_FIX['kat'] = 3.0
    F.BLINK_SEED['kat'] = 7
    # this scene's light is warm already: neutral lamps on the faces, and mouths that open on red, not black
    for lr, key in ((S.rig_h, '#eef1ff'), (S.rig_k, '#f1f2ff')):
        lr['Key'].data.color = F.ak.lin(key)[:3]
        lr['Fill'].data.color = F.ak.lin('#e6ecff')[:3]
    for ch in (S.hero, S.kat):
        for nd in ch['face3d'].mouth_mat.node_tree.nodes:
            if nd.type == 'MIX' and not nd.inputs[6].is_linked:
                nd.inputs[6].default_value = (.13, .022, .025, 1)
            elif nd.type == 'MIX':
                nd.inputs[7].default_value = (.5, .12, .12, 1)
    keep = {S.cam}
    for ch, lr in ((S.hero, S.rig_h), (S.kat, S.rig_k)):
        keep.add(ch['arm'])
        keep.update(ch['arm'].children_recursive)
        keep.update(lr.values())
    for o in bpy.context.scene.objects:
        if o not in keep:
            o.hide_render = True
    coll = bpy.data.collections.new('Cranium')
    bpy.context.scene.collection.children.link(coll)
    S.cr = CR.build(coll, O, S.pages['obs'][0])
    F.GRIP_TIMES.update({('hero', 'R'): [(-1, STOP - .6, 'fist')] + grips('hero', 'R'),
                         ('hero', 'L'): [(-1, STOP - .6, 'fist')] + grips('hero', 'L'),
                         ('kat', 'R'): grips('kat', 'R'), ('kat', 'L'): grips('kat', 'L')})
    F.mixamo_layers = mixamo_layers
    F.apply_grips = VV.apply_grips
    F.OPEN_ARM = {}
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    S.cam.data.clip_start, S.cam.data.clip_end = .05, 400
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = .22
    e = sc.eevee
    e.volumetric_start, e.volumetric_end = .5, 70
    e.volumetric_tile_size = '8'
    e.volumetric_samples = 72
    e.use_volumetric_shadows = True
    e.volumetric_shadow_samples = 24
    if ACT == 1:
        fit_run(S)
    print('BOSS built', ACT, len(LINES), 'lines', LENGTH, 's', flush=True)
    return S


def grips(who, s):
    g = []
    if who == 'kat':
        g += [(B['roll'] + 2.0, 999, 'fist')]
        if s == 'R':
            g.append((B['at_ped'] - 1, B['turn'] + .3, 'pinch'))
    else:
        g += [(B['circle'], 999, 'fist')]
        if s == 'R':
            g.append((LINES[6][0] - .2, LINES[6][1] + .3, 'point'))
    return g


# ------------------------------------------------------------------ gestures
_bf = VV._bf
GEST = {
    # one of the pages over the stone, between finger and thumb
    'page': {'R': (lambda b: _bf(b, .30, .05, -.02), lambda b: b['sR'] + b['R'] * .35 - b['U'] * .5)},
    'page2': {'L': (lambda b: _bf(b, .25, -.12, -.14), lambda b: b['sL'] - b['R'] * .35 - b['U'] * .5)},
    # a hand on the hip
    'hip': {'R': (lambda b: b['H'] + b['R'] * .185 + b['U'] * .10 - b['F'] * .01, lambda b: b['sR'] + b['R'] * .9 - b['U'] * .25 - b['F'] * .35,
                  lambda b: -b['R'] * .45 - b['U'] * .75 + b['F'] * .45)},
    # "back there": an open hand toward the pages
    'pages': {'L': (lambda b: b['sL'] - b['R'] * .24 + b['F'] * .06 - b['U'] * .17, lambda b: b['sL'] - b['R'] * .35 - b['U'] * .6 - b['F'] * .1)},
    # a flat hand to the chest: "I gave him my word"
    'heart': {'R': (lambda b: _bf(b, .125, .0, .0), lambda b: b['sR'] + b['R'] * .45 - b['U'] * .4 + b['F'] * .05,
                    lambda b: -b['R'] * .9 + b['U'] * .3)},
    'accuse': {'R': (lambda b: b['sR'] + b['F'] * .36 - b['U'] * .06 - b['R'] * .02, lambda b: b['sR'] + b['R'] * .3 - b['U'] * .5,
                     lambda b: b['F'])},
    'plead': {'R': (lambda b: b['sR'] + b['F'] * .28 + b['R'] * .08 - b['U'] * .2, lambda b: b['sR'] + b['R'] * .25 - b['U'] * .5),
              'L': (lambda b: b['sL'] + b['F'] * .28 - b['R'] * .08 - b['U'] * .2, lambda b: b['sL'] - b['R'] * .25 - b['U'] * .5)},
    # ready: fists up, loose, elbows in
    'guard': {'R': (lambda b: _bf(b, .27, .13, .03), lambda b: b['sR'] + b['R'] * .22 - b['U'] * .6),
              'L': (lambda b: _bf(b, .33, -.10, .0), lambda b: b['sL'] - b['R'] * .22 - b['U'] * .6)},
    'knees': {'R': (lambda b: b['H'] + b['F'] * .26 + b['R'] * .13 - b['U'] * .22, lambda b: b['sR'] + b['R'] * .5 + b['F'] * .1),
              'L': (lambda b: b['H'] + b['F'] * .26 - b['R'] * .13 - b['U'] * .22, lambda b: b['sL'] - b['R'] * .5 + b['F'] * .1)},
}


def ik_arms(S):
    for who, ch in (('kat', S.kat), ('hero', S.hero)):
        ws = {g: w for g, w in IKW[who].items() if w > 1e-3}
        if not ws:
            continue
        b = VV.body(ch)
        for side in 'RL':
            tw = [(GEST[g][side], w) for g, w in ws.items() if side in GEST[g]]
            if not tw:
                continue
            tot = sum(w for _, w in tw)
            tgt = sum((fn[0](b) * w for fn, w in tw), Vector()) / tot
            pol = sum((fn[1](b) * w for fn, w in tw), Vector()) / tot
            hds = [(fn[2](b), w) for fn, w in tw if len(fn) > 2]
            hdir = sum((d * w for d, w in hds), Vector()) / sum(w for _, w in hds) if hds else None
            VV.ik_arm(ch, side, tgt, pol, min(1.0, tot), hdir)


def shoulders(ch, k, ph):
    """Rolls both shoulders once round: k 0..1 how much, ph 0..1 how far round."""
    if k < .01:
        return
    import mathutils
    pbs = ch['arm'].pose.bones
    for s, sg in (('Left', 1), ('Right', -1)):
        bpy.context.view_layer.update()
        pb = pbs[VV.P_ + s + 'Shoulder']
        h = pb.head.copy()
        a = ph * 2 * math.pi + (0 if sg > 0 else .5)
        R = mathutils.Matrix.Rotation(math.radians(-13 * k * math.sin(a) * sg), 4, 'Y') @ \
            mathutils.Matrix.Rotation(math.radians(11 * k * math.cos(a) * sg), 4, 'Z')
        pb.matrix = mathutils.Matrix.Translation(h) @ R @ mathutils.Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


# ------------------------------------------------------------------ clips
def hero_y(t):
    if t >= SLOW1:
        return HERO_STOP.y
    T = SLOW1 - SLOW0
    if t >= SLOW0:
        u = SLOW1 - t
        return HERO_STOP.y - RUN * u * u / (2 * T)
    return HERO_STOP.y - RUN * T / 2 - RUN * (SLOW0 - t) - (TUNNEL_BACK if t < B['vault'] - .001 else 0.0)


# The run's rhythm: one phase (1 = left and right step) drives the running and the walking clip together, its stride
# shortening as she slows, so the legs never skip or race.
STRIDE_RUN, STRIDE_WALK, V_WALK = 2.45, 1.25, 1.3   # metres a cycle
_PH = []
RUNZ = {}


def speed(t):
    return RUN * min(1.0, max(0.0, (SLOW1 - t) / (SLOW1 - SLOW0)))


def phase(t):
    if not _PH:
        p = 0.0
        for i in range(int((SLOW1 + 1) * 240) + 2):
            _PH.append(p)
            v = speed(i / 240)
            k = min(1.0, max(0.0, (v - V_WALK) / (RUN - V_WALK)))
            p += max(v, .35 if i / 240 < SLOW1 else 0) / C.lerp(STRIDE_WALK, STRIDE_RUN, k) / 240
    x = min(max(t, 0.0) * 240, len(_PH) - 2)
    i = int(x)
    return _PH[i] + (_PH[i + 1] - _PH[i]) * (x - i)


def run_w(t):
    k = min(1.0, max(0.0, (speed(t) - 1.5) / 1.6))
    return k * k * (3 - 2 * k)


def fit_run(S):
    """The rig's floor lock keeps a foot down on every frame, which yanks the body down whenever a runner should be in
    the air. This finds, over one stride, the smooth rise and fall that clears the floor lock's height instead: lowest
    over the planted foot, highest in flight."""
    import numpy as np
    ch, rig, N = S.hero, S.hero['rig'], 40
    run, walk = F.CLIPS['Running'], F.CLIPS['Walking']
    lock, foot = [], []
    pb = ch['arm'].pose.bones
    for i in range(N):
        F.place(ch, O, 180.0)
        F.mixamo_clip.pose_layered(rig, C.merge(REL), [(run, i / N * run.duration, lambda n: 1.0)])
        mw = ch['arm'].matrix_world
        lock.append(ch['arm'].location.z)
        foot.append([(mw @ pb['mixamorig:' + s + 'ToeBase'].head).z for s in ('Left', 'Right')])
    lock, th = np.array(lock), np.arange(N) / N * 4 * math.pi
    best = None
    for a in (.024, .03, .036):
        for ph in np.linspace(0, 2 * math.pi, 48, endpoint=False):
            w = a * np.cos(th - ph)
            base = np.sort(lock - w)[-3]                     # clear of the lock but for a couple of samples (a millimetre or so)
            gap = np.sort(base + w - lock)[:N // 2].sum()    # close to it while a foot is down
            if best is None or gap < best[0]:
                best = (gap, a, ph, base)
    _, a, ph, base = best
    RUNZ.update(a=a, ph=ph, base=base)
    # walking clip lined up with the running one: the same leg forward at the same phase
    sw = lambda c, x: (lambda s: (s['LeftUpLeg'].inverted() @ s['RightUpLeg']).to_euler().x)(c.sample(x * c.duration))
    r = np.array([sw(run, i / N) for i in range(N)])
    w = np.array([sw(walk, i / N) for i in range(N)])
    r, w = r - r.mean(), w - w.mean()
    RUNZ['walk'] = max(range(N), key=lambda k: float((r * np.roll(w, -k)).sum())) / N
    lo = np.array(foot).min(1)
    land = [i / N for i in range(N) if lo[i] <= lo.min() + .004 and lo[i - 1] > lo.min() + .004] or [0.0]
    steps, last, t = [], None, 0.0
    while t < SLOW1:                                         # when each boot lands, for the sound
        q = math.floor((phase(t) - ((ph / (4 * math.pi) + .20) % .5)) * 2)
        if last is not None and q != last:
            steps.append(round(t, 3))
        last, t = q, t + 1 / 240
    with open(os.path.join(VOICE, 'boss1_steps.json'), 'w') as fh:
        json.dump(steps, fh)
    print('RUN fit', {k: round(float(v), 3) for k, v in RUNZ.items()}, 'lock', lock.min().round(3), lock.max().round(3), 'steps/s',
          round(2 * RUN / STRIDE_RUN, 2), flush=True)


def stance_k(who, t):
    return seg(t, B['stance'], B['stance'] + .7) if who == 'kat' else seg(t, B['stance'] + .6, B['stance'] + 1.3)


def mixamo_layers(ch, values, t):
    who = ch['who']
    tn = F.STATE.get('tn', t)
    side = lambda n: 'L' if n.startswith('Left') else 'R'
    is_arm = F.is_arm
    out = [(F.CLIPS['Breathing Idle'], tn * (1.5 if who == 'hero' and t < B['stop'] + 5 else 1.0) + {'kat': 3.1}.get(who, 0.0),
            lambda n: 0.0 if n in ('Neck', 'Head') else 1.0)]
    line = F.line_now(who, t)
    if line:
        env = min(1.0, (t - line[0]) / .3, (line[1] - t) / .3)
        amt = .75 if t < B['stance'] else .15
        out.append((F.CLIPS['Talking'], tn - line[0] + (3.0 if who == 'hero' else 9.0) + 2.3 * line_n(t),
                    lambda n: env * amt if is_arm(n) else env * .4 * amt if 'Spine' in n else 0.0))
    if who == 'hero' and t < SLOW1 + .35:
        run = run_w(t)                                                         # the run, easing into walking steps, then still
        jog = C.ease(min(1.0, max(0.0, (SLOW1 + .3 - t) / .6)))
        for name, w, off in (('Walking', jog, RUNZ['walk']), ('Running', run, 0.0)):
            clip = F.CLIPS[name]
            out.append((clip, (phase(t) + off) * clip.duration, lambda n, w=w: w))
    if who == 'kat' and B['step'] - .1 <= t < B['step_end'] + .3:
        env = min(1.0, (t - B['step'] + .1) / .2, (B['step_end'] + .3 - t) / .3)
        clip = F.CLIPS['Walking']
        d = (kat_loc(t) - K_PED).length
        out.append((clip, d / F.mixamo_clip.ground_speed(ch['rig'], clip), lambda n: env))
    k = stance_k(who, t)
    if k > 0:                                                                    # feet apart, one forward: a held step
        out.append((F.CLIPS['Walking'], .02 if who == 'kat' else .52, lambda n: 0.0 if is_arm(n) or 'Spine' in n or n in ('Neck', 'Head') else .8 * k))
    return out


# ------------------------------------------------------------------ poses
def kat_loc(t):
    return K_PED.lerp(K_MID, seg(t, B['step'], B['step_end']))


def kat_state(t):
    loc = kat_loc(t)
    hero = V(HERO_STOP.x, max(HERO_STOP.y - 6, hero_y(t)), 0)
    to_ped, to_h = C.yaw_to(K_PED, CR.PED + V(.25, 0, 0)), C.yaw_to(loc, hero)
    k = seg(t, B['turn'], B['turned'])
    # turning the long way round, so her face comes to the light: head first, body after
    d = (to_h - to_ped) % 360
    if d > 180:
        d -= 360
    yaw = to_ped + d * seg(t, B['turn'] + .35, B['turned'])
    walk = C.yaw_to(K_PED, K_MID)
    yaw = C.ang_lerp(yaw, walk, .85 * take(t, B['step'] - .3, B['step_end'] - .5, .5))
    p = C.merge(REL)
    head = [14.0 * (1 - k), 0.0, 0.0]
    lead = seg(t, B['turn'], B['turn'] + .8) - seg(t, B['turn'] + .9, B['turned'] + .2)
    head[2] += 30 * lead * (1 if d > 0 else -1)
    ik, lean = {}, 6 * (1 - k)
    ik['page'] = 1 - seg(t, B['turn'], B['turn'] + .8)
    ik['page2'] = ik['page']
    ik['hip'] = take(t, B['turned'] - .3, B['step'] - .4, .7) + take(t, LINES[7][0] - .3, LINES[7][0] + 3.0, .6)
    ik['pages'] = take(t, LINES[7][0] + .5, LINES[7][0] + 2.4, .5)
    ik['heart'] = take(t, LINES[7][0] + 3.6, LINES[7][1] - .2, .5)
    # "He's using you": her eyes go down and away for a moment
    dk = take(t, B['doubt'], LINES[9][0] + 1.6, .5)
    head[0] += 12 * dk
    head[2] += 16 * dk
    st = stance_k('kat', t)
    ik['guard'] = st
    lean += 9 * st
    head[0] -= 7 * st
    ln = line_at(t, 'kat')
    mood = ln[4] if ln else ('serious' if t < B['turn'] or t > LINES[4][1] else 'wry')
    if dk > .4:
        mood = 'doubt'
    if t > B['tremor'] and not ln:
        mood = 'serious'
    p['head'] = tuple(head)
    IKW['kat'] = ik
    return loc, yaw + 4 * math.sin(t * .7) * k, p, lean, mood


def hero_state(t):
    y = hero_y(t)
    loc = V(HERO_STOP.x * seg(t, 3.0, 8.5), y, 0)
    yaw = C.yaw_to(loc, loc + V(0, 1, 0)) if t < SLOW0 else C.ang_lerp(180.0, C.yaw_to(HERO_STOP, kat_loc(t)), seg(t, SLOW0, SLOW1 + .5))
    p = C.merge(REL)
    head = [0.0, 0.0, 0.0]
    if t < SLOW1:
        head[0] = -5.0
    ik, lean = {}, 4.0 * (1 - seg(t, SLOW0, SLOW1))
    puff = take(t, SLOW1 - .1, LINES[1][0] - 1.2, .7)                          # a breath, hands to her knees, then up
    ik['knees'] = puff
    lean += 34 * puff
    head[0] -= 26 * puff
    ik['accuse'] = take(t, LINES[6][0] - .1, LINES[6][1] - .1, .35)
    ik['plead'] = take(t, LINES[8][0] - .1, LINES[8][1] + .2, .5)
    lean += 5 * ik['accuse'] + 4 * ik['plead']
    # the tremor: she looks up as the display opens
    up = take(t, B['display'] - .1, B['stance'] + .3, .5)
    head[0] -= 24 * up
    st = stance_k('hero', t)
    ik['guard'] = st
    lean += 9 * st
    head[0] -= 6 * st
    ln = line_at(t, 'hero')
    mood = ln[4] if ln else ('shocked' if up > .3 else 'determined')
    p['head'] = tuple(head)
    IKW['hero'] = ik
    return loc, yaw, p, lean, mood


def pose_chars(S, t):
    leans = {}
    for ch, who, fn in ((S.hero, 'hero', hero_state), (S.kat, 'kat', kat_state)):
        loc, yaw, p, lean, mood = fn(t)
        F.place(ch, O + loc, yaw)
        F.pose(ch, p)
        if who == 'hero' and t < SLOW1:                      # in the air between steps, not pinned to the floor
            z = RUNZ['base'] + RUNZ['a'] * math.cos(phase(t) * 4 * math.pi - RUNZ['ph'])
            ch['arm'].location.z = C.lerp(ch['arm'].location.z, O.z + z, run_w(t))
            bpy.context.view_layer.update()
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


# ------------------------------------------------------------------ camera
def headw(ch, up=0.0):
    return ch['rig'].world('head') + V(0, 0, .08 + up)


def shake_at(t):
    a = t - B['tremor']
    return 0.0 if a < 0 else min(1, a / .4) * math.exp(-max(0, a - 1.3) / .9)


def camera(S, t):
    kh, hh = headw(S.kat, -.1), headw(S.hero, -.1)
    k0, h0 = S.kat['arm'].location.copy(), S.hero['arm'].location.copy()
    k0.z = h0.z = 0
    sh = shake_at(t)
    st = lambda p, a, l: C.set_cam(S, p, a, l, shake=sh * 1.3, t=t)
    if t < B['vault'] - .001:                           # 1a: at her back down the tunnel, toward the light
        k = t / B['vault']
        st(h0 + V(.55 - .3 * k, -2.5 - .3 * k, 1.0 + .25 * k), h0 + V(-.1, 4, 1.25), 26)
        return
    if t < B['at_ped']:                                 # 1b: the pull back: the whole vault, her tiny in it
        k = C.ease((t - B['vault']) / (B['at_ped'] - B['vault']))
        st(O + V(C.lerp(-1.6, -8.5, k), C.lerp(-24.5, -23.5, k), C.lerp(3.0, 8.6, k)),
           O + V(C.lerp(0, .5, k), C.lerp(-6, 6, k), C.lerp(1.6, 4.6, k)), C.lerp(24, 17, k))
        return
    if t < LINES[1][0] - .25:                           # 1c: Katrina at the stone, her back to us; she turns
        k = seg(t, B['at_ped'], B['turned'])
        st(O + V(C.lerp(-.9, -.35, k), C.lerp(1.0, 1.95, k), C.lerp(1.35, 1.5, k)), (kh + V(-.12, 0, -.12 * (1 - k) - .06)), C.lerp(30, 40, k))
        return
    n = line_n(t)
    for t0, m in ((LINES[1][0] - .26, 1), (LINES[3][0] - .31, 3), (B['stance'] - .11, 13)):       # cut to a speaker a moment early
        if t >= t0:
            n = max(n, m)
    to_k = (k0 - h0).normalized()
    perp = V(-to_k.y, to_k.x, 0)                        # her left as she faces Katrina (the -X side)
    if n == 1:                                          # "Katrina Stone, I presume?"
        st(h0 + to_k * 1.9 + perp * .55 + V(0, 0, 1.45), hh, 42)
        return
    if t < LINES[3][0] - .3:                            # over the radiographer's shoulder: Katrina, the pages, the hall
        k = seg(t, LINES[2][0], LINES[2][1])
        st(h0 - to_k * C.lerp(1.5, 1.3, k) + perp * .62 + V(0, 0, 1.62), kh.lerp(hh, .06) + V(0, 0, .1), 32)
        return
    if n == 3:
        st(h0 + to_k * 1.75 + perp * .5 + V(0, 0, 1.46), hh, 44)
        return
    if n == 4 and t < B['step_end'] + .15:              # she walks in between: the pages behind her, then out of sight
        k = seg(t, B['step'], B['step_end'])
        st(O + V(C.lerp(-2.4, -2.0, k), C.lerp(-.6, -.9, k), 1.45), kh.lerp(O + CR.PED + V(0, 0, 1.3), C.lerp(.3, .12, k)), C.lerp(32, 36, k))
        return
    if B['circle'] - .15 <= t < B['circle_end']:        # 3: round the two of them, the vault turning behind
        k = (t - B['circle']) / (B['circle_end'] - B['circle'])
        c = (k0 + h0) / 2
        a = math.radians(C.lerp(122, 229, C.ease(min(1, k * 1.15))))
        r = C.lerp(5.0, 4.5, k)
        st(c + V(math.cos(a) * r, math.sin(a) * r, C.lerp(1.0, 1.35, k)), c + V(0, .2, 1.42), 25)
        return
    if B['tremor'] - .1 <= t < B['stance'] - .1:        # the tremor; the pages flare; the display opens overhead
        if t < B['display'] - .15:
            st(O + V(-1.15, 3.2, 1.75), O + CR.PED + V(0, 0, 1.35), 34)
        else:
            k = seg(t, B['display'] - .15, B['stance'])
            st(h0 + V(-1.3, C.lerp(-2.6, -3.3, k), C.lerp(.75, .85, k)), O + V(.1, 6, C.lerp(3.3, 3.6, k)), 22)
        return
    if t >= B['face_off']:                              # the two of them squared up under the light, wide
        k = seg(t, B['face_off'], LENGTH)
        c = (k0 + h0) / 2
        st(c + V(C.lerp(-4.4, -5.2, k), C.lerp(-2.6, -3.3, k), C.lerp(.7, .85, k)), c + V(.6, 2.2, 2.5), 24)
        return
    who = LINES[n][2]
    if n in (13, 15):                                   # tight, low: ready
        st(k0 - to_k * 1.55 + perp * .28 + V(0, 0, 1.36), kh + V(0, 0, -.02), 48)
    elif n == 14:
        st(h0 + to_k * 1.55 + perp * .28 + V(0, 0, 1.36), hh + V(0, 0, -.02), 48)
    elif n == 9:                                        # the long answer: a slow push in on her
        k = seg(t, LINES[9][0] - 1, LINES[9][1])
        st(k0 - to_k * C.lerp(2.3, 1.45, k) + perp * .4 + V(0, 0, 1.5), kh, C.lerp(40, 46, k))
    elif n in (12,):
        st(k0 - to_k * 1.9 + perp * .5 + V(0, 0, 1.44), kh, 42)
    elif who == 'kat':
        st(h0 - to_k * .95 + perp * .5 + V(0, 0, 1.6), kh, 42)
    else:
        st(k0 + to_k * .95 + perp * .5 + V(0, 0, 1.6), hh, 42)


# ------------------------------------------------------------------ per frame
_REST = {}


def reset_poses(S):
    for ch in (S.hero, S.kat):
        a = ch['arm']
        rest = _REST.setdefault(a.name, {pb.name: pb.matrix_basis.copy() for pb in a.pose.bones})
        for pb in a.pose.bones:
            pb.matrix_basis = rest[pb.name]


def lights(S, t):
    cam = S.cam.location
    dark = 1 - seg(t, 1.6, B['mouth'] + .4)             # in the tunnel the light is all ahead of her
    for ch, rig, key in ((S.hero, S.rig_h, C.lerp(8.0, 3.0, dark)), (S.kat, S.rig_k, 11.0)):
        hd = ch['rig'].world('head')
        F.aim_rig(rig, hd, cam.copy(), key)
        far = (hd - cam).length > 14
        for o in rig.values():
            o.hide_render = far
        rig['Rim'].data.energy *= 1.5
        rig['Fill'].data.energy *= 1.8


def apply(S, t):
    F.SMOOTH = False
    reset_poses(S)
    with J.SceneClock():
        F.STATE['acc'] = {}
        gather(S, t)
        F.STATE['t'] = F.STATE['tn'] = t
        F.STATE['rec'] = None
        leans = pose_chars(S, t)
        for who, ch in (('hero', S.hero), ('kat', S.kat)):
            J.bend(ch['rig'], leans[who])
        F.STATE['acc'] = {}
    ph = (t - B['roll']) / 1.7
    shoulders(S.kat, take(t, B['roll'], B['roll'] + 1.5, .25), max(0, min(1, ph)))
    bpy.context.view_layer.update()
    kat_state(t)
    hero_state(t)
    ik_arms(S)
    glow = seg(t, B['glow'], B['glow'] + 1.2)
    CR.set_pages(S.cr, glow, t, S.page_glow)
    CR.set_display(S.cr, C.clamp((t - B['display']) / (B['display_on'] - B['display'])), t)
    S.cr['drop'](t - B['tremor'] if t > B['tremor'] else None)
    camera(S, t)
    lights(S, t)
    bpy.context.view_layer.update()


BLUR = 5                                             # moments averaged into each frame of the tunnel run (motion blur)


def render(S, t, path):
    sc = bpy.context.scene
    if t >= B['vault'] - .001:
        apply(S, t)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        return
    # The poses are set by script, so Blender's own motion blur can't see them: a half-open shutter, by hand.
    import numpy as np
    keep, acc = sc.eevee.taa_render_samples, 0
    sc.eevee.taa_render_samples = 12
    tmp = path[:-4] + '_sub.png'
    for i in range(BLUR):
        apply(S, min(max(0.0, t + ((i + .5) / BLUR - .5) * .5 / FPS), B['vault'] - .002))
        sc.render.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp)
        px = np.empty(len(im.pixels), np.float32)
        im.pixels.foreach_get(px)
        size = im.size[:]
        bpy.data.images.remove(im)
        acc = acc + px ** 2.2 / BLUR
    os.remove(tmp)
    sc.eevee.taa_render_samples = keep
    im = bpy.data.images.new('Blur', *size)
    im.pixels.foreach_set((acc ** (1 / 2.2)).astype(np.float32))
    im.filepath_raw, im.file_format = path, 'PNG'
    im.save()
    bpy.data.images.remove(im)


def main():
    import time
    S = build()
    if C.opt('--half'):
        bpy.context.scene.render.resolution_percentage = 50
    if C.val('--stills'):
        out = os.path.join(HERE, f'stills_b{ACT}')
        os.makedirs(out, exist_ok=True)
        for s in C.val('--stills').split(','):
            t0 = time.time()
            render(S, float(s), os.path.join(out, f't{float(s):06.2f}.png'))
            print(f'STILL {s} {time.time() - t0:.1f}s', flush=True)
    if C.val('--frames'):
        out = os.path.join(HERE, C.val('--out') or f'frames_b{ACT}')
        os.makedirs(out, exist_ok=True)
        for a, b in (tuple(int(x) for x in r.split('-')) for r in C.val('--frames').split(',')):
            for fr in range(a, b + 1, int(C.val('--step') or 1)):
                p = os.path.join(out, f'f{fr:04d}.png')
                if os.path.exists(p) and not C.opt('--redo'):
                    continue
                render(S, fr / FPS, p)
                print(f'FRAME {fr}', flush=True)


if __name__ == '__main__':
    main()
