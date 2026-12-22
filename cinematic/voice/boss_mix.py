"""Lays out one Level 10 film on its voices (boss_gen.py) and builds its audio track and timing.

  python boss_mix.py 1            act 1, "The end of the road"

  boss<act>_schedule.json   when each line plays and the beats anim/boss3d.py hangs its action on
  boss_out/voice_b<act>.wav every line at its time, with the big skull's echo
  boss<act>_lipsync.json    each line's characters and times, for the mouths
  ../anim/timing_b<act>.json subtitles and length for the game
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

import boss_gen as BG
from mix import decode, level, SR
from visitor_mix import trim

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'boss_out')
ANIM = os.path.join(HERE, '..', 'anim')
GAP = .35
BEFORE = {1: {0: 12.2,      # the tunnel; the vault opens up; Katrina at the pedestal hears her and turns
              1: .7, 3: .8,
              5: 2.6,       # she walks between the radiographer and the pages
              6: .25, 8: .6,
              9: 1.0,       # a flicker of doubt
              10: 1.1, 11: .9,
              13: 4.4,      # the tremor; the pages glow; the imaging display opens over the arena
              14: .5, 15: .5},
          2: {0: 2.4,       # she staggers and goes down on one knee
              1: .7,
              2: 2.3,       # a glance at the pages, and at the giant's walls
              3: .4, 4: 1.0,
              5: 6.1,       # the pouch; she shuts her eyes; the Heart of the Island
              6: 2.2,       # the skull trembles
              7: .6, 8: 2.7,        # she stands and raises it
              9: 19.67,     # the pulse; the bones rise; Marrow Master assembles; his chest opens, takes her in and shuts
              10: 1.2}}
TAIL = {1: 4.6, 2: 5.2}
GIANT = {2: (10,)}                                             # lines she says from inside Marrow Master: his voice under hers


def beats_of(act, S, E):
    """S, E: start and end of each line."""
    if act == 1:
        return dict(mouth=3.7, vault=4.3, stop=9.45, at_ped=9.7, turn=S[0] - 1.6, turned=S[0] + .9,
                    step=E[4] + .3, step_end=E[4] + 2.3, doubt=S[9] - .9, circle=S[10] - .5, circle_end=E[11] + .2,
                    roll=S[11] + .2, tremor=E[12] + .3, glow=E[12] + .6, display=E[12] + 1.9, display_on=E[12] + 2.8,
                    stance=S[13] - .4, face_off=E[15] - .2, title=E[15] + .9)
    if act == 2:
        p = E[8] + .9
        return dict(fall=.45, down=1.75, glance=E[1] + .35, glance_end=S[2] - .25, reach=E[4] + .5, eyes=E[4] + 2.2, open=E[4] + 3.5,
                    out=E[4] + 4.4, tremble=E[5] + .35, stand=S[7] - .3, stood=S[7] + 1.5, up=E[7] + .5, up_end=E[7] + 1.9, pulse=p, rise=p + .35,
                    lift=p + 1.5, lift_end=p + 3.6, asm=p + 3.1, asm_end=p + 9.3, wake=p + 9.7, chest=p + 11.75, chest_end=p + 13.35, enter=p + 12.8,
                    enter_end=p + 15.5, shut=p + 15.35, closed=p + 16.37, fight=S[10] - .2, wide=S[10] + 2.15, title=E[10] + .45)
    raise SystemExit(f'act {act}: no beats yet')


def echo(x):
    """A few soft early reflections and a short tail: a hall of bone, the words still clear."""
    n = int(SR * 1.3)
    rnd = np.random.default_rng(4)
    ir = rnd.standard_normal(n) * np.exp(-np.arange(n) / (SR * .28))
    ir = np.convolve(ir, np.ones(9) / 9, 'same')                  # dull, not splashy
    ir[:int(SR * .03)] = 0
    ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n
    F = 1 << (L - 1).bit_length()
    wet = np.fft.irfft(np.fft.rfft(x, F) * np.fft.rfft(ir, F), F)[:len(x)]
    return x + .13 * wet.astype(np.float32)


def giant(x):
    """Her voice through him: herself, a fourth lower and an octave lower together, growling, with a hollow metal ring. Words stay clear."""
    def ff(af, y=x):
        p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', af, '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-'],
                           input=np.pad(y, (0, SR // 2)).astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True)
        return np.frombuffer(p.stdout, np.float32).copy()
    n = len(x)
    e = lambda y: np.sqrt(np.convolve(y ** 2, np.ones(SR // 100) / (SR // 100), 'same'))[::SR // 200]

    def lined_up(y):                                          # the pitch shifter may lag: slide it back under her
        a, b = e(x), e(y)
        k = max(range(0, 40), key=lambda d: float((a[:len(a) - 40] * b[d:d + len(a) - 40]).sum()))
        y = y[k * SR // 200:][:n]
        return np.pad(y, (0, n - len(y)))
    lo, oc = lined_up(ff('rubberband=pitch=0.72')), lined_up(ff('rubberband=pitch=0.5'))
    t = np.arange(n) / SR
    r = lambda y: y / max(np.sqrt((y ** 2).mean()), 1e-6)
    oc = np.tanh(r(oc) * 1.6) * (1 + .55 * np.sin(2 * np.pi * 38 * t))
    y = .62 * r(x) + 1.0 * r(lo) * (1 + .22 * np.sin(2 * np.pi * 61 * t)) + .52 * r(oc)
    y = np.tanh(y * .55)
    c = np.concatenate([y, np.zeros(int(SR * .9))])
    for d, g in ((.0071, .34), (.0113, .28), (.027, .30), (.061, .24), (.19, .22), (.38, .12)):       # the ring of the ribcage, then the hall
        k = int(d * SR)
        c[k:] += g * np.concatenate([y, np.zeros(int(SR * .9))])[:-k]
    c[n:] *= np.linspace(1, 0, len(c) - n)
    return (c * np.sqrt((x ** 2).mean()) / np.sqrt((c[:n] ** 2).mean()) * 1.22).astype(np.float32)


def main():
    act = int(sys.argv[1])
    rows, takes, t = [], [], 0.0
    for n, (who, text, mood, shot) in enumerate(BG.ACTS[act]):
        tid = f'b{act}_{n:02d}'
        x, cut = trim(level(decode(os.path.join(OUT, tid + '.mp3'))))
        t += BEFORE[act].get(n, GAP)
        rows.append(dict(n=n, who=who, mood=mood, shot=shot, id=tid, start=round(t, 3), end=round(t + len(x) / SR, 3),
                         text=re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', text)).strip()))
        takes.append((x, cut))
        t += len(x) / SR
    B = {k: round(v, 3) for k, v in beats_of(act, [r['start'] for r in rows], [r['end'] for r in rows]).items()}
    length = round(t + TAIL[act], 3)
    mix, sync = np.zeros(int(length * SR) + SR, np.float32), []
    deep = np.zeros(int(length * 24) + 2)
    for r, (x, cut) in zip(rows, takes):
        if r['n'] in GIANT.get(act, ()):
            x = giant(x)
            for f in range(int(r['start'] * 24), len(deep)):       # how loud it is, frame by frame, for the light in his skull
                k = int((f / 24 - r['start']) * SR)
                if 0 <= k < len(x):
                    deep[f] = float(np.sqrt((x[k:k + SR // 12] ** 2).mean()))
        i = int(r['start'] * SR)
        mix[i:i + len(x)] += x[:len(mix) - i]
        with open(os.path.join(OUT, r['id'] + '.json'), encoding='utf-8') as f:
            al = json.load(f)['alignment']
        sync.append(dict(who=r['who'], start=r['start'], chars=al['characters'],
                         t0=[v - cut for v in al['character_start_times_seconds']], t1=[v - cut for v in al['character_end_times_seconds']]))
    mix = echo(mix)
    mix *= .89 / max(np.abs(mix).max(), 1e-6)
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-c:a', 'pcm_s16le',
                          os.path.join(OUT, f'voice_b{act}.wav')], stdin=subprocess.PIPE)
    p.communicate(np.stack([mix, mix], 1).astype(np.float32).tobytes())
    if deep.max() > 0:
        with open(os.path.join(HERE, f'boss{act}_deep.json'), 'w') as f:
            json.dump([round(float(v), 3) for v in deep / deep.max()], f)
    for name, d in ((f'boss{act}_lipsync.json', sync), (f'boss{act}_schedule.json', dict(length=length, beats=B, lines=rows)),
                    (f'../anim/timing_b{act}.json', dict(fps=24, length=length, captions=[], cues=[],
                     lines=[dict(t0=r['start'], t1=r['end'], who=r['who'], text=r['text']) for r in rows]))):
        with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
            json.dump(d, f, indent=None if 'lipsync' in name else 1)
    print('length', length, B)
    for r in rows:
        print(f"{r['start']:6.2f} {r['end']:6.2f} {r['who']:4s} {r['text'][:70]}")


if __name__ == '__main__':
    main()
