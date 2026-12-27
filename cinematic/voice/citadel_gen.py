"""Voices Muscle Mayhem 2-6 "Contraction Citadel" (played live in the level) and packs the lines for it.
  python citadel_gen.py [--redo] [--only zo_]     makes missing takes (citadel_out/), then the pack: assets/audio/citadel_voice.mp3 + .json
The user's brief: every muscle so far, on CT and MRI, in Major Tomlin's enormous fortress; the player learns he has been watching their progress."""
import mtut_gen as M
J, R, T = M.J, M.R, 'tomlin'
M.OUT_DIR, M.PACK = 'citadel_out', 'citadel_voice'
M.LINES = [
    ('za_1', J, "[hushed, wary] Contraction Citadel. Major Tomlin built this place, and every door, lift and bridge in it is worked by muscle."),
    ('za_2', R, "[amazed, a little dry] The whole building? I'd hate to see the physio bill."),
    ('za_3', J, "[warm, encouraging] You've met them all before. Shoulder, arm, tummy, thigh and calf. Pull the right one, and his machines will work for you."),
    ('za_4', J, "[clear, unhurried, teaching] But he's mixed up the pictures. Some are C T and some are M R I. On C T, the hard outer bone is white, and fat is nearly black."),
    ('za_5', J, "[clear, unhurried, teaching] On most M R I, it's the other way round. Fat is bright, and the hard outer bone is black."),
    ('za_6', R, "[working it out, confident] White bone, C T. Black bone, M R I. Got it."),
    # over the tannoy, in the halls
    ('zt_1', T, "[over a loudspeaker, bored, commanding] Attention, all staff. The intruder has entered the shoulder wing. Do not help her. Do not wave."),
    ('zt_2', T, "[over a loudspeaker, dictating a note, gruff] Elbow wing. She picked the right tendon again. Write that down."),
    ('zt_3', T, "[over a loudspeaker, gruff, thoughtful] Time, please. [pause] Hm. Quicker than last week."),
    ('zt_4', R, "[puzzled, uneasy] Last week? I wasn't here last week."),
    ('zt_5', T, "[over a loudspeaker, dry, unimpressed] Thigh wing. Somebody fix that knee. It squeaks."),
    # the watching room
    ('zo_1', R, "[slowly, realising] What is this place? Hang on. That's me. That's me, on every single screen!"),
    ('zo_2', R, "[pointing, unsettled] The giant shoulders. The arms on the boulevard. And that's me upside down in the quarry!"),
    ('zo_3', T, "[calm, amused, gruff] You screamed the whole way over."),
    ('zo_4', R, "[indignant] I did not! [pause] [steadier] Major Tomlin. You've been watching me."),
    ('zo_5', T, "[calm, proud, menacing] Since your first step into Muscle Mayhem. Every muscle you named. Every jump you missed. It's all in the file."),
    ('zo_6', R, "[firm, demanding] Why? What do you want with me?"),
    ('zo_7', T, "[low, slow, considering] Anyone can learn a list of names. I wanted to see if you could use them."),
    ('zo_8', T, "[grudging, gruff] It turns out you can. Which is rather a problem for me."),
    ('zo_9', R, "[suspicious, realising] Those doors. The tendons that were just within reach. You left them for me!"),
    ('zo_10', T, "[amused, quiet, menacing] Training, radiographer. You've been on my course since the day you arrived."),
    ('zo_11', J, "[quiet, shaken] I knew he had cameras. I never knew he had this many."),
    ('zo_12', T, "[commanding, crisp] One test left. C T and M R I, all mixed together. Pass it, and we'll meet in person. Dismissed!"),
    # said when an image is answered
    ('zn_sh', J, "[pleased, clear] Subscapularis and infraspinatus! One in front of the shoulder blade, and one behind."),
    ('zn_sg', J, "[impressed, clear] Supraspinatus, sitting on top! You've still got your rotator cuff."),
    ('zn_ar', J, "[pleased, clear] Triceps at the back, and brachialis hiding under the biceps!"),
    ('zn_fa', J, "[delighted, clear] Pronator teres! That's the one that turns the palm down."),
    ('zn_ab', J, "[pleased, clear] The six-pack, and the middle layer of the flank. Lovely work."),
    ('zn_th', J, "[thrilled, clear] Rectus femoris and vastus medialis. Real Moms, right at the front of the thigh!"),
    ('zn_hm', J, "[pleased, clear] The hamstrings, and semimembranosus on the inner side!"),
    ('zn_lg', J, "[pleased, clear] Tibialis anterior in front, soleus behind. You know your lower leg."),
    ('zn_ak', J, "[impressed, clear] Extensor hallucis longus! Those hospitals are still spotless."),
    ('zn_ex', J, "[thrilled, laughing] Every last one! C T, M R I, back, front and sideways!"),
    ('zx_1', J, "[playful, kind] Not that one! Think about which way it pulls."),
    # the way out
    ('ze_1', R, "[tense, looking about] The screens have gone dark. He's gone, and he's taken my file with him."),
    ('ze_2', J, "[thoughtful, low] He could have locked that room, you know. He wanted you to see it."),
    ('ze_3', R, "[resolute] Then he can keep watching. I'm only getting better."),
    ('ze_4', J, "[proud, warm] That's the spirit! And smile. There's a camera behind that plant."),
]
M.KEY.update(tomlin='tomlin')
if __name__ == '__main__':
    M.gen.STABILITY.update(tomlin=0.0); M.main()
