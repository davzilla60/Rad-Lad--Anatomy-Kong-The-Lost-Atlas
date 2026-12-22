"""Voices the playable tutorial, Scenes 2-6 of the Jasper script (cinematic/jasper/script.txt).

  python tut_gen.py [--redo] [--only s3_]

Jasper is the Country Craftsman voice; the radiographer is
Amelia (f). Takes go to tut_out/<id>.mp3 (+ .json timing);
the radiographer's are tut_out/<id>_f.mp3. tut_pack.py builds the
game's audio from them. The [tags] steer eleven_v3 and are never shown.
"""
import os
import re
import sys

import gen

gen.OUT = os.path.join(gen.HERE, 'tut_out')
gen.VOICES['jasper'] = 'kAXSxs17BYwCxcleeuLV'
gen.SPEED['jasper'] = 1.0
gen.STABILITY['jasper'] = 0.5

# id, who, text with v3 direction
LINES = [
    # Scene 2: finding your feet
    ('s2_call', 'jasper', "[cheerful] First things first! Let's see if you can find your feet. Come over here, would you?"),
    ('s2_reach', 'jasper', "[pleased, chuckling] There we are! Much better than my first attempt this morning. "
                           "Took me three tries just to get out of bed!"),
    ('s2_away', 'jasper', "[amused, calling after] Ah, off exploring already? Sensible! Though I'm rather more over here."),
    # Scene 3: the fallen tree
    ('s3_tree', 'jasper', '[dryly] Ah, a fallen tree. Nature\'s way of saying, "Not today."'),
    ('s3_go', 'jasper', "[wistful, then encouraging] Now, if I were forty years younger, I'd leap right over that. "
                        "But you look suitably spring-loaded. Go on!"),
    ('s3_well', 'jasper', '[delighted] Wonderful! Excellent clearance. Your knees will thank you later.'),
    ('s3_why', 'hero', "[puzzled, a little annoyed] Hang on. Why didn't I just go around it?"),
    ('s3_because', 'jasper', "[innocently] Because then you wouldn't have learned to jump, would you?"),
    ('s3_right', 'hero', '[flat, unconvinced] ...Right.'),
    # Scene 4: the first missing page
    ('s4_oho', 'jasper', "[intrigued] Oho! What's that? Looks suspiciously like something you've misplaced."),
    ('s4_page', 'hero', '[excited] One of the Atlas pages!'),
    ('s4_go', 'jasper', '[playful] Go on, then. Best pick it up before it develops a mind of its own.'),
    ('s4_got', 'jasper', "[cheerful, then trailing off] Splendid! One down, and... well, let's not dwell on how many are left."),
    ('s4_how', 'hero', '[worried] How many are left?'),
    ('s4_retire', 'jasper', '[breezy] Enough to keep you occupied. Possibly until retirement.'),
    # Scene 5: a little anatomy goes a long way
    ('s5_door', 'jasper', '[knowingly] Now then. Anatomia has a rather unusual way of opening doors. '
                          'A bit of anatomical knowledge goes a long way around here.'),
    ('s5_quiz', 'hero', '[incredulous] A quiz? On a door?'),
    ('s5_lock', 'jasper', '[shrugs, dryly] Cheaper than hiring a locksmith, I suppose.'),
    ('s5_wrong', 'jasper', '[gently, kindly] Have another look. No need to rush.'),
    ('s5_right', 'jasper', "[proud, warm] Ha! Knew you were the right person for this. Remember, a good radiographer "
                           "doesn't just recognise a picture. They understand what they're looking at."),
    # Scene 6: watch your step
    ('s6_walk', 'hero', '[nervous, disbelieving] Is that skeleton... walking?'),
    ('s6_obs', 'jasper', '[mock-impressed] Excellent observation! I can see those years of training have served you well.'),
    ('s6_meant', 'hero', "[exasperated] That's not what I meant."),
    ('s6_avoid', 'jasper', "[matter-of-fact] Best avoid its path, then. I'd hate for us to start the adventure "
                           "with an unnecessary fracture."),
    ('s6_hit', 'jasper', "[wincing, then teasing] Oof! Let's try keeping the bones on the inside, shall we?"),
    ('s6_done', 'jasper', '[approving] Very good! Sometimes the wisest tactic is simply not being where the trouble is.'),
    # The vault mission (straight after Scene 1): fallen column, broken floor, chain, then the first skeleton.
    # It also reuses s2_*, s3_go..s3_right, s4_*, s5_wrong, s5_right and s6_obs.
    ('v_column', 'jasper', '[dryly] Ah, a fallen column. Ancient architecture\'s way of saying, "Not today."'),
    ('v_gap', 'jasper', "[cheerful, a little sheepish] Mind the holes in the floor! I'll take the long way round. "
                        "You'll still hear me, don't you worry."),
    ('v_chain', 'jasper', "[calling out, encouraging] See that chain? Up you go! Climb it, then jump across to the ledge."),
    ('v_rattle', 'hero', "[uneasy, hushed] What's that rattling?"),
    ('v_typical', 'jasper', "[calling out, matter-of-fact] Ah. That'll be a skeleton. Typical enemy in this region, I'm afraid."),
    ('v_xray', 'hero', '[incredulous] Is it... holding up an X-ray?'),
    ('v_how', 'jasper', "[encouraging] Walk right up to it and name the bone it's showing you. "
                        "Get it right, and it goes all to pieces!"),
    ('v_first', 'hero', '[startled] Jasper? How did you get here first?'),
    ('v_short', 'jasper', "[breezy, innocent] Shortcut! Come along, there's a view out here you won't want to miss."),
    # More skeletons: two more X-rays, then a CT slice and an MRI
    ('w_more', 'jasper', "[delighted] Oh, splendid! Though I'm afraid they do tend to travel in groups. Onwards!"),
    ('w_many', 'hero', "[wary] How big a group?"),
    ('w_lecture', 'jasper', "[breezily] Oh, no more than a small lecture theatre."),
    ('w_low', 'jasper', "[helpfully] Low ceiling ahead. Tuck in and roll underneath!"),
    ('w_two', 'jasper', "[amused] Here's another one, with a different film. Same rules as before!"),
    ('w_three', 'jasper', "[dryly] And a third. Persistent, aren't they? You know what to do."),
    ('w_flat', 'jasper', "[warm, then thoughtful] Very good! Identifying things on X-ray is all well and fine. "
                         "But not all imaging is two-dimensional, you know."),
    ('w_else', 'hero', "[curious] So what else have they got?"),
    ('w_slice', 'jasper', "[enthusiastic] CT, for one! X-rays taken from every angle, turned into slices. "
                          "Like a loaf of bread, only far less tasty."),
    ('w_swing', 'jasper', "[cautioning] Careful, those weights are still swinging. Wait for your moment, then go!"),
    ('w_ct', 'jasper', "[instructive] This one has a single slice of the chest. Imagine you're looking up from the "
                       "patient's feet, so their right side is on your left. Two bones to name this time!"),
    ('w_under', 'hero', "[impressed] That's like reading a map from underneath."),
    ('w_mri', 'jasper', "[intrigued] Ah, now this one's carrying an MRI. No X-rays at all. Just a very strong magnet and some radio waves."),
    ('w_metal', 'hero', "[dryly] Good job it isn't wearing any metal."),
    ('w_marrow', 'jasper', "[instructive] On this scan the marrow inside the bones looks bright, and their hard outer edges look black. "
                           "Two more bones, if you please!"),
]


def plain(text):
    return re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', text)).strip()


def takes():
    """(take id, voice key, text)"""
    out = []
    for lid, who, text in LINES:
        if who == 'jasper':
            out.append((lid, 'jasper', text))
        else:
            out += [(f'{lid}_{g}', g, text) for g in 'f']
    return out


def main():
    os.makedirs(gen.OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1] if '--only' in a else None
    for tid, vkey, text in takes():
        if only and not tid.startswith(only):
            continue
        if os.path.exists(os.path.join(gen.OUT, tid + '.mp3')) and '--redo' not in a:
            continue
        d = gen.voice(tid, vkey, text, 'eleven_v3')
        print(f'{tid}: {d:.2f}s', flush=True)


if __name__ == '__main__':
    main()
