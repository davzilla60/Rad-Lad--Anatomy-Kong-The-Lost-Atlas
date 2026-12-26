"""Sound, glow, grade and encode for "The Nerve Gate" (gate3d.py). Built on encode_m1.py (Jasper's gold dust) and encode_b1.py.

  python anim/encode_ng.py --draft frames_ng_draft   nerve_gate_draft.mp4 (every other frame, half size)
  python anim/encode_ng.py                           nervegate.mp4 from frames_ng/
  python anim/encode_ng.py --audio                   the mix only

The last stretch (timing_ng.json "loop") ends on its own first frame, so the game can repeat it while the player decides.
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

import encode_m1 as M
from encode_m1 import P, E, HERE, VOICE, SR, FPS, W, H, low, norm, env, db, place, decode, tap, thump, swish, pop

OUT = os.path.join(VOICE, 'gate_out')
load = lambda n: json.load(open(os.path.join(VOICE, n), encoding='utf-8'))
SCHED, STEPS = load('gate_schedule.json'), load('gate_steps.json')
LENGTH, B, ROWS = SCHED['length'], SCHED['beats'], SCHED['lines']
S, E_ = [r['start'] for r in ROWS], [r['end'] for r in ROWS]
FRAMES, LOOP = int(round(LENGTH * FPS)), int(round((LENGTH - B['loop']) * FPS))
M.B = B
P.B, P.LENGTH = dict(B, title=1e9), LENGTH
E.FADES, E.ROWS, E.LENGTH = [(0, 1.0, 'in')], ROWS, LENGTH
rnd = np.random.default_rng(12)
ts = lambda d: np.arange(int(d * SR)) / SR


def bell(hz, d=1.6, k=3.5):
    x = ts(d)
    s = sum(a * np.sin(2 * np.pi * hz * m * x) * np.exp(-x * k * q) for m, a, q in ((1, 1, 1), (2.01, .35, 1.6), (2.76, .25, 2.6), (5.4, .1, 5)))
    return norm(s * np.minimum(1, x / .004))


SCALE = [0, 2, 4, 6, 7, 9, 11]                       # lydian, as the score
note = lambda j, base=587.33: base * 2 ** (SCALE[j % 7] / 12 + j // 7)


def effects(n):
    out = np.zeros(n + SR * 6, np.float32)
    x = ts(.12)
    for a, b, g in ((.2, B['stop'] - .2, -22), (B['near'] + .1, B['near_end'], -25)):                      # her boots
        for k, t in enumerate(np.arange(a, b, .55)):
            place(out, norm(low(rnd.standard_normal(len(x)), 300 + 60 * (k % 2)) * np.exp(-x * 40)), t, db(g))
    for j in range(5):                                                                                     # lights wake in the bone
        place(out, bell(note(j * 2 % 9)), B['wake'] + .28 * j, db(-25))
    d = B['open'] - B['weave']
    for j in range(24):                                                                                    # the strands run and wind: quicker and higher
        place(out, bell(note(j // 2 + (j % 2) * 3), 1.0, 5), B['weave'] + d * (j / 24) ** .75, db(-31 + .35 * j))
    x = ts(d + .1)
    u = x / x[-1]
    place(out, norm(low(rnd.standard_normal(len(x)), 1400) * u ** 2.2 * (.7 + .3 * np.sin(2 * np.pi * np.cumsum(3 + 9 * u) / SR))), B['weave'], db(-21))
    place(out, thump(48, 1.6), B['open'], db(-7))                                                           # it opens
    place(out, swish(1.5, 5200, .12), B['open'] - .05, db(-14))
    for j, k in enumerate((0, 2, 4, 7, 9, 11, 14)):
        place(out, bell(note(k), 3.2, 1.5), B['open'] + .05 * j, db(-24))
    x = ts(LENGTH - B['open'] + .5)                                                                         # and hums like a glass
    hum = sum(a * np.sin(2 * np.pi * f * x + 1.5 * np.sin(2 * np.pi * r * x)) for f, a, r in ((146.8, 1, .21), (220, .6, .17), (293.7, .35, .29), (440, .12, .13)))
    place(out, (norm(hum) * np.minimum(1, x / 1.2)).astype(np.float32), B['open'], db(-34))
    v = ts(1.5)                                                                                            # gold dust, as in the World 2 film
    for j in range(13):
        hz = 784 * 2 ** ([0, 2, 4, 7, 9][j % 5] / 12 + j // 5)
        g = (np.sin(2 * np.pi * hz * v) + .3 * np.sin(2 * np.pi * hz * 2.76 * v) * np.exp(-v * 9)) * np.exp(-v * 4.5) * np.minimum(1, v / .004)
        place(out, g.astype(np.float32), B['dust'] + .1 + (B['formed'] - B['dust'] - .1) * (j / 13) ** .9, db(-32 + .5 * j))
    place(out, swish(B['tap3'] - B['dust'], 3200, .9), B['dust'], db(-23))
    place(out, thump(80, .5), B['tap3'], db(-14))
    place(out, tap(), B['tap3'], db(-15))
    for q, f in ((0, 880), (.09, 1175), (.18, 1568)):                                                       # his page: three blips up, and down when it folds
        y = ts(.10)
        place(out, norm(np.sign(np.sin(2 * np.pi * f * y)) * np.exp(-y * 26)), B['screen'] + q, db(-33))
        place(out, norm(np.sign(np.sin(2 * np.pi * (2443 - f) * y)) * np.exp(-y * 26)), B['wave'] + .2 + q, db(-33))
    y = ts(.05)
    place(out, norm(np.sign(np.sin(2 * np.pi * 1320 * y)) * np.exp(-y * 40)), B['banana'] - .5, db(-32))
    place(out, swish(.35, 2600, .4), B['wave'], db(-24))
    place(out, pop(900, 300, .12), B['closed'] - .05, db(-20))
    for t in STEPS:
        place(out, tap(rnd.uniform(470, 540)), t, db(-23))
    for j in range(18):                                                                                    # the nerves put out branches
        place(out, bell(note((j * 5) % 15), 1.8, 3), B['branch'] + 2.6 * (j / 18) ** .8, db(-29))
    place(out, swish(2.4, 3000, .4), B['branch'], db(-26))
    return out[:n]


def build_audio():
    n = int(LENGTH * SR) + SR // 2
    v = decode(os.path.join(OUT, 'voice_ng.wav'))[:n]
    v = np.pad(v, (0, n - len(v)))
    talk = E.speech_env(n)
    m = decode(os.path.join(OUT, 'music_ng.mp3'))[:n]
    m = np.pad(m, (0, n - len(m)))
    out = v + effects(n) * (1 - .35 * talk) + m * (1 - .6 * talk) * env(n, [(0, db(-4)), (B['weave'], db(-3)), (B['open'], db(-1)), (S[0], db(-4)), (B['dust'], db(-6)), (S[4], db(-6)),
                                                                          (B['nerves'], db(-4)), (S[9], db(-6)), (E_[11], db(-5)), (LENGTH, db(-5))])
    out *= env(n, [(0, 1), (B['loop'], 1), (LENGTH - .5, 0), (LENGTH, 0)])                                    # the game's own music takes over while the player decides
    out = np.tanh(out / .9) * .9
    path = os.path.join(OUT, 'mix_ng.wav')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
    p.communicate(out.astype(np.float32).tobytes())
    e = [20 * np.log10(np.sqrt(np.mean(out[int(a * SR):int(b * SR)] ** 2)) + 1e-9) for a, b in ((0, 5), (B['open'], B['open'] + 2), (S[7], E_[7]), (S[11], E_[11]))]
    print('levels dB', [round(x, 1) for x in e], 'peak', round(float(np.abs(out).max()), 2))
    return path


def glow(img):
    """Light bleeds a little from what shines: the strands, the cells, the sparks."""
    f = img.astype(np.float32)
    mx, mn = f.max(2), f.min(2)
    k = np.clip((mx - 170) / 70, 0, 1) * np.clip((mx - mn - 38) / 60, .06, 1)
    hot = f * k[..., None]
    s = cv2.resize(hot, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    b = cv2.GaussianBlur(s, (0, 0), 3) * .18 + cv2.GaussianBlur(s, (0, 0), 11) * .15
    b = cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR)
    return (255 - (255 - f) * (1 - np.clip(b, 0, 255) / 255)).clip(0, 255).astype(np.uint8)


def raw(src, f):
    img = cv2.imread(os.path.join(src, f'f{f:04d}.png'))
    if img.shape[1] != W:
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
    t = f / FPS
    return P.finish(glow(M.arrive(img, f, t, src) if B['dust'] - .1 <= t <= B['step'] + .8 else img), t)


def frame(src, f):
    a, x = raw(src, f), FPS                                                      # the last second melts into the loop's first
    k = (f - (FRAMES - x)) / x
    return a if k <= 0 else cv2.addWeighted(a, 1 - k, raw(src, f - LOOP), k, 0)


def main():
    draft = '--draft' in sys.argv
    src = os.path.join(HERE, sys.argv[sys.argv.index('--draft') + 1] if draft else 'frames_ng')
    step = 2 if draft else 1
    fs = range(0, FRAMES, step)
    missing = [f for f in fs if not os.path.exists(os.path.join(src, f'f{f:04d}.png'))]
    if missing:
        raise SystemExit(f'{len(missing)} frames missing, first {missing[:5]}')
    audio = build_audio()
    pipe = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS / step), '-i', '-']
    out = os.path.join(HERE, 'nerve_gate_draft.mp4' if draft else 'nervegate.mp4')
    keys = ['-force_key_frames', f'{B["loop"]:.3f}']                               # so the jump back is instant
    mid = os.path.join(OUT, 'graded_ng.mkv')
    tail = ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', *keys, '-c:a', 'aac', '-t', f'{LENGTH:.3f}',
            '-movflags', '+faststart', out] if draft else ['-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '8', mid]
    p = subprocess.Popen(pipe + tail, stdin=subprocess.PIPE)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(4) as ex:
        for i in range(0, len(fs), 32):
            for im in ex.map(lambda f: frame(src, f), fs[i:i + 32]):
                p.stdin.write(im.tobytes())
    p.stdin.close()
    p.wait()
    if not draft:
        rate = int((18.0 * 8 * 1048.576 - 112 * LENGTH) / LENGTH)
        for n in (1, 2):
            aud = ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '112k', '-t', f'{LENGTH:.3f}'] if n == 2 else ['-an']
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mid, *aud, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{rate}k', '-pix_fmt', 'yuv420p', *keys,
                            '-pass', str(n), '-passlogfile', os.path.join(HERE, 'x264_ng'), '-movflags', '+faststart', *(['-f', 'null', 'NUL'] if n == 1 else [out])], check=True)
        os.remove(mid)
    print(out, round(os.path.getsize(out) / 1048576, 1), 'MB', len(fs), 'frames')


if __name__ == '__main__':
    print(build_audio()) if '--audio' in sys.argv else main()
