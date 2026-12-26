"""The Wild Warden's expressions, drawn as pictures laid over his face from the front (x -.192 to .208, height .55 to .95).  python faces.py <raw folder>"""
import sys
from PIL import Image, ImageDraw, ImageFilter
S = 1024; q = lambda x, z: ((x - .008) / .4 * S + S / 2, S - (z - .55) / .4 * S)
FUR, DK, INK, MOUTH, TEETH, TONGUE = (216, 98, 44, 255), (160, 62, 28, 255), (38, 20, 22, 255), (92, 20, 26, 255), (250, 244, 230, 255), (206, 92, 88, 255)
EYES = ((-.072, .747), (.088, .747)); RX, RZ = .034, .036
def lid(d, k):                                        # k: shut, or how the lid slants down to the nose
    for i, (x, z) in enumerate(EYES):
        s = 1 if i == 0 else -1; a, b = q(x - RX, z + RZ), q(x + RX, z - RZ)
        if k == 'shut': d.ellipse((*a, *b), fill=FUR); p, r = q(x - RX + .004, z + .020), q(x + RX - .004, z - .026); d.arc((*p, *r), 15, 165, fill=INK, width=14)
        elif k == 'ouch':
            d.ellipse((*a, *b), fill=FUR); m = .020
            d.line([q(x - s * m, z + m), q(x + s * m, z), q(x - s * m, z - m)], fill=INK, width=16, joint='curve')
        else:                                         # a cross brow, low by the nose
            o, n = q(x - s * .046, z + .040), q(x + s * .040, z + .002); d.polygon([o, n, q(x + s * .040, z + .046), q(x - s * .010, z + .060)], fill=FUR); d.line([o, n], fill=INK, width=20)
def mouth(d, w, h):
    x, z = .008, .655; a, b = q(x - w, z + .010), q(x + w, z - h); d.rounded_rectangle((*a, *b), 40, fill=MOUTH, outline=INK, width=8); d.ellipse((*q(x - w * .6, z - h * .55), *q(x + w * .6, z - h * 1.15)), fill=TONGUE)
    d.rounded_rectangle((*a, *q(x + w, z - h)), 40, outline=INK, width=8); d.rectangle((*q(x - .013, z + .009), *q(x + .013, z - .012)), fill=TEETH)
for k in ('calm', 'shut', 'angry', 'shout', 'ouch'):
    im = Image.new('RGBA', (S, S), (*FUR[:3], 0)); d = ImageDraw.Draw(im)
    if k != 'calm': lid(d, {'shout': 'angry'}.get(k, k))
    if k == 'shout': mouth(d, .034, .050)
    if k == 'ouch': mouth(d, .018, .022)
    im.filter(ImageFilter.GaussianBlur(1.2)).save(f'{sys.argv[1]}/face_{k}.png')
