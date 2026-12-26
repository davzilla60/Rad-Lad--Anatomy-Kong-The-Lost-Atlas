"""Voices the Wild Warden, the secret boss after 1-10 (played live in the game), and packs the lines for it.

  python warden_gen.py [--redo] [--only w_]    makes missing takes (warden_out/), then the pack

The Warden is Callum, the husky trickster, played a little higher and faster (he is a squirrel); his two booming lines go through
boss_mix.giant(). Jasper is the Country Craftsman, the radiographer is Amelia. Writes assets/audio/warden_voice.mp3 + .json.
Nothing here may hint at later story secrets.
"""
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import gen

HERE = os.path.dirname(os.path.abspath(__file__))
gen.OUT = os.path.join(HERE, 'warden_out')
gen.VOICES.update(warden='N2lVS1w4EtoT3dr4eOWO', jasper='kAXSxs17BYwCxcleeuLV')
gen.SPEED.update(warden=1.0, jasper=1.0)
gen.STABILITY.update(warden=0.0, f=0.0, jasper=.5)
W, B, R, J = 'warden', 'boom', 'hero', 'jasper'
LINES = [
    ('ww_boom1', B, "[booming, ancient, solemn] WHO DARES enter the burrow of the Wild Warden?"),
    ('ww_boom2', B, "[booming, menacing, slow] Keeper of the twelve pathways! Guardian of every nerve!"),
    ('ww_big', R, "[whispering, awed] That shadow is enormous..."),
    ('ww_down', W, "[clears throat] [annoyed] Ahem. Down here."),
    ('ww_sq', R, "[surprised, trying not to laugh] You're... a squirrel."),
    ('ww_the', W, "[offended, very proud] I am THE squirrel! Twelve nerves leave that skull, and I know every single way out."),
    ('ww_start', W, "[cocky, gleeful, fast] So! Let's find out if you've got the nerve!"),
    ('ww_acorn', W, "[playful, shouting] Incoming!"),
    ('ww_acorn2', W, "[cackling] And back they come!"),
    ('ww_tail', W, "[gleeful, shouting] Mind the tail!"),
    ('ww_pounce', W, "[shouting from above, excited] From the treetops!"),
    ('ww_snare', W, "[sly, sing-song] Careful where you stand..."),
    ('ww_path1', W, "[grand, powerful, building] Enough nuts. Behold... the TWELVE PATHWAYS!"),
    ('ww_path2', W, "[intense, commanding] Only one path is safe. Choose!"),
    ('ww_path3', W, "[breathless, fierce] Again! Twelve pathways, one way out!"),
    ('ww_open', W, "[dizzy, woozy] Whoa. Is the burrow spinning, or is it me?"),
    ('ww_right1', W, "[startled yelp] Ow! Beginner's luck!"),
    ('ww_right2', W, "[indignant, sputtering] Hey! Who told you that?"),
    ('ww_right3', W, "[grudging, impressed] Hmph. Not bad. For somebody with no tail."),
    ('ww_wrong1', W, "[delighted, laughing] Wrong! Oh, that is a lovely sound!"),
    ('ww_wrong2', W, "[smug, teasing] Nope! That nerve would be very lost."),
    ('ww_wrong3', W, "[mock sympathy] Ooh. So close. So very wrong."),
    ('ww_8', W, "[a little rattled] All right. The warm-up's over."),
    ('ww_4', W, "[shaken, disbelieving] Nobody gets this far. Nobody!"),
    ('ww_1', W, "[panicking, breathless] One heart left? I've got acorns older than you!"),
    ('ww_ko', W, "[smug, kindly] Off you pop. Come back when you've revised."),
    ('ww_out', W, "[panting, defeated] All right! All right. You know your nerves."),
    ('ww_prize', W, "[grumbling, reluctant] Here. The Acorn of Revelation. My best one. Throw it at a skeleton, and it'll stop dead and show you its film."),
    ('ww_prize2', W, "[warning, quick] It won't work on the big ones. So don't embarrass yourself."),
    ('ww_thanks', R, "[warm, touched] Thank you. I'll look after it."),
    ('ww_j1', J, "[cheerful, casual] Still hoarding, I see."),
    ('ww_you', W, "[flat, unimpressed] Oh. It's you."),
    ('ww_know', R, "[suspicious, amused] You two know each other?"),
    ('ww_j2', J, "[too quickly, innocent] Never met."),
    ('ww_no', W, "[too quickly] Not once."),
]
KEY = {W: 'warden', B: 'warden', R: 'f', J: 'jasper'}


def squirrel(x, sr):
    p = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-af', 'rubberband=pitch=1.19:tempo=1.06:formant=shifted', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-'],
                       input=np.pad(x, (0, sr // 8)).astype(np.float32).tobytes(), stdout=subprocess.PIPE, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def main():
    import boss_mix
    import tut_gen as TG
    import tut_pack as TP
    from jasper_mix import stretch, TEMPO
    from mix import decode, level, SR
    gen.OUT = os.path.join(HERE, 'warden_out')          # importing the Jasper scripts moves it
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
        x = squirrel(x, SR) if who == W else x
        x = TP.tidy(stretch(x, TEMPO.get(who, 1.0)))
        n, env = len(x), TP.envelope(x)
        x = np.clip((boss_mix.giant(x) if who == B else x) * .9, -1, 1)
        index[lid] = {'who': W if who == B else who, 'text': TG.plain(text), 'f': [round(t, 3), round(len(x) / SR, 3)], 'say': round(n / SR, 3), 'env_f': env}
        parts += [x, np.zeros(int(SR * .25), np.float32)]
        t += len(x) / SR + .25
    path = os.path.join(TP.OUT, 'warden_voice.mp3')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '80k', path], stdin=subprocess.PIPE)
    p.communicate(np.concatenate(parts).astype(np.float32).tobytes())
    with open(os.path.join(TP.OUT, 'warden_voice.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, separators=(',', ':'))
    print(path, round(t, 1), 's', os.path.getsize(path) // 1024, 'KB')
    for k, e in index.items():
        print(f"{k:10s} {e['f'][1]:5.2f}  {e['text'][:80]}")


if __name__ == '__main__':
    main()
