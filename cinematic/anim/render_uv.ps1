# Renders "An Unwelcome Visitor": the whole film once (f), then the opening shot again with the
# other radiographer (m, up to the cut behind Katrina). Safe to re-run: finished frames are skipped.
$b = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$a = "C:\Users\davzi\Downloads\Knee CT\anatomy-kong\cinematic\anim"
$spans = @{ "f" = 5206; "m" = 419 }
foreach ($who in "f", "m") {
    $last = $spans[$who]
    New-Item -ItemType Directory -Force "$a\frames_uv\$who" | Out-Null
    for ($try = 0; $try -lt 8; $try++) {
        $have = (Get-ChildItem "$a\frames_uv\$who" -Filter "f*.png").Count
        if ($have -ge $last + 1) { break }
        & $b --background --python "$a\visitor3d.py" -- --who $who --out frames_uv --frames "0-$last" *>> "$a\render_uv_$who.log"
    }
}
Set-Content -Path "$a\render_uv_done.txt" -Value "done"
