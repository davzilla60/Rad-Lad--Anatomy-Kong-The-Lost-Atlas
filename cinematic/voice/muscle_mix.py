"""Lays out the World 2 opening film on its voices (muscle_gen.py): python muscle_mix.py

  muscle_schedule.json        when each line plays, the beats anim/muscle3d.py hangs its action on, and when each word on the board is said
  muscle_out/voice_m1.wav     every line at its time
  muscle_lipsync.json         each line's characters and times, for the mouths
  ../anim/timing_m1.json      subtitles and length for the game
"""
import json
import os
import re
import subprocess

import numpy as np

import muscle_gen as MG
from mix import decode, level, SR
from visitor_mix import trim

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'muscle_out')
GAP = .35
BEFORE = {0: 15.6,       # the world; she comes through the Tendon Gate and looks; tap, tap, tap behind her
          4: .5, 5: .9, 6: .7, 7: .45,
          10: 3.3,       # two taps; the board pops up and unfolds; he steps aside
          11: .12, 12: .05,
          13: -.25, 14: -.55, 15: -.35,        # they talk over each other
          16: 1.7,       # he stops, looks at the board, and back at her
          17: 3.7,       # a flick of the stick: it rolls up, shrinks and pops
          18: .15, 19: .3}
TEMPO = {8: 1.07, 10: 1.08, 11: 1.16, 12: 1.22, 14: 1.12}      # his patter runs away with him
TAIL = 5.2
WORDS = {10: ['maximus', 'Minimus', 'Medialis', 'Lateralis'], 11: ['Rectus', 'Longus', 'Brevis', 'biceps', 'triceps', 'flexor', 'extensor'],
         12: ['sternocleidomastoid', 'attachments'], 14: ['fibre orientation', 'origin', 'insertion']}


def tempo(x, k):
    if k == 1:
        return x
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k}', '-f', 'f32le', '-'],
                       input=x.astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def main():
    rows, takes, sync, words, t = [], [], [], {}, 0.0
    for n, (who, text, mood) in enumerate(MG.SCENE):
        tid, k = f'm1_{n:02d}', TEMPO.get(n, 1)
        x, cut = trim(tempo(level(decode(os.path.join(OUT, tid + '.mp3'))), k))
        t += BEFORE.get(n, GAP)
        rows.append(dict(n=n, who=who, mood=mood, id=tid, start=round(t, 3), end=round(t + len(x) / SR, 3),
                         text=re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', text)).strip()))
        takes.append(x)
        with open(os.path.join(OUT, tid + '.json'), encoding='utf-8') as f:
            al = json.load(f)['alignment']
        t0 = [v / k - cut for v in al['character_start_times_seconds']]
        sync.append(dict(who=who, start=rows[-1]['start'], chars=al['characters'], t0=t0, t1=[v / k - cut for v in al['character_end_times_seconds']]))
        s = ''.join(al['characters'])
        for w in WORDS.get(n, ()):
            i = s.lower().rfind(w.lower())
            assert i >= 0, (w, s)
            words[w.lower()] = round(t + t0[i], 3)
        t += len(x) / SR
    S, E = [r['start'] for r in rows], [r['end'] for r in rows]
    B = dict(gate=5.6, awe=10.9, stop=11.7, tap1=S[0] - 2.9, tap2=S[0] - 2.0, tap3=S[0] - .6, turn=S[0] - 2.75, dust=S[0] - 2.85, form=S[0] - 1.85, formed=S[0] - .8, step=S[0] - .25, jin=S[0] - .6, jstop=E[0] + .9,
             confide=E[4] - 6.2, look=S[5] - .4, sweep=S[6] - .1, bridge=S[6] + .55, sweep_end=S[6] + 3.6,
             knock1=S[10] - 2.75, knock2=S[10] - 2.35, pop=S[10] - 2.3, unfold=S[10] - 1.75, open=S[10] - 1.05, aside=S[10] - 1.2, aside_end=S[10] + .6,
             panel=words['attachments'] - .5, stop_talk=E[15] - .15, look_board=E[15] + .3, look_back=S[16] + 1.5,
             flick=S[17] - 3.0, roll=S[17] - 2.85, rolled=S[17] - 1.35, gone=S[17] - .75,
             go=E[17] - 1.5, side=S[19] - .15, walk_end=E[19] + 2.4, title=E[19] + .35)
    length = round(E[-1] + TAIL, 3)
    mix = np.zeros(int(length * SR) + SR, np.float32)
    for r, x in zip(rows, takes):
        i = int(r['start'] * SR)
        mix[i:i + len(x)] += x
    mix *= .89 / np.abs(mix).max()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', os.path.join(OUT, 'voice_m1.wav')], stdin=subprocess.PIPE)
    p.communicate(mix.tobytes())
    sched = dict(length=length, beats={k: round(v, 3) for k, v in B.items()}, words=words, lines=rows)
    tim = dict(fps=24, length=length, captions=[], cues=[], lines=[dict(t0=r['start'], t1=r['end'], who=r['who'], text=r['text']) for r in rows])
    for name, d in (('muscle_lipsync.json', sync), ('muscle_schedule.json', sched), ('../anim/timing_m1.json', tim)):
        with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
            json.dump(d, f, indent=None if 'lipsync' in name else 1)
    print('length', length, sched['beats'], words)
    for r in rows:
        print(f"{r['start']:6.2f} {r['end']:6.2f} {r['who']:6s} {r['text'][:80]}")


if __name__ == '__main__':
    main()
