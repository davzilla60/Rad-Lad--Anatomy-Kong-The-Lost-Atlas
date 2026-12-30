"""Puts the look_*.png pictures on one sheet."""
import glob, os
from PIL import Image
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stills_dl'))
im = [Image.open(f'look_{n}.png').convert('RGB').resize((800, 450)) for n in ('pack', 'palm', 'snarl', 'whip', 'blades') if os.path.exists(f'look_{n}.png')]
o = Image.new('RGB', (1600, 1350))
for i, a in enumerate(im):
    o.paste(a, (i % 2 * 800, i // 2 * 450))
o.save('look_sheet.jpg', quality=90)
