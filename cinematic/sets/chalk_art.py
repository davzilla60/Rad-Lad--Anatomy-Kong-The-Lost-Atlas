"""Jasper's chalkboard for the World 2 opening film: what is written on it, and when each stroke goes down.

  python chalk_art.py      -> muscle_tex/board.npy, panel.npy (h, w, 5: r, g, b, chalk 0..1, time in film seconds) and *_preview.png

Words and times come from voice/muscle_schedule.json: each term is written as Jasper says it. The drawings are simple
line figures: gluteus maximus / minimus, the front of a right thigh (rectus femoris straight down the middle, vastus
lateralis on the outer side, vastus medialis on the inner, low), biceps and triceps, flexor and extensor of the
elbow, and sternocleidomastoid from sternum and clavicle up to the mastoid.
"""
import json
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'muscle_tex')
SCH = json.load(open(os.path.join(HERE, '..', 'voice', 'muscle_schedule.json'), encoding='utf-8'))
W, B = SCH['words'], SCH['beats']
FONT = 'C:/Windows/Fonts/segoeprb.ttf'
IVORY, GOLD, TEAL, CORAL = (244, 238, 220), (255, 214, 110), (130, 226, 214), (255, 150, 132)


class Board:
    def __init__(s, w, h, seed):
        s.w, s.h = w, h
        s.a, s.t = np.zeros((h, w), np.float32), np.full((h, w), 1e6, np.float32)
        s.c = np.zeros((h, w, 3), np.float32)
        s.rnd = np.random.default_rng(seed)

    def _lay(s, m, tm, col, x0=0, y0=0):
        h, w = m.shape
        sl = np.s_[y0:y0 + h, x0:x0 + w]
        new = m > s.a[sl]
        s.a[sl] = np.where(new, m, s.a[sl])
        s.t[sl] = np.where(new, tm, s.t[sl])
        s.c[sl] = np.where(new[..., None], np.array(col, np.float32), s.c[sl])

    def text(s, x, y, txt, size, t, dur, col=IVORY, rot=0, anchor='lm'):
        """Written left to right over dur seconds from t."""
        f = ImageFont.truetype(FONT, size)
        L = f.getlength(txt)
        im = Image.new('L', (int(L) + 60, size * 2), 0)
        ImageDraw.Draw(im).text((30, size), txt, font=f, fill=255, anchor='lm')
        tm = Image.fromarray(np.tile(np.linspace(0, 1, im.width, dtype=np.float32), (im.height, 1)))
        if rot:
            im, tm = im.rotate(rot, Image.BICUBIC, True), tm.rotate(rot, Image.BICUBIC, True)
        m, q = np.asarray(im, np.float32) / 255, np.asarray(tm)
        px = int(x - (30 if anchor[0] == 'l' else im.width / 2 if anchor[0] == 'm' else im.width - 30))
        py = int(y - im.height / 2)
        a0, b0 = max(0, -px), max(0, -py)
        a1, b1 = min(im.width, s.w - px), min(im.height, s.h - py)
        s._lay(m[b0:b1, a0:a1], t + dur * q[b0:b1, a0:a1], col, px + a0, py + b0)
        return L

    def line(s, pts, t, dur, col=IVORY, wd=5, closed=False, n=160):
        """A smooth stroke through pts (Catmull-Rom), drawn along its length."""
        P = np.array(pts, float)
        P = np.vstack([P[-1], P, P[0], P[1]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        seg = []
        for i in range(1, len(P) - 2):
            u = np.linspace(0, 1, 24, endpoint=False)[:, None]
            a, b, c, d = P[i - 1:i + 3]
            seg.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3))
        Q = np.vstack(seg + [P[-2][None]])
        x0, y0 = np.maximum(Q.min(0) - wd * 2, 0).astype(int)
        x1, y1 = np.minimum(Q.max(0) + wd * 2, (s.w - 1, s.h - 1)).astype(int)
        m, tm = np.zeros((y1 - y0, x1 - x0), np.float32), np.zeros((y1 - y0, x1 - x0), np.float32)
        cum = np.r_[0, np.cumsum(np.hypot(*np.diff(Q, axis=0).T))]
        step = max(1.0, wd * .3)
        yy, xx = np.mgrid[-wd - 1:wd + 2, -wd - 1:wd + 2]
        for d in np.arange(0, cum[-1], step):
            cx, cy = np.interp(d, cum, Q[:, 0]) - x0, np.interp(d, cum, Q[:, 1]) - y0
            ix, iy = int(cx), int(cy)
            dab = np.clip(wd * .5 + .7 - np.hypot(xx - (cx - ix), yy - (cy - iy)), 0, 1)
            xa, ya = ix - wd - 1, iy - wd - 1
            if xa < 0 or ya < 0 or xa + dab.shape[1] > m.shape[1] or ya + dab.shape[0] > m.shape[0]:
                continue
            sl = np.s_[ya:ya + dab.shape[0], xa:xa + dab.shape[1]]
            new = dab > m[sl]
            m[sl] = np.where(new, dab, m[sl])
            tm[sl] = np.where(new, t + dur * d / cum[-1], tm[sl])
        s._lay(m, tm, col, x0, y0)

    def arrow(s, a, b, t, dur=.3, col=GOLD, wd=5, bow=0):
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.hypot(*(b - a))
        n = np.array([-d[1], d[0]])
        s.line([a, (a + b) / 2 + n * bow, b], t, dur, col, wd)
        for k in (1, -1):
            s.line([b, b - d * 17 + n * 11 * k], t + dur, .06, col, wd)

    def label(s, x, y, txt, t, tip=None, size=30, col=TEAL, anchor='lm'):
        s.text(x, y, txt, size, t, .3, col, 0, anchor)
        if tip:
            s.arrow((x, y) if anchor[0] != 'l' else (x - 8, y), tip, t + .2, .2, col, 4)

    def save(s, name):
        grain = ndimage.gaussian_filter(s.rnd.random((s.h, s.w)).astype(np.float32), .8)
        grain = (grain - grain.min()) / np.ptp(grain)
        a = s.a * np.clip(.35 + 1.15 * grain, 0, 1)
        # each spot's time spreads to its neighbours, so edges fade cleanly
        i = ndimage.distance_transform_edt(s.a < .02, return_distances=False, return_indices=True)
        t, c = s.t[tuple(i)], s.c[tuple(i)]
        far = ndimage.distance_transform_edt(s.a < .02) > 6
        a[far] = 0
        np.save(os.path.join(OUT, name + '.npy'), np.dstack([c / 255, a, np.where(t > 1e5, 1e4, t)]).astype(np.float32))
        bg = np.array([38, 50, 52], np.float32)
        Image.fromarray((bg * (1 - a[..., None]) + c * a[..., None]).astype(np.uint8)).save(os.path.join(OUT, name + '_preview.png'))


def fibres(b, top, bot, bulge, n, t, dur, col=CORAL, wd=4):
    """n fibres from one end line to the other, bulging outward: a muscle belly."""
    (a0, a1), (c0, c1) = np.array(top, float), np.array(bot, float)
    for i in range(n):
        k = i / (n - 1)
        p, q = a0 + (a1 - a0) * k, c0 + (c1 - c0) * k
        m = (p + q) / 2
        ax = (q - p) / np.hypot(*(q - p))
        out = np.array([-ax[1], ax[0]]) * -(k - .5) * 2 * bulge
        b.line([p, p + (m - p) * .5 + out * .8, m + out, q + (m - q) * .5 + out * .8, q], t + dur * k * .7, dur * .3, col, wd)


def board():
    b = Board(2400, 1560, 2)
    t0 = B['open']
    b.text(1200, 78, "WHAT'S IN A NAME?", 92, t0, 1.1, GOLD, 0, 'mm')
    b.line([(690, 142), (1000, 150), (1400, 144), (1720, 150)], t0 + 1.0, .3, GOLD, 6)
    # size, position: two columns of words, a drawing beside each pair
    q = W['maximus']
    b.text(70, 225, 'MAXIMUS', 74, q, .6)
    b.text(505, 228, '= greatest', 52, q + .75, .5, TEAL)
    b.text(70, 325, 'MINIMUS', 56, W['minimus'], .6)
    b.text(405, 328, '= smallest', 44, W['minimus'] + .8, .5, TEAL)
    # the buttock from behind: the big muscle, and the small one that lies deep to it, drawn beside
    x, y, t = 850, 190, q + .5
    b.line([(x, y + 40), (x - 8, y + 130), (x + 14, y + 235)], t, .25)                                # sacrum
    b.line([(x, y + 38), (x + 75, y - 2), (x + 150, y + 22), (x + 190, y + 90)], t + .2, .3)          # iliac crest, to the side
    fibres(b, ((x + 34, y + 30), (x + 18, y + 190)), ((x + 178, y + 175), (x + 150, y + 235)), 14, 8, t + .5, .9)
    b.line([(x + 185, y + 100), (x + 205, y + 170), (x + 182, y + 250)], t + 1.2, .2)
    x2, t = 1115, W['minimus'] + .4
    b.line([(x2 - 10, y + 95), (x2 + 35, y + 58), (x2 + 100, y + 66), (x2 + 128, y + 108)], t, .25)
    fibres(b, ((x2, y + 100), (x2 + 112, y + 98)), ((x2 + 92, y + 190), (x2 + 108, y + 188)), 8, 6, t + .25, .6)
    b.text(868, y + 262, 'g. maximus', 27, q + 1.5, .4)
    b.text(x2 + 78, y + 232, 'g. minimus', 27, t + .9, .4, IVORY, 0, 'mm')

    q = W['medialis']
    b.text(70, 470, 'MEDIALIS', 66, q, .6)
    b.text(462, 473, '= toward the middle', 38, q + .8, .6, TEAL)
    q2 = W['lateralis']
    b.text(70, 570, 'LATERALIS', 66, q2, .6)
    b.text(512, 573, '= toward the side', 38, q2 + .8, .6, TEAL)
    # the front of a right thigh: its outer side is on our left
    x, y, t = 1480, 215, q
    b.line([(x - 118, y), (x - 140, y + 130), (x - 122, y + 290), (x - 78, y + 420), (x - 84, y + 520)], t, .35)
    b.line([(x + 105, y + 20), (x + 112, y + 150), (x + 98, y + 300), (x + 74, y + 420), (x + 66, y + 520)], t + .2, .35)
    b.line([(x, y + 412), (x + 30, y + 440), (x, y + 474), (x - 30, y + 440)], t + .5, .2, closed=True)       # patella
    fibres(b, ((x + 46, y + 190), (x + 88, y + 235)), ((x + 26, y + 408), (x + 48, y + 416)), 16, 6, t + .7, .7, GOLD)                 # vastus medialis
    fibres(b, ((x - 96, y + 70), (x - 60, y + 60)), ((x - 66, y + 350), (x - 32, y + 392)), 20, 7, q2 + .2, .7, TEAL)                  # vastus lateralis
    b.text(x + 128, y + 322, 'vastus medialis', 30, t + 1.3, .5, GOLD)
    b.text(x - 158, y + 392, 'vastus lateralis', 30, q2 + .9, .5, TEAL, 0, 'rm')
    b.text(x, y + 548, 'right thigh, front', 26, q2 + 1.5, .5, IVORY, 0, 'mm')

    q = W['rectus']
    b.text(1690, 235, 'RECTUS', 62, q, .5)
    b.text(1985, 238, '= straight', 46, q + .55, .4, TEAL)
    fibres(b, ((x - 18, y + 18), (x + 14, y + 18)), ((x - 10, y + 398), (x + 10, y + 398)), 26, 7, q + .3, .8, CORAL)                     # rectus femoris
    b.arrow((1680, 262), (x + 40, y + 120), q + 1.0, .25, CORAL, 5, 14)
    q = W['longus']
    b.text(1690, 345, 'LONGUS', 58, q, .5)
    b.text(1960, 348, '= long', 46, q + .5, .3, TEAL)
    b.line([(1700, 408), (1900, 403), (2130, 410), (2320, 404)], q + .7, .5, CORAL, 7)
    q = W['brevis']
    b.text(1690, 470, 'BREVIS', 48, q, .45)
    b.text(1905, 472, '= short', 40, q + .5, .3, TEAL)
    b.line([(1700, 520), (1790, 516)], q + .7, .2, CORAL, 7)

    # biceps: an arm bent at the elbow, two heads into one belly
    q = W['biceps']
    b.text(70, 735, 'BICEPS', 58, q - .1, .4)
    b.text(330, 738, '2 heads', 40, q + .3, .3, TEAL)
    x, y, t = 120, 790, q + .15
    b.line([(x, y + 40), (x + 40, y + 10), (x + 90, y + 24)], t, .12)
    b.line([(x + 6, y + 40), (x + 14, y + 170), (x + 24, y + 260)], t + .05, .15)
    b.line([(x + 98, y + 24), (x + 88, y + 160), (x + 84, y + 232)], t + .1, .15)
    b.line([(x + 24, y + 260), (x + 70, y + 296), (x + 290, y + 262)], t + .2, .15)
    b.line([(x + 84, y + 232), (x + 180, y + 226), (x + 290, y + 214)], t + .25, .15)
    b.line([(x + 38, y + 30), (x + 40, y + 80), (x + 52, y + 110)], t + .3, .12, CORAL, 7)
    b.line([(x + 74, y + 34), (x + 72, y + 80), (x + 62, y + 110)], t + .35, .12, CORAL, 7)
    fibres(b, ((x + 48, y + 106), (x + 68, y + 106)), ((x + 66, y + 224), (x + 76, y + 224)), 26, 7, t + .4, .4)
    b.line([(x + 72, y + 224), (x + 104, y + 246)], t + .8, .08, IVORY, 7)
    b.label(x + 160, y + 52, '1', q + .7, (x + 80, y + 56), 34, GOLD)
    b.label(x - 58, y + 82, '2', q + .75, None, 34, GOLD)
    b.arrow((x - 30, y + 80), (x + 32, y + 66), q + .85, .1, GOLD, 4)
    # triceps: three heads
    q = W['triceps']
    b.text(520, 735, 'TRICEPS', 58, q - .1, .4)
    b.text(810, 738, '3 heads', 40, q + .25, .25, TEAL)
    x, y, t = 600, 790, q + .1
    for i, (dx, dy) in enumerate(((0, 0), (62, -8), (124, 14))):
        b.line([(x + dx, y + dy + 14), (x + 28 + dx * .55, y + 80), (x + 46 + dx * .28, y + 128)], t + .1 * i, .12, CORAL, 7)
        b.text(x + dx - 4, y + dy - 6 + 4, str(i + 1), 28, t + .3 + .08 * i, .08, GOLD, 0, 'mm')
    fibres(b, ((x + 40, y + 122), (x + 86, y + 122)), ((x + 58, y + 232), (x + 70, y + 232)), 30, 8, t + .35, .4)
    b.line([(x + 64, y + 232), (x + 64, y + 285)], t + .7, .08, IVORY, 8)
    # flexor and extensor: an elbow bending and straightening
    q = W['flexor']
    b.text(1010, 850, 'FLEXOR', 58, q, .4)
    b.text(1010, 905, '= bends', 40, q + .35, .3, TEAL)
    x, y, t = 1060, 1000, q + .1
    b.line([(x, y - 40), (x + 10, y + 60), (x + 30, y + 130)], t, .12, IVORY, 9)
    b.line([(x + 30, y + 130), (x + 90, y + 60), (x + 140, y - 6)], t + .1, .12, IVORY, 9)
    b.arrow((x + 175, y + 100), (x + 150, y + 6), t + .3, .2, GOLD, 6, 18)
    q = W['extensor']
    b.text(1330, 850, 'EXTENSOR', 58, q, .4)
    b.text(1330, 905, '= straightens', 40, q + .35, .3, TEAL)
    x = 1390
    b.line([(x, y - 40), (x + 14, y + 60), (x + 30, y + 130)], t + 1.05, .12, IVORY, 9)
    b.line([(x + 30, y + 130), (x + 110, y + 150), (x + 210, y + 160)], t + 1.15, .12, IVORY, 9)
    b.arrow((x + 150, y + 20), (x + 212, y + 128), t + 1.3, .2, GOLD, 6, -18)

    # the rest arrives as he runs away with himself: small, at angles, into every gap
    lot = [('MAJOR = larger', 72, 1160, 40, 0), ('MINOR = smaller', 72, 1216, 34, 0), ('ANTERIOR = front', 420, 1180, 38, 3), ('POSTERIOR = back', 440, 1240, 38, 3),
           ('OBLIQUUS = slanted', 850, 1190, 40, -3), ('DELTOIDEUS = triangle', 72, 1290, 40, 0), ('QUADRICEPS = 4 heads!', 560, 1310, 44, 2), ('ADDUCTOR = pulls in', 1080, 1262, 42, -4),
           ('BRACHII = arm', 72, 1370, 42, 0), ('FEMORIS = thigh', 430, 1385, 44, 0), ('Latin!', 905, 1400, 52, 14), ('Greek!', 1075, 1410, 52, -10),
           ('(see also: teres)', 72, 1455, 34, 0), ('serratus? soleus??', 430, 1470, 40, -2), ('gracilis = slender', 830, 1492, 36, 2), ('N.B. exceptions apply!', 1230, 1482, 38, 3),
           ('platysma', 960, 690, 34, -6), ('pronator', 1000, 760, 34, 5), ('vastus = huge', 2090, 520, 38, -5)]
    a, z = W['extensor'] + .4, B['panel'] + 1.6
    for i, (s, x, y, size, rot) in enumerate(lot):
        t = a + (z - a) * (i / len(lot)) ** .85
        b.text(x, y, s, size, t, .35, (IVORY, TEAL, GOLD)[i % 3], rot)
    x, y = 1290, 1330                                                                                          # delta
    b.line([(x, y), (x + 120, y - 4), (x + 60, y + 90), (x, y)], a + 1.6, .3, CORAL, 5)

    # sternocleidomastoid: head and neck turned to our right, crammed into the last corner
    q = W['sternocleidomastoid']
    b.text(1650, 640, 'STERNO', 56, q, .35, GOLD)
    b.text(1902, 640, 'CLEIDO', 56, q + .35, .3, CORAL)
    b.text(2130, 640, 'MASTOID', 53, q + .65, .3, TEAL)
    x, y, t = 1830, 770, q + .1
    b.line([(x - 30, y + 250), (x - 78, y + 160), (x - 70, y + 60), (x + 10, y - 10), (x + 120, y - 6), (x + 196, y + 60), (x + 206, y + 118), (x + 236, y + 166), (x + 208, y + 182),
            (x + 206, y + 226), (x + 178, y + 262), (x + 100, y + 268)], t, .8, IVORY, 6)                              # skull and face, in profile
    b.line([(x + 16, y + 128), (x + 34, y + 110), (x + 52, y + 130), (x + 40, y + 168), (x + 22, y + 164)], t + .7, .15, IVORY, 5)   # ear
    b.line([(x - 30, y + 250), (x - 34, y + 380), (x - 120, y + 470), (x - 200, y + 500)], t + .5, .3, IVORY, 6)               # back of the neck
    b.line([(x + 104, y + 270), (x + 100, y + 390), (x + 128, y + 480)], t + .6, .2, IVORY, 6)                                  # throat
    b.line([(x + 122, y + 486), (x + 20, y + 474), (x - 90, y + 488), (x - 170, y + 512)], t + .8, .2, CORAL, 9)               # clavicle
    b.line([(x + 122, y + 480), (x + 150, y + 500), (x + 146, y + 620)], t + .9, .15, GOLD, 9)                                  # sternum
    b.line([(x + 14, y + 180), (x + 30, y + 206), (x + 40, y + 180)], t + 1.0, .1, TEAL, 9)                                     # mastoid process
    fibres(b, ((x + 20, y + 200), (x + 36, y + 204)), ((x + 112, y + 480), (x + 128, y + 484)), 8, 5, t + 1.1, .4, IVORY)         # sternal head
    fibres(b, ((x + 14, y + 204), (x + 26, y + 206)), ((x + 14, y + 472), (x + 58, y + 474)), 8, 5, t + 1.3, .4, IVORY)           # clavicular head
    b.label(x + 230, y + 330, 'mastoid', q + 1.6, (x + 48, y + 196), 36, TEAL)
    b.label(x + 190, y + 560, 'sternum', q + 1.8, (x + 154, y + 545), 36, GOLD)
    b.label(x - 250, y + 590, 'clavicle', q + 2.0, None, 36, CORAL)
    b.arrow((x - 150, y + 570), (x - 110, y + 508), q + 2.2, .15, CORAL, 5)
    b.text(1690, 1455, 'attachments!!!', 58, W['attachments'], .5, GOLD, 5)
    b.arrow((1910, 1405), (1990, 1310), W['attachments'] + .5, .2, GOLD, 6)
    b.line([(1645, 672), (2000, 684), (2375, 674)], q + 1.0, .3, IVORY, 6)
    for i, (p, r) in enumerate((((1560, 620), (1650, 690)), ((1010, 1120), (850, 1185)), ((400, 1100), (470, 1150)), ((1580, 1120), (1690, 1230)), ((2290, 700), (2210, 1010)))):
        b.arrow(p, r, B['panel'] + .2 * i, .2, (GOLD, TEAL, CORAL)[i % 3], 6, 30)
    b.save('board')


def panel():
    b = Board(1100, 560, 5)
    q = B['panel'] + .75
    b.text(40, 62, 'FIBRE ORIENTATION', 60, W['fibre orientation'] - .2, .7, GOLD)
    b.text(60, 470, 'ORIGIN', 62, W['origin'] - .05, .4, TEAL)
    b.text(690, 470, 'INSERTION', 62, W['insertion'] - .1, .4, CORAL)
    fibres(b, ((90, 200), (90, 290)), ((330, 225), (330, 265)), -26, 8, q, .5)
    fibres(b, ((400, 170), (400, 330)), ((640, 170), (640, 330)), 1, 7, q + .4, .5)
    t = W['fibre orientation']
    for i in range(7):                                                                                         # a feather: pennate
        b.line([(740 + i * 42, 250), (780 + i * 42, 176)], t + .06 * i, .08, CORAL, 5)
        b.line([(740 + i * 42, 250), (780 + i * 42, 324)], t + .3 + .06 * i, .08, CORAL, 5)
    b.line([(710, 250), (1060, 250)], t - .1, .2, IVORY, 7)
    r = np.random.default_rng(3)
    for i in range(15):                                                                                        # arrows, arrows, arrows
        a = r.uniform((60, 110), (1040, 430))
        c = np.clip(a + r.uniform(-190, 190, 2), (40, 110), (1060, 440))
        if np.hypot(*(c - a)) > 70:
            b.arrow(a, c, q + .35 + i * .3, .2, (GOLD, TEAL, IVORY, CORAL)[i % 4], 5, r.uniform(-40, 40))
    b.text(480, 470, '???', 62, W['insertion'] + .4, .2, GOLD, 8)
    b.save('panel')


board()
panel()
