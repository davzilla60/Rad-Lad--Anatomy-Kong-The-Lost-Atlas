# Renders both voiced films: talking faces, the voiced timeline (about 148 s).
# Safe to re-run: finished frames are skipped.
$b = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$a = "C:\Users\davzi\Downloads\Knee CT\anatomy-kong\cinematic\anim"
New-Item -ItemType Directory -Force "$a\frames_v6\f", "$a\frames_v6\m" | Out-Null
# nobody is on screen before Doc arrives at 13.9 s (frame 333)
0..332 | ForEach-Object {
    $n = "f{0:d4}.png" -f $_
    if (-not (Test-Path "$a\frames_v6\f\$n")) { Copy-Item "$a\frames_v5\f\$n" "$a\frames_v6\f\$n" }
}
& $b --background --python "$a\film3d.py" -- --who f --mixamo --out frames_v6 --frames 333-3556 *> "$a\render_v6_f.log"
# the radiographer first appears at 38 s (frame 912): everything before is the same film
0..911 | ForEach-Object {
    $n = "f{0:d4}.png" -f $_
    if (-not (Test-Path "$a\frames_v6\m\$n")) { Copy-Item "$a\frames_v6\f\$n" "$a\frames_v6\m\$n" }
}
& $b --background --python "$a\film3d.py" -- --who m --mixamo --out frames_v6 --frames 912-3556 *> "$a\render_v6_m.log"
Set-Content -Path "$a\render_v6_done.txt" -Value "done"
