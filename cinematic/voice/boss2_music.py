"""The score for the Marrow Master film (Eleven Music, as boss_music.py): voice/boss_out/music_b2.mp3.
Written to the film's beats (boss2_schedule.json).   python boss2_music.py [--redo]"""
import json
import os
import sys

from voices import api

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'boss_out', 'music_b2.mp3')
S = json.load(open(os.path.join(HERE, 'boss2_schedule.json'), encoding='utf-8'))
sec = lambda name, a, b, styles: dict(section_name=name, positive_local_styles=styles, negative_local_styles=['vocals with words', 'comedy'],
                                      duration_ms=int(round((b - a) * 1000)), lines=[])
B, L = S['beats'], S['length']
PLAN = dict(
    positive_global_styles=['cinematic orchestral film score', 'instrumental', 'epic boss transformation', 'dark fantasy adventure', 'D minor', 'huge drums, low brass, wordless choir'],
    negative_global_styles=['lyrics', 'pop', 'electronic dance', 'cheerful', 'lo-fi'],
    sections=[
        sec('Defeat', 0, B['reach'], ['very quiet and sparse', 'lone mournful slide guitar', 'low string drone', 'sorrowful', 'room for dialogue']),
        sec('The Heart', B['reach'], B['up'], ['tender, fragile solo cello', 'glassy shimmering bells', 'soft wordless choir pad', 'aching, then uneasy low tremolo strings']),
        sec('Raising it', B['up'], B['pulse'], ['slow crescendo', 'rising tremolo strings', 'swelling choir', 'pounding heartbeat drum getting faster', 'mounting dread']),
        sec('Transformation', B['pulse'], B['wake'], ['massive orchestral hit at the start', 'thunderous taiko drums', 'driving string ostinato', 'low brass blasts', 'full epic wordless choir', 'relentless build, bigger with every bar']),
        sec('Marrow Master', B['wake'], B['title'] - .02, ['enormous climactic brass theme at full power', 'full choir', 'crashing percussion', 'menacing, majestic']),
        sec('Title', B['title'] - .02, L + .2, ['one gigantic final hit', 'long ringing brass and choir chord', 'bone rattle', 'ends'])])
if os.path.exists(OUT) and '--redo' not in sys.argv:
    print('kept', OUT)
else:
    try:
        a = api('/v1/music?output_format=mp3_44100_128', {'composition_plan': PLAN, 'model_id': 'music_v1', 'respect_sections_durations': True}, accept='audio/mpeg')
    except Exception as e:
        raise SystemExit(f'{e} {getattr(e, "read", lambda: b"")()[:600]}')
    with open(OUT, 'wb') as f:
        f.write(a)
    print(len(a) // 1024, 'KB')
