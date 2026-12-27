"""Voices "The Plexus Gate", the film after 2-5: a gate of vertebrae opens, and Jasper explains the nerves of the arms and legs.

  python plexus_gate_gen.py [--redo] [--only pg_02]

Jasper is Country Craftsman, the radiographer is Amelia, both eleven_v3. Takes: plexus_out/<id>.mp3 + .json (mouth timing).
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import gen

gen.OUT = os.path.join(gen.HERE, 'plexus_out')
gen.VOICES['jasper'] = 'kAXSxs17BYwCxcleeuLV'
gen.SPEED['jasper'] = 1.0
gen.STABILITY['jasper'] = gen.STABILITY['f'] = 0.0
VKEY = {'jasper': 'jasper', 'hero': 'f'}

# (who, text with v3 direction, mood for the face)
SCENE = [
    ('hero', "[soft gasp, amazed, under her breath] Oh, wow. It's another one.", 'awe'),                                               # 0
    ('hero', "[calling out] Jasper? There's a portal here!", 'neutral'),
    ('jasper', "[telling a story, very pleased with himself] And that, my friends, is why you never arm-wrestle an octopus!", 'delight'),  # 2
    ('jasper', "[puzzled, then sheepish] Oh. You ain't my book club.", 'wry'),
    ('hero', "[trying not to laugh, then curious] Jasper, look. Is it another optional boss?", 'amused'),                               # 4
    ('jasper', "[impressed, lowering his voice] It surely is. The Plexus Keeper. [mysterious] Guardian of the nerves that make your muscles move.", 'amused'),
    ('hero', "[surprised] I thought muscles just... moved.", 'shocked'),                                                               # 6
    ('jasper', "[chuckles warmly] Not without an order! The message runs down your spinal cord, and nerves carry it out between the bones of your back.", 'amused'),
    ('jasper', "[building wonder] Low in the neck, five nerve roots weave together: C five to T one. That's the brachial plexus. [amazed] It runs the whole arm!", 'delight'),   # 8
    ('jasper', "[warm, with wonder] Further down, the lumbar and sacral nerves weave a plexus of their own. And those ones run the legs.", 'delight'),
    ('hero', "[working it out, excited] So if a nerve gets hurt, I can tell which muscles will go weak?", 'awe'),                       # 10
    ('jasper', "[delighted, proud] Now that is the cleverest thing I've heard all day!", 'delight'),
    ('jasper', "[honest, gentle] The Keeper is tougher than anything out here, so it's entirely up to you. [sly, playful] But a good student never leaves with empty pockets.", 'amused'),   # 12
    ('jasper', "[inviting, cheerful] So, whaddya say? Do you want to challenge the Plexus Keeper?", 'delight'),
]


def takes():
    return [(f'pg_{n:02d}', VKEY[w], text) for n, (w, text, mood) in enumerate(SCENE)]


if __name__ == '__main__':
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1].split(',') if '--only' in a else None
    todo = [x for x in takes() if (not only or x[0] in only) and ('--redo' in a or not os.path.exists(os.path.join(gen.OUT, x[0] + '.mp3')))]
    with ThreadPoolExecutor(3) as ex:
        for x, d in zip(todo, ex.map(lambda x: gen.voice(*x, 'eleven_v3'), todo)):
            print(f'{x[0]}: {d:.2f}s', flush=True)
