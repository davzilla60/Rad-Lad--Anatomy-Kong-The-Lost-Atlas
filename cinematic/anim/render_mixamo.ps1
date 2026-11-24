# Renders both versions of the film with Mixamo motion. Safe to re-run: finished frames are skipped.
$b = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$a = "C:\Users\davzi\Downloads\Knee CT\anatomy-kong\cinematic\anim"
& $b --background --python "$a\film3d.py" -- --who f --mixamo --frames 0-3239 *> "$a\render_mx_f.log"
New-Item -ItemType Directory -Force "$a\frames_mixamo\m" | Out-Null
# the radiographer first appears at 38 s (frame 912): everything before is the same film
0..911 | ForEach-Object {
    $n = "f{0:d4}.png" -f $_
    if (-not (Test-Path "$a\frames_mixamo\m\$n")) { Copy-Item "$a\frames_mixamo\f\$n" "$a\frames_mixamo\m\$n" }
}
& $b --background --python "$a\film3d.py" -- --who m --mixamo --frames 912-3239 *> "$a\render_mx_m.log"
Set-Content -Path "$a\render_mx_done.txt" -Value "done"
