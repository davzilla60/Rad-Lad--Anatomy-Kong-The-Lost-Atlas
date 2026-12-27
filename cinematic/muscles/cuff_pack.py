"""Packs cuff.py's renders for the game: assets/muscles/cuff_turn.webp (24 frames, 6 x 4), cuff_hl.webp (8 views, 4 x 2) and the two scenery views."""
import os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); T = os.path.join(HERE, 'turn', 'cuff'); O = os.path.join(HERE, '..', '..', 'assets', 'muscles')
def sheet(names, cols, s, f):
    c = Image.new('RGBA', (cols * s, -(-len(names) // cols) * s))
    for i, n in enumerate(names): c.paste(Image.open(os.path.join(T, n + '.png')).resize((s, s), Image.LANCZOS), (i % cols * s, i // cols * s))
    c.save(os.path.join(O, f), quality=84); print(f, c.size, os.path.getsize(os.path.join(O, f)) // 1024, 'KB')
sheet([f'all_{n:02d}' for n in range(24)], 6, 240, 'cuff_turn.webp')
sheet(['hl_' + k for k in ('ss', 'is', 'tm', 'sc', 'min', 'maj', 'both', 'bothf')], 4, 320, 'cuff_hl.webp')
# the scenery fades out at the edges, where the collar bone and the arm run off the picture
c = Image.new('RGBA', (1240, 620)); r = np.clip(np.minimum(np.arange(620), np.arange(620)[::-1]) / 110, 0, 1) ** 1.2
for i, n in enumerate(('big_back', 'big_front')):
    a = np.asarray(Image.open(os.path.join(T, n + '.png')).resize((620, 620), Image.LANCZOS)).astype(float); a[..., 3] *= r[None, :] * np.minimum(1, r[:, None] * 1.4); c.paste(Image.fromarray(a.astype('uint8')), (i * 620, 0))
c.save(os.path.join(O, 'cuff_big.webp'), quality=84)
