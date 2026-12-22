"""Sound, title card, grade and encode for the Marrow Master film (boss_act2.py). Built on encode_b1.py.

  python anim/encode_b2.py --draft <frames folder>   a quick look: every other frame, half size (boss2_test_draft.mp4)
  python anim/encode_b2.py                           anim/boss2.mp4 from frames_b2/ (kept under 20 MB for jsDelivr)
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

import encode_b1 as P
from encode_b1 import E, HERE, VOICE, OUT, SR, FPS, W, H, low, norm, env, db, place, decode, loop_to

with open(os.path.join(VOICE, 'boss2_schedule.json'), encoding='utf-8') as f:
    SCHED = json.load(f)
with open(os.path.join(VOICE, 'boss2_hits.json'), encoding='utf-8') as f:
    HITS = json.load(f)
LENGTH, B, ROWS = SCHED['length'], SCHED['beats'], SCHED['lines']
FRAMES = int(round(LENGTH * FPS))
P.B, P.LENGTH = B, LENGTH
P._CARD = P.card('MARROW MASTER', 'HEART OF THE ISLAND')
E.FADES = [(0, .5, 'in'), (LENGTH - 1.1, LENGTH, 'out')]
E.ROWS, E.LENGTH = ROWS, LENGTH
rnd = np.random.default_rng(12)
ts = lambda d: np.arange(int(d * SR)) / SR


def boom(d, f0, f1, fall):
    x = ts(d)
    return norm(np.sin(2 * np.pi * np.cumsum(f1 + f0 * np.exp(-x * 14)) / SR) * np.exp(-x * fall) + .3 * low(rnd.standard_normal(len(x)), 600) * np.exp(-x * 14))


def clack(pitch):
    """Bone on bone: a few short woody partials."""
    x = ts(.16)
    s = sum(a * np.sin(2 * np.pi * pitch * m * x + rnd.uniform(0, 6)) * np.exp(-x * k) for m, a, k in ((1, 1, 45), (2.32, .6, 70), (3.9, .4, 110)))
    return norm(s + .5 * rnd.standard_normal(len(x)) * np.exp(-x * 260))


def rumble(d, peak):
    x = ts(d)
    r = norm(low(rnd.standard_normal(len(x)), 55))
    return (r * np.interp(x, [0, peak, d * .55, d], [0, 1, .7, 0]) * (.75 + .25 * np.sin(x * 23))).astype(np.float32)


def effects(n):
    out = np.zeros(n + SR * 6, np.float32)
    place(out, boom(.5, 40, 55, 9), B['down'] - .08, db(-13))                       # her knee
    place(out, rumble(3.4, .4), B['tremble'] - .05, db(-7))                         # the skull stirs
    place(out, rumble(B['pulse'] - B['up'] + 1, 4.0), B['up'], db(-13))
    place(out, rumble(B['asm_end'] - B['pulse'] + 3.5, 1.0), B['pulse'], db(-9))
    for t0, m in ((B['tremble'] + .5, 90), (B['pulse'] + .4, 160)):                 # dust
        for _ in range(m):
            g = ts(.03)
            place(out, norm(rnd.standard_normal(len(g)) * np.exp(-g * 220)), t0 + rnd.gamma(2, .8), db(rnd.uniform(-44, -32)))
    # the Heart: a warm glassy chord that is always there once it is out, and swells
    d = ts(LENGTH - B['open'] - .3)
    t = d + B['open'] + .3
    c = sum(a * np.sin(2 * np.pi * f * d + p + .6 * np.sin(2 * np.pi * v * d)) for f, a, p, v in ((293.7, 1, 0, .21), (440, .7, 1, .17), (587.3, .5, 2, .29), (1174.7, .14, .5, .4)))
    c *= np.interp(t, [B['open'] + .3, B['out'] + .5, B['tremble'], B['up'], B['pulse'], B['pulse'] + .8, B['wake'], LENGTH],
                   [0, db(-23), db(-28), db(-28), db(-17), db(-27), db(-30), db(-32)]) * .45
    place(out, c.astype(np.float32), B['open'] + .3, 1.0)
    d = ts(B['pulse'] - B['up'])                                                    # drawn in, then let go
    k = d / d[-1]
    place(out, norm(np.sin(2 * np.pi * np.cumsum(70 + 260 * k ** 3) / SR) * k ** 3 + .4 * low(rnd.standard_normal(len(d)), 1800) * k ** 5), B['up'], db(-15))
    place(out, boom(3.2, 90, 34, 1.5), B['pulse'], db(-3))
    x = ts(1.6)
    place(out, norm(low(rnd.standard_normal(len(x)), 2600) * np.minimum(1, x / .25) * np.exp(-x * 2.6)), B['pulse'], db(-15))
    for _ in range(70):                                                             # loose bones knock together as they rise
        place(out, clack(rnd.uniform(260, 900)), rnd.uniform(B['rise'], B['asm_end']), db(rnd.uniform(-36, -26)))
    for i, t in enumerate(HITS['land']):                                            # each piece of him locks on
        x = ts(.35)
        place(out, norm(low(rnd.standard_normal(len(x)), 1500) * (x / .35) ** 3), t - .35, db(-27))
        place(out, clack(rnd.uniform(300, 620)), t, db(-13))
    for t, a in HITS['big']:
        place(out, boom(1.0, 60, 44, 5), t, db(-12 + 7 * a - 3))
    # he wakes: a low, hollow roar
    x = ts(2.7)
    f = 52 + 26 * np.interp(x, [0, .5, 1.6, 2.7], [0, 1, .7, 0]) + 2.5 * np.sin(2 * np.pi * 27 * x)
    ph = 2 * np.pi * np.cumsum(f) / SR
    g = sum(np.sin(ph * m + m) / m ** .7 for m in (1, 2, 3, 4, 5, 7)) + 1.6 * norm(low(rnd.standard_normal(len(x)), 420)) * (1 + .6 * np.sin(2 * np.pi * 31 * x))
    place(out, norm(np.tanh(g * .8) * np.interp(x, [0, .25, 1.5, 2.7], [0, 1, .8, 0])), B['wake'], db(-8))
    # his chest: a crack down the breastbone, ribs creaking wide, then the slam
    place(out, boom(.7, 120, 70, 9), B['chest'], db(-9))
    for i in range(5):
        place(out, clack(rnd.uniform(220, 520)), B['chest'] + .02 * i, db(-13 - 2 * i))
    d = B['chest_end'] - B['chest'] - .25
    x = ts(d)
    ck = np.zeros(len(x))
    q = 0.0
    while q < d - .05:                                                              # a creak is a run of tiny knocks, quickening
        g = ts(.03)
        i = int(q * SR)
        g = np.sin(2 * np.pi * rnd.uniform(330, 420) * g) * np.exp(-g * 190)
        ck[i:i + len(g)] += g[:len(ck) - i] * rnd.uniform(.6, 1)
        q += .045 - .026 * np.sin(np.pi * q / d)
    place(out, norm(low(ck, 1700)), B['chest'] + .3, db(-17))
    x = ts(1.9)
    place(out, norm(low(rnd.standard_normal(len(x)), 700) * np.sin(np.pi * x / 1.9) ** 2), B['enter'] + .3, db(-19))
    d = B['closed'] - B['shut']
    x = ts(d)
    place(out, norm(low(rnd.standard_normal(len(x)), 1600) * (x / d) ** 3), B['shut'], db(-13))
    place(out, boom(1.8, 80, 40, 2.6), B['closed'], db(-3))
    for i in range(12):                                                             # the ribs lock, one after another
        place(out, clack(rnd.uniform(240, 640)), B['closed'] + .035 * i * rnd.uniform(.7, 1.3), db(-11 - .7 * i))
    place(out, boom(2.6, 60, 46, 2.4), B['title'] - .02, db(-5))
    return out[:n]


SCORE_CUT, SCORE_ADD = 56.67, 6.67                                                   # the score was written before the chest scene


def stretch_score(m):
    """Repeats the score's last bars before the cut (they match the bars SCORE_ADD earlier), so all after it lands where it did."""
    c, w = int(SCORE_CUT * SR), int(.10 * SR)
    best = max(range(-int(.03 * SR), int(.03 * SR), 8), key=lambda k: float((m[c - 9000:c + 9000:3] * m[c - 9000 - int(SCORE_ADD * SR) + k:c + 9000 - int(SCORE_ADD * SR) + k:3]).sum()))
    b = m[c - int(SCORE_ADD * SR) + best - w:]
    k = np.linspace(0, np.pi / 2, 2 * w)
    j = m[c - w:c + w] * np.cos(k) + b[:2 * w] * np.sin(k)
    return np.concatenate([m[:c - w], j, b[2 * w:]]).astype(np.float32)


def build_audio():
    n = int(LENGTH * SR) + SR // 2
    v = decode(os.path.join(OUT, 'voice_b2.wav'))[:n]
    v = np.pad(v, (0, n - len(v)))
    talk = E.speech_env(n)
    out = v + effects(n) * (1 - .45 * talk)
    mp = os.path.join(OUT, 'music_b2.mp3')
    if os.path.exists(mp):
        m = stretch_score(decode(mp))[:n]
        out += np.pad(m, (0, n - len(m))) * (1 - .58 * talk) * env(n, [
            (0, db(8)), (B['reach'] - 6, db(4)), (B['reach'], db(1)), (B['up'], db(-2)), (B['up'] + 1.5, db(-6)), (B['pulse'] - .55, db(-3)),
            (B['pulse'] - .3, 0), (B['pulse'] - .03, 0), (B['pulse'], db(2)), (B['asm'], db(0)), (B['asm_end'], db(1.5)), (B['chest'], db(2)), (B['closed'], db(3)), (B['closed'] + 1.5, db(2)),
            (ROWS[-1]['end'], db(1)), (ROWS[-1]['end'] + .15, 0), (B['title'] - .03, 0), (B['title'], db(3)), (LENGTH - 1.4, db(1)), (LENGTH, 0)])
    w = E.sfx('wind')
    if w is not None:
        out += loop_to(w, n, 1.5) * env(n, [(0, db(-24)), (B['pulse'], db(-24)), (B['asm'], db(-13)), (B['wake'] + 2, db(-19)), (LENGTH, db(-22))])
    out = np.tanh(out / .9) * .9
    path = os.path.join(OUT, 'mix_b2.wav')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
    p.communicate(out.astype(np.float32).tobytes())
    return path


def main():
    draft = '--draft' in sys.argv
    src = os.path.join(HERE, sys.argv[sys.argv.index('--draft') + 1] if draft else 'frames_b2')
    step = 2 if draft else 1
    fs = range(0, FRAMES, step)
    missing = [f for f in fs if not os.path.exists(os.path.join(src, f'f{f:04d}.png'))]
    if missing:
        raise SystemExit(f'{len(missing)} frames missing, first {missing[:5]}')
    audio = build_audio()
    raw = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS / step), '-i', '-']
    out = os.path.join(HERE, 'boss2_test_draft.mp4' if draft else 'boss2.mp4')
    mid = os.path.join(OUT, 'graded_b2.mkv')
    tail = ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-t', f'{LENGTH:.3f}',
            '-movflags', '+faststart', out] if draft else ['-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '8', mid]
    p = subprocess.Popen(raw + tail, stdin=subprocess.PIPE)
    for f in fs:
        p.stdin.write(P.finish(cv2.imread(os.path.join(src, f'f{f:04d}.png')), f / FPS).tobytes())
    p.stdin.close()
    p.wait()
    if not draft:
        for n in (1, 2):
            aud = ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '112k', '-t', f'{LENGTH:.3f}'] if n == 2 else ['-an']
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mid, *aud, '-c:v', 'libx264', '-preset', 'slow', '-b:v', '2000k', '-pix_fmt', 'yuv420p',
                            '-pass', str(n), '-passlogfile', os.path.join(HERE, 'x264_b2'), '-movflags', '+faststart',
                            *(['-f', 'null', 'NUL'] if n == 1 else [out])], check=True)
        os.remove(mid)
    print(out, round(os.path.getsize(out) / 1048576, 1), 'MB', len(fs), 'frames')


if __name__ == '__main__':
    main()
