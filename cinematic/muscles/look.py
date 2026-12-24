"""Scan slices with the viewer's draft muscle points, to choose from."""
import json, sys, cv2, numpy as np, nibabel as nib
V = 'C:/Users/davzi/Downloads/Rad-Lad-Anatomy-Viewer/'
def load(case):
    c = json.load(open(f'{V}local/imaging/{case}/case.json', encoding='utf-8'))
    im = nib.load(f"{V}local/imaging/{case}/{c['image']['file']}")
    lab = nib.load(f"{V}local/imaging/{case}/{c['labels']['file']}")
    an = json.load(open(f'{V}data/imaging/annotations/{case}.json', encoding='utf-8'))['annotations'] if __import__('os').path.exists(f'{V}data/imaging/annotations/{case}.json') else []
    return c, np.asanyarray(im.dataobj).astype(np.float32), np.asanyarray(lab.dataobj), im.header.get_zooms()[:3], an, im.affine
def win(a, lo, hi): return (np.clip((a - lo) / (hi - lo), 0, 1) * 255).astype(np.uint8)
def axial(vol, k, z, h=600):           # RAS array: patient's right on the viewer's left, front up
    s = vol[::-1, ::-1, k].T
    return cv2.resize(s, (round(h * vol.shape[0] * z[0] / (vol.shape[1] * z[1])), h), interpolation=cv2.INTER_CUBIC)
if __name__ == '__main__':
    case, want = sys.argv[1], sys.argv[2].split(',')
    c, v, l, z, an, A = load(case)
    w = c['image']['window']; lo, hi = w['centre'] - w['width'] / 2, w['centre'] + w['width'] / 2
    ks = {}
    for a in an:
        for p in a['voxels']: ks.setdefault((a['plane'], round(p[{'axial': 2, 'coronal': 1, 'sagittal': 0}[a['plane']]])), []).append((a['concept'], p))
    ks = {k: q for k, q in ks.items() if any(x in c0 for c0, _ in q for x in want)}
    print(case, [(k, sorted(c0 for c0, _ in q)) for k, q in ks.items()])
    out = []
    for (pl, k), q in list(ks.items())[:8]:
        if pl != 'axial': continue
        im = cv2.cvtColor(axial(win(v, lo, hi), k, z), cv2.COLOR_GRAY2BGR); H, W = im.shape[:2]
        for c0, p in q:
            if not any(s in c0 for s in ('muscle', 'biceps', 'triceps', 'adductor', 'gastroc', 'deltoid', 'psoas')): continue
            x, y = (v.shape[0] - .5 - p[0]) / v.shape[0] * W, (v.shape[1] - .5 - p[1]) / v.shape[1] * H
            cv2.circle(im, (int(x), int(y)), 4, (200, 230, 60), -1); cv2.putText(im, c0.replace('-muscle', '')[:22], (int(x) + 6, int(y)), 0, .42, (60, 230, 255), 1, cv2.LINE_AA)
        cv2.putText(im, f'k{k}', (6, 22), 0, .7, (255, 255, 255), 2); out.append(im)
    if out: cv2.imwrite(f'look_{case}.jpg', np.hstack(out))
