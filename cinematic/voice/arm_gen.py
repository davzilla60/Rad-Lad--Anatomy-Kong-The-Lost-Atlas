"""Voices Muscle Mayhem 2-2 "Biceps Boulevard" (played live in the level) and packs the lines for it.
  python arm_gen.py [--redo] [--only bl_]     makes missing takes (arm_out/), then the pack: assets/audio/arm_voice.mp3 + .json
The user's brief: biceps, brachialis and triceps as opposing pairs that bend and straighten giant arms, then the forearms, with 3D MRI."""
import mtut_gen as M
J, R = M.J, M.R
M.OUT_DIR, M.PACK = 'arm_out', 'arm_voice'
M.LINES = [
    ('bl_1', J, "[jolly, calling out] Welcome to Biceps Boulevard! Mind your head, the arms are working."),
    ('bl_2', R, "[awed] Those arms are as big as bridges."),
    ('bl_3', J, "[delighted] That's just what they are! If you know which muscle to pull."),
    ('bl_4', J, "[clear, unhurried] At the front, biceps brachii. It has two heads at the top, and it bends the elbow."),
    ('bl_5', J, "[clear, a little secretive] Tucked underneath it, brachialis. A real strong bender of the elbow, and it never gets the credit!"),
    ('bl_6', J, "[clear, unhurried] And round the back, triceps brachii. Three heads, and it straightens the elbow."),
    ('bl_7', R, "[working it out] So the front bends it, and the back straightens it."),
    ('bl_8', J, "[pleased, explaining] You got it! Muscles can only pull. They never push. So they work in opposing pairs. When one pulls, the other lets go."),
    ('bl_9', J, "[warm, sending off] Pull a tendon, and move the arm to make your road. Off you go!"),
    # halfway: the forearm, and what a stack of slices is
    ('bf_1', J, "[cheerful, stopping her] Hold up! We're past the elbow now. This here is the forearm."),
    ('bf_2', R, "[surprised] There are so many muscles in here! How do you tell them apart?"),
    ('bf_3', J, "[delighted, explaining] With a scan you can travel through! An MRI isn't one picture. It's a whole stack of slices. Watch."),
    ('bf_4', R, "[fascinated] You can follow each muscle, from one slice to the next."),
    ('bf_5', J, "[clear, unhurried] Now, supinator wraps around the radius. It turns your palm up."),
    ('bf_6', J, "[clear, unhurried] Pronator teres and pronator quadratus do the opposite. They turn your palm down."),
    ('bf_7', R, "[pleased] Supinate. As if you're holding a bowl of soup."),
    ('bf_8', J, "[laughing] Ha! That's the one! And at the wrist, the flexors bend it down, and the extensors lift it up. Go on, roll 'em over!"),
    # said when an image is answered
    ('bn_bic', J, "[pleased, clear] Biceps brachii! Right at the front, in front of brachialis."),
    ('bn_brach', J, "[delighted, clear] Brachialis! Tucked up against the front of the humerus."),
    ('bn_tri', J, "[pleased, clear] Triceps brachii! It has the whole back of the arm to itself."),
    ('bn_bic2', J, "[impressed] Biceps again! See that big belly, along the front of the arm?"),
    ('bn_tri2', J, "[cheerful] Triceps, side on! Heading down to the point of the elbow."),
    ('bn_brr', J, "[pleased, clear] Brachioradialis! It bends the elbow, best of all with your thumb up."),
    ('bn_sup', J, "[delighted, clear] Supinator! Wrapped right around the radius. Palm up!"),
    ('bn_pt', J, "[pleased, clear] Pronator teres! Across the front of the forearm. Palm down!"),
    ('bn_fdp', J, "[impressed, clear] Flexor digitorum profundus! Deep in the forearm, and it bends your fingertips."),
    ('bn_anc', J, "[playful, clear] Anconeus! The little helper that lends triceps a hand."),
    ('bn_pq', J, "[delighted, clear] Pronator quadratus! The square one, just above the wrist."),
    # a muscle that has already done its work
    ('bx_1', J, "[playful, kind] That one's pulled as far as it goes. Try the muscle on the other side!"),
    # at the way out
    ('be_1', J, "[proud] Flexed, extended, supinated and pronated! I'd call that a full workout."),
    ('be_2', R, "[deadpan] Good thing I came well armed."),
    ('be_3', J, "[groaning, then laughing] Ohh, now that is just humerus!"),
]
if __name__ == '__main__':
    M.main()
