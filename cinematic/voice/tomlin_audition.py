"""Voice auditions for Major Tomlin: the same read in each voice, level-matched, on one page to compare them.
  python tomlin_audition.py [name]      takes already made are kept (delete one to redo it)"""
import base64, html, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from voices import api
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tomlin_audition'); os.makedirs(OUT, exist_ok=True)
VOICES = [('edward', 'zYcjlYFOd3taleS0gkk3', 'Edward', 'American. Smug, charming, loves the sound of his own voice'),
          ('cormac', 'tEo3d4j7gzVojBL5Z4Pt', 'Cormac', 'Irish. Rugged, roguish storyteller'),
          ('jerry', 'TxWZERZ5Hc6h9dGxVmXa', 'Jerry B.', 'American. Gruff, gritty military commander'),
          ('maestro', '2HYv5wrB9hqyaHpzRNbH', 'Surrealist Maestro', 'Spanish. Grand, dramatic showman'),
          ('philip', 'exurTFaGNF2gnRcPNH8I', 'Philip', 'American. Deep, slow, quiet authority')]
PARTS = [('Amused', "[amused, confident] Well, well... Katrina. [chuckles] I was told you'd be taller. Major Tomlin. Do try to keep up."),
         ('Thoughtful', "[thoughtful, curious] More than six hundred muscles in that body of yours... and not one of them knows what's coming. Fascinating."),
         ('Commanding', "[commanding, shouting] Welcome to Muscle Mayhem! On your feet! [low, menacing] Contract. Relax. Repeat. And you don't stop... until I say stop.")]
def take(v):
    k, vid, *_ = v; raw, mp3 = os.path.join(OUT, k + '_raw.mp3'), os.path.join(OUT, k + '.mp3')
    if not os.path.exists(raw):
        d = json.loads(api(f'/v1/text-to-speech/{vid}/with-timestamps?output_format=mp3_44100_128', {'text': '\n\n'.join(t for _, t in PARTS), 'model_id': 'eleven_v3', 'voice_settings': {'stability': 0.0, 'similarity_boost': .8}}))
        open(raw, 'wb').write(base64.b64decode(d['audio_base64']))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'loudnorm=I=-18:TP=-1.5', '-ar', '44100', '-b:a', '128k', mp3], check=True)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', mp3, '-af', 'silencedetect=n=-45dB:d=1.5,volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return k, [x.strip() for x in r.splitlines() if any(t in x for t in ('Duration', 'mean_volume', 'max_volume', 'silence_duration'))]
if __name__ == '__main__':
    todo = [v for v in VOICES if len(sys.argv) < 2 or v[0] in sys.argv[1:]]
    def safe(v):
        try: return take(v)
        except Exception as e: return v[0], 'FAILED', type(e).__name__, getattr(e, 'code', ''), (e.read()[:300] if hasattr(e, 'read') else str(e)[:300])
    with ThreadPoolExecutor(2) as ex: [print(*r, flush=True) for r in ex.map(safe, todo)]
    b64 = lambda p: base64.b64encode(open(p, 'rb').read()).decode(); strip = lambda t: __import__('re').sub(r'\[[^\]]*\]\s*', '', t)
    pic = os.path.join(OUT, '..', '..', 'tripo', 'major_tomlin', 'portrait.jpg')
    cards = ''.join(f'<section><h2>{html.escape(n)}</h2><p>{html.escape(d)}</p><audio controls preload="metadata" src="data:audio/mpeg;base64,{b64(os.path.join(OUT, k + ".mp3"))}"></audio></section>' for k, _, n, d in VOICES if os.path.exists(os.path.join(OUT, k + '.mp3')))
    open(os.path.join(OUT, 'auditions.html'), 'w', encoding='utf-8').write(f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Major Tomlin auditions</title><style>
body{{margin:0;background:#1d1720;color:#f3e9dc;font:16px/1.5 Georgia,serif}}main{{max-width:900px;margin:auto;padding:28px 20px;display:grid;grid-template-columns:260px 1fr;gap:28px}}img{{width:100%;border-radius:6px}}h1{{margin:0 0 4px;font-size:28px}}h2{{margin:0;font-size:20px;color:#ff8c80}}section{{border-top:1px solid #4b3a45;padding:14px 0}}p{{margin:2px 0 8px}}audio{{width:100%}}aside p{{font-size:14px;color:#cdbfb6}}b{{color:#f3e9dc}}@media(max-width:640px){{main{{grid-template-columns:1fr}}aside img{{max-width:220px}}}}</style>
<main><aside><img alt="Major Tomlin with his arms crossed" src="data:image/jpeg;base64,{b64(pic)}">{''.join(f"<p><b>{a}:</b> {html.escape(strip(t))}</p>" for a, t in PARTS)}</aside><div><h1>Major Tomlin: auditions</h1><p>Same lines, same loudness, five voices.</p>{cards}</div></main>
<script>const a=[...document.querySelectorAll('audio')];a.forEach(x=>x.onplay=()=>a.forEach(y=>y!==x&&y.pause()))</script></html>''')
