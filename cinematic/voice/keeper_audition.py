"""Voice auditions for the keeper of the vault: the same lines in each voice, level-matched, cut into three clips each.
  python keeper_audition.py [name]      takes already made are kept (delete one to redo it)"""
import base64, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from voices import api
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'keeper_audition'); os.makedirs(OUT, exist_ok=True)
VOICES = [('kassandra', 'KFcKSkKkWqMVhCbLkuvh'), ('tessa', 'USEQXnsXRJlw2k9LUzG4'), ('blue', 'YGWwh1G8pUwWmJyCCpma'),
          ('eldrin', 'LvmvHEBEmMJBJw9UuhwO'), ('beezle', 'BBfN7Spa3cqLPH1xAS22'), ('mossbeard', 'bFrjFL4nlpeYNwNRhXxq')]
PARTS = ["[calm, dry, from the shadows] The vault is closed. [long pause] ...I have been standing here longer than the door.",
         "[warm, wondering, telling an old story] Ah. The Atlas. It is the first record of anatomy ever made. Before there were hospitals, before there were schools, somebody looked at the human body... and began to write it down. [reverent] Every bone. Every muscle. Every nerve. Each detail, just as it was recorded in the earliest days of history.",
         "[polite, suddenly guarded, very still] I am afraid... I do not know what you mean."]
def take(v):
    k, vid = v; res = []
    for i, t in enumerate(PARTS):
        raw, mp3 = os.path.join(OUT, f'{k}_{i}_raw.mp3'), os.path.join(OUT, f'{k}_{i}.mp3')
        if not os.path.exists(raw):
            d = json.loads(api(f'/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128', {'text': t, 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.0, 'similarity_boost': .8}}))
            open(raw, 'wb').write(base64.b64decode(d['audio_base64']))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-18:TP=-1.5', '-ar', '44100', '-b:a', '96k', mp3], check=True)
        r = subprocess.run(['ffmpeg', '-hide_banner', '-i', mp3, '-af', 'silencedetect=n=-45dB:d=2,volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
        res.append(' '.join(x.split(']')[-1].strip()[:34] for x in r.splitlines() if any(q in x for q in ('Duration', 'max_volume', 'silence_duration'))))
    return k, res
def safe(v):
    try: return take(v)
    except Exception as e: return v[0], 'FAILED', getattr(e, 'code', ''), (e.read()[:300] if hasattr(e, 'read') else str(e)[:300])
if __name__ == '__main__':
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(safe, [v for v in VOICES if len(sys.argv) < 2 or v[0] in sys.argv[1:]]): print(*r, flush=True)
