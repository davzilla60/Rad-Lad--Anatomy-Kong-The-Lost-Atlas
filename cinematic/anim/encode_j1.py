"""Grade and encode tutorial Scene 1: python anim/encode_j1.py f|m [frames dir, default frames_j1]

Bloom as encode3d.py, the scene's own fades (jasper3d.FADES), the voice track from
voice/jasper_out/voice_j1_<who>.wav. Writes anim/tutorial_scene1_<who>.mp4 (<20 MB).
"""
import glob, json, os, subprocess, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
FPS, KBPS = 24, 1100
with open(os.path.join(HERE, '..', 'voice', 'jasper_schedule.json'), encoding='utf-8') as f:
    LENGTH = json.load(f)['length']
FADES = [(0.0, 1.4, 'in'), (LENGTH - 1.2, LENGTH, 'out')]      # as jasper3d.FADES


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


def main(who, src_dir='frames_j1'):
    frames = sorted(glob.glob(os.path.join(HERE, src_dir, who, 'f*.png')))
    out = os.path.join(HERE, f'tutorial_scene1_{who}.mp4')
    voice = os.path.join(HERE, '..', 'voice', 'jasper_out', f'voice_j1_{who}.wav')
    for n in (1, 2):
        audio = ['-i', voice, '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '112k', '-shortest'] if n == 2 else ['-an']
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1280x720', '-r', str(FPS), '-i', '-',
               *audio, '-c:v', 'libx264', '-preset', 'slow', '-b:v', f'{KBPS}k', '-pix_fmt', 'yuv420p', '-pass', str(n),
               '-passlogfile', os.path.join(HERE, 'x264_j1' + who), '-movflags', '+faststart']
        p = subprocess.Popen(cmd + (['-f', 'null', 'NUL'] if n == 1 else [out]), stdin=subprocess.PIPE)
        for name in frames:
            p.stdin.write(grade(cv2.imread(name), int(os.path.basename(name)[1:5]) / FPS).tobytes())
        p.stdin.close()
        p.wait()
    print(out, round(os.path.getsize(out) / 1048576, 1), 'MB', len(frames), 'frames')


main(*sys.argv[1:3])
