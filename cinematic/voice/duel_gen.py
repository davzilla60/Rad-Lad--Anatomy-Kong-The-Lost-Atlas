"""Voices "The Vault Keeper, part two" (the fight; storyboards/vault_keeper_fight.md).

  python duel_gen.py [--redo] [--only dl_00,dl_03] [--takes n]

Katrina is Leslie, the Vault Keeper is Blue, as in vault_gen.py. Takes: duel_out/<id>.mp3 (+ .json, mouth timing).
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import gen
import vault_gen                                     # noqa: F401  (the two voices)

gen.OUT = os.path.join(gen.HERE, 'duel_out')
gen.SPEED['keeper'], gen.STABILITY['keeper'] = 1.0, 0.0
K, V = 'kat', 'keeper'
# (who, text with v3 direction, mood for the face)
SCENE = [
    (V, "[calm, measured] There is nothing else. There are the bones, the muscles, the nerves. That is the whole of the Atlas.", 'mask'),                 # 0
    (K, "[quiet, sure of herself] See... I'm pretty sure you do know.", 'wry'),
    (V, "[cool, flat] You are mistaken. Go home, Miss Stone.", 'mask'),                                                                                    # 2
    (K, "[wry, low] Y'know, last time I had to fight for somethin', I lost. [dry] To a radiographer. [beat, slow menace] I've had the chance to refine my skills since then.", 'serious'),
    (K, "[soft, fond, enjoying it] Say hello, boys.", 'amused'),                                                                                           # 4
    (V, "[unimpressed, unhurried] I have seen better.", 'mask'),
    (K, "[sharp command] Get her!", 'angry'),                                                                                                              # 6
    (V, "[polite, bored] Is that all?", 'mask'),
    (K, "[annoyed, breathing hard] Oh, I'm just warmin' up.", 'angry'),                                                                                    # 8
    (K, "[indignant] Oh, now that is just rude!", 'angry'),
    (V, "[calm, close, almost kind] You are very quick. But I have all the time in the world.", 'mask'),                                                   # 10
    (K, "[breathless, triumphant] Then you shoulda watched where you were standin'.", 'amused'),
    (K, "[out of breath, quiet, serious] Now. What else is in the book?", 'serious'),                                                                      # 12
    (V, "[long hesitation, shaken, very quiet] There is... something.", 'mask'),
    (K, "[effort, throwing hard] Hah!", 'angry'),                                                                                                          # 14: efforts
    (K, "[strained effort, swinging something heavy] Hyah!", 'angry'),
    (K, "[startled grunt, stumbling backwards] Whoa! Hey!", 'shocked'),                                                                                    # 16
    (K, "[loud battle shout, all her strength] Hraaah!", 'angry'),
    (V, "[a small, sharp gasp of surprise]  Ah!", 'mask'),                                                                                                 # 18
]

if __name__ == '__main__':
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1].split(',') if '--only' in a else None
    todo = [(f'dl_{n:02d}', w, t) for n, (w, t, _) in enumerate(SCENE)]
    todo = [x for x in todo if (not only or x[0] in only) and ('--redo' in a or not os.path.exists(os.path.join(gen.OUT, x[0] + '.mp3')))]
    with ThreadPoolExecutor(3) as ex:
        for x, d in zip(todo, ex.map(lambda x: gen.voice(*x, 'eleven_v3'), todo)):
            print(f'{x[0]}: {d:.2f}s', flush=True)
