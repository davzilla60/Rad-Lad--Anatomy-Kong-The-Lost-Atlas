"""Packs turn/calf/*.png (calf.py) and the MRI pictures for 2-5.
  assets/muscles/ca_hl.webp    chart pictures, 4 x 3 of 320 px: c4, gm, gl, so, ac, a4, ta, ehl, edl, pt, side, back
  assets/muscles/ca_ax.webp    axial slices with the muscles tinted, 4 x 3 of 320 px: calf plain, gm, gl, so, ac, ta, ankle plain, ankle T H D P, ankle ehl, ankle edl, ankle pt, calf gm + so
  assets/muscles/ca_mri.webp   24 axial slices from the heel to the upper calf, 6 x 4 of 200 px
  assets/muscles/ca_t_*.webp   the turning models in the questions: 24 frames, 5 across, best view in the middle
  assets/muscles/ca_tow.webp   a calf from behind, for the giants in the background (300 x 760)
  assets/xray/ff_am_*.jpg      the same models standing still
MRI: TotalSegmentator MRI v3.0.0, s0392, s0057, s0136, CC BY 4.0"""
import json, os, sys
from PIL import Image, ImageDraw
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'turn', 'calf'); R = os.path.join(H, '..', '..'); M = os.path.join(R, 'assets', 'muscles'); X = os.path.join(R, 'assets', 'xray'); BG = (12, 20, 30)
o = lambda n: Image.open(os.path.join(D, n + '.png')).convert('RGBA')
s = Image.new('RGBA', (1280, 960))
for n, k in enumerate(['c4', 'gm', 'gl', 'so', 'ac', 'a4', 'ta', 'ehl', 'edl', 'pt', 'side', 'back']): s.paste(o(k).resize((320, 320), Image.LANCZOS), (n % 4 * 320, n // 4 * 320))
s.save(os.path.join(M, 'ca_hl.webp'), quality=86, method=6)
# fibularis tertius is am_ft in the game: am_pt is pronator teres (arm_pack.py)
BEST = {'gm': 11, 'gl': 13, 'so': 12, 'ac': 13, 'ta': 23, 'ehl': 23, 'edl': 21, 'pt': 20}; f = os.path.join(X, 'films.json'); J = json.load(open(f))
for k, b in BEST.items():
    s = Image.new('RGB', (1500, 1500), BG)
    for i in range(24): im = o(f'{k}_{(b - 12 + i) % 24:02d}'); s.paste(im, (i % 5 * 300, i // 5 * 300), im)
    s.save(os.path.join(M, f'ca_t_{k}.webp'), quality=80, method=6)
    im = o(f'{k}_{b:02d}').resize((640, 640), Image.LANCZOS); c = Image.new('RGB', (640, 640), BG); c.paste(im, (0, 0), im); m = 'ft' if k == 'pt' else k; c.save(os.path.join(X, f'ff_am_{m}.jpg'), quality=86); J['ff_am_' + m] = {'w': 640, 'h': 640, 'bones': {'am_' + m: [[[0, 0], [1, 0], [1, 1]]]}}
json.dump(J, open(f, 'w'))
im = o('back'); bb = im.getbbox(); print('back', bb); im = im.crop(bb); q = 760 / im.height; im.resize((round(im.width * q), 760), Image.LANCZOS).save(os.path.join(M, 'ca_tow.webp'), quality=88, method=6); print(round(im.width * q))
sys.path[:0] = [os.path.join(R, 'tools', 'fossil', 'calf'), os.path.join(R, 'tools', 'fossil', 'shoulder')]; from slices import cut; from outlines import P, KN, LG, AN, FT, smooth
OR, TE, PU, GR = (255, 176, 42), (63, 224, 204), (170, 130, 255), (160, 224, 96)
def ax(v, parts):
    s_, a, i, _, box = v; im = cut(s_, a, i, 1200).convert('RGB'); lay = Image.new('RGBA', im.size)
    for k, c in parts: p = [tuple(z) for z in smooth(P[k][1])]; d = ImageDraw.Draw(lay); d.polygon(p, fill=c + (120,)); d.line(p + p[:1], fill=c + (255,), width=3 if v is FT else 7)
    im.paste(lay, (0, 0), lay); x0, y0, x1, y1 = box; w = max(x1 - x0, y1 - y0); c = Image.new('RGB', (w, w)); c.paste(im.crop(box), ((w - x1 + x0) // 2, (w - y1 + y0) // 2)); return c.resize((320, 320), Image.LANCZOS)
s = Image.new('RGB', (1280, 960)); A4 = [('hp_ta', OR), ('hp_ehl', TE), ('hp_edl', PU), ('hp_pt', GR)]
for n, a in enumerate([(LG, []), (KN, [('ca_gm', OR)]), (KN, [('ca_gl', TE)]), (LG, [('ca_so', PU)]), (AN, [('c3_ac', GR)]), (LG, [('ca_ta', OR)]), (FT, []), (FT, A4), (FT, A4[1:2]), (FT, A4[2:3]), (FT, A4[3:]), (LG, [('c3_gm', OR), ('ca_so', PU)])]): s.paste(ax(*a), (n % 4 * 320, n // 4 * 320))
s.save(os.path.join(M, 'ca_ax.webp'), quality=84, method=6)
s = Image.new('L', (1200, 800))
for n in range(24): s.paste(cut('s0057', 2, 7 + n, 1200).crop((230, 330, 930, 1030)).resize((200, 200), Image.LANCZOS), (n % 6 * 200, n // 6 * 200))
s.save(os.path.join(M, 'ca_mri.webp'), quality=82, method=6)
