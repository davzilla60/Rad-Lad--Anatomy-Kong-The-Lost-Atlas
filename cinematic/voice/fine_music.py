"""The little music "The Fine Print" has (Eleven Music): three cues, laid in by anim/encode_fp.py.   python fine_music.py [--redo]
  fine_out/mus_alone.mp3   very sparse, for the empty vault and for "...I'm free?"
  fine_out/mus_jasper.mp3  light and tiptoe, for his nonsense
  fine_out/mus_low.mp3     the low, unresolved figure for Dr Dissection, and for what is in the wall"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor

from voices import api

HERE = os.path.dirname(os.path.abspath(__file__))
NEG = ['lyrics', 'vocals with words', 'heartbeat', 'drums', 'loud', 'epic', 'horror screams', 'electronic beat']


def sec(name, s, *styles):
    return dict(section_name=name, positive_local_styles=list(styles), negative_local_styles=NEG, duration_ms=int(s * 1000), lines=[])


CUES = {
    'mus_alone': (['sparse cinematic underscore', 'instrumental', 'solo alto flute and soft low strings', 'lonely, tired, tender', 'very quiet, lots of space', 'D minor'],
                  [sec('Alone', 30, 'a few long soft notes with silence between them', 'distant airy pad'), sec('Released', 28, 'the same tune turns gently to major', 'warm soft strings, one hopeful harp figure', 'fades to nothing')]),
    'mus_jasper': (['quiet whimsical animated film underscore', 'instrumental', 'pizzicato strings, bassoon, celesta', 'mischievous, friendly', 'light and sparse, room for dialogue', 'moderate tempo'],
                   [sec('Visitor', 40, 'sly tiptoe pizzicato and a chuckling bassoon'), sec('More', 34, 'the same, a little warmer, clarinet joins', 'ends lightly')]),
    'mus_low': (['unsettling quiet mystery underscore', 'instrumental', 'low cello and bass clarinet', 'slow four-note rising figure that never resolves', 'glass harmonica shimmer', 'minimal, tense, restrained'],
                [sec('A question', 50, 'one low held note, then the four-note figure very softly, left hanging'), sec('Watched', 45, 'the figure again, colder, thin high glass tones, slowly tightening'),
                 sec('Resolve', 35, 'the figure grows firmer and determined in low strings', 'stops abruptly on an unresolved chord')]),
}


def make(k):
    p = os.path.join(HERE, 'fine_out', k + '.mp3')
    if os.path.exists(p) and '--redo' not in sys.argv:
        return k + ' kept'
    pos, secs = CUES[k]
    try:
        a = api('/v1/music?output_format=mp3_44100_128', {'composition_plan': dict(positive_global_styles=pos, negative_global_styles=NEG, sections=secs), 'model_id': 'music_v1', 'respect_sections_durations': True}, accept='audio/mpeg')
    except Exception as e:
        return f'{k}: {e} {getattr(e, "read", lambda: b"")()[:400]}'
    with open(p, 'wb') as f:
        f.write(a)
    return f'{k} {len(a) // 1024} KB'


if __name__ == '__main__':
    with ThreadPoolExecutor(2) as ex:
        print(*ex.map(make, CUES), sep='\n')
