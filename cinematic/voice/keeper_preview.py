"""A short scene per audition voice: the Masked Archivist (behind the mask) answering Katrina. Needs keeper_audition.py run first."""
import base64, json, os, subprocess
from concurrent.futures import ThreadPoolExecutor
from voices import api
from keeper_audition import OUT, VOICES
KAT = ["[calling out] Hello? Anybody home?",
       "[startled, then recovering, businesslike] Right. So you're the keeper. I got some questions about the Atlas.",
       "[unimpressed, dry] Uh-huh. Real pretty. Now how 'bout the version that ain't for tourists?",
       "[low, serious, suspicious] Then I'll ask you plain. What else is in it? What's in there that the public don't get told about?"]
p = lambda n: os.path.join(OUT, n)
def kat(i):
    if not os.path.exists(p(f'kat_{i}.mp3')):
        d = json.loads(api('/v1/text-to-speech/sIiRahyxBt2egNH9gWXf/with-timestamps?output_format=mp3_44100_128', {'text': KAT[i], 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.0, 'similarity_boost': .8}}))
        open(p(f'kat_{i}.mp3'), 'wb').write(base64.b64decode(d['audio_base64']))
TRIM = 'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse'
MASK = 'highpass=f=70,equalizer=f=750:t=q:w=1.1:g=4,equalizer=f=4500:t=q:w=1:g=-4,lowpass=f=9500,aecho=.92:.75:9|17|31:.24|.15|.08'
GAP = [1.1, .7, .8, .9, .7, .7, 3.0]                       # silence after each clip; the last is the stare
def scene(v):
    k = v[0]; seq = [('kat_0', 0), (k + '_0_raw', 1), ('kat_1', 0), (k + '_1_raw', 1), ('kat_2', 0), (k + '_2_raw', 1), ('kat_3', 0)]
    f = ';'.join(f"[{i}:a]aresample=44100,aformat=channel_layouts=mono,{TRIM},loudnorm=I=-18:TP=-2,aresample=44100{',' + MASK if m else ''},apad=pad_dur={GAP[i]}[a{i}]" for i, (_, m) in enumerate(seq))
    f += ';' + ''.join(f'[a{i}]' for i in range(7)) + 'concat=n=7:v=0:a=1,alimiter=limit=.85[o]'
    out = p(f'preview_{k}.mp3')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *sum((['-i', p(n + '.mp3')] for n, _ in seq), []), '-filter_complex', f, '-map', '[o]', '-b:a', '128k', out], check=True)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', out, '-af', 'silencedetect=n=-45dB:d=2,volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return k, [x.split(']')[-1].strip()[:60] for x in r.splitlines() if any(q in x for q in ('Duration', 'mean_volume', 'max_volume', 'silence_end'))]
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(kat, range(4)))
        for r in ex.map(scene, VOICES): print(*r)
