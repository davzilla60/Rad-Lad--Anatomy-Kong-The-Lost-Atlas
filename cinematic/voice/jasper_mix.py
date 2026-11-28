"""Lays out Scene 1 ("The stranger with a walking stick") on the voices, and builds
its audio and timing.

  python jasper_mix.py

  jasper_schedule.json        when each line plays (film time), and the story beats the
                              Blender scene (anim/jasper3d.py) hangs its action on
  jasper_out/voice_j1_<g>.wav every line at its time, levelled, with the vault's echo
  jasper_lipsync.json         per film: each line's characters and their times, for the mouths
  ../anim/timing_j1.json      subtitles, captions, sound cues and length for the game

Jasper's takes are played 8% quicker (pitch kept): the voice is an unhurried storyteller.
"""
import json
import os
import re
import subprocess

import numpy as np

import jasper_gen as JG
from mix import decode, level, room, SR

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'jasper_out')
ANIM = os.path.join(HERE, '..', 'anim')
TEMPO = {'jasper': 1.08}
GAP = .3
# extra time before line n, for the action between lines
BEFORE = {0: 9.4,          # fade in; she looks up at the empty oculus and sighs; tap, tap, tap; he shuffles in
          3: 2.9,          # the back stretch and groan, then he straightens up cheerfully
          6: 1.1}          # he peers at the page in her hands
TAIL = 4.6                 # the pull back to the side-on view, the chapter title, the fade


def take_len(tid, who):
    with open(os.path.join(OUT, tid + '.json'), encoding='utf-8') as f:
        al = json.load(f)['alignment']
    return al['character_end_times_seconds'][-1] / TEMPO.get(who, 1.0)


def build():
    rows = []
    for n, (who, text, mood) in enumerate(JG.SCENE1):
        ids = {'jasper': f'j1_{n:02d}'} if who == 'jasper' else {g: f'j1h{g}_{n:02d}' for g in 'fm'}
        dur = max(take_len(i, who) for i in ids.values())
        rows.append(dict(n=n, who=who, text=re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', text)).strip(), mood=mood, ids=ids, dur=dur))
    t = 0.0
    beats = {}
    for r in rows:
        t += BEFORE.get(r['n'], GAP)
        if r['n'] == 3:                                  # the groan sits in the beat before "Anyway!"
            beats['stretch'] = t - BEFORE[3]
            beats['groan'] = beats['stretch'] + .25
            beats['straighten'] = t - .55
        if r['n'] == 6:
            beats['peer'] = t - BEFORE[6]
        r['start'], r['end'] = round(t, 3), round(t + r['dur'], 3)
        t = r['end']
    beats['last_line_end'] = t
    beats['pull_back'] = t + .2
    beats['title'] = t + 1.3
    length = round(t + TAIL, 3)
    beats['fade_out'] = length - 1.2
    return rows, beats, length


def stretch(x, tempo):
    """Speed a take up without changing its pitch (ffmpeg atempo)."""
    if abs(tempo - 1) < 1e-3:
        return x
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                        '-af', f'atempo={tempo}', '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(),
                       capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def main():
    rows, beats, length = build()
    from scipy.signal import fftconvolve
    ir = room(0)
    sync = {}
    for g in ('f', 'm'):
        dry = np.zeros(int(length * SR) + SR, np.float32)
        lines = []
        place = [(r['start'], r['ids'].get('jasper') or r['ids'][g], r['who']) for r in rows]
        place.append((beats['groan'], 'j1_groan', 'jasper'))
        for start, tid, who in place:
            tempo = TEMPO.get(who, 1.0)
            x = stretch(level(decode(os.path.join(OUT, tid + '.mp3'))), tempo)
            i = int(start * SR)
            dry[i:i + len(x)] += x[:len(dry) - i]
            with open(os.path.join(OUT, tid + '.json'), encoding='utf-8') as f:
                al = json.load(f)['alignment']
            lines.append(dict(who=who, start=start, chars=al['characters'],
                              t0=[v / tempo for v in al['character_start_times_seconds']],
                              t1=[v / tempo for v in al['character_end_times_seconds']]))
        wet = fftconvolve(dry, ir)[:len(dry)].astype(np.float32)
        mix = dry + wet * .22
        mix *= .89 / max(np.abs(mix).max(), 1e-6)
        path = os.path.join(OUT, f'voice_j1_{g}.wav')
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                              '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
        p.communicate(np.stack([mix, mix], 1).astype(np.float32).tobytes())
        sync[g] = lines
        print(path, round(len(mix) / SR, 2), 's')
    with open(os.path.join(HERE, 'jasper_lipsync.json'), 'w', encoding='utf-8') as f:
        json.dump(sync, f)
    with open(os.path.join(HERE, 'jasper_schedule.json'), 'w', encoding='utf-8') as f:
        json.dump(dict(length=length, beats=beats, lines=rows), f, indent=1)
    # the game's timing: subtitles, the chapter title, the cane and the footsteps
    taps = [4.6, 5.4, 6.2]                               # tap. tap. tap. -- heard before he is seen
    walk0, walk1 = 6.4, rows[0]['start'] + 3.2           # his shuffle in (matches jasper3d.WALK_IN)
    t, k = walk0, 0
    steps = []
    while t < walk1:
        (taps if k % 2 == 0 else steps).append(round(t, 3))
        t += .62
        k += 1
    T = dict(fps=24, length=length,
             lines=[dict(t0=r['start'], t1=r['end'], who=r['who'], text=r['text']) for r in rows],
             captions=[dict(t0=round(beats['title'], 3), t1=round(length - .3, 3), text='CHAPTER 0 — A HELPING HAND')],
             # no drone: the film carries its own music now (music_pack.py)
             cues=sorted([dict(t=x, sfx='tap') for x in taps] +
                         # footsteps only before he speaks: under a line they muddy it
                         [dict(t=x, sfx='step') for x in steps if x < rows[0]['start'] - .1] +
                         [dict(t=round(beats['title'], 3), sfx='flourish')],
                         key=lambda c: c['t']))
    with open(os.path.join(ANIM, 'timing_j1.json'), 'w', encoding='utf-8') as f:
        json.dump(T, f, indent=1)
    print('length', length, 'beats', {k: round(v, 2) for k, v in beats.items()})
    for r in rows:
        print(f"{r['start']:6.2f} {r['end']:6.2f} {r['who']:6s} {r['text'][:60]}")


if __name__ == '__main__':
    main()
