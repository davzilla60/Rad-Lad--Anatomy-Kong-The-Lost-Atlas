"""python pack.py <render folder>, from the game's folder: turning sheets assets/foramen/cn_*_b.webp, stills assets/xray/ff_cn_*.jpg."""
import json, os, sys, cv2, numpy as np
from PIL import Image
O = sys.argv[1]; S, C = 460, 5; g = np.linspace(0, 1, S)[:, None]; bg = np.zeros((S, S, 3)); bg[:] = (np.array([37, 48, 74]) * (1 - g) + np.array([19, 26, 42]) * g)[:, None, :]
fj = 'assets/foramen/foramen.json'; D = json.load(open(fj)); fp = 'assets/xray/films.json'; raw = open(fp, encoding='utf-8').read(); F = json.loads(raw); tot = 0
for k in 'i ii iii iv v vi vii viii ix x xi xii'.split():
    holo = k in ('iv', 'vi', 'x', 'xi'); sh = Image.new('RGBA' if holo else 'RGB', (S * C, S * 3))
    for f in range(15):
        i = Image.open(f'{O}/{k}/{f:02d}.png').convert('RGBA')
        if holo: b = i
        else: b = Image.fromarray(bg.astype(np.uint8)); b.paste(i, (0, 0), i)
        sh.paste(b, (f % C * S, f // C * S))
        if f == 7 and not holo: b.save(f'assets/xray/ff_cn_{k}.jpg', quality=84); F['ff_cn_' + k] = {'w': S, 'h': S, 'bones': {}}
    if holo: sh = sh.resize((S * C * 3 // 4, S * 3 * 3 // 4), Image.LANCZOS)                # the holograms are shown small
    p = f'assets/foramen/cn_{k}_b.webp'; sh.save(p, quality=80, method=5); tot += os.path.getsize(p); D['cn_' + k] = dict(n=15, mid=7)
json.dump(D, open(fj, 'w')); sep = (', ', ': ') if '": {' in raw[:200] else (',', ':'); open(fp, 'w', encoding='utf-8', newline='').write(json.dumps(F, separators=sep)); print(tot // 1024, 'KB')
