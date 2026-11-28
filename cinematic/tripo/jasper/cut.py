"""Cuts Jasper's turnaround views from the concept sheet for Tripo multi-view.

  python cut.py      -> front.png, right_side.png, back.png (1024 px, transparent,
                        same scale and baseline), plus check.png on a checkerboard

The sheet's backdrop is a smooth grey-mauve gradient: each row's backdrop colour is
taken from the crop's outer columns, and pixels close to it that connect to the
crop's border are cleared (so grey hair inside the outline survives).
"""
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SHEET = 'jasper_concept.webp'
# (name, box) on the 1448x1086 sheet; the side view faces image-right = his right side
VIEWS = [('front', (515, 8, 750, 428)), ('right_side', (1000, 8, 1205, 428)), ('back', (1208, 8, 1435, 428))]
TOL = 16.0


def cut(rgb):
    a = rgb.astype(np.float32)
    edge = np.concatenate([a[:, :5], a[:, -5:]], 1)
    bg = np.median(edge, 1)[:, None, :]                      # backdrop colour per row
    d = np.sqrt(((a - bg) ** 2).sum(2))
    near = d < TOL
    lab, _ = ndimage.label(near)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    back = np.isin(lab, list(border))
    # backdrop seen through gaps (between the legs, behind the cane): enclosed, so not
    # border-connected, but a close colour match and a decent size; hair is lighter
    tight, _ = ndimage.label(d < TOL * .8)
    sizes = np.bincount(tight.ravel())
    back |= np.isin(tight, [i for i, s in enumerate(sizes) if i and s > 150])
    # the soft floor shadow below the boots: darker than the backdrop but flat, low in the frame
    h = a.shape[0]
    low = np.zeros_like(back); low[int(h * .93):] = True
    shadow = low & (d < 45) & (a.std(2) < 14)
    back |= shadow
    keep = ~back
    keep = ndimage.binary_opening(keep, iterations=1)
    lab2, n = ndimage.label(keep)                            # drop specks: keep the biggest pieces
    if n:
        sizes = ndimage.sum(keep, lab2, range(1, n + 1))
        keep = np.isin(lab2, [i + 1 for i, s in enumerate(sizes) if s > 200])
    alpha = Image.fromarray((keep * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7))
    return alpha


def main():
    sheet = Image.open(SHEET).convert('RGB')
    crops = []
    for name, box in VIEWS:
        c = sheet.crop(box)
        al = cut(np.asarray(c))
        c = c.convert('RGBA'); c.putalpha(al)
        crops.append((name, c.crop(c.getbbox())))
    H = max(c.height for _, c in crops)
    scale = 900 / H                                          # same scale for all views
    tiles = []
    for name, c in crops:
        c = c.resize((round(c.width * scale), round(c.height * scale)), Image.LANCZOS)
        out = Image.new('RGBA', (1024, 1024), (0, 0, 0, 0))
        out.paste(c, ((1024 - c.width) // 2, 1024 - 62 - c.height), c)   # shared baseline
        out.save(name + '.png')
        tiles.append(out)
    chk = Image.new('RGB', (1024 * len(tiles), 1024))
    sq = np.indices((1024, 1024)).sum(0) // 32 % 2
    board = Image.fromarray(np.where(sq[..., None], 200, 120).repeat(3, 2).astype(np.uint8))
    for i, t in enumerate(tiles):
        b = board.copy(); b.paste(t, (0, 0), t); chk.paste(b, (i * 1024, 0))
    chk.resize((chk.width // 2, 512)).save('check.png')


if __name__ == '__main__':
    main()
