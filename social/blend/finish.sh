#!/bin/bash
# finish.sh SCENE FRAMESDIR [FPS] [COVER second]: frames + scene sound -> out/SCENE.mp4 (master), out/SCENE-post.mp4 (under 3.7 MB for upload), out/SCENE-cover.jpg
exec < /dev/null   # ffmpeg reads the keyboard input: in a "while read" loop it would eat the list
cd "$(dirname "$0")/.."; n=$1; d=$2; f=${3:-25}; c=${4:-1}; o=out/$n
python3 blend/sounds.py $n
ffmpeg -y -v error -framerate $f -pattern_type glob -i "$d/*.jpg" -r 25 -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 /tmp/$n-v.mp4
python3 foley.py /tmp/$n-v.mp4 $o.mp4 data/$n-sound.json
s=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $o.mp4); z=3620
while :; do b=$(python3 -c "print(int(${z}e3*8/$s/1000-136))")          # Chrome takes files up to 3.8 MB: try again a little lower when the film came out heavier
  for p in 1 2; do ffmpeg -y -v error -i $o.mp4 -c:v libx264 -b:v ${b}k -maxrate $((b*3))k -bufsize $((b*4))k -preset veryslow -pass $p -passlogfile /tmp/$n-p -pix_fmt yuv420p $([ $p = 1 ] && echo "-an -f null /dev/null" || echo "-c:a aac -b:a 128k -movflags +faststart $o-post.mp4"); done
  [ $(stat -c %s $o-post.mp4) -lt 3790000 ] && break; z=$((z - 130)); done
ffmpeg -y -v error -ss $c -i $o.mp4 -frames:v 1 -q:v 2 $o-cover.jpg; ls -la $o.mp4 $o-post.mp4 | awk '{print $5,$9}'; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,bit_rate,duration -of csv=p=0 $o-post.mp4
