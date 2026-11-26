"""Grade and encode the smooth-3D film: python anim/encode3d.py f|m [frames dir, default frames3d]

Adds soft bloom and the fades from cinematic.py, then writes
anim/theft_of_the_atlas_<who>.mp4 at 720p, sized for the game (<20 MB).
"""
import ast, glob, os, subprocess, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'lib'))
import timeline as TL  # noqa: E402  the voiced film's clock
FPS, KBPS = 24, 900
src = open(os.path.join(HERE, 'cinematic.py'), encoding='utf-8').read()
FADES = ast.literal_eval(src.split('FADES = ', 1)[1].split('\n\n', 1)[0].replace('\n', ' ').strip())


def fade(t):
    mul, white = 1.0, 0.0
    for t0, t1, kind in FADES:
        if t0 <= t <= t1:
            k = (t - t0) / (t1 - t0)
            if kind == 'in':
                mul = min(mul, k)
            elif kind == 'out':
                mul = min(mul, 1 - k)
            elif kind == 'dip':
                mul = min(mul, abs(1 - 2 * k))
            elif kind == 'flash':
                white = max(white, 1 - abs(1 - 2 * k))
    return mul, white


def grade(img, t):
    f = img.astype(np.float32) / 255
    bright = np.maximum(f - .72, 0) / .28
    small = cv2.resize(bright, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    glow = cv2.GaussianBlur(small, (0, 0), 3.2) * .55 + cv2.GaussianBlur(small, (0, 0), 11) * .4
    f = 1 - (1 - f) * (1 - cv2.resize(glow, (f.shape[1], f.shape[0]), interpolation=cv2.INTER_LINEAR).clip(0, 1))
    mul, white = fade(TL.old_of(t))                  # fades are written on the action's clock
    f = f * mul + white * (1 - f * mul) * .85
    return (f.clip(0, 1) * 255).astype(np.uint8)


def main(who, src_dir='frames3d'):
    frames = sorted(glob.glob(os.path.join(HERE, src_dir, who, 'f*.png')))
    out = os.path.join(HERE, f'theft_of_the_atlas_{who}.mp4')
    voice = os.path.join(HERE, '..', 'voice', 'out', f'voice_{who}.wav')
    for n in (1, 2):
        audio = ['-i', voice, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '112k', '-shortest'] if n == 2 and os.path.exists(voice) else ['-an']
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1280x720', '-r', str(FPS), '-i', '-',
               *audio, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{KBPS}k', '-pix_fmt', 'yuv420p', '-pass', str(n),
               '-passlogfile', os.path.join(HERE, 'x264_' + who), '-movflags', '+faststart']
        p = subprocess.Popen(cmd + (['-f', 'null', 'NUL'] if n == 1 else [out]), stdin=subprocess.PIPE)
        for i, name in enumerate(frames):
            p.stdin.write(grade(cv2.imread(name), int(os.path.basename(name)[1:5]) / FPS).tobytes())
        p.stdin.close()
        p.wait()
    print(out, round(os.path.getsize(out) / 1048576, 1), 'MB', len(frames), 'frames')


main(*sys.argv[1:3])
