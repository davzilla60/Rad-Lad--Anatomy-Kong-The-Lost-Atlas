"""Lays out "The Vault Keeper, part two" on its voices (duel_gen.py): python duel_mix.py

  duel_schedule.json      when each line plays, the beats anim/duel3d.py hangs its action on, and the clock the Keeper bends
  duel_out/voice_dl.wav   every line at its time
  duel_lipsync.json       Katrina's characters and times, for her mouth
  ../anim/timing_dl.json  subtitles and length for the game

Two clocks: t is the film's. u is the world's (Katrina, the bones, the water): 'warp' holds (t, u) pairs; it slows, stops and runs backwards when the Keeper wants it to.
"""
import json
import os
import re
import subprocess

import numpy as np

import duel_gen as DG
from fine_mix import tighten
from mix import SR, decode, level
from muscle_mix import tempo
from vault_mix import masked, phrases
from visitor_mix import trim

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'duel_out')
TEMPO = {'kat': 1.04, 'keeper': 1.05}
MOOD = {n: m for n, (_, _, m) in enumerate(DG.SCENE)}


def main():
    clip, sync0 = {}, {}
    for n, (who, text, mood) in enumerate(DG.SCENE):
        x, cut = trim(level(decode(os.path.join(OUT, f'dl_{n:02d}.mp3'))))
        k = TEMPO[who] if n < 14 else 1.0
        x, to = tighten(x, .55 if who == 'kat' else .75)
        x = tempo(x, k)
        al = json.load(open(os.path.join(OUT, f'dl_{n:02d}.json'), encoding='utf-8'))['alignment']
        sync0[n] = (al['characters'], [to(v - cut) / k for v in al['character_start_times_seconds']], [to(v - cut) / k for v in al['character_end_times_seconds']])
        clip[n] = masked(x) if who == 'keeper' else x
    D = {n: len(x) / SR for n, x in clip.items()}
    S, B = {}, {}
    S[0] = 3.4                                        # the mask, close
    S[1] = S[0] + D[0] + .9
    S[2] = S[1] + D[1] + .7
    B['leave'] = S[2] + D[2] + .5                     # she shrugs, turns, and goes down the stair
    B['halt'] = B['leave'] + 6.0                      # and stops, on the road, her back to the vault
    S[3] = B['halt'] + .5
    B['turn'] = S[3] + D[3] - 1.6                     # round she comes
    B['palm'] = S[3] + D[3] + .5
    B['eyes'] = B['palm'] + 2.6                       # three pairs of lights between the trees
    B['pack'] = B['eyes'] + 2.2                       # out they come
    S[4] = B['pack'] + 5.7                            # through the ferns, onto the road, and up beside her
    S[5] = S[4] + D[4] + 1.0
    S[6] = S[5] + D[5] + 1.0
    E = lambda n: S[n] + D[n]
    B['charge'] = S[6] + .55
    B['leap'] = B['charge'] + 2.1
    B['freeze'] = B['leap'] + .42                     # a wolf hangs in the air
    B['thaw'] = B['freeze'] + 4.0
    B['land'] = B['thaw'] + .45
    B['pair'] = B['land'] + 1.3                       # two at once
    B['ghost'] = B['pair'] + 1.15                     # three of her
    B['crash'] = B['ghost'] + .85
    B['boom'] = B['crash'] + .06                      # and for a moment it all hangs there, flying apart
    B['boomend'] = B['boom'] + 1.6
    B['back'] = B['crash'] + 3.0                      # the first comes again
    B['touch'] = B['back'] + 1.9
    B['heap'] = B['touch'] + 2.9                      # moss, ferns, flowers: a pretty heap of stones
    S[7] = B['heap'] + .6
    S[8] = E(7) + .8
    B['rib1'] = E(8) + .75                            # one, and another; then three; then three more
    B['rib2'] = B['rib1'] + .85
    B['slow'] = B['rib2'] + .55
    B['slowend'] = B['slow'] + 3.0
    B['rib3'] = B['slowend'] + .55
    B['ribend'] = B['rib3'] + 1.7
    B['staff'] = B['ribend'] + .1
    B['run1'] = B['staff'] + 1.0
    B['jump'] = B['run1'] + 1.9
    B['rewind'] = B['jump'] + .50
    B['rewound'] = B['rewind'] + 2.3                  # back down the stair she goes, against her will
    S[9] = B['rewound'] + .35
    B['run2'] = E(9) + .15
    B['melee'] = B['run2'] + 1.8
    B['blows'] = B['melee'] + .1
    B['catch'] = B['blows'] + 5.4                     # she takes hold of the staff, and it is a thousand years old
    B['dust'] = B['catch'] + .7
    B['wave'] = B['dust'] + 1.5                       # a ring of time comes at her: the shield
    B['hit'] = B['wave'] + .55
    B['spine'] = B['hit'] + 1.9                       # the bones of a back rise out of the floor and lock together
    B['locked'] = B['spine'] + 2.6
    B['lash1'] = B['locked'] + .9
    B['lash2'] = B['lash1'] + 1.35
    B['lash3'] = B['lash2'] + 1.35
    B['stop'] = B['lash3'] + .34                      # everything stops
    S[10] = B['stop'] + 2.4
    B['reach'] = E(10) + .2
    B['see'] = B['reach'] + 1.3                       # ribs, all round her feet
    B['start'] = B['see'] + 2.3
    S[11] = B['start'] + .25
    B['cage'] = E(11) - .1
    S[18] = B['cage'] + .25
    B['shut'] = B['cage'] + 1.2
    B['crack'] = B['shut'] + 1.7
    B['calm'] = B['crack'] + 1.6
    S[12] = B['calm'] + .9
    B['birds'] = E(12) + 1.6
    S[13] = B['birds'] + 2.6
    B['lean'] = E(13) + .6
    B['drown'] = E(13) + 1.0                          # she begins to say it, and the water is louder
    B['fade'] = B['drown'] + 2.0
    B['black'] = B['fade'] + 1.7
    length = B['black'] + .8
    # the efforts, on their blows
    S[14] = B['rib1'] - .12
    S[17] = B['jump'] - .55
    S[16] = B['rewind'] + .25
    S[15] = B['blows'] + 3.2
    S[19] = B['rib3'] - .15
    S[20] = B['lash3'] - .55
    clip[19], clip[20] = clip[14], clip[17]
    sync0[19], sync0[20] = sync0[14], sync0[17]
    who = {n: DG.SCENE[n][0] for n in range(19)} | {19: 'kat', 20: 'kat'}
    text = {n: re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', DG.SCENE[n][1])).strip() for n in range(19)} | {19: 'Hah!', 20: 'Hraaah!'}
    mood = MOOD | {19: 'angry', 20: 'angry'}
    order = sorted(S, key=S.get)
    mix = np.zeros(int(length * SR) + SR * 3, np.float32)
    rows, sync = [], []
    for n in order:
        x = clip[n]
        g = 1.0 if n < 14 else .8
        i = int(S[n] * SR)
        mix[i:i + len(x)] += x * g
        rows.append(dict(n=n, who=who[n], mood=mood[n], start=round(S[n], 3), end=round(S[n] + len(x) / SR, 3), text=text[n], effort=n >= 14))
        d = dict(who=who[n], start=rows[-1]['start'], chars=[], t0=[], t1=[])
        if who[n] == 'kat':
            d.update(chars=sync0[n][0], t0=sync0[n][1], t1=sync0[n][2])
        sync.append(d)
    mix *= .89 / np.abs(mix).max()
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', os.path.join(OUT, 'voice_dl.wav')], input=mix[:int(length * SR) + SR // 2].tobytes(), check=True)
    # the world's clock
    W, u, t0 = [(0.0, 0.0)], 0.0, 0.0
    for a, b, r in ((B['freeze'], B['thaw'], 0.0), (B['boom'], B['boomend'], .15), (B['slow'], B['slowend'], .16), (B['rewind'], B['rewound'], -1.05), (B['stop'], B['start'], 0.0)):
        u += a - t0
        W.append((a, u))
        u += (b - a) * r
        W.append((b, u))
        t0 = b
    W.append((length + 10, u + length + 10 - t0))
    B = {k: round(float(v), 3) for k, v in B.items()}
    sched = dict(length=round(length, 3), beats=B, warp=[(round(a, 3), round(b, 3)) for a, b in W], lines=rows)
    tim = dict(fps=24, length=round(length, 3), captions=[], cues=[], lines=[dict(t0=r['start'], t1=r['end'], who='vkeeper' if r['who'] == 'keeper' else r['who'], text=r['text']) for r in rows if not r['effort']])
    for name, d in (('duel_lipsync.json', sync), ('duel_schedule.json', sched), ('../anim/timing_dl.json', tim)):
        with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
            json.dump(d, f, indent=None if 'lipsync' in name else 1)
    print('length', round(length, 2), 'story phrases', phrases(clip[3]))
    for k, v in B.items():
        print(f'{k}={v}', end=' ')
    print()
    for r in rows:
        print(f"{r['n']:2d} {r['start']:6.2f} {r['end']:6.2f} {r['who']:6s} {r['text'][:70]}")


if __name__ == '__main__':
    main()
