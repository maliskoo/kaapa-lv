"""Swiss lever escapement in the plane: shapes and the true movement (every tooth is pushed on until it meets a ruby). Unit: escape wheel radius 10."""
import math, numpy as np
from shapely.geometry import Polygon, LineString, Point, box as sbox
from shapely.affinity import rotate, translate
from shapely.ops import unary_union
R = 10.; NT = 15; PC = (0., R / math.cos(math.radians(30))); PA = R * math.tan(math.radians(30)); BANK = 5.4; LF = 9.4; RJ = 2.35; D2 = math.radians
BC = (0., PC[1] + LF * math.cos(D2(BANK)) + RJ * math.cos(math.asin(LF * math.sin(D2(BANK)) / RJ))); ENG = math.degrees(math.asin(LF * math.sin(D2(BANK)) / RJ))
pol = lambda r, a: (r * math.sin(D2(a)), r * math.cos(D2(a)))      # a: degrees clockwise from the top
HEEL = .26; TW = 4.6                                               # the club of a tooth: how much its heel stands out, its width in degrees
def tooth(k):
    a = k * 24.; return [pol(7.4, a - 11.2), pol(7.9, a - 10.2), pol(8.6, a - 8.3), pol(9.3, a - 6.5), pol(9.72, a - TW - .75), pol(R + HEEL - .10, a - TW - .12), pol(R + HEEL, a - TW), pol(R, a), pol(R - .30, a - .45), pol(9.3, a - 2.5), pol(8.6, a - 4.7), pol(7.9, a - 6.4), pol(7.4, a - 7.0)]
def wheel():
    ring = Point(0, 0).buffer(7.75, 90).difference(Point(0, 0).buffer(6.5, 90)); sp = [LineString([(0, 0), pol(7., i * 72 + 20)]).buffer(.62) for i in range(5)]; w = unary_union([ring, Point(0, 0).buffer(2.3, 60), *sp, *[Polygon(tooth(k)).buffer(.02) for k in range(NT)]]); return w.buffer(.35, 12).buffer(-.35, 12).difference(Point(0, 0).buffer(.55, 40))
def stone(side):
    """entry (-1) or exit (+1) ruby at lever angle 0: locking corner, impulse face, body going out from the wheel"""
    lead, tail = (-33., -27.) if side < 0 else (27., 33.); dr = lambda deg: PA * D2(deg)
    # radius of a corner at lever angle a: r0 - s*PA*a (entry sinks when a grows); locks at 3.6 deg, lets go at -4.1
    rl = R + dr(3.6); rt = R + HEEL - dr(4.1)
    c, d = pol(rl, lead), pol(rt, tail); u = np.array(pol(1, lead)); q = np.array(pol(1, tail)); m = np.array(pol(1, (lead + tail) / 2)); draw = D2(13)
    rot = lambda v, a: np.array([v[0] * math.cos(a) - v[1] * math.sin(a), v[0] * math.sin(a) + v[1] * math.cos(a)])
    ax = rot(u, -draw); L = 3.9; return Polygon([c, d, np.array(d) + ax * L, np.array(c) + ax * L])
def lever():
    P = np.array(PC); arms = []
    for s in (-1, 1):
        g = stone(s); c = np.array(g.centroid.coords[0]); q = np.array(g.exterior.coords[2]) * .5 + np.array(g.exterior.coords[3]) * .5; arms.append(unary_union([LineString([P + (0, .15), (s * 3.0, PC[1] + .75), tuple(c * .35 + q * .65)]).buffer(.92, 16), Point(tuple(c * .35 + q * .65)).buffer(1.42, 24)]))
    fy = PC[1] + LF; bar = LineString([P, (0, fy - 1.9)]).buffer(.62, 16); hd = unary_union([Polygon([(-1.05, fy - 2.6), (1.05, fy - 2.6), (1.75, fy - .7), (1.95, fy + .62), (1.35, fy + .52), (.72, fy + .10), (-.72, fy + .10), (-1.35, fy + .52), (-1.95, fy + .62), (-1.75, fy - .7)])]).buffer(.18, 8).buffer(-.10, 8)
    notch = sbox(-.50, fy - 1.05, .50, fy + 2); body = unary_union([*arms, bar, Point(PC).buffer(1.55, 40)]).buffer(.5, 12).buffer(-.5, 12); body = unary_union([body, hd]); body = body.buffer(.22, 8).buffer(-.22, 8).difference(notch)
    for s in (-1, 1): body = body.difference(stone(s).buffer(.03, 2, join_style=2))
    return max(body.geoms, key=lambda g: g.area) if body.geom_type == "MultiPolygon" else body
def lever_angle(phi): return math.degrees(math.atan2(RJ * math.sin(D2(phi)), (BC[1] - PC[1]) - RJ * math.cos(D2(phi))))
def table(A=100., n=2400):
    """for beats p in 0..2: lever angle and wheel angle (degrees clockwise), after the wheel has settled"""
    W = unary_union([Polygon(tooth(k)) for k in range(NT)]); ST = unary_union([stone(-1), stone(1)]); hit = lambda th, al: rotate(ST, al, origin=PC).intersects(rotate(W, -th, origin=(0, 0)))
    out = []; th = -20.; al = -BANK; p0 = -1.5
    for i in range(int((3.5) * n / 2) + 1):
        p = p0 + i * 2. / n; phi = A * math.sin(math.pi * p); up = math.cos(math.pi * p) > 0
        if abs(phi) <= ENG: al = lever_angle(phi) * 1.
        else: al = BANK * (1 if phi > 0 else -1)
        al = max(-BANK, min(BANK, al)); k = 0
        while hit(th, al) and k < 80: th -= .02; k += 1
        st = 0
        while st < 9 and not hit(th + .03, al): th += .03; st += 1
        if p >= -1e-9: out.append((p, al, th))
    return np.array(out)
if __name__ == "__main__":
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as pl, time
    t0 = time.time(); T = table(); print("table", round(time.time() - t0, 1), "s; advance over two beats", T[-1, 2] - T[0, 2], "eng", ENG, BC)
    fig, ax = pl.subplots(1, 7, figsize=(26, 9)); W, L, S1, S2 = wheel(), lever(), stone(-1), stone(1)
    for a, p in zip(ax, (.5, .95, .975, 1.0, 1.03, 1.5, 1.97)):
        r = T[np.argmin(abs(T[:, 0] - p))]
        for g, c in ((rotate(W, -r[2], origin=(0, 0)), "goldenrod"), (rotate(L, r[1], origin=PC), "slategray"), (rotate(S1, r[1], origin=PC), "crimson"), (rotate(S2, r[1], origin=PC), "crimson")): a.fill(*g.exterior.xy, c, alpha=.8)
        ph = 100 * math.sin(math.pi * p); a.plot(BC[0] - RJ * math.sin(D2(ph)), BC[1] - RJ * math.cos(D2(ph)), "ro"); a.set_aspect("equal"); a.set_xlim(-9, 9); a.set_ylim(5, 26); a.set_title(f"p {p} al {r[1]:.1f} th {r[2]-T[0,2]:.1f}")
    pl.tight_layout(); pl.savefig("/tmp/geo.png", dpi=55); np.savetxt("/tmp/tab.txt", T[::60], fmt="%.3f")
