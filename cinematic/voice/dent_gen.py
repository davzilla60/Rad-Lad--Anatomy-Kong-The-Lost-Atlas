"""Voices Jasper's tooth-number lesson for Fossil Falls 1-7 (played live in the level) and packs the lines for it.

  python dent_gen.py [--redo] [--only dt_]    makes missing takes (dent_out/), then the pack

FDI tooth numbers are said one digit at a time: 37 is "three seven", never "thirty-seven". They are spelled out here so
the voice can't get them wrong. Writes assets/audio/dent_voice.mp3 + .json, using the same packing as mtut_gen.py.
"""
import mtut_gen as M

J, R = M.J, M.R
M.OUT_DIR, M.PACK = 'dent_out', 'dent_voice'
M.LINES = [
    ('dl_1', J, "[jolly, calling out] Hey there! Mind your step, those gums are a touch springy."),
    ('dl_2', R, "[amused, disbelieving] Jasper? Are we standing in the giant's mouth?"),
    ('dl_3', J, "[cheerful] We sure are! Best place there is to learn your teeth. Now, every tooth has a number, made of two digits."),
    ('dl_4', J, "[clear, explaining, unhurried] The first digit's the quadrant, a quarter of the mouth. One, upper right. Two, upper left. Three, lower left. Four, lower right."),
    ('dl_5', R, "[checking] The patient's right and left. Not mine."),
    ('dl_6', J, "[pleased, explaining] Exactly! The second digit counts back from the middle. One's the front tooth, and eight's the wisdom tooth."),
    ('dl_7', R, "[working it out] So lower left, seventh one back. That's tooth thirty-seven?"),
    ('dl_8', J, "[playful mock horror] Ah, ah, ah! Not thirty-seven! [clear, slow] Say each digit by itself. Three... seven."),
    ('dl_9', R, "[trying it, smiling] Three seven."),
    ('dl_10', J, "[delighted] Perfect! Nobody's got thirty-seven teeth in their head! And baby teeth work the same way, but their quadrants are five to eight."),
    ('dl_11', J, "[warm, sending off] Off you go! I'll call 'em out as you find 'em."),
    # said as each skeleton crumbles
    ('dt_quad3', J, "[cheerful] Quadrant three! Every grown-up tooth in there starts with a three."),
    ('dt_t36', J, "[pleased, clear] Three six! First molar, lower left."),
    ('dt_t21', J, "[pleased, playful] Two one! Not twenty-one. Front tooth, upper left."),
    ('dt_t12', J, "[cheerful, clear] One two! Not twelve. Upper right, second from the middle."),
    ('dt_enamel', J, "[impressed] Enamel! The hardest stuff in the whole body."),
    ('dt_t37', J, "[delighted] There she is! Three seven! And somebody's had a root canal in that one."),
    ('dt_t48', J, "[amused] Four eight! A wisdom tooth. Not so wise, that one. It's stuck!"),
    ('dt_pulp', J, "[confiding] The pulp! That's where the nerve lives. Best not to poke it."),
    ('dt_t75', J, "[fond, warm] Seven five! That's a baby tooth. See the grown-up one, waiting underneath?"),
    ('dt_condyle', J, "[excited] The condyle! That's the jaw's hinge. Open wide!"),
    # at the way out
    ('de_1', J, "[proud] That's the whole mouth done! Say 'em one digit at a time, and nobody pulls the wrong tooth."),
    ('de_2', R, "[teasing] Is that the truth, Jasper?"),
    ('de_3', J, "[laughing, grand] It's the tooth, the whole tooth, and nothing but the tooth!"),
    ('de_4', R, "[groaning, amused] I walked right into that one."),
]

if __name__ == '__main__':
    M.main()
