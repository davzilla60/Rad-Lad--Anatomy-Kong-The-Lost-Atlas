"""Sound, title card, grade and encode for the World 2 opening film (muscle3d.py). Built on encode_b1.py / encode_b2.py.

  python anim/encode_m1.py --draft <frames folder>   a quick look: every other frame, half size (muscle_mayhem_intro_draft.mp4)
  python anim/encode_m1.py                           anim/muscle1.mp4 from frames_m1/ (kept under 20 MB for jsDelivr)
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

import encode_b1 as P
from encode_b1 import E, HERE, VOICE, SR, FPS, W, H, low, norm, env, db, place, decode, loop_to

OUT = os.path.join(VOICE, 'muscle_out')
load = lambda n: json.load(open(os.path.join(VOICE, n), encoding='utf-8'))
SCHED, STEPS = load('muscle_schedule.json'), load('muscle_steps.json')
LENGTH, B, ROWS, WORDS = SCHED['length'], SCHED['beats'], SCHED['lines'], SCHED['words']
FRAMES = int(round(LENGTH * FPS))
P.B, P.LENGTH = B, LENGTH
P._CARD = P.card('MUSCLE MAYHEM', 'TUTORIAL')
E.FADES = [(0, 1.0, 'in'), (LENGTH - 1.1, LENGTH, 'out')]
E.ROWS, E.LENGTH = ROWS, LENGTH
rnd = np.random.default_rng(21)
ts = lambda d: np.arange(int(d * SR)) / SR
hiss = lambda x: rnd.standard_normal(len(x))


def tap(pitch=520):
    """A wooden stick on springy ground."""
    x = ts(.2)
    s = sum(a * np.sin(2 * np.pi * pitch * m * x) * np.exp(-x * k) for m, a, k in ((1, 1, 48), (2.7, .5, 80), (.32, .9, 30)))
    return norm(s + .35 * hiss(x) * np.exp(-x * 300))


def pop(f0, f1, d=.13):
    x = ts(d)
    return norm(np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * (x / d) ** .6) / SR) * np.sin(np.pi * np.minimum(1, x / d) ** .5) ** 1.3)


def creak(d, f0, f1):
    """Something elastic drawing tight: a slow rubbery groan."""
    x = ts(d)
    f = f0 + (f1 - f0) * (x / d) + 6 * np.sin(2 * np.pi * 3.1 * x)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = sum(np.sin(ph * m) / m for m in (1, 2, 3, 4, 5)) * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(9 + 22 * x / d) / SR))
    return norm(low(s, 900) * np.sin(np.pi * x / d) ** .8)


def thump(f=62, d=.7):
    x = ts(d)
    return norm(np.sin(2 * np.pi * np.cumsum(f + 40 * np.exp(-x * 26)) / SR) * np.exp(-x * 7) * np.minimum(1, x / .012))


def swish(d, hz, peak=.5):
    x = ts(d)
    return norm(low(hiss(x), hz) * np.interp(x / d, [0, peak, 1], [0, 1, 0]) ** 1.6)


def chalk(d):
    """Chalk on slate: quick little scratches."""
    x = ts(d)
    n = hiss(x)
    hp = n - low(n, 2600)
    e = np.clip(np.sin(2 * np.pi * 6.5 * x + 2 * np.sin(2 * np.pi * 1.3 * x)), 0, 1) ** .6
    return norm(low(hp, 6500) * e * np.minimum(1, np.minimum(x, d - x) / .05))


def effects(n):
    out = np.zeros(n + SR * 6, np.float32)
    t = 1.0
    while t < LENGTH - 3:                                                           # the land itself, far off: soft creaks and round, low thumps
        place(out, creak(rnd.uniform(1.2, 2.2), rnd.uniform(48, 70), rnd.uniform(80, 120)), t, db(rnd.uniform(-35, -29)))
        place(out, thump(rnd.uniform(44, 60)), t + rnd.uniform(1.3, 2.0), db(rnd.uniform(-27, -22)))
        t += rnd.uniform(3.4, 5.6)
    for i, t in enumerate((B['tap1'], B['tap2'], B['tap3'])):
        place(out, tap(), t, db(-15 + 1.5 * i))
    v = ts(1.5)                                                                     # gold dust: little bells winding upward, then a bright one as he lands
    for j in range(13):
        hz = 784 * 2 ** ([0, 2, 4, 7, 9][j % 5] / 12 + j // 5)
        g = (np.sin(2 * np.pi * hz * v) + .3 * np.sin(2 * np.pi * hz * 2.76 * v) * np.exp(-v * 9)) * np.exp(-v * 4.5) * np.minimum(1, v / .004)
        place(out, g.astype(np.float32), B['dust'] + .1 + (B['formed'] - B['dust'] - .1) * (j / 13) ** .9, db(-32 + .5 * j))
    for hz in (1046.5, 1318.5, 1568.0, 2093.0):
        place(out, (np.sin(2 * np.pi * hz * v) * np.exp(-v * 3.4) * np.minimum(1, v / .004)).astype(np.float32), B['tap3'] + .02, db(-28))
    place(out, swish(B['tap3'] - B['dust'], 3200, .9), B['dust'], db(-23))
    place(out, thump(80, .5), B['tap3'], db(-14))
    for t in STEPS:
        place(out, tap(rnd.uniform(470, 540)), t, db(-23))
    x = ts(.12)
    for a, b, g in ((5.6, B['stop'], -29), (138.0, LENGTH - 2, -34)):                # her boots
        for k, t in enumerate(np.arange(a, b, .52)):
            place(out, norm(low(hiss(x), 300 + 60 * (k % 2)) * np.exp(-x * 40)), t, db(g))
    place(out, creak(1.9, 70, 190), B['bridge'], db(-13))                           # the bridge draws tight
    place(out, thump(50, 1.1), B['bridge'] + 1.85, db(-8))
    x = ts(1.3)
    place(out, norm(np.sin(2 * np.pi * (98 + 5 * np.sin(2 * np.pi * 5 * x)) * x) * np.exp(-x * 3.2)), B['bridge'] + 1.85, db(-19))
    for t in (B['knock1'], B['knock2']):
        place(out, tap(560), t, db(-10))
    place(out, pop(180, 900, .16), B['pop'], db(-8))
    place(out, thump(90, .4), B['pop'], db(-13))
    place(out, swish(.5, 2400, .3), B['pop'], db(-23))
    place(out, swish(.45, 1500, .8), B['unfold'], db(-22))
    for t, g in ((B['unfold'] + .33, -12), (B['unfold'] + .5, -19), (B['panel'] + .3, -12), (B['panel'] + .62, -18), (B['panel'] + .95, -24)):    # wood claps home
        place(out, tap(290), t, db(g))
    place(out, chalk(1.3), B['open'], db(-27))
    for k, t in WORDS.items():
        place(out, chalk(1.1), t, db(-29))
    d = B['stop_talk'] - WORDS['extensor'] - .4
    place(out, chalk(d), WORDS['extensor'] + .4, db(-29))
    place(out, swish(.35, 3000, .5), B['flick'], db(-20))
    x = ts(B['rolled'] - B['roll'])
    u = x / x[-1]
    r = hiss(x) * (.35 + .65 * np.clip(np.sin(2 * np.pi * np.cumsum(9 + 26 * u) / SR), 0, 1))
    place(out, norm(low(r, 1500) * np.minimum(1, u / .1) * (1 - u) ** .3), B['roll'], db(-19))
    x = ts(B['gone'] - B['rolled'])
    place(out, norm(np.sin(2 * np.pi * np.cumsum(500 + 900 * x / x[-1] + 60 * np.sin(2 * np.pi * 11 * x)) / SR) * np.sin(np.pi * x / x[-1])), B['rolled'], db(-28))
    place(out, pop(420, 1500, .10), B['gone'], db(-11))
    return out[:n]


# ------------------------------------------------------------------ his entrance
_MAGIC = {}


def arrive(img, f, t, src):
    """Gold dust winds in over the path and he forms out of it, boots first; his stick strikes and it bursts away."""
    p = os.path.join(src, 'gone', f'f{f:04d}')
    if not os.path.exists(p + '.json'):
        return img
    x0, y0, x1, y1, tx, ty = json.load(open(p + '.json'))
    if not _MAGIC:
        r = np.random.default_rng(4)
        nz = sum(cv2.resize(r.random((H // c + 2, W // c + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * a for c, a in ((26, .5), (9, .3), (4, .2)))
        _MAGIC.update(n=nz, d=r.random((1100, 8)), b=r.random((150, 6)))
    out, glow = img.astype(np.float32), np.zeros((H, W), np.float32)
    ph, cx = y1 - y0, (x0 + x1) / 2
    k = (t - B['form']) / (B['formed'] - B['form'])
    him = None
    if 0 <= k <= 1.1 and os.path.exists(p + '.png'):
        gone = cv2.imread(p + '.png')
        if gone.shape[1] != W:
            gone = cv2.resize(gone, (W, H), interpolation=cv2.INTER_CUBIC)
        gone = gone.astype(np.float32)
        yy = np.arange(H, dtype=np.float32)[:, None]
        when = np.clip((y1 - yy) / ph, 0, 1) * .76 + _MAGIC['n'] * .24
        e = k * 1.16 - .08
        m = np.clip((e - when) / .035 + .5, 0, 1)[..., None]
        him = np.clip((cv2.GaussianBlur(np.abs(out - gone).max(2), (0, 0), 2) - 14) / 26, 0, 1)
        him[int(y1) + 6:] = 0                                                      # (not his shadow on the path)
        xl, xr = min(x0 + (x1 - x0) * .1, tx - 8), max(x1 - (x1 - x0) * .1, tx + 8)          # only on him: the light on the land differs too
        xx = np.arange(W, dtype=np.float32)[None]
        him = him * np.clip((xx - xl) / 12, 0, 1) * np.clip((xr - xx) / 12, 0, 1)
        edge = np.exp(-((when - e) / .022) ** 2) * him
        glow += edge * .42
        out = gone * (1 - m) + out * m
    fig = 0 if him is None else him * m[..., 0]
    back, front = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    for u in _MAGIC['d']:                                                          # the dust: round and in, rising with the edge that forms him
        born = B['dust'] + (B['formed'] - .25 - B['dust']) * u[0]
        q = (t - born) / (.7 + .6 * u[1])
        if not 0 <= q <= 1:
            continue
        a = u[2] * 6.283 + (4.2 + 2.5 * u[3]) * q
        r = (.13 + .42 * (1 - q) ** 1.2 * (.5 + u[4])) * ph
        top = np.clip(.45 + 1.0 * (born - B['dust']) / (B['formed'] - B['dust']), 0, 1.05)
        x, y = cx + np.cos(a) * r, y1 - top * (.15 + .85 * u[5]) * (.3 + .7 * q) * ph + np.sin(a) * r * .22
        rad = (1.3 + 3.0 * u[6] ** 2) * (.5 + .5 * np.sin(np.pi * q))
        cv2.circle(front if np.sin(a) > 0 else back, (int(x * 8), int(y * 8)), int(rad * 8), float(np.sin(np.pi * q) * (.65 + .35 * np.sin(t * 30 + u[7] * 20))), -1, cv2.LINE_AA, 3)
    glow += front + back * (1 - fig)
    w = np.clip((t - B['dust']) / .4, 0, 1) * np.clip((B['step'] + .1 - t) / .5, 0, 1)      # a turning ring of light on the ground
    if w > 0:
        ring = np.zeros((H, W), np.float32)
        for j in range(3):
            a0 = np.degrees(t * 4.4) + j * 120
            cv2.ellipse(ring, (int(cx), int(y1 - .01 * ph)), (int(.30 * ph), int(.075 * ph)), 0, a0, a0 + 85, 1.0, 2, cv2.LINE_AA)
        glow += ring * w * .8
    u = t - B['tap3']
    if 0 <= u < .8:                                                                # the strike
        q = u / .8
        ring = np.zeros((H, W), np.float32)
        cv2.ellipse(ring, (int(tx), int(ty)), (int(ph * (.05 + .75 * q ** .5)), int(ph * (.012 + .19 * q ** .5))), 0, 0, 360, 1.0, 3, cv2.LINE_AA)
        glow += ring * (1 - q) ** 1.5
        for b in _MAGIC['b']:
            a, v = b[0] * 6.283, ph * (.25 + .75 * b[1])
            e = 1 - (1 - q) ** 2.4
            x, y = cx + np.cos(a) * v * e, y1 - ph * b[2] * .95 + np.sin(a) * v * .25 * e + ph * .14 * q * q - ph * .1 * e
            cv2.circle(glow, (int(x * 8), int(y * 8)), int((1 + 2.4 * b[3] ** 2) * (1 - .6 * q) * 8), float((1 - q) * (.6 + .4 * np.sin(t * 28 + b[4] * 20))), -1, cv2.LINE_AA, 3)
        cv2.circle(glow, (int(tx), int(ty)), int(ph * .05 * (1 - q)) + 1, float((1 - q) ** 2), -1, cv2.LINE_AA)
    halo = cv2.GaussianBlur(glow, (0, 0), 14) * .55 + cv2.GaussianBlur(glow, (0, 0), 4) * .55
    # painted over as much as added: on this pale land, light alone would only bleach it
    h, g = np.clip(halo * .8, 0, .75)[..., None], np.clip(glow, 0, 1)[..., None]
    out = out * (1 - h) + np.array([38, 150, 250], np.float32) * h
    out = out * (1 - g) + np.array([135, 226, 255], np.float32) * g
    return out.clip(0, 255).astype(np.uint8)


def frame(src, f):
    img = cv2.imread(os.path.join(src, f'f{f:04d}.png'))
    if img.shape[1] != W:
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
    return P.finish(arrive(img, f, f / FPS, src), f / FPS)


def fit_score(m, n):
    """The score, fitted to the cut: it starts at once; the closing tune comes in on "Come along" (it was left silent there)
    and runs on, repeating itself where its bars match, so that its last chord lands under the title."""
    at = lambda t: int(t * SR)
    m = np.pad(m, (0, max(0, n - len(m))))[:n].copy()
    w = at(.8)
    k = np.linspace(0, np.pi / 2, w)
    head, c = m[at(1.35):], at(12.2)
    o = m.copy()
    o[:c] = head[:c]
    o[c:c + w] = head[c:c + w] * np.cos(k) + m[c:c + w] * np.sin(k)
    U0, U1, LATE = 136.42, 145.0, 1.7                                    # the closing tune in the score, and how much later its end should come
    q = m[at(U0):at(148.5)]
    h = SR // 100
    f = np.array([np.log10(np.abs(np.fft.rfft(q[i:i + 4096] * np.hanning(4096)))[2:400:3] + .01) for i in range(0, at(U1 - U0), h)])
    f -= f.mean(0)
    f /= np.linalg.norm(f, axis=1, keepdims=True)
    best = (-9, 0, 0)
    for P in range(560, 760):                                             # the repeat, in hundredths: a stretch that sounds most like the one P later
        s = (f[:len(f) - P] * f[P:]).sum(1)
        s = np.convolve(s, np.ones(60) / 60, 'valid')
        best = max(best, (float(s.max()), P, int(s.argmax())))
    sc, P, i = best
    a, b = i * h, (i + P) * h                                             # leave the first pass at b, rejoin at a
    d = max(range(-600, 601, 4), key=lambda d: float((q[a + 600 + d:a + 9600 + d] * q[b + 600:b + 9600]).sum()))
    a += d
    x = int(.12 * SR)
    k = np.linspace(0, np.pi / 2, x)
    tune = np.concatenate([q[:b], q[b:b + x] * np.cos(k) + q[a:a + x] * np.sin(k), q[a + x:]])
    t0 = at(U0 + LATE) - (b - a)
    print('closing tune from', round(t0 / SR, 2), 'repeat', P / 100, 'match', round(sc, 2))
    fade = at(2)
    o[t0 - fade:] = 0
    o[t0 - fade:t0] = m[t0 - fade:t0] * np.linspace(1, 0, fade)
    e = min(n, t0 + len(tune))
    o[t0:e] += tune[:e - t0]
    return o


def build_audio():
    n = int(LENGTH * SR) + SR // 2
    v = decode(os.path.join(OUT, 'voice_m1.wav'))[:n]
    v = np.pad(v, (0, n - len(v)))
    talk = E.speech_env(n)
    m = fit_score(decode(os.path.join(OUT, 'music_m1.mp3')), n)
    out = v + effects(n) * (1 - .35 * talk) + np.pad(m, (0, n - len(m))) * (1 - .62 * talk) * env(n, [
        (0, db(-3)), (B['tap1'] - 1, db(-3)), (B['tap1'], db(-9)), (S0 := ROWS[0]['start'], db(-6)), (B['look'], db(-5)), (B['bridge'], db(-2)), (B['sweep_end'], db(-5)),
        (B['knock1'], db(-6)), (B['pop'] + .3, db(-3)), (WORDS['rectus'], db(-4)), (B['stop_talk'] - .3, db(-2)), (B['stop_talk'] + .5, db(-12)), (B['gone'], db(-8)), (B['go'], db(-4)),
        (B['title'] - .2, db(-3)), (B['title'], db(-1)), (LENGTH - 1.2, db(-2)), (LENGTH, 0)])
    w = E.sfx('wind')
    if w is not None:
        out += loop_to(w, n, 1.5) * env(n, [(0, db(-21)), (B['awe'], db(-24)), (ROWS[0]['start'], db(-31)), (LENGTH, db(-31))])
    out = np.tanh(out / .9) * .9
    path = os.path.join(OUT, 'mix_m1.wav')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
    p.communicate(out.astype(np.float32).tobytes())
    return path


def main():
    draft = '--draft' in sys.argv
    src = os.path.join(HERE, sys.argv[sys.argv.index('--draft') + 1] if draft else 'frames_m1')
    step = 2 if draft else 1
    fs = range(0, FRAMES, step)
    missing = [f for f in fs if not os.path.exists(os.path.join(src, f'f{f:04d}.png'))]
    if missing:
        raise SystemExit(f'{len(missing)} frames missing, first {missing[:5]}')
    audio = build_audio()
    raw = ['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS / step), '-i', '-']
    out = os.path.join(HERE, 'muscle_mayhem_intro_draft.mp4' if draft else 'muscle1.mp4')
    mid = os.path.join(OUT, 'graded_m1.mkv')
    tail = ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', '24', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-t', f'{LENGTH:.3f}',
            '-movflags', '+faststart', out] if draft else ['-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '8', mid]
    p = subprocess.Popen(raw + tail, stdin=subprocess.PIPE)
    for f in fs:
        p.stdin.write(frame(src, f).tobytes())
    p.stdin.close()
    p.wait()
    if not draft:
        rate = int((18.6 * 8 * 1048.576 - 112 * LENGTH) / LENGTH)                        # all of it in 18.6 MB
        for n in (1, 2):
            aud = ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '112k', '-t', f'{LENGTH:.3f}'] if n == 2 else ['-an']
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mid, *aud, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{rate}k', '-pix_fmt', 'yuv420p',
                            '-pass', str(n), '-passlogfile', os.path.join(HERE, 'x264_m1'), '-movflags', '+faststart',
                            *(['-f', 'null', 'NUL'] if n == 1 else [out])], check=True)
        os.remove(mid)
    print(out, round(os.path.getsize(out) / 1048576, 1), 'MB', len(fs), 'frames')


if __name__ == '__main__':
    if '--audio' in sys.argv:
        print(build_audio())
    elif '--look' in sys.argv:                                                     # graded stills with the title, from stills_m1
        for t in map(float, sys.argv[-1].split(',')):
            cv2.imwrite(os.path.join(HERE, 'stills_m1', f'g{t:06.2f}.jpg'), P.finish(cv2.imread(os.path.join(HERE, 'stills_m1', f't{t:06.2f}.png')), t))
    else:
        main()
