"""Draws the signs cut into the vault's stones: sets/vault_gate_tex/*.png (white is cut away).   python sets/vault_gate_paint.py"""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'vault_gate_tex')


def carvings():
    """The pictures cut into the stones: vault_gate_tex/*.png (white is cut away)."""
    os.makedirs(TEX, exist_ok=True)
    n = 1024

    def save(name, draw):
        im = Image.new('L', (n, n), 0)
        d = ImageDraw.Draw(im)
        draw(im, d)
        im.filter(ImageFilter.GaussianBlur(3)).resize((512, 512), Image.LANCZOS).save(os.path.join(TEX, name + '.png'))

    def frame(d):
        d.rounded_rectangle((70, 70, n - 70, n - 70), 60, outline=255, width=22)

    def bone(im, d):
        frame(d)
        q = Image.new('L', (n, n), 0)
        e = ImageDraw.Draw(q)
        e.polygon([(455, 300), (569, 300), (548, 512), (569, 724), (455, 724), (476, 512)], fill=255)
        for y in (268, 756):
            for x in (430, 594):
                e.ellipse((x - 88, y - 82, x + 88, y + 82), fill=255)
        im.paste(255, (0, 0), q.rotate(-38, Image.BICUBIC))

    def muscle(im, d):
        frame(d)
        q = Image.new('L', (n, n), 0)
        e = ImageDraw.Draw(q)
        ys = np.linspace(170, 854, 60)
        w = lambda y: 26 + 150 * math.sin(math.pi * (y - 170) / 684) ** 1.7
        e.polygon([(512 - w(y), y) for y in ys] + [(512 + w(y), y) for y in ys[::-1]], fill=255)
        for k in np.linspace(-.72, .72, 6):                                               # its fibres stand proud
            e.line([(512 + k * w(y), y) for y in ys[6:-6]], fill=0, width=13)
        im.paste(255, (0, 0), q.rotate(-32, Image.BICUBIC))

    def nerve(im, d):
        frame(d)

        def go(x, y, a, L, wd, dep):
            x1, y1 = x + L * math.cos(a), y + L * math.sin(a)
            m = ((x + x1) / 2 + 14 * math.sin(a * 5), (y + y1) / 2 + 14 * math.cos(a * 4))
            d.line([(x, y), m, (x1, y1)], fill=255, width=int(wd), joint='curve')
            d.ellipse((x1 - wd / 2, y1 - wd / 2, x1 + wd / 2, y1 + wd / 2), fill=255)
            if dep:
                for s in (-.45, .42):
                    go(x1, y1, a + s, L * .76, wd * .66, dep - 1)
        go(512, 900, -math.pi / 2, 215, 62, 4)

    def simple(k):
        def f(im, d):
            r = random.Random(k)
            frame(d)
            w = 34
            if k == 0:                                                                     # an eye
                d.arc((200, 300, 824, 860), 205, 335, fill=255, width=w)
                d.arc((200, 164, 824, 724), 25, 155, fill=255, width=w)
                d.ellipse((430, 430, 594, 594), fill=255)
            elif k == 1:                                                                   # a row of vertebrae
                for i in range(5):
                    y = 250 + i * 130
                    d.rounded_rectangle((400, y - 44, 624, y + 44), 26, fill=255)
                    d.line((300, y, 724, y), fill=255, width=22)
            elif k == 2:                                                                   # ribs
                d.line((512, 210, 512, 800), fill=255, width=w)
                for i in range(4):
                    y = 260 + i * 120
                    d.arc((250, y, 510, y + 200), 180, 300, fill=255, width=26)
                    d.arc((514, y, 774, y + 200), 240, 360, fill=255, width=26)
            elif k == 3:                                                                   # a tooth
                d.polygon([(330, 300), (512, 350), (694, 300), (720, 500), (640, 790), (560, 620), (464, 620), (384, 790), (304, 500)], fill=255)
            elif k == 4:                                                                   # an ear
                d.arc((300, 200, 724, 700), 150, 400, fill=255, width=w)
                d.arc((400, 310, 640, 620), 160, 420, fill=255, width=w)
                d.line((410, 640, 470, 820), fill=255, width=w)
            elif k == 5:                                                                   # a hand
                d.rounded_rectangle((370, 520, 654, 810), 60, fill=255)
                for i, (x, y) in enumerate(((395, 280), (470, 220), (548, 230), (626, 300))):
                    d.line((x, 560, x, y), fill=255, width=50)
                d.line((380, 700, 262, 560), fill=255, width=50)
            elif k == 6:                                                                   # lungs
                d.line((512, 200, 512, 420), fill=255, width=w)
                d.pieslice((230, 330, 640, 1000), 180, 270, fill=255)
                d.pieslice((384, 330, 794, 1000), 270, 360, fill=255)
            else:                                                                          # a skull
                d.ellipse((280, 200, 744, 660), fill=255)
                d.rounded_rectangle((400, 600, 624, 810), 30, fill=255)
                for x in (400, 624):
                    d.ellipse((x - 62, 400, x + 62, 524), fill=0)
                for x in (456, 512, 568):
                    d.line((x, 690, x, 810), fill=0, width=14)
        return f
    save('bone', bone)
    save('muscle', muscle)
    save('nerve', nerve)
    for k in range(8):
        save(f'glyph{k}', simple(k))
    # the band round the door: small square signs in a row
    w, h = 4096, 256
    im = Image.new('L', (w, h), 0)
    d = ImageDraw.Draw(im)
    d.line((0, 16, w, 16), fill=255, width=10)
    d.line((0, h - 16, w, h - 16), fill=255, width=10)
    r = random.Random(5)
    for i in range(32):
        x = i * 128 + 64
        k = r.randrange(6)
        b = (x - 40, 88 - 20, x + 40, 168 + 20)
        if k == 0:
            d.arc(b, 0, 300, fill=255, width=13)
            d.ellipse((x - 12, 116, x + 12, 140), fill=255)
        elif k == 1:
            d.line([(x - 40, 70), (x, 185), (x + 40, 70)], fill=255, width=13)
            d.line((x, 70, x, 185), fill=255, width=11)
        elif k == 2:
            for y in (76, 110, 146, 180):
                d.line((x - 38, y, x + 38, y), fill=255, width=12)
        elif k == 3:
            d.rectangle(b, outline=255, width=12)
            d.ellipse((x - 16, 112, x + 16, 144), fill=255)
        elif k == 4:
            d.line([(x - 40, 186), (x - 40, 80), (x + 36, 80), (x + 36, 150), (x - 6, 150), (x - 6, 116)], fill=255, width=12)
        else:
            d.ellipse((x - 40, 72, x + 6, 126), outline=255, width=12)
            d.line((x - 10, 118, x + 38, 184), fill=255, width=13)
        d.line((x + 64, 40, x + 64, h - 40), fill=150, width=6)
    im.filter(ImageFilter.GaussianBlur(1.6)).save(os.path.join(TEX, 'band.png'))


if __name__ == '__main__':
    carvings()
