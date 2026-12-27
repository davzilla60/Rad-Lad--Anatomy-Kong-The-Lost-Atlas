"""Voices the opening film's script with ElevenLabs, keeping each line's timing.

  python gen.py [--only doc_00] [--redo] [--model eleven_v3]

Reads LINES from anim/cinematic.py. Doc's lines are voiced once; the
radiographer's in both the female and male voice. Each take is saved as
out/<id>.mp3 with out/<id>.json holding the per-character timing that drives
the mouths. Takes already made are kept unless --redo.
"""
import ast
import base64
import json
import os
import re
import sys

from voices import api

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
VOICES = {
    'doc': 'dG7SBJDxDoZkQUrwvqrD',        # Medraut, theatrical villain
    'f': 'ZF6FPAbjXT4488VcRRnw',          # Amelia, enthusiastic and expressive
    'm': '8JVbfL6oEdmuxKn5DK2C',          # Johnny Kid, serious and calm
    'tomlin': 'TxWZERZ5Hc6h9dGxVmXa',     # Jerry B., gruff and gritty commander: Major Tomlin (eleven_v3, stability 0)
}
SPEED = {'doc': 1.15, 'f': 1.08, 'm': 1.05, 'tomlin': 1.0}   # v3 ignores speed; v2 at these pace fits the cut
# how each mood is asked for (eleven_v3 audio tags)
TAGS = {
    'calculating': '[calm, menacing]', 'amused': '[amused]', 'victorious': '[triumphant]',
    'shouting': '[shouting]', 'shocked': '[alarmed]', 'wry': '[sighs, wry]',
}
# Doc reads well on v2 at pace; the radiographers need v3's range, steered line by line
MODELS = {'doc': 'eleven_multilingual_v2', 'f': 'eleven_v3', 'm': 'eleven_v3', 'tomlin': 'eleven_v3'}
HERO_TAGS = {
    'Stop! Put that book back!': '[shouting, urgent]',
    'What are you doing?!': '[shocked, panicked, shouting]',
    "You're not getting away with this!": '[angry, defiant]',
    'Well... this is going to be a long shift.': '[sighs] [wry, tired]',
}
EXTRA = [('doc_laugh', 'doc', 'Ha! Ha ha ha ha!', 105.5)]
STABILITY = {}                                     # v3 stability per voice (0, .5 or 1); default 0


def lines():
    src = open(os.path.join(HERE, '..', 'anim', 'cinematic.py'), encoding='utf-8-sig').read()
    m = re.search(r'^LINES = (\[.*?^\])', src, re.S | re.M)
    return ast.literal_eval(m.group(1))


def takes():
    """(id, voice key, text, start time, window end, who)"""
    out, n = [], 0
    for t0, t1, who, text, mood in lines():
        tag = TAGS.get(mood, '')
        if who == 'doc':
            out.append((f'doc_{n:02d}', 'doc', f'{tag} {text}', t0, t1, who))
        else:
            tag = HERO_TAGS.get(text, tag)
            for g in ('f', 'm'):
                out.append((f'hero{g}_{n:02d}', g, f'{tag} {text}', t0, t1, who))
        n += 1
    for i, v, text, t0 in EXTRA:
        out.append((i, v, text, t0, t0 + 1.8, 'doc'))
    return out


def voice(tid, vkey, text, model):
    if model != 'eleven_v3':                       # only v3 understands the [mood] tags
        text = re.sub(r'\[[^\]]*\]', '', text)
    body = {'text': text.strip(), 'model_id': model,
            'voice_settings': {'stability': .45, 'similarity_boost': .8, 'style': .4, 'speed': SPEED[vkey]}}
    if model == 'eleven_v3':                       # 0 = "creative": the widest emotional range
        body['voice_settings'] = {'stability': STABILITY.get(vkey, 0.0), 'similarity_boost': .8}
    data = json.loads(api(f'/v1/text-to-speech/{VOICES[vkey]}/with-timestamps?output_format=mp3_44100_128', body))
    with open(os.path.join(OUT, tid + '.mp3'), 'wb') as f:
        f.write(base64.b64decode(data['audio_base64']))
    al = data.get('normalized_alignment') or data.get('alignment')
    with open(os.path.join(OUT, tid + '.json'), 'w', encoding='utf-8') as f:
        json.dump({'text': text, 'model': model, 'alignment': al}, f)
    return al['character_end_times_seconds'][-1] if al and al['character_end_times_seconds'] else 0


def main():
    os.makedirs(OUT, exist_ok=True)
    a = sys.argv
    only = a[a.index('--only') + 1] if '--only' in a else None
    for tid, vkey, text, t0, t1, who in takes():
        model = a[a.index('--model') + 1] if '--model' in a else MODELS[vkey]
        if only and not tid.startswith(only):
            continue
        if os.path.exists(os.path.join(OUT, tid + '.mp3')) and '--redo' not in a:
            continue
        d = voice(tid, vkey, text, model)
        flag = '  LONG' if d > t1 - t0 + .05 else ''
        print(f'{tid}: {d:.2f}s in a {t1 - t0:.2f}s window{flag}  {text}', flush=True)


if __name__ == '__main__':
    main()
