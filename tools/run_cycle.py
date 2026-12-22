"""Builds the radiographer's 8-frame run from her concept-sheet sprite.

  python tools/run_cycle.py [--sheet out.png]

Her head, torso and backpack are the original pixels (assets/sprites/hero_run.png);
the arms and legs are redrawn as jointed limbs in the same palette, and the ponytail
swings a beat behind the body. Writes assets/sprites/hero_run0..7.png, all the same
size, with the feet's floor on the bottom row and the hips on the centre line.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SPR = Path(__file__).resolve().parent.parent / "assets" / "sprites"
CW, CH = 85, 90                      # canvas
OX, FLOOR = 6, 88                    # where the source sprite's x=0 goes; the floor row
HIP0 = (35.5, 50.0)                  # hips and shoulders, in the source sprite's pixels
SHO_N, SHO_F = (35.5, 33.5), (47.5, 36.0)
INK = (22, 22, 40)
BLUE = [(92, 166, 222), (48, 122, 184), (32, 88, 146), (24, 58, 104)]
FAR = [(44, 104, 160), (34, 84, 138), (26, 62, 110), (20, 44, 84)]
SKIN = [(255, 200, 150), (252, 166, 108), (228, 120, 70), (176, 78, 44)]
SKINF = [(244, 150, 96), (232, 126, 74), (200, 94, 54), (150, 64, 38)]
SHOE = [(236, 176, 112), (178, 106, 58), (138, 74, 38), (98, 50, 28)]
SHOEF = [(200, 140, 86), (146, 84, 46), (112, 60, 32), (80, 42, 24)]
SOLE, SOLEF = (252, 220, 170), (214, 172, 122)

# one leg through the stride, degrees: thigh (forward +), knee bend, foot pitch (toe up +)
THIGH = [42, 28, -2, -36, -34, 6, 50, 60]
KNEE = [12, 44, 30, 14, 66, 106, 96, 44]
FOOT = [18, 0, 0, -48, -88, -70, -20, 16]
LIFT = [0, 0, 0, 3, 0, 0, 0, 3]      # px off the floor: the airborne beat after each push-off

yy, xx = np.mgrid[0:CH, 0:CW] + .5


def rot(v, deg):
    a = math.radians(deg)
    return v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)


def down(deg, n):
    """n px along a limb hanging down, swung forward (right) by deg."""
    return math.sin(math.radians(deg)) * n, math.cos(math.radians(deg)) * n


def add(a, b):
    return a[0] + b[0], a[1] + b[1]


class Limb:
    """Parts painted together with one ink line round the lot."""
    def __init__(self):
        self.rgb = np.zeros((CH, CW, 3), np.uint8)
        self.on = np.zeros((CH, CW), bool)

    def fill(self, mask, shade, tones):
        k = np.select([shade < -.45, shade < .3, shade < .72], [0, 1, 2], 3)
        self.rgb[mask] = np.array(tones, np.uint8)[k][mask]
        self.on |= mask

    def capsule(self, p, q, r0, r1, tones):
        dx, dy = q[0] - p[0], q[1] - p[1]
        n = math.hypot(dx, dy) or 1
        t = np.clip(((xx - p[0]) * dx + (yy - p[1]) * dy) / n ** 2, 0, 1)
        r = r0 + (r1 - r0) * t
        ex, ey = xx - p[0] - t * dx, yy - p[1] - t * dy
        self.fill(np.hypot(ex, ey) <= r, (ex * .6 + ey * .8) / r, tones)      # lit from the upper left

    def shoe(self, ankle, pitch, tones, sole):
        ux, uy = math.cos(math.radians(pitch)), -math.sin(math.radians(pitch))
        u = (xx - ankle[0]) * ux + (yy - ankle[1]) * uy
        v = -(xx - ankle[0]) * uy + (yy - ankle[1]) * ux
        top = np.where(u < 3, -2.8, -2.8 + (u - 3) * .55)
        m = (u >= -4.5) & (u <= 9.5) & (v >= top) & (v <= 4.2) & ~((u > 8.5) & (v > 3.4)) & ~((u < -3) & (v > 3.4))
        self.fill(m, (v - .5) / 4, tones)
        self.rgb[m & (v > 2.6)] = sole

    def onto(self, im):
        grow = self.on.copy()
        for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
            grow |= np.roll(self.on, d, ax)
        im[grow & ~self.on] = (*INK, 255)
        im[self.on, :3] = self.rgb[self.on]
        im[self.on, 3] = 255


def leg(im, hip, k, far):
    b, s, so = (FAR, SHOEF, SOLEF) if far else (BLUE, SHOE, SOLE)
    knee = add(hip, down(THIGH[k], 12.5))
    ank = add(knee, down(THIGH[k] - KNEE[k], 11.5))
    L = Limb()
    L.capsule(hip, knee, 6.2, 5.0, b)
    L.capsule(knee, add(knee, down(THIGH[k] - KNEE[k], 9.5)), 4.9, 4.3, b)
    L.shoe(ank, FOOT[k], s, so)
    L.onto(im)


def foot_low(k):
    """How far below the hips this leg's shoe reaches."""
    y = down(THIGH[k], 12.5)[1] + down(THIGH[k] - KNEE[k], 11.5)[1]
    p = math.radians(FOOT[k])
    return y + max(-math.sin(p) * u + math.cos(p) * 4.2 for u in (-4.5, 9.5))


def arm(im, sh, swing, far):
    sk = SKINF if far else SKIN
    el = add(sh, down(swing, 9.5))
    bend = 88 + 14 * swing / 50
    ha = add(el, down(swing + bend, 9.5))
    L = Limb()
    L.capsule(el, ha, 3.3, 2.7, sk)
    L.capsule(ha, add(ha, down(swing + bend, 1.6)), 3.9, 3.7, sk)
    L.capsule(sh, el, 3.9, 3.4, sk)
    L.capsule(sh, add(sh, down(swing, 4.5)), 5.2, 5.0, FAR if far else BLUE)
    if not far:                                             # the yellow badge on her sleeve
        c = add(sh, down(swing, 2.5))
        L.rgb[(np.abs(xx - c[0] + 1) <= 1.5) & (np.abs(yy - c[1]) <= 1.5)] = (240, 214, 110)
    L.onto(im)


def poly(pts):
    m = np.zeros((80, 73), bool)
    y, x = np.mgrid[0:80, 0:73] + .5
    j = len(pts) - 1
    for i, (px, py) in enumerate(pts):
        qx, qy = pts[j]
        if py != qy:
            m ^= ((py > y) != (qy > y)) & (x < (qx - px) * (y - py) / (qy - py) + px)
        j = i
    return m


def split():
    """The source sprite as (body without limbs, ponytail)."""
    a = np.array(Image.open(SPR / "hero_run.png").convert("RGBA"))
    a[a[..., 3] < 128] = 0
    lum = a[..., :3].max(2)
    # the sheet's dark filler between ponytail and pack was never part of her
    a[poly([(24, 20), (37, 18), (41, 11), (42, 20), (46, 29), (43, 29), (36, 23), (24, 22.5)]) & (lum < 48)] = 0
    y, x = np.mgrid[0:80, 0:73]
    a[(y >= 52) | ((y >= 47) & (x < 29)) | ((y >= 50) & (x > 45))] = 0                                      # legs
    a[((x >= 52) & (y >= 34)) | ((x >= 63) & (y >= 32))] = 0                                                                             # far arm
    # the near arm lay over the pack: pack leather goes back in its place
    r, g, b = (a[..., i].astype(int) for i in range(3))
    arm_ = (x < 31) & (y >= 28) & (y < 48) & (a[..., 3] > 0)
    pack = poly([(16, 31), (20, 27), (31, 26), (31, 47), (24, 47), (19, 44), (16, 39)])
    a[arm_ & ~pack] = 0
    f = pack & (y >= 28)
    a[f] = (112, 68, 38, 255)
    a[f & (x < 19)] = (146, 92, 50, 255)
    a[f & (y >= 42)] = (80, 46, 28, 255)
    a[f & (y == 36)] = (58, 34, 24, 255)
    a[f & (x >= 21) & (x <= 26) & (y >= 38) & (y <= 41)] = (150, 98, 54, 255)
    tail = a.copy()
    tm = (y < 21) & (x < 42) & ~poly([(41, 11), (45, 11), (45, 21), (38, 21)])
    tail[~tm] = 0
    a[tm] = 0
    return a, tail


def paste(im, src, ox, oy):
    ys, xs = np.nonzero(src[..., 3])
    Y, X = ys + oy, xs + ox
    k = (Y >= 0) & (Y < CH) & (X >= 0) & (X < CW)
    im[Y[k], X[k]] = src[ys[k], xs[k]]


def swing_tail(tail, deg):
    """Turn the ponytail about its band, nearest pixel."""
    y, x = np.mgrid[0:80, 0:73]
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    px, py = 42, 9
    sx = np.rint(px + (x - px) * c + (y - py) * s).astype(int)
    sy = np.rint(py - (x - px) * s + (y - py) * c).astype(int)
    ok = (sx >= 0) & (sx < 73) & (sy >= 0) & (sy < 80)
    o = np.zeros_like(tail)
    o[ok] = tail[sy[ok], sx[ok]]
    return o


def edge(im):
    """Close the ink line wherever a removed limb left bare colour."""
    on = im[..., 3] > 0
    ring = np.zeros_like(on)
    for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
        ring |= np.roll(on, d, ax)
    dark = im[..., :3].max(2) < 75
    near = np.zeros_like(on)
    for d, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1)):
        near |= np.roll(on & ~dark, d, ax)
    im[ring & ~on & near] = (*INK, 255)


def frame(i, body, tail):
    im = np.zeros((CH, CW, 4), np.uint8)
    j = (i + 4) % 8
    reach = max(foot_low(i), foot_low(j))
    dy = round(FLOOR - LIFT[i] - reach - HIP0[1])
    hip = (HIP0[0] + OX, HIP0[1] + dy)
    sw = 48 * math.cos(2 * math.pi * (i - 6.6) / 8)          # arms answer the opposite legs
    arm(im, (SHO_F[0] + OX, SHO_F[1] + dy), sw + 6, True)
    leg(im, (hip[0] + 1.5, hip[1]), j, True)
    top = np.zeros_like(im)
    paste(top, swing_tail(tail, 9 * math.sin(2 * math.pi * (i - .5) / 4)), OX, dy)
    paste(top, body, OX, dy)
    edge(top)
    m = top[..., 3] > 0
    im[m] = top[m]
    leg(im, (hip[0] - .5, hip[1]), i, False)
    # the shirt's hem and belt sit over the top of the leg
    y = np.arange(CH)[:, None] * np.ones((1, CW))
    h = m & (y < HIP0[1] + dy - 1)
    im[h] = top[h]
    arm(im, (SHO_N[0] + OX, SHO_N[1] + dy), -sw - 4, False)
    return im


def main():
    body, tail = split()
    ims = [Image.fromarray(frame(i, body, tail)) for i in range(8)]
    for i, im in enumerate(ims):
        im.save(SPR / f"hero_run{i}.png")
    if "--sheet" in sys.argv:
        o = Image.new("RGB", (CW * 4 * 4, CH * 4 * 2), (70, 104, 136))
        for i, im in enumerate(ims):
            b = im.resize((CW * 4, CH * 4), 0)
            o.paste(b, (i % 4 * CW * 4, i // 4 * CH * 4), b)
        o.save(sys.argv[sys.argv.index("--sheet") + 1])


if __name__ == "__main__":
    main()
