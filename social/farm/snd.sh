# snd.sh NAME: new sound over the finished picture, level, picture of the sound, what a listener model hears
cd "$(dirname "$0")/.."; n=$1; python3 foley.py out/$n.mp4 /tmp/$n-new.mp4 data/$n-sound.json || exit 1
ffmpeg -nostdin -hide_banner -i /tmp/$n-new.mp4 -af ebur128=peak=true -vn -f null - 2>&1 | grep -E "I:|Peak:" | tail -2; ffmpeg -y -v error -i /tmp/$n-new.mp4 -ac 1 /tmp/fs/w/$n-new.wav
