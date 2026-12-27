"""Turns girdle.py's attachment points into the outlines the quiz draws, and adds them to films.json (keys ff_at_*, bones at_*)."""
import json, os
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); X = os.path.join(HERE, '..', '..', 'assets', 'xray'); S = json.load(open(os.path.join(HERE, 'turn', 'girdle', 'sites.json')))
F = json.load(open(os.path.join(X, 'films.json'))); chk = []
for k, p in S.items():
    m = np.zeros((640, 640), np.uint8)
    for x, y in p: cv2.circle(m, (round(x), round(y)), 9, 255, -1)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))); m = cv2.erode(cv2.GaussianBlur(m, (15, 15), 0), np.ones((5, 5)))
    c = max(cv2.findContours((m > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea); c = cv2.approxPolyDP(c, 1.2, True)[:, 0]
    F['ff_at_' + k] = {'w': 640, 'h': 640, 'bones': {'at_' + k: [[[int(a), int(b)] for a, b in c]]}}
    im = cv2.imread(os.path.join(X, 'ff_at_' + k + '.jpg')); cv2.polylines(im, [c.reshape(-1, 1, 2)], True, (30, 200, 255), 3); cv2.putText(im, k, (8, 30), 0, 1, (0, 255, 0), 2); chk.append(im)
json.dump(F, open(os.path.join(X, 'films.json'), 'w')); cv2.imwrite(os.path.join(HERE, 'turn', 'girdle', 'check.png'), cv2.resize(np.vstack([np.hstack(chk[i:i + 3]) for i in range(0, len(chk), 3)]), None, fx=.7, fy=.7))
