# Re-renders only what changed since v4: the night-sky shot (67-75 s) and the portal (103-121 s).
$b = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$a = "C:\Users\davzi\Downloads\Knee CT\anatomy-kong\cinematic\anim"
foreach ($g in 'f', 'm') {
    New-Item -ItemType Directory -Force "$a\frames_v5\$g" | Out-Null
    Get-ChildItem "$a\frames_v4\$g" -Filter *.png | ForEach-Object {
        $n = [int]$_.BaseName.Substring(1)
        $redo = ($n -ge 1600 -and $n -le 1805) -or ($n -ge 2468 -and $n -le 2902)
        if (-not $redo -and -not (Test-Path "$a\frames_v5\$g\$($_.Name)")) { Copy-Item $_.FullName "$a\frames_v5\$g\" }
    }
    & $b --background --python "$a\film3d.py" -- --who $g --mixamo --out frames_v5 --frames 1600-1805,2468-2902 *> "$a\render_v5_$g.log"
}
Set-Content -Path "$a\render_v5_done.txt" -Value "done"
