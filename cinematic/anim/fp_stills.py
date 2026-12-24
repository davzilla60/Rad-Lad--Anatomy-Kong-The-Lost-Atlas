"""python fp_stills.py t,t,t...   renders those moments of fineprint3d.py small, in two Blenders, and tiles them (stills_fp/sheet.jpg)."""
import os
import subprocess
import sys

from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
ts = [float(x) for x in sys.argv[1].split(',')]
out = os.path.join(HERE, 'stills_fp')
os.makedirs(out, exist_ok=True)
n = 2 if len(ts) > 3 else 1
ps = []
for i in range(n):
    log = open(os.path.join(out, f'log{i}.txt'), 'w')
    ps.append(subprocess.Popen(['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe', '-b', '--python', os.path.join(HERE, 'fineprint3d.py'), '--', '--who', 'f', '--half', '--samples', '16',
                                '--stills', ','.join(map(str, ts[i::n]))], stdout=log, stderr=subprocess.STDOUT))
[p.wait() for p in ps]
txt = ''.join(open(os.path.join(out, f'log{i}.txt'), errors='ignore').read() for i in range(n))
if 'Traceback' in txt:
    print(txt[txt.index('Traceback'):][:2500])
print([l for l in txt.splitlines() if l.startswith('STILL')][-2:])
cols = 3 if len(ts) > 4 else 2
im = Image.new('RGB', (640 * cols, 360 * -(-len(ts) // cols)))
for i, t in enumerate(ts):
    p = os.path.join(out, f't{t:06.2f}.png')
    if os.path.exists(p):
        a = Image.open(p).convert('RGB').resize((640, 360))
        ImageDraw.Draw(a).text((8, 6), f'{t:.2f}', fill='white', stroke_width=2, stroke_fill='black', font_size=22)
        im.paste(a, (640 * (i % cols), 360 * (i // cols)))
im.save(os.path.join(out, 'sheet.jpg'), quality=88)
