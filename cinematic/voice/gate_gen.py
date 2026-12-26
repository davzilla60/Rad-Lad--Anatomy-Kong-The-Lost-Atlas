"""Voices "The Nerve Gate", the film at the end of 1-10: the radiographer finds a portal, and Jasper explains the optional boss.

  python gate_gen.py [--redo] [--only ng_02]

Jasper is Country Craftsman, the radiographer is Amelia, both eleven_v3. Takes: gate_out/<id>.mp3 + .json (mouth timing).
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import gen

gen.OUT = os.path.join(gen.HERE, 'gate_out')
gen.VOICES['jasper'] = 'kAXSxs17BYwCxcleeuLV'
gen.SPEED['jasper'] = 1.0
gen.STABILITY['jasper'] = gen.STABILITY['f'] = 0.0
VKEY = {'jasper': 'jasper', 'hero': 'f'}

# (who, text with v3 direction, mood for the face)
SCENE = [
    ('hero', "[soft gasp, amazed, under her breath] Whoa... what is that?", 'awe'),                                                  # 0
    ('hero', "[calling out, a little unsure] Jasper? Are you around?", 'neutral'),
    ('jasper', "[laughing heartily to himself] Ha ha ha! Rub the screen with a banana? [laughs, scoffing] Ridiculous!", 'delight'),   # 2
    ('jasper', "[startled, then sheepish and warm] Oh! Sorry, my friend. I got a little distracted.", 'wry'),
    ('hero', "[curious] Jasper, what is this portal? It doesn't look like one of Doctor Dissection's.", 'neutral'),                   # 4
    ('jasper', "[intrigued, folksy] No, it ain't one of his. [lowering his voice, mysterious] This one leads to an optional boss.", 'amused'),
    ('hero', "[surprised] An optional boss?", 'shocked'),                                                                             # 6
    ('jasper', "[warm, explaining] Ya see, anatomy doesn't exist on its own. Sometimes it's important to learn one piece, because it "
               "links to another.", 'amused'),
    ('jasper', "[building wonder] Take the openings in the skull. [amazed] Nerves come out through them!", 'delight'),                # 8
    ('jasper', "[confiding] The boss in there will test what you know about those nerves.", 'wry'),
    ('jasper', "[honest, gentle] Now, it's a harder challenge, so it's entirely up to you. [sly, playful] But there may be a reward "
               "for those who succeed. A little something to help you on your journey.", 'amused'),                                   # 10
    ('jasper', "[inviting, cheerful] So, whaddya say? Do you want to challenge the boss?", 'delight'),
]


def takes():
    return [(f'ng_{n:02d}', VKEY[w], text) for n, (w, text, mood) in enumerate(SCENE)]


if __name__ == '__main__':
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1].split(',') if '--only' in a else None
    todo = [x for x in takes() if (not only or x[0] in only) and ('--redo' in a or not os.path.exists(os.path.join(gen.OUT, x[0] + '.mp3')))]
    with ThreadPoolExecutor(3) as ex:
        for x, d in zip(todo, ex.map(lambda x: gen.voice(*x, 'eleven_v3'), todo)):
            print(f'{x[0]}: {d:.2f}s', flush=True)
