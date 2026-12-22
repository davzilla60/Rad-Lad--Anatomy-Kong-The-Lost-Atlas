"""Sound, title card, grade and encode for the Level 10 opening film (boss3d.py, act 1).

  python anim/encode_b1.py --audio     voice/boss_out/mix_b1.wav only
  python anim/encode_b1.py --card      a still of the title card (stills_b1/card.png)
  python anim/encode_b1.py             anim/boss1.mp4 from frames_b1/ (kept under 20 MB for jsDelivr)

Sound: the voices (boss_mix.py), the score (boss_music.py; its last part is moved so the final hit meets the
title), and effects made here: boots in the tunnel, the skull's rumble and falling dust, the pages' chime,
the display starting up, the hit under the title. The wind is the earlier film's.
"""
import json
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import encode_uv as E
from encode_uv import env, db, place, loop_to, decode, SR, FPS, W, H, HERE, VOICE

with open(os.path.join(VOICE, 'boss1_schedule.json'), encoding='utf-8') as f:
    SCHED = json.load(f)
LENGTH, B, ROWS = SCHED['length'], SCHED['beats'], SCHED['lines']
FRAMES = int(round(LENGTH * FPS))
E.FADES = [(0, .8, 'in'), (LENGTH - 1.1, LENGTH, 'out')]
E.ROWS, E.LENGTH = ROWS, LENGTH
OUT = os.path.join(VOICE, 'boss_out')
HIT, CUT = 89.54, 65.7      # the score's final hit; where its last part is cut free
rnd = np.random.default_rng(7)


def low(x, hz):
    """A gentle low pass (three one-pole stages, by FFT)."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(np.fft.rfft(x) / (1 + (f / hz) ** 2) ** 1.5, len(x)).astype(np.float32)


def norm(x):
    return (x / max(np.abs(x).max(), 1e-6)).astype(np.float32)


def effects(n):
    out = np.zeros(n, np.float32)
    ts = lambda d: np.arange(int(d * SR)) / SR
    # boots, each as it lands (boss3d.py's fit_run writes the times), fading as the camera pulls away
    with open(os.path.join(VOICE, 'boss1_steps.json'), encoding='utf-8') as fh:
        steps = json.load(fh)
    for k, t in enumerate(steps):
        d = ts(.16)
        s = norm(low(rnd.standard_normal(len(d)), 260 + 60 * (k % 2)) * np.exp(-d * 38))
        place(out, s, t, np.interp(t, [0, B['vault'], B['vault'] + .1, B['stop']], [db(-15), db(-16), db(-25), db(-31)]))
    # the skull shakes: brown rumble, then grains of dust
    d = ts(3.2)
    r = norm(low(rnd.standard_normal(len(d)), 55))
    r *= np.interp(d, [0, .35, 1.4, 3.2], [0, 1, .75, 0]) * (.75 + .25 * np.sin(d * 23))
    place(out, r.astype(np.float32), B['tremor'] - .1, db(-5))
    for _ in range(90):
        g = ts(.03)
        place(out, norm(rnd.standard_normal(len(g)) * np.exp(-g * 220)), B['tremor'] + .5 + rnd.gamma(2, .8), db(rnd.uniform(-44, -32)))
    # the pages: a soft bell chord that swells
    d = ts(3.4)
    c = sum(a * np.sin(2 * np.pi * f * d + p) for f, a, p in ((587.3, 1, 0), (880, .7, 1), (1174.7, .5, 2), (1760, .25, .5)))
    place(out, norm(c * np.minimum(1, d / .5) * np.exp(-d * 1.1)), B['glow'], db(-21))
    # the display: a rising tone, two ticks as it opens, a faint hum while it is up
    d = ts(1.0)
    ph = 2 * np.pi * np.cumsum(160 + 720 * (d / 1.0) ** 2) / SR
    place(out, norm((np.sin(ph) + .3 * np.sin(2 * ph)) * np.sin(np.pi * np.minimum(1, d / .98)) ** 1.5), B['display'], db(-23))
    for q in (.12, .55):
        d = ts(.05)
        place(out, norm(np.sin(2 * np.pi * 1900 * d) * np.exp(-d * 120)), B['display'] + q, db(-22))
    d = ts(LENGTH - B['display_on'])
    place(out, ((np.sin(2 * np.pi * 120 * d) + .5 * np.sin(2 * np.pi * 240 * d)) * np.minimum(1, d / .6) * .66).astype(np.float32), B['display_on'], db(-40))
    # the hit under the title
    d = ts(2.6)
    b = np.sin(2 * np.pi * np.cumsum(46 + 60 * np.exp(-d * 16)) / SR) * np.exp(-d * 2.4) + .25 * low(rnd.standard_normal(len(d)), 700) * np.exp(-d * 20)
    place(out, norm(b), B['title'] - .02, db(-5))
    return out


def build_audio():
    n = int(LENGTH * SR) + SR // 2
    v = decode(os.path.join(OUT, 'voice_b1.wav'))[:n]
    v = np.pad(v, (0, n - len(v)))
    talk = E.speech_env(n)
    m = decode(os.path.join(OUT, 'music_b1.mp3'))
    # the last part of the score slides so its final hit falls on the title: crossfaded in a bar-less, quiet stretch
    sh, xf = B['title'] - HIT, int(.8 * SR)
    c = int(CUT * SR)
    a, z = m[:c + int(max(sh, 0) * SR) + xf].copy(), m[c:].copy()
    at = c + int(sh * SR)
    a = a[:at + xf]
    a[-xf:] *= np.linspace(1, 0, xf, dtype=np.float32)
    z[:xf] *= np.linspace(0, 1, xf, dtype=np.float32)
    mus = np.zeros(max(n, at + len(z)), np.float32)
    mus[:len(a)] += a
    mus[at:at + len(z)] += z
    mus = mus[:n] * env(n, [(0, db(1)), (CUT, db(1)), (CUT + 6, db(-4)), (B['title'] - .3, db(-4)), (B['title'], db(-2)), (LENGTH - 1.2, db(-3)), (LENGTH, 0)])
    out = v + mus * (1 - .58 * talk) + effects(n) * (1 - .25 * talk)
    w = E.sfx('wind')
    if w is not None:
        out += loop_to(w, n, 1.5) * env(n, [(0, db(-26)), (B['vault'], db(-26)), (B['vault'] + 1, db(-17)), (B['stop'] + 2, db(-24)), (LENGTH, db(-24))])
    out = np.tanh(out / .9) * .9
    path = os.path.join(OUT, 'mix_b1.wav')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ac', '2', '-c:a', 'pcm_s16le', path],
                         stdin=subprocess.PIPE)
    p.communicate(out.astype(np.float32).tobytes())
    return path


# ------------------------------------------------------------------ the title card
def card(name='KATRINA STONE', s='GUARDIAN OF FOSSIL FALLS'):
    """(BGR, alpha): the name low in frame, over the two of them squaring up."""
    big, small = (ImageFont.truetype(f'C:/Windows/Fonts/{f}', s) for f, s in (('ROCKEB.TTF', 92), ('ROCKB.TTF', 31)))
    im = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(im)
    x, y = 640, 548
    d.text((x, y), name, font=big, fill=255, anchor='mm')
    tot = sum(d.textlength(c, font=small) + 7 for c in s) - 7
    cx = x - tot / 2
    for c in s:
        d.text((cx, y + 70), c, font=small, fill=254, anchor='lm')
        cx += d.textlength(c, font=small) + 7
    d.line((x - tot / 2 - 90, y + 70, x - tot / 2 - 18, y + 70), fill=254, width=3)
    d.line((x + tot / 2 + 18, y + 70, x + tot / 2 + 90, y + 70), fill=254, width=3)
    a = np.asarray(im).astype(np.float32) / 255
    g = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top, bot = np.array([200, 236, 255], np.float32) / 255, np.array([84, 160, 226], np.float32) / 255      # cream to amber (BGR)
    k = np.clip((g * H - 505) / 90, 0, 1)
    col = top + (bot - top) * k
    col = np.where((np.arange(H) > y + 48)[:, None, None], np.array([205, 226, 240], np.float32) / 255, col)
    return np.broadcast_to(col, (H, W, 3)), a


_CARD = None


def title(img, t):
    global _CARD
    k = (t - B['title']) / .22
    if k <= 0:
        return img
    if _CARD is None:
        _CARD = card()
    col, a = _CARD
    k = min(1, k)
    s = 1 + .22 * (1 - k) ** 2 + .006 * max(0, t - B['title'])          # it lands, then drifts closer
    M = np.float32([[s, 0, (1 - s) * W / 2], [0, s, (1 - s) * 560]])
    a = cv2.warpAffine(a, M, (W, H)) * k
    sh = np.clip(cv2.GaussianBlur(a, (0, 0), 9) * 1.5, 0, 1) * .8
    f = img.astype(np.float32) / 255
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    f *= 1 - k * .62 * np.clip((yy - .56) / .2, 0, 1)
    f *= (1 - sh * .75)[..., None]
    f = f * (1 - a[..., None]) + col * a[..., None]
    return (f.clip(0, 1) * 255).astype(np.uint8)


def finish(img, t):
    if img.shape[1] != W:
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_CUBIC)
    f = title(img, t)
    return E.grade(f, t)


def main():
    src = os.path.join(HERE, 'frames_b1')
    missing = [f for f in range(FRAMES) if not os.path.exists(os.path.join(src, f'f{f:04d}.png'))]
    if missing:
        raise SystemExit(f'{len(missing)} frames missing, first {missing[:5]}')
    audio, out = build_audio(), os.path.join(HERE, 'boss1.mp4')
    mid = os.path.join(OUT, 'graded.mkv')                               # graded once, near lossless; both encode passes read it
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'ultrafast', '-qp', '8', mid], stdin=subprocess.PIPE)
    for f in range(FRAMES):
        p.stdin.write(finish(cv2.imread(os.path.join(src, f'f{f:04d}.png')), f / FPS).tobytes())
    p.stdin.close()
    p.wait()
    for n in (1, 2):
        aud = ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '112k', '-t', f'{LENGTH:.3f}'] if n == 2 else ['-an']
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', mid, *aud, '-c:v', 'libx264', '-preset', 'slow', '-b:v', '1350k', '-pix_fmt', 'yuv420p',
                        '-pass', str(n), '-passlogfile', os.path.join(HERE, 'x264_b1'), '-movflags', '+faststart',
                        *(['-f', 'null', 'NUL'] if n == 1 else [out])], check=True)
    os.remove(mid)
    print(out, round(os.path.getsize(out) / 1048576, 1), 'MB', FRAMES, 'frames')


if __name__ == '__main__':
    if '--audio' in sys.argv:
        print(build_audio())
    elif '--card' in sys.argv:
        for t in (B['title'] + .1, B['title'] + 1.5):
            f = int(t * FPS) // 4 * 4
            cv2.imwrite(os.path.join(HERE, 'stills_b1', f'card{f}.png'), finish(cv2.imread(os.path.join(HERE, 'frames_b1_draft', f'f{f:04d}.png')), t))
    else:
        main()
