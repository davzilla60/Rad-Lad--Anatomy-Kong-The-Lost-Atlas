"""Raw 3D frames (pose3d.py) -> assets/sprites/pk_*.png with the game's ink outline.   python tools/muscle/plexus/post3d.py <raw folder>"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageChops
INK = (20, 16, 36)
def small(im, w, h):
    a = np.asarray(im.convert('RGBA'), float); a[..., :3] *= a[..., 3:] / 255
    a = np.asarray(Image.fromarray(a.clip(0, 255).astype('uint8'), 'RGBA').resize((w, h), Image.LANCZOS), float); al = a[..., 3:]
    rgb = Image.fromarray(np.where(al > 8, a[..., :3] * 255 / np.maximum(al, 1), 0).clip(0, 255).astype('uint8'), 'RGB')
    rgb = ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(rgb).enhance(1.12)).enhance(1.08)).enhance(1.1).filter(ImageFilter.UnsharpMask(1, 70, 0))
    return rgb, Image.fromarray((al[..., 0] > 110).astype('uint8') * 255)
def ink(rgb, m):
    g = m
    for d in ((1, 0), (-1, 0), (0, 1), (0, -1)): g = ImageChops.lighter(g, ImageChops.offset(m, *d))
    o = Image.new('RGBA', m.size, (0, 0, 0, 0)); o.paste((*INK, 255), mask=g); o.paste(rgb, mask=m); return o
def save(im, name, n=96): q = im.quantize(n, method=Image.Quantize.FASTOCTREE, dither=0); q.save(f'assets/sprites/pk_{name}.png', optimize=True)
for f in sorted(glob.glob(sys.argv[1] + '/*.png')):
    k = os.path.basename(f)[:-4]
    if k.startswith('face_'): continue
    im = Image.open(f)
    if k != 'port': o = ink(*small(im, 396, 432)); b = o.getbbox(); print(k, b, 'CUT' if b[0] < 1 or b[1] < 1 or b[2] > 395 or b[3] > 431 else ''); save(o, k); continue
    rgb, m = small(im, 96, 96); bg = Image.new('RGB', (96, 96)); d = ImageDraw.Draw(bg)
    for y in range(96): d.line((0, y, 96, y), fill=(int(20 + y * .15), int(30 + y * .3), int(62 + y * .4)))
    s = ink(rgb, m); bg.paste(s, (0, 0), s); save(bg.convert('RGBA'), k)
