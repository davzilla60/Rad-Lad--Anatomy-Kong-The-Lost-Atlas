"""The secret scene "The Fine Print": Katrina, beaten, alone in the giant's cranium; Jasper; a contract; and something in the wall.

  blender -b --python anim/fineprint3d.py -- --who f [--stills 2,30] [--frames a-b,c-d] [--half] [--step n] [--out dir] [--redo]

The set is sets/cranium.py with sets/fine_props.py. Clock, lines and beats: voice/fine_schedule.json (fine_mix.py).
Rigs, faces, stick and mug are the earlier films'. From the script: Jasper comes and goes only by the cut, with no
effect of any kind; the Heart stays in its pouch; the device is left whole. Stills: anim/stills_fp/, frames: anim/frames_fp/.
"""
import json
import math
import os
import sys
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
for d in ('.', '../sets', '../lib'):
    sys.path.insert(0, os.path.join(HERE, d))
if '--mixamo' not in sys.argv:
    sys.argv.append('--mixamo')
import visitor3d as VV                              # noqa: E402  (arm IK)
import overlook3d as OF                             # noqa: E402  (arm_to: a hand to a place, palm and all)
import cranium as CR                                # noqa: E402
import fine_props as FP                             # noqa: E402
import talk_mouth                                   # noqa: E402
import bpy                                          # noqa: E402
from mathutils import Matrix, Vector                # noqa: E402

F, J, C, faces = VV.F, VV.J, VV.C, VV.faces
V, seg, take, lerp = C.V, C.seg, C.take, C.lerp
FPS = 24
VOICE = os.path.join(HERE, '..', 'voice')
with open(os.path.join(VOICE, 'fine_schedule.json'), encoding='utf-8') as f:
    SCHED = json.load(f)
LENGTH, B = SCHED['length'], SCHED['beats']
LINES = [(r['start'], r['end'], r['who'], r['text'], r['mood']) for r in SCHED['lines']]
S_, E_ = [l[0] for l in LINES], [l[1] for l in LINES]
with open(os.path.join(VOICE, 'fine_lipsync.json'), encoding='utf-8') as f:
    SYNC = json.load(f)
O = V(600.0, 0.0, 0.0)
IKW = {'kat': {}, 'jasper': {}}
YAW = 1                                             # which way 'head' y turns: + to the left

# ------------------------------------------------------------------ the floor plan (local)
D = V(.63, -.78, 0).normalized()                    # from her to him
SD = V(D.y, -D.x, 0)                                # to her right: the camera's side of them; the pedestal is beyond them
SEAT = V(-2.0, 3.1, 0)
K_UP = SEAT + D * .42                               # on her feet
J_AT = K_UP + D * 2.35
PAPER = K_UP + D * 1.02 - SD * .42 + V(0, 0, 1.40)
SENS = FP.SENSOR
K_SPOT = J_AT - D * .75                             # looking down at where he was
K_WALL = [V(-6.35, 1.7, 0), V(-6.55, .55, 0), V(-6.72, -.55, 0)]
K_KNEEL = V(-7.30, -1.50, 0)
K_FACE = V(-8.0, -2.26, 0)                          # which way she kneels: along the wall as much as into it
WIDE0, WIDE1 = V(.5, -13.2, 0), V(0, -30.5, 0)
# (from, to, points, how much the walk turns the body the way it goes)
LEGS = [(B['to_spot'], B['at_spot'], [K_UP, K_SPOT], 1.0),
        (B['to_wall'], B['at_wall'], [K_SPOT, V(-3.3, 1.05, 0), K_WALL[0]], 1.0),
        (S_[60] + 2.9, S_[60] + 4.3, [K_WALL[0], K_WALL[1]], .75),
        (E_[60] - 1.2, E_[60] + .2, [K_WALL[1], K_WALL[2]], .75),
        (B['freeze'] + .45, B['kneel'] + .15, [K_WALL[2], K_KNEEL], .6),
        (B['leave'], B['wide'] - .02, [K_KNEEL, V(-6.2, -2.6, 0), V(-4.3, -4.2, 0)], 1.0),
        (B['wide'], LENGTH + 1.0, [WIDE0, V(.2, -20, 0), WIDE1], 1.0)]


def line_n(t):
    n = -1
    for i, l in enumerate(LINES):
        if l[0] - .16 <= t:
            n = i
    return n


def line_at(t, who):
    for l in LINES:
        if l[2] == who and l[0] - .2 <= t <= l[1] + .35:
            return l
    return None


# ------------------------------------------------------------------ where she is
_LEG = {}


def leg_at(i, t):
    t0, t1, pts, turn = LEGS[i]
    if i not in _LEG:
        P = [q[0] for q in F.ak.catmull([V(*p) for p in pts], 20)] if len(pts) > 2 else [pts[0].lerp(pts[1], k / 20) for k in range(21)]
        c = [0.0]
        for a, b in zip(P, P[1:]):
            c.append(c[-1] + (b - a).length)
        _LEG[i] = P, c
    P, c = _LEG[i]
    T, r = t1 - t0, min(.6, (t1 - t0) * .3)
    u = min(max(t - t0, 0), T)
    if i == len(LEGS) - 1:                                                        # already walking as we cut to her
        d, w = u / T * c[-1], 1.0
    else:
        d = u * u / (2 * r) if u < r else u - r / 2 if u < T - r else T - r - (T - u) ** 2 / (2 * r)
        d *= c[-1] / (T - r)
        w = min(1.0, u / .35, (T - u) / .35) if 0 < u < T else 0.0
    k = next((j for j in range(1, len(c)) if c[j] >= d - 1e-9), len(c) - 1)
    q = (d - c[k - 1]) / max(c[k] - c[k - 1], 1e-9)
    return P[k - 1].lerp(P[k], q), C.yaw_to(P[max(0, k - 3)], P[min(len(P) - 1, k + 3)]), d, w


def where(t):
    """(place, heading, metres, walking 0..1, how far it turns the body)"""
    if t < LEGS[0][0]:
        return SEAT.lerp(K_UP, seg(t, B['stand'], B['stood'])), 0.0, 0.0, 0.0, 0.0
    for i in range(len(LEGS) - 1, -1, -1):
        if t >= LEGS[i][0]:
            p, h, d, w = leg_at(i, t)
            return p, h, d + i * .4, w, LEGS[i][3]


def here(t):
    """Is Jasper there?"""
    return B['cut_j'] - .02 <= t < B['away'] + .14            # the last shot of her alone hides his going; the next one is empty from its first frame


def kat_yaw(t):
    loc, head, _, walk, turn = where(t)
    fix = lambda p: C.yaw_to(loc, V(*p))
    to_j = fix(J_AT)
    y = C.yaw_to(SEAT, SEAT + D) - 14 + 14 * seg(t, B['jerk'], B['jerk'] + .4)
    for t0, tgt, d in ((B['ped'], fix(CR.PED), 1.2), (S_[37] + .5, to_j, .9), (B['follow'], fix(SENS), .9), (B['away'], to_j, .8), (B['at_spot'] - .1, fix(J_AT), .3),
                       (B['entrance'], fix((0, -28, 0)), 1.0), (B['at_wall'] - .3, fix((-9.5, 1.3, 0)), .8), (B['freeze'], fix(SENS), .4), (B['kneel'], fix(K_FACE), .9), (B['look_back'], fix(J_AT), .8), (B['pulse'], fix(K_FACE), .9)):
        y = C.ang_lerp(y, tgt, seg(t, t0, t0 + d) * (.3 if t0 == B['look_back'] else .62 if t0 == B['ped'] else 1))
    k = 0.0
    for t0, t1, _, tn in LEGS:
        k = max(k, tn * take(t, t0 - .2, t1 - .1, .45))
    if t >= B['wide']:
        k = 1.0
    return C.ang_lerp(y, head, k)


# ------------------------------------------------------------------ build
def contact_shadows(coll):
    """Jasper stands in the shade, where no lamp throws a shadow: a soft dark patch under each boot and the stick, so he stands ON the floor."""
    m = bpy.data.materials.new('Contact')
    m.use_nodes = True
    m.surface_render_method = 'BLENDED'
    nt = m.node_tree
    nt.nodes.clear()
    new, link = nt.nodes.new, nt.links.new
    tc, ln, rmp, mul, tr, em, mix, out = (new('ShaderNode' + k) for k in ('TexCoord', 'VectorMath', 'MapRange', 'Math', 'BsdfTransparent', 'Emission', 'MixShader', 'OutputMaterial'))
    ln.operation = 'LENGTH'
    rmp.interpolation_type = 'SMOOTHERSTEP'
    for i, v in ((1, .22), (2, 1.0), (3, 1.0), (4, 0.0)):
        rmp.inputs[i].default_value = v
    mul.operation = 'MULTIPLY'
    em.inputs['Color'].default_value = (.018, .011, .006, 1)
    link(tc.outputs['Object'], ln.inputs[0])
    link(ln.outputs['Value'], rmp.inputs[0])
    link(rmp.outputs[0], mul.inputs[0])
    link(new('ShaderNodeObjectInfo').outputs['Alpha'], mul.inputs[1])                 # (each patch's own strength)
    link(mul.outputs[0], mix.inputs[0])
    link(tr.outputs[0], mix.inputs[1])
    link(em.outputs[0], mix.inputs[2])
    link(mix.outputs[0], out.inputs['Surface'])
    obs = []
    for name in ('Left', 'Right', 'stick', 'body'):
        me = bpy.data.meshes.new('Contact' + name)
        me.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
        me.materials.append(m)
        o = bpy.data.objects.new('Contact' + name, me)
        o.visible_shadow = False
        o.color = (1, 1, 1, .58 if name == 'body' else .85)
        coll.objects.link(o)
        obs.append(o)
    return obs


def set_contact(S, t):
    on = here(t)
    pb = S.jas['arm'].pose.bones
    w = S.jas['arm'].matrix_world
    spots = []
    for side in ('Left', 'Right'):
        a, b = (w @ pb['mixamorig:' + side + n].head for n in ('Foot', 'ToeBase'))
        d = V(b.x - a.x, b.y - a.y, 0)
        c = a.lerp(b, .62)
        spots.append((c, .33, .23, math.atan2(d.y, d.x)))
    mid = (spots[0][0] + spots[1][0]) / 2
    spots += [(S.cane.location, .10, .10, 0), (mid, .72, .60, 0)]
    for i, (o, (c, sx, sy, r)) in enumerate(zip(S.contact, spots)):
        z = O.z + float(CR.floor_z(c.x - O.x, c.y - O.y))
        o.location = (c.x, c.y, z + .004 + .001 * i)
        o.rotation_euler = (0, 0, r)
        o.scale = (sx, sy, 1)
        o.hide_render = not on or (i == 2 and S.cane.location.z > z + .05)


def soft_mouth():
    """The inside of her mouth: a warm shade instead of near black, and it opens a little less. In this dim light it read as a beard."""
    near = lambda a, b: all(abs(x - y) < .002 for x, y in zip(a, b))
    hits = 0
    for m in bpy.data.materials:
        if not m.use_nodes or not any(n.name == 'Open' for n in m.node_tree.nodes):
            continue
        for n in m.node_tree.nodes:
            if n.type == 'MIX':
                for i in (6, 7):
                    for was, now in (((.055, .010, .012), (.36, .105, .07)), ((.42, .085, .085), (.55, .16, .14)), ((.13, .028, .018), (.38, .14, .085))):
                        if near(n.inputs[i].default_value, was):
                            n.inputs[i].default_value = (*now, 1)
                            hits += 1
            elif n.type == 'MATH' and n.operation == 'MULTIPLY' and abs(n.inputs[1].default_value - 12.5) < 1e-4:
                n.inputs[1].default_value = 8.0
                hits += 1
    print('MOUTH', hits, flush=True)


def build():
    S = J.build()
    C.LINES[:] = LINES
    faces.SYNC = {'f': SYNC, 'm': SYNC}
    faces.MOODS.update({'annoyed': (0, .6, 0), 'angry': (0, 1.0, 0), 'serious': (0, .4, 0), 'sad': (.45, .1, 0), 'doubt': (.35, .3, 0), 'delight': (.75, 0, 1.0), 'soft': (.25, 0, .35)})
    rig = F.tripo_rig.Rig('heroine', VV.K_HEIGHT)
    S.kat = dict(arm=rig.arm, face={}, expressions={}, rig=rig, who='kat')
    S.kat['face3d'] = faces.Face(rig, 'heroine', 'kat')
    S.kat['hands'] = F.hands.Hands(rig)
    talk_mouth.upgrade(S.kat['face3d'], rig, 'heroine')
    soft_mouth()
    S.rig_k = F.light_rig('Kat', '#f1f2ff', '#ffe0b0')
    F.HEAD_FIX.update(kat=3.0, jasper=3.0)
    F.BLINK_SEED['kat'] = 7
    for lr in (S.rig_k, S.rig_j):
        lr['Key'].data.color = F.ak.lin('#f3efff')[:3]
        lr['Fill'].data.color = F.ak.lin('#e6ecff')[:3]
    coll = bpy.data.collections.new('FinePrint')
    bpy.context.scene.collection.children.link(coll)
    FP.dusty(S.kat)
    FP.loose_hair(S.kat, coll)
    keep = {S.cane, S.mug, S.cam}
    for ch in (S.kat, S.jas):
        keep.add(ch['arm'])
        keep.update(ch['arm'].children_recursive)
    for lr in (S.rig_k, S.rig_j):
        keep.update(lr.values())
    for o in bpy.context.scene.objects:
        if o not in keep:
            o.hide_render = True
    S.cr = CR.build(coll, O, S.pages['obs'][0])
    for o in S.cr['pages']:                                                          # the pages are gone
        o.hide_render = True
    CR.set_display(S.cr, 0.0, 0.0)
    S.cr['pages_light'].data.energy = 0
    next(n for n in S.cr['M']['rune'].node_tree.nodes if n.type == 'EMISSION').inputs['Strength'].default_value = .02
    for o in S.cr['frags']:                                                          # none under the seat or in the wall
        p = o.location - O
        if p.x < -6.2 and -6.5 < p.y < 4.5 or (p - SEAT).length < 2.6:
            o.hide_render = True
    for o in S.cr['plants']:
        p = o.location - O
        if p.x < -6 and -5.5 < p.y < 3.5:
            o.hide_render = True
    S.fp = FP.build(coll, O, S.cr, SEAT + D * .015 - SD * .75, (SD.x, SD.y, 0))
    r = S.fp['paper']['root']
    r.location = O + PAPER
    r.rotation_euler = (0, 0, math.atan2(-D.y, -D.x) + math.pi / 2)                  # its face (-Y) to her
    F.GRIP_TIMES.update({('jasper', 'R'): [(-1, 999, 'fist')], ('jasper', 'L'): [],
                         ('kat', 'R'): [(-1, B['lean'], 'flat'), (B['heart'], B['heart_end'], 'flat'), (B['reach'], B['palm'], 'pinch'), (B['palm'], B['close_hand'], 'open'), (B['close_hand'], 999, 'fist')],
                         ('kat', 'L'): [(B['jerk'], S_[7], 'fist')]})
    F.mixamo_layers = layers
    F.apply_grips = VV.apply_grips
    F.OPEN_ARM = {}
    F.WALKS['jasper'] = F.WALKS['kat'] = []
    F.ACTS['jasper'] = F.ACTS['kat'] = []
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    S.cam.data.clip_start, S.cam.data.clip_end = .02, 400
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = .22
    e = sc.eevee
    e.volumetric_start, e.volumetric_end = .5, 70
    e.volumetric_tile_size, e.volumetric_samples = '8', 72
    e.use_volumetric_shadows, e.volumetric_shadow_samples = True, 24
    for o in S.cr['fills']:                                                          # quieter than the fight: more shade between the shafts
        o.data.energy *= .72
    S.cr['sun'].data.energy *= .58
    S.cr['sun'].data.volume_factor *= 1.9
    li = bpy.data.lights.new('DevKey', 'POINT')
    li.color, li.energy, li.shadow_soft_size, li.volume_factor = F.ak.lin('#e4e6ff')[:3], .75, .05, 0.0
    S.dev_key = bpy.data.objects.new('DevKey', li)
    S.contact = contact_shadows(coll)
    S.only_kat = bpy.data.collections.new('OnlyKat')
    for o in [S.kat['arm'], *S.kat['arm'].children_recursive]:
        S.only_kat.objects.link(o)
    coll.objects.link(S.dev_key)
    print('FINE PRINT built', len(LINES), 'lines', LENGTH, 's', flush=True)
    return S


# ------------------------------------------------------------------ clips
def sit_k(t):
    return 1 - seg(t, B['stand'], B['stood'] - .15)


def kneel_k(t):
    return seg(t, B['kneel'], B['knelt']) * (1 - seg(t, B['rise'], B['rise'] + 1.1))


def layers(ch, values, t):
    who = ch['who']
    tn = F.STATE.get('tn', t)
    is_arm = F.is_arm
    leg = lambda n: any(n.endswith(x) for x in ('UpLeg', 'Leg', 'Foot', 'ToeBase')) or n == 'Hips'
    stick = lambda n: who == 'jasper' and is_arm(n) and n.startswith('Right')
    k = max(sit_k(t), kneel_k(t)) if who == 'kat' else 0.0
    out = [(F.CLIPS['Breathing Idle'], tn + {'jasper': 2.3, 'kat': 3.1}[who], lambda n: 0.0 if n in ('Neck', 'Head') or stick(n) else 1 - k if leg(n) else 1.0)]
    if who == 'jasper':                                                               # he stands like a post: feet and hips held, only a little breath above
        body = lambda n: not (n in ('Neck', 'Head') or stick(n))
        out = [(F.CLIPS['Breathing Idle'], 2.3, lambda n: float(body(n))), (F.CLIPS['Breathing Idle'], tn + 2.3, lambda n: .22 if body(n) and not leg(n) else 0.0)]
    l = next((l for l in LINES if l[2] == who and l[0] <= t <= l[1]), None)
    if l:
        i = LINES.index(l)
        env = min(1.0, (t - l[0]) / .3, (l[1] - t) / .3)
        amt = .9 if who == 'jasper' else 0.0 if t < B['jerk'] else .25 if k > .5 else .7
        if who == 'kat' and i >= 61:
            amt = 0.0
        out.append((F.CLIPS['Talking'], tn - l[0] + 5.0 + 3.3 * i, lambda n: 0.0 if stick(n) or leg(n) else env * amt if is_arm(n) else env * (.4 if who == 'kat' else .1) * amt if 'Spine' in n else 0.0))
    if who == 'kat':
        _, _, d, w, _ = where(t)
        if w > 0:
            clip = F.CLIPS['Walking']
            out.append((clip, d / F.mixamo_clip.ground_speed(ch['rig'], clip), lambda n: w))
    return out


# ------------------------------------------------------------------ gestures
_bf = VV._bf
GEST = {
    'pouch': {'R': (lambda b: b['H'] + b['R'] * .205 + b['F'] * .085 + b['U'] * .035, lambda b: b['sR'] + b['R'] * .45 - b['U'] * .3 - b['F'] * .35, lambda b: -b['U'] * .9 + b['F'] * .25 - b['R'] * .1)},
    # sitting: a hand on the pouch, a hand on her knee; then elbows to knees
    'sitpouch': {'R': (lambda b: b['H'] + b['R'] * .215 + b['F'] * .06 + b['U'] * .08, lambda b: b['sR'] + b['R'] * .5 - b['F'] * .4 - b['U'] * .2, lambda b: -b['U'] * .75 + b['F'] * .5)},
    'knee': {'L': (lambda b: b['H'] + b['F'] * .30 - b['R'] * .12 + b['U'] * .12, lambda b: b['sL'] - b['R'] * .5 - b['U'] * .2, lambda b: b['F'] * .7 - b['U'] * .6)},
    'elbows': {'R': (lambda b: b['H'] + b['F'] * .46 + b['R'] * .035 + b['U'] * .13, lambda b: b['H'] + b['R'] * .34 + b['F'] * .20, lambda b: b['F'] * .5 - b['R'] * .5 - b['U'] * .6),
               'L': (lambda b: b['H'] + b['F'] * .46 - b['R'] * .035 + b['U'] * .10, lambda b: b['H'] - b['R'] * .34 + b['F'] * .20, lambda b: b['F'] * .5 + b['R'] * .5 - b['U'] * .6)},
    'brace': {'R': (lambda b: b['H'] + b['R'] * .27 - b['F'] * .02 + b['U'] * .04, lambda b: b['sR'] + b['R'] * .5 - b['F'] * .5, lambda b: b['R'] * .3 - b['U'] * .8 + b['F'] * .4),
              'L': (lambda b: b['H'] - b['R'] * .27 - b['F'] * .02 + b['U'] * .04, lambda b: b['sL'] - b['R'] * .5 - b['F'] * .5, lambda b: -b['R'] * .3 - b['U'] * .8 + b['F'] * .4)},
    'hip': {'R': (lambda b: b['H'] + b['R'] * .185 + b['U'] * .10 - b['F'] * .01, lambda b: b['sR'] + b['R'] * .9 - b['U'] * .25 - b['F'] * .35, lambda b: -b['R'] * .45 - b['U'] * .75 + b['F'] * .45)},
    'accuse': {'R': (lambda b: b['sR'] + b['F'] * .36 - b['U'] * .06 - b['R'] * .02, lambda b: b['sR'] + b['R'] * .3 - b['U'] * .5, lambda b: b['F'])},
    'plead': {'R': (lambda b: b['sR'] + b['F'] * .28 + b['R'] * .08 - b['U'] * .2, lambda b: b['sR'] + b['R'] * .25 - b['U'] * .5),
              'L': (lambda b: b['sL'] + b['F'] * .28 - b['R'] * .08 - b['U'] * .2, lambda b: b['sL'] - b['R'] * .25 - b['U'] * .5)},
    'wall': {'L': (lambda b: b['sL'] + b['F'] * .40 - b['U'] * .02 - b['R'] * .02, lambda b: b['sL'] - b['R'] * .4 - b['U'] * .6, lambda b: b['F'] * .4 + b['U'] * .9)},
    'onknee': {'L': (lambda b: b['H'] + b['F'] * .33 - b['R'] * .10 + b['U'] * .10, lambda b: b['sL'] - b['R'] * .5 - b['U'] * .2)},
    # his free hand
    'show': {'L': (lambda b: b['sL'] + b['F'] * .24 - b['R'] * .20 - b['U'] * .10, lambda b: b['sL'] - b['R'] * .5 - b['U'] * .6, lambda b: b['F'] * .5 - b['R'] * .6 + b['U'] * .5)},
    'finger': {'L': (lambda b: b['sL'] + b['F'] * .29 - b['R'] * .16 - b['U'] * .05, lambda b: b['sL'] - b['R'] * .4 - b['U'] * .7, lambda b: b['U'])},
    'secret': {'L': (lambda b: b['sL'] + b['F'] * .25 - b['R'] * .10 + b['U'] * .02, lambda b: b['sL'] - b['R'] * .5 - b['U'] * .7, lambda b: b['U'] + b['F'] * .25)},
    'bow': {'L': (lambda b: _bf(b, .13, -.01, -.05), lambda b: b['sL'] - b['R'] * .5 - b['U'] * .3, lambda b: b['R'] * .9 + b['U'] * .1)},
    'back': {'L': (lambda b: b['H'] - b['R'] * .10 - b['F'] * .15 + b['U'] * .10, lambda b: b['sL'] - b['R'] * .7 - b['F'] * .5 - b['U'] * .2, lambda b: b['R'] * .8 - b['U'] * .4)},
}


def ik_arms(S):
    for who, ch in (('kat', S.kat), ('jasper', S.jas)):
        ws = {g: w for g, w in IKW[who].items() if w > 1e-3}
        if not ws:
            continue
        b = VV.body(ch)
        for side in 'RL':
            tw = [(GEST[g][side], w) for g, w in ws.items() if side in GEST[g]]
            if not tw:
                continue
            tot = sum(w for _, w in tw)
            vec = lambda i, fs: sum((fn[i](b) * w for fn, w in fs), Vector()) / sum(w for _, w in fs)
            hd = [x for x in tw if len(x[0]) > 2]
            VV.ik_arm(ch, side, vec(0, tw), vec(1, tw), min(1.0, tot), vec(2, hd) if hd else None)


# ------------------------------------------------------------------ poses
def kat_state(t):
    loc = where(t)[0]
    sit, kn = sit_k(t), kneel_k(t)
    p = C.merge(C.REL)
    for n, a, b in (('thigh.L', 80, 84), ('shin.L', -78, -86), ('thigh.R', 86, -4), ('shin.R', -88, -92)):
        p[n] = (a * sit + b * kn, 0, (4 if n == 'thigh.L' else -5 if n == 'thigh.R' else 0) * sit)
    hx = hy = hz = 0.0
    ik = {}
    first = 1 - seg(t, B['jerk'], B['jerk'] + .32)                                 # before anybody speaks to her
    deep = seg(t, B['lean'], B['lean'] + 1.0)
    lean = (15 + 19 * deep) * first * (t < B['stand']) + 5 * sit * (1 - first)
    hx += first * (24 - 5 * deep)
    hz += first * 13 * math.sin((t - B['shake']) * 4.6) * take(t, B['shake'], B['shake'] + 1.5, .3)
    look = take(t, B['pouch'], E_[2] + .5, .4)                                      # to the pouch
    hy, hz = hy, hz - 26 * look
    hx += 9 * look
    ik['sitpouch'] = first * (1 - deep)
    ik['knee'] = first * (1 - deep) + .9 * sit * (1 - first) * (1 - take(t, B['jerk'], S_[8], .3))
    ik['elbows'] = first * deep
    ik['brace'] = take(t, B['jerk'], S_[9] + .5, .3)
    lean -= 9 * take(t, B['jerk'], S_[7] + 1.0, .25)
    hx -= 5 * take(t, B['jerk'], S_[7] + .6, .25)
    hz += 9 * take(t, S_[13], E_[13], .4)                                           # not in the mood: she looks away
    hx += 8 * take(t, S_[13] + .8, E_[13] + .5, .5) + 10 * take(t, E_[17] - .3, S_[18] + 2.5, .6)
    ik['accuse'] = take(t, S_[25] - .1, E_[25], .3) * .9
    lean += 6 * ik['accuse']
    ik['hip'] = take(t, S_[26] + .4, B['heart'] - 1.7, .5) * (1 - take(t, S_[29] - .1, S_[29] + 3.4, .4)) + take(t, S_[40] - .2, S_[47] + 2, .6)
    ik['plead'] = take(t, S_[29], S_[29] + 3.2, .4) + take(t, S_[23], E_[23], .3) * .8 + take(t, S_[32], E_[32], .4) * .7
    ik['pouch'] = take(t, B['heart'], B['heart_end'], .45) + take(t, B['to_pouch'], B['to_pouch'] + .01, .01) * 0
    hx += 13 * take(t, B['heart'], S_[30] + 3.2, .5)
    hz -= 14 * take(t, B['heart'], S_[30] + 3.2, .5)
    rd = take(t, B['doc_on'] - .3, B['dim'] + .3, .5)                               # the contract hangs a little to her left
    on = 1 - max(take(t, S_[23] - .1, E_[23], .3), take(t, S_[25] - .1, E_[25] + .2, .25), take(t, S_[28], B['tap43'] - .2, .4), take(t, S_[34] + 1, S_[34] + 4.5, .4))
    hz += 19 * rd * on
    hx += 5 * rd * on
    hz += 4 * rd * on * math.sin(t * 1.5) * take(t, B['reread'], B['reread'] + 2.4, .4)
    slump = seg(t, B['stood'], B['stood'] + 1) * (1 - seg(t, B['reread'] + .3, B['reread'] + 1.6))     # and then her shoulders ease
    lean += 6 * slump - 2 * take(t, B['reread'] + .6, S_[38], .8)
    hx -= 9 * take(t, S_[47] + 1, B['follow'], .9) * .4
    # nobody there
    hz += 30 * math.sin((t - B['away']) * 1.9) * take(t, S_[57] + .7, B['to_spot'] + .2, .4)
    hx += 17 * take(t, B['at_spot'] - .5, B['entrance'], .5)
    hx -= 10 * take(t, E_[59] - 1.8, E_[59], .5)
    # along the wall: up, down, up
    u = take(t, B['at_wall'], B['freeze'], .5)
    hx += u * (-11 + 19 * math.sin((t - B['at_wall']) * 1.15))
    hz += u * 17 * math.sin((t - B['at_wall']) * .9 + .6)
    ik['wall'] = .92 * (take(t, B['at_wall'] + .5, S_[60] + 2.8, .5) + take(t, S_[60] + 4.3, E_[60] - 1.2, .5))
    lean += 6 * u
    f = seg(t, B['freeze'], B['freeze'] + .25)
    lean += (13 * f * (1 - kn * .5) + 3 * kn) * (t < B['rise'])
    hx += 14 * f * (1 - kn * .4) * (1 - seg(t, B['palm'], B['palm'] + .5))
    ik['onknee'] = kn
    lean += 21 * take(t, B['reach'] - .5, B['palm'] + .3, .6)
    hold = seg(t, B['palm'] - .1, B['palm'] + .6)
    lk = take(t, B['look_back'], B['pulse'] + .1, .5)
    hx += 21 * hold * (1 - lk) * (1 - .55 * seg(t, S_[64], S_[64] + 1)) * (1 - seg(t, B['laugh'] - .2, B['laugh'] + .4))
    hz += 58 * lk
    tp = take(t, B['to_pouch'], S_[64] + 1.9, .5)
    hx, hz = hx + 6 * tp, hz - 28 * tp
    hx -= 9 * take(t, B['laugh'], B['laugh'] + .7, .2)
    ln = line_at(t, 'kat')
    n = LINES.index(ln) if ln else None
    mood = ln[4] if ln else ('sad' if t < B['jerk'] else 'shocked' if t < S_[7] + 1.5 else 'annoyed' if t < S_[13] else 'doubt' if t < B['stood'] else 'shocked' if B['doc'] < t < S_[24] else
                             'serious' if t < B['read43'] else 'doubt' if t < S_[36] else 'soft' if t < S_[45] + 5 else 'serious' if t < B['away'] else 'shocked' if t < B['to_spot'] else
                             'doubt' if t < B['blink'] else 'shocked' if t < B['turned'] else 'serious')
    if n in (45, 42):
        mood = 'soft'
    p['head'] = (hx, YAW * hz, hy)
    IKW['kat'] = {g: min(1.0, max(0.0, w)) for g, w in ik.items()}
    return loc, kat_yaw(t), p, lean, mood


# what his stick does: (time, place on the page) while he scrolls and taps
def aim_at(S, t):
    """(world point his stick points to, how much it points)"""
    D_ = S.fp['paper']
    k = take(t, B['flick'] - .12, B['doc_on'] + .2, .25)
    if k > 0:
        u = seg(t, B['flick'], B['doc'] + .3)
        return D_['root'].matrix_world.translation + V(0, 0, lerp(-.9, .75, u)) + O * 0, k
    a, b = B['scroll'] - .3, B['back42']
    k = take(t, a, b, .35)
    if k > 0:
        u = seg(t, B['scroll'], B['scroll_end'])
        w = math.sin(min(u, .999) * math.pi * 3)
        z = lerp(.35 + .35 * w, .12, seg(t, B['c42'] - .5, B['c42']))
        return D_['root'].matrix_world @ V(.52, -.0, z), k
    k = take(t, B['tap43'] - .55, B['read43'] + .8, .3)
    if k > 0:
        return D_['root'].matrix_world @ V(.46, 0, -.12), k
    k = take(t, B['dim'] - .5, B['dimmed'], .3)
    if k > 0:
        return D_['root'].matrix_world @ V(.3, 0, lerp(.4, -.5, seg(t, B['dim'] - .2, B['dimmed'] - .4))), k
    k = take(t, B['stick'], B['gone'] + 1, .45)
    if k > 0:
        return O + SENS + V(0, 0, .2), k
    return O, 0.0


def tap_at(t):
    """The little push of a tap."""
    return max(0.0, 1 - abs(t - B['tap43']) / .14) + max(0.0, 1 - abs(t - B['c42']) / .14)


def jas_state(t):
    ik, lean = {}, 7.0
    hx, hz = 3.0, 0.0
    p = C.merge(C.REL, J.CANE_R)
    yaw = C.ang_lerp(C.yaw_to(J_AT, K_UP), C.yaw_to(J_AT, SENS), .62 * seg(t, B['stick'] - .1, B['stick'] + .7))
    bow = take(t, B['bow'], B['bow'] + 1.35, .5)
    lean += 24 * bow
    hx += 9 * bow
    ik['bow'] = bow
    sv = take(t, B['survey'], B['survey_end'], .6)                                    # round and up at it all, approvingly
    hx -= 19 * sv
    hz += 34 * sv * math.sin((t - B['survey']) * .95)
    ik['show'] = take(t, S_[5], E_[5], .4) + take(t, S_[7] + .3, E_[7] - .4, .4) * .9 + take(t, S_[12] + .8, S_[12] + 3.4, .5) + take(t, S_[20], E_[20], .35) + take(t, S_[22] + 1.0, E_[22], .4) * .8 + \
        take(t, S_[31] + .1, E_[31], .4) * .8 + take(t, S_[39], S_[39] + 2.6, .4) + take(t, S_[43] + .8, E_[43], .4) + take(t, S_[46] + 1.6, E_[46], .4) * .7 + take(t, S_[53], S_[53] + 2.6, .4)
    ik['finger'] = take(t, S_[16] + 1.7, S_[16] + 4.6, .4) * .8 + take(t, S_[28] + 1.4, E_[28], .4) * .8 + take(t, S_[34] + .3, S_[34] + 3.4, .4) + take(t, S_[51] + 6.6, E_[51], .5) * .8
    k = take(t, S_[18] + 3.6, E_[18], .4) + take(t, S_[49], E_[49], .5) + take(t, S_[55] + 1.9, E_[55], .5)
    ik['secret'] = k * .9
    lean += 6 * k
    bk = take(t, B['knees'] + .15, E_[44] + .15, .4)                                  # those knees
    ik['back'] = bk
    lean -= 11 * bk
    hx -= 5 * bk
    away = take(t, S_[24], S_[24] + 2.6, .4)                                          # busy with the contract: he doesn't look up
    pt = max(take(t, B['doc_on'], S_[22] + 1.0, .3), take(t, B['scroll'], B['c42'] + .5, .4), take(t, B['tap43'] - .4, S_[34] - .4, .4))
    hz -= 16 * pt
    hx += 6 * away
    hz -= 40 * take(t, B['stick'] + .2, B['follow'] + 1.2, .4) * 0
    hx += 4 * take(t, E_[10] - .2, E_[11], .4)
    ln = line_at(t, 'jasper')
    mood = ln[4] if ln else ('amused' if t < S_[47] else 'neutral')
    if ln and LINES.index(ln) in (7, 9, 12, 20, 31, 43):
        mood = 'delight'
    if S_[34] - .3 < t < S_[37]:
        mood = 'soft'
    p['head'] = (hx, YAW * hz, 0)
    IKW['jasper'] = {g: min(1.0, max(0.0, w)) for g, w in ik.items()}
    return J_AT.copy(), yaw, p, lean, mood


def pose_chars(S, t):
    leans = {}
    for ch, who, fn in ((S.kat, 'kat', kat_state), (S.jas, 'jasper', jas_state)):
        if who == 'jasper' and not here(t):
            continue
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
        if (st < B['wide']) != (t < B['wide']):                                      # a cut in time: nothing blends across it
            continue
        F.STATE['t'] = F.STATE['tn'] = st
        F.STATE['rec'] = {}
        pose_chars(S, st)
        for who, qs in F.STATE['rec'].items():
            acc.setdefault(who, []).append((w, qs))
    F.STATE['rec'] = None
    F.STATE['acc'] = acc


def foot(ch, name, deg, toe=0.0):
    pbs = ch['arm'].pose.bones
    for n, d in ((name + 'Foot', deg), (name + 'ToeBase', toe)):
        if abs(d) < .1:
            continue
        bpy.context.view_layer.update()
        pb = pbs['mixamorig:' + n]
        h = pb.head.copy()
        pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(d), 4, 'X') @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


# ------------------------------------------------------------------ the stick
def place_cane(S, t):
    pt, k = aim_at(S, t)
    ch, L_ = S.jas, S.cane['L']
    ahead, right = OF.facing(S)
    if k > 0:
        b = VV.body(ch)
        d = (pt - b['sR']).normalized()
        VV.ik_arm(ch, 'R', b['sR'] + d * (.36 + .06 * tap_at(t)) - V(0, 0, .05), b['sR'] + right * .5 - V(0, 0, .8), k, d)
    c, n, _, a = ch['hands'].palm('Right')
    top = c + n * .026
    tip = V(top.x, top.y, O.z) + ahead * .1
    axis = top - tip
    if k > 0:
        d = (pt - top).normalized()
        dr = ((tip - top).normalized().lerp(d, k)).normalized()
        ln = lerp(axis.length, L_ * .88, k)
        tip, top = top + dr * ln, top - dr * (L_ * .12 * k)
        axis = top - tip
    S.cane.location = tip
    S.cane.rotation_euler = axis.to_track_quat('Z', 'Y').to_euler()
    S.cane.scale = (1, 1, axis.length / L_)


# ------------------------------------------------------------------ the device
def blink_at(t):
    if t < B['blink'] - .1:
        return 0.0
    if t > B['pulse'] - .3 and t < B['pulse'] + 1.4:                                # it pulses again in her hand
        return math.exp(-((t - B['pulse'] - .35) / .22) ** 2) + math.exp(-((t - B['pulse'] - 1.1) / .16) ** 2) * .7
    u = (t - B['blink']) % 1.7
    return math.exp(-((u - .15) / .10) ** 2) if t < B['pull'] or t > B['pulse'] else 0.35 * math.exp(-((u - .15) / .10) ** 2)


def set_device(S, t):
    """In the wall; then between her finger and thumb; then on her palm, where she turns it over."""
    dev = S.fp['dev']
    wall = Matrix.Translation(O + SENS)
    ch, hs = S.kat, S.kat['hands']
    shim = SimpleNamespace(jas=ch)
    b = VV.body(ch)
    re, pl, pa = seg(t, B['reach'], B['pull'] - .15), seg(t, B['free'] - .35, B['free'] + .15), seg(t, B['palm'], B['palm'] + .75)
    out_, cl = seg(t, B['rise'] - .1, B['rise'] + .8), seg(t, B['close_hand'], B['close_hand'] + .45)
    if t < B['reach'] or t >= B['wide']:
        dev.matrix_world = wall
    else:
        U, R_, F_ = b['U'], b['R'], b['F']
        at_wall = O + SENS + V(.165, .035, .045) + V(.012, 0, 0) * math.sin(t * 34) * take(t, B['pull'], B['free'], .15)
        pull = at_wall + V(.16, .02, .05)
        palm = b['Cc'] + F_ * .27 + R_ * .05 - U * .13
        fist = b['Cc'] + F_ * .24 + R_ * .07 - U * .02
        c = at_wall.lerp(pull, pl).lerp(palm, pa).lerp(fist, cl)
        n1, a1 = V(-.62, -.25, -.55).normalized(), V(0, .35, .9).normalized()         # reaching: palm in and down
        n2, a2 = (U * .84 - F_ * .54).normalized(), (R_ * .95 + F_ * .25).normalized()     # open: palm to her face
        n, a = n1.lerp(n2, pa).normalized(), a1.lerp(a2, pa).normalized()
        w = re * (1 - out_)
        if w > .001:
            OF.arm_to(shim, 'Right', c, n, a, R_ * .5 - U * .9, w)
        pc, pn, pd, pth = hs.palm('Right')
        tips = (hs.tip('Right', 'Index') + hs.tip('Right', 'Middle')) / 2
        pin = tips.lerp(hs.tip('Right', 'Thumb'), .5)
        flip = math.pi * (1 - ez(t, B['turn'], B['turned']))
        base = Matrix((pn, -pth, pd)).transposed()                                   # its lens (or its back) up off the palm
        rot = Matrix.Rotation(flip + math.pi, 3, pd) @ base
        onpalm = rot.to_4x4()
        lift = .024 + .020 * math.sin(math.pi * ez(t, B['turn'], B['turned']))
        onpalm.translation = pc + pn * lift + pd * .012
        inpinch = wall.copy()
        inpinch.translation = pin
        k1, k2 = seg(t, B['free'] - .35, B['free'] - .1), seg(t, B['palm'] + .05, B['palm'] + .6)
        m = mixm(mixm(wall, inpinch, k1), onpalm, k2)
        dev.matrix_world = m
    e = blink_at(t)
    S.fp['led'].default_value = .5 + 16 * e
    g = S.fp['glow']
    g.location = dev.matrix_world @ V(.03, .012, .016)
    g.data.energy = .035 * e
    for o in dev.children:
        o.hide_render = t >= B['wide']
    S.fp['second'].location = O + SECOND
    S.fp['second_e'].default_value = 9 * math.exp(-((t - B['second'] - .25) / .20) ** 2)
    S.fp['second'].hide_render = abs(t - B['second'] - .25) > .8


SECOND = V(*(.985 * float(v) for v in CR.dome_pt(math.radians(-119), .20)))      # just off the vault's inner face


def ez(t, a, b):
    return C.ease(C.clamp((t - a) / (b - a)))


def mixm(a, b, k):
    if k <= 0:
        return a
    if k >= 1:
        return b
    m = a.to_quaternion().slerp(b.to_quaternion(), k).to_matrix().to_4x4()
    m.translation = a.translation.lerp(b.translation, k)
    return m


# ------------------------------------------------------------------ the contract's clock
def paper_state(t):
    """(open 0..1, first pixel shown, 4.2 lit, 4.3 lit)"""
    k = seg(t, B['doc'], B['doc_on']) * (1 - seg(t, B['dim'], B['dimmed']))
    u = ez(t, B['scroll'], B['scroll_end'])
    top = 1130 * (u + .05 * math.sin(u * math.pi * 3) * (1 - u))
    k43 = seg(t, B['tap43'], B['tap43'] + .5)
    return k, top, seg(t, B['c42'], B['c42'] + .5) * (1 - .72 * k43), k43


# ------------------------------------------------------------------ camera
def headw(ch, up=0.0):
    return ch['rig'].world('head') + V(0, 0, .08 + up)


def camera(S, t):
    kh = headw(S.kat, -.1)
    jh = headw(S.jas, -.12) if here(t) else O + J_AT + V(0, 0, 1.45)
    k0, j0 = O + where(t)[0], O + J_AT
    up = O + K_UP
    st = lambda p, a, l: C.set_cam(S, p, a, l)
    n = line_n(t)
    P_ = S.fp['paper']
    seat = O + SEAT
    kS = lambda dist, side, h, l, dz=0.0: st(k0 + D * dist + SD * side + V(0, 0, h), kh + V(0, 0, dz), l)
    jS = lambda dist, side, h, l, dz=0.0: st(j0 - D * dist + SD * side + V(0, 0, h), jh + V(0, 0, dz), l)
    mid = up.lerp(j0, .5)
    # ---- 1: alone
    if t < B['dolly']:                                                               # the vault; somebody very small in it
        k = t / B['dolly']
        return st(O + V(lerp(-7.6, -6.4, k), lerp(-20.5, -18.6, k), lerp(7.6, 6.7, k)), O + V(lerp(.2, -.3, k), 5, lerp(4.4, 3.4, k)), lerp(19, 21, k))
    if t < E_[0] + .1:                                                               # closer, past where the pages were
        k = ez(t, B['dolly'] - .8, E_[0])
        return st(seat + D * lerp(6.4, 2.5, k) + SD * lerp(1.6, .7, k) + V(0, 0, lerp(1.7, 1.05, k)), seat + D * .2 + V(0, 0, lerp(.95, .86, k)), lerp(30, 38, k))
    if n <= 1 and t < B['pouch'] + .25:
        return st(seat + D * 1.75 + SD * .95 + V(0, 0, .96), kh + V(0, 0, -.05), 42)
    if t < E_[2] + .25:                                                              # her hand on the pouch
        b = VV.body(S.kat)
        hip = b['H'] + b['R'] * .17 + b['F'] * .10 + V(0, 0, .03)
        k = seg(t, B['pouch'], E_[2])
        return st(hip + b['F'] * lerp(.95, .85, k) + b['R'] * .62 + V(0, 0, .38), hip + V(0, 0, .02), 46)
    if t < B['lean'] + .5:
        return st(seat + D * 1.45 + SD * -.35 + V(0, 0, .92), kh, 48)
    if t < S_[5] + .1:                                                               # and the empty stone beyond her
        k = seg(t, B['lean'], E_[4])
        return st(seat + D * lerp(2.6, 2.4, k) + SD * 1.9 + V(0, 0, .98), seat + D * .25 - SD * .35 + V(0, 0, .84), 33)
    if t < B['cut_j']:                                                               # a voice; her head comes up
        return st(seat + D * 1.55 + SD * .55 + V(0, 0, .98), seat + D * .25 + V(0, 0, 1.02), 40)
    # ---- 2: the visitor
    if t < S_[8] - .1:
        k = seg(t, B['cut_j'], S_[8])
        return st(j0 - D * lerp(3.0, 2.7, k) + SD * 1.0 + V(0, 0, 1.12), j0 + V(0, 0, 1.0), 33)
    if t < S_[9] - .1:
        return st(seat + D * 1.35 + SD * .45 + V(0, 0, 1.12), kh, 46)
    if t < S_[10] - .15:                                                             # the bow, both of them in it
        return st(mid + SD * 3.7 + D * .3 + V(0, 0, 1.12), mid + V(0, 0, .86), 30)
    if n == 10:
        return st(seat + D * 1.4 + SD * .5 + V(0, 0, 1.12), kh, 46)
    if n == 11:
        return jS(1.7, .55, 1.42, 42)
    if n == 12:                                                                      # he takes in the ceiling
        k = seg(t, S_[12], E_[12])
        if t < B['survey_end'] + .3:
            return st(j0 - D * lerp(1.7, 1.95, k) + SD * 1.0 + V(0, 0, .62), jh + V(0, 0, lerp(.25, .4, k)), 25)
        return jS(1.55, .5, 1.42, 44)
    if n == 13:
        return st(seat + D * 1.2 + SD * .65 + V(0, 0, 1.08), kh, 46)
    if n == 14:
        return jS(1.75, .6, 1.4, 40)
    if n in (15, 17, 19):
        return st(seat + D * (1.35 if n != 19 else 1.15) + SD * .4 + V(0, 0, 1.12), kh, 48)
    if n == 16:
        return st(seat - D * .75 + SD * .55 + V(0, 0, 1.30), jh + V(0, 0, -.12), 34)
    if n == 18:
        k = seg(t, S_[18], E_[18])
        return jS(lerp(1.75, 1.4, k), .55, 1.42, 42)
    if n == 20 and t < B['stand'] - .1:
        return jS(1.35, .4, 1.42, 44)
    # ---- 3: the contract
    if t < S_[22] + 1.3:                                                             # she gets up; it opens between them
        k = seg(t, B['stand'], S_[22] + 1.3)
        return st(mid + SD * lerp(3.5, 3.1, k) - D * .55 + V(0, 0, 1.18), mid - SD * .2 + V(0, 0, lerp(1.0, 1.2, k)), lerp(29, 31, k))
    if n == 22:
        return jS(1.5, .8, 1.44, 42)
    if n == 23:
        return kS(1.0, .85, 1.55, 44)
    over = lambda k: st(up - D * lerp(1.15, .95, k) - SD * lerp(.95, .88, k) + V(0, 0, 1.60), P_['root'].location + D * .3 + SD * .14, lerp(28, 30, k))
    if n == 24 and t < S_[25] - .05:                                                 # over her shoulder: he scrolls
        return over(seg(t, S_[24], S_[25]))
    if n == 25:
        return kS(1.15, .8, 1.52, 46)
    if n == 26 and t < B['c42'] - .1:
        return jS(1.5, .8, 1.42, 44)
    face_ = lambda px, py, dist, l: st(FP.on_page(P_, px, py, paper_state(t)[1]) - D * dist, FP.on_page(P_, px, py, paper_state(t)[1]), l)
    if t < B['back42'] + .1:                                                         # clause 4.2, right up to the cut to her
        k = ez(t, B['c42'] - .3, B['read42'] + 1.2)
        return face_(600, lerp(1640, 1555, k), .86, lerp(19, 24.5, k))
    if n == 27:
        return kS(1.2, .75, 1.52, 46)
    if n == 28:
        return st(mid + SD * 3.05 + D * .05 + V(0, 0, 1.42), mid - SD * .1 + V(0, 0, 1.24), 34)
    if n == 29:
        k = seg(t, S_[29], E_[29])
        return kS(lerp(1.45, 1.2, k), .75, 1.5, 42)
    if n == 30:                                                                      # her hand goes to the pouch
        return st(k0 + D * 1.35 + SD * 1.05 + V(0, 0, 1.22), k0 + V(0, 0, 1.22), 37)
    if n == 32:
        return kS(1.15, .7, 1.54, 48)
    if n in (31, 33) and t < B['tap43'] - .35:
        return jS(1.45, .7, 1.43, 44)
    if t < B['read43'] - .05:                                                        # he taps it again
        return over(.5)
    if t < B['back43']:                                                              # clause 4.3
        k = ez(t, B['read43'], B['read43'] + 1.6)
        return face_(600, lerp(1900, 2005, k), .86, lerp(19, 22, k))
    if n == 34 and t < B['reread'] - .05:
        k = seg(t, S_[34], E_[34])
        return jS(lerp(1.5, 1.25, k), .55, 1.43, 45)
    if t < S_[35] - .1:                                                              # she reads it again
        return kS(.95, .62, 1.52, 50)
    if n == 35 and t < B['dim'] - .15:
        return jS(1.25, .5, 1.43, 46)
    if t < S_[36] - .5:                                                              # it goes out; beyond it, the bare stone
        k = seg(t, B['dim'], S_[36])
        b_ = (O + CR.PED - up).normalized()
        return st(up - b_ * lerp(1.5, 1.3, k) + V(b_.y, -b_.x, 0) * .62 + V(0, 0, 1.66), up + b_ * 2.6 + V(0, 0, 1.12), 30)
    if n in (35, 36):
        q = V(math.sin(math.radians(kat_yaw(t))), -math.cos(math.radians(kat_yaw(t))), 0)
        return st(k0 + q * 1.1 + SD * .5 + V(0, 0, 1.55), kh, 50)
    # ---- 4: a new direction
    if n in (37, 39, 41):
        return jS(1.55 if n != 41 else 1.35, .6, 1.42, 43)
    if n in (38, 40, 42):
        return kS(1.2, .65, 1.54, 46)
    if n in (43, 44):
        return st(j0 - D * 2.1 + SD * 1.0 + V(0, 0, 1.18), j0 + V(0, 0, 1.12), 36)
    if n == 45:
        return kS(1.05, .55, 1.54, 50)
    if n == 46 and t < B['close']:
        return st(mid + SD * 3.0 + V(0, 0, 1.35), mid + V(0, 0, 1.18), 33)
    # ---- 5: something does not add up
    if n <= 48 and t < S_[49] - .1:
        k = seg(t, B['close'], S_[49])
        return st(mid + SD * lerp(3.0, 3.3, k) + V(0, 0, lerp(1.35, 1.42, k)), mid + V(0, 0, lerp(1.18, 1.24, k)), lerp(33, 34, k))      # the same shot, drawing slowly back
    if n == 49:
        return jS(1.25, .45, 1.44, 47)
    if n == 50:
        return kS(1.05, .55, 1.55, 50)
    if n == 51:
        k = seg(t, S_[51], E_[51])
        if k < .52:
            return st(j0 - D * lerp(1.7, 1.45, k / .52) + SD * .75 + V(0, 0, 1.44), jh, 43)
        if k < .74:
            return kS(1.05, .5, 1.55, 50)
        return jS(1.2, .42, 1.44, 48)
    if n in (52, 54):
        return kS(.98, .48, 1.55, 52)
    if n == 53:
        k = seg(t, S_[53], E_[53])
        return jS(lerp(1.5, 1.25, k), .5, 1.44, 45)
    if n == 55 and t < B['stick'] - .1:
        k = seg(t, S_[55], E_[55])
        return jS(lerp(1.3, 1.0, k), .42, 1.45, 48)
    # ---- 6: gone
    if t < B['pov']:                                                                 # his stick comes up; she follows it
        k = seg(t, B['stick'], B['pov'])
        return st(O + V(lerp(-3.9, -3.6, k), lerp(.75, .85, k), 1.22), O + V(-.72, 1.75, 1.2), 32)
    if t < S_[56] - .1:                                                              # what she sees: bone, and shade
        k = seg(t, B['pov'], S_[56])
        return st(up + V(-.5, -.3, 1.56), O + V(-7.7, lerp(1.5, -1.5, k), lerp(1.9, 1.25, k)), 27)
    if t < B['away'] + .15:                                                          # her: he is not in this shot
        return st(k0 + V(-1.15, -.75, 1.5), kh, 45)
    if t < S_[57] + .85:                                                             # nobody
        k = seg(t, B['away'], S_[57] + .8)
        return st(up - D * lerp(.95, .85, k) + SD * .52 + V(0, 0, 1.6), j0 + D * .2 + V(0, 0, .85), 29)
    if t < B['to_spot']:                                                             # (her walk starts on the cut)
        return kS(1.15, .5, 1.54, 47)
    if t < S_[58] + 2.7:                                                             # to the patch of floor
        k = seg(t, B['to_spot'], S_[58] + 2.7)
        return st(j0 + D * 1.5 + SD * lerp(.9, .7, k) + V(0, 0, .55), k0.lerp(j0, .2) + V(0, 0, 1.0), 30)
    if t < B['entrance'] + .25:
        q = (kh - j0).normalized()
        return st(k0 + D * 1.1 - SD * .5 + V(0, 0, 1.35), kh, 46)
    if t < S_[59] + 2.9:                                                             # and the only way in
        k = seg(t, B['entrance'], S_[59] + 2.9)
        return st(k0 + V(.62, lerp(1.35, 1.1, k), 1.62), O + V(0, -26, 1.5), lerp(29, 32, k))
    if t < B['to_wall']:
        return st(k0 + V(-.45, -1.25, 1.5), kh, 47)
    # ---- 7: in the wall
    if t < S_[60] + 2.6:
        k = seg(t, B['to_wall'], S_[60] + 2.6)
        return st(O + V(lerp(-3.4, -4.3, k), lerp(-1.4, -.5, k), 1.4), k0 + V(-.25, 0, 1.12), 32)
    if t < B['blink'] - .35:
        k = seg(t, S_[60] + 2.6, B['blink'])
        return st(V(k0.x, k0.y, 0) + V(.75, -1.75, 1.42), kh + V(-.12, 0, -.08), 37)
    fis = O + SENS
    if t < B['freeze'] + .1:                                                         # a blink
        k = seg(t, B['blink'] - .3, B['freeze'])
        return st(fis + V(lerp(1.5, 1.25, k), .22, .28), fis + V(0, .03, .08), 40)
    if t < B['kneel'] + .25:
        return st(V(k0.x, k0.y, 0) + V(.40, -1.35, 1.12), kh + V(-.1, 0, -.06), 42)
    if t < B['macro']:                                                               # down to it
        k = seg(t, B['kneel'], B['macro'])
        return st(fis + V(1.45, lerp(-1.75, -1.6, k), .42), fis + V(.32, .12, lerp(.30, .16, k)), 34)
    if t < B['free'] + .22:                                                          # the lens
        k = seg(t, B['macro'], B['reach'] + .3)
        return st(fis + V(lerp(.42, .34, k), lerp(-.16, -.12, k), lerp(.12, .07, k)), fis + V(.02, .01, .005), 50)
    if t < S_[62] - .12:                                                             # turned over in her palm
        pc = S.kat['hands'].palm('Right')[0]
        b = VV.body(S.kat)
        k = seg(t, B['palm'], S_[62])
        return st(pc + b['F'] * .05 - b['R'] * lerp(.30, .25, k) + V(0, 0, lerp(.27, .24, k)), pc + V(0, 0, .015), 42)
    if n == 62 and t < B['look_back'] - .05:
        return st(kh + V(-.30, -.95, .02), kh + V(0, 0, -.03), 50)
    if t < B['pulse'] - .1:                                                          # to where he stood
        return st(kh + V(.98, .10, .05), kh + V(0, 0, -.03), 44)
    if t < B['to_pouch'] - .05:                                                      # it blinks again
        pc = S.kat['hands'].palm('Right')[0]
        b = VV.body(S.kat)
        return st(pc + b['F'] * .05 - b['R'] * .25 + V(0, 0, .24), pc + V(0, 0, .015), 42)
    if t < S_[64] - .1:                                                              # from the device to the pouch: she remembers who wanted it opened
        return st(kh + V(1.25, -.92, .04), kh + V(-.06, -.04, -.22), 37)
    if n == 64:
        k = seg(t, S_[64], E_[64])
        return st(kh + V(lerp(.42, .28, k), lerp(-1.2, -1.1, k), .0), kh + V(0, 0, -.06), 43)
    if t < B['close_hand'] - .5:
        return st(kh + V(.05, -.98, .0), kh + V(0, 0, .0), 47)
    if t < B['wide']:                                                                # her hand closes; up, and away
        k = seg(t, B['close_hand'], B['wide'])
        return st(fis + V(1.55, -2.35, lerp(.62, .72, k)), fis + V(.62, .15, lerp(.55, .95, k)), 32)
    k = ez(t, B['wide'] - 3, B['black'] + 2)                                         # we stay
    st(O + V(lerp(1.5, 3.0, k), lerp(9.2, 14.5, k), lerp(1.9, 4.6, k)), O + V(lerp(-.2, -.6, k), -8, lerp(1.7, 3.6, k)), lerp(27, 20, k))


# ------------------------------------------------------------------ per frame
_REST = {}


def apply(S, t):
    F.SMOOTH = False
    for ch in (S.kat, S.jas):
        a = ch['arm']
        rest = _REST.setdefault(a.name, {pb.name: pb.matrix_basis.copy() for pb in a.pose.bones})
        for pb in a.pose.bones:
            pb.matrix_basis = rest[pb.name]
    P_ = S.fp['paper']
    k, top, a42, a43 = paper_state(t)
    P_['solid'].default_value = float(B['c42'] - .1 <= t < B['back42'] + .1 or B['read43'] - .05 <= t < B['back43'])
    FP.set_contract(P_, k, top, a42, a43, t)
    with J.SceneClock():
        F.STATE['acc'] = {}
        gather(S, t)
        F.STATE['t'] = F.STATE['tn'] = t
        F.STATE['rec'] = None
        leans = pose_chars(S, t)
        J.bend(S.kat['rig'], leans['kat'])
        if here(t):
            J.bend(S.jas['rig'], leans['jasper'])
        F.STATE['acc'] = {}
    kn = kneel_k(t)
    foot(S.kat, 'Right', 62 * kn, -55 * kn)
    bpy.context.view_layer.update()
    ik_arms(S)
    bpy.context.view_layer.update()
    if here(t):
        place_cane(S, t)
        J.place_mug(S)
    for ob in [S.jas['arm'], *S.jas['arm'].children_recursive, S.cane, S.mug]:
        ob.hide_render = not here(t)
    set_contact(S, t)
    set_device(S, t)
    bpy.context.view_layer.update()
    S.cr['drop'](min(9.0, max(0, t % 14 - 1)) if t < B['stood'] else None)             # grit, now and then
    camera(S, t)
    cam = S.cam.location
    for ch, rig, on in ((S.kat, S.rig_k, True), (S.jas, S.rig_j, here(t))):
        hd = ch['rig'].world('head')
        low = max(sit_k(t), kn) if ch is S.kat else 0
        nw = seg(t, B['at_wall'] - .5, B['at_wall']) * (t < B['wide']) if ch is S.kat else 0     # by the wall there is less light to go round
        F.aim_rig(rig, hd, cam.copy(), 8.5 + 2 * low + 4 * nw)
        rig['Key'].location.z -= .5 * low
        far = (hd - cam).length > 13 or not on
        for o in rig.values():
            o.hide_render = far
        rig['Rim'].data.energy *= 1.4
        rig['Fill'].data.energy *= 1.7 + 1.6 * low + 1.2 * nw
        rig['Fill'].location.z -= .55 * low
    S.rig_k['Fill'].light_linking.receiver_collection = S.only_kat if 36.3 < t < 40.1 else None      # the wide shot of the two: hers fell on him and drew an edge on the floor
    near = B['macro'] - .02 <= t < S_[62] - .1 or B['pulse'] - .1 <= t < B['to_pouch']                 # a small light on the device itself
    S.dev_key.hide_render = not near
    if near:
        dv = S.fp['dev'].matrix_world.translation
        q = (cam - dv).normalized()
        S.dev_key.location = dv + q * .28 + V(0, 0, .16) + q.cross(V(0, 0, 1)) * lerp(.25, -.20, ez(t, B['turn'], S_[62]))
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
    apply(S, S_[9])                                     # (the body's shape for the arms is measured on the first pass)
    for o in sc.objects:                                # posing needs only the bones: every mesh out of the viewport's own evaluation
        if o.type == 'MESH':
            o.hide_viewport = True

    def shot(t, path):
        apply(S, t)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    if C.val('--stills'):
        out = os.path.join(HERE, 'stills_fp')
        os.makedirs(out, exist_ok=True)
        for s in C.val('--stills').split(','):
            t0 = time.time()
            shot(float(s), os.path.join(out, f't{float(s):06.2f}.png'))
            print(f'STILL {s} {time.time() - t0:.1f}s', flush=True)
    if C.val('--frames'):
        out = os.path.join(HERE, C.val('--out') or 'frames_fp')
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
