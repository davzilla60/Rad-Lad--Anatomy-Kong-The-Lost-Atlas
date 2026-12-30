"""Lays out "The Vault Keeper" on its voices (vault_gen.py): python vault_mix.py

  vault_schedule.json         when each line plays, and the beats anim/vault3d.py hangs its action on
  vault_out/voice_vk.wav      every line at its time, the Keeper's from behind the mask
  vault_lipsync.json          Katrina's characters and times, for her mouth
  ../anim/timing_vk.json      subtitles and length for the game
"""
import json
import os
import re
import subprocess

import numpy as np

import vault_gen as VG
from mix import decode, level, SR
from muscle_mix import tempo
from visitor_mix import trim
from fine_mix import tighten

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'vault_out')
BEFORE = {0: 11.0,       # down through the jungle to the vault; she comes up the path
          1: 2.6,        # up the steps, to the door
          2: 2.0,        # nobody
          3: .35, 4: 1.0, 5: .9,
          6: .9, 7: 1.3,
          8: 1.5,        # the carvings go dark
          9: 1.3}
TAIL = 12.5              # the stare
TEMPO = {'kat': 1.04, 'keeper': 1.05}
MASK = 'highpass=f=70,equalizer=f=750:t=q:w=1.1:g=4,equalizer=f=4500:t=q:w=1:g=-4,lowpass=f=9500,aecho=.92:.75:9|17|31:.24|.15|.08'


def masked(x):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', MASK, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def phrases(x, gap=.22):
    """Where each phrase of a take starts and ends (s)."""
    w = int(SR * .02)
    n = len(x) // w
    on = np.sqrt((x[:n * w].reshape(n, w) ** 2).mean(1)) > .012
    out = []
    for i in np.flatnonzero(on):
        if out and i - out[-1][1] <= gap / .02:
            out[-1][1] = i
        else:
            out.append([i, i])
    return [(a * .02, b * .02 + .02) for a, b in out if b - a > 3]


def main():
    rows, takes, sync, t, ph = [], [], [], 0.0, {}
    for n, (who, text, mood) in enumerate(VG.SCENE):
        tid = f'vk_{n:02d}'
        x, cut = trim(level(decode(os.path.join(OUT, tid + '.mp3'))))
        k = TEMPO[who]
        x, to = tighten(x, .5 if who == 'kat' else .75)
        x = tempo(x, k)
        t += BEFORE.get(n, .3)
        ph[n] = [(round(t + a, 2), round(t + b, 2)) for a, b in phrases(x)]
        if who == 'keeper':
            x = masked(x)
        rows.append(dict(n=n, who=who, mood=mood, id=tid, start=round(t, 3), end=round(t + len(x) / SR, 3), text=re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', text)).strip()))
        takes.append(x)
        d = dict(who=who, start=rows[-1]['start'], chars=[], t0=[], t1=[])
        if who == 'kat':
            al = json.load(open(os.path.join(OUT, tid + '.json'), encoding='utf-8'))['alignment']
            d.update(chars=al['characters'], t0=[to(v - cut) / k for v in al['character_start_times_seconds']], t1=[to(v - cut) / k for v in al['character_end_times_seconds']])
        sync.append(d)
        t += len(x) / SR
    S, E = [r['start'] for r in rows], [r['end'] for r in rows]
    said = lambda n, w: S[n] + sync[n]['t0'][''.join(sync[n]['chars']).lower().rfind(w.lower())]
    print('story phrases', ph[6])
    pb = ph[6]
    every = pb[-5:-2]
    B = dict(path=4.2, front=8.6, steps=E[0] + .3, top=E[1] - .3, spin=S[2] + .75, turned=S[2] + 1.5, keeper=S[2] + 1.35, step_out=S[4] - .5, stepped=S[4] + 1.2,
             atlas=pb[1][0], bone=every[0][0], muscle=every[1][0], nerve=every[2][0], all=pb[-2][0], tourist=said(7, 'tourists'), dark=E[7] + .25, plain=said(9, "so i'll"), what=said(9, 'what else'), public=said(9, "what's in"),
             stare=E[9] + .2, hush=E[9] + .9, push=E[9] + 1.6, wait=E[9] + 6.6, last=E[9] + 9.0, black=E[9] + 11.4)
    length = round(E[-1] + TAIL, 3)
    mix = np.zeros(int(length * SR) + SR, np.float32)
    for r, x in zip(rows, takes):
        i = int(r['start'] * SR)
        mix[i:i + len(x)] += x
    mix *= .89 / np.abs(mix).max()
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', os.path.join(OUT, 'voice_vk.wav')], input=mix.tobytes(), check=True)
    sched = dict(length=length, beats={k: round(float(v), 3) for k, v in B.items()}, lines=rows)
    tim = dict(fps=24, length=length, captions=[], cues=[], lines=[dict(t0=r['start'], t1=r['end'], who='vkeeper' if r['who'] == 'keeper' else r['who'], text=r['text']) for r in rows])
    for name, d in (('vault_lipsync.json', sync), ('vault_schedule.json', sched), ('../anim/timing_vk.json', tim)):
        with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
            json.dump(d, f, indent=None if 'lipsync' in name else 1)
    print('length', length, sched['beats'])
    for r in rows:
        print(f"{r['n']:2d} {r['start']:6.2f} {r['end']:6.2f} {r['who']:6s} {r['text'][:70]}")


if __name__ == '__main__':
    main()
