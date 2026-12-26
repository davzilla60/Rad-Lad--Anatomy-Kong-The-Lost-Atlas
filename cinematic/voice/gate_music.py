"""The score for "The Nerve Gate" (Eleven Music, as muscle_music.py): gate_out/music_ng.mp3, to gate_schedule.json.  python gate_music.py [--redo]"""
import json
import os
import sys

from voices import api

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'gate_out', 'music_ng.mp3')
D = json.load(open(os.path.join(HERE, 'gate_schedule.json'), encoding='utf-8'))
B, L, S = D['beats'], D['length'], [r['start'] for r in D['lines']]


def sec(name, a, b, styles):
    return dict(section_name=name, positive_local_styles=styles, negative_local_styles=['vocals with words', 'horror'], duration_ms=int(round((b - a) * 1000)), lines=[])


PLAN = dict(
    positive_global_styles=['magical animated adventure film score', 'instrumental', 'glass harmonica and celesta', 'harp', 'warm strings', 'wordless choir pad', 'sense of wonder and mystery', 'D major with lydian colour'],
    negative_global_styles=['lyrics', 'heartbeat', 'horror', 'electronic dance', 'heavy metal', 'sad'],
    sections=[
        sec('The path', 0, B['weave'], ['quiet, curious harp and low strings', 'soft wooden flute', 'something is waking: tiny glass bells']),
        sec('The gate opens', B['weave'], S[0] + .4, ['fast rising swirl of harp and celesta', 'strings swell', 'a radiant shimmering bloom with choir and cymbal at the end']),
        sec('Wonder', S[0] + .4, B['dust'], ['glowing sustained strings', 'glass harmonica', 'soft, spacious']),
        sec('Jasper', B['dust'], S[4] - .5, ['light sneaky pizzicato strings and bassoon', 'friendly comic clarinet', 'sparse, room for dialogue']),
        sec('The other place', S[4] - .5, S[7], ['mysterious celesta and low strings', 'a hint of danger, still magical', 'sparse']),
        sec('How it all links up', S[7], B['nerves'], ['warm gentle strings and harp', 'curious, growing', 'room for dialogue']),
        sec('The nerves', B['nerves'], S[9], ['shimmering glass and harp cascade', 'wonder blooms']),
        sec('A harder road', S[9], B['ask'] - .5, ['quiet anticipation', 'soft low drums far away', 'hopeful horn', 'room for dialogue']),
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
