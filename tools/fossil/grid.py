"""grid.py <image> <x0,y0,x1,y1> <zoom> <out> [films.json key=bone ...]: an enlargement with a pixel grid (in the image's own pixels) for placing outlines."""
import json, sys
from PIL import Image, ImageDraw, ImageOps
src, box, z, out = sys.argv[1], [int(v) for v in sys.argv[2].split(',')], float(sys.argv[3]), sys.argv[4]
im = Image.open(src).convert('L').crop(box)
im = ImageOps.autocontrast(im.resize((int(im.width*z), int(im.height*z)), Image.LANCZOS), cutoff=.5).convert('RGB')
d = ImageDraw.Draw(im)
st = 20 if z >= 2 else 50
for x in range(box[0]//st*st+st, box[2], st):
    X = (x-box[0])*z; d.line((X, 0, X, im.height), fill=(70, 110, 160) if x % 100 else (200, 120, 60)); d.text((X+2, 1), str(x), fill='yellow')
for y in range(box[1]//st*st+st, box[3], st):
    Y = (y-box[1])*z; d.line((0, Y, im.width, Y), fill=(70, 110, 160) if y % 100 else (200, 120, 60)); d.text((1, Y+1), str(y), fill='yellow')
F = json.load(open('assets/xray/films.json'))
for a in sys.argv[5:]:
    k, b = a.split('=')
    P = F[k]['bones'][b]
    for r in (P if isinstance(P[0][0], list) else [P]):
        d.line([((x-box[0])*z, (y-box[1])*z) for x, y in r+r[:1]], fill=(255, 80, 80), width=2)
im.save(out)
