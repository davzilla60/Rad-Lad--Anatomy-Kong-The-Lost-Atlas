"""Sound, glow, grade and encode for "The Vault Keeper" (vault3d.py). Built on encode_pg.py.

  python anim/encode_vk.py --draft frames_vk_draft   vault_keeper_draft.mp4 (every other frame, half size)
  python anim/encode_vk.py                           vaultkeeper.mp4 from frames_vk/
  python anim/encode_vk.py --audio                   the mix only
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

import encode_m1 as M
from encode_m1 import P, E, HERE, VOICE, SR, FPS, W, H, low, norm, env, db, place, decode, tap, thump, swish, pop

OUT = os.path.join(VOICE, 'vault_out')
load = lambda n: json.load(open(os.path.join(VOICE, n), encoding='utf-8'))
SCHED = load('vault_schedule.json')
LENGTH, B, ROWS = SCHED['length'], SCHED['beats'], SCHED['lines']
S, E_ = [r['start'] for r in ROWS], [r['end'] for r in ROWS]
FRAMES = int(round(LENGTH * FPS))
M.B = B
P.B, P.LENGTH = dict(B, title=1e9), LENGTH
E.FADES, E.ROWS, E.LENGTH = [(0, 1.0, 'in')], ROWS, LENGTH
rnd = np.random.default_rng(12)
ts = lambda d: np.arange(int(d * SR)) / SR


def bell(hz, d=1.6, k=3.5):
    x = ts(d)
    s = sum(a * np.sin(2 * np.pi * hz * m * x) * np.exp(-x * k * q) for m, a, q in ((1, 1, 1), (2.01, .35, 1.6), (2.76, .25, 2.6), (5.4, .1, 5)))
    return norm(s * np.minimum(1, x / .004))


def bird(kind, r):
    """A small made-up jungle bird: a slide, a trill or two falling notes."""
    f = r.uniform(1700, 3300)
    if kind == 0:
        x = ts(.32); hz = f * (1 + .35 * np.sin(np.pi * x / .32))
    elif kind == 1:
        x = ts(.7); hz = f * (1 + .06 * np.sign(np.sin(2 * np.pi * 14 * x)))
    else:
        x = ts(.6); hz = f * np.where(x < .28, 1, .75)
    return norm(np.sin(2 * np.pi * np.cumsum(hz) / SR) * np.sin(np.pi * x / x[-1]) ** .7 * (1 if kind else .8))


def effects(n):
    out = np.zeros(n + SR * 6, np.float32)
    L = LENGTH
    x = ts(L)
    alive = env(len(x), [(0, 1), (B['hush'], 1), (B['hush'] + 1.6, 0), (L, 0)])
    water = env(len(x), [(0, .8), (B['path'], 1), (B['front'], .7), (B['steps'], .8), (B['step_out'], .6), (B['hush'], .6), (B['push'] + 2, .18), (L, .12)])
    w = rnd.standard_normal(len(x)).astype(np.float32)
    place(out, norm(low(w, 900) + .4 * low(np.roll(w, 999), 2600)) * water, 0, db(-25))
    ins = np.sin(2 * np.pi * 4300 * x) * (.5 + .5 * np.sin(2 * np.pi * 21 * x)) * (.5 + .5 * np.sin(2 * np.pi * .37 * x)) ** 2
    place(out, (ins * alive).astype(np.float32), 0, db(-46))
    r = np.random.default_rng(5)
    t = .5
    while t < B['hush'] - .6:                                                                              # birds: and then, none
        q = bird(int(r.integers(3)), r)
        echo = np.zeros(len(q) + SR, np.float32)
        for d, g in ((0, 1), (.13, .35), (.29, .2)):
            echo[int(d * SR):int(d * SR) + len(q)] += q * g
        place(out, low(echo, 4200), t, db(r.uniform(-40, -32)))
        t += r.uniform(.9, 2.8)
    v = ts(.14)
    for a, b, step, g, hz in ((2.3, 10.3, .51, -25, 320), (12.9, 17.0, .47, -21, 620), (B['step_out'] + .15, B['step_out'] + 1.2, .5, -24, 560), (B['plain'], B['plain'] + .8, .42, -22, 560)):
        for k, t in enumerate(np.arange(a, b, step)):                                                      # moss first, then stone
            place(out, norm(low(rnd.standard_normal(len(v)), hz + 70 * (k % 2)) * np.exp(-v * 36)), t, db(g))
    for k in (.744, 1.075, 1.405):                                                                         # her knuckles on a very large bronze door
        place(out, tap(250), B['top'] + k, db(-17))
        place(out, bell(98, 1.8, 3), B['top'] + k, db(-20))
    place(out, thump(52, 1.3), S[2] - .02, db(-14))
    place(out, swish(.45, 2600, .4), B['spin'] - .05, db(-20))                                              # round she goes
    for k in (.86, 1.42, 1.98):                                                                             # the Keeper's three slow steps, and a long robe over moss
        t = B['step_out'] + .22 + k - .5
        place(out, norm(low(rnd.standard_normal(len(v)), 420) * np.exp(-v * 30)), t + .2, db(-24))
        place(out, swish(.6, 1500, .45), t - .1, db(-31))
    for nm, hz in (('bone', 146.8), ('muscle', 174.6), ('nerve', 220.0)):                                   # stone wakes, and rings
        place(out, thump(58, .9), B[nm] - .05, db(-13))
        for m, g in ((1, -19), (2, -23), (3, -27), (4.02, -30)):
            place(out, bell(hz * m, 3.4, 1.4), B[nm], db(g))
    for j in range(24):
        place(out, bell(587.3 * 2 ** ([0, 3, 5, 7, 10][j % 5] / 12 + j // 10), 1.6, 3), B['all'] + .06 * j, db(-32))
    place(out, thump(46, 1.4), B['dark'], db(-12))                                                          # and out
    place(out, swish(.9, 1600, .12), B['dark'] - .04, db(-19))
    y = ts(L - B['hush'])                                                                                   # the held breath
    d = sum(a * np.sin(2 * np.pi * f * y + 2 * np.sin(2 * np.pi * r_ * y)) for f, a, r_ in ((55, 1, .11), (82.6, .5, .07), (110.4, .25, .16)))
    place(out, (norm(d) * np.minimum(1, y / 4)).astype(np.float32), B['hush'], db(-25))
    return out[:n]


def build_audio():
    n = int(LENGTH * SR) + SR // 2
    v = decode(os.path.join(OUT, 'voice_vk.wav'))[:n]
    v = np.pad(v, (0, n - len(v)))
    talk = E.speech_env(n)
    m = decode(os.path.join(OUT, 'music_vk.mp3'))[:n]
    m = np.pad(m, (0, n - len(m)))
    out = v + effects(n) * (1 - .35 * talk) + m * (1 - .6 * talk) * env(n, [(0, db(-3)), (B['front'], db(-5)), (B['top'], db(-6)), (B['bone'] - .4, db(-5)), (B['bone'], db(-2)), (B['dark'], db(-5)),
                                                                          (B['stare'], db(-5)), (B['push'] + 2, db(-6)), (LENGTH, db(-4))])
    out *= env(n, [(0, 1), (B['black'], 1), (B['black'] + .06, 0), (LENGTH, 0)])                             # black, and not a sound
    out = np.tanh(out / .9) * .9
    path = os.path.join(OUT, 'mix_vk.wav')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
    p.communicate(out.astype(np.float32).tobytes())
    e = [20 * np.log10(np.sqrt(np.mean(out[int(a * SR):int(b * SR)] ** 2)) + 1e-9) for a, b in ((0, 5), (B['bone'], B['all'] + 2), (S[6], E_[6]), (S[9], E_[9]), (B['push'], B['black']))]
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


def frame(src, f):
    t = f / FPS
    if t >= B['black']:
        return np.zeros((H, W, 3), np.uint8)
    img = cv2.imread(os.path.join(src, f'f{f:04d}.png'))
    if img.shape[1] != W:
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
    return P.finish(glow(img), t)


NAMES = dict(src='frames_vk', draft='vault_keeper_draft.mp4', full='vaultkeeper.mp4', mid='graded_vk.mkv')               # encode_dl.py puts its own here


def main():
    draft = '--draft' in sys.argv
    src = os.path.join(HERE, sys.argv[sys.argv.index('--draft') + 1] if draft else NAMES['src'])
    step = 2 if draft else 1
    fs = range(0, FRAMES, step)
    missing = [f for f in fs if not os.path.exists(os.path.join(src, f'f{f:04d}.png'))]
    if missing:
        raise SystemExit(f'{len(missing)} frames missing, first {missing[:5]}')
    bad = [f for f in fs if open(os.path.join(src, f'f{f:04d}.png'), 'rb').read()[-8:-4] != b'IEND']             # cut off while it was being saved
    if bad:
        raise SystemExit(f'{len(bad)} frames damaged: delete them and run render_vk.py again: {bad[:9]}')
    audio = build_audio()
    pipe = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS / step), '-i', '-']
    out = os.path.join(HERE, NAMES['draft' if draft else 'full'])
    mid = os.path.join(OUT, NAMES['mid'])
    tail = ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '22', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-t', f'{LENGTH:.3f}',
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
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mid, *aud, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{rate}k', '-pix_fmt', 'yuv420p',
                            '-pass', str(n), '-passlogfile', os.path.join(HERE, 'x264_vk'), '-movflags', '+faststart', *(['-f', 'null', 'NUL'] if n == 1 else [out])], check=True)
        os.remove(mid)
    print(out, round(os.path.getsize(out) / 1048576, 1), 'MB', len(fs), 'frames')


if __name__ == '__main__':
    print(build_audio()) if '--audio' in sys.argv else main()
