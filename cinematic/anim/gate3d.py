"""The film at the end of 1-10, "The Nerve Gate": the radiographer finds a portal, and Jasper explains the optional boss.

  blender -b --python anim/gate3d.py -- --who f [--stills 2,30] [--frames a-b,c-d] [--half] [--samples n] [--step n] [--out dir] [--redo]

Set and gate: sets/nerve_road.py; his page of cheat codes: sets/cheat_screen.py. Clock and lines: voice/gate_schedule.json
(gate_mix.py). Built on muscle3d.py (rigs, walks, arms, stick), whose stage directions are replaced by the ones here.
Stills: anim/stills_ng/, frames: anim/frames_ng/.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import muscle3d as MM                               # noqa: E402
import nerve_road as NR                             # noqa: E402
import fineprint3d as FR                            # noqa: E402  (its soft dark patches under boots)
import talk_mouth                                   # noqa: E402
import bpy                                          # noqa: E402
from mathutils import Vector                        # noqa: E402

VV, OF, F, J, C, faces = MM.VV, MM.OF, MM.F, MM.J, MM.C, MM.faces
V, seg, take, lerp, FPS, VOICE = C.V, C.seg, C.take, C.lerp, MM.FPS, MM.VOICE
load = lambda n: json.load(open(os.path.join(VOICE, n), encoding='utf-8'))
SCHED = load('gate_schedule.json')
LENGTH, B = SCHED['length'], SCHED['beats']
LINES = [(r['start'], r['end'], r['who'], r['text'], r['mood']) for r in SCHED['lines']]
S_, E_ = [l[0] for l in LINES], [l[1] for l in LINES]
O = V(1300.0, 0.0, 0.0)
G = NR.G
JAS0, JAS1 = V(-1.0, 3.35, 0), V(.45, 2.75, 0)
READ = V(-2.2, 6.2, 0)                              # the way he faces while he reads
READ_DIR = (READ - JAS0).normalized()
SCREEN = JAS0 + READ_DIR * .80 + V(0, 0, 1.36)
HER = V(.55, .30, 0)
LEGS = {'hero': [(-1.2, B['stop'], [(.15, -10.4), (.0, -6.5), (-.35, -3.4), (-.55, -1.25)], 1.0),
                 (B['near'], B['near_end'], [(-.55, -1.25), (.0, -.45), HER.to_tuple()[:2]], .8)],
        'jasper': [(B['closed'] - .1, B['closed'] + 2.0, [JAS0.to_tuple()[:2], (-.3, 3.1), JAS1.to_tuple()[:2]], .5)]}
MM.LEGS, MM.B, MM.LINES, MM.O, MM.LENGTH, MM.S_, MM.E_ = LEGS, B, LINES, O, LENGTH, S_, E_
MM.IKW.update(hero={}, jasper={})
where, line_at, line_n = MM.where, MM.line_at, MM.line_n


def look_keys(who):
    j, h = (lambda t: where('jasper', t)[0]), (lambda t: where('hero', t)[0])
    fix = lambda *p: (lambda t: V(*p))
    gate = fix(G.x, G.y, 0)
    if who == 'hero':
        return [(0, fix(0, 20, 0), .1), (B['notice'], gate, 1.0), (B['look'], fix(-1.2, -3.0, 0), .9), (B['look'] + 1.7, fix(-4.5, .8, 0), .9), (B['form'] - .1, j, .8),
                (S_[4] + 1.0, gate, .7), (E_[4] - .9, j, .8), (B['boss'] + .3, gate, .8), (S_[6] + .1, j, .7), (B['nerves'] - .5, gate, .8), (S_[9] + .5, j, .8), (B['reward'] + 2.0, gate, 1.0), (B['reward'] + 5.0, j, .9)]
    return [(0, fix(*READ), .1), (B['turn'], h, .75), (B['boss'] - .1, gate, .8), (S_[6] - .1, h, .8), (S_[8] + .1, gate, .7), (S_[9] - .5, h, .8), (B['reward'] - .1, gate, .7), (B['reward'] + 2.0, h, .8)]


# ------------------------------------------------------------------ gestures
GEST = MM.GEST
GEST['page'] = {'L': (lambda b: b['sL'] + b['F'] * .36 - b['R'] * .02 - b['U'] * (.12 + .05 * math.sin(F.STATE.get('t', 0) * 1.7)), lambda b: b['sL'] - b['R'] * .5 - b['U'] * .7, lambda b: b['F'] + b['U'] * .3)}
GEST['flick'] = {'L': (lambda b: b['sL'] + b['F'] * .30 + (b['R'] * -1) * (-.22 + .62 * seg(F.STATE.get('t', 0), B['wave'], B['wave'] + .35)) - b['U'] * .10, lambda b: b['sL'] - b['R'] * .5 - b['U'] * .6, lambda b: b['F'] * .4 - b['R'] * .7 + b['U'] * .4)}
GEST['sorry'] = {'L': (lambda b: b['sL'] + b['F'] * .20 + b['U'] * .02 + b['R'] * .05, lambda b: b['sL'] - b['R'] * .6 - b['U'] * .6, lambda b: b['U'] - b['F'] * .3)}
GEST['present'] = {'L': (lambda b: b['sL'] + b['F'] * .22 - b['R'] * .30 - b['U'] * .10, lambda b: b['sL'] - b['R'] * .5 - b['U'] * .6, lambda b: b['F'] * .3 - b['R'] * .8 + b['U'] * .4)}
GEST['shade'] = {'R': (lambda b: b['sR'] + b['F'] * .30 + b['U'] * .10 - b['R'] * .10, lambda b: b['sR'] + b['R'] * .6 - b['U'] * .5, lambda b: b['U'] - b['R'] * .4)}


def aim_at(t):
    """His stick picks out the openings round the gate as he speaks of them."""
    k = take(t, S_[8] + .1, B['branch_end'] - 2.2, .45)          # the stick is down well before we cut to his face
    if k > 0:
        a = lerp(2.5, .9, seg(t, S_[8] + .5, B['nerves'] + .8))
        return O + NR.on_rim(1.5, a, .2), k
    k = take(t, B['boss'] - .1, E_[5] + .1, .4)
    if k > 0:
        return O + G, k * .9
    return O, 0.0


def knock(t):
    up = hit = 0.0
    u = t - B['tap3']
    if 0 <= u < .5:
        hit = 1 - seg(u, .02, .4)
    return up, hit


def laugh(t):
    """His shoulders shake while he laughs."""
    return take(t, S_[2], B['banana'] - .15, .2) + .8 * take(t, B['ridiculous'] - 1.3, B['ridiculous'], .2)


def hero_state(t):
    loc = where('hero', t)[0]
    ik, lean, hx, hz = {}, 1.5, 0.0, 0.0
    k = take(t, 0, B['notice'] - .2, .8)                                    # walking: she looks up and about
    hx -= 7 * k
    hz += 14 * k * math.sin(t * .95 + .5)
    ik['shade'] = take(t, B['open'] - .05, B['open'] + 1.5, .22)            # the light bursts: a hand goes up
    lean -= 6 * take(t, B['open'], B['open'] + 1.6, .25)
    hx -= 5 * take(t, B['opened'], E_[0], .6)
    k = take(t, B['look'], B['dust'] + .3, .4)
    hz += 15 * k * math.sin((t - B['look']) * 2.0)
    ik['show'] = take(t, S_[4] + 1.0, E_[4] - .8, .4) * .75
    ik['shrug'] = take(t, S_[6] - .1, E_[6] + .3, .25) * .8
    hx -= 6 * take(t, B['branch'], B['branch_end'], .5)
    ik['hips'] = take(t, S_[7] + .6, E_[7], .5) + take(t, S_[10] + .4, B['reward'] + 2.4, .5)
    k = take(t, S_[7], E_[7], .5)
    hx += 3.5 * k * max(0, math.sin(t * 2.6))                               # she nods along
    ln = line_at(t, 'hero')
    mood = ln[4] if ln else None
    if not ln:
        mood = 'neutral' if t < B['notice'] else 'awe' if t < B['open'] else 'shocked' if t < B['open'] + .7 else 'awe' if t < B['look'] else 'neutral' if t < B['form'] else 'shocked' if t < S_[2] + .8 else 'amused' if t < S_[4] else \
            'neutral' if t < B['branch'] else 'awe' if t < S_[9] + .8 else 'neutral' if t < B['reward'] else 'amused'
    p = C.merge(C.REL)
    p['head'] = (hx, 0, hz)
    MM.IKW['hero'] = ik
    return loc, MM.yaw_of('hero', t), p, lean, mood


def jasper_state(t):
    loc, _, d, walk, _ = where('jasper', t)
    ik, lean, hx, hz = {}, 7.0, 3.0, 0.0
    p = C.merge(C.REL, J.CANE_R)
    if walk > 0:
        lean += walk * (3 + 2.2 * math.sin(d * 5.0))
        hz += walk * 5 * math.sin(d * 5.0 + 1)
    ik['page'] = take(t, -1, B['banana'] - .4, .35) + take(t, B['ridiculous'] - .9, B['ridiculous'] + .2, .2)
    hx += 5 * take(t, -1, S_[2], .4)
    la = laugh(t)
    lean += la * (-4 + 2.2 * math.sin(t * 27))
    hx += la * (-9 + 3 * math.sin(t * 27 + .6))
    hz += 9 * take(t, B['ridiculous'] - .1, B['feel'], .25) * math.sin((t - B['ridiculous']) * 7)      # he shakes his head at it
    hz -= 22 * take(t, B['feel'], B['turn'] + .5, .2)                                                 # something catches his eye
    lean -= 5 * take(t, B['turn'] + .2, B['turn'] + 1.5, .2)
    ik['sorry'] = take(t, S_[3] + .5, B['wave'] - .4, .35)
    ik['flick'] = take(t, B['wave'] - .35, B['wave'] + .75, .25)
    ik['secret'] = take(t, B['boss'] - 1.5, B['boss'] - .1, .4) + take(t, S_[9] + .1, E_[9], .4)
    lean += 5 * ik['secret']
    ik['finger'] = take(t, S_[7] + 1.4, S_[7] + 4.8, .4) + take(t, E_[7] - 3.4, E_[7], .4)
    ik['show'] = take(t, S_[7] + .1, S_[7] + 1.3, .3) * .8 + take(t, S_[10] + .4, S_[10] + 3.2, .4) * .8 + take(t, S_[10] + 4.2, B['reward'] - 1.2, .4)
    ik['present'] = take(t, B['reward'], B['reward'] + 2.4, .4) + take(t, B['ask'] + .9, LENGTH + 9, .5) * .85
    k = take(t, B['reward'] + 2.4, E_[10], .5)
    ik['finger'] += k * .9
    ptd = aim_at(t)[1]
    if ptd > 0 and t > S_[8]:
        hz += 20 * ptd * (.5 + .5 * math.sin(t * 1.5))
    _, hit = knock(t)
    lean += 3 * hit
    ln = line_at(t, 'jasper')
    mood = ln[4] if ln else 'amused'
    if t < S_[2]:
        mood = 'amused'
    if B['feel'] < t < S_[3] + .8:
        mood = 'shocked'
    if B['ask'] - .3 < t:
        mood = 'delight' if t < E_[11] else 'amused'
    p['head'] = (hx, 0, hz)
    MM.IKW['jasper'] = {g: min(1.0, max(0.0, w)) for g, w in ik.items()}
    return loc, MM.yaw_of('jasper', t), p, lean, mood


MM.look_keys, MM.aim_at, MM.knock, MM.hero_state, MM.jasper_state = look_keys, aim_at, knock, hero_state, jasper_state


# ------------------------------------------------------------------ build
def build():
    S = J.build()
    C.LINES[:] = LINES
    sync = load('gate_lipsync.json')
    faces.SYNC = {'f': sync, 'm': sync}
    faces.MOODS.update({'delight': (.75, 0, 1.0), 'awe': (.9, 0, .35)})
    keep = {S.cane, S.mug, S.cam}
    for ch in (S.hero, S.jas):
        keep.add(ch['arm'])
        keep.update(ch['arm'].children_recursive)
    for lr in (S.rig_h, S.rig_j):
        keep.update(lr.values())
    for o in bpy.context.scene.objects:
        if o not in keep:
            o.hide_render = True
    coll = bpy.data.collections.new('NerveRoad')
    bpy.context.scene.collection.children.link(coll)
    S.nr = NR.build(coll, O)
    S.ground_bvh = S.nr['floor']
    talk_mouth.upgrade(S.hero['face3d'], S.hero['rig'], 'radiographer_f')
    for who in ('hero', 'jasper'):
        F.WALKS[who], F.ACTS[who] = [], []
    F.GRIP_TIMES.update({('jasper', 'R'): [(-1, 999, 'fist')], ('jasper', 'L'): [], ('hero', 'R'): [], ('hero', 'L'): []})
    F.mixamo_layers = layers
    F.apply_grips = VV.apply_grips
    F.OPEN_ARM = {}
    F.HEAD_FIX['jasper'] = 3.0
    for lr, key in ((S.rig_h, '#f3efff'), (S.rig_j, '#fff6ea')):
        lr['Key'].data.color = F.ak.lin(key)[:3]
        lr['Fill'].data.color = F.ak.lin('#e6f2ff')[:3]
    li = bpy.data.lights.new('MagicLight', 'POINT')
    li.color, li.energy, li.shadow_soft_size = (1.0, .72, .28), 0.0, .15
    S.magic, S.no_jas = bpy.data.objects.new('MagicLight', li), False
    coll.objects.link(S.magic)
    S.contact = {'jasper': FR.contact_shadows(coll), 'hero': FR.contact_shadows(coll)}
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    S.cam.data.clip_start, S.cam.data.clip_end = .03, 400
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = .16
    e = sc.eevee
    e.volumetric_start, e.volumetric_end = .4, 50
    e.volumetric_tile_size, e.volumetric_samples = '8', 64
    e.use_volumetric_shadows, e.volumetric_shadow_samples = True, 16
    print('NERVE GATE built', len(LINES), 'lines', LENGTH, 's', flush=True)
    return S


def layers(ch, values, t):
    """muscle3d's clips, but Jasper stands like a post: only a little breath above the hips."""
    out = MM.layers(ch, values, t)
    if ch['who'] == 'jasper':
        leg = lambda n: any(n.endswith(x) for x in ('UpLeg', 'Leg', 'Foot', 'ToeBase')) or n == 'Hips'
        body = lambda n: not (n in ('Neck', 'Head') or (F.is_arm(n) and n.startswith('Right')))
        tn = F.STATE.get('tn', t)
        out = [(F.CLIPS['Breathing Idle'], 2.3, lambda n: float(body(n))), (F.CLIPS['Breathing Idle'], tn + 2.3, lambda n: .22 if body(n) and not leg(n) else 0.0)] + \
              [(c, tt, (lambda n, w=w: 0.0 if leg(n) else w(n) * (.25 if 'Spine' in n else 1.0))) if c is F.CLIPS['Talking'] else (c, tt, w) for c, tt, w in out[1:]]
    return out


def set_contact(S):
    for who, ch in (('jasper', S.jas), ('hero', S.hero)):
        pb, w = ch['arm'].pose.bones, ch['arm'].matrix_world
        spots = []
        for side in ('Left', 'Right'):
            a, b = (w @ pb['mixamorig:' + side + n].head for n in ('Foot', 'ToeBase'))
            c = a.lerp(b, .62)
            spots.append((c, .33, .23, math.atan2(b.y - a.y, b.x - a.x), max(0, 1 - 5 * max(0, b.z - .07 - O.z))))
        mid = (spots[0][0] + spots[1][0]) / 2
        spots += [(S.cane.location, .10, .10, 0, 1.0 if S.cane.location.z < O.z + .08 else 0), (mid, .72, .60, 0, 1)]
        for i, (o, (c, sx, sy, r, k)) in enumerate(zip(S.contact[who], spots)):
            o.location = (c.x, c.y, O.z + float(NR.floor_z(c.x - O.x, c.y - O.y)) + .006 + .001 * i)
            o.rotation_euler = (0, 0, r)
            o.scale = (sx, sy, 1)
            o.color = (1, 1, 1, (.5 if i == 3 else .75) * k)
            o.hide_render = k <= 0 or (who == 'jasper' and ch['arm'].hide_render) or (who == 'hero' and i == 2)


# ------------------------------------------------------------------ camera
def camera(S, t):
    hh, jh = MM.headw(S.hero, -.08), MM.headw(S.jas, -.10)
    h, j = O + where('hero', t)[0], O + where('jasper', t)[0]
    st = lambda p, a, l: C.set_cam(S, p, a, l)
    g = O + G
    n = line_n(t)
    R_ = V(READ_DIR.y, -READ_DIR.x, 0)                                              # his right as he reads
    if t < B['wake'] - .1:                                                          # behind her, along the path
        k = seg(t, -1.5, B['wake'])
        return st(O + V(lerp(-1.5, -1.0, k), lerp(-14.0, -10.8, k), lerp(2.5, 2.0, k)), O + V(.5, 4, lerp(1.7, 1.5, k)), 25)
    if t < B['notice'] - .15:                                                       # the first lights wake in the bone
        k = (t - B['wake']) / (B['notice'] - B['wake'])
        return st(O + V(lerp(1.15, 1.0, k), lerp(2.6, 2.1, k), lerp(2.75, 2.6, k)), g + V(0, lerp(1.25, .95, k), lerp(.95, .7, k)), 25)
    if t < B['weave'] + .55:                                                        # she sees it
        k = seg(t, B['notice'], B['weave'] + .6)
        return st(h + V(lerp(.95, .8, k), lerp(2.3, 1.8, k), 1.5), hh, 36)
    if t < B['opened'] + .5:                                                        # it weaves itself, and opens
        k = seg(t, B['weave'] + .4, B['open'] + .2)
        return st(O + V(lerp(-2.7, -1.25, k), lerp(-2.2, -.35, k), lerp(1.95, 1.60, k)), (O + V(2.2, .6, 1.6)).lerp(g, k), lerp(28, 32, k))
    if t < B['near']:                                                               # its light on her face
        k = seg(t, B['opened'] + .5, B['near'])
        return st(h + V(lerp(1.75, 1.45, k), lerp(.95, .8, k), 1.52), hh + V(0, .05, 0), 38)
    if t < B['near_end'] - .1:                                                      # from inside: she comes up to it
        k = seg(t, B['near'], B['near_end'])
        return st(g + V(lerp(1.95, 1.4, k), .10, lerp(-.05, -.10, k)), hh.lerp(g, .55), 25)
    if t < B['dust'] - .1:                                                          # "Jasper?"
        k = seg(t, B['near_end'], B['dust'])
        return st(O + V(lerp(-1.35, -1.15, k), lerp(-1.0, -.85, k), 1.5), hh + V(.12, .06, -.03), 36)
    if t < B['banana'] - .3:                                                        # dust, and there he is, his back to her
        k = seg(t, B['dust'], B['banana'])
        return st(O + V(lerp(-.75, -.85, k), lerp(-1.25, -.35, k), lerp(1.62, 1.55, k)), O + JAS0 + V(lerp(.42, .12, k), 0, lerp(1.02, 1.12, k)), lerp(31, 35, k))
    if t < B['ridiculous'] - .75:                                                   # what he is reading
        k = seg(t, B['banana'] - .3, B['ridiculous'] - .7)
        s = O + SCREEN
        return st(s - READ_DIR * lerp(.84, .76, k) + R_ * lerp(.08, .02, k) + V(0, 0, .05), s + V(0, 0, lerp(.0, -.03, k)), 25)
    if t < B['turn'] + .15:                                                         # his face
        k = seg(t, B['ridiculous'] - .7, B['turn'])
        return st(O + JAS0 + READ_DIR * lerp(1.25, 1.15, k) + R_ * lerp(1.35, 1.25, k) + V(0, 0, 1.44), O + JAS0 + READ_DIR * .26 + V(0, 0, 1.33), 40)          # (held still: he shakes, the camera doesn't)
    if t < S_[4] - .15:                                                             # he turns to her; the page folds away
        k = seg(t, B['turn'], S_[4])
        return st(O + V(lerp(.55, .4, k), lerp(1.05, 1.15, k), 1.5), jh.lerp(O + SCREEN, .22) + V(0, 0, -.05), 33)
    if n == 4:
        k = seg(t, S_[4], E_[4])
        return st(O + V(lerp(2.35, 2.2, k), lerp(2.0, 1.9, k), 1.52), hh + V(0, 0, -.03), 34)
    two = lambda k: st(O + V(lerp(-3.05, -2.65, k), lerp(1.75, 1.6, k), 1.45), O + V(1.7, 1.5, 1.32), 27)
    if n == 5 and t < B['boss'] - .1:
        return two(seg(t, S_[5], B['boss']))
    if n == 5:                                                                      # the gate, past his shoulder
        k = seg(t, B['boss'], E_[5])
        return st(O + V(lerp(-.75, -.35, k), lerp(1.95, 1.85, k), 1.58), g + V(0, .12, -.08), lerp(28, 30, k))
    if n == 6:
        return st(h + V(-1.05, 1.15, 1.5), hh, 42)
    if n == 7 and t < S_[7] + 4.6:
        k = seg(t, S_[7], S_[7] + 4.6)
        return st(O + V(lerp(-.55, -.40, k), lerp(1.30, 1.42, k), 1.47), jh, 38)
    if n == 7:
        return two(seg(t, S_[7] + 4.6, E_[7]))
    if n == 8 and t < B['nerves'] - .35:
        k = seg(t, S_[8], B['nerves'])
        return st(O + V(lerp(-1.6, -1.4, k), lerp(2.1, 2.0, k), 1.5), (O + V(1.7, 2.3, 1.62)), 30)
    if n == 8 or (n == 9 and t < S_[9] - .16):                                      # nerves put out their branches
        k = seg(t, B['nerves'] - .35, S_[9])
        return st(O + V(lerp(.75, .10, k), lerp(2.65, 1.95, k), lerp(2.35, 1.95, k)), g + V(-.2, lerp(.45, .05, k), lerp(.35, .05, k)), lerp(30, 27, k))
    if n == 9:
        k = seg(t, S_[9], E_[9])
        return st(O + V(lerp(-.45, -.30, k), lerp(1.55, 1.65, k), 1.45), jh, 42)
    if n == 10:
        a = S_[10] + (B['reward'] - S_[10]) * .56
        if t < a:
            k = seg(t, S_[10], a)
            return st(O + V(lerp(-1.55, -1.35, k), lerp(1.2, 1.3, k), 1.47), jh.lerp(g, .16), 34)
        if t < B['reward'] - .15:
            return st(h + V(-1.05, 1.15, 1.5), hh, 40)
        if t < B['reward'] + 4.0:
            return two(seg(t, B['reward'], B['reward'] + 4.0))
        k = seg(t, B['reward'] + 4.0, E_[10])
        return st(O + V(lerp(-.55, -.40, k), lerp(1.42, 1.5, k), 1.47), jh, 41)
    # "Do you want to challenge the boss?": through her eyes, the gate beside him; held, breathing a little, while the player decides
    k = seg(t, S_[11] - .2, B['loop'])
    st(O + V(lerp(-1.35, -1.15, k), lerp(.55, .70, k), 1.52), O + V(1.75, 1.80, 1.42), 26)


# ------------------------------------------------------------------ per frame
_REST = {}


def apply(S, t):
    F.SMOOTH = False
    for ch in (S.hero, S.jas):
        a = ch['arm']
        rest = _REST.setdefault(a.name, {pb.name: pb.matrix_basis.copy() for pb in a.pose.bones})
        for pb in a.pose.bones:
            pb.matrix_basis = rest[pb.name]
    with J.SceneClock():
        F.STATE['acc'] = {}
        MM.gather(S, t)
        F.STATE['t'] = F.STATE['tn'] = t
        F.STATE['rec'] = None
        leans = MM.pose_chars(S, t)
        J.bend(S.hero['rig'], leans['hero'])
        J.bend(S.jas['rig'], leans['jasper'])
        F.STATE['acc'] = {}
    for ch in (S.hero, S.jas):
        ch['arm'].location.z += OF.feet_z(S, ch['arm'].location)
    bpy.context.view_layer.update()
    MM.ik_arms(S)
    bpy.context.view_layer.update()
    MM.place_cane(S, t)
    J.place_mug(S)
    away = t < B['form'] - .01 or S.no_jas or B['banana'] - .3 <= t < B['ridiculous'] - .75      # (that shot is through his eyes)
    for ob in [S.jas['arm'], *S.jas['arm'].children_recursive, S.cane, S.mug]:
        ob.hide_render = away
    S.cane.hide_render = away or B['nerves'] - .36 <= t < S_[9] - .16          # (lowered during the close look at the gate: it would swing through the corner)
    camera(S, t)
    op = seg(t, B['open'], B['opened'])
    S.nr['gate'].update(t, seg(t, B['wake'], B['wake'] + 1.0), C.clamp((t - B['weave']) / (B['woven'] - B['weave'])) ** 1.15, op,
                        seg(t, B['branch'], B['branch'] + 2.6) * (1 - seg(t, B['branch_end'] + .1, B['branch_end'] + 1.2)),
                        take(t, B['branch'] - .3, B['branch_end'], .4) + math.exp(-abs(t - B['open']) * 3), t - B['open'], S.cam.location)
    D = S.nr['screen']
    D['root'].location = O + SCREEN + V(0, 0, .012 * math.sin(t * 1.6))
    D['root'].rotation_euler = (math.radians(-6), 0, math.atan2(READ_DIR.y, READ_DIR.x) - math.pi / 2)
    NR.set_screen(D, 0 if S.no_jas else seg(t, B['screen'], B['screen'] + .55) * (1 - seg(t, B['wave'] + .15, B['closed'])), seg(t, B['banana'] - .55, B['banana'] - .4), t)
    set_contact(S)
    k = take(t, B['dust'], B['step'] + .5, .7)
    S.magic.location = O + JAS0 + V(.1, -.4, .25 + 1.3 * seg(t, B['form'], B['formed']))
    S.magic.data.energy = 22 * k * (1 + .2 * math.sin(t * 23)) + 60 * math.exp(-max(0, t - B['tap3']) * 6) * (t >= B['tap3'])
    cam = S.cam.location
    for ch, rig in ((S.hero, S.rig_h), (S.jas, S.rig_j)):
        hd = ch['rig'].world('head')
        F.aim_rig(rig, hd, cam.copy(), 6.5)
        far = (hd - cam).length > 9 or (ch is S.jas and away)
        for o in rig.values():
            o.hide_render = far
    k = op * (1 - seg(t, B['look'], B['look'] + .6)) + take(t, S_[4], E_[4], .4) + take(t, S_[6], E_[6], .4)       # the gate's own light on her face
    a, b = F.ak.lin('#f3efff')[:3], F.ak.lin('#9fe4ff')[:3]
    S.rig_h['Key'].data.color = [lerp(x, y, .32 * min(1, k)) for x, y in zip(a, b)]
    bpy.context.view_layer.update()


def main():
    import time
    S = build()
    plant, q = [], None
    for i in range(int(LENGTH * 120)):
        d, w = where('jasper', i / 120)[2:4]
        p = math.floor((d * 5.0 / math.pi + 1) / 2)
        if w > .3 and q is not None and p != q:
            plant.append(round(i / 120, 3))
        q = p
    with open(os.path.join(VOICE, 'gate_steps.json'), 'w') as f:
        json.dump(plant, f)
    sc = bpy.context.scene
    if C.opt('--half'):
        sc.render.resolution_percentage = 50
    if C.val('--samples'):
        sc.eevee.taa_render_samples = int(C.val('--samples'))
    apply(S, 0.0)
    for o in sc.objects:
        if o.type == 'MESH' and o is not S.ground_bvh:
            o.hide_viewport = True

    def shot(t, path):
        apply(S, t)
        if B['dust'] - .1 <= t <= B['step'] + .8:                                  # encode_ng.py forms him out of gold dust, from a frame without him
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
    if C.val('--stills'):
        out = os.path.join(HERE, 'stills_ng')
        os.makedirs(out, exist_ok=True)
        for s in C.val('--stills').split(','):
            t0 = time.time()
            shot(float(s), os.path.join(out, f't{float(s):06.2f}.png'))
            print(f'STILL {s} {time.time() - t0:.1f}s', flush=True)
    if C.val('--frames'):
        out = os.path.join(HERE, C.val('--out') or 'frames_ng')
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
