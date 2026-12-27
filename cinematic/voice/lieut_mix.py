"""Lays out the scene after the Wild Warden on its voices (lieut_gen.py): python lieut_mix.py
  lieut_schedule.json, lieut_lipsync.json, lieut_out/voice_lt.wav, ../anim/timing_lt.json (subtitles)"""
import json, os, re, subprocess
import numpy as np
import lieut_gen as LG
from mix import decode, level, SR
from visitor_mix import trim
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'lieut_out')
BEFORE = {0: 9.3, 1: .55, 2: .75, 3: 3.0, 4: 4.1}     # the fight on the screen; ...; he gets up; the blow and the dark
TAIL = 1.7
def main():
    rows, takes, sync, t = [], [], [], 0.0
    for n, (who, text, mood) in enumerate(LG.SCENE):
        x, cut = trim(level(decode(LG.path(n) + '.mp3'))); t += BEFORE[n]
        rows.append(dict(n=n, who=who, mood=mood, start=round(t, 3), end=round(t + len(x) / SR, 3), text=re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', text)).strip()))
        takes.append(x); al = json.load(open(LG.path(n) + '.json', encoding='utf-8'))['alignment']
        sync.append(dict(who=who, start=rows[-1]['start'], chars=al['characters'], t0=[v - cut for v in al['character_start_times_seconds']], t1=[v - cut for v in al['character_end_times_seconds']])); t += len(x) / SR
    word = lambda n, w: rows[n]['start'] + sync[n]['t0'][''.join(sync[n]['chars']).lower().rindex(w)]
    S, E = [r['start'] for r in rows], [r['end'] for r in rows]; hit = E[3] + 1.15
    B = dict(on=1.2, win=5.2, pull=5.9, well=word(0, "they're"), chair=word(1, 'faced'), rise=E[2] + .25, up=E[2] + 1.9, front=S[3] - .35, falls=word(3, 'falls...'), then=word(3, "then"), wind=hit - .42, hit=hit, step=word(3, 'then') - 1.0, dark=hit + 1.4, red=hit + 2.95, quip=S[4])
    length = round(round((E[-1] + TAIL) * 24) / 24, 4); mix = np.zeros(int(length * SR) + SR, np.float32)
    for r, x in zip(rows, takes): i = int(r['start'] * SR); mix[i:i + len(x)] += x
    mix *= .89 / np.abs(mix).max()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', os.path.join(OUT, 'voice_lt.wav')], stdin=subprocess.PIPE); p.communicate(mix.tobytes())
    tim = dict(fps=24, length=length, captions=[], cues=[], lines=[dict(t0=r['start'], t1=r['end'], who='shadow', text=r['text']) for r in rows])
    for name, d in (('lieut_lipsync.json', sync), ('lieut_schedule.json', dict(length=length, beats={k: round(v, 3) for k, v in B.items()}, lines=rows)), ('../anim/timing_lt.json', tim)): json.dump(d, open(os.path.join(HERE, name), 'w', encoding='utf-8'), indent=None if 'sync' in name else 1)
    print('length', length, {k: round(v, 2) for k, v in B.items()}); [print(f"{r['start']:6.2f} {r['end']:6.2f} {r['who']:7s} {r['text']}") for r in rows]
if __name__ == '__main__': main()
