"""parts.py DIR: finds frames that do not belong between their neighbours. A farm machine sometimes mixes up the colours of the materials (snap, 30 Dec 2026: every 15th frame), which flickers.
Every frame is compared with the middle of the two around it; a cut or a fast move shows up as one frame, a bad machine as the same step again and again."""
import sys, glob, numpy as np
from PIL import Image
f = sorted(glob.glob(sys.argv[1] + "/*.jpg")); A = [np.asarray(Image.open(p).convert("RGB").resize((90, 160), Image.BOX)).astype(float) for p in f]
d = np.array([0] + [np.abs(b - (a + c) / 2).mean() for a, b, c in zip(A, A[1:], A[2:])] + [0]); med = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))]); r = d / (med + .25)
bad = [i for i in range(len(d)) if r[i] > 3 and d[i] > 1.2]; print(len(f), "frames, odd ones:", [(i, round(float(d[i]), 1)) for i in bad] or "none")
for n in range(4, 40):
    for k in range(n):
        m = r[k::n]
        if len(m) > 3 and np.median(m) > 2.2 and np.median(np.delete(r, np.arange(k, len(r), n))) < 1.3: print(f"PART {k} of {n} LOOKS WRONG (median {np.median(m):.1f})")
