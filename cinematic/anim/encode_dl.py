"""Sound, time-stop grade and encode for the fight (duel3d.py). Built on encode_vk.py.

  python anim/encode_dl.py --draft frames_dl_draft   vault_fight_draft.mp4 (every other frame, half size)
  python anim/encode_dl.py                           vaultfight.mp4 from frames_dl/
  python anim/encode_dl.py --audio                   the mix only

What lives in the world (water, insects, birds) is written in world time and played through the film's warp: when she stops time it stops, when she winds it back it runs backwards.
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np

import encode_vk as VK
from encode_vk import P, E, M, HERE, VOICE, SR, FPS, W, H, low, norm, env, db, place, decode, tap, thump, swish, bell, bird, ts, glow

OUT = os.path.join(VOICE, 'duel_out')
SCHED = json.load(open(os.path.join(VOICE, 'duel_schedule.json'), encoding='utf-8'))
LENGTH, B, ROWS, WARP = SCHED['length'], SCHED['beats'], SCHED['lines'], SCHED['warp']
S = {r['n']: r['start'] for r in ROWS}
FRAMES = int(round(LENGTH * FPS))
M.B = B
P.B, P.LENGTH = dict(B, title=1e9), LENGTH
E.FADES, E.ROWS, E.LENGTH = [(0, 1.0, 'in'), (B['fade'], B['black'], 'out')], ROWS, LENGTH
rnd = np.random.default_rng(21)
U = lambda t: np.interp(t, [a for a, _ in WARP], [b for _, b in WARP])
hiss = lambda n: rnd.standard_normal(n).astype(np.float32)
clack = lambda hz, k=60: norm(sum(a * np.sin(2 * np.pi * hz * m * ts(.16)) * np.exp(-ts(.16) * k * q) for m, a, q in ((1, 1, 1), (2.31, .6, 1.5), (3.9, .35, 2.2))) + .25 * low(hiss(len(ts(.16))), 5000) * np.exp(-ts(.16) * 200))


def rattle(d, n, lo=500, hi=1300, seed=1, rise=1.0):
    r = np.random.default_rng(seed)
    out = np.zeros(int((d + .3) * SR), np.float32)
    for t in np.sort(r.uniform(0, 1, n) ** rise) * d:
        c = clack(r.uniform(lo, hi), r.uniform(50, 110)) * r.uniform(.3, 1)
        i = int(t * SR)
        out[i:i + len(c)] += c[:len(out) - i]
    return norm(out)


def growl(d, hz=62, seed=1):
    x = ts(d)
    r = np.random.default_rng(seed)
    f = hz * (1 + .12 * np.sin(2 * np.pi * 1.1 * x + seed)) * (1 + .05 * low(r.standard_normal(len(x)), 12) / .02 * .1)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.55 + .45 * np.sin(2 * np.pi * 23 * x))
    return norm(low(s.astype(np.float32) + .5 * hiss(len(x)), 480) * np.sin(np.pi * x / d) ** .6)


def snarl(seed=1):
    x = ts(.55)
    f = np.interp(x, [0, .12, .55], [120, 210, 80]) * (1 + .03 * seed)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 37 * x))
    return norm(low(s.astype(np.float32) + .8 * hiss(len(x)), 1300) * np.interp(x, [0, .05, .3, .55], [0, 1, .7, 0]))


def crash(d=1.2, hz=700):
    x = ts(d)
    return norm(low(hiss(len(x)), hz) * np.exp(-x * 5) + .7 * np.sin(2 * np.pi * np.cumsum(48 + 50 * np.exp(-x * 22)) / SR) * np.exp(-x * 5))


def shimmer(d, up=True):
    x = ts(d)
    k = x / d if up else 1 - x / d
    return norm(sum(np.sin(2 * np.pi * f * x * (1 + .002 * i)) * (.5 + .5 * np.sin(2 * np.pi * (3 + i) * x)) for i, f in enumerate((880, 1318, 1760, 2637))) * k ** 1.6 * np.minimum(1, (d - x) / .05))


def whoosh_low(d=.8, down=True):
    """The world running down: a big soft tone that sinks, or climbs."""
    x = ts(d)
    f = np.geomspace(320, 38, len(x)) if down else np.geomspace(38, 300, len(x))
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / d) ** .5)


def world(n):
    """Water, insects and birds, in world time, then bent."""
    L = LENGTH + 12
    x = ts(L)
    w = hiss(len(x))
    a = norm(low(w, 900) + .4 * low(np.roll(w, 999), 2600)) * db(-25)
    a += (np.sin(2 * np.pi * 4300 * x) * (.5 + .5 * np.sin(2 * np.pi * 21 * x)) * (.5 + .5 * np.sin(2 * np.pi * .37 * x)) ** 2).astype(np.float32) * db(-47)
    r = np.random.default_rng(9)
    a = np.pad(a, (0, SR * 4))
    for t0, t1 in ((1, U(B['palm']) - 1), (U(B['birds']), U(LENGTH))):                      # no bird sings while there are wolves about
        t = t0
        while t < t1:
            place(a, low(bird(int(r.integers(3)), r), 4200), t, db(r.uniform(-40, -33)))
            t += r.uniform(.8, 2.6)
    t = np.arange(n) / SR
    u = U(t)
    rate = np.abs(np.gradient(u) * SR)
    g = np.interp(np.arange(n), np.arange(0, n, 256), np.convolve(rate[::256], np.ones(9) / 9, 'same')[:len(range(0, n, 256))])
    lift = env(n, [(0, 1), (B['lean'], 1), (B['drown'], 1.4), (B['drown'] + .9, 7.5), (B['fade'], 7.5), (B['black'], 3.2), (LENGTH, 0)])   # and at the end the waterfall has it all
    return (np.interp(u * SR, np.arange(len(a)), a) * np.minimum(1, g ** .7) * lift).astype(np.float32)


def effects(n):
    out = np.zeros(n + SR * 8, np.float32)
    v = ts(.14)
    step = lambda t, g, hz: place(out, norm(low(hiss(len(v)), hz) * np.exp(-v * 36)), t, db(g))
    for k, t in enumerate(np.arange(B['leave'] + .55, B['halt'] - .05, .52)):                # down the stair
        step(t, -19, 560 + 70 * (k % 2))
    for a, b in ((B['halt'] + .9, B['turn'] - .8), (B['freeze'] + 1.2, B['thaw'] - .7), (S[7] - .1, B['rib1']), (B['stop'] + 1.1, B['reach'] - .4)):
        for t in np.arange(a, b, .62):                                                        # the Keeper's slow steps, and the long robe
            step(t, -26, 420)
            place(out, swish(.6, 1500, .45), t - .2, db(-32))
    # the signs, the eyes, the pack
    for j in range(7):
        place(out, clack(700 + 130 * j, 40), B['palm'] + .75 + .16 * j, db(-20))
        place(out, bell(330 * 2 ** ([0, 3, 7, 10, 12, 15, 19][j] / 12), 1.8, 2.5), B['palm'] + .78 + .16 * j, db(-28))
    for i in range(3):
        place(out, thump(58, .8), B['eyes'] + .25 * i, db(-14))
        place(out, growl(2.6, 58 + 9 * i, i + 1), B['eyes'] + .1 + .7 * i, db(-19))
        place(out, rattle(5.2, 40, 500, 1200, 30 + i), B['pack'] + .8 + .5 * i, db(-25))
    for i, (t, d, g) in enumerate(((B['eyes'] + 1.0, .5, -25), (B['eyes'] + 1.7, .7, -22), (B['pack'] - .1, 1.1, -14), (B['pack'] + .45, .8, -16), (B['pack'] + 1.0, .7, -17), (B['pack'] + 1.6, .9, -19), (B['pack'] + 2.3, .8, -21))):      # leaves: something is coming through
        place(out, swish(d, 5200, .3) * (.55 + .45 * np.sign(np.sin(2 * np.pi * (17 + 3 * i) * ts(d)))).astype(np.float32), t, db(g))
        place(out, rattle(d, 14, 1800, 3600, 60 + i), t + .05, db(g - 9))
    place(out, snarl(3), B['pack'] + .55, db(-15))
    for i, t in enumerate((S[4] + .9, S[5] - .5, S[6] - .9)):
        place(out, growl(1.7, 55 + 8 * i, i + 5), t, db(-20))
    place(out, swish(.35, 2200, .4), S[6] - .2, db(-19))
    for i in range(3):                                                                       # and they go
        place(out, snarl(i + 1), B['charge'] + .12 * i, db(-15))
    for t in np.arange(B['charge'] + .2, B['leap'], .085):
        place(out, clack(rnd.uniform(260, 520), 70), t, db(rnd.uniform(-22, -16)))
    place(out, snarl(2), B['leap'] - .1, db(-11))
    place(out, swish(.5, 1500, .7), B['leap'], db(-16))
    # every time she bends time: a bronze bell, and the world running down
    for a, b, g in ((B['freeze'], B['thaw'], 0), (B['slow'], B['slowend'], -3), (B['rewind'], B['rewound'], 0), (B['stop'], B['start'], 2)):
        for m_, q in ((1, -11), (2.01, -16), (3.02, -20)):
            place(out, bell(110 * m_, 5, .9), a, db(q + g))
        place(out, whoosh_low(.7), a - .10, db(-11 + g))
        place(out, whoosh_low(.55, False), b - .38, db(-14 + g))
        place(out, shimmer(.5), b - .48, db(-24))
        for k, t in enumerate(np.arange(a + .7, b - .3, .5)):                                 # tick, tock
            place(out, tap(1900 if k % 2 else 1500), t, db(-29 + g))
    place(out, swish(.7, 1300, .4), B['thaw'], db(-14))
    place(out, crash(.9, 900), B['land'] + .75, db(-13))                                     # wolf meets bronze door
    place(out, bell(98, 3, 2), B['land'] + .75, db(-15))
    place(out, rattle(.7, 26, 500, 1300, 3), B['land'] + .1, db(-18))
    for t in np.arange(B['pair'], B['crash'], .08):
        place(out, clack(rnd.uniform(260, 520), 70), t, db(rnd.uniform(-22, -16)))
    place(out, snarl(1), B['ghost'] - .1, db(-14))
    place(out, shimmer(.55), B['ghost'] - .1, db(-22))
    c = B['crash']                                                                           # skull to skull: the crack, the boom, a long hush full of flying bone, and then it all comes down
    place(out, crash(2.2, 1900), c, db(-3))
    place(out, thump(41, 1.6), c, db(-3))
    for k in range(5):
        place(out, clack(230 + 170 * k, 34), c + .012 * k, db(-7 - k))
    place(out, bell(73, 3, 1.4), c, db(-14))
    place(out, whoosh_low(.6), c + .05, db(-11))
    x = ts(1.7)
    place(out, norm(low(hiss(len(x)), 150) * np.sin(np.pi * x / 1.7)), c + .05, db(-17))
    place(out, rattle(1.6, 26, 160, 420, 14), c + .10, db(-20))                              # splinters turning over, slowly
    b = B['boomend']
    place(out, whoosh_low(.4, False), b - .34, db(-14))
    place(out, crash(1.5, 1200), b + .04, db(-6))
    place(out, rattle(1.7, 150, 260, 1500, 4, 1.7), b, db(-7))
    place(out, crash(.7, 500), b + .30, db(-12))
    for k, q in enumerate((.36, .52, .63, .72, .80, .87)):                                   # the skull, bouncing, sliding, still
        place(out, clack(300 + 25 * k, 40), b + q, db(-9 - 2.2 * k))
    place(out, norm(low(hiss(int(.5 * SR)), 2400) * np.linspace(1, 0, int(.5 * SR)) ** 1.5), b + .5, db(-23))
    place(out, shimmer(.8, False), b + .75, db(-27))
    place(out, rattle(1.8, 16, 400, 800, 6), B['back'] - .1, db(-24))
    place(out, growl(1.9, 64, 9), B['back'] + .1, db(-18))
    for m_, q in ((1, -17), (1.5, -21), (2.01, -22), (3, -27)):                              # she touches it: the years go by
        place(out, bell(220 * m_, 4.5, .8), B['touch'], db(q))
    place(out, shimmer(2.2), B['touch'], db(-27))
    place(out, rattle(1.3, 30, 260, 600, 7), B['touch'] + 1.4, db(-18))
    # ribs
    for a, c in ((B['rib1'], 2), (B['rib2'], 3), (B['rib3'], 3)):
        place(out, swish(.32, 3000, .5), a - .16, db(-13))
        t0 = a + 1.12 if a != B['rib2'] else None
        for j in range(c):
            for k in range(7):
                q = a + .16 * k + .05 * j
                if q < B['slow'] or a == B['rib3']:
                    place(out, swish(.13, 1900 + 260 * j, .5), q, db(-21 + k * .6))
            if t0:
                place(out, clack(330 + 90 * j, 30), t0 + .05 * j if a == B['rib3'] else np.interp(U(a) + 1.12 + .05 * j, [y for _, y in WARP[2:5]], [y for y, _ in WARP[2:5]]), db(-12))
    for j in range(3):                                                                       # past her, slowly
        place(out, swish(1.1, 420 + 90 * j, .5), B['slow'] + .3 + .75 * j, db(-13))
        place(out, clack(330 + 90 * j, 30), B['slowend'] + .10 + .06 * j, db(-13))
    # the thigh-bone
    place(out, crash(.6, 500), B['staff'] + .1, db(-15))
    place(out, swish(.5, 1600, .5), B['staff'] + .3, db(-16))
    for a, b in ((B['run1'], B['jump']), (B['run2'], B['melee'])):
        for k, t in enumerate(np.arange(a + .12, b, .27)):
            step(t, -13, 640 + 80 * (k % 2))
    place(out, swish(.5, 1500, .6), B['jump'], db(-13))
    q = np.zeros(int(2.3 * SR), np.float32)                                                  # everything she just did, backwards
    for k in range(8):
        c = clack(300 + 40 * k, 24)[::-1]
        i = int((.1 + .26 * k) * SR)
        q[i:i + len(c)] += c[:len(q) - i]
    place(out, norm(q + .8 * np.interp(np.arange(len(q)), np.linspace(0, len(q), 9), rnd.uniform(.2, 1, 9)) * low(hiss(len(q)), 1700) * .12), B['rewind'], db(-13))
    for tau, big in ((.45, 0), (1.25, 0), (2.05, 0), (3.35, 1), (4.35, 0)):
        t = B['blows'] + tau
        place(out, swish(.34, 1500 - 500 * big, .6), t - .2, db(-9))
        place(out, shimmer(.3), t - .17, db(-25))
        if big:
            place(out, crash(.9, 800), t, db(-9))
    place(out, clack(260, 14), B['catch'], db(-6))
    place(out, thump(60, .6), B['catch'], db(-9))
    place(out, swish(1.7, 3600, .12), B['dust'], db(-19))
    place(out, rattle(.35, 10, 300, 600, 12), B['dust'] + .75, db(-16))
    place(out, bell(165, 3, 1.5), B['wave'], db(-11))
    place(out, whoosh_low(.6, False), B['wave'], db(-9))
    place(out, crash(1.7, 1300), B['hit'], db(-4))
    place(out, rattle(1.2, 60, 300, 900, 8, 1.8), B['hit'] + .02, db(-10))
    place(out, norm(low(hiss(int(1.1 * SR)), 900) * np.interp(ts(1.1), [0, .1, 1.1], [0, 1, 0])), B['hit'] + .2, db(-16))
    # the spine
    place(out, thump(44, 1.2), B['spine'], db(-12))
    place(out, rattle(B['locked'] - B['spine'] - .5, 130, 500, 1700, 9, .6), B['spine'] + .4, db(-10))
    place(out, clack(420, 22), B['locked'] - .1, db(-7))
    for i, a in enumerate((B['lash1'], B['lash2'], B['lash3'])):
        place(out, swish(.55, 1300, .7), a - .52, db(-11))
        place(out, rattle(.4, 34, 900, 2000, 20 + i, .7), a - .36, db(-15))
        if i < 2:                                                                            # the crack of it
            y = ts(.35)
            place(out, norm(hiss(len(y)) * np.exp(-y * 55) + .5 * low(hiss(len(y)), 2400) * np.exp(-y * 14)), a, db(-3))
            place(out, crash(.8, 700), a, db(-11))
    # where she was standing
    place(out, crash(1.0, 400), B['cage'], db(-9))
    for j in range(8):
        place(out, norm(low(hiss(int(.9 * SR)), 380) * np.sin(np.pi * ts(.9) / .9) * (.5 + .5 * np.sign(np.sin(2 * np.pi * (31 + 3 * j) * ts(.9))))), B['cage'] + .05 * j, db(-22))
        place(out, clack(210 + 18 * j, 18), B['shut'] + .03 * j, db(-9))
    place(out, crash(1.6, 900), B['shut'], db(-6))
    place(out, rattle(1.0, 46, 800, 1700, 14), B['cage'] + .7, db(-15))
    for k in range(4):
        place(out, clack(2300 + 330 * k, 120), B['crack'] + .12 * k ** 1.3, db(-13 - k))
    return out[:n]


def slower(x, d):
    """x at the same pitch, lasting d seconds"""
    import subprocess
    r, f = len(x) / SR / d, []
    while r < .5:
        f.append('atempo=.5')
        r /= .5
    f.append(f'atempo={r:.6f}')
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', ','.join(f), '-f', 'f32le', '-'], input=np.asarray(x, np.float32).tobytes(), stdout=subprocess.PIPE, check=True)
    y = np.frombuffer(p.stdout, np.float32)
    k = int(d * SR)
    return np.pad(y, (0, max(0, k - len(y))))[:k]


def joined(xs, h=.008):
    """One after another, dipping for a few thousandths at each seam so that nothing clicks"""
    k = int(h * SR)
    out = []
    for j, x in enumerate(xs):
        x = x.copy()
        if j:
            x[:k] *= np.linspace(0, 1, k)
        if j < len(xs) - 1:
            x[-k:] *= np.linspace(1, 0, k)
        out.append(x)
    return np.concatenate(out)


def score():
    """The music as it was written (when the pack took 4.2 s to come and the crash was over in 1.5 s), eased out to fit: the drums gather a little longer, and at the crash it all smears."""
    m = decode(os.path.join(OUT, 'music_dl.mp3'))
    a, b, c = 34.949, 43.749, 59.531                                                         # the signs wake; before she speaks; the crash: as they stand in the recording
    i = lambda t: int(t * SR)
    boom = slower(m[i(c):i(c + .45)], 1.95)
    x = np.arange(len(boom)) / SR
    k = np.clip(np.interp(x, [0, .12, 1.5, 1.95], [0, 1, 1, 0]), 0, 1).astype(np.float32)
    boom = boom * (1 - k) + low(boom, 480) * k * .8
    return joined([m[:i(a)], slower(m[i(a):i(b)], b - a + 1.5), m[i(b):i(c)], boom, m[i(c + .45):]])


def music(n):
    m = score()[:n]
    m = np.pad(m, (0, n - len(m)))
    i = lambda t: int(t * SR)
    a, b = i(B['freeze']), i(B['thaw'])                                                      # it stops with the world: one held instant, turning over and over
    g = m[a - int(.35 * SR):a]
    x = np.zeros(b - a, np.float32)
    win = np.hanning(len(g))
    for k in range(0, len(x), len(g) // 2):
        q = (g * win)[:len(x) - k]
        x[k:k + len(q)] += q
    m[a:b] = low(x, 700) * np.interp(np.arange(b - a), [0, SR * .5, b - a], [.7, .33, .22])
    a, b = i(B['rewind']), i(B['rewound'])                                                   # and backwards
    m[a:b] = m[2 * a - b:a][::-1] * np.interp(np.arange(b - a), [0, b - a], [1, .8])
    a, b = i(B['slow']), i(B['slowend'])
    m[a:b] = m[a:b] * .45 + low(m[a:b], 420) * .5
    for t in ('freeze', 'thaw', 'rewind', 'rewound', 'slow', 'slowend'):                      # no clicks at the seams
        j, h = i(B[t]), int(.006 * SR)
        m[j - h:j + h] *= np.abs(np.linspace(-1, 1, 2 * h))
    return m


def build_audio():
    n = int(LENGTH * SR) + SR // 2
    v = decode(os.path.join(OUT, 'voice_dl.wav'))[:n]
    v = np.pad(v, (0, n - len(v)))
    talk = E.speech_env(n)
    drown = env(n, [(0, 1), (B['drown'], 1), (B['drown'] + .8, .55), (LENGTH, .55)])
    m = music(n)
    out = v * drown + world(n) * (1 - .3 * talk) + effects(n) * .8 * (1 - .4 * talk) + m * (1 - .62 * talk) * env(n, [(0, db(-5)), (B['palm'], db(-5)), (B['charge'], db(-4)), (B['crash'] + 3, db(-6)), (B['touch'], db(-9)), (B['heap'], db(-10)), (S[8], db(-9)), (B['rib1'], db(-5)), (B['catch'], db(-5)), (B['locked'], db(-4)), (B['stop'], db(-4)), (B['stop'] + .25, db(-14)), (B['start'] - .1, db(-13)), (B['start'], db(-4)), (B['crack'], db(-5)), (B['calm'], db(-14)), (B['lean'], db(-14)), (LENGTH, db(-10))])
    out *= env(n, [(0, 1), (B['fade'], 1), (B['black'] + .3, 0), (LENGTH + 1, 0)])
    out = np.tanh(out / .9) * .9
    path = os.path.join(OUT, 'mix_dl.wav')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
    p.communicate(out.astype(np.float32).tobytes())
    rms = lambda y, a, b: round(float(20 * np.log10(np.sqrt(np.mean(y[int(a * SR):int(b * SR)] ** 2)) + 1e-9)), 1)
    ks = ['leave', 'palm', 'charge', 'freeze', 'thaw', 'crash', 'touch', 'rib1', 'slow', 'staff', 'rewind', 'rewound', 'blows', 'catch', 'hit', 'spine', 'lash1', 'stop', 'start', 'shut', 'calm', 'drown', 'fade', 'black']
    print('levels dB (mix, voice, music):', {a: (rms(out, B[a], B[b]), rms(v, B[a], B[b]), rms(m, B[a], B[b])) for a, b in zip(ks, ks[1:])}, 'peak', round(float(np.abs(out).max()), 2))
    return path


def take(t, a, b, r):
    k = min(max((t - a) / r, 0), 1) * min(max((b - t) / r, 0), 1)
    return k * k * (3 - 2 * k)


def bend(t):
    return max(take(t, B['freeze'] - .06, B['thaw'] + .1, .2), .7 * take(t, B['slow'] - .15, B['slowend'] + .15, .3), .62 * take(t, B['rewind'] - .1, B['rewound'] + .15, .2), take(t, B['stop'] - .04, B['start'] + .06, .14))


def still(img, k):
    """Time held: the colour drains to old bronze out of everything except the Keeper's own green and the light of her clocks."""
    f = img.astype(np.float32) / 255
    h = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
    teal = np.clip(1 - np.abs(h[..., 0] - 82) / 17, 0, 1) * np.clip((h[..., 1] - 45) / 40, 0, 1)
    gold = np.clip((h[..., 2] - 205) / 30, 0, 1) * np.clip((h[..., 1] - 50) / 40, 0, 1)
    keep = cv2.GaussianBlur(np.clip(teal * 1.6 + gold, 0, 1), (0, 0), 2.5)
    g = f @ np.array([.114, .587, .299], np.float32)
    g = np.clip((g - .5) * 1.12 + .5, 0, 1)
    old = np.stack([g * .72, g * .88, g * .98], -1)
    a = (k * .84 * (1 - .85 * keep))[..., None]
    return ((f * (1 - a) + old * a) * 255).clip(0, 255).astype(np.uint8)


def frame(src, f):
    t = f / FPS
    img = cv2.imread(os.path.join(src, f'f{f:04d}.png'))
    if img.shape[1] != W:
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
    k = bend(t)
    if k > .01:
        img = still(img, k)
    if B['rewind'] < t < B['rewound']:                                                       # what has just been is still faintly there
        o = os.path.join(src, f'f{f - 2:04d}.png')
        if os.path.exists(o):
            j = cv2.imread(o)
            img = cv2.addWeighted(img, .68, still(cv2.resize(j, (W, H)) if j.shape[1] != W else j, k), .32, 0)
    return P.finish(glow(img), t)


VK.__dict__.update(OUT=OUT, FRAMES=FRAMES, LENGTH=LENGTH, build_audio=build_audio, frame=frame)


def main():
    VK.NAMES = dict(src='frames_dl', draft='vault_fight_draft.mp4', full='vaultfight.mp4', mid='graded_dl.mkv')
    VK.main()


if __name__ == '__main__':
    print(build_audio()) if '--audio' in sys.argv else main()
