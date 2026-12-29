#!/bin/bash
# poster.sh film.mp4 out.mp4 SECOND : puts the frame at SECOND first (2 frames), because the scheduler uses the first frame as the cover
W=$(mktemp -d); ffmpeg -y -v error -ss $3 -i $1 -frames:v 1 $W/p.png
ffmpeg -y -v error -loop 1 -framerate 30 -t 0.0666 -i $W/p.png -i $1 -filter_complex "[0:v]format=yuv420p,setsar=1[a];[1:v]format=yuv420p,setsar=1[b];[a][b]concat=n=2:v=1[v];[1:a]adelay=67:all=1[s]" -map "[v]" -map "[s]" -r 30 -c:v libx264 -preset slow -crf 24 -c:a aac -b:a 160k -movflags +faststart $2; ls -la $2
