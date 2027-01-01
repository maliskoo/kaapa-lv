"""The body of a game controller as a smooth solid (needs skimage, runs here only): data/pad.npz. Unit 1 cm, the player sits at -y."""
import numpy as np, os
from skimage.measure import marching_cubes
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
STICKS = ((-4.55, 1.55), (2.35, -1.05))
def main():
    st = .085; x, y, z = np.meshgrid(np.arange(-9, 9.01, st), np.arange(-7.2, 5.01, st), np.arange(-3.4, 2.4, st), indexing="ij"); ax = np.abs(x)
    def rbox(c, h, r): q = [np.abs(a - b) - (d - r) for a, b, d in zip((ax, y, z), c, h)]; return np.sqrt(sum(np.maximum(a, 0) ** 2 for a in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
    def ell(c, r): a = np.sqrt(((ax - c[0]) / r[0]) ** 2 + ((y - c[1]) / r[1]) ** 2 + ((z - c[2]) / r[2]) ** 2); return (a - 1) * min(r)
    def cap(a, b, r0, r1): a, b = np.array(a), np.array(b); d = b - a; u = np.clip(((ax - a[0]) * d[0] + (y - a[1]) * d[1] + (z - a[2]) * d[2]) / (d @ d), 0, 1); return np.sqrt((ax - a[0] - u * d[0]) ** 2 + (y - a[1] - u * d[1]) ** 2 + (z - a[2] - u * d[2]) ** 2) - (r0 + (r1 - r0) * u)
    f = rbox((0, .55, 0), (5.4, 2.55, 1.20), 1.05); f = smin(f, ell((4.7, 1.0, .0), (3.15, 2.9, 1.62)), .8); f = smin(f, cap((5.7, -.3, -.15), (6.85, -4.7, -1.05), 1.70, 1.28), 1.1); f = smax(f, z - 1.28 - .02 * (x * x * .02), .35)
    for sx, sy in STICKS:                                            # wells of the two sticks with a rounded rim
        r = np.hypot(x - sx, y - sy); well = np.maximum(r - 1.42, .55 - z); f = smax(f, -well, .22); f = smin(f, np.sqrt((r - 1.52) ** 2 + (z - 1.22) ** 2) - .17, .16)
    f = smax(f, -(np.sqrt(np.clip(np.abs(f) - .0, 0, 9) ** 2 + (z + .12) ** 2) - .045), .03)   # the seam between the halves
    V, F, _, _ = marching_cubes(f, 0., spacing=(st,) * 3); V += (-9, -7.2, -3.4); np.savez_compressed(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "pad.npz"), V=V.astype("f4").round(4), F=F[:, ::-1].astype("i4")); print(len(V), len(F))
if __name__ == "__main__": main()
