"""turn/legs/*.png (thigh_bones.py) -> assets/muscles/th_b.webp, 600 x 900 at 3 px per game px (470 game px to the metre). All as if the leg pointed along +x with the front of the body up:
femur at 0,0 (200 px wide box 230 x 60, knee at 215,30, hip towards -x); shin at 0,60 (box 200 x 60, knee at 18,30, ankle towards +x);
foot at 0,120 (box 80 x 150, ankle at 28,112, toes up); patella at 100,120 (box 50 x 40, knee at 25,32)."""
import json, math, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'turn', 'legs'); P = json.load(open(os.path.join(D, 'pts.json'))); Z = 470 * 3 * .62 / 1500; S = Image.new('RGBA', (720, 840))
def put(n, a, b, want, box, piv):       # turn so that a->b points along want (degrees, y down), with a at piv
    im = Image.open(os.path.join(D, n + '.png')).convert('RGBA'); t = math.radians(want) - math.atan2(b[1] - a[1], b[0] - a[0]); c, s = math.cos(t) * Z, math.sin(t) * Z; w, h = box[2] * 3, box[3] * 3; k = Z * Z
    big = im.transform((w * 2, h * 2), Image.AFFINE, (c / k / 2, s / k / 2, a[0] - (c * piv[0] + s * piv[1]) * 3 / k, -s / k / 2, c / k / 2, a[1] - (-s * piv[0] + c * piv[1]) * 3 / k), Image.BICUBIC); S.paste(big.resize((w, h), Image.LANCZOS), (box[0] * 3, box[1] * 3))
put('fem', *P['fem'], 180, (0, 0, 230, 60), (215, 30)); put('tib', *P['tib'], 0, (0, 60, 200, 60), (18, 30)); a, b = P['foot']; d = [a[0] - b[0], a[1] - b[1]]; put('foot', b, a, 180, (0, 120, 80, 150), (28, 112)); put('pat', P['fem'][0], P['fem'][1], 180, (100, 120, 50, 40), (25, 32))
S.save(os.path.join(H, '..', '..', 'assets', 'muscles', 'th_b.webp'), quality=88, method=6); print({k: round(math.dist(*P[k]) * Z / 3, 1) for k in ('fem', 'tib')})
