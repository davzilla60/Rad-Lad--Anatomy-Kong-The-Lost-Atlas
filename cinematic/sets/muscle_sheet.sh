#!/bin/sh
# test views of the Muscle Mayhem set, tiled
cd "$(dirname "$0")/.."
"/c/Program Files/Blender Foundation/Blender 5.2/blender.exe" -b --python sets/muscle.py -- "$@" 2>&1 | grep -vE "^(Fra|Saved|Time| *$)" | tail -12
cd sets/renders/muscle && ffmpeg -v error -y -i vista.png -i gate.png -i back.png -i side.png -i bridge.png -i talk.png -filter_complex "[0][1]hstack[a];[2][3]hstack[b];[4][5]hstack[c];[a][b][c]vstack=3" sheet.png
