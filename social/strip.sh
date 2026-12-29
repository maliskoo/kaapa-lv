#!/bin/bash
# strip.sh posts/x.html t1 t2 ... : contact strip of a film at the given seconds -> /tmp/strip.jpg (check before a full render)
p=$1; shift; i=10; rm -f /tmp/st-*.jpg; for t in "$@"; do python3 render.py $p /tmp/st-$i.jpg 1080x1920 $t "t=$t" 2>&1 | grep -v 404; i=$((i+1)); grep -q "" /dev/null; done; montage /tmp/st-*.jpg -tile x1 -geometry 330x+4+4 /tmp/strip.jpg
