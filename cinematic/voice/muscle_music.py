"""The score for the World 2 opening film (Eleven Music, as boss2_music.py): voice/muscle_out/music_m1.mp3, written to
the film's beats (muscle_schedule.json).   python muscle_music.py [--redo]"""
import json
import os
import sys

from voices import api

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'muscle_out', 'music_m1.mp3')
S = json.load(open(os.path.join(HERE, 'muscle_schedule.json'), encoding='utf-8'))
B, L, W = S['beats'], S['length'], S['words']


def sec(name, a, b, styles):
    return dict(section_name=name, positive_local_styles=styles, negative_local_styles=['vocals with words', 'dark', 'horror'],
                duration_ms=int(round((b - a) * 1000)), lines=[])


PLAN = dict(
    positive_global_styles=['whimsical animated adventure film score', 'instrumental', 'marimba and kalimba', 'elastic plucked double bass', 'brushed hand percussion', 'airy fantasy flutes', 'G major', 'warm and playful'],
    negative_global_styles=['lyrics', 'heartbeat', 'horror', 'electronic dance', 'heavy metal', 'sad'],
    sections=[
        sec('A living world', 0, B['tap1'], ['wide shimmering strings and harp', 'airy pan flute and wordless choir pad', 'slow breathing swells', 'soft low rounded thumps', 'sense of wonder and scale']),
        sec('An old friend', B['tap1'], B['look'], ['light sneaky pizzicato strings and bassoon', 'friendly clarinet', 'sparse, quiet, gentle comedy', 'room for dialogue']),
        sec('Welcome', B['look'], S['lines'][8]['start'], ['a proud, bouncy adventure tune blooms', 'marimba, flutes, warm horns', 'then settles down softly']),
        sec('A reason for names', S['lines'][8]['start'], B['knock1'], ['curious kalimba and celesta', 'soft pizzicato', 'building anticipation at the end']),
        sec('The board', B['knock1'], W['rectus'], ['playful clockwork groove', 'xylophone, woodblocks, tiptoe pizzicato', 'steady tempo']),
        sec('Too much', W['rectus'], B['stop_talk'], ['the same tune getting faster and busier', 'more and more instruments piling in', 'frantic comic clarinet runs', 'teetering out of control', 'abrupt stop']),
        sec('Oh dear', B['stop_talk'], B['go'] - 4.9, ['almost silent', 'one lonely bassoon note', 'tiny pizzicato', 'awkward comic pause']),
        sec('Come along', B['go'] - 4.9, B['title'], ['the bouncy adventure tune returns, light on its feet', 'marimba, hand drums, flute', 'growing and optimistic']),
        sec('Muscle Mayhem', B['title'], L + .3, ['triumphant full statement of the tune', 'brass, marimba, big springy drums', 'bright final chord that rings out'])])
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
