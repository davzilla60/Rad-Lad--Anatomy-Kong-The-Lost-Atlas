"""Voices the secret scene after the Wild Warden: two of Dr Dissection's lieutenants, in shadow, watch the radiographer on a monitor.

  python lieut_gen.py [--redo] [--only lt_02]

Major Tomlin is Jerry B. (gen.VOICES['tomlin']). The other lieutenant is recorded in each of NERVE's voices until the user picks.
Neither is named on screen or in the subtitles. Takes: lieut_out/<id>.mp3 + .json; hers are lieut_out/<voice>_<id>.*
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import gen

OUT = gen.OUT = os.path.join(gen.HERE, 'lieut_out')
NERVE = {'seraphina': 'mJiaxdei54CMciYXeCtS', 'kristen': 'Qbw4VpyUrHEG7NigKzty', 'moriana': 'ahuwlnygfGOZ2gufNQh7'}
PICK = 'seraphina'                               # Dr Mellistra's voice, chosen by the user 2026-12-27
gen.VOICES.update(NERVE)
gen.SPEED.update({k: 1.0 for k in NERVE})
gen.STABILITY.update({k: 0.0 for k in NERVE}, tomlin=0.0)
SCENE = [
    ('nerve', "[cool, amused, unhurried] Twelve pathways... twelve correct answers. [impressed, silky] They're doing rather well.", 'amused'),
    ('tomlin', "[low scoff, gruff, dismissive] Hmph. They haven't faced Katrina yet.", 'wry'),
    ('nerve', "[softly, teasing, dangerous] And if Katrina can't stop them?", 'amused'),
    ('tomlin', "[low, slow, menacing] If Fossil Falls... falls... [pause] [growling, relishing it] then I'm up next.", 'determined'),
    ('nerve', "[sighs, dry, unimpressed] ...That was a new television.", 'wry'),
]


def takes():
    return [(f'{k}_lt_{n:02d}' if w == 'nerve' else f'lt_{n:02d}', k, t) for n, (w, t, m) in enumerate(SCENE) for k in (NERVE if w == 'nerve' else ('tomlin',))]


def path(n):
    return os.path.join(OUT, (PICK + '_' if SCENE[n][0] == 'nerve' else '') + f'lt_{n:02d}')


if __name__ == '__main__':
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1].split(',') if '--only' in a else None
    todo = [x for x in takes() if (not only or x[0] in only) and ('--redo' in a or not os.path.exists(os.path.join(gen.OUT, x[0] + '.mp3')))]
    with ThreadPoolExecutor(3) as ex:
        for x, d in zip(todo, ex.map(lambda x: gen.voice(*x, 'eleven_v3'), todo)):
            print(f'{x[0]}: {d:.2f}s', flush=True)
