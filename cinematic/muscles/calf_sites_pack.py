"""Outlines for calf_sites.py's pictures: films.json (keys ff_at_*, highlights at_*), and assets/muscles/ca_at.webp for the lesson charts (5 x 2 of 240 px, in the order of K)."""
import json, os
import numpy as np, cv2
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..'); X = os.path.join(R, 'assets', 'xray'); D = os.path.join(H, 'turn', 'sites')
K = ['gm_o', 'gl_o', 'so_o', 'ac_i', 'ta_o', 'ta_i', 'ehl_o', 'ehl_i', 'edl_o', 'pt_i']; f = os.path.join(X, 'films.json'); F = json.load(open(f)); s = Image.new('RGB', (1200, 480)); chk = []
for n, k in enumerate(K):
    m = np.zeros((640, 640), np.uint8)
    for x, y in json.load(open(os.path.join(D, k + '.json'))): cv2.circle(m, (round(x), round(y)), 6, 255, -1)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))); m = cv2.GaussianBlur(m, (9, 9), 0)
    c = max(cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); c = cv2.approxPolyDP(c, 1.2, True)[:, 0]
    F['ff_at_' + k] = {'w': 640, 'h': 640, 'bones': {'at_' + k: [[[int(a), int(b)] for a, b in c]]}}; p = os.path.join(X, 'ff_at_' + k + '.jpg'); im = cv2.imread(p); cv2.polylines(im, [c.reshape(-1, 1, 2)], True, (30, 220, 255), 3); chk.append(cv2.resize(im, (320, 320)))
    s.paste(Image.open(p).resize((240, 240), Image.LANCZOS), (n % 5 * 240, n // 5 * 240))
json.dump(F, open(f, 'w')); s.save(os.path.join(R, 'assets', 'muscles', 'ca_at.webp'), quality=84, method=6); cv2.imwrite(os.path.join(D, 'check5.png'), np.vstack([np.hstack(chk[:5]), np.hstack(chk[5:])]))
