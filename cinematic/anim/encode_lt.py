"""Sound, glow, grade and encode for the lieutenants' scene (lieut3d.py). Built like encode_lt.py.

  python anim/encode_lt.py --draft frames_lt_draft   lieut_draft.mp4 (every other frame, half size)
  python anim/encode_lt.py                           lieutenants.mp4 from frames_lt/
  python anim/encode_lt.py --audio                   the mix only
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

import encode_m1 as M
from encode_m1 import P, E, HERE, VOICE, SR, FPS, W, H, low, norm, env, db, place, decode, tap, thump, swish, pop

OUT = os.path.join(VOICE, 'lieut_out')
load = lambda n: json.load(open(os.path.join(VOICE, n), encoding='utf-8'))
SCHED, STEPS = load('lieut_schedule.json'), []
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


def effects(n):
    """All made here: the set waking up, the fight through its small speaker, his steps, the blow, the set dying."""
    out = np.zeros(n + SR * 6, np.float32)
    noise = lambda d: rnd.standard_normal(int(d * SR))
    thin = lambda y: y - low(y, 500)                                             # through a small speaker
    place(out, tap(300), B['on'] - .05, db(-13))                                 # the switch, the tube
    x = ts(.7); place(out, norm(noise(.7)[:len(x)] * np.exp(-x * 5)), B['on'], db(-25))
    x = ts(.9); place(out, norm(np.sin(2 * np.pi * np.cumsum(180 + 1500 * (1 - np.exp(-x * 7))) / SR) * np.exp(-x * 4)), B['on'], db(-33))
    x = ts(B['hit'] - B['on']); hum = np.sin(2 * np.pi * 100 * x) + .4 * np.sin(2 * np.pi * 200 * x) + .15 * norm(low(rnd.standard_normal(len(x)), 900))
    place(out, (norm(hum) * np.minimum(1, x / .5)).astype(np.float32), B['on'], db(-40))
    a = B['on'] + .45                                                            # the fight, as lieut3d.shot_tv cuts it
    for j in range(9): place(out, thin(bell(523 * 2 ** ((0, 3, 7, 10, 12)[j % 5] / 12 + j // 5), .5, 8)), a + .15 + j * .2, db(-27))
    for t0, d, g in ((a + 2.4, .85, -19), (a + 3.05, .5, -17)):
        x = ts(d); y = norm(noise(d)[:len(x)] * (rnd.random(len(x) // 400 + 1).repeat(400)[:len(x)] > .45) * np.exp(-x * 3)); place(out, thin(y).astype(np.float32), t0, db(g))
    place(out, thin(thump(120, .5)), a + 3.1, db(-15)); place(out, thin(pop(700, 180, .3)), a + 4.8, db(-22))
    for t0 in (a + 2.2, a + 4.3): x = ts(.14); place(out, norm(noise(.14)[:len(x)] * np.exp(-x * 14)), t0 - .05, db(-28))
    for q in (.15, .3): y = ts(.07); place(out, norm(np.sin(2 * np.pi * 1250 * y) * np.exp(-y * 30)), S[1] - .5 + q, db(-34))
    x = ts(.8); fq = 95 + 40 * np.sin(2 * np.pi * 3.1 * x) + 60 * x; cr = np.sign(np.sin(2 * np.pi * np.cumsum(fq) / SR)) * np.exp(-((x - .35) / .2) ** 2)      # leather gives as he rises
    place(out, norm(low(cr, 900)).astype(np.float32), B['rise'] + .05, db(-27)); place(out, swish(.7, 900, .6), B['rise'] + .2, db(-24))
    d = B['up'] + .75 - B['rise'] - .5
    for j in range(3):                                                           # three heavy boots
        t0 = B['rise'] + .5 + d * (.3 + .27 * j); place(out, thump(62, .5), t0, db(-11)); place(out, tap(210), t0, db(-19))
    place(out, swish(.45, 1500, .7), B['then'], db(-25)); place(out, swish(.5, 1800, .8), B['wind'] - .1, db(-16))
    x = ts(2.6); boom = np.sin(2 * np.pi * np.cumsum(34 + 60 * np.exp(-x * 9)) / SR) * np.exp(-x * 1.9); place(out, norm(np.tanh(2.2 * boom)).astype(np.float32), B['hit'], db(-2))       # the weight of it
    for f, g in ((410, -17), (633, -19), (947, -22)): place(out, bell(f, 1.6, 4), B['hit'], db(g))                                                                                    # metal in the gloves
    for j in range(34):                                                                                                                                                               # red sparks spit and fall
        d = rnd.uniform(.012, .05); x = ts(d); place(out, norm(thin(noise(d)[:len(x)]) * np.exp(-x * 60)).astype(np.float32), B['hit'] + .02 + 1.0 * (j / 34) ** 1.6 + rnd.uniform(0, .03), db(-16 - 12 * j / 34))
    x = ts(.4); place(out, norm(np.sign(np.sin(2 * np.pi * np.cumsum(120 + 70 * np.sin(2 * np.pi * 37 * x)) / SR)) * (rnd.random(len(x) // 300 + 1).repeat(300)[:len(x)] > .35) * np.exp(-x * 8)).astype(np.float32), B['hit'], db(-20))
    x = ts(B['hit'] - B['wind'] + .5); u = x / x[-1]; place(out, norm(np.sin(2 * np.pi * np.cumsum(70 + 260 * u ** 2) / SR) * u ** 2 * (.7 + .3 * np.sin(2 * np.pi * 24 * x))).astype(np.float32), B['wind'] - .5, db(-22))   # the vials wind up
    place(out, thump(58, .55), B['step'] + .45, db(-10)); place(out, tap(210), B['step'] + .45, db(-17))                                 # one boot into the light
    place(out, thump(40, 2.4), B['hit'], db(-1)); place(out, thump(75, .6), B['hit'], db(-4)); x = ts(.12); place(out, norm(low(noise(.12)[:len(x)], 2500) * np.exp(-x * 45)), B['hit'], db(-7))
    x = ts(B['dark'] - B['hit']); place(out, norm(noise(3)[:len(x)] * np.minimum(1, x / .01) * np.exp(-x * 1.2)), B['hit'] + .02, db(-15))      # static
    x = ts(.7); place(out, norm(np.sin(2 * np.pi * np.cumsum(1500 * np.exp(-x * 5) + 50) / SR) * np.exp(-x * 5)), B['dark'] - .15, db(-19)); place(out, thump(90, .3), B['dark'], db(-15))
    for q, f in ((.55, 2100), (.72, 2750), (1.15, 2350), (1.24, 3100), (1.75, 2600)): place(out, bell(f, .35, 14), B['dark'] + q, db(-27))                         # bits of it on the floor
    return out[:n]


def stretch(m, hit0=33.76):
    """The score was written for a blow at 33.76 s. The last 2.9 s before it run a little slower, so its hit still lands with his."""
    a, b = int((hit0 - 2.9) * SR), int(hit0 * SR); k = 2.9 / (2.9 + B['hit'] - hit0)
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k:.5f}', '-f', 'f32le', '-'], input=m[a:b].astype(np.float32).tobytes(), capture_output=True, check=True)
    q = np.frombuffer(p.stdout, np.float32); want = int(B['hit'] * SR) - a; q = np.pad(q, (0, max(0, want - len(q))))[:want].copy(); f = 480; r = np.linspace(0, 1, f); q[:f] = q[:f] * r + m[a:a + f] * (1 - r); q[-f:] = q[-f:] * (1 - r) + m[b - f:b] * r
    return np.concatenate([m[:a], q, m[b:]])


def build_audio():
    n = int(LENGTH * SR) + SR // 2
    v = decode(os.path.join(OUT, 'voice_lt.wav'))[:n]
    v = np.pad(v, (0, n - len(v)))
    talk = E.speech_env(n)
    m = stretch(decode(os.path.join(OUT, 'music_lt.mp3')))[:n]
    m = np.pad(m, (0, n - len(m)))
    out = v + effects(n) * (1 - .3 * talk) + m * (1 - .55 * talk) * env(n, [(0, db(-6)), (B['pull'], db(-3)), (S[1], db(-5)), (B['rise'], db(-3)), (B['then'], db(-2)), (B['hit'], db(-2)), (B['dark'] + .5, db(-6)), (LENGTH, db(-6))])
    out *= env(n, [(0, 1), (LENGTH - .8, 1), (LENGTH - .05, 0), (LENGTH, 0)])
    out = np.tanh(out / .9) * .9
    path = os.path.join(OUT, 'mix_lt.wav')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
    p.communicate(out.astype(np.float32).tobytes())
    e = [20 * np.log10(np.sqrt(np.mean(out[int(a * SR):int(b * SR)] ** 2)) + 1e-9) for a, b in ((0, 6), (S[0], E_[0]), (S[3], E_[3]), (B['hit'], B['hit'] + .6), (S[4], E_[4]))]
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
    return P.finish(glow(img), t)


frame = raw


def main():
    draft = '--draft' in sys.argv
    src = os.path.join(HERE, sys.argv[sys.argv.index('--draft') + 1] if draft else 'frames_lt')
    step = 2 if draft else 1
    fs = range(0, FRAMES, step)
    missing = [f for f in fs if not os.path.exists(os.path.join(src, f'f{f:04d}.png'))]
    if missing:
        raise SystemExit(f'{len(missing)} frames missing, first {missing[:5]}')
    audio = build_audio()
    pipe = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS / step), '-i', '-']
    out = os.path.join(HERE, 'lieut_draft.mp4' if draft else 'lieutenants.mp4')
    keys = []
    mid = os.path.join(OUT, 'graded_lt.mkv')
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
                            '-pass', str(n), '-passlogfile', os.path.join(HERE, 'x264_lt'), '-movflags', '+faststart', *(['-f', 'null', 'NUL'] if n == 1 else [out])], check=True)
        os.remove(mid)
    print(out, round(os.path.getsize(out) / 1048576, 1), 'MB', len(fs), 'frames')


if __name__ == '__main__':
    print(build_audio()) if '--audio' in sys.argv else main()
