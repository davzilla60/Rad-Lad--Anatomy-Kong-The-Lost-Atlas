"""Voices Scene 1 of the tutorial ("The stranger with a walking stick", from
cinematic/jasper/Anatomy_Kong_Complete_Jasper_Tutorial_Script.docx).

  python jasper_gen.py [--redo] [--only j1_03]

Jasper speaks in the voice the user chose (library id kAXSxs17BYwCxcleeuLV); the
radiographer's lines are voiced twice, Amelia (f) and Johnny Kid (m). Takes go to
jasper_out/<id>.mp3 + .json (per-character timing for the mouths), as gen.py does.
The [tags] steer eleven_v3's delivery and are never shown as subtitles.
"""
import os
import sys

import gen

gen.OUT = os.path.join(gen.HERE, 'jasper_out')
gen.VOICES['jasper'] = 'kAXSxs17BYwCxcleeuLV'
gen.SPEED['jasper'] = 1.0
gen.STABILITY['jasper'] = 0.5                      # "natural": keeps the old fellow's voice steady

# (who, text with v3 direction, mood for the face)
SCENE1 = [
    ('jasper', "[muttering, out of breath] Oh, good heavens... These pixels don't move as well as they used to!", 'wry'),
    ('hero', '[confused] Your... pixels?', 'shocked'),
    ('jasper', "[flustered] Hmm? Oh! Did I say pixels? [chuckles] I meant joints! These joints don't move as well as they used to. "
               "[sighs] Terrible things, joints.", 'amused'),
    ('jasper', "[cheerful] Anyway! Jasper's the name. A pleasure to make your acquaintance! And you must be the radiographer.", 'amused'),
    ('hero', '[suspicious] How did you know that?', 'determined'),
    ('jasper', "[amused, matter-of-fact] Scrubs, an anatomical page, and the look of someone who's just been handed "
               "far more work than they're paid for. Elementary, really.", 'amused'),
    ('jasper', '[knowingly] Oh dear. Let me guess: tall fellow, glasses, laboratory coat, and a rather unhealthy love '
               'of hearing himself talk?', 'wry'),
    ('hero', '[surprised] Dr Dissection. You know him?', 'shocked'),
    ('jasper', '[dryly] Oh, I know of him. Charming manners... right up until he ruins your day.', 'wry'),
    ('hero', '[determined] He scattered the Atlas pages everywhere. I have to get them back.', 'determined'),
    ('jasper', "[warmly, encouraging] Then an old fellow might be able to lend a hand. Come along! Let's get you moving.", 'amused'),
]


#  sounds that are not lines (no subtitle): (id, text)
EXTRA = [('j1_groan', '[stretching his back, an exaggerated little groan] Ooooh... ohh... [relieved sigh] ahh!')]


def takes():
    """(id, voice key, text, who, mood)"""
    out = [(i, 'jasper', text, 'jasper', 'wry') for i, text in EXTRA]
    for n, (who, text, mood) in enumerate(SCENE1):
        if who == 'jasper':
            out.append((f'j1_{n:02d}', 'jasper', text, who, mood))
        else:
            for g in ('f', 'm'):
                out.append((f'j1h{g}_{n:02d}', g, text, who, mood))
    return out


def main():
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1] if '--only' in a else None
    for tid, vkey, text, who, mood in takes():
        if only and not tid.startswith(only):
            continue
        if os.path.exists(os.path.join(gen.OUT, tid + '.mp3')) and '--redo' not in a:
            continue
        d = gen.voice(tid, vkey, text, 'eleven_v3')
        print(f'{tid}: {d:.2f}s  {text}', flush=True)


if __name__ == '__main__':
    main()
