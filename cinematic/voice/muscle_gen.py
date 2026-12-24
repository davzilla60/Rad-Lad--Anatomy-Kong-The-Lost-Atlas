"""Voices the World 2 opening film, "What's in a Name?" (Muscle Mayhem), from
Downloads/The_Lost_Atlas_World_2_Muscle_Mayhem_Design_and_Jasper_Tutorial.docx, section 2.
The script spells the first world "Fossil Fails"; the game says Fossil Falls.

  python muscle_gen.py [--redo] [--only m1_04]

Jasper is the Country Craftsman voice, the radiographer is Amelia, both eleven_v3 with direction on every line.
Takes: muscle_out/<id>.mp3 + .json (mouth timing).
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import gen

gen.OUT = os.path.join(gen.HERE, 'muscle_out')
gen.VOICES['jasper'] = 'kAXSxs17BYwCxcleeuLV'
gen.SPEED['jasper'] = 1.0
gen.STABILITY['jasper'] = 0.0
gen.STABILITY['f'] = 0.0
VKEY = {'jasper': 'jasper', 'hero': 'f'}

# (who, text with v3 direction, mood for the face)
SCENE = [
    ('jasper', "[delighted, warm, calling out] Well, well, well! Look who made it!", 'amused'),                                      # 0
    ('hero', "[surprised, happy to see him] Jasper! What are you doing here?", 'shocked'),
    ('jasper', "[cheerful, folksy] Just checkin' up on ya! How've ya been getting along?", 'amused'),
    ('hero', "[modest, a little proud] I managed to get through Fossil Falls.", 'amused'),
    ('jasper', "[impressed] That ya did! [chuckles] Heard you gave Katrina quite the workout! [lowering his voice, confiding] Though "
               "between you and me, I reckon she's not quite as bad as she makes herself out to be.", 'amused'),
    ('hero', "[curious, looking around in wonder] And what exactly is this place?", 'neutral'),                                       # 5
    ('jasper', "[grand, showman] Welcome to Muscle Mayhem, my friend! [intrigued] Now, ever noticed how muscles have such peculiar "
               "names?", 'amused'),
    ('hero', "[unsure, shrugging] Sometimes.", 'wry'),
    ('jasper', "[warm, explaining] There's a reason for that. A lot of their names come from Latin and Greek. [building enthusiasm] Once "
               "you learn the clues, the names can tell you where a muscle is, how big it is, what shape it has, or what it does!", 'amused'),
    ('jasper', "[catching himself, sheepish] Well... not everything. [bright] But quite a bit!", 'wry'),
    ('jasper', "[excited, like a showman] Take maximus: the biggest! Minimus: the smallest! Medialis: toward the middle! Lateralis: "
               "toward the side!", 'amused'),                                                                                         # 10
    ('jasper', "[faster, getting carried away] Rectus means straight. Longus means long. Brevis means short! [breathless] Then you've got "
               "biceps, triceps, flexor, extensor...", 'amused'),
    ('jasper', "[rattling on, very fast, breathless] ...and sternocleidomastoid, which tells you rather a lot about its attachments, "
               "and—", 'amused'),
    ('hero', "[trying to get a word in, gentle] Jasper...", 'wry'),
    ('jasper', "[oblivious, racing on excitedly] —we haven't even started on fibre orientation, origin and insertion—", 'amused'),
    ('hero', "[shouting, exasperated] JASPER!", 'shocked'),                                                                           # 15
    ('jasper', "[a pause, taken aback, slowly] Good heavens. [sheepish] This is getting a bit complicated, isn't it?", 'shocked'),
    ('jasper', "[brisk, cheerful] Tell ya what. Forget all this! [inviting] Come along, let me show ya a trick!", 'amused'),
    ('hero', "[confused, hurrying] Wait, where are we going?", 'shocked'),
    ('jasper', "[calling back, jolly] Best way to learn anatomy is to get your hands on it! [quick, reassuring] Figuratively speaking, of "
               "course. [chuckles] We haven't got the dissection room booked!", 'amused'),
]


def takes():
    return [(f'm1_{n:02d}', VKEY[w], text) for n, (w, text, mood) in enumerate(SCENE)]


def main():
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1].split(',') if '--only' in a else None
    todo = [x for x in takes() if (not only or x[0] in only) and ('--redo' in a or not os.path.exists(os.path.join(gen.OUT, x[0] + '.mp3')))]
    with ThreadPoolExecutor(3) as ex:
        for x, d in zip(todo, ex.map(lambda x: gen.voice(*x, 'eleven_v3'), todo)):
            print(f'{x[0]}: {d:.2f}s', flush=True)


if __name__ == '__main__':
    main()
