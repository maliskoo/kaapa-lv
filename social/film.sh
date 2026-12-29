#!/bin/bash
# film.sh NAME SECONDS OUT.mp4 [cover second] : renders posts/NAME-film.html in two halves, adds data/NAME-sound.json (foley.py), light film grain, puts the ?cover frame first
set -e; n=$1; d=$2; F=$(python3 -c "print(int($d*30))"); H=$((F/2)); W=$(mktemp -d)
PART=0,$H python3 render.py posts/$n-film.html out/$n-a.mp4 1080x1920 $d & PART=$H,$F python3 render.py posts/$n-film.html out/$n-b.mp4 1080x1920 $d & wait
printf "file '$n-a.mp4'\nfile '$n-b.mp4'\n" > out/$n.txt; ffmpeg -y -v error -f concat -safe 0 -i out/$n.txt -c copy out/$n-raw.mp4
python3 foley.py out/$n-raw.mp4 out/$n-s.mp4 data/$n-sound.json
python3 render.py posts/$n-film.html out/$n-cover.png 1080x1920 0 "cover&t=${4:-2}"
ffmpeg -y -v error -loop 1 -framerate 30 -t 0.0666 -i out/$n-cover.png -i out/$n-s.mp4 -filter_complex "[0:v]format=yuv420p,setsar=1[a];[1:v]format=yuv420p,setsar=1,noise=alls=3:allf=t[b];[a][b]concat=n=2:v=1[v];[1:a]adelay=67:all=1[s]" -map "[v]" -map "[s]" -r 30 -c:v libx264 -preset slow -crf 23 -maxrate 1150k -bufsize 2300k -c:a aac -b:a 160k -movflags +faststart $3; ls -la $3
