"""A sheet of stills: python anim/sheet.py <folder> <out.jpg> [cols] [t,t,...]"""
import os, sys
from PIL import Image, ImageDraw
d, out = sys.argv[1:3]
c = int(sys.argv[3]) if len(sys.argv) > 3 else 3
fs = [f't{float(x):06.2f}.png' for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else sorted(f for f in os.listdir(d) if f.endswith('.png'))
w = 1860 // c
h = w * 9 // 16
S = Image.new('RGB', (w * c, h * -(-len(fs) // c)))
for i, f in enumerate(fs):
    im = Image.open(os.path.join(d, f)).convert('RGB').resize((w, h))
    ImageDraw.Draw(im).text((6, 4), f[1:-4], fill='yellow')
    S.paste(im, (i % c * w, i // c * h))
S.save(out, quality=90)
