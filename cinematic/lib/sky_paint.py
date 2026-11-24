"""The night sky of Anatomia, painted at film resolution for the smooth-3D cut.

paint() returns the same (image, marks, temple) as extras._sky_image, with marks
in this image's pixels: the mountains, forest, caves and castle the pages reach.
Colours are mixed in sRGB and converted to the linear values the image store takes.
"""
import numpy as np

W, H = 1920, 1080


def _rgb(hexs):
    h = hexs.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def _fbm1(xs, rnd, base=0.004, octaves=6, fall=.52):
    out = np.zeros_like(xs, np.float32)
    amp, f = 1.0, base
    for _ in range(octaves):
        pts = np.arange(-2, int(xs.max() * f) + 4)
        out += amp * np.interp(xs * f, pts, rnd.uniform(-1, 1, len(pts)))
        amp *= fall
        f *= 2.05
    return out


def _fbm2(h, w, rnd, cell=256, octaves=6):
    import cv2
    out = np.zeros((h, w), np.float32)
    amp = 1.0
    for _ in range(octaves):
        g = rnd.random((h // cell + 3, w // cell + 3)).astype(np.float32)
        out += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC)
        amp *= .5
        cell = max(2, cell // 2)
    return (out - out.min()) / (out.max() - out.min())


def _lay(a, mask, col):
    m = mask[..., None].astype(np.float32)
    a[...] = a * (1 - m) + col * m


def _smooth_mask(cond, r=1.2):
    import cv2
    return cv2.GaussianBlur(cond.astype(np.float32), (0, 0), r)


def paint(seed=5):
    import cv2
    from sky_land import landscape
    rnd = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # dusk gradient
    stops = [(0.0, '#050a22'), (.3, '#0d1438'), (.5, '#1c1f52'), (.64, '#3c2a6c'), (.76, '#74407e'), (.86, '#c0657a'), (1.0, '#e89a70')]
    ys = [s[0] for s in stops]
    cols = np.array([_rgb(s[1]) for s in stops])
    v = yy / H
    a = np.dstack([np.interp(v, ys, cols[:, i]) for i in range(3)]).astype(np.float32)
    # stars, small and of varied brightness, with a milky band
    band = np.exp(-(((yy - (xx * .22 + 120)) / 170) ** 2))
    cl = _fbm2(H, W, rnd, 320)
    stars = np.zeros((H, W), np.float32)
    n = 5200
    sx, sy = rnd.integers(0, W, n), rnd.integers(0, int(H * .68), n)
    keep = rnd.random(n) < .32 + .68 * band[sy, sx] * cl[sy, sx] * 1.8
    stars[sy[keep], sx[keep]] = rnd.random(int(keep.sum())) ** 3 * 1.0 + .08
    bright = rnd.integers(0, len(sx), 90)
    stars[sy[bright], sx[bright]] = 1.6
    stars = cv2.GaussianBlur(stars, (0, 0), .75) * 2.2
    a += stars[..., None] * np.array([.9, .94, 1.0], np.float32) * (1 - v[..., None] * 1.1).clip(0, 1)
    # milky glow and wisps of cloud low down
    a += (band * cl ** 2.2 * .17)[..., None] * _rgb('#8a8ae0') * (1 - v[..., None]).clip(0, 1)
    wisp = _fbm2(H, W, rnd, 420)
    k = ((wisp - .52).clip(0, 1) * 3.2 * np.exp(-((v - .68) / .15) ** 2)).clip(0, .75)
    _lay(a, k, _rgb('#d07c88'))
    # moon with a halo
    mx, my, mr = 1510, 185, 74
    d = np.hypot(xx - mx, yy - my)
    a += (np.exp(-(d / 170) ** 2) * .42 + np.exp(-(d / 520) ** 2) * .1)[..., None] * _rgb('#cdd6ff')
    moon = _smooth_mask(d < mr, 1.1)
    tex = _fbm2(H, W, rnd, 40, 4)
    _lay(a, moon, np.ones(3))
    a[...] = a * (1 - (moon * (tex - .35).clip(0, 1) * .5)[..., None] * (1 - _rgb('#b4b8cc')))
    landscape(a, rnd, xx, yy)
    a = a.clip(0, 1.8)
    lin = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).astype(np.float32)
    out = np.dstack([lin, np.ones((H, W), np.float32)])
    marks = [(420, 576), (900, 780), (1364, 748), (1690, 480), (144, 640), (1800, 700), (660, 610), (1176, 720)]
    return out, marks, (960, 912)


CACHE = __file__.replace('sky_paint.py', 'sky_paint.npy')


def load():
    """For Blender: the painted sky, made beforehand with `python lib/sky_paint.py`."""
    out = np.load(CACHE)
    marks = [(420, 576), (900, 780), (1364, 748), (1690, 480), (144, 640), (1800, 700), (660, 610), (1176, 720)]
    return out, marks, (960, 912)


if __name__ == '__main__':
    img, _, _ = paint()
    np.save(CACHE, img)
    prev = (np.where(img[..., :3] <= .0031308, img[..., :3] * 12.92, 1.055 * img[..., :3].clip(1e-6) ** (1 / 2.4) - .055).clip(0, 1) * 255).astype(np.uint8)
    import cv2
    cv2.imwrite(__file__.replace('sky_paint.py', 'sky_paint_preview.jpg'), prev[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
