"""The scan questions of 2-6: one muscle traced by eye on CT (ff_cz_*.jpg), and four lettered dots on CT or MRI (ff_cl_*.jpg). Adds both to films.json.
  python outlines.py [check.png]
CT: TotalSegmentator v2.0.1 (CC BY 4.0): s1249 right shoulder and arm, s1045 abdomen, s0774 left thigh and calf, s0361 right thigh.
MRI: the pictures already used in 2-1 to 2-5 (TotalSegmentator MRI v3.0.0, CC BY 4.0), with letters added. Axial: the front is at the top."""
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
from ctcut import cut
HERE = os.path.dirname(os.path.abspath(__file__)); X = os.path.join(HERE, '..', '..', '..', 'assets', 'xray')
SH, AR, AB, TL, TR, CF = ('s1249', 415, (70, 480, 480, 900)), ('s1249', 350, (0, 420, 240, 810)), ('s1045', 185, (170, 230, 680, 560)), ('s0774', 420, (700, 350, 1200, 780)), ('s0361', 200, (130, 280, 500, 760)), ('s0774', 200, (690, 540, 1060, 870))
# traced on the crop blown up to 900 px along its longer side
P = {
 'cz_sc': (SH, [(455,312),(530,330),(600,445),(655,555),(680,640),(640,690),(560,648),(512,570),(492,460),(456,372)]),
 'cz_tri': (AR, [(185,300),(230,335),(258,390),(280,440),(288,505),(290,555),(262,600),(222,640),(190,684),(158,660),(140,585),(150,480),(155,400),(160,335)]),
 'cz_ra': (AB, [(350,152),(420,112),(480,101),(600,106),(694,120),(690,140),(600,156),(510,156),(420,176),(360,188)]),
 'cz_rf': (TL, [(450,240),(470,215),(510,205),(550,220),(590,212),(625,225),(631,265),(610,295),(560,308),(500,305),(460,280)]),
 'cz_vl': (TR, [(172,105),(168,150),(192,205),(155,262),(150,330),(200,400),(242,440),(256,500),(300,540),(292,580),(230,610),(180,600),(120,500),(72,400),(52,300),(62,220),(110,140)]),
 'cz_ham': (TR, [(240,622),(300,590),(352,598),(372,650),(430,662),(490,668),(520,690),(560,668),(600,690),(598,760),(560,812),(500,822),(440,815),(370,790),(310,740),(250,690)]),
 'cz_ta': (CF, [(600,130),(640,112),(690,135),(732,180),(738,240),(700,290),(640,300),(592,285),(592,200)]),
 'cz_gc': (CF, [(240,302),(284,312),(284,430),(270,500),(275,560),(330,600),(430,615),(530,605),(600,612),(680,650),(738,682),(700,700),(600,715),(500,715),(430,705),(300,725),(180,710),(120,660),(87,580),(100,480),(130,400),(180,340)]),
}
# letter pictures: on a CT crop (points as above) or on a picture of an earlier level (a point, or the key whose outline it sits in)
L = {
 'cl_ct': (SH, [(130,300), (400,600), (530,460), (650,190)]),                                  # deltoid, infraspinatus, subscapularis, pectoralis major
 'cl_sg': ('ff_cf_sc1', [(284,170), 'cf_sc1', (400,330), (250,540)]),                         # supraspinatus, subscapularis, infraspinatus, teres major
 'cl_el': ('ff_bb_tri', ['bb_bic', (330,250), 'bb_tri', (270,372)]),                         # biceps, brachialis, triceps, humerus
 'cl_fa': ('ff_bf_brr', ['bf_brr', 'bf_pt', 'bf_fdp', 'bf_anc']),
 'cl_ab': ('ff_ab_ra2', ['ab_ra2', 'ab_eo2', 'ab_io2', 'ab_ta2']),
 'cl_q4': ('ff_q4_rf', ['q4_rf', 'q4_vl', 'q4_vm', 'q4_vi']),
 'cl_hs': ('ff_hs_bf', ['hs_bf', 'hs_st', 'hs_sm', 'qd_vl']),
 'cl_cf': ('ff_ca_so', ['ca_ta', 'ca_so', 'c3_gm', (330,155)]),                               # the last is the tibia
 'cl_hp': ('ff_hp_ta', ['hp_ta', 'hp_ehl', 'hp_edl', 'hp_pt']),
}
def smooth(p, n=2):
    for _ in range(n): p = [q for a, b in zip(p, p[1:] + p[:1]) for q in ([a[0]*.75+b[0]*.25, a[1]*.75+b[1]*.25], [a[0]*.25+b[0]*.75, a[1]*.25+b[1]*.75])]
    return p
def inside(p):                                                  # the middle of the widest place in an outline, so a dot sits in the muscle even when it's a crescent
    m = Image.new('L', (640, 640)); ImageDraw.Draw(m).polygon([tuple(q) for q in p], fill=255); import cv2, numpy as np
    _, _, _, at = cv2.minMaxLoc(cv2.distanceTransform(np.asarray(m), cv2.DIST_L2, 5)); return at
def shot(v): s, i, b = v; im = cut(s, i).crop(b); q = 640 / max(im.size); return im.resize((round(im.width * q), round(im.height * q)), Image.BICUBIC).convert('RGB')
f = os.path.join(X, 'films.json'); J = json.load(open(f)); C = []
for k, (v, p) in P.items():
    im = shot(v); r = [[round(x * 640 / 900), round(y * 640 / 900)] for x, y in smooth(p)]; im.convert('L').save(os.path.join(X, f'ff_{k}.jpg'), quality=88); J['ff_' + k] = {'w': im.width, 'h': im.height, 'bones': {k: [r]}}
    ImageDraw.Draw(im).line([tuple(z) for z in r + r[:1]], fill=(255, 200, 30), width=3); C.append((k, im))
F = ImageFont.truetype('C:/Windows/Fonts/verdanab.ttf', 25)
for k, (v, ps) in L.items():
    im = Image.open(os.path.join(X, v + '.jpg')).convert('RGB') if isinstance(v, str) else shot(v); d = ImageDraw.Draw(im); small = k == 'cl_hp' or k == 'cl_ab'
    for n, p in enumerate(ps):
        if isinstance(p, str): x, y = inside(J['ff_' + p]['bones'][p][0])
        else: x, y = p if isinstance(v, str) else (p[0] * 640 / 900, p[1] * 640 / 900)
        tx, ty = x, y
        if small: tx, ty = (x + (-1) ** 0 * 0, y - 74) if k == 'cl_hp' else (x + [40, 110, 190, 270][n] if n else x, y + [58, 110, 40, -30][n]); tx = min(max(tx, 24), im.width - 24); ty = max(ty, 24); d.line([(x, y), (tx, ty)], fill=(42, 20, 32), width=6); d.line([(x, y), (tx, ty)], fill=(255, 224, 122), width=3); d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(255, 224, 122), outline=(42, 20, 32), width=1)
        d.ellipse([tx - 21, ty - 21, tx + 21, ty + 21], fill=(42, 20, 32)); d.ellipse([tx - 18, ty - 18, tx + 18, ty + 18], fill=(255, 224, 122)); d.text((tx, ty), 'ABCD'[n], font=F, fill=(42, 20, 32), anchor='mm')
    im.save(os.path.join(X, f'ff_{k}.jpg'), quality=88); J['ff_' + k] = {'w': im.width, 'h': im.height, 'bones': {k: [[[0, 0], [1, 0], [1, 1]]]}}; C.append((k, im))
json.dump(J, open(f, 'w'))
if len(sys.argv) > 1:
    c = Image.new('RGB', (6 * 330, 3 * 340))
    for n, (k, im) in enumerate(C): im = im.copy(); im.thumbnail((326, 336)); ImageDraw.Draw(im).text((3, 3), k, fill=(0, 255, 120)); c.paste(im, (n % 6 * 330, n // 6 * 340))
    c.save(sys.argv[1])
