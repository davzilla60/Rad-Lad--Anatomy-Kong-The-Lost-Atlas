"""Voices the World 2 tutorial (played live in the game after "What's in a Name?") and packs the lines for it.

  python mtut_gen.py [--redo] [--only m3_]    makes missing takes (mtut_out/), then the pack

Lines for stations 1-4, the Naming Machine and the ending are from the design document (sections 4-6); the rest follow
its pattern: a clue about the name, the radiographer works it out, Jasper cheers, then a word about the real scan.
Jasper is the Country Craftsman, the radiographer is Amelia. Writes assets/audio/muscle_voice.mp3 + .json.
"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import gen

HERE = os.path.dirname(os.path.abspath(__file__))
gen.OUT = os.path.join(HERE, 'mtut_out')
gen.VOICES.update(jasper='kAXSxs17BYwCxcleeuLV')
gen.SPEED.update(jasper=1.0)
gen.STABILITY.update(f=0.0, jasper=0.0)
J, R = 'jasper', 'hero'
LINES = [
    ('mi_1', J, "[jolly, inviting] Here we are! Now, forget the chalkboard. Around here, ya learn by doing."),
    ('mi_2', R, "[puzzled, amused] Doing what, exactly?"),
    ('mi_3', J, "[cheerful, explaining] See those frames? Each one shows ya a muscle. Get its name right, and the muscle pulls. And when it pulls, the path opens!"),
    ('mi_4', J, "[warm, reassuring] Get it wrong and nothing bites. We just look again."),
    # 1 gluteus maximus
    ('m1_a', J, "[cheerful, folksy] First up, gluteus maximus! The gluteal region is your backside, and maximus means the greatest of the group."),
    ('m1_b', R, "[working it out] So I want the biggest gluteal muscle?"),
    ('m1_r', J, "[delighted] That's the one! Anatomy names aren't always a mystery after all."),
    ('m1_s', J, "[interested, friendly] And here it is on a real C T scan. We're looking up from the feet, so the backside's at the bottom. Fitting, really!"),
    # 2 vastus lateralis
    ('m2_a', J, "[warm, explaining] Vastus means large or extensive. Lateralis means toward the side."),
    ('m2_b', R, "[thoughtful] So the vastus lateralis is on the outer side of the thigh?"),
    ('m2_r', J, "[pleased, playful] Exactly. Now let's see if the bridge agrees!"),
    ('m2_s', J, "[enthusiastic] This one's an M R I, a slice across the thigh. Fat's bright, muscle's dark, and there's your vastus lateralis, on the outer side."),
    ('m2_go', J, "[brisk, cheerful] You've got the hang of this! I'll nip on ahead. But I'll be right here in your ear."),
    ('m2_gone', R, "[startled, then dry] How does he keep doing that?"),
    # 3 biceps brachii
    ('m3_a', J, "[playful, clear] Biceps: two heads. Brachii: of the arm."),
    ('m3_b', R, "[working it out, amused] A two-headed muscle of the arm."),
    ('m3_r', J, "[laughing, proud] There ya go! Learning AND moving. Two birds, one tendon!"),
    ('m3_s', J, "[friendly, explaining] C T again. The bright ring's the humerus, and the biceps sits in front of it."),
    # 4 rectus femoris
    ('m4_a', J, "[cheerful] Next one! Rectus femoris. Rectus means straight, and femoris refers to the thigh."),
    ('m4_b', R, "[confident, checking] So I'm looking for the straight muscle of the thigh?"),
    ('m4_r', J, "[impressed, delighted] Would ya look at that! You're sounding like an anatomist already!"),
    ('m4_s', J, "[interested] Back to that M R I. Rectus femoris runs right down the front, so on this slice, it's the one at the top."),
    # 5 deltoid
    ('m5_a', J, "[intrigued, storytelling] Some muscles are named for their shape. Delta's a Greek letter, and it's drawn as a triangle."),
    ('m5_b', R, "[curious] So... a triangular muscle, over the shoulder?"),
    ('m5_r', J, "[delighted] The deltoid! It lifts your arm out to the side. Watch this!"),
    ('m5_s', J, "[confiding, honest] Now, X-rays are grand for bones, but muscles? Just a soft grey shadow. That curve round the shoulder's your deltoid."),
    # 6 triceps brachii
    ('m6_a', J, "[teasing, playful] If biceps has two heads, what d'ya reckon this fella has, round the back of the arm?"),
    ('m6_b', R, "[amused, quick] Three heads. Tri, like a tricycle!"),
    ('m6_r', J, "[laughing] Ha! Triceps brachii. It straightens the elbow, so mind out, it's about to unfold!"),
    ('m6_s', J, "[explaining, friendly] Same arm, same C T slice. Biceps in front, triceps behind."),
    # 7 sternocleidomastoid
    ('m7_a', J, "[relishing it, slowly, clearly] Here's my favourite. Sterno, cleido, mastoid. That's your breastbone, your collarbone, and the bump behind your ear."),
    ('m7_b', R, "[realising] Hang on. The name's just a list of where it attaches?"),
    ('m7_r', J, "[proud, excited] Sternocleidomastoid! Not a muddle at all. It's a map!"),
    ('m7_s', J, "[interested] A C T slice through the neck. There's one on each side, and they help ya turn your head."),
    # 8 adductor magnus
    ('m8_a', J, "[helpful, clear] Some names tell ya the job. Adductors pull the leg in, toward the middle. And magnus means great."),
    ('m8_b', R, "[working it out] So it's the biggest one of the adductors."),
    ('m8_r', J, "[enthusiastic] Adductor magnus! Now watch it pull those two halves together."),
    ('m8_s', J, "[friendly] On the M R I, it's that great big one on the inner side. Magnus by name!"),
    # 9 gastrocnemius
    ('m9_a', J, "[amused, storytelling] This one's Greek. Gaster means belly, and kneme means leg."),
    ('m9_b', R, "[laughing] The belly of the leg? Oh! It's the calf!"),
    ('m9_r', J, "[laughing, pleased] Gastrocnemius! It'll have ya up on your toes. Hop on that pad and see!"),
    ('m9_s', J, "[explaining, interested] Look at this ankle X-ray. That soft grey cord at the back is the Achilles tendon. That's how the calf pulls on the heel."),
    # 10 the Muscle Naming Machine
    ('mm_a', J, "[grand, showman] And here's the big one. The Muscle Naming Machine! Three names, one way across."),
    ('mm_b', J, "[clear, encouraging] Which is the large muscle on the medial side of the thigh?"),
    ('mm_h', J, "[gentle, encouraging] Vastus tells you about size. Which word tells you about being closer to the midline?"),
    ('mm_r', J, "[thrilled, proud] That's it! Vastus means large, medialis means toward the midline. Put the clues together and the name starts working for ya!"),
    ('mm_s', J, "[pleased] One last M R I, looking from the front. Vastus medialis, on the inner side, just above the knee."),
    # wrong answers: kind, and back to it
    ('w_1', J, "[kind, encouraging] Not quite! Have another look."),
    ('w_2', J, "[cheerful, gentle] Ooh, close! Go back to the clue in the name."),
    ('w_3', J, "[warm, easygoing] No harm done! That's how ya learn 'em."),
    ('w_fall', J, "[wincing, kind] Oof! Up ya get. No harm done."),
    # the overlook
    ('me_1', J, "[warm, proud] Well done, my friend!"),
    ('me_2', R, "[smiling, relieved] That actually made a lot more sense than the board."),
    ('me_3', J, "[laughing] Ha! That's the trick. Knowing where the words come from helps ya work out what you're looking at!"),
    ('me_4', J, "[thoughtful, intrigued] Mind you, there's more to muscles than just their names."),
    ('me_5', J, "[awed, then excited] And judging by this place, you're about to find out!"),
    ('me_6', R, "[surprised] You're not coming?"),
    ('me_7', J, "[mock horror, comic] Good heavens, no! All this talk about muscles has made mine ache. [warm] But if you need me, you know where to find me."),
    ('me_8', J, "[jolly, sending off] Now off you go! And don't forget—"),
    ('me_9', R, "[interrupting, deadpan] Don't pull a muscle?"),
    ('me_10', J, "[mock disappointed, then playful] Aw, you've heard that one already? I was going to say, mind your tendons!"),
]
KEY = {J: J, R: 'f'}
OUT_DIR, PACK = 'mtut_out', 'muscle_voice'                          # dent_gen.py sets its own


def main():
    import tut_pack as TP, tut_gen as TG
    from jasper_mix import stretch, TEMPO
    from mix import decode, level, SR
    gen.OUT = os.path.join(HERE, OUT_DIR)                          # jasper_mix points it elsewhere
    gen.VOICES.update(jasper='kAXSxs17BYwCxcleeuLV')
    gen.STABILITY.update(f=0.0, jasper=0.0)
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1] if '--only' in a else ''
    todo = [q for q in LINES if ('--redo' in a and q[0].startswith(only)) or not os.path.exists(os.path.join(gen.OUT, q[0] + '.mp3'))]
    with ThreadPoolExecutor(3) as ex:
        for lid, d in zip([q[0] for q in todo], ex.map(lambda q: gen.voice(q[0], KEY[q[1]], q[2], 'eleven_v3'), todo)):
            print(lid, round(d, 2), flush=True)
    index, parts, t = {}, [], 0.0
    for lid, who, text in LINES:
        x = np.clip(TP.tidy(stretch(level(decode(os.path.join(gen.OUT, lid + '.mp3'))), TEMPO.get(who, 1.0))) * .9, -1, 1)
        plain = TG.plain(text).replace('C T', 'CT').replace('M R I', 'MRI')
        index[lid] = {'who': who, 'text': plain, 'f': [round(t, 3), round(len(x) / SR, 3)], 'say': round(len(x) / SR, 3), 'env_f': TP.envelope(x)}
        parts += [x, np.zeros(int(SR * .25), np.float32)]
        t += len(x) / SR + .25
    path = os.path.join(TP.OUT, PACK + '.mp3')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-ar', '44100', '-c:a', 'libmp3lame', '-b:a', '80k', path], stdin=subprocess.PIPE)
    p.communicate(np.concatenate(parts).astype(np.float32).tobytes())
    json.dump(index, open(os.path.join(TP.OUT, PACK + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'{len(index)} lines, {t:.0f} s, {os.path.getsize(path) // 1024} KB; longest', sorted(((v["say"], k) for k, v in index.items()), reverse=True)[:5])


if __name__ == '__main__':
    main()
