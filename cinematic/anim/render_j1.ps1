# Renders tutorial Scene 1 ("The stranger with a walking stick") for both radiographers.
# Safe to re-run: finished frames are skipped; Blender is restarted if it stops early.
$b = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$a = "C:\Users\davzi\Downloads\Knee CT\anatomy-kong\cinematic\anim"
$last = 2225
foreach ($who in "f", "m") {
    New-Item -ItemType Directory -Force "$a\frames_j1\$who" | Out-Null
    for ($try = 0; $try -lt 8; $try++) {
        $have = (Get-ChildItem "$a\frames_j1\$who" -Filter "f*.png").Count
        if ($have -ge $last + 1) { break }
        & $b --background --python "$a\jasper3d.py" -- --who $who --out frames_j1 --frames "0-$last" *>> "$a\render_j1_$who.log"
    }
}
Set-Content -Path "$a\render_j1_done.txt" -Value "done"
