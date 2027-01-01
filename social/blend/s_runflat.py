"""What RunFlat on a tyre means: two tyres cut open where they stand on the road, each comes down on a nail. The air goes out. The ordinary one folds until the rim sits on its own rubber, the other one has thick rubber wedges in its sides and stays up. Unit 1 cm. Across the axle = x, the cut looks at us (-y), the axle of the upper tyre at z = ZA."""
from kit import *
import numpy as np
from scipy.ndimage import gaussian_filter1d as g1
DUR = 12.0; SPP = 34; SHUTTER = .4; S = {}; TAU = 2 * math.pi; BG = "#ffcb1f"; CUTS = (0., 4.72, 6.96, 9.08); ZF = (2.5, -27.0); R0 = 31.8; NA = 46; NTH = 60; NTR = 220
TEAL = "#12b7b2"
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
B1, B0 = np.array((9.0, 22.9)), np.array((8.15, 20.95)); SH = np.array((9.5, 30.0)); ELL = 7.85
_f = np.linspace(.02, math.pi - .02, 4000); _ch = ELL * np.sin(_f) / _f                         # chord of an arc of fixed length, by half angle
def wall(d):
    """side wall on the right when the tread stands d closer to the axle: an arc that keeps its length"""
    S_ = SH - np.array((0, d)); c = S_ - B1; L = np.linalg.norm(c); f = float(np.interp(-min(L, ELL * .9995), -_ch, _f)); rho = ELL / (2 * f); e = c / L; n = np.array((e[1], -e[0])); m = (B1 + S_) / 2 - n * rho * math.cos(f); a = np.linspace(-f, f, NA); return m + rho * (np.cos(a)[:, None] * n + np.sin(a)[:, None] * e)
GRV = ((-5.9, .75), (-2.1, .85), (2.1, .85), (5.9, .75))
def base(d):
    """middle line of the whole section, left edge to right edge; (x, r), its outward normal and two thicknesses"""
    w = wall(d); b = np.stack([np.linspace(B0[0], B1[0], 9)[:-1], np.linspace(B0[1], B1[1], 9)[:-1]], 1); right = np.concatenate([b, w]); right = np.concatenate([right[:1], g1(right, 3.2, axis=0, mode="nearest")[1:-6], right[-6:]]); left = right * (-1, 1); x = np.linspace(-SH[0], SH[0], NTR)[1:-1]; r = SH[1] - d + .62 * (1 - np.abs(x / SH[0]) ** 2.6) * (1 - ss(d / 1.5)) + .0 * x; C = np.concatenate([left, np.stack([x, r], 1), right[::-1]]); q_ = np.arange(len(C)); m_ = np.maximum(np.exp(-((q_ - len(right)) / 11.) ** 4), np.exp(-((q_ - len(C) + len(right)) / 11.) ** 4))[:, None]; C = C * (1 - m_) + g1(C, 5., axis=0, mode='nearest') * m_; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; N_ = np.stack([-T[:, 1], T[:, 0]], 1); k = 9
    N_ = g1(N_, 3, axis=0, mode="nearest"); N_ /= np.linalg.norm(N_, axis=1, keepdims=True); return C, N_
nL = 8 + NA; NN = 2 * nL + NTR - 2; IX = np.arange(NN); _x = np.linspace(-SH[0], SH[0], NTR)[1:-1]; _gr = np.zeros(NTR - 2)
for g_, w_ in GRV: _gr = np.maximum(_gr, ss((w_ / 2 - np.abs(_x - g_)) / .09 + .5))
_edge = ss((SH[0] - np.abs(_x)) / 1.6); TO = np.concatenate([np.linspace(.50, .40, 8), np.linspace(.40, .36, NA), .36 + _edge * (1.18 - .92 * _gr), np.linspace(.36, .40, NA), np.linspace(.40, .50, 8)]); TI = np.concatenate([np.linspace(.60, .46, 8), np.linspace(.46, .30, NA), np.full(NTR - 2, .34), np.linspace(.30, .46, NA), np.linspace(.46, .60, 8)])
v_ = np.linspace(0, 1, NA); WED = np.zeros(NN); WED[8:8 + NA] = 1.30 * np.sin(math.pi * np.clip(v_ * 1.06 - .0, 0, 1)) ** .8; WED[-8 - NA:-8] = WED[8:8 + NA][::-1]
TH = np.r_[np.linspace(0, .50, 44), np.linspace(.50, 1.05, NTH - 44 + 1)[1:]]                                            # slices behind the cut, as angles round the axle
def place(C, za, th): return np.stack([C[:, 0], C[:, 1] * math.sin(th), za - C[:, 1] * math.cos(th)], -1)
def loft(n, m, name, mm, closed=True):
    """skin over n slices of m points and the cut face in front made of strips between two lines of m/2 points"""
    F = lattice(n, m, closed); h = m // 2; i = np.arange(h - 1); cap = np.stack([i, i + 1, m - 2 - i, m - 1 - i], -1); F = np.concatenate([F, cap]); o = fast(np.random.rand(n * m, 3), F, name, mm[0]); o.data.materials.append(mm[1]); ix = np.zeros(len(F), "i4"); ix[-len(cap):] = 1; o.data.polygons.foreach_set("material_index", ix); sm = np.ones(len(F), bool); sm[-len(cap):] = False; o.data.polygons.foreach_set("use_smooth", sm); o.data.update(); return o
def solid(C, N_, a, b): return np.concatenate([C + N_ * a[:, None], (C - N_ * b[:, None])[::-1]])
def wedge(C, N_, ti, w):
    """rubber on the inside of the side wall: its inner line follows the smoothed wall, so a tight bend cannot fold it over itself"""
    out = C - N_ * (ti - .004)[:, None]; cs = g1(C, 9., axis=0, mode="nearest"); T = np.gradient(cs, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); n_ = np.stack([-T[:, 1], T[:, 0]], 1); tap = ss(np.arange(len(C)) / 9.) * ss(np.arange(len(C))[::-1] / 9.); inn = out - n_ * (w * .92)[:, None]; f = g1(inn, 6., axis=0, mode="nearest"); inn = inn * (1 - tap[:, None]) + f * tap[:, None]; return np.concatenate([out, inn[::-1]])
_RR = [(0, 17.2), (1.5, 17.2), (2.7, 17.25), (3.3, 17.9), (4.1, 19.6), (4.7, 20.2), (5.5, 20.34), (6.1, 20.56), (6.7, 20.38), (7.6, 20.40), (8.5, 20.52), (8.98, 20.95), (9.12, 21.6), (9.45, 22.1), (9.95, 22.2), (10.35, 21.95)]; RIMP = [(-a, b) for a, b in _RR[:0:-1]] + _RR
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bg = hexc(BG); world("studio", .80, rot=1.5, tint=(1., .99, .96), bg=bg); rng = np.random.default_rng(3); rub = grime(mat("rubber", (.0125, .012, .0125), .52, 0, Specular_IOR_Level=.42), .8, .08, .08); rc = grime(mat("rcut", (.034, .033, .034), .62, 0, Specular_IOR_Level=.3), 1.2, .06, .06); tl = grime(mat("wedge", hexc(TEAL), .40, 0, Coat_Weight=.3), 1.2, .05, .03); alu = grime(mat("alu", (.66, .67, .70), .42, .80), 1.5, .03); ac = grime(mat("acut", (.78, .79, .82), .36, .8), 1., .05); S["T"] = []
    wire = mat("wire", (.80, .47, .26), .28, .9); stl = mat("steel", (.66, .67, .70), .25, 1.); blt = mat("belt", (.62, .64, .68), .45, 0); ply = mat("ply", (.86, .70, .46), .6)
    for j in (0, 1):
        was = set(D.objects); d = dict(j=j, o=loft(NTH, 2 * NN, "tyre", (rub, rc)), rft=j == 1); d["rim"] = None
        rp = np.array(spline([(a, b, 0) for a, b in RIMP], 8))[:, :2]; _l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(rp, axis=0), axis=1))]; _u = np.linspace(0, _l[-1], 260); rp = np.stack([np.interp(_u, _l, rp[:, k]) for k in (0, 1)], 1); rp = np.concatenate([rp[:1], g1(rp, 1.2, axis=0, mode='nearest')[1:-1], rp[-1:]]); T = np.gradient(rp, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); n_ = np.stack([-T[:, 1], T[:, 0]], 1); th_ = np.full(len(rp), .30); sec = solid(rp, n_, th_ * .5, th_ * .9); d["rim"] = loft(NTH, len(sec), "rim", (alu, ac)); d["rim"].location = (0, -.05, 0); d["rs"] = sec
        if j:
            d["w"] = []
            for a, b in ((7, 9 + NA), (NN - 9 - NA, NN - 7)): d["w"].append((loft(NTH, 2 * (b - a), "wedge", (tl, tl)), a, b))
        # belts, cords and bead wires on the cut
        d["belt"] = [fast(np.random.rand((NTR - 34) * 2, 3), lattice(NTR - 34, 2, False), "belt", blt, False) for _ in (0, 1)]; d["cord"] = fast(np.random.rand(NN * 2, 3), lattice(NN, 2, False), "cord", ply, False); d["bead"] = [obj("bead", lathe([(0, -.06), (.085, -.05), (.1, 0), (0, .01)], 14), wire, 40) for _ in range(24)]
        # a slab of road with the name on its edge, the nail
        zf = ZF[j]; as_ = S.get("asph") or S.setdefault("asph", grime(mat("asph", (.075, .078, .085), .82, 0), 2.6, .10, .55)); o = obj("road", box(29., 46., 1.9, .18, 3), as_, 40); o.location = (0, 20.6, zf - .95); decal("logo", lambda u, v, zf=zf: (-13.6 + 5.0 * u, -2.43 + 0 * u, zf - .98 + (v - .5) * 1.27), hexc("#ffffff"), .5)
        nl = obj("nail", lathe([(0, .0), (.62, .0), (.64, .07), (.60, .14), (.17, .20), (.155, 3.6), (.06, 4.15), (0, 4.3)], 40), stl, 35); nl.location = (1.25, .55, zf); d["nail"] = nl; d["all"] = [o for o in D.objects if o not in was]; S["T"].append(d); [setattr(b.cycles, "use_motion_blur", False) for b in d["bead"]]
    am = mat("airb", (.72, .90, 1.), .18, 0, Coat_Weight=1., Emission_Color=(.5, .82, 1.), Emission_Strength=.25); bm_ = ballm(.30); bm_.materials.append(am); S["air"] = []
    for j in (0, 1):
        for i in range(70): o = obj("air", bm_, None); S["air"].append((o, j, rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(.3, 1.) , rng.uniform(1.15, 4.6), rng.normal(0, 1, 3)))
    pm = mat("puff", (.93, .97, 1.), .6, 0, Emission_Color=(.85, .94, 1.), Emission_Strength=.3); pb = ballm(.13); pb.materials.append(pm); S["puff"] = [(obj("puff", pb, None), j, rng.uniform(0, 1), rng.choice([-1, 1]), rng.normal(0, 1, 3)) for j in (0, 1) for _ in range(34)]
    cm = mat("crumb", (.02, .02, .021), .7); S["crumb"] = [(obj("crumb", ballm(r, 8), cm, None), x, v, r) for r, x, v in [(rng.uniform(.05, .16), rng.choice([-1, 1]), rng.normal(0, 1, 3)) for _ in range(60)]]
    w_ = obj("wallb", box(900, 2, 900), mat("wallb", bg, .9, 0, Emission_Color=bg, Emission_Strength=.18)); w_.location = (0, 110, 0); area((-36, -46, 44), (0, 0, -6), 24, 62000, (1., .98, .95)); area((42, -40, 6), (0, 0, -6), 22, 26000, (.94, .97, 1.)); area((0, -30, -40), (0, 0, -10), 20, 9000, (1., .97, .92)); area((10, 60, 50), (0, 20, 0), 26, 26000, (1., 1., 1.)); S["cam"] = Cam(30)
def ballm(r, n=20): return lathe([(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, math.pi, n // 2 + 2)], n)
DN = (.35, 1.15)
HOP = ((1.5, 4.96), (1.2, 5.56), (1.5, 6.20), (1.5, 7.16), (1.2, 7.76), (1.5, 8.40), (1.3, 9.56), (1.1, 10.16), (1.3, 10.80))
def height(j, t):
    """axle over the road"""
    down = lerp(R0 + 4.0, R0 - 1.35, io(seg(t, *DN))) - .30 * math.exp(-max(0, t - DN[1]) * 6) * math.sin(max(0, t - DN[1]) * 22)
    if j == 0: d = keys(t, (1.45, 1.35), (4.2, 5.75)) - sum(a * math.sin(math.pi * seg(t, b, b + .34)) for a, b in HOP)
    else: d = keys(t, (1.45, 1.35), (4.2, 2.75)) + sum(a * 1.05 * math.sin(math.pi * seg(t, b, b + .34)) for a, b in HOP)
    return down if t < 1.45 else R0 - d
def frame(t):
    w = math.sin; G = {}
    for d in S["T"]:
        j = d["j"]; H = height(j, t); za = ZF[j] + H; V, W0, RV, C0 = [], [[], []], [], None
        for th in TH:
            dl = max(0., R0 - H / math.cos(th)) if th < .95 else 0.; C, N_ = base(dl); sec = solid(C, N_, TO, TI); tr = slice(nL, nL + NTR - 2); lim = H / math.cos(th); sec[tr, 1] = np.minimum(sec[tr, 1], lim) if th < .95 else sec[tr, 1]; V.append(place(sec, za, th)); RV.append(place(d["rs"], za, th))
            if d["rft"]:
                for q, (o, a, b) in enumerate(d["w"]): W0[q].append(place(wedge(C[a:b], N_[a:b], TI[a:b], WED[a:b]), za, th))
            if th == 0: C0 = (C, N_)
        setv(d["o"].data, np.concatenate(V)); setv(d["rim"].data, np.concatenate(RV))
        if d["rft"]: [setv(o.data, np.concatenate(W0[q])) for q, (o, a, b) in enumerate(d["w"])]
        C, N_ = C0; G[j] = (C, N_, za, H); f = lambda A: np.stack([A[:, 0], 0 * A[:, 0] - .02, za - A[:, 1]], -1)
        for o, h, c0 in ((d["belt"][0], .30, nL + 17), (d["belt"][1], .08, nL + 17)): s_ = slice(c0 - 1, c0 - 1 + NTR - 34); A, B = C[s_] + N_[s_] * (h + .055), C[s_] + N_[s_] * (h - .055); setv(o.data, np.stack([f(A), f(B)], 1).reshape(-1, 3))
        setv(d["cord"].data, np.stack([f(C - N_ * .14), f(C - N_ * .21)], 1).reshape(-1, 3))
        for i, o in enumerate(d["bead"]): sx = -1 if i < 12 else 1; q = i % 12; o.location = (sx * (8.36 + .19 * (q % 3) - .19), -.03, za - (21.12 + .19 * (q // 3))); o.rotation_euler = (math.pi / 2, 0, 0)
    hole = np.array((1.25, .55))
    for o, j, x, y, s_, tl, v in S["air"]:
        C, N_, za, H = G[j]; lo = za - C[len(C) // 2, 1] + .85; hi = za - 17.8; X = x * 7.2; Z = lerp(lo, hi - (abs(X) > 3.2) * 2.6, .08 + .88 * y) if hi > lo + .6 else lo; X += .35 * w(t * 5 * s_ + v[0] * 9); Z += .30 * w(t * 6 * s_ + v[1] * 9); g = float(ss((t - tl) / .42)); X = lerp(X, hole[0], g); Z = lerp(Z, lo - .6, g); o.location = (X, .9 + .5 * v[2] * .5, Z); k_ = (1 - ss((t - tl - .30) / .14)); o.scale = (max(.001, k_ * (.7 + .5 * s_)),) * 3; o.hide_render = bool(k_ < .02 or Z > hi)
    for o, j, u0, sx, v in S["puff"]: on = 1.35 < t < 4.7; u = (t * 1.9 + u0) % 1.; fz = 1 - float(ss((t - 3.6) / 1.1)); o.hide_render = not on or u0 > fz; o.location = (hole[0] + v[0] * .15 + sx * (.3 + 1.2 * u) * (1 + .2 * v[1]), -.3 - 3.6 * u - .4 * abs(v[2]), ZF[j] + .18 + 1.0 * u * abs(v[1])); o.scale = (1 - u + .15,) * 3
    for o, sx, v, r in S["crumb"]: t0 = 5.24 + 1.5 * (r - .05) / .11; q = t - t0; o.hide_render = not (0 < q) or t > 9.0; q = max(q, 0); fl = ZF[0] + r; z0 = ZF[0] + 2.6; z = z0 + 2. * q - 60 * q * q; o.location = (sx * (11.6 + .5 * v[0] * .5) + sx * min(q, .35) * (3 + v[1]), -.4 - min(q, .35) * (3 + abs(v[2]) * 2), max(fl, z))
    cam = S["cam"]; k = max(i for i, c in enumerate(CUTS) if t >= c - 1e-6)
    for d in S["T"]:
        for o in d["all"]: o.hide_render = k in (1, 2) and d["j"] != k - 1
    if k == 0: d = io(seg(t, 0, 4.72)); cam.at((lerp(-22, -9, d), lerp(-95, -87, d), lerp(13, 9, d)), (0, 1, -5.8), 35, focus=(0, 0, -7), fstop=5.)
    elif k == 1: d = seg(t, 4.72, 6.96); cam.at((lerp(22, 18, d), lerp(-40, -35, d), ZF[0] + 9.), (lerp(8.6, 9.6, d), 0, ZF[0] + 4.4), 27, focus=(10, -.2, ZF[0] + 3), fstop=3.2)
    elif k == 2: d = seg(t, 6.96, 9.08); cam.at((lerp(20, 16, d), lerp(-42, -37, d), ZF[1] + 10.), (lerp(7.6, 8.6, d), 0, ZF[1] + 6.2), 27, focus=(10, -.2, ZF[1] + 5), fstop=3.2)
    else: d = io(seg(t, 9.08, 12.0)); cam.at((lerp(11, 2, d), lerp(-91, -85, d), 8.), (0, 1, -5.8), 35, focus=(0, 0, -7), fstop=5.)
