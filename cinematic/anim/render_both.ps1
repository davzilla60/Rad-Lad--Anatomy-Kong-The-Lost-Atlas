# Renders both versions of the film. Safe to re-run: finished frames are skipped.
$b = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$a = "C:\Users\davzi\Downloads\Knee CT\anatomy-kong\cinematic\anim"
& $b --background --python "$a\film3d.py" -- --who f --frames 0-3239 *> "$a\render_f.log"
New-Item -ItemType Directory -Force "$a\frames3d\m" | Out-Null
# the radiographer first appears at 38 s (frame 912): everything before is the same film
0..911 | ForEach-Object {
    $n = "f{0:d4}.png" -f $_
    if (-not (Test-Path "$a\frames3d\m\$n")) { Copy-Item "$a\frames3d\f\$n" "$a\frames3d\m\$n" }
}
& $b --background --python "$a\film3d.py" -- --who m --frames 912-3239 *> "$a\render_m.log"
Write-Output "RENDER FINISHED: f $((Get-ChildItem "$a\frames3d\f").Count) m $((Get-ChildItem "$a\frames3d\m").Count)"

Set-Content -Path "$aender_done.txt" -Value "done"
