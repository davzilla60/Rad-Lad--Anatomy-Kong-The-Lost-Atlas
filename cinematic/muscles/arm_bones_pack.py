"""turn/bones/*.png (arm_bones.py) -> assets/muscles/arm_b.webp, 720 x 3270 at 3 px per game px (470 game px to the metre).
humerus at 0,0 (60 x 190, elbow at 30,168, shoulder up); radius and ulna at 60,0 (150 x 50, elbow at 20,25, wrist along +x, palm up);
hand at 60,50 (110 x 70, wrist at 12,45); nine frames of the forearm turning from palm up to palm down at 0,190 (240 x 100 each, elbow at 20,55)."""
import json, math, os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'turn', 'bones'); P = json.load(open(os.path.join(D, 'pts.json'))); Z = 470 * 3 * .62 / 1500
S = Image.new('RGBA', (720, 3270))
def put(n, a, b, want, box, piv, ref=None):       # turn so that a->b (or ref's a->b) points along want (degrees, y down), with a at piv
    im = Image.open(os.path.join(D, n + '.png')).convert('RGBA'); (x0, y0), (x1, y1) = ref or (a, b); t = math.radians(want) - math.atan2(y1 - y0, x1 - x0); c, s = math.cos(t) * Z, math.sin(t) * Z; w, h = box[2] * 3, box[3] * 3; k = Z * Z
    big = im.transform((w * 2, h * 2), Image.AFFINE, (c / k / 2, s / k / 2, a[0] - (c * piv[0] + s * piv[1]) * 3 / k, -s / k / 2, c / k / 2, a[1] - (-s * piv[0] + c * piv[1]) * 3 / k), Image.BICUBIC); S.paste(big.resize((w, h), Image.LANCZOS), (box[0] * 3, box[1] * 3))
put('hum', *P['hum'], -90, (0, 0, 60, 190), (30, 168)); put('fore', *P['fore'], 0, (60, 0, 150, 50), (20, 25)); put('hand', *P['hand'], 0, (60, 50, 110, 70), (12, 45), P['fore'])
for i in range(9): put(f'roll{i}', *P['roll%d' % i], 0, (0, 190 + i * 100, 240, 100), (20, 55))
S.save(os.path.join(H, '..', '..', 'assets', 'muscles', 'arm_b.webp'), quality=88, method=6); print({k: round(math.dist(*P[k]) * Z / 3, 1) for k in ('hum', 'fore', 'hand')})
b = Image.new('RGB', (720, 1200), (70, 60, 110)); b.paste(S.crop((0, 0, 720, 1200)), (0, 0), S.crop((0, 0, 720, 1200))); t = Image.new('RGB', (1440, 1200), (70, 60, 110)); t.paste(b, (0, 0)); q = S.crop((0, 1290, 720, 2490)); t.paste(q, (720, 0), q); t.save('C:/Users/davzi/AppData/Local/Temp/claude/s/465203873701/scratchpad/b.png')
