"""Music for Fossil Falls 1-1 to 1-9, the two halves of the 1-10 boss fight (skull, marrow) and the World 2 tutorial (muscle), made with Eleven Music and turned into seamless loops.

  python level_music.py            makes any missing track (music_out/lv_*.mp3), then all the loops
  python level_music.py falls             builds that loop again
  python level_music.py --redo falls      makes a new track first

Writes assets/audio/music_<level theme>.mp3: trailing silence trimmed, the tail crossfaded into the
head, and all set to the same loudness. The game plays them by level theme (MUS.track in game.html).
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from voices import api

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'music_out')
AUDIO = os.path.join(HERE, '..', '..', 'assets', 'audio')
SR, XF, LUFS, MS = 44100, 3.0, -17, 110000
COMMON = ('Instrumental only, no vocals. Background music for a retro side-scrolling platform game: a clear, memorable '
          'original melody, a steady tempo and even energy from the first second to the last, so it can loop. '
          'No long intro, no slow ending, no fade out.')
BRIEF = {
    'jungle': 'An upbeat, adventurous jungle groove for the first level of a game about exploring an island of fossils. '
              'Marimba and kalimba carry a bouncy, catchy tune over hand drums, shakers, wooden percussion and a warm '
              'plucked bass, with playful pan flute answers and light 16-bit style synth touches. Sunny, curious, a '
              'little mischievous. Major key, about 112 BPM. ' + COMMON,
    'falls': 'Flowing, uplifting music for a level set in a waterfall gorge. Rippling harp and glassy electric piano '
             'arpeggios fall like water under a soaring wooden flute melody, with soft strings, airy synth pads, a '
             'round bass and light, steady hand percussion. Fresh, spacious, full of wonder, but still moving '
             'forward. About 100 BPM. ' + COMMON,
    'cave': 'Mysterious, atmospheric music for a level set in dark caves full of crystals and giant fossils. A sneaky '
            'pizzicato and bass clarinet groove, echoing marimba and xylophone like rattling bones, shimmering '
            'celesta and glass bells, deep warm synth bass and soft, sparse percussion with cavernous reverb. '
            'Intriguing and a little spooky but friendly, never frightening. Minor key, about 92 BPM. ' + COMMON,
    'spine': 'Bold, breezy adventure music for a level where the hero runs along the giant fossil backbone of an island, '
             'high above the jungle at sunset. A galloping acoustic guitar and marimba rhythm, a heroic whistled and '
             'pan flute tune, bouncy plucked bass, hand claps, light frame drums and warm strings. Open-air, '
             'confident, playful. Major key with a folk flavour, about 120 BPM. ' + COMMON,
    'peaks': 'Uplifting climbing music for a level where the hero scales mountains shaped like giant finger bones above '
             'the clouds. A steadily rising xylophone and harp figure, a bright ocarina and wooden flute melody, '
             'plucked strings, soft choir-like synth pads, a light snare and shaker pulse. Airy, determined and '
             'hopeful, a sense of height and thin cold air. Major key, about 108 BPM. ' + COMMON,
    'ribs': 'Exciting, rumbling music for the final level of the world, set inside the vast ribcage of a giant skeleton. '
            'A deep heartbeat-like drum pulse, driving tribal toms, rattling bone xylophone and marimba riffs, low '
            'brass stabs, a daring string melody and gritty 16-bit synth bass. Tense, energetic and fun, never '
            'frightening. Minor key, about 132 BPM. ' + COMMON,
    'skull': 'Agile, cocky boss battle music for a duel with a tough, charming cowgirl guardian inside a giant fossil skull. '
             'A fast twangy baritone guitar riff, galloping hand drums and stomps, handclaps, rattling bone xylophone, sharp '
             'plucked bass and gritty 16-bit synth stabs. Playful but serious, punchy, always pushing forward. '
             'Minor key, about 144 BPM. ' + COMMON,
    'marrow': 'Huge, dramatic boss battle music for a fight against a towering avatar made of the bones of an island. '
              'Pounding taiko and tom drums, low growling brass, urgent string ostinato, a dark wordless choir, rattling '
              'bone percussion and distorted 16-bit synth bass under a bold heroic melody. Epic and desperate with a hint '
              'of sorrow, never horror. Minor key, about 150 BPM. ' + COMMON,
    'muscle': 'Bouncy, whimsical adventure music for a friendly tutorial level set in a living landscape of giant muscles and '
              'tendons. Marimba and kalimba carry a proud, playful tune over an elastic plucked double bass, brushed hand '
              'percussion, woodblocks and springy tuned drums, with airy fantasy flutes, a friendly clarinet and warm horns '
              'answering. Curious, sunny and encouraging, with room for dialogue. G major, about 108 BPM. No heartbeat sound. ' + COMMON,
    'dental': 'Cheeky, sparkling music for a level set inside the open mouth of a friendly fossil giant, all white teeth and '
              'springy pink gums. A clicking, chattering woodblock and castanet groove like teeth tapping, bright xylophone and '
              'toy piano carrying a cheerful, catchy tune, bouncy tuba and plucked bass, muted trumpet answers, finger snaps and '
              'light 16-bit synth twinkles like a polished smile. Funny, clean and bubbly. Major key with a swing feel, about '
              '118 BPM. No drill sounds. ' + COMMON,
    'pelvis': 'Swinging, exploratory adventure music for a level set in a vast sunlit basin of giant fossil bone with a turquoise '
              'lagoon at the bottom and great ball-and-socket joints that turn like slow clockwork. A rolling, hip-swaying latin '
              'groove of congas, bongos, guiro and claves, a warm upright bass, a bright marimba and vibraphone tune, breathy '
              'flute answers and mellow muted brass, with light 16-bit synth sparkle and a wooden ratchet click now and then. '
              'Curious, grand and playful. Dorian mode, about 104 BPM. No heartbeat sound. ' + COMMON,
    'femur': 'Breathless, thrilling chase music for a level where the hero sprints across a colossal fossil thigh bone that bridges an '
             'enormous sunset canyon while it crumbles away behind them. Racing sixteenth-note marimba and acoustic guitar, galloping '
             'hand drums and toms, clacking bones and shakers, an urgent string ostinato, a soaring brass and wooden flute hero '
             'melody and punchy 16-bit synth bass. Daring, joyful and headlong, never frightening. Minor key with bright major '
             'lifts, about 156 BPM. No heartbeat sound. ' + COMMON,
    # 1-10 Foramen Fortress
    'foramen': 'A mysterious, clever puzzle-adventure theme for exploring a vast ancient fortress built inside the giant skull of a sleeping '
               'titan, with secret passages behind every opening. Pizzicato strings and bass clarinet trading a sly, memorable question-and-answer '
               'melody, celesta and glass bells echoing far away in a huge stone hall, bone xylophone and wood-block ticking pattern, '
               'low wordless male choir swells, soft hand drums, hammered dulcimer and warm 16-bit synth bass. Curious, grand and a little '
               'spooky in a playful way, building towards triumph, never frightening. Minor key with a bright lift in the second half, '
               'about 108 BPM. No heartbeat sound. ' + COMMON,
    # 2-1 Rotator Cuff Chaos
    'cuff': 'Big, bouncy, swinging adventure music for a platform level built around gigantic turning wheels and living, springy muscles in a warm '
            'fantasy canyon. A cheeky clarinet and trombone melody that seems to swing round and round, elastic slide bass, marimba, clockwork '
            'percussion, brushed drums, hand claps and rubbery plucked strings, with punchy 16-bit synth touches. Playful, strong and a little '
            'chaotic, always moving. Major key with a swung groove, about 116 BPM. No heartbeat sound. ' + COMMON,
    'abwall': 'Sneaky, curious, groovy music for a platform maze level inside a gigantic wall made of layers of woven, living muscle fibres. A low, prowling '
              'bass clarinet and plucked double bass groove, muted vibraphone, layered interlocking marimba patterns that weave across each other, soft '
              'finger clicks, brushed drums, warm analogue synth pads and small bright 16-bit synth surprises, as if discovering a hidden door. Mysterious '
              'but warm, playful and moving. Minor key with a jazzy feel, about 108 BPM. No heartbeat sound. ' + COMMON,
    'thigh': 'Stomping, rootsy, good-humoured work-song groove for a platform level in a gigantic stone quarry. Heavy four-on-the-floor stomps and claps, pickaxe and anvil hits on the beat, resonator slide guitar riff, '
             'upright bass, tuba, handclaps and a cheeky clarinet melody. Major key, about 116 BPM. Confident, playful, driving, warm. No heartbeat sound. ' + COMMON,
    'calf': 'Exhilarating, soaring, springy adventure music for a platform level where the hero is catapulted across a vast misty canyon between two gigantic towers. Bouncing pizzicato strings and plucked elastic bass '
            'that wind up like a stretched spring and then release into a wide, joyful flying melody for French horns, flute and violins, galloping hand drums, timpani swells, bright glockenspiel, twanging jaw harp, light 16-bit synth arpeggios. '
            'Playful, breezy, thrilling, full of air. Major key, about 126 BPM. No heartbeat sound. ' + COMMON,
    'citadel': 'Grand, clever, menacing but playful march for the last level of a world, set inside a proud military surgeon’s enormous fortress full of gigantic living machinery. Crisp snare drum march, pistons, ratchets and clockwork '
               'percussion, low brass and bassoon stepping theme with a smug swagger, tense staccato strings, church-like organ pads, metallic marimba, a heroic counter-melody for clarinet and trumpet that keeps breaking through, gritty 16-bit synth bass. '
               'Commanding, driving, witty, never horror. Minor key, about 120 BPM. No heartbeat sound. ' + COMMON,
    'arm': 'Strutting, funky, good-humoured workout music for a platform level on a boulevard of gigantic flexing arms. Fat slap bass and baritone sax riff, '
           'punchy horn stabs, handclaps, tight funk drums, wah guitar, marimba runs and small bright 16-bit synth licks, with a cheerful hook that rises '
           'like an arm curling a weight. Confident, bouncy, never aggressive. Major key, about 112 BPM. No heartbeat sound. ' + COMMON,
    # the Wild Warden, the secret boss after 1-10, and his Twelve Pathways
    'warden': 'Mischievous, lightning-quick boss battle music for a duel with a cocky little squirrel guardian in a burrow full of roots and '
              'acorns. Scampering pizzicato strings and mandolin, a cheeky tin whistle and clarinet melody, hand drums, bodhran and wooden '
              'clicks, plucked bass, sudden playful stops and swirling runs, with punchy 16-bit synth stabs. Comic but truly competitive, always '
              'darting forward. Minor key folk feel, about 152 BPM. No heartbeat sound. ' + COMMON,
    'pathways': 'Awe-inspiring final phase boss music: an ancient woodland magic wakes as twelve glowing rings of cyan light appear in a dark burrow. '
                'Driving frame drums and taiko, shimmering hammered dulcimer and glass arpeggios like sparks along nerves, a bold tin whistle and '
                'string melody, a wordless choir swelling underneath, deep synth bass and bright 16-bit leads. Magical, urgent and grand, never '
                'horror. Minor key, about 152 BPM. No heartbeat sound. ' + COMMON,
    'plexus': 'Solemn, hypnotic boss battle music for a duel with an ancient weaver made of nerve threads, in a great hall that is a loom. '
              'Interlocking hammered dulcimer, marimba and harp patterns that weave over and under each other like threads, deep frame drums and '
              'wooden loom clacks keeping strict time, low strings, a noble cello and duduk melody, punchy 16-bit synth bass and arpeggios. '
              'Graceful, patient, relentless and proud, never cruel. Minor key, about 132 BPM. No heartbeat sound. ' + COMMON,
    'weave': 'Majestic final phase boss music: a giant loom of light lowers four glowing nerve cords, gold and silver blue. The interlocking dulcimer '
             'and harp pattern doubles in density over taiko, soaring strings, wordless choir and a bold cello melody, with bright 16-bit leads and '
             'sparkling glass runs racing up like impulses along a nerve. Tense, beautiful and grand, never horror. Minor key, about 144 BPM. '
             'No heartbeat sound. ' + COMMON,
}


def make(k):
    path = os.path.join(OUT, f'lv_{k}.mp3')
    if os.path.exists(path) and not ('--redo' in sys.argv and k in sys.argv):
        return
    audio = api('/v1/music?output_format=mp3_44100_128',
                {'prompt': BRIEF[k], 'music_length_ms': MS, 'model_id': 'music_v1', 'force_instrumental': True},
                accept='audio/mpeg')
    with open(path, 'wb') as f:
        f.write(audio)
    print(k, len(audio) // 1024, 'KB', flush=True)


def loudness(args, data=None):
    e = subprocess.run(['ffmpeg', '-hide_banner', *args, '-af', 'ebur128', '-f', 'null', '-'], input=data, capture_output=True).stderr.decode(errors='ignore')
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', e)[-1])


def features(x):
    """Log band energies every 10 ms, less their slow average: shows the beats and the harmony."""
    h, n = SR // 100, 4096
    m = np.pad(x.mean(1), (n // 2, n))
    f = np.arange(n // 2 + 1) * SR / n
    edge = np.geomspace(60, 8000, 49)
    band = [np.where((f >= lo) & (f < hi))[0] for lo, hi in zip(edge, edge[1:])]
    out = []
    for i in range(0, len(x) - h, h):
        p = np.abs(np.fft.rfft(m[i:i + n] * np.hanning(n))) ** 2
        out.append([np.log10(p[j].mean() + 1e-3) if len(j) else 0 for j in band])
    out = np.array(out)
    return out - out.mean(0)


def best_loop(x, n):
    """Where to start and how long to run (at least 60 s) so that the far end sounds most like the start: beats and
    chords then line up in the crossfade."""
    f = features(x)
    g = f / np.sqrt((f * f).sum(1, keepdims=True) + 1e-9)
    w, best = n * 100 // SR + 100, (-9, 0, 0)
    for lag in range(6000, len(g) - w - 1):
        s = (g[:len(g) - lag] * g[lag:]).sum(1)
        c = np.convolve(s, np.ones(w) / w, 'valid')
        i = int(c.argmax())
        best = max(best, (c[i] + .0004 * lag / 100, i, lag))        # a slight preference for longer
    at, lag = best[1] * SR // 100, best[2] * SR // 100
    m = x.mean(1)                                                   # then to the sample, within 12 ms
    d = np.arange(lag - 530, min(len(m) - at - n, lag + 530))
    e = [float(m[at + i:at + i + n:3] @ m[at:at + n:3]) for i in d]
    return at, int(d[int(np.argmax(e))]), best[0]


def loop(k):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', os.path.join(OUT, f'lv_{k}.mp3'), '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'])
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    w = SR // 4
    r = np.sqrt((x[:len(x) // w * w] ** 2).reshape(-1, w * 2).mean(1))
    loud = np.where(r > np.median(r) * .35)[0]                      # cut a quiet lead-in or a dying ending
    x = x[loud[0] * w:(loud[-1] + 1) * w]
    n = int(XF * SR)
    at, size, match = best_loop(x, n)
    x = x[at:]
    t = np.linspace(0, np.pi / 2, n, dtype=np.float32)[:, None]
    y = x[n:size + n].copy()
    y[-n:] = x[size:size + n] * np.cos(t) ** 2 + x[:n] * np.sin(t) ** 2
    fmt = ['-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-']
    y *= 10 ** ((LUFS - loudness(fmt, y.tobytes())) / 20)
    y = np.tanh(y / .95) * .95 if np.abs(y).max() > .95 else y
    pad = int(.2 * SR)                                              # overlap both ends, so the player can loop anywhere inside it
    path = os.path.join(AUDIO, f'music_{k}.mp3')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *fmt, '-c:a', 'libmp3lame', '-b:a', '96k', path],
                   input=np.concatenate([y[-pad:], y, y[:pad]]).astype(np.float32).tobytes(), check=True)
    print(f'{k}: from {at / SR:.1f} s, loop {size / SR:.2f} s, match {match:.2f}, {loudness(["-i", path])} LUFS, {os.path.getsize(path) // 1024} KB', flush=True)
    return k, round(size / SR, 6)


if __name__ == '__main__':
    with ThreadPoolExecutor(2) as p:                                # the plan allows two requests at once
        list(p.map(make, BRIEF))
    with ThreadPoolExecutor(3) as p:
        path = os.path.join(AUDIO, 'music.json')
        sizes = json.load(open(path)) if os.path.exists(path) else {}
        sizes.update(p.map(loop, [k for k in BRIEF if k not in sizes or k in sys.argv]))     # finished loops are left alone
    with open(path, 'w') as out:       # exact loop lengths, in seconds
        json.dump(sizes, out)
