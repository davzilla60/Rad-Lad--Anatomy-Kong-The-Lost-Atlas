"""Voices the 1-10 boss fight (played live in the game, not in a film) and packs them for it.

  python fight_gen.py [--redo] [--only k_]    makes missing takes (fight_out/), then the pack

Katrina is Leslie; Marrow Master is Katrina through boss_mix.giant(); Jasper, by way of his little trick, is the
Country Craftsman; the radiographer is Amelia. Writes assets/audio/fight_voice.mp3 + .json (same shape as tut_voice.json).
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
gen.OUT = os.path.join(HERE, 'fight_out')
gen.VOICES.update(kat='sIiRahyxBt2egNH9gWXf', jasper='kAXSxs17BYwCxcleeuLV')
gen.SPEED.update(kat=1.0, jasper=1.0)
gen.STABILITY.update(kat=0.0, f=0.0, jasper=.5)

# id, who (mm = Marrow Master), text with v3 direction
LINES = [
    ('k_right1', 'kat', "[surprised, amused] Huh. Not bad!"),
    ('k_right2', 'kat', "[laughing, impressed] Alright, alright! Maybe you do know your anatomy."),
    ('k_right3', 'kat', "[grunts] Oof! Lucky shot, that's all."),
    ('k_wrong1', 'kat', "[teasing, confident] Careful now. That's not the structure you're lookin' for!"),
    ('k_wrong2', 'kat', "[smug, playful] Nope! Look again, radiographer."),
    ('k_dodge', 'kat', "[playful, calling out] Think fast!"),
    ('k_open', 'kat', "[out of breath] Whew. Alright, c'mon then. Show me what you've got."),
    ('k_half', 'kat', "[panting, a little worried] Phew... You're makin' me work for this."),
    ('k_low', 'kat', "[exhausted, disbelieving, breathing hard] Well, I'll be... you're tougher than you look!"),
    ('k_win', 'kat', "[kindly, a little proud] Catch your breath. I ain't goin' anywhere."),
    ('m_start', 'mm', "[furious, booming] The bones of this island fight with me now!"),
    ('m_right1', 'mm', "[grunts in pain] Argh! Lucky guess!"),
    ('m_right2', 'mm', "[startled, straining] You know these bones?"),
    ('m_right3', 'mm', "[pained, angry] Gah! Quit doin' that!"),
    ('m_wrong1', 'mm', "[shouting, triumphant] Wrong! Now feel the weight of the island!"),
    ('m_wrong2', 'mm', "[shouting] Down you go!"),
    ('m_wrong3', 'mm', "[menacing] Wrong bone, radiographer!"),
    ('m_15', 'mm', "[wincing, uneasy] That one... cracked somethin'."),
    ('m_10', 'mm', "[alarmed, straining] No... he's comin' apart! Hold together, old friend!"),
    ('m_5', 'mm', "[exhausted, desperate] I can't... hold these bones... much longer!"),
    ('m_2', 'mm', "[pleading, voice breaking] Please... just stay down!"),
    ('m_win', 'mm', "[heavy, weary] Stay down, radiographer."),
    ('m_out', 'mm', "[broken, exhausted sigh] Enough... Let him rest."),
    ('j_psst', 'jasper', "[hushed, cheerful] Psst! Only me! Remember my little trick?"),
    ('j_what', 'hero', "[shocked, relieved] Jasper! What IS that thing?"),
    ('j_avatar', 'jasper', "[awed, then matter-of-fact] An avatar! She's built it from the bones of the island. "
                           "It isn't the giant himself, thank goodness."),
    ('j_how', 'jasper', "[urgent, encouraging] Katrina's inside, holding it all together. Name its bones, and she'll lose her grip on them!"),
    ('j_fist', 'jasper', "[dryly] Oh, and do mind the fists. They look rather heavy."),
    ('j_great', 'hero', "[flat, dry] Great. Thanks, Jasper."),
    ('j_half', 'jasper', "[excited, hushed] It's coming apart at the joints! Keep going!"),
]
KEY = {'kat': 'kat', 'mm': 'kat', 'hero': 'f', 'jasper': 'jasper'}


def main():
    import boss_mix
    import tut_pack as TP
    from jasper_mix import stretch, TEMPO
    from mix import decode, level, SR
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1] if '--only' in a else ''
    todo = [q for q in LINES if ('--redo' in a and q[0].startswith(only)) or not os.path.exists(os.path.join(gen.OUT, q[0] + '.mp3'))]
    with ThreadPoolExecutor(3) as ex:
        for lid, d in zip([q[0] for q in todo], ex.map(lambda q: gen.voice(q[0], KEY[q[1]], q[2], 'eleven_v3'), todo)):
            print(lid, round(d, 2), flush=True)
    index, parts, t = {}, [], 0.0
    import tut_gen as TG
    for lid, who, text in LINES:
        x = TP.tidy(stretch(level(decode(os.path.join(gen.OUT, lid + '.mp3'))), TEMPO.get(who, 1.0)))
        n = len(x)
        env = TP.envelope(x)
        if who == 'mm':
            x = boss_mix.giant(x)
        x = np.clip(x * .9, -1, 1)
        index[lid] = {'who': who, 'text': TG.plain(text), 'f': [round(t, 3), round(len(x) / SR, 3)], 'say': round(n / SR, 3), 'env_f': env}
        parts += [x, np.zeros(int(SR * .25), np.float32)]
        t += len(x) / SR + .25
    path = os.path.join(TP.OUT, 'fight_voice.mp3')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '44100', '-c:a', 'libmp3lame',
                          '-b:a', '80k', path], stdin=subprocess.PIPE)
    p.communicate(np.concatenate(parts).astype(np.float32).tobytes())
    with open(os.path.join(TP.OUT, 'fight_voice.json'), 'w', encoding='utf-8') as f:
        json.dump(index, f, separators=(',', ':'))
    print(path, round(t, 1), 's', os.path.getsize(path) // 1024, 'KB')
    for k, e in index.items():
        print(f"{k:10s} {e['f'][1]:5.2f}  {e['text'][:70]}")


if __name__ == '__main__':
    main()
