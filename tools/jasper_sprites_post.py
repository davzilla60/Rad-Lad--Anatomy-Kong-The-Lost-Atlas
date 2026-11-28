"""Turns Jasper's Blender renders (cinematic/anim/jasper_sprites/raw) into the game's sprites.

  python tools/jasper_sprites_post.py

Side sprites: one shared crop (so the feet stay on one baseline and frames don't jitter),
scaled 1/4 to the hero sprites' size, with a 1 px ink outline like theirs.
Portraits: the head and shoulders at 160 px for the dialogue bubble.
Writes assets/sprites/jas_walk0..5.png, jas_idle0..1.png, jas_port0..3.png.
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "cinematic" / "anim" / "jasper_sprites" / "raw"
OUT = ROOT / "assets" / "sprites"
INK = (24, 14, 30)


def outline(im):
    a = np.array(im)
    al = a[..., 3] > 96
    grow = al.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        grow |= np.roll(np.roll(al, dy, 0), dx, 1)
    ring = grow & ~al
    a[..., 3] = np.where(al, 255, 0)
    a[ring] = (*INK, 255)
    return Image.fromarray(a)


def main():
    side = [f"walk{i}" for i in range(6)] + ["idle0", "idle1"]
    ims = {n: Image.open(RAW / f"{n}.png").convert("RGBA") for n in side}
    boxes = [im.getbbox() for im in ims.values()]
    x0, y0 = min(b[0] for b in boxes) - 6, min(b[1] for b in boxes) - 6
    x1, y1 = max(b[2] for b in boxes) + 6, max(b[3] for b in boxes) + 2
    for n, im in ims.items():
        c = im.crop((x0, y0, x1, y1))
        c = c.resize((round(c.width / 3.6), round(c.height / 3.6)), Image.LANCZOS)   # a touch bigger than life: he reads at game scale
        rgb = ImageEnhance.Contrast(ImageEnhance.Brightness(c.convert("RGB")).enhance(1.28)).enhance(1.1)
        rgb.putalpha(c.getchannel("A")); c = rgb
        outline(c).save(OUT / f"jas_{n}.png")
    print("side", round((x1 - x0) / 3.6), "x", round((y1 - y0) / 3.6))
    for i in range(4):
        im = Image.open(RAW / f"port{i}.png").convert("RGBA").crop((10, 0, 445, 435))
        im.resize((160, 160), Image.LANCZOS).save(OUT / f"jas_port{i}.png")


if __name__ == "__main__":
    main()
