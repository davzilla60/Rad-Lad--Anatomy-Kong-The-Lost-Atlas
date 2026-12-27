"""The score for the lieutenants' scene (Eleven Music, as gate_music.py): lieut_out/music_lt.mp3, to lieut_schedule.json.  python lieut_music.py [--redo]"""
import json
import os
import sys

from voices import api

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'lieut_out', 'music_lt.mp3')
D = json.load(open(os.path.join(HERE, 'lieut_schedule.json'), encoding='utf-8'))
B, L, S = D['beats'], D['length'], [r['start'] for r in D['lines']]


def sec(name, a, b, styles):
    return dict(section_name=name, positive_local_styles=styles, negative_local_styles=['vocals with words', 'horror'], duration_ms=int(round((b - a) * 1000)), lines=[])


PLAN = dict(
    positive_global_styles=['villains in the shadows, animated adventure film score', 'instrumental', 'low strings and bass clarinet', 'muted brass', 'sly and menacing, a little playful', 'C minor', 'slow'],
    negative_global_styles=['lyrics', 'vocals', 'heartbeat', 'horror', 'electronic dance', 'happy'],
    sections=[
        sec('The screen', 0, B['pull'], ['almost nothing: a very low held string note', 'one distant bell']),
        sec('Who is watching', B['pull'], S[1] - .3, ['low strings creep in', 'sly bass clarinet theme', 'sparse, room for dialogue']),
        sec('The empty chair', S[1] - .3, B['rise'], ['dark pizzicato basses', 'a question left hanging', 'sparse, room for dialogue']),
        sec('He gets up', B['rise'], B['hit'] - 2.9, ['heavy slow low brass and tuba theme', 'deep drums enter', 'a big man walking', 'room for dialogue']),
        sec('Next', B['hit'] - 2.9, B['hit'] + .2, ['fast rising brass and timpani crescendo', 'cut off at its height']),
        sec('Dark', B['hit'] + .2, L + .3, ['one enormous low hit, then a long dying rumble to near silence', 'ends with two soft comic pizzicato notes'])])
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
