"""Lays out "The Nerve Gate" on its voices (gate_gen.py): python gate_mix.py

  gate_schedule.json, gate_lipsync.json, gate_out/voice_ng.wav, ../anim/timing_ng.json (subtitles for the game; "loop" is the
  stretch at the end that repeats while the player makes up their mind)
"""
import json
import os
import re
import subprocess

import numpy as np

import gate_gen as GG
from mix import decode, level, SR
from visitor_mix import trim

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'gate_out')
GAP = .4
BEFORE = {0: 11.6,      # the path; twelve lights wake in the wall, weave a ring, and it opens
          1: 1.9,       # she goes closer; looks about
          2: 3.5,       # gold dust; he is there with his back to her, reading
          3: .95,       # he feels her looking
          4: 1.1,       # the screen folds away
          6: .25, 7: .55, 8: .5,
          9: 2.0,       # the nerves put out their branches
          11: .55}
LOOP = 4.0              # seconds at the very end that repeat
TAIL = 2.2 + LOOP


def main():
    rows, takes, sync, t = [], [], [], 0.0
    for n, (who, text, mood) in enumerate(GG.SCENE):
        tid = f'ng_{n:02d}'
        x, cut = trim(level(decode(os.path.join(OUT, tid + '.mp3'))))
        t += BEFORE.get(n, GAP)
        rows.append(dict(n=n, who=who, mood=mood, id=tid, start=round(t, 3), end=round(t + len(x) / SR, 3),
                         text=re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', text)).strip()))
        takes.append(x)
        with open(os.path.join(OUT, tid + '.json'), encoding='utf-8') as f:
            al = json.load(f)['alignment']
        sync.append(dict(who=who, start=rows[-1]['start'], chars=al['characters'], t0=[v - cut for v in al['character_start_times_seconds']],
                         t1=[v - cut for v in al['character_end_times_seconds']]))
        t += len(x) / SR

    def word(n, w):
        s = ''.join(sync[n]['chars']).lower()
        return rows[n]['start'] + sync[n]['t0'][s.rindex(w)]
    S, E = [r['start'] for r in rows], [r['end'] for r in rows]
    B = dict(wake=3.4, notice=5.0, stop=6.9, weave=5.6, woven=8.9, open=9.15, opened=10.6, near=E[0] + .1, near_end=E[0] + 1.7, look=S[1] - .3,
             dust=S[2] - 3.1, form=S[2] - 2.35, formed=S[2] - 1.15, step=S[2] - .6, tap3=S[2] - 1.15, screen=S[2] - 1.5,
             banana=word(2, 'rub'), ridiculous=word(2, 'ridiculous'), feel=S[3] - .5, turn=S[3] - .1, wave=S[4] - 1.35, closed=S[4] - .7,
             boss=word(5, 'this one'), nerves=word(8, 'nerves come'), branch=word(8, 'nerves come') - .1, branch_end=S[9] + 1.2,
             reward=word(10, 'but there'), ask=S[11])
    length = round(E[-1] + TAIL, 3)
    length = round(round(length * 24) / 24, 4)
    B['loop'] = length - LOOP
    mix = np.zeros(int(length * SR) + SR, np.float32)
    for r, x in zip(rows, takes):
        i = int(r['start'] * SR)
        mix[i:i + len(x)] += x
    mix *= .89 / np.abs(mix).max()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', os.path.join(OUT, 'voice_ng.wav')], stdin=subprocess.PIPE)
    p.communicate(mix.tobytes())
    sched = dict(length=length, beats={k: round(v, 3) for k, v in B.items()}, lines=rows)
    tim = dict(fps=24, length=length, loop=round(length - LOOP, 3), captions=[], cues=[], lines=[dict(t0=r['start'], t1=r['end'], who=r['who'], text=r['text']) for r in rows])
    for name, d in (('gate_lipsync.json', sync), ('gate_schedule.json', sched), ('../anim/timing_ng.json', tim)):
        with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
            json.dump(d, f, indent=None if 'lipsync' in name else 1)
    print('length', length, sched['beats'])
    for r in rows:
        print(f"{r['start']:6.2f} {r['end']:6.2f} {r['who']:6s} {r['text'][:90]}")


if __name__ == '__main__':
    main()
