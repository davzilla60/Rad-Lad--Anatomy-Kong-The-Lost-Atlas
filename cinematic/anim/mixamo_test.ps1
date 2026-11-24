# Renders the Mixamo test shots for both radiographers and makes old-vs-new comparison videos.
$b = "C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
$a = "C:\Users\davzi\Downloads\Knee CT\anatomy-kong\cinematic\anim"
$shots = @(@(2280, 2410), @(2918, 3000))
foreach ($w in 'f', 'm') {
    foreach ($s in $shots) {
        & $b --background --python "$a\film3d.py" -- --who $w --mixamo --frames "$($s[0])-$($s[1])" --redo *> "$a\mixamo_test_$w.log"
    }
    $in = @(); $f = ''; $i = 0
    foreach ($s in $shots) {
        $n = $s[1] - $s[0] + 1
        $in += '-framerate', '24', '-start_number', "$($s[0])", '-i', "$a\frames3d\$w\f%04d.png", '-framerate', '24', '-start_number', "$($s[0])", '-i', "$a\frames_mixamo\$w\f%04d.png"
        $f += "[$i`:v]trim=end_frame=$n,setpts=PTS-STARTPTS,scale=960:-2[a$i];[$($i+1):v]trim=end_frame=$n,setpts=PTS-STARTPTS,scale=960:-2[b$i];[a$i][b$i]hstack[s$i];"
        $i += 2
    }
    $f += "[s0][s2]concat=n=2[out]"
    & ffmpeg -v error -y @in -filter_complex $f -map "[out]" -c:v libx264 -crf 20 -pix_fmt yuv420p "$a\mixamo_compare_$w.mp4"
}
