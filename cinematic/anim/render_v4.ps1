# Renders both films with smoothed motion (no snapping) and the arm-through-chest fix.
# Safe to re-run: finished frames are skipped.
$b = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$a = "C:\Users\davzi\Downloads\Knee CT\anatomy-kong\cinematic\anim"
New-Item -ItemType Directory -Force "$a\frames_v4\f", "$a\frames_v4\m" | Out-Null
# nobody is on screen before Doc arrives at 13.9 s (frame 333): those frames have not changed
0..332 | ForEach-Object {
    $n = "f{0:d4}.png" -f $_
    if (-not (Test-Path "$a\frames_v4\f\$n")) { Copy-Item "$a\frames_v3\f\$n" "$a\frames_v4\f\$n" }
}
Get-ChildItem "$a\frames_smooth\f" -Filter *.png | ForEach-Object { if (-not (Test-Path "$a\frames_v4\f\$($_.Name)")) { Copy-Item $_.FullName "$a\frames_v4\f\" } }
& $b --background --python "$a\film3d.py" -- --who f --mixamo --out frames_v4 --frames 333-3239 *> "$a\render_v4_f.log"
# the radiographer first appears at 38 s (frame 912): everything before is the same film
0..911 | ForEach-Object {
    $n = "f{0:d4}.png" -f $_
    if (-not (Test-Path "$a\frames_v4\m\$n")) { Copy-Item "$a\frames_v4\f\$n" "$a\frames_v4\m\$n" }
}
& $b --background --python "$a\film3d.py" -- --who m --mixamo --out frames_v4 --frames 912-3239 *> "$a\render_v4_m.log"
Set-Content -Path "$a\render_v4_done.txt" -Value "done"

