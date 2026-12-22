"""The score for the Level 10 opening film (Eleven Music, as level_music.py): voice/boss_out/music_b1.mp3.

  python boss_music.py [--redo]
"""
import os
import sys

from voices import api

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'boss_out', 'music_b1.mp3')
BRIEF = ('Instrumental only, no vocals. Film score for a 99 second scene in an adventure game: the hero runs into a vast, sunlit '
         'cavern of ancient bone and faces its proud guardian. 0:00 to 0:10: urgent, soft running pulse of low strings and '
         'muted hand drums, swelling into a wide, awe-struck chord with a low choir pad as the cavern opens. 0:10 to 1:08: very '
         'sparse and restrained under dialogue: a lone slide guitar and a low drone, dusty western flavour, occasional bone '
         'rattles and deep soft drum, tense but respectful. 1:08 to 1:25: a slow pulse gathers, plucked bass and frame drums. '
         '1:25 to 1:35: a mysterious rising shimmer and swelling tremolo strings. 1:35 to 1:39: one bold heroic showdown hit with '
         'big drums and slide guitar, ringing out. Original melody, cinematic, never frightening.')

if os.path.exists(OUT) and '--redo' not in sys.argv:
    print('kept', OUT)
else:
    a = api('/v1/music?output_format=mp3_44100_128', {'prompt': BRIEF, 'music_length_ms': 99000, 'model_id': 'music_v1',
                                                     'force_instrumental': True}, accept='audio/mpeg')
    with open(OUT, 'wb') as f:
        f.write(a)
    print(len(a) // 1024, 'KB')
