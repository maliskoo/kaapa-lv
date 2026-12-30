"""Still: a tyre peeled into its layers: tread, nylon, two steel belts, textile carcass, inner liner, bead wire. Unit: centimetres, axle = y, stands on z = 0."""
from kit import *
from s_velcro import tubes, S as VS
import numpy as np
DUR = 1; SPP = 110; SIZE = (1080, 1350); S = {}; RAD = 31.9
_sec = spline([(0, -7.7, 20.6), (0, -8.6, 21.0), (0, -9.3, 22.2), (0, -10.3, 24.6), (0, -10.5, 26.6), (0, -9.9, 28.8), (0, -8.7, 30.2), (0, -6.6, 30.8), (0, -3.3, 31.05), (0, 0, 31.1), (0, 3.3, 31.05), (0, 6.6, 30.8), (0, 8.7, 30.2), (0, 9.9, 28.8), (0, 10.5, 26.6), (0, 10.3, 24.6), (0, 9.3, 22.2), (0, 8.6, 21.0), (0, 7.7, 20.6)], 16)
Pq = np.array([(p[1], p[2]) for p in _sec]); _d = np.hypot(*np.diff(Pq, axis=0).T); AL = np.concatenate([[0], np.cumsum(_d)]); LEN = AL[-1]; _t = np.gradient(Pq, axis=0); _t /= np.linalg.norm(_t, axis=1, keepdims=True); NRM = np.stack([-_t[:, 1], _t[:, 0]], 1)            # outward
def pt(th, a, off=0.):
    """angle in degrees (90 = top), distance a along the section from one bead, height over the carcass line"""
    th, a, off = np.broadcast_arrays(np.asarray(th, float), np.asarray(a, float), np.asarray(off, float)); y, r = np.interp(a, AL, Pq[:, 0]), np.interp(a, AL, Pq[:, 1]); ny, nr = np.interp(a, AL, NRM[:, 0]), np.interp(a, AL, NRM[:, 1]); y = y + ny * off; r = r + nr * off; q = np.radians(th); return np.stack([r * np.cos(q), y, r * np.sin(q) + RAD], -1)
MID = LEN / 2
def yof(y): return np.interp(y, Pq[60:-60, 0], AL[60:-60])                       # distance along the section for a y on the crown
def slab(t0, t1, a0, a1, o0, o1, m, nt=300, na=120, name="slab", top=None, bev=0.):
    """a layer: closed block between two angles, two places on the section and two heights; top(th, a) gives the outer height"""
    tv = np.asarray(nt, float) if np.ndim(nt) else np.linspace(t0, t1, nt); nt = len(tv); T, A = np.meshgrid(tv, np.linspace(a0, a1, na)); hi = top(T, A) if top else np.full_like(T, o1); vo, vi = pt(T, A, hi).reshape(-1, 3), pt(T, A, o0).reshape(-1, 3); n = nt * na; idx = np.arange(n).reshape(na, nt); q = lambda I: np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); F = [q(idx)[:, ::-1], q(idx + n)]
    for e, fl in ((idx[0], 1), (idx[-1], 0), (idx[:, 0], 0), (idx[:, -1], 1)): f = np.stack([e[:-1], e[1:], e[1:] + n, e[:-1] + n], -1); F.append(f if fl else f[:, ::-1])
    F = np.concatenate(F).astype("i4"); V = np.concatenate([vo, vi]).astype("f4"); me = D.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.polygons.add(len(F)); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, "i4")); me.polygons.foreach_set("use_smooth", np.ones(len(F), "?")); me.update(calc_edges=True); me.materials.append(m); o = obj(name, me)
    if len(F) < 400000: shade(o, 38)
    else: me.set_sharp_from_angle(angle=math.radians(38))
    return o
def tread(T, A):
    """blocks, grooves and winter sipes as height over the belts"""
    y = np.interp(A, AL, Pq[:, 0]); u = np.radians(T) * 31.; h = np.full_like(T, 1.28); ay = np.abs(y); sd = np.sign(y)
    gr = np.zeros_like(T)
    for c, w in ((2.55, .52), (-2.55, .52), (5.75, .46), (-5.75, .46)): gr = np.maximum(gr, np.clip((w - np.abs(y - c)) / .07 + .5, 0, 1))
    p = 3.1; s1 = (u + ay * .55 + (sd > 0) * p / 2) % p; lat = np.clip((.24 - np.abs(s1 - p / 2)) / .06 + .5, 0, 1) * (ay > 2.4); s2 = (u * 1. + y * .8) % (p * 1.0); lat2 = np.clip((.13 - np.abs(s2 - p / 2)) / .05 + .5, 0, 1) * (ay <= 2.4)
    z = u + ay * .55 + .16 * (2 / np.pi) * np.arcsin(np.sin(y * 2 * np.pi / .62)); sp = np.clip((.035 - np.abs((z % .52) - .26)) / .02 + .5, 0, 1) * ((ay < 2.0) | ((ay > 3.15) & (ay < 5.2)) | ((ay > 6.3) & (ay < 8.6)))
    d = np.maximum.reduce([gr, lat * .92, lat2 * .8, sp * .62]); edge = np.clip((np.minimum(A - S["ta"], S["tb"] - A)) / 1.4, 0, 1); return .42 + (h - .42) * (1 - d * .86) * (.35 + .65 * edge ** .7)
def scene():
    world("studio", .60, rot=2.1, tint=(1., .98, .94)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    rub = grime(mat("rubber", (.020, .020, .021), .56), .9, .07, .10); skim = mat("skim", (.030, .030, .032), .7); liner = grime(mat("liner", (.075, .078, .085), .38), 1.2, .06)
    def cord(col, rough, metal=0., name="cord"):
        m = mat(name, col, rough, metal); n, l, b = nodes(m); return m
    steel = cord((.86, .66, .36), .26, 1., "steelcord"); nyl = cord("#e4502f", .55, 0, "nylon"); poly = cord("#e8edf4", .62, 0, "poly"); wire = cord((.80, .50, .28), .28, 1., "bead")
    T0, T1 = 104., 346.; a0, a1 = yof(-8.75) - 0., yof(8.75); S["ta"], S["tb"] = yof(-9.0), yof(9.0)
    slab(T0, T1, S["ta"], S["tb"], .34, 1.28, rub, np.concatenate([np.linspace(T0, 138, 900), np.linspace(138, 285, 260)[1:], np.linspace(285, T1, 1300)[1:]]), 430, "tread", tread)
    # sidewalls with raised lettering bands
    side = lambda T, A: .62 + .05 * np.exp(-((np.minimum(A, LEN - A) - 3.2) / .10) ** 2) + .05 * np.exp(-((np.minimum(A, LEN - A) - 8.2) / .10) ** 2)
    for lo, hi in ((.0, S["ta"] + .3), (S["tb"] - .3, LEN)): slab(T0, T1, lo, hi, .12, .62, rub, 700, 120, "side", side)
    # steps: each layer shows 15 to 19 degrees more than the one above it
    E = dict(cap=87., b2=69., b1=51., car=26., lin=12.)
    slab(E["cap"], T1, yof(-8.3), yof(8.3), .30, .345, skim, 260, 60, "capskim"); slab(E["b2"], T1, yof(-7.9), yof(7.9), .20, .235, skim, 300, 60, "b2skim"); slab(E["b1"], T1, yof(-8.4), yof(8.4), .10, .135, skim, 320, 60, "b1skim"); slab(E["car"], T1, .15, LEN - .15, -.02, .02, skim, 340, 200, "carskim"); slab(E["lin"], T1, .0, LEN, -.24, -.03, liner, 360, 200, "liner")
    def lay(P, r, name, m, ns=8): return tubes(P, r, name, m, ns)
    y = np.arange(-8.05, 8.06, .575); th = np.linspace(E["cap"], T0 + 2, 60); lay(pt(th[None], yof(y)[:, None], .40), .205, "capc", nyl, 12)
    for (key, off, sg, w, upto) in (("b2", .275, 1, 7.8, E["cap"] + 3), ("b1", .175, -1, 8.3, E["b2"] + 3)):
        t0, t1 = E[key], upto; tan = math.tan(math.radians(24)); L = []; k = 46; wdeg = math.degrees(2 * w / tan / 31.); 
        for c in np.arange(t0 - wdeg, t1 + wdeg, math.degrees(.66 / math.sin(math.radians(24)) / 31.)):                      # each cord crosses the belt at 24 degrees to the running direction
            yy = np.linspace(-w, w, 220); tt = c + sg * np.degrees(yy / tan / 31.); ok = (tt >= t0) & (tt <= t1)
            if ok.sum() < 12: continue
            i = np.flatnonzero(ok); q = np.linspace(i[0], i[-1], k); L.append(pt(np.interp(q, np.arange(220), tt), yof(np.interp(q, np.arange(220), yy)), off + .03))
        lay(np.array(L), .20, key + "c", steel, 12)
    th = np.arange(E["car"] + .4, T0 + 1.5, 1.12); lay(pt(th[:, None], np.linspace(.35, LEN - .35, 110)[None], .06), .205, "carc", poly, 12)
    # bead: bundle of wires that grips the rim
    for sd in (-1, 1):
        L = [];
        for i in range(4):
            for j in range(4): yy, rr = sd * (8.05 + i * .17), 21.02 + j * .17 + .085 * (i % 2); q = np.radians(np.linspace(E["lin"] - 5, E["car"] + 1.5, 26)); L.append(np.stack([rr * np.cos(q), np.full(26, yy), rr * np.sin(q) + RAD], -1))
        lay(np.array(L), .10, "beadc" + ("a" if sd > 0 else "b"), wire, 10)
        L = []
        for i in range(4):
            for j in range(4): yy, rr = sd * (8.05 + i * .17), 21.02 + j * .17 + .085 * (i % 2); q = np.radians(np.linspace(T1 - 4, T1 + .8, 6)); L.append(np.stack([rr * np.cos(q), np.full(6, yy), rr * np.sin(q) + RAD], -1))
        lay(np.array(L), .10, "beade" + ("a" if sd > 0 else "b"), wire, 10)
    def letter(s_, size, thc, ac, d=.10): me = text(s_, size, "kaapa-pdf-display.ttf" if s_ == "kaapa" else "LiberationSansNarrow-Bold.ttf", d, .02, 1.06); r_ = np.interp(ac, AL, Pq[:, 1]); warp(me, lambda c: pt(thc - np.degrees(c[:, 0] / r_), ac + c[:, 1], .60 + c[:, 2])); me.materials.append(rub); shade(obj("letters", me), 40)
    letter("kaapa", 2.9, 158, 5.9); letter("205/55 R16", 2.0, 212, 5.9); letter("TUBELESS", 1.0, 252, 5.4); letter("M+S", 1.5, 278, 5.8)
    f = obj("floor", box(900, 900, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = -.72; f.is_shadow_catcher = True
    area((-90, -110, 130), (0, 0, 35), 45, 185000, (1, .97, .92)); area((130, -70, 90), (15, 0, 45), 55, 120000, (.92, .96, 1)); area((30, 60, 150), (5, 0, 55), 60, 90000, (1, .96, .85)); area((0, -140, 25), (0, 0, 25), 60, 42000, (1, 1, 1)); S["cam"] = Cam(30)
def frame(t): S["cam"].at((118, -150, 98), (1.0, 0, 37.0), 23.0, focus=(18, -6, 52), fstop=9.)
def marks(): return where([tuple(pt(a, yof(b), .4)) for a, b in ((112, 0), (95, -3), (78, -3), (60, -3), (38, -3), (19, 0))] + [(21.3 * math.cos(math.radians(19)), -8.3, 21.3 * math.sin(math.radians(19)) + RAD)])
