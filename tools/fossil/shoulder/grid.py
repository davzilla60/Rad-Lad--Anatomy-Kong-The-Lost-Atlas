"""A big grid over one cut, for tracing by eye:  python grid.py s0119 1 9 out.png"""
import sys, numpy as np
from PIL import Image, ImageDraw
from slices import cut
def grid(s, k, i, out, w=1200, st=100):
    a = np.asarray(cut(s, k, i, w)); im = Image.fromarray(a.astype('uint8')).convert('RGB'); d = ImageDraw.Draw(im)
    for x in range(0, im.width, st): d.line([(x, 0), (x, im.height)], fill=(0, 110, 150)); d.text((x + 2, 1), str(x), fill=(255, 220, 0))
    for y in range(0, im.height, st): d.line([(0, y), (im.width, y)], fill=(0, 110, 150)); d.text((1, y + 1), str(y), fill=(255, 220, 0))
    im.save(out); print(out, im.size)
if __name__ == '__main__': grid(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
