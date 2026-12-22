"""Voices the three Level 10 films (Fossil Falls' boss): Katrina Stone and the radiographer inside the
giant's skull, from Downloads/Katrina_Stone_Fossil_Fails_Level_10_Boss_Script.docx.

  python boss_gen.py [--act 1|2|3] [--redo] [--only b1_07]

  act 1  the challenge (before phase 1)     act 2  Marrow Master (between the phases)
  act 3  Katrina yields (after phase 2)

Voices as in "An Unwelcome Visitor": Katrina is Leslie, the radiographer is Amelia, both eleven_v3 at
stability 0 with their own direction on every line. Takes: boss_out/<id>.mp3 + .json (mouth timing).
Guardrail (from the script): nothing here hints at later story secrets.
"""
import os
import sys

import gen

gen.OUT = os.path.join(gen.HERE, 'boss_out')
gen.VOICES['kat'] = 'sIiRahyxBt2egNH9gWXf'          # Leslie - Sassy Cowgirl
gen.STABILITY['kat'] = 0.0
gen.STABILITY['f'] = 0.0
gen.SPEED['kat'] = 1.0
WHO = {'kat': 'kat', 'hero': 'f'}

# act: [(who, text with v3 direction, mood for the face, shot)]
ACTS = {
    1: [
        ('kat', "[wry, unhurried drawl, not surprised] Well, well... Look who finally made it.", 'wry', 1),
        ('hero', "[catching her breath, wary, polite] Katrina Stone, I presume?", 'determined', 1),
        ('kat', "[easy, confident] That'd be me. [dry] Welcome to the end of the road.", 'wry', 1),
        ('hero', "[firm, direct] I've come for the Atlas pages.", 'determined', 2),
        ('kat', "[flat, resigned] Yeah. Figured as much.", 'serious', 2),
        ('kat', "[level, honest] Look, I've got nothin' personal against you. [grudging respect] Truth be told, I'm impressed "
                "you made it this far. [firm] But I made an agreement with Dr Dissection.", 'serious', 2),
        ('hero', "[shocked, accusing] You're helping him steal the Atlas?", 'shocked', 2),
        ('kat', "[stung, sharp] I agreed to safeguard these pages. That's all. [proud, quieter] I gave him my word. "
                "And where I come from, that still means somethin'.", 'annoyed', 2),
        ('hero', "[earnest, pleading] He's using you, Katrina.", 'determined', 2),
        ('kat', "[a flicker of doubt] Maybe. Maybe not. [hardening] But I don't break a contract just because someone asks me nicely. "
                "[low, protective] And I definitely don't let strangers walk into my home and take what they've come for.", 'serious', 2),
        ('hero', "[steeling herself, resolute] Then I guess we're doing this the hard way.", 'determined', 3),
        ('kat', "[pleased, a slow grin] Well now. Was wonderin' when you'd say that. [playful challenge] Let's see what you've "
                "learned on your little journey.", 'wry', 3),
        ('kat', "[teasing, then pointed] You've spent all this time runnin' around bones. Let's find out if you actually know "
                "what you're lookin' at.", 'wry', 3),
        ('kat', "[calm, ready] Ready, radiographer?", 'serious', 3),
        ('hero', "[determined, sure] Ready.", 'determined', 3),
        ('kat', "[bright, fierce] Then let's get started.", 'wry', 3),
    ],
    2: [
        ('kat', "[winded, half amused, on one knee] Well... Didn't see that comin'.", 'wry', 1),
        ('hero', "[gentle but firm, out of breath] It's over, Katrina. Just give me the pages.", 'determined', 1),
        ('kat', "[quiet, pained] I can't.", 'sad', 1),
        ('hero', "[frustrated, puzzled] Why not?", 'shocked', 1),
        ('kat', "[heavy, sincere] Because I made a promise.", 'sad', 1),
        ('kat', "[whispering, sorrowful, tender] Forgive me, old friend.", 'sad', 2),
        ('hero', "[uneasy, alarmed] Katrina... what are you doing?", 'shocked', 2),
        ('kat', "[grim, voice low] Somethin' I swore I'd never do.", 'serious', 2),
        ('kat', "[soft, aching, almost a prayer] Just this once. And then you can rest.", 'sad', 3),
        ('hero', "[stunned, deadpan] Okay... that's new.", 'shocked', 4),
        ('kat', "[shouting over a storm, fierce] You wanted those pages? Then you're gonna have to earn 'em!", 'angry', 4),
    ],
    3: [
        ('kat', "[exhausted, quiet, ashamed] I'm sorry.", 'sad', 2),
        ('hero', "[kind, concerned] Are you alright?", 'determined', 2),
        ('kat', "[disbelieving, tired] You're askin' me that? After everything I just threw at you?", 'shocked', 2),
        ('hero', "[gentle, simple] I only came for the Atlas pages.", 'determined', 2),
        ('kat', "[soft, conceding] Yeah. I know. [wry respect] I suppose you've earned 'em.", 'wry', 2),
        ('kat', "[plain, warm] Take 'em.", 'serious', 3),
        ('hero', "[sincere] Thank you.", 'determined', 3),
        ('kat', "[troubled, lowering her voice] Don't thank me just yet. There's somethin' about that doctor of yours that ain't "
                "sitting right with me.", 'serious', 3),
        ('hero', "[surprised] Dissection?", 'shocked', 3),
        ('kat', "[slow, working it out] Yeah. He was awfully interested in whether I'd use this.", 'serious', 3),
        ('hero', "[puzzled] Why?", 'shocked', 3),
        ('kat', "[steely, resolved] That's what I intend to find out.", 'annoyed', 3),
        ('kat', "[calling after her, gruff but fond] Hey! Be careful out there. [teasing] And try not to go causin' trouble in "
                "everybody else's backyard.", 'wry', 4),
        ('hero', "[smiling, cheeky] No promises.", 'wry', 4),
        ('kat', "[alone, murmuring, suspicious] What exactly were you after, Doctor?", 'serious', 4),
    ],
}


def takes(acts=(1, 2, 3)):
    return [(f'b{a}_{n:02d}', WHO[who], text) for a in acts for n, (who, text, mood, shot) in enumerate(ACTS[a])]


def main():
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1].split(',') if '--only' in a else None
    acts = (int(a[a.index('--act') + 1]),) if '--act' in a else (1, 2, 3)
    for tid, vkey, text in takes(acts):
        if only and not any(tid.startswith(o) for o in only):
            continue
        if os.path.exists(os.path.join(gen.OUT, tid + '.mp3')) and '--redo' not in a:
            continue
        d = gen.voice(tid, vkey, text, 'eleven_v3')
        print(f'{tid}: {d:.2f}s', flush=True)


if __name__ == '__main__':
    main()
