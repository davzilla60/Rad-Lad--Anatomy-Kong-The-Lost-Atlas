"""Lays out tutorial Scenes 7-8 on the voices and builds their audio and timing.

  python jasper78_mix.py

  jasper78_schedule.json       when each line plays (film time) and the story beats the
                               Blender scene (anim/overlook3d.py) hangs its action on
  jasper_out/voice_j78_<g>.wav every line at its time, levelled (outdoors: no echo)
  jasper78_lipsync.json        per film: each line's characters and their times, for the mouths
  ../anim/timing_j78.json      subtitles and length for the game. Lines Jasper says from his
                               portrait panel are marked "panel": the film shows them in the
                               panel itself, so the game doesn't caption them twice.

Jasper's takes are played 8% quicker (pitch kept), as in Scene 1.
"""
import json
import os
import re
import subprocess

import numpy as np

import jasper78_gen as JG
from jasper_mix import stretch
from mix import decode, level, SR

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'jasper_out')
ANIM = os.path.join(HERE, '..', 'anim')
TEMPO = {'jasper': 1.08}
GAP = .3
# time before line n (negative: he talks over the end of the line before)
BEFORE = {0: 8.6,          # the view across Fossil Falls; they come up onto the ridge; he unhooks his mug
          5: .15,          # (after the sip)
          7: -.3,          # "BUT!" over "Sorry, what was his-"
          8: 1.5,          # he points down the path with his stick
          10: -.25,        # over "Hang on, I-"
          11: 1.6,         # Scene 8: a breath, the light a little lower
          16: 2.7,         # tap: a golden spark, he freezes mid-smile, the panel slides up
          17: 1.3,         # she looks at where the panel is, then all around
          22: -.3,         # over "And what about the giant's-"
          23: 2.0}         # the portrait glances at us, winks; the panel slides down
TAIL = 2.6
MUG_MAX = 3.6              # the slurp, trimmed


def take_path(tid):
    return os.path.join(OUT, tid + '.mp3')


def load(tid, who):
    x = stretch(level(decode(take_path(tid))), TEMPO.get(who, 1.0))
    return x


def trim_quiet(x, keep_tail=.12):
    """Cut trailing silence (and v3's breath after a cut-off line)."""
    win = int(SR * .02)
    n = len(x) // win
    e = np.sqrt(np.mean(x[:n * win].reshape(n, win) ** 2, 1))
    on = np.where(e > max(e.max() * .05, 1e-4))[0]
    if not len(on):
        return x
    end = min(len(x), (on[-1] + 1) * win + int(SR * keep_tail))
    return x[:end]


def build():
    rows = []
    takes = {}
    for n, (who, text, mood, where) in enumerate(JG.SCENE78):
        ids = {'jasper': f'j78_{n:02d}'} if who == 'jasper' else {g: f'j78h{g}_{n:02d}' for g in 'fm'}
        lens = {}
        for k, tid in ids.items():
            x = trim_quiet(load(tid, who))
            takes[tid] = x
            lens[k] = len(x) / SR
        rows.append(dict(n=n, who=who, where=where, mood=mood, ids=ids, lens=lens,
                         text=re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', text)).strip()))
    mug = trim_quiet(load('j78_mug', 'jasper'))[:int(SR * MUG_MAX)]
    fade = int(SR * .25)
    mug[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    takes['j78_mug'] = mug
    # one clock for both films: each line takes the longer of its two takes
    t = 0.0
    beats = {}
    for r in rows:
        t += BEFORE.get(r['n'], GAP)
        n = r['n']
        if n == 0:
            beats['arrive'] = 4.6                       # cut from the view to them coming up the path
            beats['stop'] = 7.0
            beats['unhook'] = 7.0
        if n == 6:
            beats['rehook'] = t + .3                    # the mug back on his belt as she asks
        if n == 8:
            beats['point'] = t - BEFORE[8] + .1
        if n == 11:
            beats['scene8'] = t - BEFORE[11] + .3
        if n == 16:
            beats['tap'] = t - BEFORE[16] + .15
            beats['freeze'] = beats['tap'] + .35
            beats['panel_up'] = beats['tap'] + 1.4         # he vanishes first; the panel comes on the cut to her
        if n == 17:
            beats['look_ui'] = t - BEFORE[17] + .1
        if n == 23:
            beats['wink'] = t - BEFORE[23] + .15
            beats['panel_down'] = beats['wink'] + .9
        dur = max(r['lens'].values())
        r['start'], r['end'] = round(t, 3), round(t + dur, 3)
        t = r['end']
        if n == JG.MUG_AFTER:                           # the sip comes exactly on the name
            beats['sip'] = t - .25
            beats['mug'] = t - .15
            beats['mug_end'] = beats['mug'] + len(mug) / SR
            beats['lower'] = beats['mug_end'] - .3
            t = beats['mug_end']
    beats['end_lines'] = t
    length = round(t + TAIL, 3)
    beats['fade_out'] = length - 1.2
    return rows, beats, length, takes


def main():
    rows, beats, length, takes = build()
    sync = {}
    for g in 'fm':
        mix = np.zeros(int(length * SR) + SR, np.float32)
        lines = []
        place = [(r['start'], r['ids'].get('jasper') or r['ids'][g], r['who'], r['where']) for r in rows]
        place.append((beats['mug'], 'j78_mug', 'mug', 'body'))
        for start, tid, who, where in place:
            x = takes[tid]
            i = int(start * SR)
            mix[i:i + len(x)] += x[:len(mix) - i]
            if who == 'mug':
                continue
            tempo = TEMPO.get(who, 1.0)
            with open(os.path.join(OUT, tid + '.json'), encoding='utf-8') as f:
                al = json.load(f)['alignment']
            lines.append(dict(who=who, where=where, start=start, chars=al['characters'],
                              t0=[v / tempo for v in al['character_start_times_seconds']],
                              t1=[v / tempo for v in al['character_end_times_seconds']]))
        mix *= .89 / max(np.abs(mix).max(), 1e-6)
        path = os.path.join(OUT, f'voice_j78_{g}.wav')
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                              '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
        p.communicate(np.stack([mix, mix], 1).astype(np.float32).tobytes())
        sync[g] = lines
        print(path, round(len(mix) / SR, 2), 's')
    with open(os.path.join(HERE, 'jasper78_lipsync.json'), 'w', encoding='utf-8') as f:
        json.dump(sync, f)
    with open(os.path.join(HERE, 'jasper78_schedule.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(length=length, beats=beats, lines=[{k: v for k, v in r.items() if k != 'lens'} for r in rows]), f, indent=1)
    subs = [dict(t0=r['start'], t1=r['end'], who=r['who'], text=r['text'], **({'panel': True} if r['where'] == 'panel' else {}))
            for r in rows]
    subs.append(dict(t0=round(beats['mug'], 3), t1=round(beats['mug_end'], 3), who='jasper', text='[speech muffled by drinking]'))
    subs.sort(key=lambda s: s['t0'])
    T = dict(fps=24, length=length, lines=subs, captions=[], cues=[],
             panel=[round(beats['panel_up'], 3), round(beats['panel_down'] + .45, 3)])
    with open(os.path.join(ANIM, 'timing_j78.json'), 'w', encoding='utf-8') as f:
        json.dump(T, f, indent=1)
    print('length', length, {k: round(v, 2) for k, v in beats.items()})
    for r in rows:
        print(f"{r['start']:6.2f} {r['end']:6.2f} {r['who']:6s} {r['where']:5s} {r['text'][:60]}")


if __name__ == '__main__':
    main()
