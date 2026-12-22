# Renders the Level 10 opening film (boss3d.py, act 1) in two halves at once. Safe to re-run: finished frames are skipped.
param([int]$from = -1, [int]$to = -1)
$b = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$a = "C:\Users\davzi\Downloads\Knee CT\anatomy-kong\cinematic\anim"
$out = "$a\frames_b1"
New-Item -ItemType Directory -Force $out | Out-Null
if ($from -ge 0) {
    for ($try = 0; $try -lt 6; $try++) {
        $have = @(Get-ChildItem $out -Filter "f*.png" | Where-Object { $n = [int]$_.BaseName.Substring(1); $n -ge $from -and $n -le $to }).Count
        if ($have -ge $to - $from + 1) { break }
        & $b --background --python "$a\boss3d.py" -- --who f --act 1 --frames "$from-$to" *>> "$a\render_b1_$from.log"
    }
    Set-Content "$a\render_b1_${from}_done.txt" "done"
    exit
}
foreach ($r in @(0, 1185), @(1186, 2371)) {
    Start-Process powershell -WindowStyle Hidden -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$a\render_b1.ps1`" -from $($r[0]) -to $($r[1])"
}
