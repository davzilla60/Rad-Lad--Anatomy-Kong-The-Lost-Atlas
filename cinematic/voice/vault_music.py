"""The score for "The Vault Keeper" (Eleven Music, as plexus_gate_music.py): vault_out/music_vk.mp3, to vault_schedule.json.  python vault_music.py [--redo]"""
import json
import os
import sys

from voices import api

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'vault_out', 'music_vk.mp3')
D = json.load(open(os.path.join(HERE, 'vault_schedule.json'), encoding='utf-8'))
B, L, S, E = D['beats'], D['length'], [r['start'] for r in D['lines']], [r['end'] for r in D['lines']]


def sec(name, a, b, styles, no=()):
    return dict(section_name=name, positive_local_styles=styles, negative_local_styles=['vocals with words', *no], duration_ms=int(round((b - a) * 1000)), lines=[])


PLAN = dict(
    positive_global_styles=['cinematic mystery adventure film score', 'instrumental', 'ancient jungle temple', 'low strings', 'alto flute and bamboo flute', 'bowed glass and small bronze bells', 'wordless low choir pad', 'D minor with dorian colour'],
    negative_global_styles=['lyrics', 'heartbeat', 'gore horror', 'electronic dance', 'heavy metal', 'comedy'],
    sections=[
        sec('Into the jungle', 0, B['front'], ['lush awe: slow warm strings and breathy bamboo flute', 'soft hand drums far away', 'a great horn as the temple comes into view']),
        sec('The door', B['front'], B['top'], ['hushed curiosity', 'harp harmonics', 'quiet low strings', 'sparse, room for dialogue']),
        sec('Somebody there', B['top'], S[3], ['near silence, one thin high string note', 'then a single deep soft bronze gong'], ['drums']),
        sec('The Keeper', S[3], S[6] - .3, ['solemn low strings and one slow bronze bell', 'patient, strange, very old', 'sparse, room for dialogue']),
        sec('The first record', S[6] - .3, B['bone'] - .2, ['storybook wonder: gentle flowing strings, harp and flute', 'quietly growing', 'room for dialogue']),
        sec('The signs light', B['bone'] - .2, E[6] + .2, ['three rising golden chords with choir and bells', 'majestic warm bloom', 'awe']),
        sec('Not for tourists', E[6] + .2, B['dark'], ['the bloom fades to a dry plucked double bass', 'wry, sly, sparse', 'room for dialogue']),
        sec('I do not know', B['dark'], S[9] - .3, ['cold low sustained cellos', 'one soft dark bell', 'very sparse'], ['drums']),
        sec('Plain question', S[9] - .3, B['stare'], ['tension slowly tightening in low strings', 'quiet determined pulse of plucked bass', 'room for dialogue']),
        sec('The stare', B['stare'], L + .4, ['almost nothing: one barely moving low drone and a thin glassy high note that slowly rises', 'unresolved, suspense', 'stops dead at the end'], ['drums', 'melody'])])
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
