"""Voices Muscle Mayhem 2-3 "Six-Pack Attack" (played live in the level) and packs the lines for it.

  python abwall_gen.py [--redo] [--only aa_]    makes missing takes (abwall_out/), then the pack

The user's brief: the four abdominal wall muscles, a maze of layers, telling the layers apart on axial CT and MRI.
"""
import mtut_gen as M

J, R = M.J, M.R
M.OUT_DIR, M.PACK = 'abwall_out', 'abwall_voice'
M.LINES = [
    ('ab_1', J, "[hushed, delighted] Careful now! You're inside the wall!"),
    ('ab_2', R, "[puzzled] Inside what wall?"),
    ('ab_3', J, "[grand, cheerful] The abdominal wall! Layer upon layer of muscle, holding your whole middle together."),
    ('ab_4', J, "[clear, unhurried] On the outside, external oblique. Its fibres run down and in, like hands in your front pockets."),
    ('ab_5', J, "[clear, a little secretive] Go deeper, and there's internal oblique. Its fibres cross over, the other way."),
    ('ab_6', J, "[clear, unhurried] Deepest of all, transversus abdominis. Its fibres run straight across, like a belt."),
    ('ab_7', J, "[proud, patting his belly] And down the front, rectus abdominis. Straight up and down. That's your six-pack!"),
    ('ab_8', R, "[working it out, pleased] So, from the outside in: external, internal, transversus. And rectus at the front."),
    ('ab_9', J, "[excited, sending off] Spot on! Now, press down to slip into a deeper layer, and up to come back out. The way through is hiding in one of them!"),
    # reading the layers on a scan
    ('am_1', R, "[doubtful] On a scan, though, they just look like stripes."),
    ('am_2', J, "[clear, explaining] Three stripes, down each side! Start at the skin, and count inwards. One, external oblique. Two, internal oblique. Three, transversus abdominis."),
    ('am_3', R, "[realising] And the two flat straps at the front are rectus abdominis."),
    ('am_4', J, "[pleased] With the linea alba, the white line, right between them. You're reading it like a pro!"),
    # crossing the linea alba
    ('ab_m1', J, "[excited] That's the middle line, the linea alba! And from here on, it's all a mirror image."),
    ('ab_m2', R, "[working it out] So external oblique climbs now, and internal oblique takes me down."),
    # said when an image is answered
    ('aa_ra', J, "[pleased, clear] Rectus abdominis! One strap each side of the middle, right at the front."),
    ('aa_eo', J, "[pleased, clear] External oblique! The outermost stripe, nearest the skin."),
    ('aa_io', J, "[cheerful, clear] Internal oblique! The filling in the sandwich."),
    ('aa_ta', J, "[impressed, clear] Transversus abdominis! The deepest one, right up against the inside."),
    ('aa_ra2', J, "[cheerful] Rectus abdominis again, and on MRI this time!"),
    ('aa_eo2', J, "[pleased] External oblique! Still on the outside, whichever scanner you use."),
    ('aa_io2', J, "[delighted] Internal oblique! It's often the thickest of the three."),
    ('aa_ta2', J, "[impressed] Transversus abdominis! Thin, deep, and you found it anyway."),
    ('aa_la', J, "[warm, clear] The linea alba! The white line where both sides meet."),
    ('aa_all', J, "[overjoyed] All three layers, in order! Now that's a proper look through the wall."),
    # at the way out
    ('ae_1', J, "[proud] Through every layer, and out the other side! How do ya feel?"),
    ('ae_2', R, "[deadpan, amused] Honestly? I had a gut feeling I'd make it."),
    ('ae_3', J, "[groaning, then laughing] Ohh, don't! It hurts my abdominals when I laugh!"),
]

if __name__ == '__main__':
    M.main()
