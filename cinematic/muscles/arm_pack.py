"""Packs turn/arm/*.png (arm.py) and one stack of MRI slices for 2-2.
  assets/muscles/arm_hl.webp    chart pictures, 4 x 2 of 320 px: all, bic, brach, tri, turn3, fall, ffront, fback
  assets/muscles/arm_big.webp   the two big arms in the haze behind the level
  assets/muscles/arm_t_*.webp   the turning models in the questions: 24 frames, 5 across, best view in the middle
  assets/muscles/arm_mri.webp   24 axial slices of a right elbow (TotalSegmentator MRI v3.0.0, s0154, CC BY 4.0), 5 across, from the forearm up
  assets/xray/ff_am_*.jpg       the same models standing still"""
import json, os, sys
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'turn', 'arm'); R = os.path.join(H, '..', '..'); M = os.path.join(R, 'assets', 'muscles'); X = os.path.join(R, 'assets', 'xray'); BG = (12, 20, 30)
o = lambda n: Image.open(os.path.join(D, n + '.png')).convert('RGBA')
s = Image.new('RGBA', (1280, 640))
for n, k in enumerate(['all', 'bic', 'brach', 'tri', 'turn3', 'fall', 'ffront', 'fback']): s.paste(o(k).resize((320, 320), Image.LANCZOS), (n % 4 * 320, n // 4 * 320))
s.save(os.path.join(M, 'arm_hl.webp'), quality=86, method=6)
s = Image.new('RGBA', (1240, 620)); [s.paste(o(k).resize((620, 620), Image.LANCZOS), (620 * n, 0)) for n, k in enumerate(['side', 'fall'])]; s.save(os.path.join(M, 'arm_big.webp'), quality=80, method=6)
BEST = {'brr': 2, 'sup': 21, 'pt': 0, 'fdp': 0, 'anc': 12, 'pq': 0}; f = os.path.join(X, 'films.json'); J = json.load(open(f))
for k, b in BEST.items():
    s = Image.new('RGB', (1500, 1500), BG)
    for i in range(24): im = o(f'{k}_{(b - 12 + i) % 24:02d}'); s.paste(im, (i % 5 * 300, i // 5 * 300), im)
    s.save(os.path.join(M, f'arm_t_{k}.webp'), quality=80, method=6)
    im = o(f'{k}_{b:02d}').resize((640, 640), Image.LANCZOS); c = Image.new('RGB', (640, 640), BG); c.paste(im, (0, 0), im); c.save(os.path.join(X, f'ff_am_{k}.jpg'), quality=86); J['ff_am_' + k] = {'w': 640, 'h': 640, 'bones': {'am_' + k: [[[0, 0], [1, 0], [1, 1]]]}}
json.dump(J, open(f, 'w'))
sys.path.insert(0, os.path.join(R, 'tools', 'fossil', 'shoulder')); from slices import cut
s = Image.new('L', (1200, 1200))
for i in range(24): s.paste(cut('s0154', 2, i + 1, 1200).crop((90, 220, 1050, 1000)).resize((240, 195), Image.LANCZOS), (i % 5 * 240, i // 5 * 240 + 22))
s.save(os.path.join(M, 'arm_mri.webp'), quality=82, method=6)
