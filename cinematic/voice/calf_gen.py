"""Voices Muscle Mayhem 2-5 "Calf Catapult" (played live in the level) and packs the lines for it.
  python calf_gen.py [--redo] [--only kl_]     makes missing takes (calf_out/), then the pack: assets/audio/calf_voice.mp3 + .json
The user's brief: two giant calves and a giant tendon over a ravine, spring-loaded platforms; gastrocnemius, soleus and the Achilles tendon on MRI, then the muscles at the front of the shin."""
import mtut_gen as M
J, R = M.J, M.R
M.OUT_DIR, M.PACK = 'calf_out', 'calf_voice'
M.LINES = [
    ('kl_1', J, "[calling out over the wind, thrilled] Welcome to Calf Catapult! Mind the drop. It's a long way down."),
    ('kl_2', R, "[uneasy, looking around] There's no bridge, Jasper. How do we get across?"),
    ('kl_3', J, "[delighted] Same way you jump, only bigger! See those giant calves? When they pull, up comes the heel, and off you fly."),
    ('kl_4', J, "[clear, unhurried] The big one at the back is gastrocnemius. It has two heads, medial and lateral, and they start on the femur, just above the knee."),
    ('kl_5', J, "[clear, a little secretive] Tucked underneath is soleus. It's broad and flat, and it starts on the tibia and the fibula, below the knee."),
    ('kl_6', J, "[clear, impressed] And they all join into one mighty rope. The Achilles tendon! It ends on the calcaneus, your heel bone."),
    ('kl_7', R, "[working it out] So the calf pulls the heel up, and the toes point down."),
    ('kl_8', J, "[playful, sharing a secret] And here's a trick for it. Two Heads, One Sole, One Heel! Two heads of gastrocnemius, one soleus, one heel for the tendon."),
    ('kl_9', J, "[warm, sending off] Stand on the heel, and let the calf do the rest!"),
    # hold and release
    ('kh_1', J, "[explaining, excited] Now you're the archer! Hold to stretch the tendon, and let go to fly. Watch the dots. They show where you'll land."),
    ('kh_2', R, "[determined] Stretch, aim, and let go. Got it."),
    # the bent knee
    ('kb_1', J, "[teasing, a riddle] Look, this knee's bent. Gastrocnemius crosses the knee, so now it's gone all slack. Which calf muscle still has some pull?"),
    ('kb_no', J, "[kind, playful] Too slack! It crosses the knee, remember, and that knee's bent."),
    # halfway: the front of the shin
    ('kt_1', J, "[bright, turning a corner] That's the back of the leg! Now, let's come round to the front of the shin."),
    ('kt_2', R, "[curious] If the calf points the toes down, these must lift them up."),
    ('kt_3', J, "[delighted] Spot on! Stand on the toes this time, and they'll flick you sky high."),
    ('kt_4', J, "[clear, unhurried] Tibialis anterior is the big one, right beside the shin bone. It crosses to the inner side of the foot."),
    ('kt_5', J, "[clear, unhurried] Extensor hallucis longus lifts the big toe. Extensor digitorum longus lifts the other four."),
    ('kt_6', J, "[clear, a little surprised] And on the outer side, a small one, fibularis tertius. Some people don't even have it!"),
    ('kt_7', J, "[playful, sharing a secret] The trick's an old one. The Hospitals Are Not Dirty Places! Tibialis, hallucis, artery, nerve, digitorum, and peroneus tertius. That's the old name for fibularis."),
    ('kt_8', R, "[amused, proud] From the inside of the ankle to the outside. And they'd better not be. I work in one!"),
    # said when an image is answered
    ('kn_gm', J, "[pleased, clear] The medial head of gastrocnemius! On the inner side of the calf."),
    ('kn_gl', J, "[pleased, clear] The lateral head of gastrocnemius! That's both heads."),
    ('kn_so', J, "[impressed, clear] Soleus! Deeper than gastrocnemius, and broader too."),
    ('kn_ac', J, "[thrilled, clear] The Achilles tendon! The thickest, strongest tendon in the body."),
    ('kn_all', J, "[thrilled] Two heads, one sole, one heel! You found the lot."),
    ('kn_ta', J, "[pleased, clear] Tibialis anterior! Right beside the shin bone."),
    ('kn_ehl', J, "[delighted, clear] Extensor hallucis longus! The one for the big toe."),
    ('kn_edl', J, "[pleased, clear] Extensor digitorum longus! One muscle, four toes."),
    ('kn_pt', J, "[impressed, clear] Fibularis tertius! Now that's a fine thing to spot."),
    ('kn_hosp', J, "[thrilled, laughing] The whole row, in order! Those hospitals are spotless."),
    # pulls and tumbles
    ('kx_1', J, "[playful, kind] Not that one! That lifts the toes. We want the heel up."),
    ('kx_2', J, "[playful, kind] Not that one! That lifts the heel. We want the toes up."),
    ('kx_fly', R, "[whooping, exhilarated] Woo-hoo!"),
    ('kx_fly2', R, "[laughing, out of breath] Oh, I could get used to this!"),
    # the way out
    ('ke_1', J, "[proud] The whole lower leg, back and front! And you hardly touched the ground."),
    ('ke_2', R, "[dry, catching her breath] What can I say? I was a shoo-in."),
    ('ke_3', J, "[groaning, laughing] Shoe in! Ohh, that's a low blow. About ankle height!"),
]
if __name__ == '__main__':
    M.main()
