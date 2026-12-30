"""The fight: "The Vault Keeper", part two. Storyboard: storyboards/vault_keeper_fight.md.

  blender -b --python anim/duel3d.py -- --who f [--stills 2,30] [--frames a-b,c-d] [--half] [--samples n] [--step n] [--out dir] [--redo]

Two clocks (voice/duel_mix.py): t is the film's and the Keeper's; w is the world's (Katrina, the wolves, the bones, water and leaves). The Keeper slows w, stops it, runs it backwards.
After the rewind the same moments come round again, differently: from there on w has 100 added to it.
Katrina: lib/fighter.py (planted feet, hands closed round what they hold). Wolves, whip, ribs: lib/bonefx.py. After-images, clock rings, dust, leaves: lib/timefx.py. The Keeper walks as in vault3d.py.
"""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vault3d as K                                    # noqa: E402
import bonefx as BX                                    # noqa: E402
import bonekit as BK                                   # noqa: E402
import bonewolf as BW                                  # noqa: E402
import fighter                                         # noqa: E402
import footing                                         # noqa: E402
import timefx                                          # noqa: E402
import thicket                                         # noqa: E402
import wreck                                           # noqa: E402
import bpy                                             # noqa: E402
import numpy as np                                     # noqa: E402
from mathutils import Matrix, Quaternion, Vector       # noqa: E402

VV, F, J, C, VG, FR = K.VV, K.F, K.J, K.C, K.VG, K.FR
V, seg, take, lerp, ez, FPS, TZ, px = C.V, C.seg, C.take, C.lerp, K.ez, 24, K.TZ, K.px
SCHED = K.load('duel_schedule.json')
LENGTH, B, WARP = SCHED['length'], SCHED['beats'], SCHED['warp']
LINES = [(r['start'], r['end'], r['who'], r['text'], r['mood']) for r in SCHED['lines']]
S_, E_ = {r['n']: r['start'] for r in SCHED['lines']}, {r['n']: r['end'] for r in SCHED['lines']}


def U(t):
    for (a, ua), (b, ub) in zip(WARP, WARP[1:]):
        if t <= b:
            return ua + (ub - ua) * (t - a) / max(b - a, 1e-9)
    return WARP[-1][1]


w_of = lambda t: U(t) + (100.0 if t > B['rewound'] else 0.0)
W = {k: w_of(v) for k, v in B.items()}
WS = {n: w_of(v) for n, v in S_.items()}
W0 = w_of(B['rewound'] + 1e-6)                         # where the second time round begins


def keys(ks, x):
    """ks: [(time, value or tuple, how)]: how the value travels TO this key: 's' eased, 'l' even, 'i' gathers speed, 'o' runs out of it, 'x' jumps."""
    if x <= ks[0][0]:
        return ks[0][1]
    for (a, va, *_), (b, vb, *h) in zip(ks, ks[1:]):
        if x <= b:
            k = (x - a) / max(b - a, 1e-9)
            h = h[0] if h else 's'
            k = k * k * (3 - 2 * k) if h == 's' else k if h == 'l' else k ** 2.2 if h == 'i' else 1 - (1 - k) ** 2.2 if h == 'o' else 0.0
            return tuple(p + (q - p) * k for p, q in zip(va, vb)) if isinstance(va, tuple) else va + (vb - va) * k
    return ks[-1][1]


class Path:
    """A way through places at given times: smooth, and it knows how far it has come."""

    def __init__(self, ks, hz=60):
        """ks: [(time, x, y)]"""
        self.t0, self.hz = ks[0][0], hz
        n = int((ks[-1][0] - self.t0) * hz) + 1
        T = np.array([k[0] for k in ks])
        P = np.array([k[1:3] for k in ks], float)
        M = np.zeros_like(P)
        for i in range(1, len(ks) - 1):
            a, b = P[i] - P[i - 1], P[i + 1] - P[i]
            h0, h1 = T[i] - T[i - 1], T[i + 1] - T[i]
            M[i] = np.where(np.sum(a * b) <= 1e-9, 0, 1) * (P[i + 1] - P[i - 1]) / (h0 + h1)
        self.p = np.zeros((n + 1, 2))
        for j in range(n + 1):
            t = min(self.t0 + j / hz, T[-1])
            i = min(len(T) - 2, int(np.searchsorted(T, t, 'right')) - 1)
            h = T[i + 1] - T[i]
            k = (t - T[i]) / h
            self.p[j] = (2 * k ** 3 - 3 * k ** 2 + 1) * P[i] + (k ** 3 - 2 * k ** 2 + k) * h * M[i] + (3 * k ** 2 - 2 * k ** 3) * P[i + 1] + (k ** 3 - k ** 2) * h * M[i + 1]
        self.d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(self.p, axis=0), axis=1))])

    def __call__(self, t):
        """(x, y, metres so far, speed, direction)"""
        j = min(max((t - self.t0) * self.hz, 0), len(self.p) - 1.001)
        i = int(j)
        k = j - i
        p = self.p[i] * (1 - k) + self.p[i + 1] * k
        a, b = self.p[max(0, i - 3)], self.p[min(len(self.p) - 1, i + 4)]
        v = (b - a) * self.hz / max(1, min(len(self.p) - 1, i + 4) - max(0, i - 3))
        return float(p[0]), float(p[1]), float(self.d[i] * (1 - k) + self.d[i + 1] * k), float(np.hypot(*v)), (float(v[0]), float(v[1]))


# ------------------------------------------------------------------ the floor plan
RX, RY = px(-8.6), -8.6                                # where she stands on the road
RING, RR = V(.75, -1.75, 0), .58                       # where the ribs will stand
K2, A1 = K.K2, K.A1
LEAVE = Path([(W['leave'] + .35, K2.x, K2.y), (W['leave'] + 1.6, .02, -2.9), (W['leave'] + 3.9, .02, -5.8), (W['halt'], RX, RY)])
RUN1 = Path([(W['run1'], RX, RY), (W['run1'] + .5, px(-7.9) * .8, -7.75), (W['jump'], .02, -4.75), (W['jump'] + .7, .0, -3.55)])
RUN2 = Path([(W['run2'], RX, RY), (W['run2'] + .5, px(-7.8) * .8, -7.7), (W['melee'], .98, -3.05)])
BL = W['blows']
BLOW = [(.45, 'R2L'), (1.25, 'L2R'), (2.05, 'R2L'), (3.35, 'over'), (4.35, 'thrust')]
HIT = W['hit']
FIGHT = Path([(W['melee'], .98, -3.05), (BL + .30, 1.02, -2.84), (BL + 1.1, .42, -2.70), (BL + 1.9, .14, -2.74), (BL + 3.2, -.24, -2.46), (BL + 4.25, -.54, -2.62), (W['catch'], -.68, -2.46), (W['dust'] + .1, -.68, -2.46), (W['dust'] + .55, -.30, -2.62),
              (HIT, -.30, -2.62), (HIT + .55, 1.05, -2.86), (HIT + 1.3, 1.15, -2.86), (W['spine'] + 1.0, 2.15, -2.60), (W['calm'], 2.15, -2.60), (W['calm'] + 1.3, 2.10, -2.50)])
SK = V(-1.62, -2.35, 0)                                # the Keeper, while the whip is at her


def kat_yaw_fight(w):
    k = keeper_xy_world(w)
    p = FIGHT(w)
    return C.yaw_to(V(p[0], p[1], 0), k)


def keeper_xy_world(w):
    """Where Katrina believes the Keeper is (smoothed, so that she turns like a person)."""
    ks = [(W['melee'], (-.2, -2.6)), (BL + .5, (-.75, -2.4)), (BL + 1.3, (-1.1, -2.6)), (BL + 2.1, (-1.45, -2.3)), (BL + 3.4, (-1.85, -2.5)), (W['catch'], (-1.85, -2.35)), (W['spine'], (SK.x, SK.y)), (W['start'], (SK.x, SK.y)), (W['start'] + .5, (RING.x, RING.y))]
    return V(*keys(ks, w), 0)


# ------------------------------------------------------------------ Katrina
def root(w):
    """(x, y, yaw, 'Walking'/'Running'/None, how much of it, metres, how high off the ground, feet)"""
    if w < W['leave'] + .35:
        y = C.yaw_to(K2, A1)
        return K2.x, K2.y, C.ang_lerp(y, 60, ez(w, W['leave'], W['leave'] + .6)), None, 0, 0, 0, 'talk'
    if w < W['halt']:
        x, y, d, v, h = LEAVE(w)
        k = min(1, v / .8)
        return x, y, C.ang_lerp(60, math.degrees(math.atan2(h[0], -h[1])), ez(w, W['leave'] + .3, W['leave'] + 1.2)), 'Walking', k, d, 0, 'talk' if w < W['leave'] + .75 else 'road' if w > W['halt'] - .4 else None
    if w < 100:
        if w < W['run1']:
            yaw = 180 * ez(w, W['turn'], W['turn'] + .9)
            return RX, RY, yaw, None, 0, 0, 0, 'road'
        x, y, d, v, h = RUN1(w)
        z = 0.0
        if w > W['jump']:
            q = (w - W['jump']) / .7
            z = 2.9 * q * (1 - q) + .0
        return x, y, 180, 'Running', min(1, v / 1.6), d, z, None
    if w < W['run2']:
        return RX, RY, 180, None, 0, 0, 0, 'again'
    if w < W['melee']:
        x, y, d, v, h = RUN2(w)
        yaw = C.ang_lerp(180, kat_yaw_fight(W['melee']), ez(w, W['melee'] - .5, W['melee']))
        return x, y, yaw, 'Running', min(1, v / 1.6), d, 0, 'fight' if w > W['melee'] - .22 else None
    x, y, d, v, h = FIGHT(w)
    return x, y, kat_yaw_fight(w), None, 0, d, 0, 'fight'


# what the staff does: middle of the hands (forward, right, up from her chest), which way it points (F, R, U), twist, lean, drop, side
GUARD = (.30, .02, -.08, .74, .12, .66, -18, 7, .07, 0)
STRIKE = {
    'R2L': [(-.62, (.24, .10, .04, .10, .80, .60, -52, 2, .08, 0), 's'), (-.16, (.22, .12, .06, -.10, .92, .40, -62, 4, .10, 0), 's'), (0, (.35, .0, -.02, .98, .12, .05, 6, 14, .13, 0), 'i'), (.16, (.35, -.02, -.06, .45, -.88, .0, 52, 14, .12, 0), 'o')],
    'L2R': [(-.50, (.33, -.03, .02, .15, -.90, .42, 58, 4, .10, 0), 's'), (-.16, (.31, -.03, .06, -.05, -.92, .45, 64, 3, .10, 0), 's'), (0, (.35, .0, .02, .98, -.12, .10, -4, 13, .12, 0), 'i'), (.17, (.27, .10, .06, .40, .88, .25, -50, 9, .10, 0), 'o')],
    'over': [(-.95, (.18, .02, .20, -.10, .15, .98, -10, -4, .03, 0), 's'), (-.24, (.12, .02, .33, -.62, .06, .78, -8, -15, .0, 0), 's'), (0, (.34, .0, -.08, .92, .0, -.38, 2, 30, .24, 0), 'i'), (.32, (.34, .0, -.10, .92, .0, -.40, 2, 31, .25, 0), 'o')],
    'thrust': [(-.42, (.12, .13, -.04, .98, -.05, .14, -48, 0, .10, 0), 's'), (-.14, (.10, .14, -.03, .98, -.05, .14, -52, -2, .11, 0), 's'), (0, (.40, .0, .04, .99, .0, .10, 30, 17, .15, 0), 'i'), (.20, (.38, .0, .04, .99, .0, .10, 26, 15, .15, 0), 'o')]}


def staff_keys():
    ks = [(-1e3, GUARD, 's')]
    a = W['jump']                                                                       # the leap: up over her head
    ks += [(W['run1'], GUARD, 's'), (a - .35, (.22, .06, .02, .30, .45, .85, -26, 14, .02, 0), 's'), (a + .22, (.12, .02, .33, -.55, .06, .82, -8, -14, 0, 0), 's'), (a + .72, (.33, 0, -.02, .95, 0, -.25, 2, 24, .08, 0), 'i')]
    b = W0
    ks += [(99.9, GUARD, 'x'), (b, GUARD, 'l'), (W['run2'] + .2, (.24, .06, .0, .42, .40, .80, -22, 16, .02, 0), 's'), (W['melee'] - .1, (.26, .06, .02, .30, .60, .75, -34, 10, .06, 0), 's')]
    for tau, kind in BLOW:
        ks += [(BL + tau + q, v, h) for q, v, h in STRIKE[kind] if BL + tau + q > ks[-1][0] + .16 or q >= 0]    # no time to wind up slowly: straight into it
    c = W['catch']
    ks += [(c - .42, (.20, .02, .22, .10, .30, .95, -16, -6, .02, 0), 's'), (c - .20, (.13, .02, .32, -.45, .06, .88, -8, -12, .0, 0), 's'), (c, (.32, .0, .10, .86, .0, .45, 0, 12, .07, 0), 'i'), (c + .30, (.31, 0, .09, .86, 0, .45, 6, 15, .10, 0), 's'), (W['dust'], (.29, .02, .08, .86, 0, .46, -8, 6, .09, 0), 's'), (999, GUARD, 's')]
    return ks


STAFF = staff_keys()
STAFF_R, STAFF_L = .0185 * 1.25, 1.25
staff_on = lambda w: W['staff'] + .15 < w < 100 or 100 < w < W['dust'] + .25
# throws: (release, which ribs)
THROWS = [(W['rib1'], (0, 1)), (W['rib2'], (2, 3, 4)), (W['rib3'], (5, 6, 7))]
FLY = 1.12
SLOT = [3, 7, 1, 5, 0, 6, 2, 4]                        # which place in the ring each takes
# the whip: which way her hand sends it (F, R, U), and her body with it
L1, L2, L3 = W['lash1'], W['lash2'], W['lash3']
LAG = .40


def lash(at, wind, over):
    a = at - .36
    return [(a - .52, wind[0], 's'), (a - .16, wind[1], 's'), (a - .05, over, 'l'), (a + .05, (1.0, 0, .10), 'o'), (a + .34, (.95, -.12, -.12), 'l')]


WDIR = [(W['spine'], (.30, .30, .90), 's'), (W['locked'], (.10, .35, .92), 's')]
WDIR += lash(L1, ((-.20, .45, .88), (-.75, .35, .55)), (.10, .10, .99)) + lash(L2, ((-.10, .95, .20), (-.45, .88, .12)), (.55, .82, .16)) + lash(L3, ((-.10, .30, .95), (-.80, .20, .55)), (.05, .05, 1.0))
WDIR += [(W['stop'] + .05, (.99, -.02, .06), 'l'), (W['cage'], (.96, 0, .10), 's'), (W['shut'], (.93, .05, .0), 's'), (999, (.90, .05, -.10), 's')]
# hand from her right shoulder (F, R, U), twist, lean, drop, side
WHAND = [(W['spine'] + .5, (.16, .16, -.02, -10, 2, .06, 0), 's'), (W['locked'] - .5, (.06, .18, .26, -24, -2, .03, 0), 's')]
for at, kind in ((L1, 'o'), (L2, 's'), (L3, 'o')):
    a = at - .36
    WHAND += [(a - .52, (-.04, .22, .20, -34, -3, .04, 0), 's'), (a - .16, (-.12, .20, .24 if kind == 'o' else .04, -48, -8, .03, 0), 's'), (a + .05, (.34, .02, .02, 22, 14, .08, 0), 'i'), (a + .34, (.35, -.02, -.08, 28, 15, .09, 0), 'o')]
WHAND += [(W['stop'] + .05, (.36, .0, .0, 20, 13, .08, 0), 's'), (W['cage'], (.33, .04, -.02, 4, 6, .06, 0), 's'), (W['calm'], (.26, .10, -.14, -4, 4, .03, 0), 's'), (999, (.24, .10, -.16, -4, 4, .02, 0), 's')]


def whip_on(w):
    return w > W['spine'] - .1


def throw_pose(w):
    """(weight, hand from the shoulder (F, R, U), which way the rib points, twist, lean, drop)"""
    ks = [(W['rib1'] - 1.05, (.10, .22, -.16, .2, .1, .95, -12, 2, .03), 's')]
    for i, (a, _) in enumerate(THROWS):
        ks += [(a - .26, (-.13, .24, .16, -.35, .35, .85, -56, -7, .05), 's'), (a - .20, (-.14, .24, .17, -.38, .35, .84, -58, -8, .06), 'l'), (a, (.38, .04, .10, .80, -.10, .55, 18, 13, .10), 'i'), (a + .13, (.26, -.20, -.12, .55, -.75, -.10, 42, 20, .14), 'o')]
        if i < 2:
            ks.append((THROWS[i + 1][0] - .50, (.10, .20, -.04, .2, .3, .9, -20, 2, .06), 's'))
    ks.append((W['rib3'] + .75, (.14, .18, -.20, .3, .1, .9, -8, 3, .04), 's'))
    return take(w, W['rib1'] - 1.0, W['staff'] + .1, .3), keys(ks, w)


def wounds(w):
    """Blows and shocks that go through her: (lean, drop, side)"""
    h = w - HIT
    ln = -16 * take(w, HIT - .02, HIT + .55, .12) + 22 * take(w, HIT + .30, HIT + 1.25, .3)
    return ln, .05 * take(w, HIT, HIT + .5, .12) + .22 * take(w, HIT + .28, HIT + 1.25, .28), 0.0


def pose_kat(S, t, w):
    fi, ch = S.fi, S.kat
    x, y, yaw, clip, cw, d, air, feet = root(w)
    st = dict(loc=(x, y), yaw=yaw, z=S.surf.level(x, y) + air, twist=0.0, lean=1.0, drop=0.0, side=0.0, head=None)
    if air > .02:
        st['air'] = True
    if feet:
        ft = S.feet[feet]
        st['feet'] = ft.at(w)
        st['feet_w'] = {'talk': 1 - ez(w, W['leave'] + .35, W['leave'] + .75), 'road': ez(w, W['halt'] - .4, W['halt']) * (1 - ez(w, W['run1'] - .12, W['run1'])), 'again': 1 - ez(w, W['run2'] - .12, W['run2']), 'fight': ez(w, W['melee'] - .22, W['melee'])}[feet]
        st['open'] = 1.0 if w > W['rib1'] - 1 else .2
    keep = keeper_at(t)
    kh = V(keep.x, keep.y, TZ + 1.66)
    # ---- where she looks
    look, lw = kh, 0.0
    if w < W['leave'] + .3:
        lw = 1 - ez(w, W['leave'], W['leave'] + .4)
    elif w < W['halt'] + .2:
        lw = 0
    elif w < 100 or w < W['calm'] + 90:
        lw = ez(w, W['turn'] + .1, W['turn'] + .8)
    st['look'], st['look_w'] = look, lw
    if W['palm'] + .3 < w < W['eyes'] and w < 100:                                      # at what is rising off her hand
        k = take(w, W['palm'] + .3, W['eyes'] - .1, .5)
        st['look'] = kh.lerp(V(x, y, st['z'] + 1.15) + V(-.34, .42, 0), k)
        st['look_w'] = 1 - .25 * k
    hx = hz = 0.0
    # ---- what her body is doing
    ik = {}
    if w < W['leave'] + .6:
        ik['accuse'] = take(t, S_[1] + .3, E_[1] - .1, .35) * .7
        ik['hip'] = take(t, -9, S_[1] + .1, .4) + take(t, S_[2] - .1, B['leave'] + .2, .5)
        hx += 9 * take(t, E_[2] + .05, B['leave'] + .5, .3)
        hz += 8 * take(t, E_[2], B['leave'] + .3, .3)
        st['lean'] = 1 + 5 * take(t, S_[1], S_[2], .5)
    if W['halt'] - .2 < w < W['turn'] + .3 and w < 100:                                 # her back to it
        k = take(w, W['halt'] - .2, W['turn'] + .3, .6)
        hz += k * (-14 + 5 * math.sin((w - W['halt']) * .9))
        hx += 6 * k * (1 - .5 * math.sin((w - W['halt']) * .7))
        ik['hip'] = take(w, W['halt'] + .4, W['turn'] - 1.0, .5)
        ik['thumb'] = take(w, WS[3] + 3.8, WS[3] + 5.4, .35) * .8
    mood = mood_at(t, w)
    grips = {'L': 'relaxed', 'R': 'relaxed'}
    arms = {}
    todo = None
    kp = min(ez(w, W['palm'] - .1, W['palm'] + .45), 1 - ez(w, WS[6] - .32, WS[6] - .02)) if w < 100 else 0
    if kp > 0:
        turn = ez(w, W['palm'] + .15, W['palm'] + 1.0)
        a = math.pi * (1 - turn)
        todo = 'palm'
        grips['R'] = F.hands.mix(F.hands.GRIPS['fist'], F.hands.GRIPS['open'], ez(w, W['palm'] + .3, W['palm'] + 1.1))
        st['lean'] = 2 - 3 * kp
        hz += 5 * kp * math.sin(w * .9)
    kg = take(w, WS[6] - .28, W['charge'] + .7, .2) if w < 100 else 0                   # Get her!
    if kg > 0:
        st['twist'], st['lean'], st['drop'] = 26 * kg, 1 + 9 * kg, .05 * kg
        grips['R'] = 'point'
    if w < 100 and W['charge'] + .4 < w < W['rib1'] - .9:                               # she watches them at work
        k = take(w, W['charge'] + .4, W['rib1'] - .9, .6)
        st['lean'] += 7 * k
        st['drop'] += .05 * k
        st['twist'] += -8 * k
        grips.update(L='fist', R='fist')
        bad = take(w, W['crash'], W['crash'] + 1.8, .2)
        st['lean'] -= 9 * bad
        hx += 5 * bad
        k2 = take(w, WS[8] - .1, W['rib1'] - .9, .4)                                     # rolls her neck
        hz += 16 * k2 * math.sin((w - WS[8]) * 4.2)
        st['drop'] += .02 * k2
    kt, q = throw_pose(w) if w < 100 else (0, None)
    if kt > 0:
        st['twist'], st['lean'], st['drop'] = (lerp(st[n], v, kt) for n, v in (('twist', q[6]), ('lean', q[7]), ('drop', q[8])))
    hold = staff_on(w)
    ks = ez(w, W['staff'] + .05, W['staff'] + .45) if w < 100 else 1 - ez(w, W['dust'] - .02, W['dust'] + .28)
    sk = keys(STAFF, w)
    if hold and ks > 0:
        for n, v in (('twist', sk[6]), ('lean', sk[7]), ('drop', sk[8]), ('side', sk[9])):
            st[n] = lerp(st[n], v, ks)
        if clip == 'Running':
            st['lean'] = lerp(st['lean'], 15, cw * (1 if air < .02 else .2))
            st['drop'] = 0
    if 100 < W0 <= w < W['run2']:                                                        # of all the cheek
        k = take(w, W0 + .15, W['run2'] - .1, .3)
        st['lean'] = lerp(st['lean'], -5 + 10 * seg(w, WS[9] + .3, WS[9] + .6), k)
        hz += 5 * k * math.sin(w * 7)
    dl, dd, _ = wounds(w) if w > 100 else (0, 0, 0)
    ksh = take(w, W['dust'] + .75, HIT + .30, .22) if w > 100 else 0                     # the shield
    if w > W['dust'] + .3:
        st['lean'], st['drop'] = 5 + dl, .07 + dd
        st['twist'] = 30 * ksh
    kw = ez(w, W['spine'] - .1, W['spine'] + .5) if w > 100 else 0
    if kw > 0:
        q = keys(WHAND, w)
        for n, v in zip(('twist', 'lean', 'drop', 'side'), q[3:]):
            st[n] = lerp(st[n], v, kw)
    if w > W['calm'] and w > 100:                                                        # out of breath
        k = ez(w, W['calm'], W['calm'] + .8)
        st['lean'] += k * (5 + 2.2 * math.sin(w * 4.4))
        st['drop'] += .012 * k * math.sin(w * 4.4)
        st['lean'] += 7 * ez(t, B['lean'], B['lean'] + 1.6)
        hz += 9 * take(t, B['birds'], S_[13] + .5, .9)
    st['head'] = (hx, hz, 0)
    st['grips'] = grips
    S.layer = (clip, cw, d, w, t, 1 - max(kp, kg, kt, ks if hold else 0, ksh, kw))
    fi.pose(st, lambda l, a: F.place(ch, l, a), lambda: clips(S, t, w, mood))
    if air > .02:                                                                        # knees up
        k = min(1, air / .35)
        b = fi.body()
        mi = fi.arm.matrix_world.inverted()
        for s, f, u, sd in (('L', .20, -.30, -.10), ('R', -.24, -.36, .10)):
            an = fi.at(fighter.SIDE[s] + 'Foot').lerp(b['H'] + b['F'] * f + b['R'] * sd + b['U'] * (u - .08), k)
            fi.leg(s, mi @ an, None, V(.1 if s == 'L' else -.1, -1, .3))
    b = fi.body()
    ws = {g: v for g, v in ik.items() if v > 1e-3}
    for side in 'RL' if ws else ():
        tw = [(K.GEST[g][side], v) for g, v in ws.items() if side in K.GEST[g]]
        if tw:
            tot = sum(v for _, v in tw)
            vec = lambda i, fs: sum((fn[i](b) * v for fn, v in fs), Vector()) / sum(v for _, v in fs)
            hd = [q for q in tw if len(q[0]) > 2]
            VV.ik_arm(ch, side, vec(0, tw), vec(1, tw), min(1.0, tot), vec(2, hd) if hd else None)
    poleR, poleL = b['sR'] + b['R'] * .5 - b['U'] * .55, b['sL'] - b['R'] * .5 - b['U'] * .55
    tr = Matrix.Rotation(math.radians(st['twist'] * .8), 3, 'Z')
    FF, RR_ = tr @ b['F'], tr @ b['R']
    vec3 = lambda q: FF * q[0] + RR_ * q[1] + b['U'] * q[2]
    if kp > 0:
        side = (b['R'] * .85 - b['F'] * .5).normalized()
        fi.arms({'R': (kp, 'point', b['sR'] + b['F'] * .30 + b['R'] * .13 - b['U'] * (.12 - .03 * math.sin(w * 1.3)), b['sR'] + b['R'] * .5 - b['U'] * .8, (b['F'] * .85 + b['R'] * .45 + b['U'] * .08).normalized(), side * math.cos(a) + b['U'] * math.sin(a))})
    if kg > 0:
        fi.arms({'R': (kg, 'point', b['sR'] + (b['F'] * .39 - b['R'] * .02 + b['U'] * .03), b['sR'] + b['R'] * .5 - b['U'] * .5, (b['F'] + b['U'] * .12).normalized())})
    if kt > 0:
        q = throw_pose(w)[1]
        near = min(abs(w - a_) for a_, _ in THROWS)
        armed = any(a_ - (1.2 if a_ == W['rib1'] else .75) < w < a_ + .02 for a_, _ in THROWS)
        ax = vec3(q[3:6]).normalized()
        at_ = b['sR'] + vec3(q[:3])
        if armed:
            fi.ahead = 1.5
            fi.arms({'R': (kt, 'hold', at_, b['sR'] + b['R'] * .6 - b['U'] * .35 - b['F'] * .3, ax, .017)})
        else:
            fi.arms({'R': (kt, 'point', at_, b['sR'] + b['R'] * .6 - b['U'] * .35 - b['F'] * .3, vec3((q[3] + .6, q[4], q[5] - .3)).normalized())})
            ch['hands'].apply('Right', F.hands.GRIPS['open'], kt)
        fi.arms({'L': (kt * .9, 'point', b['sL'] + FF * lerp(.32, .05, seg(q[6], -50, 40)) - b['U'] * lerp(.02, .22, seg(q[6], -50, 40)) - RR_ * .08, poleL, (FF - RR_ * .2).normalized())})
        fi.ahead = .4
        S.throw_hand = fi.held('R', .017)
    if hold and ks > 0:
        c, D = b['C'] + vec3(sk[:3]), vec3(sk[3:6]).normalized()
        c += b['U'] * .06
        out_ = FF * .45 - b['U'] * .32                                                   # elbows out and forward: never in line with the arms, wherever the staff goes
        fi.arms({'R': (ks, 'hold', c - D * .155, b['sR'] + out_ + RR_ * .55, D, STAFF_R), 'L': (ks, 'hold', c + D * .155, b['sL'] + out_ - RR_ * .55, D, STAFF_R)})
    if ksh > 0:
        at_ = b['sL'] + b['F'] * .27 + b['R'] * .10 - b['U'] * .02
        fi.arms({'L': (ksh, 'hold', at_, b['sL'] - b['R'] * .6 - b['U'] * .3, (b['U'] * .95 - b['R'] * .3).normalized(), .014), 'R': (ksh, 'point', at_ + b['R'] * .10 - b['U'] * .10, poleR, (b['F'] * .5 - b['R'] * .5 + b['U'] * .7).normalized())})
        S.shield_at = fi.held('L', .014)
    sl = take(w, HIT + .30, HIT + 1.25, .22) if w > 100 else 0                           # one hand on the floor as she slides
    if sl > 0 and kw < 1:
        g = b['sR'] + b['F'] * .30 + b['R'] * .14
        g.z = S.surf.level(g.x, g.y, .1, 3) + .05
        fi.arms({'R': (sl, 'point', g, b['sR'] + b['R'] * .6 + b['F'] * .1, (b['F'] * .9 - b['U'] * .25).normalized()), 'L': (sl, 'point', b['sL'] - b['R'] * .30 - b['F'] * .10 + b['U'] * .10, poleL, (-b['R'] - b['F'] * .3).normalized())})
    if kw > 0:
        q = keys(WHAND, w)
        D = whip_dir(w)
        ax = (D * .75 + b['U'] * .35).normalized()
        S.whip_ax = ax
        fi.arms({'R': (kw, 'hold', b['sR'] + vec3(q[:3]), b['sR'] + b['R'] * .6 - b['U'] * .45, ax, .0165)})
        k = 1 - ez(w, W['calm'], W['calm'] + .8)
        fi.arms({'L': (kw * k, 'point', b['sL'] - RR_ * .20 + FF * .10 - b['U'] * .10, poleL, (FF * .6 - RR_ * .8).normalized())})
    bpy.context.view_layer.update()
    # ---- what is in them
    st_ = S.staff
    st_.hide_render = not (hold and ks > .02) or w > W['dust'] + .04
    if hold:
        g, _ = fi.held('R', STAFF_R)
        h, _ = fi.held('L', STAFF_R)
        D = (h - g).normalized() if (h - g).length > .05 else vec3(sk[3:6]).normalized()
        k = max(.02, ks if w < 100 else 1)
        st_.matrix_world = Matrix.LocRotScale(g - D * .46 * k, D.to_track_quat('Z', 'Y'), (k,) * 3)
        if w <= W['dust'] or S.staff_line is None:
            S.staff_line = (g - D * .46, g + D * (STAFF_L - .46))


def mood_at(t, w):
    ln = next((l for l in LINES if l[2] == 'kat' and l[0] - .15 <= t <= l[1] + .3), None)
    if ln:
        return ln[4]
    for b, m in (('leave', 'serious'), ('halt', 'wry'), ('palm', 'serious'), ('charge', 'amused'), ('freeze', 'angry'), ('thaw', 'shocked'), ('crash', 'annoyed'), ('back', 'shocked'), ('heap', 'doubt'), ('rib1', 'annoyed'), ('rewind', 'angry'), ('run2', 'shocked'), ('catch', 'angry'), ('spine', 'shocked'),
                 ('stop', 'angry'), ('start', 'angry'), ('calm', 'amused')):
        if t < B[b]:
            return m
    return 'serious'


def clips(S, t, w, mood):
    ch = S.kat
    F.STATE.update(t=t, tn=t, rec=None, acc={})
    F.pose(ch, C.merge(C.REL))
    F.face(ch, 'kat', t, mood)


def layers(ch, values, t):
    S = K.S_
    clip, cw, d, w, t, free = S.layer
    is_arm = F.is_arm
    leg = lambda n: any(n.endswith(x) for x in ('UpLeg', 'Leg', 'Foot', 'ToeBase')) or n == 'Hips'
    out = [(F.CLIPS['Breathing Idle'], (w % 100) + 3.1, lambda n: 0.0 if n in ('Neck', 'Head') else 1.0)]
    n_ = next((n for n in (1, 3, 9, 12) if S_[n] <= t <= E_[n]), None)
    if n_ is not None and free > 0:
        env = min(1.0, (t - S_[n_]) / .3, (E_[n_] - t) / .3) * free * (.35 if n_ == 3 else 1)
        out.append((F.CLIPS['Talking'], t - S_[n_] + 4.0 + 2.3 * n_, lambda n: 0.0 if leg(n) else env * .6 if is_arm(n) else env * .28 if 'Spine' in n else 0.0))
    if clip and cw > 0:
        c = F.CLIPS[clip]
        out.append((c, d / F.mixamo_clip.ground_speed(ch['rig'], c), lambda n: 0.0 if n in ('Neck', 'Head') else cw))
    return out


# ------------------------------------------------------------------ the Keeper: her own clock
STAIR = (.02, -2.95)
KP = [(0, A1.x, A1.y, 0), (B['halt'] + 1.85, A1.x, A1.y, 0), (B['halt'] + 5.15, *STAIR, 'w', (-.42, -2.28)), (B['freeze'] + 1.0, *STAIR, 0), (B['thaw'] - 1.0, -1.10, -2.50, 'w'), (B['ghost'], -1.10, -2.50, 0), (B['ghost'] + .40, -.12, -1.40, 'g'),
      (B['back'] - .1, -.12, -1.40, 0), (B['touch'] - .7, -1.02, -2.02, 'w'), (E_[7] + .25, -1.02, -2.02, 0), (B['rib1'] + .1, RING.x, RING.y, 'w'), (B['staff'] + .15, RING.x, RING.y, 0), (B['staff'] + .5, .0, -2.62, 'g')]
for tau, x, y in ((.45, -.72, -2.30), (1.25, -1.00, -2.86), (2.05, -1.38, -2.16), (3.35, -1.72, -2.72), (4.35, -1.62, -2.02)):
    KP += [(B['blows'] + tau - .17, KP[-1][1], KP[-1][2], 0), (B['blows'] + tau + .02, x, y, 'g')]
KP += [(B['blows'] + 4.7, -1.62, -2.02, 0), (B['catch'] - .15, -1.72, -2.36, 'w'), (B['hit'], -1.72, -2.36, 0), (B['spine'] + .8, SK.x, SK.y, 'w'), (B['lash1'] - .12, SK.x, SK.y, 0), (B['lash1'] + .10, -1.66, -1.70, 'g'), (B['lash2'] - .50, -1.66, -1.70, 0), (B['lash2'] - .02, -1.62, -2.42, 'g'),
       (B['stop'] + 1.2, -1.62, -2.42, 0), (B['reach'] - 1.2, RING.x, RING.y, 'w', (-1.50, -1.58)), (999, RING.x, RING.y, 0)]


def _glide(t, t0, t1):
    T = t1 - t0
    r = min(.5, T * .35)
    u = min(max(t - t0, 0), T)
    d = u * u / (2 * r) if u < r else u - r / 2 if u < T - r else T - r - (T - u) ** 2 / (2 * r)
    k = min(1.0, u / .28, (T - u) / .28) if 0 < u < T else 0.0
    return d / (T - r), max(0, k * k * (3 - 2 * k))


STEP = .52


class Leg:
    """One of her walks, from KP[i] to KP[i + 1]: straight, or bending round a third point, and always a whole number of steps, so that she arrives on both feet."""
    def __init__(self, a, b):
        self.t0, self.t1 = a[0], b[0]
        p, q = V(a[1], a[2], 0), V(b[1], b[2], 0)
        c = V(*b[4], 0) if len(b) > 4 else (p + q) / 2
        self.pts = [p * (1 - u) ** 2 + c * 2 * u * (1 - u) + q * u * u for u in (i / 60 for i in range(61))]
        self.cum = [0.0]
        for m, n in zip(self.pts, self.pts[1:]):
            self.cum.append(self.cum[-1] + (n - m).length)
        self.n = max(1, round(self.cum[-1] / STEP))

    def at(self, k):
        s = k * self.cum[-1]
        i = next((i for i in range(59) if s <= self.cum[i + 1]), 59)
        return self.pts[i].lerp(self.pts[i + 1], (s - self.cum[i]) / (self.cum[i + 1] - self.cum[i]))

    def heading(self, k):
        d = self.at(min(1, k + .06)) - self.at(max(0, k - .06))
        return math.degrees(math.atan2(d.x, -d.y))


LEGS = {i: Leg(a, b) for i, (a, b) in enumerate(zip(KP, KP[1:])) if b[3] == 'w'}


def keeper_move(t):
    """(place, how much her legs walk 0..1, metres stepped)"""
    i = next(i for i in range(len(KP) - 1) if t <= KP[i + 1][0])
    a, b = KP[i], KP[i + 1]
    if i in LEGS:
        k, w = _glide(t, a[0], b[0])
        return LEGS[i].at(k), w, k * LEGS[i].n * STEP
    k = ez(t, a[0], b[0]) if b[3] == 'g' else 0
    return V(lerp(a[1], b[1], k), lerp(a[2], b[2], k), 0), 0.0, 0.0


keeper_at = lambda t: keeper_move(t)[0]
wrap = lambda d: (d + 180) % 360 - 180
TURN = .62                                                                              # she turns on the spot, a foot at a time, before she sets off and after she arrives
WALKS = [g for g in LEGS.values() if g.cum[-1] > .5]


def keeper_leg(t):
    return next((g for g in WALKS if g.t0 - TURN < t < g.t1 + g.after()), None)


def _after(g):
    """How long she takes to turn when she has arrived: the further round, the longer."""
    if not hasattr(g, 'post'):
        g.post = TURN
        h = g.heading(1)
        o = wrap(keeper_yaw(g.t1 + TURN) - h)
        g.post = TURN + .009 * max(0, abs(o) - 60)
    return g.post


Leg.after = _after


def keeper_feet(t):
    """(which way her hips point, how far her chest is turned from that)
    She walks the way she is going, not sideways: her shoulders and her mask keep to what she is watching as far as a body can."""
    want = keeper_yaw(t)
    yaw, g = want, keeper_leg(t)
    if g:
        h = g.heading(_glide(t, g.t0, g.t1)[0])
        off = wrap(want - h)
        h += max(-28, min(28, off))                                                     # (a little across her own feet is how anyone walks who is looking elsewhere)
        yaw = want + wrap(h - want) * ez(t, g.t0 - TURN, g.t0 + .40) * (1 - ez(t, g.t1 - .40, g.t1 + g.after()))
    return yaw, max(-48, min(48, wrap(want - yaw)))


DUTY = .62                                                                              # a foot is on the ground from this long before she passes over it until this long after, in steps


def keeper_steps(g, home):
    """Where her feet come down on this walk: {'L'/'R': [(leaves at, comes down at, x, y, heading)]}, the clock being the film's. home: {side: (x, y)} of her ankles as she stands."""
    if hasattr(g, 'steps'):
        return g.steps
    ts = [g.t0 + (g.t1 - g.t0) * i / 400 for i in range(401)]
    us = [_glide(t, g.t0, g.t1)[0] * g.n for t in ts]

    def when(u):
        i = next((i for i in range(400) if us[i + 1] >= u), 399)
        return lerp(ts[i], ts[i + 1], min(1, max(0, (u - us[i]) / max(1e-9, us[i + 1] - us[i]))))

    def spot(side, u, yaw, narrow):
        c, (hx, hy) = g.at(min(1, max(0, u / g.n))), home[side]
        a = math.radians(yaw)
        hx *= narrow
        return c.x + hx * math.cos(a) - hy * math.sin(a), c.y + hx * math.sin(a) + hy * math.cos(a), yaw
    y0, y1 = keeper_yaw(g.t0 - TURN), keeper_yaw(g.t1 + g.after())
    f0, f1 = keeper_feet(g.t0 + .2)[0], keeper_feet(g.t1 - .1)[0]
    f0, f1 = y0 + wrap(f0 - y0), y1 + wrap(f1 - y1)
    lead = 'R' if wrap(f0 - y0) > 0 else 'L'                                            # the foot on the outside of the turn goes first
    g.steps = {}
    for p, side in enumerate((lead, 'L' if lead == 'R' else 'R')):                      # p 0 stands while the other takes the first step
        out = [(-1e9, -1e9, *spot(side, 0, y0, 1))]
        if p == 0:
            out.append((g.t0 - TURN + .08, g.t0 - .08, *spot(side, 0, lerp(y0, f0, .9), .8)))
        for n in range(1, g.n + 1):
            if (n - p) % 2 == 0:
                last = n == g.n
                a, b = max(.03, n - 2 + DUTY), n - DUTY
                out.append((when(a), when(b), *spot(side, n, f1 + max(-50, min(50, y1 - f1)) * .4 if last else keeper_feet(when(n))[0], .9 if last else .6)))
            elif n == g.n:
                out.append((when(n - .40), g.t1 + .02, *spot(side, n, f1 + max(-55, min(55, y1 - f1)), 1)))
        T = g.after()
        a, b = (.04, .52) if (g.n - p) % 2 == 0 else (.50, .98)
        out.append((g.t1 + a * T, g.t1 + b * T, *spot(side, g.n, y1, 1)))
        g.steps[side] = out
    return g.steps


def keeper_foot(steps, t):
    """(x, y, heading, lift, pitch) of one foot, as lib/fighter.py wants it."""
    i = max(i for i, q in enumerate(steps) if q[0] <= t)
    t0, t1, x, y, a = steps[i]
    if t >= t1:                                                                         # it stands; the heel comes up before it leaves, and the toes come down after it lands
        nx = steps[i + 1] if i + 1 < len(steps) else None
        far = lambda p, q: min(1, math.hypot(p[2] - q[2], p[3] - q[3]) / .5)
        up = 30 * far(steps[i], nx) * ez(t, nx[0] - .30, nx[0] + .10) if nx else 0
        dn = -13 * far(steps[i], steps[i - 1]) * (1 - ez(t, t1 - .1, t1 + .14)) if i else 0
        return x, y, a, 0.0, up + dn
    _, _, x0, y0, a0 = steps[i - 1]
    q = (t - t0) / (t1 - t0)
    k = q * q * (3 - 2 * q)
    far = min(1, math.hypot(x - x0, y - y0) / .5)
    turn = min(1, abs(wrap(a - a0)) / 30)
    p0 = 30 * far * ez(t0, t0 - .30, t0 + .10)
    pitch = lerp(p0, -13 * far * (1 - ez(t1, t1 - .1, t1 + .14)), ez(q, 0, .85)) + 10 * far * math.sin(math.pi * min(1, q * 2))
    return lerp(x0, x, k), lerp(y0, y, k), a0 + wrap(a - a0) * k, (.055 * far + .03 * turn * (1 - far)) * math.sin(math.pi * q), pitch


def keeper_yaw(t):
    kat = root(w_of(t))
    p = keeper_at(t)
    out = 0.0
    ks = [(0, C.yaw_to(A1, K2)), (B['leave'] + 1.2, C.yaw_to(A1, K2)), (B['leave'] + 3.4, 14.0), (B['halt'] + 4.4, 14.0), (B['halt'] + 5.5, 0.0), (B['freeze'] + .8, 0.0), (B['freeze'] + 1.5, -20.0), (B['pair'] - .3, 90.0), (B['ghost'] + .1, 60.0), (B['crash'] + .4, 0.0), (B['back'] + .5, -80.0), (B['heap'] + .1, -80.0),
          (S_[7] + .2, 20.0), (E_[7] + .4, 60.0), (B['rib1'] - .4, 10.0), (B['ribend'], 0.0), (B['run1'], -40.0), (B['jump'] - .3, 0.0), (B['rewound'] + 1, 0.0), (B['melee'], 10.0), (B['melee'] + .25, 90.0)]
    if t < B['melee'] + .25:
        for (a, ya), (b, yb) in zip(ks, ks[1:]):
            if t <= b:
                return C.ang_lerp(ya, yb, ez(t, a, b))
    y = C.yaw_to(p, V(kat[0], kat[1], 0))
    if t < B['stop'] + .5:
        return y
    q = 75.0                                                                            # along the whip, at her
    y2 = C.yaw_to(RING, V(2.15, -2.60, 0))
    return C.ang_lerp(C.ang_lerp(y, q, ez(t, B['stop'] + .5, B['stop'] + 1.4)), y2, ez(t, B['reach'] - 1.0, B['reach']))


KG = {
    'stop': lambda b: (b['sR'] + b['F'] * .44 + b['U'] * .06 + b['R'] * .02, b['sR'] + b['R'] * .6 - b['U'] * .6, b['U'] * .96 + b['F'] * .15, -b['R']),
    'wind': lambda b: (b['sR'] + b['F'] * .42 + b['U'] * (-.02 + .05 * math.sin(K.S_.t * 5)) + b['R'] * (.05 + .05 * math.cos(K.S_.t * 5)), b['sR'] + b['R'] * .6 - b['U'] * .6, b['F'] * .55 + b['U'] * .75, (-b['R']) @ Matrix.Rotation(1.3 * math.sin(K.S_.t * 2.6), 3, 'Y')),
    'touch': lambda b: (b['sR'] + b['F'] * .40 - b['U'] * .34 - b['R'] * .10, b['sR'] + b['R'] * .6 - b['U'] * .6, b['F'] * .9 - b['U'] * .2, -b['R']),
    'aside': lambda b: (b['sR'] + b['F'] * .20 + b['R'] * .26 - b['U'] * .20, b['sR'] + b['R'] * .6 - b['U'] * .7, b['R'] * .7 + b['F'] * .4, b['F']),
    'catch': lambda b: (b['sR'] + b['F'] * .42 + b['U'] * .0 - b['R'] * .04, b['sR'] + b['R'] * .8 - b['U'] * .3 - b['F'] * .2, b['F'] * .5 + b['U'] * .8, -b['R']),
    'push': lambda b: (b['sR'] + b['F'] * .46 - b['U'] * .02 - b['R'] * .04, b['sR'] + b['R'] * .7 - b['U'] * .5, b['U'] * .9 + b['F'] * .3, -b['R']),
    'whip': lambda b: (b['sR'] + b['F'] * .42 + b['U'] * .05 - b['R'] * .04, b['sR'] + b['R'] * .6 - b['U'] * .6, b['F'] * .95 + b['U'] * .2, -b['R']),
}
KGL = {'push': lambda b: (b['sL'] + b['F'] * .46 - b['U'] * .02 + b['R'] * .04, b['sL'] - b['R'] * .7 - b['U'] * .5, b['U'] * .9 + b['F'] * .3, b['R']),
       'sleeve': lambda b: (b['Cc'] + b['F'] * .27 - b['U'] * .16 + b['R'] * .10, b['sL'] - b['R'] * .6 - b['U'] * .6, b['R'] * .9 + b['F'] * .2, b['U']),
       'aside': lambda b: (b['sL'] + b['F'] * .16 - b['R'] * .24 - b['U'] * .22, b['sL'] - b['R'] * .6 - b['U'] * .7, -b['R'] * .7 + b['F'] * .4, b['F'])}


def keeper_hands(t):
    r = dict(stop=take(t, B['freeze'] - .28, B['freeze'] + 1.2, .22) + take(t, B['stop'] - .15, B['stop'] + 1.2, .2) + take(t, B['slow'] - .1, B['slow'] + .7, .2) * .8, wind=take(t, B['rewind'] - .22, B['rewound'] + .1, .2), touch=take(t, B['touch'] - .5, B['touch'] + 1.7, .45),
             catch=take(t, B['catch'] - .25, B['dust'] + .35, .18), push=take(t, B['wave'] - .35, B['wave'] + .75, .22), whip=take(t, B['reach'] - .7, B['see'] + .3, .6))
    r['aside'] = take(t, B['slow'] + .7, B['ribend'], .4) * .7 + take(t, B['blows'] + .2, B['catch'] - .3, .3) * .6 + take(t, B['lash1'] - .2, B['stop'] - .2, .3) * .7
    l = dict(push=r['push'], aside=r['aside'], sleeve=take(t, S_[7] - 1.0, E_[7] + .5, .4))
    return r, l


# her body as she lets things pass: lean (+ forward), side (+ to her left), twist
KB = [(0, (0, 0, 0)), (B['slow'] - .1, (0, 0, 0)), (B['slow'] + .55, (-9, 20, 14)), (B['slow'] + 1.15, (-6, 19, 10)), (B['slow'] + 1.75, (-7, -21, -16)), (B['slow'] + 2.25, (-6, -19, -12)), (B['slowend'], (-13, 4, 0)), (B['rib3'] + .3, (0, 0, 0)), (B['rib3'] + .62, (-6, 17, 24)), (B['rib3'] + .95, (-4, -14, -20)), (B['ribend'], (0, 0, 0)),
      (B['lash1'] - .2, (0, 0, 0)), (B['lash1'] + .05, (-8, -14, -10)), (B['lash1'] + .5, (0, 0, 0)), (B['lash2'] - .3, (0, 0, 0)), (B['lash2'] - .02, (-10, 14, 12)), (B['lash2'] + .5, (0, 0, 0)), (B['stop'] - .3, (0, 0, 0)), (B['stop'], (-6, 0, 0)), (B['stop'] + .9, (0, 0, 0)),
      (B['reach'], (0, 0, 0)), (B['see'], (4, 0, 0)), (B['see'] + .8, (12, 0, 0)), (B['start'], (10, 0, 0)), (B['cage'], (0, 0, 0)), (B['cage'] + .5, (-8, 0, 0)), (B['shut'], (-3, 0, 0)), (B['calm'], (0, 0, 0)), (999, (0, 0, 0))]


def keeper_plant(S, g, t, yaw):
    """Both her feet on the stone where they came down, her hips as low as that asks for. Returns how low, in the rig's units."""
    kf, a, rg = S.kf, S.keeper['arm'], S.keeper['rig']
    if not hasattr(kf, 'home'):
        b = a.data.bones
        kf.home = {s_: tuple((b[fighter.P + fighter.SIDE[s_] + 'Foot'].head_local * rg.base).xy) for s_ in 'LR'}
    feet = {s_: keeper_foot(q, t) for s_, q in keeper_steps(g, kf.home).items()}
    kf.face = yaw
    drop = 0.0
    for s_, (x, y, fy, lift, pitch) in list(feet.items()):                                    # how far down the hip must come for the leg to reach
        hp = kf.at(fighter.SIDE[s_] + 'UpLeg')
        kn, an = kf.at(fighter.SIDE[s_] + 'Leg'), kf.at(fighter.SIDE[s_] + 'Foot')
        L = ((hp - kn).length + (kn - an).length) * lerp(.999, .985, min(ez(t, g.t0 - TURN, g.t0), 1 - ez(t, g.t1, g.t1 + g.after())))
        if pitch > 0:                                                                   # it rolls over the ball, which does not move
            v, q = kf.toe[s_], math.radians(pitch)
            u = Matrix.Rotation(q, 3, 'X') @ v
            b_, l_ = rg.base, v.length
            df, dz = (u.y - v.y) * b_ - b_ * l_ * (1 - math.cos(q)), (v.z - u.z) * b_ - b_ * l_ * math.sin(q)
            x, y, lift = x + math.sin(math.radians(fy)) * df, y - math.cos(math.radians(fy)) * df, lift + dz
            feet[s_] = (x, y, fy, lift, pitch)
        up = kf.toe[s_].length * rg.base * math.sin(math.radians(max(0, pitch)))
        z = S.surf.level(x, y, .12, 5) + lift + kf.ank[s_] * rg.base + up
        drop = max(drop, hp.z - z - math.sqrt(max(.01, L * L - (hp.x - x) ** 2 - (hp.y - y) ** 2)))
    a.location.z -= drop
    bpy.context.view_layer.update()
    for s_ in 'LR':
        kf.pb[fighter.P + fighter.SIDE[s_] + 'ToeBase'].rotation_quaternion = (1, 0, 0, 0)
    kf.plant({'feet': feet, 'feet_w': 1.0, 'z': a.location.z})
    for s_, f in feet.items():                                                          # the toes stay flat while the heel is up
        if f[4] > 0:
            fighter.about(kf.pb[fighter.P + fighter.SIDE[s_] + 'ToeBase'], Matrix.Rotation(math.radians(f[2] - yaw), 3, 'Z') @ Matrix.Rotation(math.radians(-f[4]), 3, 'X') @ Matrix.Rotation(math.radians(yaw - f[2]), 3, 'Z'))
    bpy.context.view_layer.update()
    return drop / rg.base


def pose_keeper(S, t):
    ch = S.keeper
    a, rg = ch['arm'], ch['rig']
    rest = K._REST.setdefault(a.name, {pb.name: pb.matrix_basis.copy() for pb in a.pose.bones})
    for pb in a.pose.bones:                                                             # (her legs as she was modelled: standing on both feet)
        pb.matrix_basis = Matrix.Identity(4) if pb.name.endswith(('Hips', 'UpLeg', 'Leg', 'Foot', 'ToeBase')) else rest[pb.name]
    p = keeper_at(t)
    yaw, chest = keeper_feet(t)
    _, w, d = keeper_move(t)
    a.rotation_euler = (0, 0, math.radians(yaw))
    a.scale = (rg.base,) * 3
    a.location = V(p.x, p.y, S.surf.level(p.x, p.y, .12, 5) + .006)
    bpy.context.view_layer.update()
    rb = ch['robe']
    per = rb.D[-1]
    ph = rb.phase(d % per)
    rb.legs(ph, w)
    g = keeper_leg(t)
    if g:
        w = max(w, .001)
        low = keeper_plant(S, g, t, yaw)
    else:
        low = rb.drop() if w > 0 else 0.0
        a.location.z -= low * rg.base
    st_ = 2 * math.pi * ph / rb.clip.duration
    ln, sd, tw = keys([(k, v, 's') for k, v in KB], t)
    rb.shape(low, .035 * w * math.sin(st_ - .5) + .10 * math.radians(sd))
    bpy.context.view_layer.update()
    S.kf.face = yaw + chest
    br = math.sin(t * 1.45)
    fear = ez(t, B['calm'], B['birds'])
    for n in ('Spine', 'Spine1', 'Spine2'):
        fighter.about(S.kf.pb[fighter.P + n], Matrix.Rotation(math.radians((tw + chest) / 3), 3, 'Z') @ Matrix.Rotation(math.radians((ln + br + 2.5 * w + 4 * fear) / 3), 3, 'X') @ Matrix.Rotation(math.radians(sd / 3), 3, 'Y'))
    # what the mask looks at
    kat = root(w_of(t))
    look = V(kat[0], kat[1], S.surf.level(kat[0], kat[1]) + 1.45)
    mix = lambda q, k: look.lerp(q, k)
    look = mix(wolf_head(S, 0), take(t, B['leap'], B['pair'], .4))
    look = look.lerp(V(-.2, -9, 1.2), take(t, S_[5] - 2.2, S_[5] + .2, .7) * .5)
    look = look.lerp(V(p.x + 1.2 * math.sin((t - B['pair']) * 2.2), p.y - 1, TZ + .9), take(t, B['pair'], B['crash'] + .6, .25))
    look = look.lerp(wolf_head(S, 0), take(t, B['back'], B['heap'] + .5, .4))
    look = look.lerp(V(1.4, -2.2, TZ + 1.5), take(t, B['stop'] + .8, B['see'] - .9, .6) * .6)
    look = look.lerp(V(RING.x + .30, RING.y - .5, TZ + .15), take(t, B['see'] - .5, B['start'] + .1, .5))
    hd = S.kf.at('Head') + V(0, 0, .1)
    R = a.matrix_world.inverted().to_3x3()
    v = (R @ (look - hd)).normalized()
    turn = math.degrees(math.atan2(v.x, -v.y))
    nod = -math.degrees(math.asin(max(-1, min(1, v.z))))
    turn = wrap(turn - chest)
    if abs(turn) > 110 and abs(chest) > 4 and turn * chest < 0:                         # something behind her: she looks over the shoulder she is already turned to
        turn += math.copysign(360, chest)
    if turn > 64 and B['crash'] < t < B['back'] + 1.2:                                  # (to the first wolf by way of her right shoulder, where she is about to turn)
        turn -= 360
    turn, nod = max(-64, min(64, turn)), max(-26, min(34, nod)) + 2
    for wh in LINES:
        if wh[2] == 'keeper' and wh[0] <= t <= wh[1]:
            env = min(1, (t - wh[0]) / .3, (wh[1] - t) / .3)
            nod += env * (2.2 * math.sin(t * 3.1) + 1.2 * math.sin(t * 5.2))
            turn += env * 2.5 * math.sin(t * 1.3)
    tilt = 9 * take(t, S_[5] - .2, B['charge'], .8) + 8 * take(t, S_[7] - .2, E_[7] + 1, .5) - 10 * take(t, B['touch'], B['heap'], .8)
    nod += 9 * take(t, S_[12] + .5, S_[13] - .2, 1.0)                                    # she cannot meet her eye; and then she does
    S.kturn = yaw + chest + turn
    for n, k in (('Neck', .35), ('Head', .65)):
        fighter.about(S.kf.pb[fighter.P + n], Matrix.Rotation(math.radians(turn * k - tw * .3), 3, 'Z') @ Matrix.Rotation(math.radians(nod * k), 3, 'X') @ Matrix.Rotation(math.radians(tilt * k - sd * .35), 3, 'Y'))
    r, l = keeper_hands(t)
    b = VV.body(ch)
    for side, ws, G in (('R', r, KG), ('L', l, KGL)):
        ws = {g: min(1, q) for g, q in ws.items() if q > 1e-3 and g in G}
        free = max(1 - sum(ws.values()), 1e-3)
        rs = K.KG['rest'][side]
        tw_ = [((rs[0](b), rs[1](b), rs[2](b), None), free)] + [(G[g](b), q) for g, q in ws.items()]
        tot = sum(q for _, q in tw_)
        vec = lambda i: sum((g[i] * q for g, q in tw_), Vector()) / tot
        VV.ik_arm(ch, side, vec(0), vec(1), 1.0, vec(2).normalized())
        th = [(g[3], q) for g, q in tw_ if g[3] is not None]
        if th:
            a_ = sum((g * q for g, q in th), Vector())
            S.kf.turn_hand(side, vec(2).normalized(), a_.normalized(), min(1, sum(q for _, q in th)))
        ch['hands'].apply(fighter.SIDE[side], F.hands.mix(F.hands.GRIPS['relaxed'], F.hands.GRIPS['open'], min(1, sum(ws.values()))))
    bpy.context.view_layer.update()


# ------------------------------------------------------------------ the wolves
WC = W['charge']
SX = lambda y: px(y)
_pk = W['pack']
OUT_OF = [(-3.75, -12.75), (3.95, -12.25), (-3.45, -14.45)]                                 # where each of them waits in the undergrowth, from the middle of the road
MEET = V(-.90, -2.50, 0)
def stroll(t0, t1, *P):
    """Keys for a Path: through the points at one even walking pace, easing into it and out of it."""
    P = [np.array(p, float) for p in P]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    pts = np.array([.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - 3 * c + d - a) * u ** 3) for a, b, c, d in zip(P, P[1:], P[2:], P[3:]) for u in np.arange(0, 1, .02)] + [P[-2]])
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    T, r, out = t1 - t0, .7, []
    for u in np.linspace(0, T, 27):
        k = u * u / (2 * r) if u < r else u - r / 2 if u < T - r else T - r - (T - u) ** 2 / (2 * r)
        l = k / (T - r) * L[-1]
        out.append((t0 + u, float(np.interp(l, L, pts[:, 0])), float(np.interp(l, L, pts[:, 1]))))
    print('stroll', round(L[-1], 2), 'm at', round(L[-1] / (T - r), 2), 'm/s')
    return out


WP = [Path([*stroll(_pk - .40, _pk + 6.1, (px(-12.75) - 3.75, -12.75), (px(-12.45) - 2.30, -12.45), (px(-11.4) - 1.05, -11.40), (px(-9.8) - .80, -9.80), (px(-8.15) - .80, -8.15)), (WC, px(-8.15) - .80, -8.15), (WC + .75, px(-7.0) - .2, -6.6), (W['leap'], .04, -5.45), (W['freeze'], .04, -4.74), (W['freeze'] + .45, .10, -2.45), (W['land'] + .55, .02, -1.42), (W['land'] + 1.0, -.45, -1.18), (W['pair'] + .5, -1.7, -1.05),
            (W['crash'], -3.0, -1.25), (W['back'], -3.15, -1.95), (W['touch'] - .60, -2.66, -2.06), (W['touch'] + 30, -2.66, -2.06)]),
      Path([*stroll(_pk + .15, _pk + 6.7, (px(-12.25) + 3.95, -12.25), (px(-12.0) + 2.40, -12.00), (px(-11.0) + 1.10, -11.00), (px(-9.6) + .86, -9.60), (px(-8.0) + .84, -8.0)), (WC + .15, px(-8.0) + .84, -8.0), (WC + 1.1, .62, -6.7), (W['freeze'], .62, -5.1), (W['freeze'] + .55, 1.35, -3.1), (W['freeze'] + 1.2, 2.75, -2.35), (W['ghost'] - .55, 2.95, -2.35), (W['ghost'] + .10, 2.05, -2.46), (W['crash'], MEET.x + 1.03, MEET.y)]),
      Path([*stroll(_pk + .75, _pk + 7.2, (px(-14.45) - 3.45, -14.45), (px(-14.0) - 1.85, -14.00), (px(-12.9) - .45, -12.90), (px(-11.4) - .02, -11.40), (px(-10.05) + .02, -10.05)), (WC + .3, px(-10.05) + .02, -10.05), (WC + 1.4, -.35, -7.6), (W['freeze'], -.45, -6.0), (W['freeze'] + .75, -1.35, -3.15), (W['freeze'] + 1.45, -3.0, -2.55), (W['ghost'] - .1, -3.35, -2.5), (W['ghost'] + .25, -3.18, -2.50), (W['crash'], MEET.x - 1.05, MEET.y)])]
FACE = [[(WC - 1, None), (WC, None)]] * 3
CR = W['crash']


def mixpose(A, B_, k):
    if k <= 0:
        return A
    if k >= 1:
        return B_
    out = {}
    for n in A:
        c = BW.piv(n)
        a, b = Matrix(A[n].tolist()), Matrix(B_[n].tolist())
        q = a.to_quaternion().slerp(b.to_quaternion(), k)
        pa, pb = a @ Vector(c), b @ Vector(c)
        m = q.to_matrix()
        M = np.eye(4)
        M[:3, :3] = np.array(m)
        M[:3, 3] = np.array(pa.lerp(pb, k)) - M[:3, :3] @ c
        out[n] = M
    return out


_PR = {}


def paw_print(i, leg, n, k, d0, d1, rest):
    """Where paw leg of wolf i comes down for the n-th time: (x, y) in the world. Between d0 and d1 metres along its way it walks; at the end it stands as in rest."""
    key = (i, leg, n, d1)
    if key not in _PR:
        p = WP[i]
        d = (n + BW.PHASE[leg] + BW.DUTY / 2) * BW.STRIDE * k
        end = ez(d, d1 - .25, d1)
        d = min(max(d, d0), d1)
        w = p.t0 + float(np.interp(d + (1e-4 if d <= d0 else -1e-4), p.d, np.arange(len(p.d)))) / p.hz
        x, y, *_ = p(w)
        a = math.radians(wolf_yaw(i, w))
        h, sd, fo = BW.HOME[leg], BW.LEGS[leg][4], leg[0] == 'f'
        r = rest.get(leg, (0, 0, 0))
        u = (h[0] + lerp(0 if fo else BW.HIND_X, r[0], end)) * k
        v = (h[1] + lerp(-sd * (.045 if fo else .03), r[1], end)) * k
        _PR[key] = (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))
    return _PR[key]


LAND = {}


def stones(ground):
    """{leg: height}: a paw in the air goes from the height of one stone to the height of the next, and over whatever stands between."""
    out = {}
    for g, (a, b, e) in LAND.items():
        za, zb = ground(*a), ground(*b)
        out[g] = lerp(za, zb, e)
        if 0 < e < 1:
            top = max(ground(lerp(a[0], b[0], q), lerp(a[1], b[1], q)) - lerp(za, zb, q) for q in (.2, .35, .5, .65, .8))
            out[g] += max(0.0, top) * min(1.0, 5 * e * (1 - e))
    return out


settle = lambda w, t1: .56 * ez(w, t1 - .75, t1 + .6)                                       # coming to a halt, every paw still finishes its step
HALT = [_pk + 6.1, _pk + 6.7, _pk + 7.2]


def paws(i, w, x, y, yaw, d, k, t1, rest, t0=None):
    """{leg: (x, y, step)} for bonewolf.walk: every paw stays on its stone until it is lifted, and is carried from print to print."""
    d1, d0 = WP[i](t1)[2], WP[i](t0)[2] if t0 else 0.0
    c, s, out = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), {}
    for leg, ph in BW.PHASE.items():
        u = d / (BW.STRIDE * k) + settle(w, t1) - ph
        n = math.floor(u)
        a, b = paw_print(i, leg, n, k, d0, d1, rest), paw_print(i, leg, n + 1, k, d0, d1, rest)
        e = ez(u - n, BW.DUTY, 1.0)
        px_, py_ = lerp(a[0], b[0], e) - x, lerp(a[1], b[1], e) - y
        h = BW.HOME[leg]
        loc = lambda q: (((q[0] - x) * c + (q[1] - y) * s) / k, (-(q[0] - x) * s + (q[1] - y) * c) / k)
        LAND[leg] = loc(a), loc(b), e
        out[leg] = ((px_ * c + py_ * s) / k - h[0], (-px_ * s + py_ * c) / k - h[1], min(1, math.hypot(a[0] - b[0], a[1] - b[1]) / (.5 * BW.STRIDE)))
    return out


def wolf(S, i, t, w):
    wf = S.W[i]
    if w > 100 or w < W['eyes'] - .2:
        if i == 0 and w > 100:                                                          # what is left of it: a heap of old stones in flower
            return wf.set(S.heap0, HEAP, 0, 0.0)
        return wf.set(S.stand, (0, 0, -60), 0, 0.0, False)
    p = WP[i]
    x, y, d, v, h = p(w)
    yaw = math.degrees(math.atan2(h[1], h[0])) if v > .25 else S.wyaw[i]
    S.wyaw[i] = yaw
    yaw = wolf_yaw(i, w)
    light, eye = ez(w, W['pack'] - .4, W['pack'] + 1.4), ez(w, W['eyes'] + .25 * i, W['eyes'] + .25 * i + .15) * (1 if not .10 < (w - W['eyes'] - .9 - i * .2) < .2 else .1)
    k = wf.size
    walk_u, run_u = d / (BW.STRIDE * k) + settle(w, HALT[i]), d / (2.4 * 1.15 * k) + .1 * i
    run = ez(w, WC + (0, .15, .3)[i], WC + (0, .15, .3)[i] + .4)
    calm = ez(w, p.t0, p.t0 + .5) * (1 - ez(w, HALT[i] - .30, HALT[i] + .85)) if w < WC else ez(v, 0, .7)
    stand = [BW.SNARL, BW.STALK, dict(BW.STALK, jaw=16, neck=-30, head=(24, 0, 0))][i]
    br = math.sin(w * 2.6 + i)
    turn = max(-26, min(26, ((wolf_yaw(i, w + .14) - wolf_yaw(i, w - .14) + 180) % 360 - 180) * .75))        # it bends into its turns
    look = 9 * math.sin(w * .9 + 2 * i) + turn * .5
    stand = dict(stand, lift=stand['lift'] + .008 * br, jaw=stand['jaw'] + 3 * br)

    pr = paws(i, w, x, y, yaw, d, k, HALT[i], stand['feet']) if w < WC + .8 else None
    if pr:
        stand = dict(stand, feet={g: (q[0], q[1], 0) for g, q in pr.items()})

    def fn(ground):
        gz = stones(ground) if pr else None
        A = mixpose(BW.pose(ground=ground, gz=gz, **stand), BW.walk(walk_u, 1.0, prints=pr, gz=gz, ground=ground, neck=-34, head=(26, look, 0), jaw=10 + 3 * math.sin(w * 3.1 + i), side=turn), calm)
        return mixpose(A, BW.gallop(run_u, 1.15, ground=ground), run) if run > 0 else A
    if i and CR - .36 < w <= CR:                                                        # both of them spring at her, and she is not there
        L, e = BW.pose(**dict(BW.LEAP, lift=0, pitch=9, jaw=40)), ez(w, CR - .36, CR - .10)
        return wf.put(lambda ground: mixpose(fn(ground), L, e), x, y, yaw, S.surf, 1.0, up=.17 * e)
    if i == 0 and w > W['leap'] - .12:
        a, b = W['leap'], W['freeze'] + .45
        q = seg(w, a, b)
        if w < b:                                                                       # the leap, and the place where it hangs
            z0, z1 = S.surf.level(.04, -5.45, .3), TZ
            z = lerp(z0, z1, q) + 1.12 * math.sin(math.pi * min(1, q * .98)) ** .9
            L = BW.pose(**dict(BW.LEAP, lift=0, pitch=22 - 44 * q, jaw=20 + 16 * ez(w, a, a + .3)))
            if w > a + .16:
                return wf.set(L, (x, y, z), yaw, light, eye=1)
            e = ez(w, a - .12, a + .16)                                                 # off the last step: every paw leaves it smoothly
            return wf.put(lambda ground: mixpose(fn(ground), L, e), x, y, yaw, S.surf, light, up=(z - S.surf.level(x, y)) * e)
        k2 = take(w, b, W['land'] + .9, .2)                                             # and lands on nothing, and skids
        skid = dict(lift=-.16, pitch=10, neck=-8, head=(6, 0, 0), jaw=22, back=16, tail=(60, 0), feet={'fL': (.30, .05, 0), 'fR': (.26, -.05, 0), 'hL': (.30, .04, 0), 'hR': (.22, -.05, 0)})

        sn = BW.SNARL
        pr2 = paws(0, w, x, y, yaw, d, k, W['touch'] - .60, sn['feet'], W['crash'] + .2) if w > W['crash'] + .2 else None
        if pr2:
            sn = dict(sn, feet={g: (q[0], q[1], 0) for g, q in pr2.items()})

        def fn2(ground):
            u = d / (2.4 * .7 * k)
            A = mixpose(BW.pose(ground=ground, **BW.SNARL), BW.gallop(u, .7, ground=ground), min(1, v / 1.2))
            slow = ez(w, W['crash'] + .15, W['crash'] + .7)
            A = mixpose(A, mixpose(BW.pose(ground=ground, gz=stones(ground) if pr2 else None, **sn), BW.walk(d / (BW.STRIDE * k) + settle(w, W['touch'] - .60), 1.0, prints=pr2, gz=stones(ground) if pr2 else None, ground=ground, neck=-44, head=(32, 0, 0), jaw=20), 1 - ez(w, W['touch'] - .95, W['touch'] - .03)), slow)
            A = mixpose(A, BW.pose(ground=ground, **skid), k2)
            return mixpose(BW.pose(ground=None, **dict(BW.LEAP, lift=0, pitch=-22, jaw=36)), A, ez(w, b, b + .22))
        if w < W['touch']:
            return wf.put(fn2, x, y, yaw, S.surf, 1.0)
        old = ez(w, W['touch'], W['touch'] + 1.3)
        q = ez(w, W['touch'] + .7, W['touch'] + 2.5)
        z0 = S.surf.level(x, y, .5)
        cz = lambda ground: BW.pose(ground=ground, **dict(BW.SNARL, jaw=27 - 20 * old, head=(26 - 14 * old, 0, 8), lift=-.05 - .12 * old))
        wf.put(cz, x, y, yaw, S.surf, 1 - old)
        S.moss.default_value = 1.0 * ez(w, W['touch'], W['touch'] + 2.2)
        if q > 0:
            H = to_world(S.heap0, HEAP, 0, k)
            for n, o in wf.parts.items():
                kq = ez(w, W['touch'] + 1.0 + .8 * S.stag[n], W['touch'] + 1.55 + .8 * S.stag[n])
                blend_ob(o, H[n], kq, BW.piv(n), k)
        return
    if w > CR:                                                                          # clatter
        S.burst(i, w)
        return
    wf.put(fn, x, y, yaw, S.surf, max(light, .0), z=None)
    wf.eye.default_value = 2.4 * max(eye, light)
    if light < .03:
        for o, *_ in wf.balls[:2]:
            o.hide_render = eye < .03
    if w < W['pack'] - .26:                                                             # only eyes among the leaves, until the shot in which they come out
        for o in wf.parts.values():
            o.hide_render = True
        for o, *_ in wf.balls[2:]:
            o.hide_render = True
        for o, *_ in wf.balls[:2]:
            o.matrix_world = o.matrix_world @ Matrix.Diagonal((1.5, 1.5, 1.5, 1))
        wf.li.energy = 2.5 * eye


HEAP = (-2.40, -2.05, TZ)


OUTWARD = [(lambda h: (h[0] / math.hypot(*h), h[1] / math.hypot(*h)))(p(p.t0 + .9)[4]) for p in WP]      # until it moves, it faces the way out


def wolf_yaw(i, w):
    """The way it faces, turned with some weight: no wolf spins round between two frames."""
    if i not in YAW:
        T = np.arange(WP[i].t0 - 2, WP[i].t0 + (len(WP[i].p) - 1) / WP[i].hz + 1, 1 / 60) if i else np.arange(WP[i].t0 - 2, W['touch'] + 6, 1 / 60)
        a = np.unwrap(np.radians([raw_yaw(i, q) for q in T]))
        sg = .13 * 60
        r = np.arange(-int(3 * sg), int(3 * sg) + 1)
        g = np.exp(-.5 * (r / sg) ** 2)
        YAW[i] = T[0], np.degrees(np.convolve(np.pad(a, len(r) // 2, mode='edge'), g / g.sum(), 'valid'))
    t0, a = YAW[i]
    return float(np.interp((w - t0) * 60, np.arange(len(a)), a))


YAW = {}


def raw_yaw(i, w):
    """The way it faces: the way it is going, turned smoothly; standing, up the road."""
    r = np.linspace(-.22, .22, 9)
    x = y = 0.0
    for q in r:
        *_, v, h = WP[i](w + q)
        k = min(1, v / .4)
        rest = OUTWARD[i] if w < W['pack'] + 2.5 else (0.0, 1.0) if w < W['leap'] else (1.0, -.02)
        n = max(v, 1e-6)
        x += h[0] / n * k + rest[0] * (1 - k)
        y += h[1] / n * k + rest[1] * (1 - k)
    return math.degrees(math.atan2(y, x))


def wolf_head(S, i):
    return S.W[i].parts['skull'].matrix_world @ (Vector(BW.piv('skull')) + V(.15, 0, 0))


def to_world(M, at, yaw, size):
    Wm = Matrix.Translation(Vector(at)) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Diagonal((size,) * 3 + (1,))
    return {n: Wm @ Matrix(m.tolist()) for n, m in M.items()}


def blend_ob(o, T, k, c, size):
    if k <= 0:
        return
    a = o.matrix_world.copy()
    c = Vector(c)
    pa, pb = a @ c, T @ c
    q = a.to_quaternion().slerp(T.to_quaternion(), k)
    p = pa.lerp(pb, k * k)
    m = Matrix.LocRotScale(V(0, 0, 0), q, (size,) * 3)
    o.matrix_world = Matrix.Translation(p - m @ c) @ m


def make_burst(S):
    """Two wolves meet at full tilt (lib/wreck.py)."""
    done = set()

    def burst(i, w):
        wf = S.W[i]
        if i not in done:
            done.add(i)
            wolf(S, i, 0, CR - 1e-4)
            bpy.context.view_layer.update()
            *_, v, h = WP[i](CR - .02)
            S.wreck.break_up(i, wf, (h[0], h[1], 0), min(4.2, v))
        S.wreck.set(i, wf, w - CR)
    return burst, done


# ------------------------------------------------------------------ ribs, shield, whip
def slot(j, k=0.0):
    """Where rib j stands in the floor. k 0..1: how far the cage has grown and closed."""
    a = 2 * math.pi * (SLOT[j] + .5) / 8 + .2
    out = V(math.cos(a), math.sin(a), 0)
    s = 1 + 3.7 * k
    th = 1 + 1.35 * k
    tilt = lerp((.16, -.10, .22, .05, .18, -.06, .12, .20)[j], -.06, k)
    X = (V(0, 0, 1) + out * tilt * (1 - k) - out * .10 * k).normalized()
    Z = (out - X * out.dot(X)).normalized()
    R = Matrix((X, Z.cross(X), Z)).transposed()
    base = RING + out * lerp(RR, RR * .92, k) + V(0, 0, TZ - .05)
    return Matrix.Translation(base) @ R.to_4x4() @ Matrix.Diagonal((s, th, s * .62 if k > 0 else 1, 1)) @ Matrix.Translation((.23, 0, 0))


def ribs(S, t, w):
    for j, o in enumerate(S.ribs):
        a, idx = next((a, q) for a, q in THROWS if j in q)
        n = idx.index(j)
        if w < a - .75:
            o.hide_render = True
            continue
        o.hide_render = False
        grow = ez(w, a - .75 + .1 * n, a - .40 + .1 * n)
        if w < a:                                                                       # in her hand; the others hang beside it
            p, ax = S.throw_hand
            R = ax.to_track_quat('X', 'Z').to_matrix().to_4x4()
            M = Matrix.Translation(p) @ R @ Matrix.Translation((.23 - .07, 0, -.06))
            if n:
                sd = V(-1, 0, 0) if n == 1 else V(-.45, 0, 1)
                q = w * 7 + n * 2
                M = Matrix.Translation(p + sd * (.26 + .03 * math.sin(q)) + V(0, 0, .04 * math.sin(q * .7))) @ R @ Matrix.Rotation(q, 4, 'Y')
            o.matrix_world = M @ Matrix.Diagonal((grow, grow, grow, 1)) if grow < 1 else M
            S.rel[j] = o.matrix_world.translation.copy()
            continue
        T = slot(j, ez(t, B['cage'] + .05 * j, B['shut'] + .03 * j) if w > 100 else 0)
        q = (w - a) / (FLY + .05 * n)
        if q >= 1 or w > 100:                                                           # it stands and shivers
            z = w - a - FLY if w < 100 else 9
            o.matrix_world = T @ Matrix.Rotation(.16 * math.exp(-z * 5) * math.sin(z * 60), 4, 'Y')
        else:
            p0 = S.rel.get(j) or V(RX - .3, RY + .3, 1.7)
            p1 = T.translation.copy()
            sd = (1, -1, 1, -1, .25, -1, 1, .1)[j]
            h = TZ + (1.45, 1.10, 1.45, 1.10, 2.16, 1.15, 1.30, 1.0)[j]
            on = [(0, *p0), (.26, *(p0.lerp(RING, .42) + V(sd * 1.0, 0, 0)).to_2d(), 2.5), (.50, RING.x + sd * .98, RING.y - 1.30, h + .12), (.71, RING.x + sd * .40, RING.y - .34, h), (.87, RING.x + sd * .46, RING.y + .34, h - .45), (1, *p1)]
            i = next(i for i in range(5) if q <= on[i + 1][0])
            tan = [Vector(on[1][1:]) - Vector(on[0][1:])] + [(Vector(on[n_ + 1][1:]) - Vector(on[n_ - 1][1:])) / (on[n_ + 1][0] - on[n_ - 1][0]) for n_ in range(1, 5)] + [(Vector(on[5][1:]) - Vector(on[4][1:])) / .13]
            tan[0] = tan[0] / .26
            hh = on[i + 1][0] - on[i][0]
            k = (q - on[i][0]) / hh
            p = Vector(on[i][1:]) * (2 * k ** 3 - 3 * k * k + 1) + tan[i] * hh * (k ** 3 - 2 * k * k + k) + Vector(on[i + 1][1:]) * (3 * k * k - 2 * k ** 3) + tan[i + 1] * hh * (k ** 3 - k * k)
            spin = Matrix.Rotation(.35 * sd, 4, 'X') @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Rotation(w * 17 * (1 if sd > 0 else -1), 4, 'Y')
            e = ez(q, .84, 1)
            rot = spin.to_quaternion().slerp(T.to_quaternion(), e)
            o.matrix_world = Matrix.Translation(p) @ rot.to_matrix().to_4x4()
    S.rib_glow.default_value = .8 + 2.2 * take(t, B['see'] - .4, B['cage'] + .4, .5) + 1.0 * take(t, B['rib1'] - .8, B['ribend'], .4)


def whip_dir(w):
    f = keys(WDIR, w)
    yaw = math.radians(kat_yaw_fight(max(w, W['spine'])))
    Fv, R = V(math.sin(yaw), -math.cos(yaw), 0), V(-math.cos(yaw), -math.sin(yaw), 0)
    return (Fv * f[0] + R * f[1] + V(0, 0, f[2])).normalized()


def whip_path(S, w, t, g):
    """Each link goes the way her hand went a moment before: so a flick runs down it like a wave."""
    n, L = 60, S.whip.length()
    P = [g.copy()]
    ds = L / n
    slack = keys([(W['spine'], (1.0,)), (W['locked'], (1.0,)), (L1 - .9, (.35,)), (L1 - .4, (0.0,)), (W['stop'] + .05, (0.0,)), (W['cage'], (.25,)), (W['shut'], (.55,)), (999, (.8,))], w)[0]
    for i in range(1, n + 1):
        s = i / n
        d = whip_dir(w - LAG * s ** .85)
        dr = slack * min(1, s * 1.6)
        d = (d * (1 - dr) + V(-.25, -.1, -1) * dr).normalized() if dr > 0 else d
        p = P[-1] + d * ds
        fl = (TZ if p.y > VG.TOP_Y else K.floor_z(p.y)) + .05 * S.whip.size(int(s * (S.whip.n - 1)))
        if p.z < fl:
            h = V(d.x, d.y, 0)
            h = h.normalized() if h.length > .05 else V(-1, 0, 0)
            p = P[-1] + h * ds
            p.z = max(fl, min(p.z, P[-1].z))
        P.append(p)
    kf = ez(w, L3 - .22, W['stop'] - .005) * (1 - ez(w, W['start'] + .02, W['start'] + .45)) if w > 100 else 0
    if kf > 0:                                                                          # the third: a last wave runs down it, and the tip stops a hand's breadth from her mask
        tip = S.mask_at
        dv = tip - g
        up = (V(0, 0, 1) - dv.normalized() * dv.normalized().z).normalized()
        sd = dv.normalized().cross(up)

        def wave(am):
            return [g + dv * s_ + up * am * math.sin(3 * math.pi * s_) * (s_ * (1 - s_) * 4) ** .5 + sd * am * .35 * math.sin(2 * math.pi * s_) for s_ in (i / 90 for i in range(91))]
        lo_, hi_ = 0.0, 1.2
        for _ in range(12):
            am = (lo_ + hi_) / 2
            q = wave(am)
            lo_, hi_ = (am, hi_) if sum((b - a).length for a, b in zip(q, q[1:])) < L else (lo_, am)
        c = [0.0]
        for a, b in zip(q, q[1:]):
            c.append(c[-1] + (b - a).length)
        for i in range(1, n + 1):
            s = min(i / n * c[-1], c[-1] - 1e-6)
            j = next(j for j in range(1, len(c)) if c[j] >= s)
            P[i] = P[i].lerp(q[j - 1].lerp(q[j], (s - c[j - 1]) / max(c[j] - c[j - 1], 1e-6)), kf)
    k = ez(t, B['cage'] + .5, B['shut'] + .7) if w > 100 else 0                         # round the ribs it goes
    if k > 0:
        a0 = math.atan2(g.y - RING.y, g.x - RING.x)
        rim = RING + V(math.cos(a0 - .35), math.sin(a0 - .35), 0) * 1.0 + V(0, 0, TZ + 1.08)
        q = [g, g.lerp(rim, .5) - V(0, 0, .22), rim] + [RING + V(math.cos(a0 - .35 - .42 * j), math.sin(a0 - .35 - .42 * j), 0) * (1.0 - .004 * j) + V(0, 0, TZ + 1.08 - .035 * j) for j in range(1, 16)]
        Q = [z[0] for z in F.ak.catmull(q, 8)]
        c = [0.0]
        for a, b in zip(Q, Q[1:]):
            c.append(c[-1] + (b - a).length)
        for i in range(1, n + 1):
            s = i * ds
            j = next((j for j in range(1, len(c)) if c[j] >= s), len(c) - 1)
            e = max(0, min(1, k * 1.6 - .6 * i / n))
            P[i] = P[i].lerp(Q[j - 1].lerp(Q[j], (s - c[j - 1]) / max(c[j] - c[j - 1], 1e-6)), e * e * (3 - 2 * e))
    return P


def whip(S, t, w):
    if not whip_on(w):
        for o in (*S.whip.o, S.whip.cu, S.whip.grip):
            o.hide_render = True
        return
    g, a = S.fi.held('R', .0165)
    q = a.to_track_quat('Z', 'Y')
    k = ez(w, W['spine'], W['spine'] + .5)
    S.whip.grip.matrix_world = Matrix.LocRotScale(g, q, (max(k, .01),) * 3)
    S.path = whip_path(S, w, t, g + a * .105)
    S.whip.set(S.path, (0, 1, .3))
    S.whip.grip.hide_render = k < .02
    T0, T1 = W['spine'] + .35, W['locked'] - .15
    if w < T1 + .3:
        n = S.whip.n
        S.whip.scatter(S.links0, [seg(w, T0 + (T1 - T0) * .82 * (i / n) ** .8, T0 + (T1 - T0) * .82 * (i / n) ** .8 + .34) for i in range(n)])
    S.whip.glow.default_value = 1.0 + 1.6 * take(w, W['locked'] - .3, W['locked'] + .5, .2) + 1.2 * take(t, B['lash3'] - .4, B['stop'] + .2, .15)
    S.whip.thread.default_value = 2.4 * ez(w, W['locked'] - .5, W['locked'])


def shield(S, w):
    o = S.shield
    k = take(w, W['dust'] + .75, HIT + .9, .28) if w > 100 else 0
    o.hide_render = k < .02 or w > HIT + .04
    if not o.hide_render:
        p, ax = S.shield_at
        f = root(w)
        yaw = math.radians(f[2])
        fw = V(math.sin(yaw), -math.cos(yaw), 0)
        y = (fw - ax * fw.dot(ax)).normalized()
        R = Matrix((y.cross(ax), y, ax)).transposed()
        o.matrix_world = Matrix.LocRotScale(p + fw * .035, R.to_quaternion(), (max(k, .01) * 1.75,) * 3)


# ------------------------------------------------------------------ build
def make_dust(S, coll):
    r = np.random.default_rng(3)
    grit, _ = VG.mat_emit('DuelSpark', '#ffb45a', 5.0)
    dust = K.VG.OV.mat_plain('DuelGrit', '#a08a62', .95)
    S.spark, S.grit = timefx.Dust(coll, 'DuelSparks', grit), timefx.Dust(coll, 'DuelGrit', dust)
    ball = lambda n, v, up=0.0: r.normal(size=(n, 3)) * v + (0, 0, up)
    at = lambda c, n, s: np.array(c) + r.normal(size=(n, 3)) * s
    X = (MEET.x, MEET.y, TZ + .95)
    S.spark.add(CR - .06, at(X, 900, .07), ball(900, 3.3, 1.3), 1.0, .012, 2.6, 2.6, 1)
    S.grit.add(CR - .04, at(X, 700, .16), ball(700, 2.3, 1.3), 1.3, .012, 2.2, 5.0, 2)
    a_ = r.uniform(0, 6.28, 900)
    S.grit.add(CR - .02, np.stack([MEET.x + np.cos(a_) * .15, MEET.y + np.sin(a_) * .15, np.full(900, TZ + .03)], 1), np.stack([np.cos(a_), np.sin(a_), np.zeros(900)], 1) * r.uniform(2.0, 5.2, 900)[:, None] + ball(900, .15, .55), 1.0, .012, 3.4, 2.2, 7)      # a ring of dust runs out along the stones
    S.spark.add(CR + 2.0, np.stack([r.uniform(-2.6, .8, 260), r.uniform(-3.2, -1.2, 260), np.full(260, TZ + .06)], 1), ball(260, .25, .55), 1.5, .008, 1.2, -.3, 3)
    S.grit.add(W['land'] - .02, at((.1, -2.3, TZ + .05), 120, .2), ball(120, .9, .5) * (1, 1, .6) + (0, 1.2, 0), .9, .010, 3, 3, 4)
    for i, (dx, y) in enumerate(OUT_OF):
        S.spark.add(WP[i].t0 + .25, at((px(y) + dx * .93, y, .55), 90, .26), ball(90, .25, .35), 2.0, .007, 1.0, -.1, 5 + i)
    for a, q in THROWS:
        for j in q:
            p = slot(j).translation
            S.grit.add(a + FLY + .05 * q.index(j), at((p.x, p.y, TZ + .03), 45, .03), ball(45, .55, 1.0), .7, .008, 2, 6, 10 + j)
            S.spark.add(a + FLY + .05 * q.index(j), at((p.x, p.y, TZ + .05), 30, .03), ball(30, .7, 1.1), .5, .007, 2, 3, 20 + j)
    c = keeper_at(B['catch'])
    m = np.array([(-.466 - 1.066 * k, -2.492 + .191 * k, 2.507 + .624 * k) for k in r.uniform(0, 1, 420)])
    S.grit.add(W['dust'], m + r.normal(size=(420, 3)) * .018, ball(420, .16, .05), 1.9, .0095, 1.5, 1.6, 30)
    S.spark.add(W['dust'], m[:120], ball(120, .25, .15), 1.0, .007, 1.5, .6, 31)
    h = FIGHT(HIT)
    S.grit.add(HIT + .02, at((h[0] - .42, h[1], TZ + 1.05), 380, .12), ball(380, .8, .3) + (1.7, 0, 0), 1.3, .013, 2.2, 3.5, 32)
    S.spark.add(HIT + .02, at((h[0] - .42, h[1], TZ + 1.05), 220, .12), ball(220, 1.4, .5) + (1.4, 0, 0), .8, .010, 2.2, 1.5, 33)
    n = 200
    S.grit.add(HIT + .12, np.stack([r.uniform(-.3, 1.1, n), -2.85 + r.normal(0, .12, n), np.full(n, TZ + .02)], 1), ball(n, .3, .5) + (.5, 0, 0), .9, .009, 2.5, 2.5, 34)
    for a, y in ((L1, -2.45), (L2, -2.0)):
        S.spark.add(a, at((-1.55, y, TZ + .9 if a == L2 else TZ + .15), 120, .06), ball(120, 1.6, .8), .5, .009, 3, 3, 40)
        S.grit.add(a, at((-1.55, y, TZ + .05), 90, .08), ball(90, 1.0, 1.0), .8, .010, 2, 5, 41)
    k0 = w_of(B['cage'])
    S.grit.add(k0 + .1, np.concatenate([at((slot(j).translation.x, slot(j).translation.y, TZ + .04), 40, .05) for j in range(8)]), ball(320, .5, .7), 1.1, .011, 2, 3, 50)
    S.spark.add(k0 + 1.15, at((RING.x, RING.y, TZ + 2.1), 160, .10), ball(160, .9, .3), 1.1, .008, 2, 1.5, 51)
    S.spark.build()
    S.grit.build()


def forecourt(coll, M):
    """The road is wider at the foot of the stair in this film: room for three wolves, and dry stone under every paw."""
    rnd = random.Random(5)
    mb = F.ak.MeshBuilder('GateRoadWide')
    y = VG.FOOT_Y - .47
    while y > -11.2:
        d = rnd.uniform(.62, .92)
        c = px(y - d / 2)
        for sd in (-1, 1):
            x = 1.22
            lim = 2.05 + rnd.uniform(-.25, .2)
            while x < lim:
                wd = rnd.uniform(.5, .85)
                rot = Matrix.Rotation(rnd.uniform(-.05, .05), 3, 'Z') @ Matrix.Rotation(rnd.uniform(-.02, .02), 3, 'X')
                mb.add(VG.sw.chamfer_box(V(c + sd * (x + wd / 2), y - d / 2, -.055 + rnd.uniform(-.012, .012)), (wd - .05, d - .05, .24), ch=.035, rot=rot), rnd.choice([M['st0'], M['st1'], M['st2']]))
                x += wd
        y -= d
    # and slabs where the road had lost some
    return mb.build(coll)


def crack_in_mask(S, coll):
    """A thin line that runs down the mask from the brow, laid on its surface."""
    rg = S.keeper['rig']
    a = rg.arm
    me = rg.mesh.data
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [p.vertices[:] for p in me.polygons])
    hb = a.data.bones[fighter.P + 'Head'].head_local
    top = max(v.co.z for v in me.vertices)
    H = top - hb.z
    pts = [(-.115, .74), (-.122, .69), (-.108, .655), (-.121, .61), (-.112, .565), (-.128, .525), (-.121, .48), (-.137, .435), (-.130, .39), (-.146, .345), (-.139, .30), (-.150, .27)]
    side = [(3, (-.165, .585)), (7, (-.185, .41)), (9, (-.105, .325))]

    def on(p):
        h = tree.ray_cast(V(p[0] * H, -.5, hb.z + p[1] * H), V(0, 1, 0))[0]
        return (h + V(0, -.0012, 0)) if h else None
    S.crack = []
    m = VG.OV.mat_plain('MaskCrack', '#0b0a08', .9)
    lines = [pts] + [[pts[i], ((pts[i][0] + q[0]) / 2, (pts[i][1] + q[1]) / 2 + .015), q] for i, q in side]
    for li, ln in enumerate(lines):
        for i, (p, q) in enumerate(zip(ln, ln[1:])):
            A, B_ = on(p), on(q)
            if A is None or B_ is None:
                continue
            cu = bpy.data.curves.new('Crack', 'CURVE')
            cu.dimensions, cu.bevel_depth = '3D', .0009 * (1 - .07 * i) * (1 if li == 0 else .6)
            sp = cu.splines.new('POLY')
            sp.points.add(3)
            for j in range(4):
                sp.points[j].co = (*(on((lerp(p[0], q[0], j / 3), lerp(p[1], q[1], j / 3))) or A.lerp(B_, j / 3)), 1)
                sp.points[j].radius = 1
            cu.materials.append(m)
            o = bpy.data.objects.new('Crack', cu)
            coll.objects.link(o)
            S.crack.append((o, i / 12 if li == 0 else .55 + .1 * i))
    print('CRACK', len(S.crack), 'pieces', flush=True)


def build():
    S = K.build()
    K.S_ = S
    S.t = 0.0
    LN = [(a, b, c, d, e) for a, b, c, d, e in LINES]
    C.LINES[:] = LN
    sync = K.load('duel_lipsync.json')
    K.faces.SYNC = {'f': sync, 'm': sync}
    F.GRIP_TIMES.clear()
    F.mixamo_layers = layers
    F.SMOOTH = False
    coll = bpy.data.collections.new('Duel')
    bpy.context.scene.collection.children.link(coll)
    forecourt(coll, S.vg['M'])
    for o in S.vg['plants']:                                                            # nothing growing through the pack, or between it and the camera
        x, y = o.location.x, o.location.y
        if -13.8 < y < -6.7 and abs(x - px(y)) < 3.0 and o.location.z < 2:
            o.location.x = px(y) + math.copysign(3.0 + .25 * abs(x - px(y)), x - px(y))
            o.location.z = float(VG.height(o.location.x, y)) - .03
    rp = random.Random(31)
    pool = {k: [o for o in S.vg['plants'] if o.name.startswith('G_' + k) and o.location.z < 2] for k in ('fern', 'big', 'strap')}
    for i, (dx, y) in enumerate(OUT_OF):                                                # thick leaves for each of them to come out of
        sd = math.copysign(1, dx)
        for kind, u, v, s in (('fern', -.62, .50, 1.05), ('fern', -.66, -.48, 1.0), ('fern', -1.02, .08, .72), ('big', -.05, .95, .95), ('big', .0, -.98, .9), ('fern', .65, .75, 1.2), ('fern', .7, -.7, 1.2), ('big', 1.25, .1, 1.2), ('strap', -1.05, .72, .9), ('strap', -1.0, -.75, .85)):
            o = rp.choice(pool[kind]).copy()
            coll.objects.link(o)
            x, y_ = px(y) + dx + sd * (u + rp.uniform(-.08, .08)), y + v + rp.uniform(-.1, .1)
            o.location = (x, y_, float(VG.height(x, y_)) - .03)
            o.rotation_euler = (0, 0, rp.uniform(0, 6.28))
            o.scale = (s * (.72 if kind == 'big' else .85),) * 3
            o.hide_render = False
            S.vg['plants'].append(o)
    bpy.context.view_layer.update()
    S.surf = footing.Surface(('GateGround', 'GateRoad', 'GateTerrace', 'Cheek', 'Newel'))
    K.talk_mouth.cling(S.kat['face3d'], S.kat['rig'])                                   # her lips follow the skin beneath them
    S.fi, S.kf = fighter.Fighter(S.kat, S.surf), fighter.Fighter(S.keeper, S.surf)
    rb = S.keeper['robe']                                                               # (built by vault3d for three steps; two make a loop that can go on for ever)
    rb.steps, rb.metres, rb.weight = 2, 2 * STEP, .7
    for pb in S.keeper['arm'].pose.bones:
        pb.matrix_basis = Matrix.Identity(4)
    S.keeper['arm'].scale = (S.keeper['rig'].base,) * 3
    bpy.context.view_layer.update()
    for _ in range(4):
        rb.table()
        rb.weight *= rb.metres / rb.D[-1]
    rb.table()
    rb.D *= rb.metres / rb.D[-1]
    print('ROBE stride', round(rb.weight, 2), flush=True)
    S.W = [BX.Wolf(VG, coll, i, s) for i, s in enumerate((1.10, 1.0, 1.04))]
    S.moss = next(n for n in S.W[0].mat.node_tree.nodes if n.name == 'Moss').outputs[0]
    S.stand = BW.pose()
    S.leafy = thicket.Thicket([o for o in S.vg['plants'] if o.location.z < 1.4 and abs(o.location.x - px(o.location.y)) < 7 and -17 < o.location.y < -9.5], WP, W['eyes'] - 2, W['pack'] + 7, [p.t0 for p in WP])
    S.wreck = wreck.Wreck(coll, VG.OV, S.vg['M']['rock'], (MEET.x, MEET.y, TZ), lambda x, y: S.surf.point(x, y), -.62, (-1.02, -3.08, TZ))
    S.heap0 = BW.heap(5, .50)
    rn = random.Random(2)
    S.stag = {n: rn.random() for n in BW.WOLF}
    S.wyaw = [90.0] * 3
    S.burst, S.plan = make_burst(S)
    S.gl = BX.Glyphs(VG, coll)
    S.whip = BX.Whip(VG, coll)
    m, S.rib_glow = BX.mat_bone(VG, 'RibBone', .8)
    S.ribs = [BX.ob(coll, f'Rib{j}', BX.mesh('rib_blade', BK.rib_blade(), .0032, m)) for j in range(8)]
    S.rel = {}
    S.throw_hand = (V(0, 0, -50), V(0, 0, 1))
    S.staff = BX.thing(VG, coll, 'Femur', BK.femur(STAFF_L), .005)
    S.shield = BX.thing(VG, coll, 'Shield', BK.scapula(), .0045)
    S.shield_at = (V(0, 0, -50), V(0, 0, 1))
    r = np.random.default_rng(6)
    S.links0 = []
    for i in range(S.whip.n):
        a, d = r.uniform(0, 6.28), r.uniform(.25, 1.25)
        x, y = 2.15 + math.cos(a) * d, min(-1.0, -2.60 + math.sin(a) * d * .8)
        S.links0.append(Matrix.LocRotScale(V(x, y, (S.surf.point(x, y) if y > VG.TOP_Y else TZ) - .05), Quaternion(Vector(r.normal(size=3)).normalized(), r.uniform(0, 3)), (S.whip.size(i),) * 3))
    S.mask_at, S.path, S.staff_line = None, [], None
    S.clock = {n: timefx.Clock(VG, coll, n) for n in ('palm', 'floor', 'wave')}
    S.ghosts = timefx.Ghosts(VG, coll)
    S.leaves = timefx.Leaves(coll, S.vg['M']['small'] + S.vg['M']['fern'])
    make_dust(S, coll)
    crack_in_mask(S, coll)
    # flowers on the heap
    S.flowers = []
    prot = {k: next(o for o in S.vg['plants'] if o.name.startswith('G_' + k)) for k in ('fern', 'orw', 'orr')}
    for i, (k, x, y, z, s) in enumerate((('fern', -.38, .20, .10, .36), ('fern', .30, -.24, .12, .30), ('orw', -.10, -.22, .16, .85), ('orr', .16, .10, .22, .8), ('orw', .34, .22, .08, .7), ('fern', -.05, .30, .14, .28), ('orr', -.42, -.12, .08, .65))):
        o = prot[k].copy()
        o.hide_render = False
        coll.objects.link(o)
        o.location = V(*HEAP) + V(x, y, z)
        S.flowers.append((o, s, .09 * i))
    # footwork
    S.feet = {'talk': fighter.Feet(lambda w: (K2.x, K2.y, root(min(w, W['leave'] + .34))[2]), -.1, W['leave'] + 1.0),
              'road': fighter.Feet(lambda w: (RX, RY, root(w)[2]) if w < W['rib1'] - 1 else (RX, RY + .22 * ez(w, W['rib1'] - .1, W['rib1']) - .12 * ez(w, W['rib1'] + .3, W['rib1'] + .6) + .2 * ez(w, W['rib3'] - .1, W['rib3']), 180), W['halt'], W['run1'] + .1),
              'again': fighter.Feet(lambda w: (RX, RY, 180), W0 - .1, W['run2'] + .1), 'fight': fighter.Feet(lambda w: root(max(w, W['melee']))[:3], W['melee'], w_of(LENGTH) + 1, dur=.21)}
    # light: later in the day than part one, and redder
    S.vg['sun'].data.color = (1.0, .56, .28)
    S.rim, S.fill2 = (bpy.data.objects.new(n, bpy.data.lights.new(n, 'AREA')) for n in ('DuelRim', 'DuelFill'))
    for o, c, z in ((S.rim, (1.0, .50, .22), 1.8), (S.fill2, (1.0, .84, .68), 2.6)):
        o.data.color, o.data.size, o.data.volume_factor = c, z, .1
        coll.objects.link(o)
    l = bpy.data.lights.new('TimeLight', 'POINT')
    l.color, l.shadow_soft_size, l.use_shadow, l.volume_factor = (1.0, .74, .36), .3, False, .2
    S.tl = bpy.data.objects.new('TimeLight', l)
    coll.objects.link(S.tl)
    print('DUEL built', LENGTH, 's', flush=True)
    return S


# ------------------------------------------------------------------ camera
import duel_cam                                        # noqa: E402


# ------------------------------------------------------------------ per frame
def bend_amount(t):
    """How strongly she is holding time, 0..1 (also what drains the colour, in encode_dl.py)"""
    return max(take(t, B['freeze'] - .1, B['thaw'] + .1, .22), .75 * take(t, B['slow'] - .15, B['slowend'] + .15, .3), .25 * take(t, B['rewind'] - .1, B['rewound'] + .15, .2), take(t, B['stop'] - .04, B['start'] + .06, .14))


def ghosts(S, t):
    S.ghosts.clear()
    out = []
    for a, b in zip(KP, KP[1:]):
        if b[3] == 'g' and a[0] < t < b[0] + .55:
            f = 1 - seg(t, b[0] + .12, b[0] + .55)
            wide = b[0] - B['ghost'] < 1 and a[0] == B['ghost']
            for i, q in enumerate((0.0, .33, .66)):                                     # three of her for an instant, each a moment apart
                s = lerp(a[0], b[0], q)
                if s < t - .02:
                    out.append((s, f * (.5 - .13 * i if not wide else 1)))
    for i, (s, k) in enumerate(out[:4]):
        pose_keeper(S, s)
        S.ghosts.take(i, S.keeper['rig'].mesh, k)


def contact(S):
    pb, mw = S.kat['arm'].pose.bones, S.kat['arm'].matrix_world
    spots = []
    for side in ('Left', 'Right'):
        a, b = (mw @ pb[K.P + side + n].head for n in ('Foot', 'ToeBase'))
        d = V(b.x - a.x, b.y - a.y, 0)
        c = a.lerp(b, .62)
        g = S.surf.under(c.x, c.y, d)
        spots.append((V(c.x, c.y, g), .31, .21, math.atan2(d.y, d.x), min(a.z - .143, b.z - .04) - g))
    k = S.keeper['arm'].location
    spots += [(V(k.x, k.y, S.surf.level(k.x, k.y, .1, 3)), .46, .42, 0, 0), ((spots[0][0] + spots[1][0]) / 2, .62, .55, 0, (spots[0][4] + spots[1][4]) / 2)]
    for i, (o, (c, sx, sy, r, up)) in enumerate(zip(S.contact, spots)):
        o.location = (c.x, c.y, c.z + .012 + .001 * i)
        o.rotation_euler = (0, 0, r)
        o.scale = (sx, sy, 1)
        o.hide_render = up > .12 or (i != 2 and VG.FOOT_Y - .1 < c.y < VG.TOP_Y + .25)


def apply(S, t):
    w = w_of(t)
    S.t = t
    F.SMOOTH = False
    duel_cam.coarse(S, t)
    ghosts(S, t)
    pose_keeper(S, t)
    with J.SceneClock():
        pose_kat(S, t, w)
    kc = take(t, B['catch'] - .10, B['dust'] + .30, .14)                                # her hand closes on the bone itself
    if kc > 0 and S.staff_line:
        a_, z_ = S.staff_line
        D = (z_ - a_).normalized()
        kb_ = VV.body(S.keeper)
        S.kf.arms({'R': (kc, 'hold', a_.lerp(z_, .80), kb_['sR'] + kb_['R'] * .7 - kb_['U'] * .5, D, STAFF_R)})
    for i in range(3):
        wolf(S, i, t, w)
    S.leafy.set(w if w < 100 else 0)
    if w < W['touch']:                                                                  # (whatever was drawn before this frame)
        S.moss.default_value = 0.0
    ribs(S, t, w)
    if S.mask_at is None or t <= B['stop'] or w < W['stop']:
        hd_ = S.kf.at('Head') + V(0, 0, .13)
        S.mask_at = hd_ + (S.fi.held('R', .0165)[0] - hd_).normalized() * .24
    whip(S, t, w)
    kc = take(t, B['reach'] - .55, B['see'] + .15, .45)                                 # and her fingers on the frozen spine
    if kc > 0:
        kb_ = VV.body(S.keeper)
        q = min(S.path, key=lambda p: abs((p - kb_['sR']).dot(kb_['F']) - .40))
        d = (q - kb_['sR']).normalized()
        S.kf.arms({'R': (kc, 'point', q - d * .15 + V(0, 0, .09), kb_['sR'] + kb_['R'] * .5 - kb_['U'] * .7 - kb_['F'] * .2, (d - V(0, 0, .25)).normalized())})
    shield(S, w)
    S.spark.set(w)
    S.grit.set(w)
    for o, s, dl in S.flowers:
        k = ez(w, W['touch'] + 1.6 + dl, W['touch'] + 2.6 + dl) if w < 100 else 1
        o.scale = (max(s * k, 1e-3),) * 3
        o.hide_render = k < .02
    crk = seg(t, B['crack'], B['crack'] + .7)
    hm = S.keeper['arm'].matrix_world @ S.kf.pb[fighter.P + 'Head'].matrix @ S.keeper['arm'].data.bones[fighter.P + 'Head'].matrix_local.inverted()
    for o, a in S.crack:
        o.matrix_world = hm
        o.hide_render = crk <= a
    bpy.context.view_layer.update()
    duel_cam.camera(S, t, w)
    bpy.context.view_layer.update()
    cam = S.cam.location.copy()
    # signs about her palm
    k = ez(w, W['palm'] + .7, W['palm'] + 1.8) * (1 - ez(w, WS[6] - .30, WS[6] + .05)) if w < 100 else 0
    pc, n, *_ = S.kat['hands'].palm('Right')
    S.wreck.ground(w - CR, cam)
    S.gl.set(pc + V(0, 0, .135), (-.10, .28, 1), w, cam, k)
    # rings of time
    kb = VV.body(S.keeper)
    hand = S.keeper['hands'].palm('Right')[0]
    fw = kb['F']
    turn = U(t) * .25 + (0 if t < B['rewound'] else 0)
    r, _ = keeper_hands(t)
    pk = max(take(t, B['freeze'] - .12, B['thaw'] + .05, .2) * (1 if t < B['freeze'] + 1.1 else 0), take(t, B['rewind'] - .1, B['rewound'] + .1, .15), take(t, B['stop'] - .05, B['stop'] + 1.2, .15), take(t, B['touch'] - .1, B['touch'] + 1.6, .3), take(t, B['catch'] - .04, B['dust'] + .3, .12))
    S.clock['palm'].set(hand + fw * .10, fw if t < B['touch'] - 1 or t > B['heap'] else V(-.45, -1, .35), .30, turn * (1 if not B['rewind'] < t < B['rewound'] else 6), pk)
    fk = max(take(t, B['freeze'], B['thaw'], .3) * .8, take(t, B['slow'], B['slowend'], .4) * .8, take(t, B['rewind'], B['rewound'], .3), take(t, B['stop'], B['start'], .35) * .9)
    fx = S.keeper['arm'].location if t < B['stop'] else V(*keeper_at(B['stop']))
    S.clock['floor'].set((fx.x, fx.y, TZ + .035), (0, 0, 1), 1.0 + .25 * ez(t, B['stop'], B['stop'] + 1), turn * (1 if not B['rewind'] < t < B['rewound'] else 6), fk)
    q = seg(t, B['wave'], B['hit'] + .25)                                               # it comes at her on edge, growing
    a, b = keeper_at(B['wave']), V(*FIGHT(HIT)[:2], 0)
    S.clock['wave'].set(a.lerp(b, .12 + .92 * q) + V(0, 0, TZ + 1.12), b - a, .25 + .75 * q, t * 1.4, take(t, B['wave'], B['hit'] + .22, .08))
    S.tl.location = hand + fw * .25
    S.tl.data.energy = 14 * max(pk, take(t, B['wave'] - .1, B['hit'], .1))
    contact(S)
    # the world
    low = .55
    VG.set_glow(S.vg)
    VG.animate(S.vg, U(t), low=low)
    S.leaves.set(U(t), cam, lambda x, y: S.surf.point(x, y))
    bt = bend_amount(t)
    S.vg['sun'].data.energy = S.sun0 * (.95 - .45 * bt)
    S.vg['far'].default_value = S.far0 * (.72 - .2 * bt)
    S.vg['world'].default_value = S.world0 * (.85 - .1 * bt)
    duel_cam.light(S, t, w, cam, bt)
    bpy.context.view_layer.update()


def main():
    import time
    S = build()
    sc = bpy.context.scene
    if C.opt('--half'):
        sc.render.resolution_percentage = 50
    sc.eevee.taa_render_samples = int(C.val('--samples') or 32)
    for o in sc.objects:
        if o.type == 'MESH':
            o.hide_viewport = True
    for q in (B['rib1'] - .02, B['rib2'] - .02, B['rib3'] - .02, B['dust'] - .01, B['stop']):    # where the ribs left her hand, the staff fell to dust and the whip froze: known before the first frame, wherever a render begins
        apply(S, q)
    if C.opt('--test'):                                                                 # every fourth of a second, no pictures: does anything fall over?
        t0 = time.time()
        for i in range(int(LENGTH * 2)):
            apply(S, i / 2)
        print('TEST', int(LENGTH * 2), 'moments', round(time.time() - t0, 1), 's', flush=True)

    last = [-9.0]

    def shot(t, path):
        for q in (() if 0 <= t - last[0] < .2 else (max(0, t - .08), max(0, t - .04))):  # after a jump: what looks at something looks at where it is now
            apply(S, q)
        last[0] = t
        apply(S, t)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
    if C.val('--stills'):
        out = os.path.join(HERE, C.val('--out') or 'stills_dl')
        os.makedirs(out, exist_ok=True)
        for s in C.val('--stills').split(','):
            t0 = time.time()
            shot(float(s), os.path.join(out, f't{float(s):06.2f}.png'))
            print(f'STILL {s} {time.time() - t0:.1f}s', flush=True)
    if C.val('--frames'):
        out = os.path.join(HERE, C.val('--out') or 'frames_dl')
        os.makedirs(out, exist_ok=True)
        for a, b in (tuple(int(x) for x in r.split('-')) for r in C.val('--frames').split(',')):
            for fr in range(a, b + 1, int(C.val('--step') or 1)):
                p = os.path.join(out, f'f{fr:04d}.png')
                if os.path.exists(p) and not C.opt('--redo'):
                    continue
                shot(fr / FPS, p)


if __name__ == '__main__':
    main()
