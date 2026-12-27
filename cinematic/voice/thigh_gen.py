"""Voices Muscle Mayhem 2-4 "Quadriceps Quarry" (played live in the level) and packs the lines for it.
  python thigh_gen.py [--redo] [--only ql_]     makes missing takes (thigh_out/), then the pack: assets/audio/thigh_voice.mp3 + .json
The user's brief: the four quadriceps as parallel pathways that drive a giant knee, axial thigh MRI, then the level flips upside down for the hamstrings."""
import mtut_gen as M
J, R = M.J, M.R
M.OUT_DIR, M.PACK = 'thigh_out', 'thigh_voice'
M.LINES = [
    ('ql_1', J, "[jolly, calling out over the noise] Welcome to Quadriceps Quarry! Hard hats on, we're digging for muscle."),
    ('ql_2', R, "[impressed] Quadriceps. So, four heads?"),
    ('ql_3', J, "[delighted] Four heads, one tendon! They all pull on the kneecap, and together they straighten the knee."),
    ('ql_4', J, "[clear, unhurried] Rectus femoris runs right down the front. It starts up on the hip bone, so it crosses the hip as well as the knee."),
    ('ql_5', J, "[clear, unhurried] On the outside, vastus lateralis. On the inside, vastus medialis, with that teardrop just above the knee."),
    ('ql_6', J, "[clear, a little secretive] And the fourth one's hiding. Vastus intermedius, underneath rectus femoris, right up against the bone."),
    ('ql_7', R, "[working it out] One in front, one each side, and one underneath."),
    ('ql_11', J, "[clear, unhurried] The other three start on the femur. But they all end in the same place: over the kneecap, and onto that bump on your shin. The tibial tuberosity!"),
    ('ql_9', J, "[delighted, sharing a secret] And here's a trick for the names. Real Moms Love Ice-Cream! Rectus, medialis, lateralis, intermedius."),
    ('ql_10', R, "[amused] Well, now I'll never forget them. And now I want ice cream."),
    ('ql_8', J, "[warm, sending off] That's your map! Pull the right ones, and that big old leg makes you a bridge. Off you go!"),
    # at the four galleries
    ('qg_1', J, "[excited] Now for the big one! Four galleries, one for each muscle. And there's an order to it. Remember the trick?"),
    ('qg_2', J, "[clear, unhurried] Real Moms Love Ice-Cream! Rectus femoris first, then medialis, then lateralis, then intermedius."),
    ('qg_3', R, "[determined] And each one lifts the leg a little more."),
    ('qg_4', J, "[honest, cheerful] In real life they all pull together. But where's the puzzle in that?"),
    # halfway: over it goes
    ('hl_1', J, "[bracing himself] That's the front of the thigh done! To see the back of it, we'd better turn it over. Hold on to your hat!"),
    ('hl_2', R, "[alarmed, then laughing] Whoa! Jasper! We're upside down!"),
    ('hl_3', J, "[delighted] Are we? Or is everybody else? Look, the hamstrings!"),
    ('hl_4', J, "[clear, unhurried] On the outer side, biceps femoris. It has a long head and a short head."),
    ('hl_5', J, "[clear, unhurried] On the inner side, two of them. Semitendinosus, the slim one, lies on top of semimembranosus, the broad one."),
    ('hl_10', J, "[clear, unhurried] They start on the bone you sit on, the ischial tuberosity. All but that short head, which starts on the femur. Biceps ends on the fibula, and the other two on the tibia."),
    ('hl_8', J, "[playful] And the trick for these? Big Silly Sausages! Biceps femoris, semimembranosus, semitendinosus."),
    ('hl_9', R, "[laughing] First ice cream, now sausages. Is it nearly lunchtime?"),
    ('hl_6', R, "[pleased] So if the quadriceps straighten the knee, the hamstrings must bend it."),
    ('hl_7', J, "[laughing, proud] You're ahead of me! Pull a hamstring, gently now, and up comes the heel!"),
    # said when an image is answered
    ('qn_rf', J, "[pleased, clear] Rectus femoris! Right at the front, sitting on top of the others."),
    ('qn_vl', J, "[pleased, clear] Vastus lateralis! The big one, sweeping round the outside."),
    ('qn_vm', J, "[delighted, clear] Vastus medialis! That's your teardrop, bulging just above the knee."),
    ('qn_vi', J, "[impressed, clear] Vastus intermedius! Wrapped around the front of the femur."),
    ('qn_all', J, "[thrilled] All four, on one slice! Now that is what I call a full quad."),
    ('qn_bf', J, "[pleased, clear] Biceps femoris! The hamstring on the outer side."),
    ('qn_st', J, "[delighted, clear] Semitendinosus! The round one, closest to the skin."),
    ('qn_sm', J, "[pleased, clear] Semimembranosus! Broad, and tucked in deeper."),
    ('qn_bs', J, "[impressed, clear] The short head of biceps femoris! It starts on the femur, so it only works the knee."),
    ('qn_ham', J, "[thrilled] Three hamstrings in a row! You're on a roll. An upside-down one!"),
    # out of order, and as far as it goes
    ('qx_1', J, "[playful, kind] Not that one yet! Remember: Real Moms Love Ice-Cream."),
    ('qx_2', J, "[playful, kind] That's as far as it goes! Quadriceps straighten the knee, hamstrings bend it."),
    # turning back over, and the way out
    ('qr_1', R, "[relieved, dizzy] Oh, thank goodness. The right way up."),
    ('qe_1', J, "[proud] The front and the back of the thigh, both ways up! How are the legs?"),
    ('qe_2', R, "[deadpan] Quaking. But I'm not one to be hamstrung."),
    ('qe_3', J, "[groaning, then laughing] Ohh, that one brought me to my knees!"),
]
if __name__ == '__main__':
    M.main()
