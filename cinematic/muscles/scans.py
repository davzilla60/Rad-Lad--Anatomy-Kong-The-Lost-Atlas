"""The tutorial's scan pictures: one slice (or film) per muscle, with an arrow point or an outline kept as data.
Writes assets/muscles/scan_<id>.jpg and scans.json. Points: the viewer's draft landmarks, looked at again here."""
import json, os, cv2, numpy as np
from look import load, V
OUT = '../../assets/muscles/'; os.makedirs(OUT, exist_ok=True)
S = {}
def put(k, im, **o):
    h = 720; im = cv2.resize(im, (round(im.shape[1] * h / im.shape[0]), h), interpolation=cv2.INTER_CUBIC) if im.shape[0] != h else im
    cv2.imwrite(OUT + f'scan_{k}.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 84]); S[k] = dict(w=im.shape[1], h=h, **o)
def tone(a, lo, hi, g=1.0): return (np.clip((a - lo) / (hi - lo), 0, 1) ** g * 255).astype(np.uint8)
def cut(vol, z, plane, k):              # radiological display: patient's right on the viewer's left
    if plane == 'ax': s, sy, sx = vol[::-1, ::-1, k].T, z[1], z[0]
    else: s, sy, sx = vol[::-1, k, ::-1].T, z[2], z[0]
    return s, sy, sx
def pos(p, shape, plane): return ((shape[0] - .5 - p[0]) / shape[0], (shape[1] - .5 - p[1]) / shape[1]) if plane == 'ax' else ((shape[0] - .5 - p[0]) / shape[0], (shape[2] - .5 - p[2]) / shape[2])
def slice_(key, case, plane, k, lo, hi, g, wants, box, mask=None):
    """box: the part shown, as fractions x0 y0 x1 y1. wants: [(concept part, side or None)]"""
    c, v, l, z, an, A = load(case); s, sy, sx = cut(v, z, plane, k); H = 1400; W = round(H * s.shape[1] * sx / (s.shape[0] * sy))
    im = tone(cv2.resize(s, (W, H), interpolation=cv2.INTER_CUBIC), lo, hi, g); X0, Y0, X1, Y1 = [int(q * n) for q, n in zip(box, (W, H, W, H))]
    crop = im[Y0:Y1, X0:X1]; f = 720 / crop.shape[0]; pts, rings = [], []
    ax = {'ax': 2, 'cor': 1}[plane]
    for a in an:
        for p in a['voxels']:
            if any(w in a['concept'] for w in wants) and round(p[ax]) == k:
                x, y = pos(p, v.shape, plane); pts.append([round((x * W - X0) * f), round((y * H - Y0) * f), a['concept']])
    if mask:
        ids = [t['value'] for t in c['table'] if t['label'] in mask]
        for i in ids:
            m = cv2.resize((cut(l == i, z, plane, k)[0]).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); m = (cv2.GaussianBlur(m, (0, 0), 9) > .5).astype(np.uint8)
            for q in cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0]:
                if cv2.contourArea(q) > 1500: rings.append([[round((a - X0) * f), round((b - Y0) * f)] for a, b in cv2.approxPolyDP(q, 2.2, True)[:, 0]])
    put(key, crop, pts=pts, rings=rings, src=case); print(key, S[key]['w'], pts, [len(r) for r in rings])
def film(key, case, box, g, pts):
    im = cv2.imread(f'{V}local/imaging/{case}/xray.jpg', 0); H, W = im.shape
    c = im[int(box[1] * H):int(box[3] * H), int(box[0] * W):int(box[2] * W)]; c = ((c / 255.) ** g * 255).astype(np.uint8); c = cv2.createCLAHE(1.6, (3, 3)).apply(c); put(key, c, pts=pts, rings=[], src=case)
def best(case, label):                                        # the slice where a mask is largest
    c, v, l, z, an, A = load(case); i = [t['value'] for t in c['table'] if t['label'] == label][0]; return int(np.argmax((l == i).sum((0, 1))))
if __name__ == '__main__':
    c, v, l, z, an, A = load('pelvis-ct-ts-s0204'); T = {t['label']: t['value'] for t in c['table']}
    n = np.array([[(l[:, :, q] == T[f'gluteus_{m}_right']).sum() for m in ('maximus', 'medius', 'minimus')] for q in range(v.shape[2])]); k = int(np.argmax(np.minimum(n[:, 0] / n[:, 0].max(), np.minimum(n[:, 1] / n[:, 1].max(), n[:, 2] / n[:, 2].max())))); print('all three', k, n[k])
    slice_('gmax', 'pelvis-ct-ts-s0204', 'ax', k, -120, 220, 1, [], (0, .0, 1, 1), ['gluteus_maximus_right', 'gluteus_maximus_left'])
    M = 'thigh-mri-cor-ts-s1230'; v = load(M)[1]; print('mri range', np.percentile(v[v > 5], [2, 20, 50, 80, 98]))
    for key, pl, k, w, b in (('vl', 'ax', 250, ['vastus-lateralis'], (0, .0, 1, 1)), ('rf', 'ax', 250, ['rectus-femoris'], (0, 0, 1, 1)), ('addm', 'ax', 250, ['adductor-magnus'], (0, 0, 1, 1)), ('vm', 'cor', 74, ['vastus-medialis'], (0, .3, 1, 1))):
        slice_(key, M, pl, k, 0, np.percentile(v[v > 5], 90), .55, w, b)
    slice_('biceps', 'ua-ct-ts-s1045', 'ax', 135, -120, 220, 1, ['biceps-brachii'], (.35, .1, 1, 1)); slice_('triceps', 'ua-ct-ts-s1045', 'ax', 135, -120, 220, 1, ['triceps'], (.35, .1, 1, 1))
    slice_('scm', 'neck-ct-ts-s1220', 'ax', 64, -100, 260, 1, ['sternocleido'], (.0, .02, .86, .98))
    film('gastroc', 'ankle-xr-lateral-l1', (.2, .0, 1, .95), .75, [[276, 235, 'calcaneal tendon']]); film('deltoid', 'ua-xr-upper-r1', (0, 0, 1, .8), .62, [[88, 330, 'deltoid']])
    json.dump(S, open('scans.json', 'w'))
