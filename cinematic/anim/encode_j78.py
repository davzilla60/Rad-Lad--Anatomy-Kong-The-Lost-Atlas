"""Grade, lay the dialogue panel in, and encode tutorial Scenes 7-8:

  python anim/encode_j78.py f|m            -> anim/tutorial_scene78_<who>.mp4
  python anim/encode_j78.py --test 110.0   -> one composited still (stills_j78/panel_test.png)

The picture: frames_j78/<who>/ (overlook3d.py), the same bloom and fades as Scene 1.
The trick: he strikes the ground and dissolves, boots first, into gold dust: frames_j78/ (with
him) wipes into frames_j78_gone/ (without him), with a stick knock and a small chime.
The panel: from the cut to her Jasper talks from a dialogue panel like the game's own
(the purple-framed box, his name tag, the line typing out in pixel letters), sliding
up from the bottom edge, his portrait on the left from frames_j78p/ (the portrait pass,
animated: talking, blinking, leaning in, the wink), then sliding back down.
The sound: voice/jasper_out/voice_j78_<who>.wav with the tutorial's music loop
(assets/audio/tut_music.mp3) low underneath, dipping while anyone speaks.
"""
import glob
import json
import math
import os
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..', '..')
FPS, KBPS = 24, 900                     # jsDelivr serves files up to 20 MB
W, H = 1280, 720
with open(os.path.join(HERE, '..', 'voice', 'jasper78_schedule.json'), encoding='utf-8') as f:
    SCHED = json.load(f)
LENGTH, B = SCHED['length'], SCHED['beats']
ROWS = SCHED['lines']
FADES = [(0.0, 1.4, 'in'), (LENGTH - 1.2, LENGTH, 'out')]
MUSIC_DB = -12

# the game's dialogue box (game.html .dlg): colours
PANEL_BG = (18, 13, 28, 245)
FRAME, INNER = (106, 74, 154, 255), (42, 28, 64, 255)
INK, NAME_COL, NAME_BG = (244, 238, 224, 255), (244, 213, 154, 255), (42, 28, 64, 255)
PORT_BG = (15, 11, 24, 255)
PX = 2                                    # letters drawn small, then doubled: pixel letters
FONT = next((p for p in (r'C:\Windows\Fonts\seguisb.ttf', r'C:\Windows\Fonts\segoeuib.ttf', r'C:\Windows\Fonts\arialbd.ttf')
             if os.path.exists(p)), None)
# geometry
PW, PH = 1150, 196
PX0 = (W - PW) // 2
PY0 = H - PH - 20
PORT = 164


_cache = {}


def fade(t):
    mul = 1.0
    for t0, t1, kind in FADES:
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0)
            mul = min(mul, k if kind == 'in' else 1 - k)
    return mul


def grade(img, t):
    f = img.astype(np.float32) / 255
    bright = np.maximum(f - .72, 0) / .28
    small = cv2.resize(bright, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    glow = cv2.GaussianBlur(small, (0, 0), 3.2) * .55 + cv2.GaussianBlur(small, (0, 0), 11) * .4
    f = 1 - (1 - f) * (1 - cv2.resize(glow, (f.shape[1], f.shape[0]), interpolation=cv2.INTER_LINEAR).clip(0, 1))
    f = f * fade(t)
    return (f.clip(0, 1) * 255).astype(np.uint8)


# ------------------------------------------------------------------ the vanish
TAP = B['tap']
VANISH = (TAP + .10, TAP + 1.0)                 # as overlook3d.py
N_DUST = 420


def noise():
    if 'noise' not in _cache:
        rng = np.random.default_rng(7)
        n = np.zeros((H, W), np.float32)
        for cells, w in ((18, .45), (45, .35), (120, .2)):
            g = rng.random((cells * H // W + 2, cells + 2)).astype(np.float32)
            n += w * cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC)
        _cache['noise'] = (n - n.min()) / (n.max() - n.min())
    return _cache['noise']


def vanish(img, f, t, who):
    """Wipe from the frame with him to the frame without, a gold edge climbing him, dust rising."""
    p = os.path.join(HERE, 'frames_j78_gone', who, f'f{f:04d}.png')
    if t < VANISH[0] or not os.path.exists(p):
        return img
    gone = cv2.imread(p)
    x0, y0, x1, y1, tx, ty = json.load(open(p[:-4] + '.json'))
    k = (t - VANISH[0]) / (VANISH[1] - VANISH[0])
    a, b = img.astype(np.float32), gone.astype(np.float32)
    # each pixel's moment: low on him first, broken up by noise; 0..1
    yy = np.arange(H, dtype=np.float32)[:, None]
    when = np.clip((y1 - yy) / (y1 - y0), 0, 1) * .72 + noise() * .28
    m = np.clip((min(k, 1.0) * 1.16 - .08 - when) / .035 + .5, 0, 1)
    out = a * (1 - m[..., None]) + b * m[..., None]
    if k >= 1:
        out = b
    him = np.clip((cv2.GaussianBlur(np.abs(a - b).max(2), (0, 0), 2) - 14) / 26, 0, 1)      # where he is
    him[:, :max(0, int(x0 + (x1 - x0) * .14))] = 0            # (not his shadow on the grass)
    him[:, int(x1) + 30:] = 0
    edge = np.exp(-((when - (k * 1.16 - .08)) / .028) ** 2) * him * (k < 1.05)
    glow = np.zeros((H, W), np.float32)
    # dust: born on him as the edge passes, drifting up and away, fading
    if 'dust' not in _cache:
        rng = np.random.default_rng(3)
        _cache['dust'] = rng.random((N_DUST, 7)).astype(np.float32)
    cx, w = (x0 + x1) / 2, (x1 - x0) * .30
    dust = np.zeros((H, W), np.float32)
    for u in _cache['dust']:
        birth = VANISH[0] + (VANISH[1] - VANISH[0]) * (u[0] * .72 + .28 * u[5])
        life = .45 + .75 * u[4]
        q = (t - birth) / life
        if not 0 <= q <= 1:
            continue
        x = cx + (u[1] * 2 - 1) * w + (u[2] - .5) * 130 * q + 12 * np.sin(q * 5 + u[3] * 6.3)
        y = y1 - u[0] * (y1 - y0) - (30 + 110 * u[3]) * q
        rad = (1.2 + 2.4 * u[6] ** 2) * (1 - q * .7)
        cv2.circle(dust, (int(x * 8), int(y * 8)), int(rad * 8), float((1 - q) * (.6 + .4 * np.sin(t * 30 + u[2] * 20))), -1, cv2.LINE_AA, 3)
    glow = edge * .6 + dust
    halo = cv2.GaussianBlur(glow, (0, 0), 8) * .5 + cv2.GaussianBlur(glow, (0, 0), 2.5) * .45
    gold = np.array([70, 178, 255], np.float32)                                   # BGR
    out = out + gold * np.clip(halo, 0, 1.3)[..., None] + np.array([95, 190, 235], np.float32) * np.clip(glow, 0, 1)[..., None]
    return out.clip(0, 255).astype(np.uint8)


def trick_sound():
    """The stick's knock and a small rising chime as he goes (made here, no samples)."""
    sr = 48000
    n = int(LENGTH * sr)
    x = np.zeros(n, np.float32)
    rng = np.random.default_rng(5)
    u = np.arange(int(.25 * sr)) / sr
    knock = (np.sin(2 * np.pi * (150 * u + 6 * (1 - np.exp(-u * 60)))) * np.exp(-u * 32) * .55
             + np.convolve(rng.standard_normal(len(u)), np.ones(12) / 12, 'same') * np.exp(-u * 120) * .7)
    i = int(TAP * sr)
    x[i:i + len(u)] += knock
    v = np.arange(int(1.4 * sr)) / sr
    for j, hz in enumerate((1046.5, 1318.5, 1568.0, 2093.0, 2637.0)):              # C major, going up
        i = int((VANISH[0] + .05 + j * .13) * sr)
        x[i:i + len(v)] += (np.sin(2 * np.pi * hz * v) + .3 * np.sin(2 * np.pi * hz * 2.76 * v) * np.exp(-v * 9)) * np.exp(-v * 4.2) * np.minimum(1, v / .004) * .085
    path = os.path.join(HERE, 'stills_j78', 'trick.wav')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(sr), '-ac', '1', '-i', '-', '-c:a', 'pcm_s16le', path], stdin=subprocess.PIPE)
    p.communicate(x.astype(np.float32).tobytes())
    return path


# ------------------------------------------------------------------ the panel
def pixel_text(text, size, col, max_w=None):
    """Text drawn at 1/PX size without smoothing, then scaled up: crisp pixel letters, wrapped."""
    font = ImageFont.truetype(FONT, size // PX) if FONT else ImageFont.load_default()
    lines, cur = [], ''
    for word in text.split(' '):
        trial = (cur + ' ' + word).strip()
        if max_w and font.getlength(trial) * PX > max_w and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    lh = int(size / PX * 1.3)
    w = max([int(font.getlength(l)) for l in lines] + [1]) + 2
    im = Image.new('L', (w, lh * max(1, len(lines)) + 2), 0)
    d = ImageDraw.Draw(im)
    d.fontmode = '1'
    for i, l in enumerate(lines):
        d.text((0, i * lh), l, font=font, fill=255)
    im = im.resize((im.width * PX, im.height * PX), Image.NEAREST)
    out = Image.new('RGBA', im.size, col[:3] + (0,))
    out.putalpha(im)
    return out


def panel_lines():
    return [r for r in ROWS if r['where'] == 'panel']


def panel_text_at(t):
    """The line in the panel at time t, typed as far as it has got (as the game's barks type)."""
    cur = None
    for r in panel_lines():
        if t >= r['start'] - .05:
            cur = r
    if cur is None:
        return ''
    d = cur['end'] - cur['start']
    n = math.ceil(len(cur['text']) * min(1.0, max(0.0, t - cur['start']) / max(.3, d * .85)))
    return cur['text'][:n]


def ease_out_back(k):
    c = 1.4
    return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2


def panel_offset(t):
    """Pixels the panel sits below its place: up with a little overshoot, then down."""
    up, down = B['panel_up'], B['panel_down']
    if t < up or t > down + .45:
        return None
    if t < up + .45:
        return (1 - ease_out_back((t - up) / .45)) * (PH + 40)
    if t > down:
        k = (t - down) / .45
        return k * k * (PH + 40)
    return 0.0




def panel_base():
    if 'base' in _cache:
        return _cache['base']
    im = Image.new('RGBA', (PW + 16, PH + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 14, PW + 8, PH + 14), 16, fill=(0, 0, 0, 110))            # the drop shadow
    d.rounded_rectangle((0, 0, PW, PH), 16, fill=PANEL_BG, outline=FRAME, width=6)
    d.rounded_rectangle((6, 6, PW - 6, PH - 6), 11, outline=INNER, width=4)
    px, py = 18, (PH - PORT) // 2
    d.rounded_rectangle((px - 4, py - 4, px + PORT + 4, py + PORT + 4), 10, fill=FRAME)
    d.rounded_rectangle((px, py, px + PORT, py + PORT), 8, fill=PORT_BG)
    name = pixel_text('Jasper', 26, NAME_COL)
    nx, ny = px + PORT + 26, 20
    d.rounded_rectangle((nx - 10, ny - 2, nx + name.width + 10, ny + name.height + 2), 8, fill=NAME_BG)
    im.alpha_composite(name, (nx, ny))
    _cache['base'] = im
    _cache['geo'] = (px, py, nx, ny + name.height + 14)
    return im


def portrait_at(f, t):
    p = os.path.join(HERE, 'frames_j78p', f'f{f:04d}.png')
    if not os.path.exists(p):
        return None
    im = Image.open(p).convert('RGBA')
    c = im.width / 520
    im = im.crop((int(70 * c), int(30 * c), int(450 * c), int(410 * c)))     # head and shoulders, filling the box
    pop = min(1.0, max(0.0, (t - B['panel_up'] - .25) / .3))       # the portrait pops in once the panel is up
    if t > B['panel_down']:
        pop = 1.0
    s = int(PORT * (.6 + .4 * ease_out_back(pop))) if pop > 0 else 0
    if s <= 0:
        return None
    im = im.resize((s, s), Image.LANCZOS)
    if pop < 1:
        a = im.getchannel('A').point(lambda v: int(v * pop))
        im.putalpha(a)
    return im


def draw_panel(frame_bgr, f, t):
    off = panel_offset(t)
    if off is None:
        return frame_bgr
    base = panel_base().copy()
    px, py, tx, ty = _cache['geo']
    pt = portrait_at(f, t)
    if pt is not None:
        mask = Image.new('L', (PORT, PORT), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, PORT - 1, PORT - 1), 8, fill=255)
        tile = Image.new('RGBA', (PORT, PORT), (0, 0, 0, 0))
        tile.alpha_composite(pt, ((PORT - pt.width) // 2, (PORT - pt.height) // 2))
        tile.putalpha(Image.fromarray(np.minimum(np.array(tile.getchannel('A')), np.array(mask))))
        base.alpha_composite(tile, (px, py))
    txt = panel_text_at(t)
    if txt:
        base.alpha_composite(pixel_text(txt, 30, INK, max_w=PW - tx - 34), (tx, ty))
    img = Image.fromarray(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB)).convert('RGBA')
    img.alpha_composite(base, (PX0, int(PY0 + off)))
    return cv2.cvtColor(np.array(img.convert('RGB')), cv2.COLOR_RGB2BGR)


# ------------------------------------------------------------------ encode
def audio_args(who):
    voice = os.path.join(HERE, '..', 'voice', 'jasper_out', f'voice_j78_{who}.wav')
    music = os.path.join(ROOT, 'assets', 'audio', 'tut_music.mp3')
    fx = (f'[2:a]aresample=48000,volume={MUSIC_DB}dB,afade=t=in:d=2.5,afade=t=out:st={LENGTH - 2.5:.2f}:d=2.5[m];'
          '[1:a]aresample=48000,asplit=2[v][sc];'
          '[m][sc]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=700[md];'
          '[3:a]aresample=48000,aformat=channel_layouts=stereo[tr];'
          '[v][md][tr]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.95[a]')
    return ['-i', voice, '-stream_loop', '-1', '-i', music, '-i', trick_sound(), '-filter_complex', fx, '-map', '0:v', '-map', '[a]',
            '-c:a', 'aac', '-b:a', '128k', '-t', f'{LENGTH:.3f}']


def main(who):
    frames = sorted(glob.glob(os.path.join(HERE, 'frames_j78', who, 'f*.png')))
    out = os.path.join(HERE, f'tutorial_scene78_{who}.mp4')
    for n in (1, 2):
        audio = audio_args(who) if n == 2 else ['-an']
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
               *audio, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{KBPS}k', '-pix_fmt', 'yuv420p', '-pass', str(n),
               '-passlogfile', os.path.join(HERE, 'x264_j78' + who), '-movflags', '+faststart']
        p = subprocess.Popen(cmd + (['-f', 'null', 'NUL'] if n == 1 else [out]), stdin=subprocess.PIPE)
        for name in frames:
            f = int(os.path.basename(name)[1:5])
            t = f / FPS
            p.stdin.write(draw_panel(grade(vanish(cv2.imread(name), f, t, who), t), f, t).tobytes())
        p.stdin.close()
        p.wait()
    print(out, round(os.path.getsize(out) / 1048576, 1), 'MB', len(frames), 'frames')


def test(t):
    """One composite from the stills (stills_j78/f and stills_j78/p at the same time)."""
    s = f't{t:06.2f}.png'
    img = cv2.imread(os.path.join(HERE, 'stills_j78', 'f', s))
    f = int(round(t * FPS))
    port = os.path.join(HERE, 'stills_j78', 'p', s)
    os.makedirs(os.path.join(HERE, 'frames_j78p'), exist_ok=True)
    tmp = os.path.join(HERE, 'frames_j78p', f'f{f:04d}.png')
    made = False
    if os.path.exists(port) and not os.path.exists(tmp):
        Image.open(port).save(tmp)
        made = True
    out = draw_panel(grade(img, t), f, t)
    if made:
        os.remove(tmp)
    cv2.imwrite(os.path.join(HERE, 'stills_j78', 'panel_test.png'), out)
    print('panel_test.png', t)


if __name__ == '__main__':
    if sys.argv[1] == '--test':
        test(float(sys.argv[2]))
    else:
        main(sys.argv[1])
