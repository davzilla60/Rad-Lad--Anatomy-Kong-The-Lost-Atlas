# The Warden himself is now drawn from his 3D model (prep3d.py, faces.py, pose3d.py, post3d.py); this makes the acorns, and the old flat squirrel only with --flat.
"""The Wild Warden's frames, made from the cut-outs (cut.py) of the concept pictures by bending them: the tail, ears and cloak each
move on their own.   python sprites.py <folder with cut/> [--sheet out.png]     run from the game's folder"""
import cv2, sys, os, numpy as np
from PIL import Image, ImageChops, ImageEnhance, ImageFilter
D = sys.argv[1] + '/cut/'; INK = (24, 14, 30); HT = 108                       # px from ear tips to feet when he stands
rd = lambda k: cv2.imread(D + f'p{k}.png', -1).astype(np.float32)
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
P = {k: rd(k) for k in '1234'}
for k in P: P[k][..., :3] *= P[k][..., 3:] / 255                                    # premultiplied
P['4'][..., :3] = np.clip(P['4'][..., :3] * np.array([.80, .98, 1.22]), 0, 255)       # bring his fur back from the cyan light
PAD = 90
# for each picture, in its own pixels: tail root and tail tip side, ear band, the middle of the feet, height ears to feet
K = {'1': dict(tail=((255, 470), 250), ear=((400, 150), 95), foot=(455, 640), h=628), '2': dict(tail=((330, 420), 330), ear=((475, 200), 110), foot=(500, 578), h=530),
     '3': dict(tail=((390, 330), 300), ear=((470, 190), 90), foot=(420, 600), h=560), '4': dict(tail=((220, 300), 200), ear=((290, 90), 70), foot=(330, 350), h=296)}


def bend(k, tail=0, ear=0, breath=0, lean=0, sx=1, sy=1, rot=0, blink=False, big=1):
    im, q = P[k].copy(), K[k]
    if blink:
        for (x, y), (a, b), t in (((469 - ox1, 182 - oy1), (33, 24), 8), ((560 - ox1, 187 - oy1), (14, 21), 4)):
            cv2.ellipse(im, (int(x), int(y)), (a, b), t, 0, 360, (44, 104, 196, 255), -1, cv2.LINE_AA); cv2.ellipse(im, (int(x), int(y) - 2), (a - 3, b - 7), t, 10, 170, (18, 22, 46, 255), 5, cv2.LINE_AA)
    im = cv2.copyMakeBorder(im, PAD, PAD, PAD, PAD, cv2.BORDER_CONSTANT); h, w = im.shape[:2]
    Y, X = np.mgrid[0:h, 0:w].astype(np.float32); U, V = X.copy(), Y.copy()
    (tx, ty), tr = q['tail']; tx += PAD; ty += PAD
    d = np.hypot(X - tx, Y - ty); left = 1 - sm(X, tx - .1 * tr, tx + .30 * tr); a = np.radians(tail) * sm(d, .15 * tr, 1.5 * tr) * left       # further from the root, further round
    dx, dy = X - tx, Y - ty; U = tx + dx * np.cos(a) + dy * np.sin(a); V = ty - dx * np.sin(a) + dy * np.cos(a)
    (ex, ey), eh = q['ear']; ex += PAD; ey += PAD
    U += ear * sm(ey - Y, 0, eh) * sm(X, ex - 60, ex - 10)
    fy = q['foot'][1] + PAD; up = np.clip((fy - Y) / q['h'], 0, 1.2); V += breath * sm(up, .12, .6); U += lean * up * up
    im = cv2.remap(im, U.astype(np.float32), V.astype(np.float32), cv2.INTER_LINEAR)
    fx = q['foot'][0] + PAD; s = HT / q['h'] * big; W = 236
    M = cv2.getRotationMatrix2D((0, 0), rot, 1)[:, :2] @ np.diag([s * sx, s * sy])
    t = np.array([W / 2, W - 34]) - M @ np.array([fx, fy])
    if rot: c = np.array([fx, fy - q['h'] * .45]); t = np.array([W / 2, W - 34 - HT * .45]) - M @ c
    SS = 4; big_ = cv2.warpAffine(im, np.hstack([M, t[:, None]]) * SS, (W * SS, W * SS), flags=cv2.INTER_AREA if s * SS < 1 else cv2.INTER_LINEAR)
    return cv2.resize(big_, (W, W), interpolation=cv2.INTER_AREA)


ox1, oy1 = 44 - 25, 0                                                                # where picture 1's cut starts


def finish(a, bright=1.06, contrast=1.0, colours=80):
    al = a[..., 3:]; rgb = np.where(al > 8, a[..., :3] * 255 / np.maximum(al, 1), 0).clip(0, 255).astype('uint8')[..., ::-1]
    rgb = Image.fromarray(rgb); rgb = ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(rgb).enhance(bright)).enhance(contrast)).enhance(.98).filter(ImageFilter.UnsharpMask(1, 55, 0))
    m = Image.fromarray((al[..., 0] > 118).astype('uint8') * 255); grow = m
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): grow = ImageChops.lighter(grow, ImageChops.offset(m, dx, dy))
    out = Image.new('RGB', m.size, INK); out.paste(rgb, (0, 0), m); q = out.quantize(colours, dither=0).convert('RGBA'); q.putalpha(grow); return q


F = {}
for i in range(6):
    s = np.sin(i / 6 * 2 * np.pi); c = np.cos(i / 6 * 2 * np.pi); F[f'idle{i}'] = bend('1', tail=7 * s, ear=5 * c, breath=5 * c)
F['blink'] = bend('1', blink=True)
F['tell0'] = bend('2', tail=-16, ear=-14, lean=46, sx=1.03, sy=.93); F['tell1'] = bend('2', tail=-9, ear=-8, lean=40, sx=1.03, sy=.94)
F['throw0'] = bend('2', tail=10, ear=16, lean=-26); F['throw1'] = bend('2', tail=2, ear=4, lean=-8)
F['shout0'] = bend('2', tail=4, breath=3); F['shout1'] = bend('2', tail=-6, breath=-3)
for i, sx in enumerate((1, .62, .22, -.4, -.9, -.6, -.2, .45)): F[f'spin{i}'] = bend('3', tail=(6, 0, 0, 0, 6, 0, 0, 0)[i], sx=sx)
for i in range(4): s = np.sin(i / 4 * 2 * np.pi); F[f'cast{i}'] = bend('4', tail=9 * s, breath=2.5 * np.cos(i / 4 * 2 * np.pi))
F['dive'] = bend('3', tail=-14, rot=-38); F['leap'] = bend('2', tail=-12, rot=14)
F['dizzy0'] = bend('1', tail=-9, ear=5, blink=True, sy=.9, sx=1.05, lean=-26); F['dizzy1'] = bend('1', tail=-6, ear=-5, blink=True, sy=.88, sx=1.06, lean=18)
F = {k: finish(v) for k, v in F.items()}
b = [v.getbbox() for v in F.values()]; half = max(118 - min(x[0] for x in b), max(x[2] for x in b) - 118); top = min(x[1] for x in b); bot = 202 + 14          # feet 14 px above the bottom edge
tot = 0; T = []
for k, v in F.items():
    v = v.crop((118 - half, top, 118 + half, bot)); T.append((k, v)); p = f'assets/sprites/ww_{k}.png'; ('--flat' in sys.argv) and v.quantize(255, method=Image.Quantize.FASTOCTREE, dither=0).save(p, optimize=True); tot += os.path.getsize(p)
print('frames', len(F), T[0][1].size, tot // 1024, 'KB')
f = P['1']; h = f[40 - oy1 + 0:330, 325 - ox1:615 - ox1]; h = cv2.resize(h, (94, 94), interpolation=cv2.INTER_AREA); h = cv2.copyMakeBorder(h, 1, 1, 1, 1, cv2.BORDER_CONSTANT); ('--flat' in sys.argv) and finish(h, 1.12).save('assets/sprites/ww_port.png', optimize=True)
a = cv2.imread(D + 'acorn.png', -1).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; ys, xs = np.where(a[..., 3] > 100); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
for n, H in (('acorn', 32), ('acornbig', 150)): t = cv2.resize(a, (round(a.shape[1] * H / a.shape[0]), H), interpolation=cv2.INTER_AREA); finish(cv2.copyMakeBorder(t, 1, 1, 1, 1, cv2.BORDER_CONSTANT), 1.1, 1.1, 128).save(f'assets/sprites/ww_{n}.png', optimize=True)
if '--sheet' in sys.argv:
    T += [(n, Image.open(f'assets/sprites/ww_{n}.png').convert('RGBA')) for n in ('port', 'acorn', 'acornbig')]; w, h = T[0][1].size; C = 8; S = Image.new('RGB', (C * w, -(-len(T) // C) * (h + 6)), (70, 88, 96))
    for i, (k, v) in enumerate(T): S.paste(v, (i % C * w, i // C * (h + 6)), v)
    S.resize((S.width * 3 // 2, S.height * 3 // 2), Image.NEAREST).save(sys.argv[sys.argv.index('--sheet') + 1])
