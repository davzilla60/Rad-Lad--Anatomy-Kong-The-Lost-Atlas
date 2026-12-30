"""Voices "The Vault Keeper", the film after 2-3: Katrina goes to the vault to ask about the Atlas.

  python vault_gen.py [--redo] [--only vk_00,vk_03]

Katrina is Leslie. The Vault Keeper is Blue: the takes the user chose at the audition (keeper_audition.py), cut out of it here.
Takes: vault_out/<id>.mp3 (+ .json, mouth timing; the Keeper wears a mask and needs none).
"""
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import gen

gen.OUT = os.path.join(gen.HERE, 'vault_out')
gen.VOICES['kat'] = 'sIiRahyxBt2egNH9gWXf'
gen.VOICES['keeper'] = 'YGWwh1G8pUwWmJyCCpma'      # Blue
gen.STABILITY['kat'], gen.SPEED['kat'] = 0.0, 1.0
K, V = 'kat', 'keeper'
# (who, text with v3 direction, mood for the face)
SCENE = [
    (K, "[quiet, taking it in, under her breath] So this is where it all started.", 'doubt'),                                    # 0
    (K, "[calling out] Hello? Anybody home?", 'neutral'),
    (V, "The vault is closed.", 'mask'),                                                                                         # 2
    (K, "[gasps, startled] Jeez! [catching her breath, annoyed] How long you been standin' there?", 'shocked'),
    (V, "I have been standing here longer than the door.", 'mask'),                                                              # 4
    (K, "[recovering, businesslike] Right. So you're the keeper. I got some questions about the Atlas.", 'serious'),
    (V, "Ah. The Atlas. It is the first record of anatomy ever made. Before there were hospitals, before there were schools, somebody looked at the human body... and began to write it down. "
        "Every bone. Every muscle. Every nerve. Each detail, just as it was recorded in the earliest days of history.", 'mask'),   # 6
    (K, "[unimpressed, dry] Uh-huh. Real pretty. Now how 'bout the version that ain't for tourists?", 'wry'),
    (V, "I am afraid... I do not know what you mean.", 'mask'),                                                                  # 8
    (K, "[low, suspicious] Folks don't go to that much trouble to steal a book of bones. [serious, pressing] So I'll ask you plain. What else is in it? [quiet] What's in there that the public don't get told about?", 'serious'),
]
AUDITION = {2: ('blue_0_raw', 0, 2.0), 4: ('blue_0_raw', 4.66, None), 6: ('blue_1_raw', 0, None), 8: ('blue_2_raw', 0, None)}     # (take, from, to)


if __name__ == '__main__':
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1].split(',') if '--only' in a else None
    for n, (src, t0, t1) in AUDITION.items():
        p = os.path.join(gen.HERE, 'keeper_audition', src + '.mp3')
        cut = [*(['-ss', str(t0)] if t0 else []), *(['-to', str(t1)] if t1 else [])]
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', p, *cut, '-b:a', '192k', os.path.join(gen.OUT, f'vk_{n:02d}.mp3')], check=True)
    todo = [(f'vk_{n:02d}', w, t) for n, (w, t, _) in enumerate(SCENE) if w == K]
    todo = [x for x in todo if (not only or x[0] in only) and ('--redo' in a or not os.path.exists(os.path.join(gen.OUT, x[0] + '.mp3')))]
    with ThreadPoolExecutor(3) as ex:
        for x, d in zip(todo, ex.map(lambda x: gen.voice(*x, 'eleven_v3'), todo)):
            print(f'{x[0]}: {d:.2f}s', flush=True)
