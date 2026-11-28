"""Voices tutorial Scenes 7-8 ("The giant of Fossil Falls" and "Jasper's little trick",
from cinematic/jasper/script.txt; the script spells it "Fossil Fails", the game says Falls).

  python jasper78_gen.py [--redo] [--only j78_04]

Jasper is the Country Craftsman voice; the radiographer's lines are voiced twice,
Amelia (f) and Johnny Kid (m). Takes go to jasper_out/<id>.mp3 + .json, as jasper_gen.py.
The [tags] steer eleven_v3's delivery and are never shown as subtitles.

The giant's name is never spoken: the mug take (j78_mug) is a muffled slurp, and its
subtitle is "[speech muffled by drinking]".
"""
import os
import sys

import gen

gen.OUT = os.path.join(gen.HERE, 'jasper_out')
gen.VOICES['jasper'] = 'kAXSxs17BYwCxcleeuLV'
gen.SPEED['jasper'] = 1.0
gen.STABILITY['jasper'] = 0.5

# (who, text with v3 direction, mood for the face, where: 'body' = the 3D Jasper, 'panel' = his portrait)
SCENE78 = [
    # Scene 7: the giant of Fossil Falls
    ('jasper', "[fond, gazing out over the view] Ahhh, Fossil Falls! Magnificent, isn't it? "
               "Would you believe this island grew around the remains of a single individual?", 'amused', 'body'),
    ('hero', '[astonished] Wait. That was actually a person?', 'shocked', 'body'),
    ('jasper', "[cheerful] Oh, indeed. Quite a remarkable fellow. [chuckles] Shoes must have been a nightmare.", 'amused', 'body'),
    ('hero', '[curious] Did the giant have a name?', 'neutral', 'body'),
    ('jasper', '[proudly] A name? Certainly! His name was...', 'amused', 'body'),
    ('jasper', '[lowering his mug, carrying on as if nothing happened] ...and quite the fascinating history he had, too!', 'amused', 'body'),
    ('hero', '[confused, starting to ask] Sorry, what was his—', 'shocked', 'body'),
    ('jasper', '[brightly, interrupting loudly] BUT! Enough ancient history for one day!', 'amused', 'body'),
    ('jasper', "[enthusiastic] There's a whole island waiting for you, pages to recover, and a woman named "
               "Katrina Stone who knows this place better than anyone.", 'amused', 'body'),
    ('hero', '[trying to cut in] Hang on, I—', 'determined', 'body'),
    ('jasper', "[barrelling on, fondly] Stubborn as a rock, that one! Mind your manners, keep your eyes open, and "
               "whatever you do, don't go poking about in places marked 'danger.' [dryly] Usually a clue, that.", 'wry', 'body'),
    # Scene 8: Jasper's little trick
    ('jasper', "[warmly] Well now, I reckon you're ready to head off on your own.", 'amused', 'body'),
    ('hero', "[surprised, a little worried] You're not coming with me?", 'shocked', 'body'),
    ('jasper', "[apologetic, chuckling] Oh, I'd go with ya, but I can't move around these levels as well as I used to.", 'wry', 'body'),
    ('hero', '[puzzled] These levels?', 'shocked', 'body'),
    ('jasper', '[quickly, then conspiratorial] Never you mind that! But I know a trick. See, I can talk to you...', 'wry', 'body'),
    ('jasper', '[delighted] ...like THIS!', 'amused', 'panel'),
    ('hero', '[looking around, confused] Jasper? Where are you?', 'shocked', 'body'),
    ('jasper', '[cheerful] Right down here, of course! No climbing, no running, and not a single step for these poor old knees.', 'amused', 'panel'),
    ('hero', '[baffled] How are you doing that?', 'shocked', 'body'),
    ('jasper', "[breezy] Oh, an old trick. I'll pop in if you need a hint, or if I happen to have something useful to say. "
               "[chuckles] Which is often!", 'amused', 'panel'),
    ('hero', "[suspicious] And what about the giant's—", 'determined', 'body'),
    ('jasper', "[briskly cutting in] Right! Onward to Fossil Falls! You'll want to start looking for Katrina. Off you go!", 'amused', 'panel'),
    ('hero', "[quietly, to themselves] ...He really doesn't like questions, does he?", 'wry', 'body'),
]
MUG_AFTER = 4          # the sip comes exactly as he reaches the name: after this line
SCENE8_FROM = 11       # the first line of Scene 8

# sounds that are not lines: (id, text). The mug: nothing intelligible, ever.
EXTRA = [('j78_mug', '[takes a long noisy slurp from a mug, mumbling unintelligibly into it] '
                     'Mmph-rmmph-mmph... mmph-mmph. [gulps]')]


def takes():
    """(id, voice key, text)"""
    out = [(i, 'jasper', text) for i, text in EXTRA]
    for n, (who, text, mood, where) in enumerate(SCENE78):
        if who == 'jasper':
            out.append((f'j78_{n:02d}', 'jasper', text))
        else:
            out += [(f'j78h{g}_{n:02d}', g, text) for g in 'fm']
    return out


def main():
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1] if '--only' in a else None
    for tid, vkey, text in takes():
        if only and not tid.startswith(only):
            continue
        if os.path.exists(os.path.join(gen.OUT, tid + '.mp3')) and '--redo' not in a:
            continue
        d = gen.voice(tid, vkey, text, 'eleven_v3')
        print(f'{tid}: {d:.2f}s', flush=True)


if __name__ == '__main__':
    main()
