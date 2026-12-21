"""Lays out "An Unwelcome Visitor" on the voices and builds its audio and timing.

  python visitor_mix.py

  visitor_schedule.json         when each line plays (film time) and the story beats the
                                Blender scene (anim/visitor3d.py) hangs its action on
  visitor_out/voice_uv.wav      every line at its time, levelled, outdoors (no echo)
  visitor_lipsync.json          each line's characters and their times, for the mouths
  ../anim/timing_uv.json        subtitles and length for the game

One film serves both radiographers except the opening shot (the hero on the path), so the
voice track is the same for both.
"""
import json
import os
import re
import subprocess

import numpy as np

import visitor_gen as VG
from mix import decode, level, SR

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'visitor_out')
ANIM = os.path.join(HERE, '..', 'anim')
TRIM = 7.0                                   # seconds cut off the front of the finished film (the old run-in)
GAP = .35
# time before line n (negative: talks over the end of the line before)
BEFORE = {0: 21.0,         # the hero on the path; the long pullback and crane up to Katrina; behind her
          1: 1.3,          # she tilts her head as the hero vanishes into the trees
          2: 3.6,          # cut to her face; a violet spark behind her grows into a tear; she knows that hum
          3: 3.4,          # he strolls out, straightens his coat; the portal seals with a soft implosion
          7: 1.2,          # two-shot: he takes a leisurely step to the edge
          10: .25,
          12: -.25,        # "Don't give me that" over "...rather complicated-"
          16: 1.3,         # the camera drifts closer to him as he peers down the valley
          20: .9,          # a calculating half-smile
          21: -.2,         # "No." -- instantly
          22: 1.5,         # a beat of silence; one eyebrow up
          23: -.2,         # "You don't have to." over "...even finished-"
          24: 2.6,         # INSERT: her hand settles over the pouch (closed), then back
          26: 1.1,         # she looks across the island; cut to the resting bones
          27: .6,
          30: 1.0,         # she squares her shoulders
          32: 1.9,         # he flicks two fingers; the portal blossoms open behind him
          35: .2,
          36: -.2,         # "Until next time!" over "What do you mean by-"
          37: 3.6,         # the bow, back into the portal; it shrinks to a slit, flashes, gone
          38: 2.0}         # her hand to the pouch, then away; she gazes over the bones
TAIL = 6.0                 # behind her, a wide silhouette against Fossil Falls; fade


def trim(x, lead=.06, tail=.15):
    """Cut the silence before and after a take."""
    win = int(SR * .02)
    n = len(x) // win
    e = np.sqrt(np.mean(x[:n * win].reshape(n, win) ** 2, 1))
    on = np.where(e > max(e.max() * .04, 1e-4))[0]
    if not len(on):
        return x, 0.0
    a = max(0, on[0] * win - int(SR * lead))
    b = min(len(x), (on[-1] + 1) * win + int(SR * tail))
    return x[a:b], a / SR


def build():
    rows, takes = [], {}
    for n, (who, text, mood, shot) in enumerate(VG.SCRIPT):
        tid = f'uv_{n:02d}'
        x, cut = trim(level(decode(os.path.join(OUT, tid + '.mp3'))))
        takes[tid] = (x, cut)
        rows.append(dict(n=n, who=who, mood=mood, shot=shot, id=tid, cut=cut, dur=len(x) / SR,
                         text=re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', text)).strip()))
    t, beats = 0.0, {}
    for r in rows:
        n = r['n']
        t += BEFORE.get(n, GAP)
        if n == 0:
            beats.update(run_end=5.0, pull0=3.2, pull1=16.0, behind=16.0)
        if n == 1:
            beats['tilt'] = t - 1.0
        if n == 2:
            beats['front'] = t - BEFORE[2]               # cut to her face, before the portal starts
            beats['spark'] = beats['front'] + .9
            beats['open'] = beats['spark'] + 1.6         # the tear at full size
        if n == 3:
            beats['doc_out'] = t - BEFORE[3] + .2        # he steps through, during her line's end
            beats['coat'] = beats['doc_out'] + 1.2
            beats['seal'] = t - .5                       # the soft implosion as he speaks
        if n == 7:
            beats['two_shot'] = t - BEFORE[7]
            beats['to_edge'] = beats['two_shot'] + .2
        if n == 16:
            beats['doc_close'] = t - BEFORE[16]
        if n == 20:
            beats['half_smile'] = t - BEFORE[20]
        if n == 22:
            beats['eyebrow'] = t - BEFORE[22] + .3
        if n == 24:
            beats['pouch'] = t - BEFORE[24]              # the insert: her hand over the closed pouch
            beats['pouch_end'] = t - .4
        if n == 26:
            beats['look_out'] = t - BEFORE[26]
            beats['bones'] = t + .2                      # cut to the resting bones, under her words
            beats['bones_end'] = t + 3.4
        if n == 30:
            beats['square'] = t - BEFORE[30]
        if n == 32:
            beats['flick'] = t - BEFORE[32] + .2
            beats['open2'] = beats['flick'] + .5
        if n == 37:
            beats['bow'] = t - BEFORE[37] + .1
            beats['step_in'] = beats['bow'] + .7
            beats['close2'] = beats['step_in'] + .9      # the rim to a slit, a flash, gone
            beats['gone'] = beats['close2'] + .5
        if n == 38:
            beats['pouch2'] = t - BEFORE[38] + .2
            beats['pouch2_end'] = beats['pouch2'] + 1.5
        r['start'], r['end'] = round(t, 3), round(t + r['dur'], 3)
        t = r['end']
    beats['end_lines'] = t
    beats['wide'] = t + .8
    length = round(t + TAIL, 3)
    beats['fade_out'] = length - 1.6
    return rows, beats, length, takes


def main():
    rows, beats, length, takes = build()
    mix = np.zeros(int(length * SR) + SR, np.float32)
    lines = []
    for r in rows:
        x, cut = takes[r['id']]
        i = int(r['start'] * SR)
        mix[i:i + len(x)] += x[:len(mix) - i]
        with open(os.path.join(OUT, r['id'] + '.json'), encoding='utf-8') as f:
            al = json.load(f)['alignment']
        lines.append(dict(who=r['who'], start=r['start'], chars=al['characters'],
                          t0=[v - cut for v in al['character_start_times_seconds']],
                          t1=[v - cut for v in al['character_end_times_seconds']]))
    mix *= .89 / max(np.abs(mix).max(), 1e-6)
    path = os.path.join(OUT, 'voice_uv.wav')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                          '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
    p.communicate(np.stack([mix, mix], 1).astype(np.float32).tobytes())
    with open(os.path.join(HERE, 'visitor_lipsync.json'), 'w', encoding='utf-8') as f:
        json.dump(lines, f)
    with open(os.path.join(HERE, 'visitor_schedule.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(length=length, beats=beats, lines=rows), f, indent=1)
    # the finished film starts TRIM s into this clock (encode_uv.py cuts the first TRIM s): the game's times are the film's
    T = dict(fps=24, length=round(length - TRIM, 3), captions=[], cues=[],
             lines=[dict(t0=round(r['start'] - TRIM, 3), t1=round(r['end'] - TRIM, 3), who=r['who'], text=r['text'])
                    for r in rows])
    with open(os.path.join(ANIM, 'timing_uv.json'), 'w', encoding='utf-8') as f:
        json.dump(T, f, indent=1)
    print(path, 'length', length)
    print({k: round(v, 2) for k, v in beats.items()})
    for r in rows:
        print(f"{r['start']:6.2f} {r['end']:6.2f} {r['who']:3s} s{r['shot']} {r['text'][:64]}")


if __name__ == '__main__':
    main()
