"""Builds each film's voice track and the timing the game and the mouths use.

  python mix.py

  out/voice_f.wav, out/voice_m.wav   every line at its scheduled time, levelled,
                                     with a little of the vault's stone echo
  lipsync.json                       per film: each line's characters and their times
                                     (film time), for the mouths
  ../anim/timing.json                subtitles, captions, sound cues and length moved
                                     onto the voiced film's clock (from timing_old.json)
"""
import json
import os
import re
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
import timeline as TL  # noqa: E402

OUT = os.path.join(HERE, 'out')
SR = 48000
ANIM = os.path.join(HERE, '..', 'anim')


def decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()


def level(x, target=.1):
    """Even out loudness between takes (speech RMS), keeping peaks in hand."""
    loud = x[np.abs(x) > .01]
    rms = np.sqrt(np.mean(loud ** 2)) if len(loud) else 1
    return x * (target / max(rms, 1e-4))


def room(n):
    """A short, dark stone-room tail: decaying noise, low-passed."""
    rng = np.random.default_rng(3)
    t = np.arange(int(SR * .9)) / SR
    ir = rng.normal(size=len(t)) * np.exp(-t / .22)
    k = np.ones(24) / 24
    ir = np.convolve(ir, k, mode='same')
    ir[:int(SR * .012)] = 0                          # first reflections arrive a beat late
    return ir / np.abs(ir).sum() * 6


def main():
    sched = TL.LINES
    total = TL.length()
    ir = room(0)
    sync = {}
    for g in ('f', 'm'):
        dry = np.zeros(int(total * SR) + SR, np.float32)
        lines = []
        for r in sched:
            tid = r['ids'].get('doc') or r['ids'].get(g)
            if tid is None:
                continue
            x = level(decode(os.path.join(OUT, tid + '.mp3')))
            i = int(r['start'] * SR)
            dry[i:i + len(x)] += x[:len(dry) - i]
            with open(os.path.join(OUT, tid + '.json'), encoding='utf-8') as f:
                al = json.load(f)['alignment']
            lines.append(dict(who=r['who'], start=r['start'], chars=al['characters'],
                              t0=al['character_start_times_seconds'], t1=al['character_end_times_seconds']))
        from scipy.signal import fftconvolve
        wet = fftconvolve(dry, ir)[:len(dry)].astype(np.float32)
        mix = dry + wet * .22
        mix *= .89 / max(np.abs(mix).max(), 1e-6)
        stereo = np.stack([mix, mix], 1)
        path = os.path.join(OUT, f'voice_{g}.wav')
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                              '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
        p.communicate(stereo.astype(np.float32).tobytes())
        sync[g] = lines
        print(path, round(len(mix) / SR, 2), 's')
    with open(os.path.join(HERE, 'lipsync.json'), 'w', encoding='utf-8') as f:
        json.dump(sync, f)
    # the game's timing, moved onto the new clock (the old-clock original is kept)
    old_path, new_path = os.path.join(ANIM, 'timing_old.json'), os.path.join(ANIM, 'timing.json')
    if not os.path.exists(old_path):
        shutil.copy(new_path, old_path)
    with open(old_path, encoding='utf-8') as f:
        T = json.load(f)
    T['length'] = round(total, 3)
    T['lines'] = [dict(t0=round(r['start'], 3), t1=round(r['end'], 3), who=r['who'],
                       text=re.sub(r'\[[^\]]*\]', '', r['text']).strip())
                  for r in sched if not r['ids'].get('doc', '').endswith('laugh')]
    for c in T['captions']:
        c['t0'], c['t1'] = round(TL.new_of(c['t0']), 3), round(TL.new_of(c['t1']), 3)
    for c in T['cues']:
        c['t'] = round(TL.new_of(c['t']), 3)
    # each lieutenant's sting lands on its word as spoken
    for ln in sync['f']:
        s = ''.join(ln['chars']).lower()
        if 'bones' in s and 'organs' in s:
            words = [ln['start'] + ln['t0'][s.index(w)] for w in ('bones', 'muscles', 'vessels', 'brain', 'organs')]
            T['cues'] = [c for c in T['cues'] if c['sfx'] != 'cp'] + [dict(t=round(w, 3), sfx='cp') for w in words]
            T['cues'].sort(key=lambda c: c['t'])
    with open(new_path, 'w', encoding='utf-8') as f:
        json.dump(T, f, indent=1)
    print('timing.json: length', T['length'], len(T['lines']), 'lines')


if __name__ == '__main__':
    main()
