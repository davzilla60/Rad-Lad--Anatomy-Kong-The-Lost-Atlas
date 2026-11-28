"""Background music for Jasper's scene and the tutorial, made with Eleven Music.

  python music.py [--only a] [--ms 96000]

Each option in OPTIONS is a style brief (no references to other works); the
track is saved as music_out/<key>.mp3. Tracks already made are kept unless --redo.
"""
import os
import sys

from voices import api

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'music_out')
COMMON = ('Instrumental only, no vocals. Quiet, gentle dynamics throughout so it can sit low under spoken '
          'dialogue in a video game cutscene. No drums, no big climaxes.')
OPTIONS = {
    'a_wizard_waltz': 'A whimsical, gentle orchestral waltz in 3/4 for the first appearance of a kindly, eccentric old '
                      'wizard in a fantasy adventure game. Pizzicato strings, a playful bassoon and clarinet melody, '
                      'celesta and glockenspiel sparkles, soft harp arpeggios and a warm French horn. Curious, cosy and '
                      'a little mischievous, with a sense of old magic. About 100 BPM. ' + COMMON,
    'b_music_box': 'A tender, mysterious fantasy theme for a wise old mentor with a secret. A music box and celesta '
                   'carry a lilting melody in 3/4 over soft legato strings, with a gentle oboe answering and light '
                   'harp. Starts hushed and wondering, then turns warm and reassuring. About 90 BPM. ' + COMMON,
    'c_tiptoe': 'A light, playful tiptoeing orchestral cue for a bumbling but lovable old storyteller in a fantasy '
                'game. Staccato woodwinds (clarinet, flute, bassoon), pizzicato strings, a little harpsichord and '
                'glockenspiel, with a cheeky swing in 3/4. Quirky, charming and magical. About 108 BPM. ' + COMMON,
}


def main():
    a = sys.argv
    os.makedirs(OUT, exist_ok=True)
    only = a[a.index('--only') + 1] if '--only' in a else None
    ms = int(a[a.index('--ms') + 1]) if '--ms' in a else 96000
    for k, prompt in OPTIONS.items():
        if only and not k.startswith(only):
            continue
        path = os.path.join(OUT, k + '.mp3')
        if os.path.exists(path) and '--redo' not in a:
            continue
        audio = api('/v1/music?output_format=mp3_44100_128',
                    {'prompt': prompt, 'music_length_ms': ms, 'model_id': 'music_v1', 'force_instrumental': True},
                    accept='audio/mpeg')
        with open(path, 'wb') as f:
            f.write(audio)
        print(k, len(audio) // 1024, 'KB', flush=True)


if __name__ == '__main__':
    main()
