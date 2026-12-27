"""The score for "The Plexus Gate" (Eleven Music, as gate_music.py): plexus_out/music_pg.mp3, to plexus_schedule.json.  python plexus_gate_music.py [--redo]"""
import json
import os
import sys

from voices import api

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'plexus_out', 'music_pg.mp3')
D = json.load(open(os.path.join(HERE, 'plexus_schedule.json'), encoding='utf-8'))
B, L, S = D['beats'], D['length'], [r['start'] for r in D['lines']]


def sec(name, a, b, styles):
    return dict(section_name=name, positive_local_styles=styles, negative_local_styles=['vocals with words', 'horror'], duration_ms=int(round((b - a) * 1000)), lines=[])


PLAN = dict(
    positive_global_styles=['magical animated adventure film score', 'instrumental', 'glass harmonica and celesta', 'harp', 'warm strings', 'wordless choir pad', 'sense of wonder and mystery', 'D major with lydian colour'],
    negative_global_styles=['lyrics', 'heartbeat', 'horror', 'electronic dance', 'heavy metal', 'sad'],
    sections=[
        sec('The path', 0, B['notice'], ['warm desert dusk: soft marimba, harp and low strings', 'wooden flute', 'tiny glass bells climbing one by one']),
        sec('The gate opens', B['notice'], S[0] + .4, ['fast rising swirl of harp, marimba and celesta', 'strings swell', 'a radiant shimmering bloom with choir and cymbal at the end']),
        sec('Wonder', S[0] + .4, B['dust'], ['glowing sustained strings', 'glass harmonica', 'soft, spacious']),
        sec('Jasper', B['dust'], S[4] - .2, ['light sneaky pizzicato strings and bassoon', 'friendly comic clarinet', 'sparse, room for dialogue']),
        sec('The Keeper', S[4] - .2, S[6] - .2, ['solemn, stately low strings and distant horn', 'mysterious celesta', 'a hint of something ancient and enormous', 'sparse']),
        sec('The figure of light', S[6] - .2, B['c5'] - .3, ['gentle curious strings and harp', 'glassy shimmer', 'room for dialogue']),
        sec('Gold: the arms', B['c5'] - .3, S[9] - .4, ['warm golden harp cascade and glockenspiel', 'wonder blooms', 'room for dialogue']),
        sec('Silver: the legs', S[9] - .4, S[10] - .3, ['cool silvery celesta and flute answer the same tune lower down', 'wonder grows', 'room for dialogue']),
        sec('A tougher road', S[10] - .3, B['ask'] - .5, ['playful, then quiet anticipation', 'soft low drums far away', 'hopeful horn', 'room for dialogue']),
        sec('Will you?', B['ask'] - .5, L + .3, ['one held, shimmering, unresolved chord', 'steady soft glass pulse', 'very even and calm to the end'])])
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
