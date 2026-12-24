"""Lays out "The Fine Print" on its voices (fine_gen.py): python fine_mix.py

  fine_schedule.json          when each line plays, and the beats anim/fineprint3d.py hangs its action on
  fine_out/voice_fp.wav       every line at its time
  fine_lipsync.json           each line's characters and times, for the mouths
  ../anim/timing_fp.json      subtitles and length for the game
"""
import json
import os
import re
import subprocess

import numpy as np

import fine_gen as FG
from mix import decode, level, SR
from muscle_mix import tempo
from visitor_mix import trim

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'fine_out')
GAP = .24
BEFORE = {0: 8.6,        # the empty vault; closer to her on the bone
          1: 1.1, 2: 1.2, 3: .9, 4: 1.1, 5: .45, 6: .05,
          7: 1.0,        # her head comes up; he is simply there
          8: .2, 10: 1.0,        # his bow
          12: .6, 13: .3, 19: .5, 20: .25,
          21: 1.2,       # she gets up
          22: .4, 23: .3, 24: .35, 25: -.45, 26: .2,
          27: 6.6,       # clause 4.2, on its own
          30: .5, 31: .3, 33: -.1,
          34: 11.4,      # a tap: clause 4.3
          35: 1.5,       # she reads it again; her shoulders ease
          36: 2.4,       # it dims; the empty pedestal
          37: .6, 38: .4, 45: .5, 47: 1.1, 49: .45, 52: .5, 55: .4,
          56: 2.3,       # the stick points; she looks where it points
          57: 3.0,       # nobody there
          58: 2.0, 59: .9,
          60: 3.6,       # along the wall
          61: 2.4,       # a violet blink
          62: 8.4,       # the lens; she pulls it free, and turns it over
          63: 1.3, 64: 2.9, 65: .8, 66: .6}
TAIL = 12.5              # she goes; the vault; one more light
TEMPO = {'jasper': 1.10, 'kat': 1.05}
PAUSE = {34: .42, 35: .55, 51: .34, 55: .42, 57: .7, 61: .8, 64: .5, 66: .5}     # the longest pause left inside a take


def tighten(x, most):
    """Shortens the silences inside a take to `most` seconds. Returns it and a map from old times to new."""
    w = int(SR * .01)
    n = len(x) // w
    e = np.sqrt(np.mean(x[:n * w].reshape(n, w) ** 2, 1))
    quiet = e < e.max() * .035
    keep, i, m = np.ones(len(x), bool), 0, int(most * 100)
    while i < n:
        j = i
        while j < n and quiet[j]:
            j += 1
        if j - i > m and i > 0 and j < n:
            c = (i + j) // 2                          # the middle of the pause goes
            d = (j - i - m) // 2
            keep[(c - d) * w:(c + d) * w] = False
        i = max(j, i + 1)
    y = x.copy()
    for k in np.flatnonzero(np.diff(keep.astype(int)) == -1):         # soft joins
        f = min(int(.012 * SR), k)
        y[k - f + 1:k + 1] *= np.linspace(1, 0, f)
    at = np.concatenate([[0], np.cumsum(keep)]) / SR
    return y[keep], lambda t: float(at[min(max(int(t * SR), 0), len(x))])


def main():
    rows, takes, sync, t = [], [], [], 0.0
    for n, (who, text, mood, part) in enumerate(FG.SCENE):
        tid = f'fp_{n:02d}'
        x, cut = trim(level(decode(os.path.join(OUT, tid + '.mp3'))))
        k = TEMPO[who]
        x, to = tighten(x, PAUSE.get(n, .3))
        x = tempo(x, k)
        t += BEFORE.get(n, GAP)
        rows.append(dict(n=n, who=who, mood=mood, part=part, id=tid, start=round(t, 3), end=round(t + len(x) / SR, 3),
                         text=re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', text)).strip()))
        takes.append(x)
        with open(os.path.join(OUT, tid + '.json'), encoding='utf-8') as f:
            al = json.load(f)['alignment']
        sync.append(dict(who=who, start=rows[-1]['start'], chars=al['characters'], t0=[to(v - cut) / k for v in al['character_start_times_seconds']],
                         t1=[to(v - cut) / k for v in al['character_end_times_seconds']]))
        t += len(x) / SR
    S, E = [r['start'] for r in rows], [r['end'] for r in rows]
    said = lambda n, w: S[n] + sync[n]['t0'][''.join(sync[n]['chars']).lower().rfind(w.lower())]        # when a word is said
    B = dict(dolly=5.2, shake=E[0] + .1, pouch=E[1] + .15, lean=E[3] + .2, jerk=S[5] + .55, cut_j=E[6] + .12,
             bow=E[9] + .02, survey=E[11] - .2, survey_end=said(12, 'spacious') + .9,
             stand=E[20] + .25, stood=E[20] + 1.45, flick=S[21] + .6, doc=S[21] + .85, doc_on=S[21] + 2.0,
             scroll=S[24] + .3, scroll_end=E[25] - .1, c42=E[26] - .55, read42=E[26] + .1, back42=S[27] - .25,
             heart=S[30] + .2, heart_end=S[31] + .6, tap43=E[33] + .35, read43=E[33] + .7, back43=S[34] - .15, reread=E[34] + .1, dim=E[35] + .35, dimmed=E[35] + 1.5,
             ped=E[35] + 1.0, knees=S[44] - .1, close=S[47] - .6, stick=E[55] + .25, follow=E[55] + 1.1, pov=E[55] + 1.75, away=E[56] + .7, gone=E[56] + .95,
             to_spot=E[57] + .3, at_spot=S[58] + 1.6, entrance=E[58] + .3, to_wall=E[59] + .4, at_wall=S[60] + .6, along=E[60] - 1.6,
             blink=E[60] + .9, freeze=E[60] + 1.3, kneel=said(61, 'what in') - .7, knelt=said(61, 'what in') + .7, macro=E[61] + .3, reach=E[61] + 2.8, pull=E[61] + 3.9, free=E[61] + 4.4,
             palm=E[61] + 5.0, turn=E[61] + 6.3, turned=E[61] + 7.6, look_back=E[62] + .35, pulse=E[63] + .5, to_pouch=E[63] + 1.5, laugh=S[66], close_hand=said(66, 'alright') - .1,
             rise=E[66] - 1.5, leave=E[66] - .3, wide=E[66] + 1.0, second=E[66] + 9.9, black=E[66] + 11.0)
    length = round(E[-1] + TAIL, 3)
    mix = np.zeros(int(length * SR) + SR, np.float32)
    for r, x in zip(rows, takes):
        i = int(r['start'] * SR)
        mix[i:i + len(x)] += x
    mix *= .89 / np.abs(mix).max()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', os.path.join(OUT, 'voice_fp.wav')], stdin=subprocess.PIPE)
    p.communicate(mix.tobytes())
    sched = dict(length=length, beats={k: round(float(v), 3) for k, v in B.items()}, lines=rows)
    tim = dict(fps=24, length=length, captions=[], cues=[], lines=[dict(t0=r['start'], t1=r['end'], who=r['who'], text=r['text']) for r in rows])
    for name, d in (('fine_lipsync.json', sync), ('fine_schedule.json', sched), ('../anim/timing_fp.json', tim)):
        with open(os.path.join(HERE, name), 'w', encoding='utf-8') as f:
            json.dump(d, f, indent=None if 'lipsync' in name else 1)
    print('length', length, sched['beats'])
    for r in rows:
        print(f"{r['n']:2d} {r['start']:6.2f} {r['end']:6.2f} {r['who']:6s} {r['text'][:70]}")


if __name__ == '__main__':
    main()
