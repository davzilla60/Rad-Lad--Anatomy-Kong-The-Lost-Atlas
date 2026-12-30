"""The score for "The Vault Keeper, part two" (Eleven Music, as vault_music.py): duel_out/music_dl.mp3, to duel_schedule.json.  python duel_music.py [--redo]"""
import json
import os
import sys

from voices import api

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'duel_out', 'music_dl.mp3')
D = json.load(open(os.path.join(HERE, 'duel_schedule.json'), encoding='utf-8'))
B, L = D['beats'], D['length']
S, E = {r['n']: r['start'] for r in D['lines']}, {r['n']: r['end'] for r in D['lines']}


def sec(name, a, b, styles, no=()):
    return dict(section_name=name, positive_local_styles=styles, negative_local_styles=['vocals with words', *no], duration_ms=int(round((b - a) * 1000)), lines=[])


PLAN = dict(
    positive_global_styles=['epic cinematic adventure film score', 'instrumental', 'duel in an ancient jungle temple', 'full orchestra', 'taiko and deep tribal drums', 'growling cellos and low brass', 'wordless choir', 'bronze bells', 'rattling bone percussion', 'D minor'],
    negative_global_styles=['lyrics', 'heartbeat', 'gore horror', 'electronic dance', 'heavy metal', 'electric guitar', 'comedy'],
    sections=[
        sec('Denial', 0, B['leave'], ['one low drone, a thin glassy high note', 'a single slow bronze bell', 'tense, sparse, room for dialogue'], ['drums']),
        sec('Down the stair', B['leave'], B['palm'], ['slow plucked double bass, walking', 'quiet growling cellos', 'sly menace gathering', 'room for dialogue']),
        sec('The bones answer', B['palm'], S[4] - .2, ['dark magic wakes: whispering choir, rattling bones, rising low strings', 'soft tribal drums begin, one after another, growing']),
        sec('Stand off', S[4] - .2, B['charge'], ['the drums hold, waiting', 'low brass swell under a tense string note', 'room for dialogue']),
        sec('The wolves', B['charge'], B['back'], ['explosive fast chase: taiko, driving strings, snarling brass', 'relentless, thrilling']),
        sec('She ages it', B['back'], B['rib1'], ['the chase stalls into an eerie slow waltz of glass and one bronze bell', 'strangely beautiful', 'then a drum roll begins to climb']),
        sec('Ribs like boomerangs', B['rib1'], B['staff'], ['fast swirling strings and wooden bone percussion', 'daring heroic horn calls']),
        sec('Up the stair', B['staff'], B['rewound'], ['huge accelerating charge, choir and brass rising to a peak']),
        sec('Again', B['rewound'], B['catch'], ['a cheeky half bar of silence, then full force: pounding taiko, fierce strings in fast triplets', 'heroic main theme in the horns']),
        sec('The staff turns to dust', B['catch'], B['spine'] - .6, ['sudden drop: low brass hit, trembling strings, deep bell']),
        sec('The spine', B['spine'] - .6, B['locked'], ['ratcheting rattling bones building faster and faster', 'choir climbing']),
        sec('The whip', B['locked'], B['stop'], ['the whole orchestra and choir at full power, triumphant and wild', 'three great hits']),
        sec('Time stops', B['stop'], B['start'], ['utter stillness: one glassy frozen chord, faint ticking bronze', 'weightless, cold'], ['drums', 'melody']),
        sec('Where you were standing', B['start'], B['calm'], ['triumphant brass and choir slam back in, drums thunder', 'a last mighty chord that rings out']),
        sec('What else is in the book', B['calm'], B['drown'], ['aftermath: a single held low string note', 'breath, very sparse, unresolved', 'room for dialogue'], ['drums', 'melody']),
        sec('Something', B['drown'], L + .4, ['the held note swells with a mysterious soft choir', 'cut off, unresolved'], ['drums'])])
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
