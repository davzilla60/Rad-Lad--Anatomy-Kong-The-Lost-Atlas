"""Voices the Plexus Keeper, the secret boss after 2-5 (played live in the game), and packs the lines for it.

  python plexus_boss_gen.py [--redo] [--only pk_]    makes missing takes (plexus_boss_out/), then the pack

The Keeper is Lily, slow and calm, with the same take a fifth lower woven in underneath, so it is no one voice. Jasper is the
Country Craftsman, the radiographer is Amelia. Writes assets/audio/plexus_voice.mp3 + .json. Nothing here may hint at later story secrets.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import gen

HERE = os.path.dirname(os.path.abspath(__file__))
gen.OUT = os.path.join(HERE, 'plexus_boss_out')
gen.VOICES.update(keeper='pFZP5JQG7iQjIQuC4Bku', jasper='kAXSxs17BYwCxcleeuLV')
gen.SPEED.update(keeper=.92, jasper=1.0)
gen.STABILITY.update(keeper=.5, f=0.0, jasper=.5)
K, R, J = 'keeper', 'hero', 'jasper'
LINES = [
    ('pk_who', K, "[slow, calm, ancient] Who pulls at my threads?"),
    ('pk_you', R, "[whispering, awed] You're... made of nerves."),
    ('pk_i', K, "[solemn, proud] I am the Keeper. Every step, every wave, every handshake passes through my loom."),
    ('pk_test', K, "[calm, serious] Show me you know which thread moves which muscle."),
    ('pk_know', R, "[determined] I've been practising."),
    ('pk_start', K, "[grand, powerful] Then let us weave."),
    ('pk_shut', K, "[calm warning] Mind the shuttle."),
    ('pk_warp', K, "[calm, commanding] The threads fall. Find the gap."),
    ('pk_tap', K, "[amused, quiet] A simple reflex."),
    ('pk_weave1', K, "[grand, powerful, building] Enough. Behold... the GREAT WEAVE!"),
    ('pk_weave2', K, "[intense, quiet] One nerve has failed. Which one?"),
    ('pk_weave3', K, "[intense] Another muscle falls silent."),
    ('pk_open', K, "[weary, faint] My threads... have gone slack."),
    ('pk_right1', K, "[approving, calm] Yes. Well traced."),
    ('pk_right2', K, "[surprised, impressed] You followed it all the way."),
    ('pk_right3', K, "[warm, quiet] Mm. A steady hand."),
    ('pk_wrong1', K, "[calm, disappointed] No. That thread goes elsewhere."),
    ('pk_wrong2', K, "[quiet, grave] The muscle does not answer."),
    ('pk_wrong3', K, "[patient] Trace it again, from the spine."),
    ('pk_8', K, "[calm, building] Good. Now the threads grow finer."),
    ('pk_4', K, "[impressed, grave] Few have come this far into the loom."),
    ('pk_1', K, "[breathless, soft] One thread left. Hold it gently."),
    ('pk_ko', K, "[gentle, kind] Rest. Nerves take time to heal."),
    ('pk_out', K, "[warm, weary] Beautifully woven. You know your nerves, from the spine to the fingertips."),
    ('pk_prize', K, "[solemn, kind] Take this. The Reflex. If you fall, it will pull you back before you have time to think."),
    ('pk_prize2', K, "[dry, amused] Once in each level. Even I can only catch you so often."),
    ('pk_thanks', R, "[warm, touched] Thank you. I'll try not to need it."),
    ('pk_j1', J, "[cheerful, delighted] Splendid! And not a single knot!"),
    ('pk_owe', K, "[flat, unimpressed] Jasper. You still owe me a scarf."),
    ('pk_j2', J, "[too quickly, innocent] I'm sure I don't know what you mean."),
]
KEY = {K: 'keeper', R: 'f', J: 'jasper'}


def woven(x, sr):
    """The take, the same take lower under it a hair late, and a long soft hall."""
    f = '[0:a]asplit=3[a][b][c];[b]rubberband=pitch=.667:formant=shifted,adelay=18,volume=.62[l];[c]rubberband=pitch=1.0:formant=shifted,adelay=34,volume=.30[m];[a][l][m]amix=inputs=3:normalize=0,aecho=.85:.5:70|140|230:.20|.13|.08[o]'
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-filter_complex', f, '-map', '[o]', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-'],
                       input=np.pad(x, (0, sr // 2)).astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True)
    y = np.frombuffer(p.stdout, np.float32).copy()
    return y / max(1e-6, np.abs(y).max()) * min(1.0, np.abs(x).max() * 1.05)


def main():
    import tut_gen as TG
    import tut_pack as TP
    from jasper_mix import stretch, TEMPO
    from mix import decode, level, SR
    gen.OUT = os.path.join(HERE, 'plexus_boss_out')          # importing the Jasper scripts moves it
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1] if '--only' in a else ''
    todo = [q for q in LINES if ('--redo' in a and q[0].startswith(only)) or not os.path.exists(os.path.join(gen.OUT, q[0] + '.mp3'))]
    with ThreadPoolExecutor(3) as ex:
        for lid, d in zip([q[0] for q in todo], ex.map(lambda q: gen.voice(q[0], KEY[q[1]], q[2], 'eleven_v3'), todo)):
            print(lid, round(d, 2), flush=True)
    index, parts, t = {}, [], 0.0
    for lid, who, text in LINES:
        x = level(decode(os.path.join(gen.OUT, lid + '.mp3')))
        x = TP.tidy(stretch(x, TEMPO.get(who, 1.0)))
        n, env = len(x), TP.envelope(x)
        x = np.clip((woven(x, SR) if who == K else x) * .9, -1, 1)
        index[lid] = {'who': who, 'text': TG.plain(text), 'f': [round(t, 3), round(len(x) / SR, 3)], 'say': round(n / SR, 3), 'env_f': env}
        parts += [x, np.zeros(int(SR * .25), np.float32)]
        t += len(x) / SR + .25
    path = os.path.join(TP.OUT, 'plexus_voice.mp3')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '80k', path], stdin=subprocess.PIPE)
    p.communicate(np.concatenate(parts).astype(np.float32).tobytes())
    with open(os.path.join(TP.OUT, 'plexus_voice.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, separators=(',', ':'))
    print(path, round(t, 1), 's', os.path.getsize(path) // 1024, 'KB')
    for k, e in index.items():
        print(f"{k:10s} {e['f'][1]:5.2f}  {e['text'][:80]}")


if __name__ == '__main__':
    main()
