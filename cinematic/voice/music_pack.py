"""Puts the chosen background music (music.py -> music_out/) under Jasper's scene and the tutorial.

  python music_pack.py [key]         key defaults to c_tiptoe

  ../anim/tutorial_scene1_<g>.mp4    the picture is copied as is; the sound is rebuilt from the voice
                                     track (jasper_out/voice_j1_<g>.wav) with the music low underneath,
                                     dipping further while anyone speaks
  ../../assets/audio/tut_music.mp3   the same track made into a seamless loop for the tutorial level
                                     (its tail is crossfaded into its head); the game plays it quietly
"""
import os
import shutil
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ANIM = os.path.join(HERE, '..', 'anim')
AUDIO = os.path.join(HERE, '..', '..', 'assets', 'audio')
MUSIC_DB = -12          # under the film's voices, before the dip
XF = 4.0                # loop crossfade, seconds
SR = 44100


def ff(*args):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *args], check=True)


def films(music):
    for g in 'fm':
        film = os.path.join(ANIM, f'tutorial_scene1_{g}.mp4')
        voice = os.path.join(HERE, 'jasper_out', f'voice_j1_{g}.wav')
        length = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                                                '-of', 'csv=p=0', film]).decode())
        tmp = film[:-4] + '_mus.mp4'
        fx = (f'[2:a]aresample=48000,volume={MUSIC_DB}dB,afade=t=in:d=2.5,'
              f'afade=t=out:st={length - 2.5:.2f}:d=2.5[m];'
              '[1:a]aresample=48000,asplit=2[v][sc];'
              '[m][sc]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=700[md];'
              '[v][md]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]')
        ff('-i', film, '-i', voice, '-i', music, '-filter_complex', fx, '-map', '0:v', '-map', '[a]',
           '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-t', f'{length:.3f}', '-movflags', '+faststart', tmp)
        shutil.move(tmp, film)
        print(film, round(os.path.getsize(film) / 1048576, 1), 'MB')


def loop(music):
    raw = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', music, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'])
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).copy()
    n = int(XF * SR)
    w = np.linspace(0, 1, n, dtype=np.float32)[:, None]
    w = np.sin(w * np.pi / 2) ** 2                   # equal-power-ish
    y = x[n:].copy()
    y[-n:] = x[-n:] * (1 - w) + x[:n] * w           # the end of y runs straight on into y's start (x[n])
    path = os.path.join(AUDIO, 'tut_music.mp3')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-',
                          '-c:a', 'libmp3lame', '-b:a', '96k', path], stdin=subprocess.PIPE)
    p.communicate(y.astype(np.float32).tobytes())
    print(path, round(len(y) / SR, 2), 's', os.path.getsize(path) // 1024, 'KB')


def main():
    key = sys.argv[1] if len(sys.argv) > 1 else 'c_tiptoe'
    music = os.path.join(HERE, 'music_out', key + '.mp3')
    films(music)
    loop(music)


if __name__ == '__main__':
    main()
