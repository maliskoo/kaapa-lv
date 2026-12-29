#!/bin/bash
# contact sheet: sheet.sh posts/x.html WxH out.jpg t1 t2 ...
p=$1; s=$2; o=$3; shift 3; i=0; f=(); for t in "$@"; do python3 "$(dirname $0)/render.py" $p /tmp/_s$i.png $s $t & f+=(/tmp/_s$i.png); i=$((i+1)); [ $((i%2)) = 0 ] && wait; done; wait
python3 - "$o" "${f[@]}" <<'P'
import sys,cv2,numpy as np
a=[cv2.imread(f) for f in sys.argv[2:]]; cv2.imwrite(sys.argv[1],np.hstack([cv2.resize(x,(480,int(x.shape[0]*480/x.shape[1]))) for x in a]))
P
