"""The land under Anatomia's night sky, for sky_paint.paint().

The mountains are a real terrain seen in perspective (a column renderer over a
ridged heightfield), lit by the moon from the back right, snow on the heights,
haze with distance, and a lake in the left foreground that mirrors them.
Over that: three ranks of moonlit conifers, the cave cliff, a waterfall in the
gorge under the moon, the castle on its crag, and the domed Temple of Anatomia
with light rising from its oculus.

Screen places the film relies on (pages fly to them) are unchanged:
forest (900, 780), caves (1364, 748), castle (1690, 480), temple oculus (960, 912).
"""
import numpy as np
import cv2

W, H = 1920, 1080
MOON = (1510, 185)


def _rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def _mix(a, b, k):
    return a + (b - a) * k


def _smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _noise(h, w, rnd, cell, octaves=5, gain=.5):
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for _ in range(octaves):
        g = rnd.random((h // cell + 3, w // cell + 3)).astype(np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp
        amp *= gain
        cell = max(2, cell // 2)
    out /= tot
    return (out - out.min()) / (out.max() - out.min())


def _ridged(n, rnd, cell, octaves=8, gain=.52):
    out = np.zeros((n, n), np.float32)
    amp, tot, weight = 1.0, 0.0, np.ones((n, n), np.float32)
    for _ in range(octaves):
        g = rnd.random((n // cell + 3, n // cell + 3)).astype(np.float32)
        v = cv2.resize(g, (n, n), interpolation=cv2.INTER_CUBIC)
        r = (1 - np.abs(v * 2 - 1)) ** 2
        out += amp * r * weight
        weight = np.clip(r * 1.6, 0, 1)
        tot += amp
        amp *= gain
        cell = max(2, cell // 2)
    return out / tot


def _lay(a, m, col, box=None):
    if box is None:
        a[...] = a * (1 - m[..., None]) + col * m[..., None]
    else:
        y0, y1, x0, x1 = box
        s = a[y0:y1, x0:x1]
        s[...] = s * (1 - m[..., None]) + col * m[..., None]


def _poly(a, pts, col, alpha=1.0):
    """An antialiased filled polygon, laid in its own bounding box."""
    pts = np.asarray(pts, np.float32)
    x0, y0 = np.floor(pts.min(0)).astype(int) - 2
    x1, y1 = np.ceil(pts.max(0)).astype(int) + 3
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W), min(y1, H)
    if x1 <= x0 or y1 <= y0:
        return
    m = np.zeros((y1 - y0, x1 - x0), np.uint8)
    p = np.round((pts - (x0, y0)) * 16).astype(np.int32)
    cv2.fillPoly(m, [p], 255, lineType=cv2.LINE_AA, shift=4)
    _lay(a, m.astype(np.float32) / 255 * alpha, np.asarray(col, np.float32), (y0, y1, x0, x1))


def _glow(a, cx, cy, sx, sy, col, k, yy=None, xx=None):
    r = int(max(sx, sy) * 4)
    y0, y1, x0, x1 = max(int(cy) - r, 0), min(int(cy) + r, H), max(int(cx) - r, 0), min(int(cx) + r, W)
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    g = np.exp(-(((gx - cx) / sx) ** 2 + ((gy - cy) / sy) ** 2)) * k
    a[y0:y1, x0:x1] += g[..., None] * col


def _emboss(h, light=(1, -1)):
    gy, gx = np.gradient(h)
    return gx * light[0] + gy * light[1]


# ------------------------------------------------------------------ the terrain
MAP = 2048
CAMX, CAMH = 1024.0, 55.0
FOCAL, HORIZON = 1371.0, 760.0
WATER = 8.0


def terrain(rnd):
    yy, xx = np.mgrid[0:MAP, 0:MAP].astype(np.float32)
    far = _smooth(yy, 240, 1250)
    peaks = cv2.GaussianBlur(_ridged(MAP, rnd, 460, octaves=7, gain=.5), (0, 0), 1.6) ** 1.25
    mass = _noise(MAP, MAP, rnd, 700, 3)
    hills = _noise(MAP, MAP, rnd, 180, 5)
    hgt = 11 + 26 * hills + far * (140 * mass + 400 * peaks * (.45 + .8 * mass))
    hgt += far * 38 * _ridged(MAP, rnd, 70, octaves=4)                      # crags on the slopes
    # the lake, down to the left
    sh = _noise(MAP, MAP, rnd, 60, 4)
    d = np.hypot((xx - (CAMX - 175)) / 240, (yy - 330) / 125) + (sh - .5) * .12
    lake = _smooth(1.05 - d, 0, .12)
    hgt = _mix(hgt, np.minimum(hgt, WATER - 3), lake)
    hgt = cv2.GaussianBlur(hgt, (0, 0), .8)
    gy, gx = np.gradient(hgt)
    n = np.dstack([-gx, -gy, np.ones_like(hgt)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([.55, .7, .45], np.float32)
    L /= np.linalg.norm(L)
    F = np.array([-.35, -.75, .55], np.float32)
    F /= np.linalg.norm(F)
    diff = np.clip(n @ L, 0, 1)
    fill = np.clip(n @ F, 0, 1)
    slope = np.hypot(gx, gy)
    var = _noise(MAP, MAP, rnd, 90, 5)
    rock = _mix(_rgb('#2c2546'), _rgb('#5a4a7e'), var[..., None])
    rock *= (1 + .09 * np.sin(hgt * .11 + var * 7))[..., None]              # strata
    ground = _mix(_rgb('#121c30'), _rgb('#1e2c44'), var[..., None])
    low = _smooth(hgt, 30, 110)[..., None]
    base = _mix(ground, rock, low)
    col = base * (.32 + 1.15 * diff + .22 * fill)[..., None] + _rgb('#a8b4ff') * (diff * .06)[..., None]
    snow_line = 175 + 70 * var - 20 * far
    snow = (_smooth(hgt - snow_line, 0, 35) * (1 - _smooth(slope, 1.6, 3.0)))[..., None]
    snow_c = _rgb('#dde2fa') * (.28 + 1.0 * diff + .18 * fill)[..., None]
    col = _mix(col, snow_c, snow * .95)
    return hgt.astype(np.float32), col.astype(np.float32)


def render_terrain(a, rnd):
    hgt, col = terrain(rnd)
    fog_c = _rgb('#5c4a84')
    ybuf = np.full(W, H, np.int32)
    water = np.zeros((H, W), bool)
    cols = np.arange(W, dtype=np.float32)
    rows = np.arange(H)[:, None]
    z, dz = 1.0, .25
    while z < 1950:
        wy = z
        if wy >= MAP - 2:
            break
        mx = (CAMX + (cols - W / 2) / FOCAL * z).reshape(1, -1).astype(np.float32)
        my = np.full_like(mx, wy)
        h = cv2.remap(hgt, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[0]
        c = cv2.remap(col, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)[0]
        fog = (1 - np.exp(-z / 1150)) ** 1.15 * .9
        c = _mix(c, fog_c, fog)
        sy = np.ceil(HORIZON + (CAMH - h) / z * FOCAL).astype(np.int32).clip(0, H)
        draw = sy < ybuf
        if draw.any():
            r0, r1 = int(sy[draw].min()), int(ybuf[draw].max())
            band = (rows[r0:r1] >= sy[None, :]) & (rows[r0:r1] < ybuf[None, :])
            seg = a[r0:r1]
            seg[band] = np.broadcast_to(c[None, :, :], seg.shape)[band]
            wet = np.broadcast_to((h <= WATER - 1)[None, :], band.shape) & band
            water[r0:r1] |= wet
            ybuf = np.minimum(ybuf, sy)
        z += dz
        dz = max(.25, z * .0035)
    return water


def reflect(a, water, rnd):
    """The lake mirrors what stands above its far shore, rippled and darkened."""
    has = water.any(0)
    top = np.where(has, water.argmax(0), H).astype(np.float32)
    # the far shore as one smooth line: the mirror axis must not jump column to column
    xs = np.arange(W)
    if has.any():
        top = np.interp(xs, xs[has], cv2.GaussianBlur(top[has][None], (0, 0), 25)[0])
    top = top.astype(np.int32)
    rr, cc = np.nonzero(water)
    rip = (2.2 * np.sin(rr * .9 + cc * .05) + 1.4 * np.sin(rr * .37 - cc * .11)).astype(np.int32)
    src = np.clip(2 * top[cc] - rr - 1 + rip, 0, H - 1)
    refl = a[src, cc].copy()
    depth = np.clip((rr - top[cc]) / 120, 0, 1)[:, None]
    tint = _rgb('#141a36')
    a[rr, cc] = _mix(refl * .62, tint, .25 + .35 * depth)
    streak = _noise(H, W, rnd, 24, 3)
    sheen = ((streak[rr, cc] > .62) * .07)[:, None] * _rgb('#c8c8ff')
    a[rr, cc] += sheen


# ------------------------------------------------------------------ the rest of the land
def conifers(a, rnd):
    ranks = [  # base y, x range, heights, dark, lit, count, haze
        (842, (548, 1250), (38, 78), '#163040', '#3a6a74', 300, .3),
        (866, (585, 1215), (52, 104), '#0f2430', '#2c5a5e', 250, .15),
        (896, (630, 1175), (66, 132), '#08161c', '#22483f', 190, 0.0)]
    haze_c = _rgb('#4a3e70')
    for base, (x0, x1), (h0, h1), dark, lit, count, haze in ranks:
        mid, half = (x0 + x1) / 2, (x1 - x0) / 2
        for k in range(count):
            tx = rnd.uniform(x0, x1)
            th = rnd.uniform(h0, h1) * (1 - .45 * abs(tx - mid) / half)
            tb = base + rnd.uniform(-4, 10)
            tw = th * rnd.uniform(.2, .27)
            shade = rnd.uniform(.85, 1.15)
            dk = _mix(_rgb(dark) * shade, haze_c, haze)
            lt = _mix(_rgb(lit) * shade, haze_c, haze)
            tiers = rnd.integers(3, 5)
            for q in range(tiers):                       # stacked boughs, widest at the bottom
                f0, f1 = q / tiers, (q + 1.25) / tiers
                yt, yb = tb - th * (1 - f0 * .82), tb - th * (1 - min(f1, 1.0) * .82) + th * .1
                w = tw * (.45 + .55 * min(f1, 1.0))
                jag = rnd.uniform(-.12, .12) * w
                _poly(a, [(tx, yt), (tx + w + jag, yb), (tx + w * .3, yb - th * .04), (tx - w * .3, yb - th * .03), (tx - w - jag, yb)], dk)
                _poly(a, [(tx, yt), (tx + w + jag, yb), (tx + w * .45, yb - th * .03)], lt, .85)   # moonlit edge
    # fireflies and a few cottage lights at the forest's edge and the lake shore
    for _ in range(26):
        x, y = rnd.uniform(560, 1240), rnd.uniform(860, 910)
        _glow(a, x, y, 2.2, 2.2, _rgb('#ffd68a'), rnd.uniform(.5, 1.1))
    for x, y in ((118, 930), (176, 925), (300, 918), (352, 922), (470, 905)):
        _glow(a, x, y, 3.0, 2.2, _rgb('#ffb060'), 1.2)
        _glow(a, x, y + 22, 2.0, 9.0, _rgb('#ff9a50'), .25)      # its reflection


def rock_face(rnd, gy, gx, top, light, tone='#3e3260'):
    """Faceted rock: broad planes catching the moon, cracks, bedding, a lit crest."""
    h, w = gy.shape
    big = _noise(h, w, rnd, 120, 3)
    facets = np.floor(big * 7) / 7 * 60 + _noise(h, w, rnd, 40, 4) * 14          # stepped planes
    facets = cv2.GaussianBlur(facets.astype(np.float32), (0, 0), 4.0)
    facets += np.sin(gy * .14 + big * 9) * 1.8                                       # bedding
    lit = np.clip(.5 + .55 * _emboss(facets, light), .1, 1.5)
    crack_n = cv2.resize(_noise(max(h // 5, 8), w, rnd, 14, 3), (w, h), interpolation=cv2.INTER_CUBIC)   # mostly vertical joints
    cracks = (1 - np.abs(crack_n * 2 - 1)) ** 30
    col = _rgb(tone)[None, None] * lit[..., None] * (1 - .55 * cracks)[..., None]
    col += _rgb('#b4b4ec') * (np.exp(-((gy - top) / 5) ** 2) * .3)[..., None]        # moonlit crest
    col += _rgb('#2a2050') * _noise(h, w, rnd, 8, 2)[..., None] * .15                 # grain
    return col


def cliff(a, rnd, xx, yy):
    cx0, cx1 = 1180, 1490
    xs = np.arange(W, dtype=np.float32)
    top = 690 + 36 * np.interp(xs * .02, np.arange(80), rnd.uniform(-1, 1, 80)) + (xs - cx0).clip(0) * -.09
    edge = cx0 + 30 * np.interp(np.arange(H) * .025, np.arange(40), rnd.uniform(-1, 1, 40))
    box = (600, H, cx0 - 60, cx1 + 10)
    y0, y1, x0, x1 = box
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    inside = (gx > edge[y0:y1, None]) & (gx < cx1) & (gy > top[x0:x1][None, :])
    m = cv2.GaussianBlur(inside.astype(np.float32), (0, 0), 1.1)
    col = rock_face(rnd, gy, gx, top[x0:x1][None, :], light=(.7, -.7))
    rim = np.exp(-((cx1 - gx) / 10) ** 2) * .35
    col += _rgb('#a8a8e0') * rim[..., None] * .4
    col = _mix(col, _rgb('#141024'), _smooth(gy, 820, 1080)[..., None] * .6)
    _lay(a, m, col, box)
    for ox, oy in ((1252, 800), (1364, 748), (1420, 852)):
        cy0, cy1, cx_0, cx_1 = oy - 60, oy + 50, ox - 70, ox + 70
        qy, qx = np.mgrid[cy0:cy1, cx_0:cx_1].astype(np.float32)
        d = np.hypot((qx - ox) / 34, (qy - oy) / 26)
        hole = _smooth(1.0 - d, -.03, .05)
        inner = _mix(_rgb('#7affd8'), _rgb('#061410'), np.clip(d, 0, 1)[..., None] ** .6)
        _lay(a, hole, inner, (cy0, cy1, cx_0, cx_1))
        for k in range(5):                                   # teeth of rock over the mouth
            tx = ox - 26 + k * 13 + rnd.uniform(-3, 3)
            _poly(a, [(tx - 5, oy - 22), (tx + 5, oy - 22), (tx + rnd.uniform(-1, 1), oy - 22 + rnd.uniform(7, 14))], _rgb('#221c38'))
        _glow(a, ox, oy + 4, 30, 20, _rgb('#60ffc8'), .9)
        _glow(a, ox, oy, 90, 70, _rgb('#40e0a8'), .2)


def waterfall(a, rnd):
    x0, x1, y0, y1 = 1478, 1530, 690, 905
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    body = _smooth(gx, x0 + 6, x0 + 14) * (1 - _smooth(gx, x1 - 14, x1 - 6))
    streak = _noise(y1 - y0, x1 - x0, rnd, 6, 3)
    streak = cv2.resize(cv2.resize(streak, (x1 - x0, 8)), (x1 - x0, y1 - y0))   # long vertical threads
    glint = np.exp(-((gx - MOON[0]) / 14) ** 2)
    col = _mix(_rgb('#2e3a66'), _rgb('#c8d6ff'), np.clip(streak * 1.1 + glint * .35 - .35, 0, 1)[..., None])
    _lay(a, body * .8 * _smooth(gy, y0, y0 + 12), col, (y0, y1, x0, x1))
    _glow(a, (x0 + x1) / 2, y1 - 6, 40, 14, _rgb('#b8c8ff'), .35)                # spray


def castle(a, rnd, xx, yy):
    box = (480, H, 1500, W)
    y0, y1, x0, x1 = box
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    ridge = 640 + np.abs(gx - 1712) * .62 + 30 * np.sin(gx * .05) + 12 * np.sin(gx * .13)
    crag = (gy > ridge) & (gx > 1522)
    m = cv2.GaussianBlur(crag.astype(np.float32), (0, 0), 1.1)
    col = rock_face(rnd, gy, gx, ridge, light=(-.7, -.7), tone='#30234a') * .85   # lit from the moon, up-left
    _lay(a, m, col, box)
    body, edge, roof, roof_lit = _rgb('#170d24'), _rgb('#4a3c6c'), _rgb('#1d1030'), _rgb('#5a4680')
    _poly(a, [(1580, 700), (1830, 700), (1830, 586), (1580, 586)], body)          # curtain wall
    for q in range(13):
        _poly(a, [(1580 + q * 19.5, 586), (1590 + q * 19.5, 586), (1590 + q * 19.5, 574), (1580 + q * 19.5, 574)], body)
    _poly(a, [(1580, 586), (1584, 586), (1584, 700), (1580, 700)], edge, .8)
    towers = ((1590, 40, 190), (1652, 52, 268), (1722, 44, 214), (1782, 38, 156))
    for tx, tw, th in towers:
        top_y = 668 - th
        _poly(a, [(tx, top_y), (tx + tw, top_y), (tx + tw, 700), (tx, 700)], body)
        _poly(a, [(tx, top_y), (tx + 4, top_y), (tx + 4, 700), (tx, 700)], edge, .85)        # moonlit side
        for q in range(4):                                                                    # corbelled parapet
            _poly(a, [(tx - 5 + q * (tw + 10) / 4, top_y), (tx - 5 + q * (tw + 10) / 4 + 6, top_y),
                      (tx - 5 + q * (tw + 10) / 4 + 6, top_y - 8), (tx - 5 + q * (tw + 10) / 4, top_y - 8)], body)
        apex = (tx + tw / 2, top_y - 78)
        _poly(a, [(tx - 8, top_y - 6), (tx + tw + 8, top_y - 6), apex], roof)
        _poly(a, [(tx - 8, top_y - 6), (tx + tw * .32, top_y - 6), apex], roof_lit, .8)
        fx, fy = apex
        _poly(a, [(fx, fy), (fx + 1.5, fy), (fx + 1.5, fy - 22), (fx, fy - 22)], body)
        wave = rnd.uniform(0, 6)
        _poly(a, [(fx + 1.5, fy - 22), (fx + 18, fy - 18 + 2 * np.sin(wave)), (fx + 1.5, fy - 13)], _rgb('#8a1c2c'))
        for q in range(5):
            if rnd.random() < .75:
                wx, wy = tx + tw / 2, top_y + 34 + q * 42
                _poly(a, [(wx - 4, wy + 7), (wx + 4, wy + 7), (wx + 4, wy - 3), (wx, wy - 8), (wx - 4, wy - 3)], _rgb('#ffb070'))
                _glow(a, wx, wy, 6, 9, _rgb('#ff6a3c'), .7)
    _poly(a, [(1690, 700), (1720, 700), (1720, 672), (1705, 660), (1690, 672)], _rgb('#ff9a50'))   # the gate
    _glow(a, 1705, 690, 26, 14, _rgb('#ff7040'), .5)


def temple(a, rnd):
    cx, cy, rx, ry = 960, 1032, 190, 118
    y0, y1, x0, x1 = cy - ry - 4, H, cx - rx - 4, cx + rx + 4
    gy, gx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    nx, nz = (gx - cx) / rx, (cy - gy) / ry
    inside = (nx * nx + nz * nz < 1) & (gy <= cy)
    ny = np.sqrt(np.clip(1 - nx * nx - nz * nz, 0, 1))
    L = np.array([.55, .5, .67])
    lam = np.clip(nx * L[0] + nz * L[1] + ny * L[2], 0, 1)
    phi = np.arctan2(nx, ny)
    ribs = np.exp(-(np.sin(phi * 6) / .06) ** 2) * (nz < .93)
    stone = _noise(y1 - y0, x1 - x0, rnd, 10, 3)
    col = _rgb('#3a3048')[None, None] * (.35 + .9 * lam + .15 * stone)[..., None]
    col += _rgb('#7a6a80') * (ribs * (.3 + .6 * lam))[..., None]
    col += _rgb('#ffb060') * (np.exp(-((gy - (cy - ry)) / 26) ** 2) * np.exp(-(nx / .25) ** 2) * .5)[..., None]   # lit from the oculus
    m = cv2.GaussianBlur(inside.astype(np.float32), (0, 0), .9)
    _lay(a, m, col, (y0, y1, x0, x1))
    # the colonnade under it
    _poly(a, [(760, 1012), (1160, 1012), (1160, 1022), (760, 1022)], _rgb('#6a5a70'))
    _poly(a, [(760, 1022), (1160, 1022), (1160, H), (760, H)], _rgb('#140e1c'))
    for k in range(9):
        c0 = 790 + k * 42
        q = np.linspace(0, 1, 14)
        for i, f in enumerate(q[:-1]):
            sh = .35 + .9 * np.clip(np.sin(f * np.pi) * .6 + f * .5, 0, 1)
            _poly(a, [(c0 + i, 1022), (c0 + i + 1.05, 1022), (c0 + i + 1.05, H), (c0 + i, H)], _rgb('#a07a48') * sh)
    # the oculus, and its light rising to where the pages go
    _glow(a, cx, cy - ry + 4, 15, 8, _rgb('#ffcf80'), 2.0)
    _glow(a, cx, cy - ry - 10, 110, 90, _rgb('#ffb060'), .4)
    by0, by1 = 560, cy - ry + 4
    gy2, gx2 = np.mgrid[by0:by1, cx - 60:cx + 60].astype(np.float32)
    rise = (gy2 - by0) / (by1 - by0)
    beam = np.exp(-((gx2 - cx) / (10 + 26 * (1 - rise))) ** 2) * rise ** 1.6 * .35
    a[by0:by1, cx - 60:cx + 60] += beam[..., None] * _rgb('#ffcf90')


def foreground(a, rnd):
    """Boulders and reeds in the near left corner: something to look past."""
    dark, rim = _rgb('#0c0a16'), _rgb('#6a6aa0')
    for cx, cy, r in ((70, 1080, 120), (230, 1090, 90), (380, 1095, 60), (-20, 1010, 90)):
        pts = [(cx + r * np.cos(t) * rnd.uniform(.85, 1.1), cy - r * .8 * np.sin(t) * rnd.uniform(.8, 1.1))
               for t in np.linspace(0, np.pi, 11)]
        _poly(a, pts + [(cx - r, H + 5), (cx + r, H + 5)], dark)
        crest = pts[2:6]
        for (x0, y0), (x1, y1) in zip(crest, crest[1:]):
            _poly(a, [(x0, y0), (x1, y1), (x1, y1 + 3), (x0, y0 + 3)], rim, .55)
    for _ in range(90):                                   # reeds along the near shore
        x = rnd.uniform(0, 560)
        y = rnd.uniform(1000, 1060)
        h = rnd.uniform(26, 70)
        lean = rnd.uniform(-9, 9)
        _poly(a, [(x - 1.3, y), (x + 1.3, y), (x + lean, y - h)], _rgb('#0e1420'))
        if rnd.random() < .25:
            _poly(a, [(x + lean * .85 - 2, y - h * .85), (x + lean * .85 + 2, y - h * .85),
                      (x + lean * .9 + 2, y - h * .7), (x + lean * .9 - 2, y - h * .7)], _rgb('#2a1c20'))   # bulrush heads


def landscape(a, rnd, xx, yy):
    water = render_terrain(a, rnd)
    reflect(a, water, rnd)
    # low mist hanging over the valley floor
    v = yy / H
    mist = (np.exp(-((yy - 800) / 38) ** 2) * (.2 + _noise(H, W, rnd, 220, 4) * .6)).clip(0, .6)
    _lay(a, mist, _rgb('#8a6a9a'))
    conifers(a, rnd)
    cliff(a, rnd, xx, yy)
    waterfall(a, rnd)
    castle(a, rnd, xx, yy)
    temple(a, rnd)
    foreground(a, rnd)
