"""Voices "An Unwelcome Visitor" (Fossil Falls, after level 3): Katrina Stone and Dr Dissection
on the cliff, from Downloads/Anatomy_Kong_Fossil_Fails_An_Unwelcome_Visitor.docx (the script
spells it "Fossil Fails"; the game says Falls).

  python visitor_gen.py [--redo] [--only uv_07]

Katrina is Leslie (Sassy Cowgirl, a warm drawl); the Doctor is Medraut, as in the opening.
Both on eleven_v3 at stability 0 ("creative"), the widest emotional range: every line carries
its own direction. Non-verbal tags ([sighs], [groans]...) are left out on purpose: v3 voices
them as grunts. Takes go to visitor_out/<id>.mp3 + .json (per-character timing for the mouths).

Spoiler guardrails (from the outline): the Heart is never named, the pouch never opened,
no Marrow Master, no Project Prime.
"""
import os
import sys

import gen

gen.OUT = os.path.join(gen.HERE, 'visitor_out')
gen.VOICES['kat'] = 'sIiRahyxBt2egNH9gWXf'          # Leslie - Sassy Cowgirl
gen.STABILITY['kat'] = 0.0
gen.SPEED['kat'] = 1.0
gen.STABILITY['doc'] = 0.0

# (who, text with v3 direction, mood for the face, shot)
SCRIPT = [
    # Shot 2: the watcher
    ('kat', "[quietly impressed, a low drawl] Well, I'll be damned. Three sections already.", 'wry', 2),
    ('kat', "[amused, half to herself, a little grudging] Persistent little thing, ain't ya?", 'wry', 2),
    # Shot 3: an uninvited guest
    ('kat', "[exasperated, through her teeth, not turning round] Oh, you've gotta be kiddin' me.", 'annoyed', 3),
    ('doc', "[theatrical, delighted, arms wide] Ahhh, Katrina, my dear! What a positively magnificent view!", 'amused', 3),
    ('kat', "[flat, cold] Dissection.", 'annoyed', 3),
    ('doc', "[warmly, mock-gallant] Always a pleasure.", 'amused', 3),
    ('kat', "[dry, unimpressed] Can't say the same.", 'annoyed', 3),
    # Shot 4: why bring trouble here?
    ('doc', "[leisurely, peering down at the trail, pleased] I see our little radiographer is making rather impressive progress.", 'calculating', 4),
    ('kat', "[clipped] Yeah. I've noticed. [pointed, turning to him] Which brings me to somethin' I've been meaning to ask you.", 'annoyed', 4),
    ('doc', "[feigning innocent delight] Oh? How intriguing!", 'amused', 4),
    ('kat', "[angry, accusing] Why'd you scatter those blasted pages all over my island?", 'angry', 4),
    ('doc', "[airily evasive, waving it away] Ah, yes, well, the distribution of anatomical knowledge is a rather complicated-", 'amused', 4),
    ('kat', "[cutting in, heated] Don't give me that. You've got that radiographer tearing through my island, "
            "disturbing things that oughta be left alone, [scornful] and for what? Pages out of an old book?", 'angry', 4),
    ('doc', "[soothing, condescending] Now, now. Surely you can appreciate the importance of a little academic curiosity?", 'calculating', 4),
    ('kat', "[incredulous, scoffing] Academic curiosity. That's what you're calling it?", 'annoyed', 4),
    ('doc', "[smug, savouring it] I thought it had a certain elegance.", 'amused', 4),
    # Shot 5: Dissection's interest
    ('doc', "[genuinely delighted, almost to himself] Still, I must say... our young friend has exceeded my expectations.", 'amused', 5),
    ('kat', "[irritated, protective] Well, they're becoming a real nuisance. [firm, possessive] This ain't a competition, Doctor. This is my island.", 'angry', 5),
    ('doc', "[teasing, sly] Worried, are we?", 'calculating', 5),
    ('kat', "[serious, measured] I'm concerned about what gets disturbed along the way.", 'serious', 5),
    ('doc', "[deceptively casual, slow and silky] Well, if you're worried, you could always try-", 'calculating', 5),
    ('kat', "[instant, hard, absolute] No.", 'angry', 5),
    ('doc', "[amused, one eyebrow raised] My dear Katrina, I haven't even finished-", 'amused', 5),
    ('kat', "[low, steely] You don't have to. I know exactly what you're suggesting. [firm] And I already told you: I'm not doing that.", 'serious', 5),
    ('doc', "[admiring, mocking, then wistful] Such conviction! It does seem a shame to possess something so extraordinary and never put it to use.", 'calculating', 5),
    ('kat', "[quietly, with weight] You don't understand what it does to this place.", 'serious', 5),
    ('kat', "[softly, gazing out across the bones, reverent] Those bones have been resting here longer than anyone can remember. "
            "[resolute] And they're gonna stay that way.", 'sad', 5),
    ('doc', "[mock-solemn, lightly mocking] Of course. We wouldn't want to disturb the peace, now would we?", 'amused', 5),
    ('kat', "[warning, low] I'm serious, Doctor.", 'serious', 5),
    ('doc', "[breezy, hands raised in surrender] And so am I! But very well. I shan't mention it again.", 'amused', 5),
    # Shot 6: a promise and a warning
    ('kat', "[squaring up, firm] I agreed to keep those pages safe. That's it. [determined] I'll deal with the radiographer myself.", 'serious', 6),
    ('doc', "[theatrical, purring] Oh, I have every confidence in you, my dear. Every confidence.", 'amused', 6),
    ('doc', "[turning back, casually] Oh, and Katrina? [quieter, a hint of calculation] Do try not to underestimate our little visitor.", 'calculating', 6),
    ('kat', "[suspicious, sharp] Why?", 'annoyed', 6),
    ('doc', "[slow, a sliver of genuine calculation] I have a feeling they're going to be quite... useful.", 'calculating', 6),
    ('kat', "[alarmed, stepping forward] Useful? What do you mean by-", 'shocked', 6),
    ('doc', "[bright, theatrical farewell] Until next time!", 'amused', 6),
    # Shot 7: Katrina alone
    ('kat', "[muttering, suspicious, to the empty air] What in the hell are you up to, Doctor?", 'serious', 7),
    ('kat', "[quietly, troubled, half a whisper] Not happening. [resolute but uneasy] Not unless I've got absolutely no other choice.", 'sad', 7),
]


def takes():
    return [(f'uv_{n:02d}', who, text) for n, (who, text, mood, shot) in enumerate(SCRIPT)]


def main():
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1].split(',') if '--only' in a else None
    for tid, vkey, text in takes():
        if only and not any(tid.startswith(o) for o in only):
            continue
        if os.path.exists(os.path.join(gen.OUT, tid + '.mp3')) and '--redo' not in a:
            continue
        d = gen.voice(tid, vkey, text, 'eleven_v3')
        print(f'{tid}: {d:.2f}s', flush=True)


if __name__ == '__main__':
    main()
