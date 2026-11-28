"""Packs the tutorial's voice takes (tut_gen.py -> tut_out/) into one audio file per
radiographer, for the game.

  python tut_pack.py

  assets/audio/tut_voice_<g>.mp3  every Jasper line plus that radiographer's lines, end to end
  assets/audio/tut_voice.json     per line: who, subtitle, where it sits in each file, and a
                                  mouth envelope (30 per second) for the talking portrait

Jasper is played 8% quicker, as in the film, and long pauses inside a take are shortened.
"""
import json
import os
import subprocess

import numpy as np

import tut_gen as TG
from jasper_mix import stretch, TEMPO
from mix import decode, level, SR

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'tut_out')
OUT = os.path.join(HERE, '..', '..', 'assets', 'audio')
GAP = .25
ENV_HZ = 30


def tidy(x):
    """Trim the ends and squeeze any pause over 0.45 s down to 0.35 s."""
    win = int(SR * .02)
    n = len(x) // win
    e = np.sqrt(np.mean(x[:n * win].reshape(n, win) ** 2, 1))
    on = e > max(e.max() * .04, 1e-4)
    if not on.any():
        return x
    a, b = np.argmax(on), n - np.argmax(on[::-1])
    keep, run = [], 0
    for i in range(a, b):
        run = 0 if on[i] else run + 1
        if run * .02 <= .35:
            keep.append(i)
    y = np.concatenate([x[i * win:(i + 1) * win] for i in keep])
    pad = np.zeros(int(SR * .05), np.float32)
    return np.concatenate([pad, y, pad])


def envelope(x):
    hop = SR // ENV_HZ
    n = len(x) // hop
    e = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, 1))
    e = e / max(np.percentile(e, 95), 1e-4)
    return [round(float(min(1.0, v)), 2) for v in e]


def main():
    os.makedirs(OUT, exist_ok=True)
    index = {}
    for g in 'fm':
        parts, t = [], 0.0
        for lid, who, text in TG.LINES:
            tid = lid if who == 'jasper' else f'{lid}_{g}'
            x = decode(os.path.join(SRC, tid + '.mp3'))
            x = tidy(stretch(level(x), TEMPO.get(who, 1.0)))
            x = np.clip(x * .9, -1, 1)
            ent = index.setdefault(lid, {'who': who, 'text': TG.plain(text)})
            ent[g] = [round(t, 3), round(len(x) / SR, 3)]
            ent['env_' + g] = envelope(x)
            parts += [x, np.zeros(int(SR * GAP), np.float32)]
            t += len(x) / SR + GAP
        mix = np.concatenate(parts)
        path = os.path.join(OUT, f'tut_voice_{g}.mp3')
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-',
                              '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '64k', path], stdin=subprocess.PIPE)
        p.communicate(mix.astype(np.float32).tobytes())
        print(path, round(t, 1), 's', os.path.getsize(path) // 1024, 'KB')
    with open(os.path.join(OUT, 'tut_voice.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, separators=(',', ':'))
    for lid, e in index.items():
        print(f"{lid:12s} {e['f'][1]:5.2f} {e['m'][1]:5.2f}  {e['text'][:60]}")


if __name__ == '__main__':
    main()
