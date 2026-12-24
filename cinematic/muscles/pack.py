"""Packs the tutorial's pictures: turntables (6 x 4 webp sheets), where each lettered muscle is in every frame, the backdrop,
the muscle sprites -> assets/muscles/. Also check.jpg, the sheet of scans and models for a radiologist to look over."""
import json, re, cv2, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
OUT = '../../assets/muscles/'; ORDER = 'gmax vl biceps rf deltoid triceps scm addm gastroc vm'.split()
N, C, R = 24, 6, 4
def turn(k):
    fr = [Image.open(f'turn/{k}/f{n:02d}.png') for n in range(N)]; s = fr[0].width; sh = Image.new('RGBA', (C * s, R * s)); A = []
    for n, f in enumerate(fr):
        sh.paste(f, (n % C * s, n // C * s)); i = cv2.imread(f'turn/{k}/id_{n:02d}.png', -1); row = []
        for ch in (2, 1, 0):                                   # red, green, blue: the three highlighted muscles
            m = ((i[..., ch] > 128) & (i[..., 3] > 128)).astype(np.uint8); d = cv2.distanceTransform(cv2.copyMakeBorder(m, 1, 1, 1, 1, 0), cv2.DIST_L2, 5)[1:-1, 1:-1]
            y, x = np.unravel_index(int(d.argmax()), d.shape); row.append([round((x + .5) / i.shape[1], 3), round((y + .5) / i.shape[0], 3)] if d.max() > 1.6 else 0)
        A.append(row)
    sh.save(OUT + f'turn_{k}.webp', quality=80, method=5); return k, A
if __name__ == '__main__':
    with ThreadPoolExecutor(5) as ex: T = dict(ex.map(turn, ORDER))
    b = Image.open('render/panoB.png').convert('RGB'); w, h = b.size; b.crop((0, h - 672 - 30, w, h - 30)).save(OUT + 'bg.webp', quality=86, method=6)
    q = [Image.open(f'render/belly{i}.png').crop((0, 30, 1200, 270)).resize((600, 120), Image.LANCZOS) for i in range(6)]
    sh = Image.new('RGBA', (600, 720)); [sh.paste(f, (0, 120 * i)) for i, f in enumerate(q)]; sh.save(OUT + 'belly.webp', quality=86, method=6)
    S = json.load(open('scans.json')); json.dump({'turn': T, 'scan': S}, open(OUT + 'muscles.json', 'w'), separators=(',', ':'))
    cells = []
    for n, k in enumerate(ORDER):
        a = cv2.imread(OUT + f'scan_{k}.jpg'); s = S[k]
        for r in s['rings']: cv2.polylines(a, [np.array(r)], True, (200, 230, 60), 3, cv2.LINE_AA)
        for p in s['pts']: cv2.circle(a, (p[0], p[1]), 9, (200, 230, 60), 3, cv2.LINE_AA)
        a = cv2.resize(a, (round(a.shape[1] * 420 / 720), 420)); a = a[:, :560]; a = cv2.copyMakeBorder(a, 0, 0, 0, 560 - a.shape[1], cv2.BORDER_CONSTANT, value=(30, 24, 20))
        f = np.array(Image.open(f'turn/{k}/f00.png').resize((420, 420)))[..., [2, 1, 0, 3]]; al = f[..., 3:] / 255.; f = (f[..., :3] * al + np.array([52, 38, 30]) * (1 - al)).astype(np.uint8)
        for i, p in enumerate(T[k][0]):
            if p: cv2.circle(f, (int(p[0] * 420), int(p[1] * 420)), 5, (0, 0, 0), -1); cv2.putText(f, '123'[i], (int(p[0] * 420) + 6, int(p[1] * 420)), 0, .6, (0, 0, 0), 2)
        c = np.hstack([f, a]).copy(); cv2.putText(c, f'{n + 1}. {k}  ({s["src"]})', (8, 22), 0, .55, (255, 255, 255), 1, cv2.LINE_AA); cells.append(c)
    cv2.imwrite('check.jpg', np.vstack([np.hstack(cells[i:i + 2]) for i in range(0, 10, 2)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
