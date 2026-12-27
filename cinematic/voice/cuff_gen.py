"""Voices Muscle Mayhem 2-1 "Rotator Cuff Chaos" (played live in the level) and packs the lines for it.

  python cuff_gen.py [--redo] [--only ct_]    makes missing takes (cuff_out/), then the pack

The user's brief: SITS on the shoulder (supraspinatus, infraspinatus, teres minor, subscapularis), and why teres minor is
in the rotator cuff but teres major isn't. Writes assets/audio/cuff_voice.mp3 + .json, packed the way mtut_gen.py does it.
"""
import mtut_gen as M

J, R = M.J, M.R
M.OUT_DIR, M.PACK = 'cuff_out', 'cuff_voice'
M.LINES = [
    ('cl_1', J, "[jolly, calling out] Well, look at the size of that! Welcome to the shoulder, my friend!"),
    ('cl_2', R, "[awed, curious] It's enormous. What's holding it all together?"),
    ('cl_3', J, "[cheerful, explaining] The rotator cuff! See, your shoulder's a big ball on a small, shallow socket. Plenty of movement, not much grip."),
    ('cl_4', J, "[warm, explaining] So four muscles wrap their tendons round the ball, like the cuff on a sleeve, and hold it snug."),
    ('cl_5', R, "[curious] Four of them. Is there a trick to remembering which ones?"),
    ('cl_6', J, "[delighted] Ha! Is there ever! The cuff sits on the shoulder. [clear, slow] S. I. T. S. Sits!"),
    ('cl_7', J, "[clear, unhurried] S, supraspinatus. It runs over the top, and helps lift your arm out to the side."),
    ('cl_8', J, "[clear, unhurried] I, infraspinatus. Across the back, and it turns the arm outward."),
    ('cl_9', J, "[clear, unhurried] T, teres minor. Just below that one, and it turns the arm outward too."),
    ('cl_10', J, "[clear, a little secretive] And S, subscapularis. Tucked away at the front of the shoulder blade. That one turns the arm inward."),
    ('cl_11', R, "[working it out, pleased] Supraspinatus, infraspinatus, teres minor, subscapularis. Sits!"),
    ('cl_12', J, "[proud, sending off] Perfect! Now, pull a tendon, and that muscle will turn the joint for ya. Off you go!"),
    # why teres minor, and not teres major
    ('ct_1', R, "[puzzled] Hang on. There's a teres minor and a teres major. Why is only the minor one in the cuff?"),
    ('ct_2', J, "[delighted] Ooh, now that's a cracking question! It's all about where they grab hold."),
    ('ct_3', J, "[clear, explaining] Teres minor goes to the greater tubercle, right beside the ball. Its tendon blends into the joint capsule, so it helps hold the ball in the socket."),
    ('ct_4', J, "[clear, explaining] Teres major misses the joint altogether. It passes underneath, and grabs the front of the shaft, further down."),
    ('ct_5', R, "[realising] So it moves the arm, but it doesn't hold the ball in place."),
    ('ct_6', J, "[pleased] Exactly! And they turn the arm opposite ways. Minor turns it outward. Major turns it inward."),
    ('ct_7', R, "[teasing] So being a major doesn't get you into the club."),
    ('ct_8', J, "[laughing] Ha! Not this one! Now, that ball's slipped off its socket. Pick the right teres to pull it back!"),
    ('cx_major', J, "[playful, kind] Ah, ah, ah! That's teres major. It's only pulling on the shaft, so the ball hasn't budged."),
    ('cx_minor', J, "[delighted] There she goes! Teres minor, holding the ball snug in its socket."),
    ('cx_out', J, "[amused] Nice try, teres major! Still not in the cuff."),
    # said when an image is answered
    ('ca_ss', J, "[pleased, clear] Supraspinatus! Sitting up on top of the shoulder blade."),
    ('ca_ss2', J, "[impressed] Supraspinatus again! See its tendon, running right over the ball?"),
    ('ca_ss3', J, "[cheerful] Got it! Supraspinatus, seen from above this time."),
    ('ca_is', J, "[pleased, clear] Infraspinatus! Round the back, below the spine of the shoulder blade."),
    ('ca_is2', J, "[cheerful] Infraspinatus! At the back, where it ought to be."),
    ('ca_tm', J, "[delighted, clear] Teres minor! Small, but it's in the club."),
    ('ca_tm2', J, "[impressed] Teres minor again! Right along the bottom edge of the cuff."),
    ('ca_sc', J, "[pleased, clear] Subscapularis! The only one of the four at the front."),
    ('ca_sc2', J, "[cheerful] Subscapularis! See it, running across the front to the ball?"),
    ('ca_tmaj', J, "[playful] Caught you, teres major! Right next door, but not in the cuff."),
    # the other muscles of the shoulder girdle, and where they attach
    ('cg_1', J, "[cheerful, stopping her] Now, hold on! The cuff isn't the only muscle in this neighbourhood."),
    ('cg_2', R, "[surprised] There are more of them?"),
    ('cg_3', J, "[delighted, counting them off] Oh, plenty! Deltoid, trapezius, the two pecs, latissimus dorsi, serratus anterior. The big movers!"),
    ('cg_4', J, "[playful, explaining] And these next ones will ask you two things. What's my name, and where do I attach?"),
    ('cg_5', R, "[determined] Name it, then find where it holds on. Got it."),
    ('cg_delt', J, "[pleased, clear] Deltoid! It caps the shoulder, and grips halfway down the humerus, at the deltoid tuberosity."),
    ('cg_trap', J, "[pleased, clear] Trapezius! From the neck and back, out to the clavicle, the acromion, and the spine of the scapula."),
    ('cg_pmaj', J, "[pleased, clear] Pectoralis major! Right across the chest, to the outer lip of the groove on the humerus."),
    ('cg_pmin', J, "[playful, clear] Pectoralis minor! Tucked underneath its big brother, and hooked onto the coracoid process."),
    ('cg_lat', J, "[impressed, clear] Latissimus dorsi! All the way up from the lower back, into the floor of that groove."),
    ('cg_serr', J, "[delighted, clear] Serratus anterior! Round the ribs, to the inner edge of the scapula."),
    # at the way out
    ('ce_1', J, "[proud] All four, working together! Now that's a proper rotator cuff."),
    ('ce_2', R, "[smiling] And it sits on the shoulder."),
    ('ce_3', J, "[impressed] You've picked that up fast! Been studying, have ya?"),
    ('ce_4', R, "[deadpan, amused] No. I was just talking off the cuff."),
    ('ce_5', J, "[groaning, then laughing] Ohh, I walked right into that one!"),
]

if __name__ == '__main__':
    M.main()
