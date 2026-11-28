# Renders tutorial Scenes 7-8 ("The giant of Fossil Falls", "Jasper's little trick") for both
# radiographers, then Jasper's panel portrait (once). Safe to re-run: finished frames are skipped.
$b = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$a = "C:\Users\davzi\Downloads\Knee CT\anatomy-kong\cinematic\anim"
$last = 3451
foreach ($who in "f", "m") {
    New-Item -ItemType Directory -Force "$a\frames_j78\$who" | Out-Null
    for ($try = 0; $try -lt 8; $try++) {
        $have = (Get-ChildItem "$a\frames_j78\$who" -Filter "f*.png").Count
        if ($have -ge $last + 1) { break }
        & $b --background --python "$a\overlook3d.py" -- --who $who --out frames_j78 --frames "0-$last" *>> "$a\render_j78_$who.log"
    }
}
for ($try = 0; $try -lt 4; $try++) {
    & $b --background --python "$a\overlook3d.py" -- --who f --portrait --frames "0-$last" *>> "$a\render_j78_p.log"
}
Set-Content -Path "$a\render_j78_done.txt" -Value "done"
