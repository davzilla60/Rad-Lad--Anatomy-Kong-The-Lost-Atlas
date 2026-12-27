"""Lays out "The Plexus Gate" on its voices (plexus_gate_gen.py): python plexus_gate_mix.py

  plexus_schedule.json, plexus_lipsync.json, plexus_out/voice_pg.wav, ../anim/timing_pg.json (subtitles for the game; "loop" is the
  stretch at the end that repeats while the player makes up their mind)
"""
import json
import os
import re
import subprocess

import numpy as np

import plexus_gate_gen as GG
from mix import decode, level, SR
from visitor_mix import trim

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'plexus_out')
GAP = .4
BEFORE = {0: 12.2,      # the path; the discs light up both sides of the ring, the nerves weave a rim, and it opens
          1: 1.5,       # she looks about
          2: 3.2,       # gold dust; he is there, telling a story to nobody
          3: 1.0,       # he notices
          5: .5, 6: .3, 7: .5,
          8: .9,        # the figure in the gate; the arms' nerves
          9: .8,        # the legs' nerves
          10: .7, 11: .4, 12: .6, 13: .55}
LOOP = 4.0              # seconds at the very end that repeat
TAIL = 2.2 + LOOP


def main():
    rows, takes, sync, t = [], [], [], 0.0
    for n, (who, text, mood) in enumerate(GG.SCENE):
        tid = f'pg_{n:02d}'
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
    B = dict(wake=3.0, notice=5.4, stop=7.4, weave=6.4, woven=9.6, open=9.85, opened=11.3, near=E[0] + .05, near_end=E[0] + 1.4, look=S[1] - .1,
             dust=S[2] - 2.9, form=S[2] - 2.15, formed=S[2] - .95, step=S[2] - .4, tap3=S[2] - .95,
             octopus=word(2, 'octopus'), feel=E[2] + .15, turn=S[3] - .35, club=word(3, 'book'), boss=word(5, 'the plexus'), guard=word(5, 'guardian'),
             figure=word(7, 'the message'), cord=word(7, 'spinal cord'), out=word(7, 'nerves carry'), neck=word(8, 'low in'), c5=word(8, 'five nerve'), plexus=word(8, "that's"),
             arm=word(8, 'it runs'), lumbar=word(9, 'the lumbar'), legs=word(9, 'and those'), figure_end=E[9] + .35, weak=word(10, 'weak'), clever=S[11],
             choice=word(12, "so it's"), reward=word(12, 'but a good'), ask=S[13])
    length = round(E[-1] + TAIL, 3)
    length = round(round(length * 24) / 24, 4)
    B['loop'] = length - LOOP
    mix = np.zeros(int(length * SR) + SR, np.float32)
    for r, x in zip(rows, takes):
        i = int(r['start'] * SR)
        mix[i:i + len(x)] += x
    mix *= .89 / np.abs(mix).max()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', os.path.join(OUT, 'voice_pg.wav')], stdin=subprocess.PIPE)
    p.communicate(mix.tobytes())
    sched = dict(length=length, beats={k: round(v, 3) for k, v in B.items()}, lines=rows)
    tim = dict(fps=24, length=length, loop=round(length - LOOP, 3), captions=[], cues=[], lines=[dict(t0=r['start'], t1=r['end'], who=r['who'], text=r['text']) for r in rows])
    for name, d in (('plexus_lipsync.json', sync), ('plexus_schedule.json', sched), ('../anim/timing_pg.json', tim)):
        with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
            json.dump(d, f, indent=None if 'lipsync' in name else 1)
    print('length', length, sched['beats'])
    for r in rows:
        print(f"{r['start']:6.2f} {r['end']:6.2f} {r['who']:6s} {r['text'][:90]}")


if __name__ == '__main__':
    main()
