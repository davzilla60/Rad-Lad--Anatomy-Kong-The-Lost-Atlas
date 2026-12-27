"""python render_pg.py draft|full   renders plexus3d.py's frames in two Blenders. Frames already there are kept, the missing
ones are shared out evenly, and if a Blender dies (the computer slept, say) it starts again from where it stopped."""
import os
import subprocess
import sys
import time
HERE = os.path.dirname(os.path.abspath(__file__))
BLENDER = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
import json
FRAMES = round(json.load(open(os.path.join(HERE, '..', 'voice', 'plexus_schedule.json')))['length'] * 24)
draft = sys.argv[1] == 'draft'
OUT, STEP = ('frames_pg_draft', 2) if draft else ('frames_pg', 1)
extra = ['--half', '--samples', '16'] if draft else []


def missing():
    return [f for f in range(0, FRAMES, STEP) if not os.path.exists(os.path.join(HERE, OUT, f'f{f:04d}.png'))]


def spans(fs):
    out = []
    for f in fs:
        if out and f == out[-1][1] + STEP:
            out[-1][1] = f
        else:
            out.append([f, f])
    return ','.join(f'{a}-{b}' for a, b in out)


stuck = 0
while (fs := missing()) and stuck < 3:
    print(time.strftime('%H:%M'), len(fs), 'to go', flush=True)
    h = (len(fs) + 1) // 2
    ps = [subprocess.Popen([BLENDER, '-b', '--python', os.path.join(HERE, 'plexus3d.py'), '--', '--who', 'f', '--frames', spans(p), '--step', str(STEP), '--out', OUT, *extra],
                           stdout=open(os.path.join(HERE, 'stills_pg', f'render{i}.txt'), 'w'), stderr=subprocess.STDOUT) for i, p in enumerate((fs[:h], fs[h:])) if p]
    [p.wait() for p in ps]
    stuck = stuck + 1 if len(missing()) == len(fs) else 0
    time.sleep(5)
sys.exit(bool(missing()))
