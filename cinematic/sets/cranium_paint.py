"""Paints the inside of the giant's skull for cranium.py (run once, outside Blender: needs cv2).

  python sets/cranium_paint.py   -> sets/cranium_tex/vault_col.jpg, vault_hgt.png, floor_col.jpg, floor_hgt.png

The vault is seen from above, squashed flat (the crown in the middle, the rim at the edge), front of the
head up: the sagittal suture down the middle, the coronal across the front, the lambdoid at the back,
the branching grooves the meningeal vessels leave, fractures, and damp streaks running down the walls.
"""
import os

import cv2
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cranium_tex')
N = 4096
rnd = np.random.default_rng(12)
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32) / N * 2 - 1
R, A = np.hypot(xx, yy), np.arctan2(yy, xx)


def noise(cell, octaves=5, gain=.55, sx=1.0):
    out, amp, tot = np.zeros((N, N), np.float32), 1.0, 0
    for o in range(octaves):
        c = max(2, cell / 2 ** o)
        g = rnd.random((int(N / c) + 3, int(N / (c * sx)) + 3)).astype(np.float32)
        out += amp * cv2.resize(g, (N, N), interpolation=cv2.INTER_CUBIC)
        tot += amp
        amp *= gain
    return out / tot


def px(p):
    return np.round((np.asarray(p, np.float32) + 1) / 2 * N).astype(np.int32)


def wiggle(a, b, amp, n, rough=1.0):
    """A line from a to b that folds back on itself, like a suture."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    k = np.linspace(0, 1, n)
    d = b - a
    s = np.array([-d[1], d[0]]) / np.hypot(*d)
    off = amp * (np.sin(np.arange(n) * 1.9) * .6 * (.5 + rnd.random(n)) + rough * (rnd.random(n) - .5) * 1.5)
    along = amp * .7 * np.cos(np.arange(n) * 1.9 + .6) / np.hypot(*d)
    return a + np.outer(k + along, d) + np.outer(off, s)


def crack(p, ang, ln, w, target, depth=2):
    """A fracture: a walk that wanders, forks and thins out."""
    q = [np.array(p, float)]
    for i in range(int(ln * 160)):
        ang += (rnd.random() - .5) * (1.5 if rnd.random() < .22 else .3)
        q.append(q[-1] + .006 * np.array([np.cos(ang), np.sin(ang)]))
        if depth and rnd.random() < .025:
            crack(q[-1], ang + rnd.choice([-1, 1]) * (.5 + rnd.random() * .6), ln * .45, max(1, w - 2), target, depth - 1)
    third = max(2, len(q) // 3)
    for k in range(3):
        lines(target, q[k * third:(k + 1) * third + 1], max(1, w - k))


def lines(target, pts, w, v=1.0):
    cv2.polylines(target, [px(pts).reshape(-1, 1, 2)], False, float(v), w, cv2.LINE_AA)


def lin(c):
    return np.array([int(c[i:i + 2], 16) for i in (5, 3, 1)], np.float32)


def mix(a, b, k):
    return a + (b - a) * k[..., None]


def vault():
    sut, ves, crk = (np.zeros((N, N), np.float32) for _ in range(3))
    for a, b, n in (((0, .56), (0, -.38), 150), ((0, -.38), (.86, -.52), 120), ((0, -.38), (-.86, -.52), 120),      # image up = front
                    ((0, .56), (.72, .72), 110), ((0, .56), (-.72, .72), 110)):
        lines(sut, wiggle(a, b, .011, n), 7)
    def branch(p, ang, ln, w, depth):
        pts = [np.array(p, float)]
        for _ in range(int(ln * 60)):
            ang += (rnd.random() - .5) * .34
            pts.append(pts[-1] + .0165 * np.array([np.cos(ang), np.sin(ang)]))
            if depth and rnd.random() < .07:
                branch(pts[-1], ang + rnd.choice([-1, 1]) * (.45 + rnd.random() * .5), ln * .55, max(3, int(w * .62)), depth - 1)
        lines(ves, pts, w)
    for sd in (-1, 1):
        for y0, a0 in ((-.1, .25), (.16, -.1), (.34, -.35)):
            branch((sd * .93, y0), np.pi * (sd > 0) + sd * a0, .95, 20, 3)
    for k in range(30):
        a, r = rnd.random() * 6.28, .15 + rnd.random() * .75
        p = np.array([np.cos(a), np.sin(a)]) * r
        crack(p, rnd.random() * 6.28, .25 + rnd.random() * .3, 3 if k % 3 else 6, crk)
    big, mid, fine = noise(700), noise(170), noise(18, 3)
    streak = cv2.resize(rnd.random((8, 900)).astype(np.float32), (N, 512), interpolation=cv2.INTER_CUBIC)       # by angle, running down
    streak = cv2.remap(streak, ((A / 6.2832 + .5) * (N - 1)).astype(np.float32), (np.clip(R, 0, 1) * 500).astype(np.float32), cv2.INTER_LINEAR)
    col = mix(np.broadcast_to(lin('#c9ae82'), (N, N, 3)), lin('#f2dfb6'), np.clip(big * 1.7 - .42, 0, 1))
    col = mix(col, lin('#fbf3de'), np.clip(mid * 2.2 - 1.0, 0, 1) * .6)
    col = mix(col, lin('#92774f'), np.clip(cv2.GaussianBlur(streak, (0, 0), 9) * 1.8 - 1.0, 0, 1) * np.clip(R * 1.5 - .45, 0, 1) * .32)
    col = mix(col, lin('#5f7a38'), np.clip(noise(300) * 3 - 1.75 + (R - .8) * 1.6, 0, 1) * .75)                 # moss low on the walls
    soft = lambda m, s: np.clip(cv2.GaussianBlur(m, (0, 0), s), 0, 1)
    col = mix(col, lin('#4a3626'), np.clip(sut * .9 + soft(sut, 9) * .7, 0, 1) * .85)
    col = mix(col, lin('#6b5238'), soft(ves, 5) * .6)
    col = mix(col, lin('#2f2219'), np.clip(crk * .9 + soft(crk, 5) * .4, 0, 1) * .85)
    col *= (.9 + fine * .2)[..., None]
    h = .5 + (big - .5) * .5 + (mid - .5) * .22 + (fine - .5) * .08 - soft(sut, 3) * .22 + soft(sut, 16) * .12 - soft(ves, 7) * .3 - soft(crk, 2) * .28
    return col, h


def floor():
    big, mid, fine = noise(620), noise(120), noise(14, 3)
    crk = np.zeros((N, N), np.float32)
    for k in range(60):
        p = (rnd.random(2) - .5) * 1.8
        crack(p, rnd.random() * 6.28, .15 + rnd.random() * .25, 3 if k % 4 else 5, crk, 1)
    pits = cv2.GaussianBlur((rnd.random((N, N)) > .9998).astype(np.float32), (0, 0), 3) * 40
    col = mix(np.broadcast_to(lin('#ad9266'), (N, N, 3)), lin('#ead5a6'), np.clip(big * 1.8 - .45, 0, 1))
    col = mix(col, lin('#75603f'), np.clip(noise(260) * 2.8 - 1.55, 0, 1) * .8)                                  # blown-in earth
    col = mix(col, lin('#55742f'), np.clip(noise(330) * 3.4 - 2.0 + (R - .55) * .9, 0, 1) * .85)
    col = mix(col, lin('#2d2018'), np.clip(crk + np.clip(pits, 0, 1) * .6, 0, 1) * .8)
    col *= (.88 + fine * .24)[..., None]
    h = .5 + (big - .5) * .4 + (mid - .5) * .3 + (fine - .5) * .12 - cv2.GaussianBlur(crk, (0, 0), 2.5) * .3 - np.clip(pits, 0, 1) * .2
    return col, h


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for name, fn in (('vault', vault), ('floor', floor)):
        c, h = fn()
        cv2.imwrite(os.path.join(OUT, name + '_col.jpg'), np.clip(c, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
        cv2.imwrite(os.path.join(OUT, name + '_hgt.png'), (np.clip(h, 0, 1) * 65535).astype(np.uint16))
        print(name, flush=True)
