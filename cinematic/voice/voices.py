"""Lists the ElevenLabs voices on the account (name and id). The key is read from
anatomy-kong/.elevenlabs_key and never printed."""
import json
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def key():
    with open(os.path.join(ROOT, '.elevenlabs_key'), encoding='utf-8-sig') as f:
        return f.read().strip()


def api(path, body=None, accept='application/json'):
    req = urllib.request.Request('https://api.elevenlabs.io' + path,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={'xi-api-key': key(), 'Content-Type': 'application/json', 'Accept': accept})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


if __name__ == '__main__':
    data = json.loads(api('/v2/voices?page_size=100'))
    for v in data.get('voices', []):
        print(v['voice_id'], '|', v['name'], '|', v.get('category'))
