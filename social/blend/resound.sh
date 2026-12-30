#!/bin/bash
# resound.sh SCENE: new sound on finished pictures (out/SCENE.mp4 and out/SCENE-post.mp4), nothing is drawn again
cd "$(dirname "$0")/.."; n=$1; python3 blend/sounds.py $n
for k in "" -post; do ffmpeg -y -v error -i out/$n$k.mp4 -an -c copy /tmp/$n$k-silent.mp4 && python3 foley.py /tmp/$n$k-silent.mp4 /tmp/$n$k-new.mp4 data/$n-sound.json && if [ -z "$k" ]; then mv /tmp/$n-new.mp4 out/$n.mp4; else ffmpeg -y -v error -i /tmp/$n-post-new.mp4 -c:v copy -c:a aac -b:a 128k -movflags +faststart out/$n-post.mp4; fi; done
ls -la out/$n.mp4 out/$n-post.mp4 | awk '{print $5,$9}'; ffmpeg -hide_banner -i out/$n.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | grep -E "I:|Peak:|LRA:" | tail -3
