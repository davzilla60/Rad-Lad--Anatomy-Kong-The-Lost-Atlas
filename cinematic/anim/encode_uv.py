"""Grade and encode "An Unwelcome Visitor" for each radiographer, with its sound.

  python anim/encode_uv.py f|m          -> anim/visitor_<who>.mp4
  python anim/encode_uv.py --audio      -> voice/visitor_out/visitor_mix.wav only (to listen to)

The picture: frames_uv/<who>/ up to the cut behind Katrina (the opening shot is the only one
the radiographer can be told apart in), frames_uv/f/ after it; bloom and fades as the others.
The sound, all on the film's clock (voice/visitor_schedule.json):
  voices      voice/visitor_out/voice_uv.wav
  music       voice/music_in/whispers-of-a-forgotten-kingdom.mp3 (the user's): comes in as the
              camera pulls away from the path, low under speech, and drops right down for the
              two pouch moments (no sting: the gesture is noticed, not explained)
  ambience    voice/visitor_sfx/: the jungle under the opening, the wind on the crag after it,
              the portal's hum while it is open, its tearing open and soft implosion -- each
              one only if its file is there
Kept under 20 MB (jsDelivr's limit): 600 kb/s video, 96 kb/s audio.
"""
import glob
import json
import os
import subprocess
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
VOICE = os.path.join(HERE, '..', 'voice')
sys.path.insert(0, VOICE)
from mix import decode, SR                     # noqa: E402

FPS, KBPS, ABPS = 24, 600, 96
W, H = 1280, 720
OPENING_END = 17.5
TRIM = 7.0                          # the film starts here on the scene clock: the old run-in is cut
with open(os.path.join(VOICE, 'visitor_schedule.json'), encoding='utf-8') as f:
    SCHED = json.load(f)
LENGTH, B = SCHED['length'], SCHED['beats']
ROWS = SCHED['lines']
FADES = [(TRIM, TRIM + 1.2, 'in'), (LENGTH - 1.6, LENGTH, 'out')]
MUSIC = os.path.join(VOICE, 'music_in', 'whispers-of-a-forgotten-kingdom.mp3')
SFX = os.path.join(VOICE, 'visitor_sfx')


def fade(t):
    mul = 1.0
    for t0, t1, kind in FADES:
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0)
            mul = min(mul, k if kind == 'in' else 1 - k)
    return mul


def grade(img, t):
    f = img.astype(np.float32) / 255
    bright = np.maximum(f - .72, 0) / .28
    small = cv2.resize(bright, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    glow = cv2.GaussianBlur(small, (0, 0), 3.2) * .55 + cv2.GaussianBlur(small, (0, 0), 11) * .4
    f = 1 - (1 - f) * (1 - cv2.resize(glow, (f.shape[1], f.shape[0]), interpolation=cv2.INTER_LINEAR).clip(0, 1))
    f = f * fade(t)
    return (f.clip(0, 1) * 255).astype(np.uint8)


# ------------------------------------------------------------------ sound
def env(n, pts):
    """A gain curve over n samples from (time, gain) points (linear between)."""
    ts = np.arange(n) / SR
    t, g = zip(*pts)
    return np.interp(ts, t, g).astype(np.float32)


def db(x):
    return 10 ** (x / 20)


def place(dst, x, t, gain=1.0):
    i = int(t * SR)
    if i >= len(dst):
        return
    x = x[:len(dst) - i]
    dst[i:i + len(x)] += x * gain


def loop_to(x, n, xf=1.0):
    """Repeat a loop to n samples, crossfading each seam."""
    if len(x) >= n:
        return x[:n]
    k = int(xf * SR)
    out = np.zeros(n, np.float32)
    pos = 0
    ramp = np.linspace(0, 1, k, dtype=np.float32)
    while pos < n:
        seg = x.copy()
        if pos > 0:
            seg[:k] *= ramp
        if pos + len(seg) < n:
            seg[-k:] *= ramp[::-1]
        m = min(len(seg), n - pos)
        out[pos:pos + m] += seg[:m]
        pos += len(seg) - k
    return out


def sfx(name):
    p = os.path.join(SFX, name + '.mp3')
    return decode(p) if os.path.exists(p) else None


def speech_env(n):
    """1 while anyone speaks (padded), 0 between: for ducking."""
    e = np.zeros(n, np.float32)
    for r in ROWS:
        a, b = int(max(0, r['start'] - .15) * SR), int(min(LENGTH, r['end'] + .35) * SR)
        e[a:b] = 1
    k = int(.25 * SR)
    ker = np.ones(k, np.float32) / k
    return np.convolve(e, ker, 'same')


def build_audio():
    n = int(LENGTH * SR) + SR
    voice = decode(os.path.join(VOICE, 'visitor_out', 'voice_uv.wav'))[:n]
    voice = np.pad(voice, (0, n - len(voice)))
    talk = speech_env(n)
    # music: in as the camera leaves the path; low under speech; right down for the pouch
    mus = decode(MUSIC)
    mus = loop_to(mus, n, 3.0)
    pts = [(0, 0), (B['pull0'], 0), (B['pull0'] + 5, db(-11)), (LENGTH - 4, db(-11)), (LENGTH, 0)]
    for a, b in ((B['pouch'], B['pouch_end']), (B['pouch2'], B['pouch2_end'])):
        pts += [(a - .8, db(-11)), (a - .1, db(-26)), (b + .2, db(-26)), (b + 1.6, db(-11))]
    pts.sort()
    g = env(n, pts) * (1 - .55 * talk)                       # about -7 dB more under speech
    out = voice + mus * g
    # ambience
    forest, wind, hum = sfx('forest'), sfx('wind'), sfx('portal_hum')
    if forest is not None:
        out += loop_to(forest, n, 1.5) * env(n, [(0, db(-6)), (B['pull0'], db(-6)), (B['pull1'], db(-20)), (OPENING_END + .3, 0)])
    if wind is not None:
        w = loop_to(wind, n, 1.5)
        out += w * env(n, [(0, 0), (B['pull0'] + 2, 0), (B['pull1'], db(-14)), (OPENING_END, db(-10)), (OPENING_END + 4, db(-16)),
                           (LENGTH - 6, db(-16)), (LENGTH - 5, db(-11)), (LENGTH, 0)]) * (1 - .4 * talk)
    if hum is not None:
        hm = loop_to(hum, n, 1.0)
        out += hm * env(n, [(0, 0), (B['spark'], 0), (B['open'], db(-16)), (B['seal'], db(-16)), (B['seal'] + .4, 0),
                            (B['open2'], 0), (B['open2'] + 1, db(-16)), (B['close2'], db(-16)), (B['close2'] + .45, 0), (LENGTH, 0)]) \
            * (1 - .5 * talk)
    for name, t, gdb in (('portal_open', B['spark'] - .1, -10), ('portal_close', B['seal'] - .3, -17),
                         ('portal_open', B['open2'] - .1, -12), ('portal_close', B['close2'] - .2, -15)):
        x = sfx(name)
        if x is not None:
            place(out, x, t, db(gdb))
    out = np.tanh(out / .9) * .9                            # a soft limiter on the odd peak, not the whole track down
    out = out[int(TRIM * SR):]                              # the film starts TRIM s in
    k = int(.8 * SR)
    out[:k] *= np.linspace(0, 1, k, dtype=np.float32)
    path = os.path.join(VOICE, 'visitor_out', 'visitor_mix.wav')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                          '-ac', '2', '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
    p.communicate(out.astype(np.float32).tobytes())
    print(path, round(len(out) / SR, 1), 's', 'sfx:', [k for k in ('forest', 'wind', 'portal_hum', 'portal_open', 'portal_close')
                                                 if os.path.exists(os.path.join(SFX, k + '.mp3'))])
    return path


# ------------------------------------------------------------------ encode
def frame_path(who, f):
    if f / FPS < OPENING_END:
        return os.path.join(HERE, 'frames_uv', who, f'f{f:04d}.png')
    return os.path.join(HERE, 'frames_uv', 'f', f'f{f:04d}.png')


def main(who):
    audio = build_audio()
    last = len(glob.glob(os.path.join(HERE, 'frames_uv', 'f', 'f*.png')))
    out = os.path.join(HERE, f'visitor_{who}.mp4')
    for n in (1, 2):
        aud = ['-i', audio, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', f'{ABPS}k', '-t', f'{LENGTH - TRIM:.3f}'] if n == 2 else ['-an']
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
               *aud, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{KBPS}k', '-pix_fmt', 'yuv420p', '-pass', str(n),
               '-passlogfile', os.path.join(HERE, 'x264_uv' + who), '-movflags', '+faststart']
        p = subprocess.Popen(cmd + (['-f', 'null', 'NUL'] if n == 1 else [out]), stdin=subprocess.PIPE)
        for f in range(int(round(TRIM * FPS)), last):
            img = cv2.imread(frame_path(who, f))
            p.stdin.write(grade(img, f / FPS).tobytes())
        p.stdin.close()
        p.wait()
    print(out, round(os.path.getsize(out) / 1048576, 1), 'MB', last - int(round(TRIM * FPS)), 'frames')


if __name__ == '__main__':
    if sys.argv[1] == '--audio':
        build_audio()
    else:
        main(sys.argv[1])
