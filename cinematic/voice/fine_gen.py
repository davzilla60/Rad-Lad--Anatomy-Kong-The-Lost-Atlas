"""Voices "The Fine Print", the secret scene after Katrina's defeat (inside the giant's cranium), from
Downloads/The_Lost_Atlas_Secret_Cutscene_The_Fine_Print.docx.

  python fine_gen.py [--redo] [--only fp_04,fp_10]

Katrina is Leslie, Jasper is Country Craftsman, both eleven_v3 at stability 0 with direction on every line.
Takes: fine_out/<id>.mp3 + .json (mouth timing). What the scene leaves unexplained stays unexplained here too.
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import gen

gen.OUT = os.path.join(gen.HERE, 'fine_out')
gen.VOICES.update(kat='sIiRahyxBt2egNH9gWXf', jasper='kAXSxs17BYwCxcleeuLV')
for k in ('kat', 'jasper'):
    gen.STABILITY[k], gen.SPEED[k] = 0.0, 1.0

K, JS = 'kat', 'jasper'
# (who, text with v3 direction, mood for the face, part of the script)
SCENE = [
    (K, "[exhausted, hollow, under her breath] Unbelievable.", 'sad', 1),                                                              # 0
    (K, "[weary, bitter] This whole island. [sighs] Every obstacle I could throw at 'em.", 'sad', 1),
    (K, "[quiet, ashamed] Even that...", 'sad', 1),
    (K, "[defeated, soft] And I still couldn't stop 'em.", 'sad', 1),
    (K, "[lost, tired sigh] So what in the world am I supposed to do now?", 'sad', 1),
    (JS, "[bright, cheerful, calling out] Well, for starters, you could try looking a little happier!", 'amused', 1),                  # 5
    (K, "[startled, jumping] What the—?!", 'shocked', 1),
    (JS, "[jolly, mock horror] Good heavens, young lady! You look like someone just cancelled Christmas!", 'amused', 2),
    (K, "[sharp, alarmed, suspicious] Who the hell are you?", 'annoyed', 2),
    (JS, "[delighted, warm] Jasper! Pleasure to make your acquaintance!", 'amused', 2),
    (K, "[wary, demanding] How'd you get in here?", 'annoyed', 2),                                                                     # 10
    (JS, "[breezy, evasive] Oh, I've been around.", 'wry', 2),
    (JS, "[admiring, chatty] Lovely place, by the way. Very spacious. [chuckles] Though I reckon the previous owner had a rather large "
         "head.", 'amused', 2),
    (K, "[tired, irritated] Look, old man. I'm really not in the mood.", 'annoyed', 2),
    (JS, "[knowing, gentle] Ah, yes. Your little disagreement with the radiographer.", 'wry', 2),
    (K, "[surprised, guarded] You know about that?", 'shocked', 2),                                                                    # 15
    (JS, "[light, mischievous] Oh, I hear things! [puzzled, friendly] But what I don't understand is why you're so miserable.", 'amused', 2),
    (K, "[snapping, frustrated] Because I lost!", 'angry', 2),
    (JS, "[mild, reasonable] Well, yes. I gathered that much. [innocently curious] But isn't that a good thing?", 'wry', 2),
    (K, "[baffled, flat] ...A good thing?", 'doubt', 2),
    (JS, "[delighted, as if it were obvious] Why, of course! You're free!", 'amused', 2),                                              # 20
    (K, "[confused, sceptical] Free? What are you talkin' about?", 'doubt', 3),
    (JS, "[cheerful, showman] Your contract, my dear! [amused] With that rather peculiar doctor of yours.", 'amused', 3),
    (K, "[astonished, outraged] How in the world did you get that?!", 'shocked', 3),
    (JS, "[ignoring her, humming to himself, busy] Now then, let's have a little look, shall we? [pleased] Ah! Here we are!", 'amused', 3),
    (K, "[indignant] Hey! I'm talkin' to you!", 'angry', 3),                                                                           # 25
    (JS, "[sweetly, unbothered] Read that bit for me, would ya?", 'wry', 3),
    (K, "[grudging, unimpressed] Yeah. So?", 'annoyed', 3),
    (JS, "[patient, leading her on] So, my dear, what did you do? To protect those pages?", 'wry', 3),
    (K, "[heated, defensive] Everything! I set up every defence I could. I fought that radiographer myself!", 'angry', 3),
    (K, "[voice dropping, ashamed] I even used the Heart. [pained] Something I swore I'd never do.", 'sad', 3),                        # 30
    (JS, "[warm, triumphant] Exactly! You took every action you reasonably could.", 'amused', 3),
    (K, "[uncertain, faltering] But the pages...", 'sad', 3),
    (JS, "[brisk, cheerful] Are gone! [kindly] And after all your efforts, too.", 'amused', 3),
    (JS, "[gentle, clear, sincere] Your contract required you to make every necessary effort. [softly] It didn't require you to "
         "win.", 'neutral', 3),
    (JS, "[kind, quiet, heartfelt] You fulfilled your end of the bargain, Katrina. [warm] You're free.", 'neutral', 3),                # 35
    (K, "[barely a whisper, fragile, disbelieving] ...I'm free?", 'doubt', 3),
    (JS, "[cheerful again] That's right! No more guarding those dusty old pages.", 'amused', 4),
    (K, "[a small, lost laugh] Huh. [uncertain] So... what now?", 'wry', 4),
    (JS, "[encouraging] Well, that's entirely up to you! [casual, airy] Though I do believe our radiographer has already moved on.", 'amused', 4),
    (K, "[curious] Moved on? Where?", 'neutral', 4),                                                                                   # 40
    (JS, "[playful] Oh, somewhere rather lively. [relishing it] Muscle Mayhem, I believe!", 'amused', 4),
    (K, "[incredulous, amused] Muscle Mayhem?", 'doubt', 4),
    (JS, "[enthusiastic] That's the one! Lots of muscles, tendons, moving platforms...", 'amused', 4),
    (JS, "[groaning, comic, rueful] Not an ideal place for someone with my knees!", 'wry', 4),
    (K, "[softening, almost smiling] So they're still collecting pages?", 'wry', 4),                                                   # 45
    (JS, "[fond, proud] Indeed they are. Rather determined little radiographer, wouldn't you say?", 'amused', 4),
    (JS, "[softer, more serious, thoughtful] There's something else, though. [carefully] That Dr Dissection fellow... curious chap, "
         "isn't he?", 'neutral', 5),
    (K, "[dry, wry] That's putting it mildly.", 'wry', 5),
    (JS, "[quiet, measured, meaningful] Sometimes people aren't entirely forthcoming about what they're after.", 'neutral', 5),
    (K, "[wary, lowering her voice] What are you getting at?", 'serious', 5),                                                          # 50
    (JS, "[musing, deliberate] Collecting pages from an old anatomy book seems like an awful lot of trouble to go through. [pointed, "
         "gentle] Especially for someone who already knows so much about anatomy.", 'neutral', 5),
    (K, "[slowly, suspicion dawning] You think he's after something else?", 'serious', 5),
    (JS, "[light, innocent] Oh, I wouldn't want to make accusations! [quiet, significant] But if I were you, I'd take a good look "
         "around.", 'wry', 5),
    (K, "[puzzled] At what?", 'doubt', 5),
    (JS, "[soft, wise, intimate] Your surroundings, my dear. Sometimes the most interesting things are the ones nobody wants you to "
         "notice.", 'neutral', 5),                                                                                                     # 55
    (K, "[puzzled, distracted, looking away] What exactly am I looking for?", 'doubt', 6),
    (K, "[uncertain, calling] ...Jasper? [alarmed, louder] Jasper?!", 'shocked', 6),
    (K, "[bewildered, muttering to herself] How does an old man with a walking stick disappear without making a sound?", 'doubt', 6),
    (K, "[realising, unsettled] Actually... how'd he get in here in the first place? [shakes it off, wry] Strangest old man I've ever "
        "met.", 'wry', 6),
    (K, "[grumbling, mocking him] Look around, he says. [exasperated] At what? Rocks? Bones? [flat] More rocks?", 'annoyed', 7),       # 60
    (K, "[breath catching, hushed] ...Hang on. [leaning in, whispering] What in the world...", 'shocked', 7),
    (K, "[cold, low, recognising it] Dissection.", 'serious', 7),
    (K, "[quiet, stunned realisation] You knew.", 'shocked', 7),
    (K, "[low, troubled, thinking aloud] Why would he be watchin' me? [darker] And what exactly was he hoping to see?", 'serious', 7),
    (K, "[anger rising, through her teeth] ...That sneaky son of a—", 'angry', 7),                                                     # 65
    (K, "[a short disbelieving laugh] Hah. [cool, steely, resolved] Alright, Doctor. Let's see what you're really up to.", 'wry', 7),
]


def takes():
    return [(f'fp_{n:02d}', w, text) for n, (w, text, mood, part) in enumerate(SCENE)]


def main():
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1].split(',') if '--only' in a else None
    todo = [x for x in takes() if (not only or x[0] in only) and ('--redo' in a or not os.path.exists(os.path.join(gen.OUT, x[0] + '.mp3')))]
    with ThreadPoolExecutor(4) as ex:
        for x, d in zip(todo, ex.map(lambda x: gen.voice(*x, 'eleven_v3'), todo)):
            print(f'{x[0]}: {d:.2f}s', flush=True)


if __name__ == '__main__':
    main()
