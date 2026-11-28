"""Grade, lay the dialogue panel in, and encode tutorial Scenes 7-8:

  python anim/encode_j78.py f|m            -> anim/tutorial_scene78_<who>.mp4
  python anim/encode_j78.py --test 110.0   -> one composited still (stills_j78/panel_test.png)

The picture: frames_j78/<who>/ (overlook3d.py), the same bloom and fades as Scene 1.
The panel: from the cane tap Jasper talks from a dialogue panel like the game's own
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


_cache = {}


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
          '[v][md]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]')
    return ['-i', voice, '-stream_loop', '-1', '-i', music, '-filter_complex', fx, '-map', '0:v', '-map', '[a]',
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
            p.stdin.write(draw_panel(grade(cv2.imread(name), t), f, t).tobytes())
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
