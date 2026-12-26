"""python ng_sheet.py out.jpg 1.5,4.4,...   lays stills_ng pictures out on one sheet, two across"""
import sys, os, cv2, numpy as np
H = os.path.dirname(os.path.abspath(__file__))
ims = []
for t in map(float, sys.argv[2].split(',')):
    im = cv2.imread(os.path.join(H, 'stills_ng', f't{t:06.2f}.png'))
    im = cv2.resize(im, (800, 450), interpolation=cv2.INTER_AREA)
    cv2.putText(im, f'{t:g}', (8, 24), 0, .7, (255, 255, 255), 2)
    ims.append(im)
if len(ims) % 2:
    ims.append(np.zeros_like(ims[0]))
cv2.imwrite(os.path.join(H, 'stills_ng', sys.argv[1]), np.vstack([np.hstack(ims[i:i + 2]) for i in range(0, len(ims), 2)]))
