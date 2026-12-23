"""Boss fight sprites: cinematic/anim/fight_sprites/raw/*.png  ->  assets/sprites/bk_*, bm_* and assets/boss/arena*.jpg

Katrina's frames share one crop with her feet on the bottom edge; so do Marrow Master's. Each gets the game's ink outline.
"""
import glob, os
import numpy as np
from PIL import Image, ImageEnhance, ImageChops, ImageFilter

RAW = 'cinematic/anim/fight_sprites/raw/'
INK = (24, 14, 30)


def rd(n):
    return Image.open(RAW + n + '.png').convert('RGBA')


def skin(im):
    """The sprite lights bleach her skin: bring it back to the deep brown she has in the films."""
    a = np.asarray(im, float).copy()
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = np.clip(((r - b) / np.maximum(r, 1) - .38) / .14, 0, 1) * np.clip((r - 120) / 50, 0, 1) * np.clip((r / np.maximum(g, 1) - 1.3) / .12, 0, 1)
    for i, k in enumerate((.60, .55, .56)):
        a[..., i] *= 1 - m * (1 - k)
    return Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA')


def finish(im, scale, bright, contrast, colours):
    a = np.asarray(im, float)
    pm = np.dstack([a[..., :3] * a[..., 3:] / 255, a[..., 3]]).clip(0, 255).astype('uint8')      # premultiplied, so edges stay clean
    im = Image.fromarray(pm, 'RGBA').resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS)
    a = np.asarray(im, float)
    al = a[..., 3:]
    rgb = Image.fromarray(np.where(al > 8, a[..., :3] * 255 / np.maximum(al, 1), 0).clip(0, 255).astype('uint8'), 'RGB')
    rgb = ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(rgb).enhance(bright)).enhance(contrast)).enhance(1.12)
    rgb = rgb.filter(ImageFilter.UnsharpMask(1, 70, 0))
    m = Image.fromarray((al[..., 0] > 110).astype('uint8') * 255)
    W, H = m.width + 2, m.height + 2
    solid = Image.new('L', (W, H)); solid.paste(m, (1, 1))
    grow = solid
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        grow = ImageChops.lighter(grow, ImageChops.offset(solid, dx, dy))
    out = Image.new('RGB', (W, H), INK)
    body = Image.new('RGB', (W, H), INK); body.paste(rgb, (1, 1))
    out.paste(body, (0, 0), solid)
    q = out.quantize(colours, dither=0).convert('RGB').convert('RGBA'); q.putalpha(grow)
    return q


def box(ims):
    b = [i.getbbox() for i in ims]
    return min(x[0] for x in b), min(x[1] for x in b), max(x[2] for x in b), max(x[3] for x in b)


def save(im, name):
    p = 'assets/sprites/' + name + '.png'
    im.quantize(255, method=Image.Quantize.FASTOCTREE, dither=0).save(p, optimize=True)
    return os.path.getsize(p)


names = [os.path.basename(p)[:-4] for p in sorted(glob.glob(RAW + '*.png'))]
kat = [n for n in names if n.startswith('k_')]
K = {n: skin(rd(n)) for n in kat}
x0, y0, x1, y1 = box(K.values())
mid = 240                                                       # she stands on the middle of every frame
half = max(mid - x0, x1 - mid)
kb = tot = 0
S = 112 / (K['k_idle0'].getbbox()[3] - K['k_idle0'].getbbox()[1])
for n, im in K.items():
    b = im.getbbox()
    s = finish(im.crop((mid - half, b[3] - (y1 - y0), mid + half, b[3])), S, 1.34, 1.14, 56)     # feet (or the lowest point) on the floor
    tot += save(s, 'b' + n)
print('katrina', s.size, len(K), 'frames', tot // 1024, 'KB')

mm = [n for n in names if n.startswith('m_') and n != 'm_fist']
M = {n: rd(n) for n in mm}
b = box(M.values()); half = max(750 - b[0], b[2] - 750); tot = 0
for n, im in M.items():
    s = finish(im.crop((750 - half, b[1], 750 + half, b[3])), .44, .9, 1.16, 64)
    tot += save(s, 'b' + n)
print('marrow master', s.size, len(M), 'frames', tot // 1024, 'KB')
f = rd('m_fist'); s = finish(f.crop(f.getbbox()), .82, .9, 1.16, 64); print('fist', s.size, save(s, 'bm_fist') // 1024, 'KB')


def port(im, bx, name, bright):                                 # talking-head pictures, 96 px like the others
    c = im.crop(bx); s = finish(c, 94 / c.width, bright, 1.1, 64); print(name, s.size, save(s, name) // 1024, 'KB')


i = Image.open('cinematic/anim/fight_sprites/kat_face.png').convert('RGBA'); k = i.width / 480      # boss1.mp4 at 90 s
port(i, [round(v * k) for v in (152, 8, 308, 164)], 'bk_port', 1.15)
bb = M['m_idle0'].getbbox(); port(M['m_idle0'], (600, bb[1] + 90, 900, bb[1] + 390), 'bm_port', .85)

os.makedirs('assets/boss', exist_ok=True)
for i in '12':
    im = Image.open(RAW + 'bg%s.png' % i).convert('RGB')
    im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(.7)).enhance(.56 if i == '1' else .78)      # quiet and cool, so the fighters read
    im = Image.merge('RGB', [c.point(lambda v, k=k: min(255, int(v * k))) for c, k in zip(im.split(), (.82, .98, 1.18))])
    im = im.filter(ImageFilter.GaussianBlur(.8)); im.save('assets/boss/arena%s.jpg' % i, quality=80)
    print('arena', i, os.path.getsize('assets/boss/arena%s.jpg' % i) // 1024, 'KB')
