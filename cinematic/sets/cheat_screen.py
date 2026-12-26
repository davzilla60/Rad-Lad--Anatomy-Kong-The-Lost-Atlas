"""Jasper's floating screen in "The Nerve Gate": a page of made-up cheat codes. None of them does anything.
python cheat_screen.py  ->  cheat_tex/screen.png (and screen_on.png, with the banana line picked out)"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1920, 1200
ROWS = [('INFINITE HEARTS', 'jump 400 times, then say please'), ('SKIP ANY BOSS', 'stand very still for 9 hours'), ('GIANT HEAD MODE', 'hold UP, DOWN and your breath'),
        ('UNLOCK ALL BONES', 'type 206 backwards, in the dark'), ('SECRET LEVEL', 'rub the screen with a banana'), ('FREE SNACKS', 'press B for biscuit')]
F = lambda n, s: ImageFont.truetype(f'C:/Windows/Fonts/{n}', s)


def page(hot):
    im = Image.new('RGB', (W, H), '#04202a')
    d = ImageDraw.Draw(im)
    for y in range(0, H, 6):
        d.line((0, y, W, y), fill='#06303b')
    d.rounded_rectangle((16, 16, W - 16, H - 16), 38, outline='#59f0e2', width=8)
    d.rounded_rectangle((16, 16, W - 16, 196), 38, fill='#0d5964', outline='#59f0e2', width=8)
    d.text((80, 106), '100% REAL CHEAT CODES', font=F('consolab.ttf', 106), fill='#ffe07a', anchor='lm')
    for i, c in enumerate(('#ff7a6a', '#ffd05a', '#7af08a')):
        d.ellipse((W - 250 + i * 66, 84, W - 206 + i * 66, 128), fill=c)
    y = 262
    for i, (a, b) in enumerate(ROWS):
        on = hot and i == 4
        if on:
            d.rounded_rectangle((52, y - 18, W - 52, y + 120), 20, fill='#ffd45e')
        d.text((86, y + 22), a, font=F('consolab.ttf', 62), fill='#3a2400' if on else '#8dfff2', anchor='lm')
        d.text((86, y + 84), b, font=F('consolab.ttf' if on else 'consola.ttf', 54), fill='#3a2400' if on else '#d8fffa', anchor='lm')
        y += 139
    d.text((86, H - 72), 'Reviews: "Did not work." "Did not work." "Sticky."', font=F('consola.ttf', 46), fill='#ff9d8c', anchor='lm')
    g = im.filter(ImageFilter.GaussianBlur(9))
    return Image.blend(im, Image.composite(g, im, Image.new('L', (W, H), 120)), .3)


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'cheat_tex'), exist_ok=True)
    page(False).save(os.path.join(HERE, 'cheat_tex', 'screen.png'))
    page(True).save(os.path.join(HERE, 'cheat_tex', 'screen_on.png'))
