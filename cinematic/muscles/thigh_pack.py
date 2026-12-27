"""Packs turn/thigh/*.png (thigh.py) and the MRI pictures for 2-4.
  assets/muscles/th_hl.webp    chart pictures, 4 x 3 of 320 px: q4, rf, vl, vm, vi, h4, bf, st, sm, bs, side, front
  assets/muscles/th_ax.webp    axial slices with the muscles tinted, 4 x 3 of 320 px: plain, rf, vl, vm, vi, all four, bf, st, sm, all three, bs
  assets/muscles/th_mri.webp   24 axial slices from just above the knee to the hip, 6 x 4 of 200 px
  assets/muscles/th_t_*.webp   the turning models in the questions: 24 frames, 5 across, best view in the middle
  assets/xray/ff_am_*.jpg      the same models standing still
MRI: TotalSegmentator MRI v3.0.0, s0398, CC BY 4.0"""
import json, os, sys
from PIL import Image, ImageDraw, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'turn', 'thigh'); R = os.path.join(H, '..', '..'); M = os.path.join(R, 'assets', 'muscles'); X = os.path.join(R, 'assets', 'xray'); BG = (12, 20, 30)
o = lambda n: Image.open(os.path.join(D, n + '.png')).convert('RGBA')
s = Image.new('RGBA', (1280, 960))
for n, k in enumerate(['q4', 'rf', 'vl', 'vm', 'vi', 'h4', 'bf', 'st', 'sm', 'bs', 'side', 'front']): s.paste(o(k).resize((320, 320), Image.LANCZOS), (n % 4 * 320, n // 4 * 320))
s.save(os.path.join(M, 'th_hl.webp'), quality=86, method=6)
BEST = {'rf': 0, 'vl': 22, 'vm': 2, 'vi': 23, 'bf': 13, 'st': 12, 'sm': 11, 'bs': 13}; f = os.path.join(X, 'films.json'); J = json.load(open(f))
for k, b in BEST.items():
    s = Image.new('RGB', (1500, 1500), BG)
    for i in range(24): im = o(f'{k}_{(b - 12 + i) % 24:02d}'); s.paste(im, (i % 5 * 300, i // 5 * 300), im)
    s.save(os.path.join(M, f'th_t_{k}.webp'), quality=80, method=6)
    im = o(f'{k}_{b:02d}').resize((640, 640), Image.LANCZOS); c = Image.new('RGB', (640, 640), BG); c.paste(im, (0, 0), im); c.save(os.path.join(X, f'ff_am_{k}.jpg'), quality=86); J['ff_am_' + k] = {'w': 640, 'h': 640, 'bones': {'am_' + k: [[[0, 0], [1, 0], [1, 1]]]}}
json.dump(J, open(f, 'w'))
sys.path[:0] = [os.path.join(R, 'tools', 'fossil', 'thigh'), os.path.join(R, 'tools', 'fossil', 'shoulder')]; from slices import cut; from outlines import P, smooth
OR, TE, PU, GR = (255, 176, 42), (63, 224, 204), (170, 130, 255), (160, 224, 96)
def ax(i, box, parts):
    q = 3; im = cut('s0398', 2, i, 1200).convert('RGB'); lay = Image.new('RGBA', im.size)
    for k, c in parts: p = [tuple(z) for z in smooth(P[k][1])]; d = ImageDraw.Draw(lay); d.polygon(p, fill=c + (120,)); d.line(p + p[:1], fill=c + (255,), width=7)
    im.paste(lay, (0, 0), lay); x0, y0, x1, y1 = box; w = max(x1 - x0, y1 - y0); c = Image.new('RGB', (w, w)); c.paste(im.crop(box), ((w - x1 + x0) // 2, (w - y1 + y0) // 2)); return c.resize((320, 320), Image.LANCZOS)
B33, B24, B21 = P['q4_rf'][0][4], P['hs_bf'][0][4], P['hs_bs'][0][4]
Q = [('q4_rf', OR), ('q4_vl', TE), ('q4_vm', PU), ('q4_vi', GR)]; K = [('hs_bf', OR), ('hs_st', TE), ('hs_sm', PU)]
s = Image.new('RGB', (1280, 960))
for n, a in enumerate([(33, B33, [])] + [(33, B33, [q]) for q in Q] + [(33, B33, Q)] + [(24, B24, [k]) for k in K] + [(24, B24, K), (21, B21, [('hs_bs', GR)])]): s.paste(ax(*a), (n % 4 * 320, n // 4 * 320))
s.save(os.path.join(M, 'th_ax.webp'), quality=84, method=6)
s = Image.new('L', (1200, 800))
for n in range(24): s.paste(cut('s0398', 2, 12 + n * 2, 1200).crop((60, 60, 1040, 1040)).resize((200, 200), Image.LANCZOS), (n % 6 * 200, n // 6 * 200))
s.save(os.path.join(M, 'th_mri.webp'), quality=82, method=6)
