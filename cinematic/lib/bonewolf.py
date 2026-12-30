"""Poses for the bone wolf (bonekit.wolf()): plain numpy, so it can be looked at without Blender.

  python lib/bonewolf.py out.jpg       stand, stalk, snarl, a gallop in six pictures, a leap, a heap

pose(...) -> {piece: 4x4}, each taking the piece from its standing place to its new one, in the wolf's own ground frame (x forward, z up).
"""
import sys

import numpy as np

import bonekit as BK

A = BK.A
WOLF = BK.wolf()
N = 20
LEGS = {'fL': ('blade', 'arm', 'fore', 'paw', 1), 'fR': ('blade', 'arm', 'fore', 'paw', -1), 'hL': ('thigh', 'shin', 'hock', 'foot', 1), 'hR': ('thigh', 'shin', 'hock', 'foot', -1)}
piv = lambda n: WOLF[n]['pivot']
HOME = {'fL': A(.412, .120, 0), 'fR': A(.412, -.120, 0), 'hL': A(-.582, .125, 0), 'hR': A(-.582, -.125, 0)}          # where each paw stands


def rot(axis, deg):
    a = np.radians(deg)
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis)
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


Y, Z, X = (0, 1, 0), (0, 0, 1), (1, 0, 0)
nose_up = lambda d: rot(Y, -d)


def about(R, p, q=None):
    """Turn by R about p, then carry p to q."""
    M = np.eye(4)
    M[:3, :3] = R
    M[:3, 3] = (p if q is None else q) - R @ p
    return M


def swing(a, b):
    """The least turn that points a along b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), a @ b
    n = np.linalg.norm(v)
    return np.eye(3) if n < 1e-9 else rot(v, np.degrees(np.arctan2(n, c)))


at = lambda M, p: M[:3, :3] @ p + M[:3, 3]


def two_bone(root, end, l1, l2, bend):
    d = end - root
    L = np.linalg.norm(d)
    r = np.clip(L, abs(l1 - l2) * 1.05, (l1 + l2) * .995)
    d = d / max(L, 1e-9)
    b = bend - d * (bend @ d)
    b /= np.linalg.norm(b)
    c = (l1 * l1 + r * r - l2 * l2) / (2 * l1 * r)
    return root + d * l1 * c + b * l1 * np.sqrt(max(0, 1 - c * c)), root + d * r


_CLAW = {}
HOCK = [24, .25, .45, 23]


def claws(kind, toe):
    """How far a paw must rise when it is turned by toe degrees, so that its claws rest on the ground and do not go through it."""
    if not _CLAW:
        T = np.arange(-40, 111, 5.0)
        for k, n, h in (('f', 'pawL', 'fL'), ('h', 'footL', 'hL')):
            v = np.asarray(BK.shape(WOLF[n]['prims'], .008)[0]) - HOME[h]
            z = np.array([(v @ rot(Y, a).T)[:, 2].min() for a in T])
            _CLAW[k] = T, np.interp(0, T, z) - z
    return float(np.interp(toe, *_CLAW[kind]))


def easy(L, m, s=.014):
    """How much of L is beyond m, coming on gently"""
    return s * np.logaddexp(0, (L - m) / s)


def pose(lift=0.0, pitch=0.0, roll=0.0, back=0.0, side=0.0, neck=0.0, head=(0, 0, 0), jaw=0.0, tail=(0, 0), feet=None, paws=None, shift=0.0, ground=None, gz=None, yaw=0.0, sway=0.0, wave=(0.0, 0.0), wag=(0.0, 0.0), rise=None):
    """lift: body up or down (m). pitch: nose up. back: arch (+) or hollow (-). side: bends to its left. neck: raised (+). head: (nose up, to its left, tilt).
    jaw: open. tail: (raised, to its left). feet: {leg: (x, y, z)} from where the paw stands. paws: {leg: toes down}. All angles in degrees, all of them whole-body totals.
    yaw, sway: the hips turned and carried to its left. wave: (degrees, phase) a bend that runs forward along the back. wag: the same, out along the tail. rise: {foreleg: how far its shoulder blade is pushed up by the weight}"""
    feet, paws = {k: tuple(v) for k, v in (feet or {}).items()}, paws or {}
    if ground:                                            # ground(x, y): how high the stone is there, in the wolf's own frame
        g = {}
        for leg, h in HOME.items():
            f = feet.get(leg, (0, 0, 0))
            g[leg] = gz[leg] if gz else ground(h[0] + f[0], h[1] + f[1])
            feet[leg] = (f[0], f[1], f[2] + g[leg])
        fr, hd = (sum(ground(x + dx, 0.0) for dx in (-.36, -.24, -.12, 0, .12, .24, .36)) / 7 for x in (HOME['fL'][0], HOME['hL'][0]))      # the body rides over the stones, the paws find them
        lift, pitch = lift + hd, pitch + np.degrees(np.arctan2(fr - hd, .99))
    M = {}
    base = about(rot(Z, yaw) @ rot(X, roll) @ nose_up(pitch), piv('hips'), piv('hips') + A(shift, sway, lift))
    M['hips'] = base
    for i in range(N):
        n = f'back{i:02d}'
        par = M['hips'] if not i else M[f'back{i - 1:02d}']
        k = back / 13 * (1 if i < 7 else -1) if i < 13 else 0
        R = nose_up(k + (neck / 6 if i > 13 else 0)) @ rot(Z, side / N * (1 if i < 14 else 1.6) + (wave[0] * np.sin(wave[1] - i * .22) * .16 if wave[0] else 0))
        M[n] = par @ about(R, piv(n))
    for i in range(13):
        n = f'tail{i:02d}'
        M[n] = (M['hips'] if not i else M[f'tail{i - 1:02d}']) @ about(rot(Y, tail[0] / 13) @ rot(Z, -tail[1] / 13 - (wag[0] * np.sin(wag[1] - i * .30) * .16 if wag[0] else 0)), piv(n))
    for n, w in WOLF.items():
        if n.startswith('rib') or n == 'breast':
            M[n] = M[w['parent']]
    M['skull'] = M[f'back{N - 1:02d}'] @ about(nose_up(head[0]) @ rot(Z, head[1]) @ rot(X, head[2]), piv('skull'))
    M['jaw'] = M['skull'] @ about(rot(Y, jaw), piv('jaw'))
    for leg, (a, b, c, d, s) in LEGS.items():
        nm = 'L' if s > 0 else 'R'
        a, b, c, d = a + nm, b + nm, c + nm, d + nm
        f = A(*feet.get(leg, (0, 0, 0)))
        toe = paws.get(leg, 0.0)
        ground = HOME[leg] + f + A(0, 0, claws(leg[0], toe))            # the ball of the foot
        Rp = rot(Y, toe)
        if leg[0] == 'f':
            body = M['back12']
            M[a] = body @ about(rot(Y, 22 * np.tanh(-f[0] * 38 / 22)), piv(a), piv(a) + A(0, 0, (rise or {}).get(leg, 0.0)))          # the shoulder blade slides with the leg
            sh = at(M[a], piv(b))
            wr = ground + A(0, 0, .012) + Rp @ (piv(d) - HOME[leg] - A(0, 0, .012))
            l1, l2 = np.linalg.norm(piv(c) - piv(b)), np.linalg.norm(piv(d) - piv(c))
            dn = wr - sh
            dn = dn / np.linalg.norm(dn) * easy(np.linalg.norm(dn), .955 * (l1 + l2))      # a long reach pulls the shoulder after it: the elbow never locks
            sh = sh + dn
            M[a] = about(np.eye(3), A(0, 0, 0), dn) @ M[a]
            el, wr2 = two_bone(sh, wr, np.linalg.norm(piv(c) - piv(b)), np.linalg.norm(piv(d) - piv(c)), np.cross(body[:3, 1], wr - sh))              # the elbow always points back, or down when the leg reaches forward
            Rb = body[:3, :3]
            M[b] = about(swing(Rb @ (piv(c) - piv(b)), el - sh) @ Rb, piv(b), sh)
            M[c] = about(swing(Rb @ (piv(d) - piv(c)), wr2 - el) @ Rb, piv(c), el)
            M[d] = about(Rp, piv(d), wr2)
        else:
            body = M['hips']
            hp = at(body, piv(a))
            ball = ground + A(0, 0, .05)
            reach = np.linalg.norm(ball - hp)
            Rh = rot(Y, HOCK[0] * np.tanh((reach - .78) / HOCK[1]) + toe * HOCK[2] - f[0] * HOCK[3])      # the hock folds as the leg shortens, and pushes off behind
            hk = ball + Rh @ (piv(c) - piv(d))
            l1, l2 = np.linalg.norm(piv(b) - piv(a)), np.linalg.norm(piv(c) - piv(b))
            dn = hk - hp
            hp = hp + dn / np.linalg.norm(dn) * easy(np.linalg.norm(dn), .965 * (l1 + l2), .010)
            kn, hk2 = two_bone(hp, hk, np.linalg.norm(piv(b) - piv(a)), np.linalg.norm(piv(c) - piv(b)), np.cross(hk - hp, body[:3, 1]))
            Rb = body[:3, :3]
            M[a] = about(swing(Rb @ (piv(b) - piv(a)), kn - hp) @ Rb, piv(a), hp)
            M[b] = about(swing(Rb @ (piv(c) - piv(b)), hk2 - kn) @ Rb, piv(b), kn)
            M[c] = about(Rh, piv(c), hk2)
            M[d] = about(Rp, piv(d), at(M[c], piv(d)))
    return M


def gallop(u, amp=1.0, **kw):
    """One bound, u 0..1: hind feet land together, she flies stretched out, fore feet land, she flies gathered."""
    w = 2 * np.pi
    f, p = {}, {}
    for leg, ph, x0 in (('hL', .02, .10), ('hR', .10, .10), ('fL', .47, .06), ('fR', .56, .06)):
        v = (u - ph) % 1
        if v < .30:
            k = v / .30
            f[leg], p[leg] = (x0 + amp * (.34 - .72 * k), 0, 0), 38 * max(0, k - .6) / .4
        else:
            k = (v - .30) / .70
            e = k * k * (3 - 2 * k)
            f[leg], p[leg] = (x0 + amp * (-.38 + .72 * e), 0, amp * .30 * np.sin(np.pi * k) ** .9), 62 * np.sin(np.pi * min(1, k * 1.15)) ** 1.0 * (1 - k) + 12 * (1 - k)
    s = np.sin(w * (u - .10))
    return pose(lift=.02 + .055 * np.sin(w * 2 * (u - .02)), pitch=amp * 8 * np.sin(w * (u + .08)), back=-amp * 34 * np.sin(w * (u - .02)), neck=-16 - 10 * s, head=(12 - 6 * s, 0, 0), jaw=16 + 6 * s, tail=(55 + 18 * np.sin(w * (u - .3)), 8 * np.sin(w * u)), feet=f, paws=p, **kw)


STRIDE = 1.04                                             # metres from one print of a paw to its next, at size 1
DUTY = .58


def _loop(ks, u):
    """A smooth closed curve through (when 0..1, value) points."""
    n = len(ks)
    u %= 1
    i = max((j for j in range(n) if ks[j][0] <= u), default=n - 1)
    p = lambda j: (ks[j % n][0] + j // n, ks[j % n][1])
    (t0, a), (t1, b), (t2, c), (t3, d) = p(i - 1), p(i), p(i + 1), p(i + 2)
    k, h = ((u - t1) % 1) / (t2 - t1), t2 - t1
    m = lambda x, y, z, q0, q1, q2: 0.0 if (y - x) * (z - y) <= 0 else (z - x) / (q2 - q0) * h
    ma, mb = m(a, b, c, t0, t1, t2), m(b, c, d, t1, t2, t3)
    return (2 * k ** 3 - 3 * k ** 2 + 1) * b + (k ** 3 - 2 * k ** 2 + k) * ma + (3 * k ** 2 - 2 * k ** 3) * c + (k ** 3 - k ** 2) * mb


FORE_TOE = [(0, 0), (.34, 0), (.58, 26), (.74, 54), (.89, 8), (.96, -4)]
HIND_TOE = [(0, 0), (.29, 0), (.57, 30), (.72, 35), (.92, 0)]
FORE_UP = [(0, 0), (.58, 0), (.785, .085)]
HIND_UP = [(0, 0), (.58, 0), (.785, .065)]


HIND_X = -.03
PHASE = {'hL': 0, 'fL': .22, 'hR': .5, 'fR': .72}


def walk(u, amp=1.0, prints=None, **kw):
    """A prowling walk, one stride for u 0..1: hind, fore, other hind, other fore. Each paw rolls off its toes, folds, reaches and is set down; the
    blades rise under the weight, the hips swing, and the bend runs up the back to the head and out along the tail.
    prints: {leg: (x, y, how much of a step it is 0..1)} where each paw is, when it is known (planted in the world), from where it stands."""
    w = 2 * np.pi
    f, p, rise = dict(kw.pop('feet', {})), {}, {}
    T = STRIDE * DUTY * amp
    for leg, ph, x0 in (('hL', 0, HIND_X), ('fL', .22, .0), ('hR', .5, HIND_X), ('fR', .72, .0)):
        v, fore, sd = (u - ph) % 1, leg[0] == 'f', LEGS[leg][4]
        if v < DUTY:
            x = T * (.5 - v / DUTY)
        else:                                             # lifts off and lands already moving with the ground
            k, m = (v - DUTY) / (1 - DUTY), -T / DUTY * (1 - DUTY)
            x = (2 * k ** 3 - 3 * k ** 2 + 1) * -T / 2 + (k ** 3 - 2 * k ** 2 + k) * m + (3 * k ** 2 - 2 * k ** 3) * T / 2 + (k ** 3 - k ** 2) * m
        air = np.sin(np.pi * np.clip((v - DUTY) / (1 - DUTY), 0, 1)) ** 2
        f[leg] = (x0 + x, -sd * (.045 if fore else .03) + sd * .02 * air, amp * _loop(FORE_UP if fore else HIND_UP, v))      # one print nearly in front of the other
        p[leg] = amp * _loop(FORE_TOE if fore else HIND_TOE, v)
        if prints:
            x, y, q = prints[leg]
            f[leg], p[leg] = (x, y, f[leg][2] * q), p[leg] * q
        if fore:
            rise[leg] = .026 * amp * np.cos(w * (v - .32))
    a = dict(lift=-.055 + .010 * np.cos(2 * w * (u - .06)), pitch=-1.2 + 1.1 * np.cos(2 * w * (u - .30)), roll=3.6 * np.sin(w * (u - .02)), yaw=3.2 * np.sin(w * (u + .10)), sway=.018 * np.sin(w * (u - .02)), wave=(2.8 * amp, w * (u + .42)), back=4 + 3 * np.cos(2 * w * u),
             neck=-26, head=(20, 0, 0), tail=(12, 0), wag=(9, w * (u - .10)), rise=rise)
    a.update(kw)
    nod = 3.4 * np.cos(2 * w * (u - .30))
    a['neck'], a['head'] = a['neck'] + nod, (a['head'][0] - nod * .7, a['head'][1] - 2.5 * np.sin(w * (u + .10)), a['head'][2] - 2.0 * np.sin(w * u))
    return pose(feet=f, paws=p, **a)


STALK = dict(lift=-.10, neck=-46, head=(34, 0, 0), jaw=5, tail=(8, 0), back=8, feet={'fL': (.10, 0, 0), 'fR': (-.10, .0, 0), 'hL': (-.10, 0, 0), 'hR': (.12, 0, 0)}, paws={'fR': 8})
SNARL = dict(lift=-.05, pitch=-4, neck=-34, head=(26, 0, 8), jaw=27, tail=(42, 0), back=20, feet={'fL': (.08, .03, 0), 'fR': (.04, -.03, 0), 'hL': (-.02, 0, 0), 'hR': (.05, 0, 0)})
LEAP = dict(lift=.52, pitch=16, neck=-14, head=(4, 0, 0), jaw=34, tail=(70, 0), back=-26, feet={'fL': (.42, .02, .74), 'fR': (.34, -.03, .66), 'hL': (-.40, 0, .32), 'hR': (-.30, 0, .26)}, paws={'fL': -10, 'fR': 10, 'hL': 70, 'hR': 64})


def heap(seed=3, spread=.55):
    """Every piece where it comes to rest when the magic goes: {piece: 4x4}."""
    r = np.random.default_rng(seed)
    M = {}
    for n in WOLF:
        c = piv(n)
        big = 1.0 if n[:4] in ('skul', 'hips', 'thig', 'arm') else .6
        a = r.uniform(0, 2 * np.pi)
        d = spread * np.sqrt(r.uniform(0, 1)) * (1.15 if n.startswith('tail') else 1)
        z = .02 + .22 * max(0, 1 - d / spread) * r.uniform(.3, 1) * big
        if n == 'skull':
            a, d, z = 0, .30, .16
        M[n] = about(rot(r.normal(size=3), r.uniform(20, 160)) if n not in ('skull', 'jaw') else rot(Z, 24) @ rot(Y, 14), c, A(c[0] * .22 + d * np.cos(a), d * np.sin(a) * .8, z))
    return M


if __name__ == '__main__':
    from PIL import Image, ImageDraw
    mesh = {n: BK.shape(w['prims'], .011 if n != 'skull' and n != 'jaw' else .008) for n, w in WOLF.items()}
    V = lambda M: [(m[0] @ M[n][:3, :3].T + M[n][:3, 3], m[1], (226, 208, 172)) for n, m in mesh.items()]
    todo = [('stand', pose(), -90), ('stalk', pose(**STALK), -90), ('snarl', pose(**SNARL), -40), ('leap', pose(**LEAP), -90)] + [(f'gallop {i / 6:.2f}', gallop(i / 6), -90) for i in range(6)] + [(f'walk {i / 8:.2f}', walk(i / 8, neck=-34, head=(26, 0, 0)), -90 if i < 6 else -20) for i in range(8)]
    im = Image.new('RGB', (4 * 560, 5 * 400))
    for i, (nm, M, yaw) in enumerate(todo):
        a = BK.draw(V(M), 560, 400, np.radians(yaw), .10, 235, A(.08, 0, .62))
        q = Image.fromarray(a)
        d = ImageDraw.Draw(q)
        d.line([(0, 200 + int(235 * .62)), (560, 200 + int(235 * .62))], fill=(80, 90, 84))
        d.text((8, 6), nm, fill='white')
        im.paste(q, (i % 4 * 560, i // 4 * 400))
    im.save(sys.argv[1], quality=88)
