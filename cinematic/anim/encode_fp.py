"""Sound, grade and encode for the secret scene "The Fine Print" (fineprint3d.py). Built on encode_b1.py / encode_m1.py.

  python anim/encode_fp.py --audio      only the mix
  python anim/encode_fp.py --draft      every other frame, half size: anim/fine_print_draft.mp4
  python anim/encode_fp.py              anim/fineprint.mp4 from frames_fp/ (kept under 20 MB for jsDelivr)
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

import encode_b1 as P
from encode_b1 import E, HERE, VOICE, SR, FPS, W, H, low, norm, env, db, place, decode, loop_to

OUT = os.path.join(VOICE, 'fine_out')
SCHED = json.load(open(os.path.join(VOICE, 'fine_schedule.json'), encoding='utf-8'))
LENGTH, B, ROWS = SCHED['length'], SCHED['beats'], SCHED['lines']
S_ = [r['start'] for r in ROWS]
FRAMES, BLACK = int(round(LENGTH * FPS)), int(B['black'] * FPS)
E.FADES = [(0, 1.6, 'in')]
E.ROWS, E.LENGTH = ROWS, LENGTH
rnd = np.random.default_rng(33)
ts = lambda d: np.arange(int(d * SR)) / SR
hiss = lambda x: rnd.standard_normal(len(x))
high = lambda s, hz: s - low(s, hz)


def bell(hz, d, k):
    x = ts(d)
    return ((np.sin(2 * np.pi * hz * x) + .3 * np.sin(2 * np.pi * hz * 2.76 * x) * np.exp(-x * 9)) * np.exp(-x * k) * np.minimum(1, x / .006)).astype(np.float32)


def grit():
    """A trickle of fine bone falling."""
    d = rnd.uniform(.7, 1.7)
    o = np.zeros(int((d + .1) * SR), np.float32)
    x = ts(.02)
    for t in np.sort(rnd.uniform(0, d, 46) * rnd.uniform(.3, 1, 46)):
        place(o, (high(hiss(x), 1800) * np.exp(-x * 330)).astype(np.float32), t, rnd.uniform(.2, 1))
    return norm(o)


def settle():
    """Something very large and very old shifting its weight."""
    x = ts(rnd.uniform(1.2, 2.0))
    f = rnd.uniform(70, 105)
    s = low(np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 - .25 * x / x[-1]) + 5 * np.sin(2 * np.pi * 2.3 * x)) / SR)), 420)
    return norm(s * np.clip(low(np.abs(hiss(x)), 14) * 2.2 - .9, 0, 1) * np.sin(np.pi * x / x[-1]))


def step(hard=1.0):
    x = ts(.16)
    return norm(low(hiss(x), 420) * np.exp(-x * 38) + .22 * hard * high(hiss(x), 2200) * np.exp(-((x - .03) / .02) ** 2))


def click(hz=2400):
    x = ts(.05)
    return norm(np.sin(2 * np.pi * hz * x) * np.exp(-x * 160) + .5 * hiss(x) * np.exp(-x * 420))


def walks():
    """When her boots land: the walks in fineprint3d.LEGS."""
    out = [(t, -25) for t in np.arange(B['to_spot'] + .3, B['at_spot'] - .1, .56)]
    out += [(t, -25) for t in np.arange(B['to_wall'] + .3, B['at_wall'], .54)]
    out += [(t, -28) for a in (S_[60] + 3.1, ROWS[60]['end'] - 1.0, B['freeze'] + .7) for t in (a, a + .6)]
    out += [(t, -25) for t in np.arange(B['leave'] + .3, B['wide'], .52)]
    out += [(t, -33 - .7 * i / 2) for i, t in enumerate(np.arange(B['wide'] + .2, B['black'], .55))]
    return out


def effects(n):
    o = np.zeros(n + SR * 6, np.float32)
    t = 2.6
    while t < LENGTH - 3:
        if not (B['doc'] < t < B['dim'] and rnd.random() < .5):
            place(o, grit() if rnd.random() < .6 else settle(), t, db(rnd.uniform(-36, -29)))
        t += rnd.uniform(4.5, 9)
    for t, g in walks():
        place(o, step(), t, db(g))
    for t, g in ((B['stand'] + .55, -25), (B['stand'] + .95, -27), (B['knelt'] - .15, -23), (B['rise'] + .8, -27)):
        place(o, step(.4), t, db(g))
    # the contract: air moving, small glass bells, then a hum so soft it is mostly missed when it stops
    x = ts(1.1)
    place(o, norm(high(low(hiss(x), 3800), 700) * np.sin(np.pi * (x / x[-1]) ** .6) ** 2), B['flick'] - .1, db(-26))
    for j, s in enumerate((0, 7, 12, 14, 19, 24)):
        place(o, bell(523.25 * 2 ** (s / 12), 1.8, 3.2), B['doc'] + .09 * j, db(-31))
    x = ts(B['dimmed'] - B['doc'])
    e = np.minimum(1, np.minimum(x / 1.2, (x[-1] - x) / 1.0))
    place(o, (sum(a * np.sin(2 * np.pi * f * x + p) for f, a, p in ((261.6, .5, 0), (392.4, .35, 1), (523.9, .2, 2))) * e * (.7 + .3 * np.sin(2 * np.pi * .31 * x))).astype(np.float32), B['doc'], db(-42))
    x = ts(B['scroll_end'] - B['scroll'])
    u = x / x[-1]
    place(o, norm(high(low(hiss(x), 5200), 1500) * (.15 + np.abs(np.sin(np.pi * 3 * u))) * np.minimum(1, np.minimum(u, 1 - u) / .06)), B['scroll'], db(-36))
    for t, notes in ((B['c42'], (0, 7)), (B['tap43'], (0, 4, 7, 12))):                 # a clause lights; the second one is the kinder chord
        for j, s in enumerate(notes):
            place(o, bell(659.25 * 2 ** (s / 12), 2.2, 2.4), t + .07 * j, db(-29))
    for j, s in enumerate((19, 12, 7, 0)):
        place(o, bell(523.25 * 2 ** (s / 12), 1.5, 3.4), B['dim'] + .14 * j, db(-33))
    # (Jasper comes and goes without any sound at all)
    t = B['blink'] + .15
    while t < B['pull']:                                                             # the device: the smallest tick there is
        place(o, bell(3140, .12, 40), t, db(-37))
        t += 1.7
    x = ts(B['free'] - B['pull'])
    place(o, norm(high(low(hiss(x), 2600), 500) * (.4 + .6 * np.clip(np.sin(2 * np.pi * 15 * x), 0, 1))), B['pull'], db(-24))
    place(o, click(1500), B['free'], db(-15))
    place(o, grit(), B['free'] + .1, db(-25))
    for t in (B['palm'] + .6, B['turned']):
        place(o, click(900), t, db(-27))
    for t in (B['pulse'] + .35, B['pulse'] + 1.1):
        place(o, bell(3140, .12, 40), t, db(-34))
    x = ts(.2)
    place(o, norm(low(hiss(x), 700) * np.exp(-((x - .08) / .04) ** 2)), B['close_hand'] + .3, db(-24))          # leather, closing
    place(o, bell(3140, .12, 40), B['second'] + .25, db(-40))
    return o[:n]


def cue(o, m, at, a, b, fi, fo, g):
    """Seconds a..b of a cue, laid in at a time, with its own fades."""
    x = m[int(a * SR):int(b * SR)].copy()
    k = np.arange(len(x)) / SR
    place(o, (x * np.clip(np.minimum(k / fi, (k[-1] - k) / max(fo, .01)), 0, 1)).astype(np.float32), at, db(g))


def music(n):
    o = np.zeros(n + SR * 6, np.float32)
    al, ja, lo = (decode(os.path.join(OUT, f'mus_{k}.mp3')) for k in ('alone', 'jasper', 'low'))
    for m in (al, ja, lo):
        m *= .12 / np.sqrt((m ** 2).mean() + 1e-9)
    cue(o, al, 3.0, 0, 21.5, 2.0, 2.5, -5)                                          # until somebody laughs
    cue(o, ja, B['bow'] - .4, 0, 40, .3, 4, -8)                                     # his nonsense: gone well before the contract
    cue(o, al, B['dim'] + .3, 30, 58, 1.2, 4, -4)                                   # "...I'm free?"
    cue(o, ja, S_[43] - .5, 40, 40 + B['close'] - S_[43] - .2, .8, 2.5, -10)
    cue(o, lo, S_[47] + .6, 0, B['pov'] - S_[47] + 1.0, 1.0, 3.0, -4)               # the Doctor's name
    r = S_[64] + .5                                                                 # in the wall: the last part of the cue starts on her suspicion
    cue(o, lo, B['blink'] - .1, 95 - (r - B['blink'] + .1), 95 + B['black'] - r, .5, .02, -3)
    return o[:n]


def build_audio():
    n = int(LENGTH * SR) + SR // 2
    v = decode(os.path.join(OUT, 'voice_fp.wav'))[:n]
    v = np.pad(v, (0, n - len(v)))
    talk = E.speech_env(n)
    out = v + effects(n) * (1 - .3 * talk) + music(n) * (1 - .55 * talk)
    w = E.sfx('wind')
    if w is not None:
        w = w / np.sqrt((w ** 2).mean() + 1e-12)                                    # (the recording is very faint: levels here are its real loudness)
        out += loop_to(w, n, 1.5) * env(n, [(0, db(-31)), (B['dolly'], db(-33)), (S_[0], db(-39)), (B['pov'], db(-39)), (B['away'], db(-33)), (B['at_wall'], db(-37)), (B['wide'], db(-34)), (B['black'], db(-32)), (LENGTH - .1, 0), (LENGTH, 0)])
    out = np.tanh(out / .9) * .9
    path = os.path.join(OUT, 'mix_fp.wav')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
    p.communicate(out.astype(np.float32).tobytes())
    rms = lambda a, b: round(float(20 * np.log10(np.sqrt((out[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-6)), 1)
    print('mix dB: opening', rms(2, 8), 'talk', rms(S_[7], S_[7] + 4), 'clause 4.2', rms(B['read42'], B['back42']), "Doctor's name", rms(S_[47] + 4, S_[47] + 7), 'wall', rms(B['macro'], B['macro'] + 4), 'peak', round(float(abs(out).max()), 2))
    return path


def frame(src, f):
    if f >= BLACK:                                                                  # a cut, not a fade
        return np.zeros((H, W, 3), np.uint8)
    img = cv2.imread(os.path.join(src, f'f{f:04d}.png'))
    if img.shape[1] != W:
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
    return E.grade(img, f / FPS)


def main():
    draft = '--draft' in sys.argv
    src = os.path.join(HERE, 'frames_fp_draft' if draft else 'frames_fp')
    fs = range(0, FRAMES, 2 if draft else 1)
    missing = [f for f in fs if f < BLACK and not os.path.exists(os.path.join(src, f'f{f:04d}.png'))]
    if missing:
        raise SystemExit(f'{len(missing)} frames missing, first {missing[:5]}')
    audio = build_audio()
    raw = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS / fs.step), '-i', '-']
    out = os.path.join(HERE, 'fine_print_draft.mp4' if draft else 'fineprint.mp4')
    mid = os.path.join(OUT, 'graded_fp.mkv')
    tail = ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '25', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-t', f'{LENGTH:.3f}',
            '-movflags', '+faststart', out] if draft else ['-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '8', mid]
    p = subprocess.Popen(raw + tail, stdin=subprocess.PIPE)
    for f in fs:
        p.stdin.write(frame(src, f).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit('ffmpeg failed')
    if not draft:
        rate = int((18.6 * 8 * 1048.576 - 96 * LENGTH) / LENGTH)
        for n in (1, 2):
            aud = ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '96k', '-t', f'{LENGTH:.3f}'] if n == 2 else ['-an']
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mid, *aud, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{rate}k', '-pix_fmt', 'yuv420p',
                            '-pass', str(n), '-passlogfile', os.path.join(HERE, 'x264_fp'), '-movflags', '+faststart', *(['-f', 'null', 'NUL'] if n == 1 else [out])], check=True)
        os.remove(mid)
    print(out, round(os.path.getsize(out) / 1048576, 1), 'MB', len(fs), 'frames')


if __name__ == '__main__':
    print(build_audio()) if '--audio' in sys.argv else main()
