"""Why a down jacket is stitched into rows: two panels with a see-through front hang side by side, one without seams, one with. They are shaken: in the first all the down drops to the bottom. A heat camera is held in front: the empty top lets the warmth out. Then a needle sews seams into the first panel, filled again, and the next shake changes nothing. Unit 1 cm; z = 0 is the rail, the panels hang down, their front is -y."""
from kit import *
import numpy as np
from s_loft import flakes
from s_velvet import hairs, move
from scipy.ndimage import gaussian_filter1d as g1, gaussian_filter as gf
DUR = 12.2; SPP = 40; SHUTTER = .4; S = {}; TAU = 2 * math.pi; BG = "#a9c9a4"; W, H = 8.0, 45.0; X0 = (-9.7, 9.7); ROWS = 7; HR = H / ROWS; SEAM = [-HR * i for i in range(1, ROWS)]; CUTS = (0., 7.00); SHK = (.55, 1.10, 1.65, 10.75, 11.25); N0 = 96; KT, KP = 340, 7; RN = 440
SEW0, SEWD, SEWG, NST, NL = 7.26, .44, .03, 13, 9.4
def tube_move(o, P):
    for p, q in zip(o.data.splines[0].points, P): p.co = (*q, 1)
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def rail(t):
    """how the rail jumps"""
    return sum(2.6 * math.sin((t - a) * 17) * math.exp(-(t - a) * 7.5) for a in SHK if t > a)
def loose(t): return max([0.] + [1. - float(ss((t - a - .30) / .34)) for a in SHK if t > a and t < a + .7])
def simulate(rows, rng, t1=4.6):
    """flakes as soft balls in a flat bag: fall only while the bag is being shaken; positions for every picture"""
    n = N0; P = np.stack([rng.uniform(-W + 1.5, W - 1.5, n), rng.uniform(-.9, .9, n), -(np.arange(n) + rng.random(n)) / n * (H - 2.4) - 1.2], 1); R0 = 3.5; row = np.minimum((-P[:, 2] / HR).astype(int), ROWS - 1); lo = -(row + 1) * HR + 1.15 if rows else np.full(n, -H + 1.1); hi = -row * HR - 1.15 if rows else np.full(n, -1.1); V = np.zeros((n, 3)); out_ = []
    def push(P, d0, k, it):
        for _ in range(it):
            D_ = P[:, None] - P[None]; L = np.linalg.norm(D_, axis=2) + np.eye(n) * 99; m = np.clip(d0 - L, 0, None) * k; P = P + (D_ / L[..., None] * m[..., None]).sum(1) * .5; P[:, 0] = np.clip(P[:, 0], -W + 1.35, W - 1.35); P[:, 1] = np.clip(P[:, 1], -1.0, 1.0); P[:, 2] = np.clip(P[:, 2], lo, hi)
        return P
    P = push(P, R0, .35, 160); S_ = 4
    for f in range(int(t1 * 25) + 1):
        out_.append(P.copy())
        for s in range(S_):
            t = (f + s / S_) / 25; l_ = loose(t); V *= .90 if l_ > .02 else .6; V[:, 2] -= 420 / 25 / S_ * l_ * .55; V += rng.normal(0, 1, (n, 3)) * np.array((16, 3, 7)) * l_ * .28; Q = P + V / 25 / S_; Q = push(Q, 2.15 if not rows else 2.7, .30, 3); V = (Q - P) * 25 * S_ * (.96 if l_ > .02 else .5); P = Q
    return np.array(out_)
def thick(z, x, rho, rows, sew=None):
    """half thickness of the bag at height z and across x; rows = every seam is there, sew = how far each seam has been sewn (0..1 across)"""
    e = np.sqrt(np.clip(1 - (np.abs(x) / W) ** 2.6, 0, 1)); T = .28 + 2.05 * np.clip(rho, 0, 1.5) ** .6; T = T * np.sqrt(np.clip(np.minimum(-z, H + z) / 2.4, 0, 1))
    for i, zs in enumerate(SEAM):
        p = 1. if rows else (0. if sew is None else ss((sew[i] * (2 * W + 1.) - way(i, x)) / 1.1)); T = T * (1 - p * .93 * np.exp(-((z - zs) / 1.15) ** 2))
    return .05 + T * e
def way(i, x):
    """how far along seam i a place is: the needle goes there and back"""
    return x + W if i % 2 == 0 else W - x
def density(P, zs):
    d = np.exp(-((zs[:, None] - P[None, :, 2]) / 2.1) ** 2).sum(1); return d / 4.75
def palette(v):
    """cold to hot"""
    K = np.array([(.01, .01, .05), (.05, .03, .28), (.30, .03, .48), (.68, .10, .38), (.95, .38, .10), (1., .76, .12), (1., 1., .80)]); x = np.clip(v, 0, 1) * (len(K) - 1); i = np.minimum(x.astype(int), len(K) - 2); f = (x - i)[..., None]; return K[i] * (1 - f) + K[i + 1] * f
def sewn(t): return [float(seg(t, SEW0 + i * (SEWD + SEWG), SEW0 + i * (SEWD + SEWG) + SEWD)) for i in range(len(SEAM))]
def scene():
    rng = np.random.default_rng(11); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bg = hexc(BG); world("studio", .66, rot=1.7, tint=(1., .99, .97), bg=bg); bpy.context.scene.cycles.transparent_max_bounces = 40; dn = mat("down", (.92, .90, .86), .62, 0, Sheen_Weight=.5, Sheen_Roughness=.35, Specular_IOR_Level=.2)
    ny = mat("nylon", hexc("#b81f56"), .42, 0, Sheen_Weight=.25, Coat_Weight=.10, Coat_Roughness=.3); n, l, b = nodes(ny); c = N(n, "TexCoord"); w = N(n, "TexNoise"); w.inputs["Scale"].default_value = .55; w.inputs["Detail"].default_value = 5; w.inputs["Distortion"].default_value = 1.2; l.new(c.outputs["Object"], w.inputs[0]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .75; B.inputs["Distance"].default_value = .8; l.new(w.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); pi_ = mat("pipe", hexc("#7d1139"), .5); th = mat("thread", hexc("#ffd026"), .55)
    from s_epaper import clear; film = clear("film", (.985, .99, 1.), .16, 1.30, .42); wd = mat("wood", (.52, .30, .15), .42, 0, Coat_Weight=.3, Coat_Roughness=.2); n, l, b = nodes(wd); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (.06, .9, .9); l.new(c.outputs["Object"], mp.inputs[0]); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 1.7; a.inputs["Detail"].default_value = 7; l.new(mp.outputs[0], a.inputs["Vector"]); r = N(n, "ValToRGB"); e = r.color_ramp.elements; e[0].position = .35; e[0].color = (.36, .19, .09, 1); e[1].position = .68; e[1].color = (.62, .39, .21, 1); l.new(a.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"]); brs = mat("brass", (.95, .68, .27), .40, .72); stl = mat("steel", (.86, .87, .90), .34, .62)
    R_ = S["rail"] = link(D.objects.new("rail", None)); o = obj("bar", prism(rrect(41.4, 4.6, 1.5, 10), -1.1, 1.1, "bar", .35, 4), wd, 40); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 0, 2.6); o.parent = R_; decal("logo", lambda u, v: (-5.6 + 11.2 * u, -1.118 + 0 * u, 2.6 + (v - .5) * 2.844), (.16, .07, .03), .6, 0, 60, 16, R_); hk = tube(spline([(0, 0, 4.7), (0, 0, 9.), (.3, 0, 11.6), (2.4, 0, 13.6), (4.6, 0, 12.2), (4.2, 0, 9.8)], 14), .42, "hook", False, 14, brs); hk.parent = R_
    S["sim"] = [simulate(False, rng), simulate(True, rng)]; zs = S["zs"] = np.linspace(0, -H, RN); S["pan"] = []; nx = 60; xs = S["xs"] = W * np.sin(np.linspace(-1, 1, nx) * math.pi / 2)
    q = tube(spline([(-.36, .14, 0), (-.27, -.02, 0), (0, -.06, 0), (.27, -.02, 0), (.36, .14, 0)], 5), .095, "st", False, 4, th); stm = q.data; q.hide_render = True
    for j, x0 in enumerate(X0):
        d = dict(j=j, e=link(D.objects.new("pan", None)), F=flakes(rng, N0, KT, KP, (2.0, 3.6), 1.0)); d["e"].location = (x0, 0, 0); d["e"].parent = R_; F = lattice(RN, nx, False); d["back"] = fast(np.random.rand(RN * nx, 3), F, "back", ny); d["front"] = fast(np.random.rand(RN * nx, 3), F, "front", film); d["front"].visible_shadow = False; d["hair"] = hairs("fluff", np.zeros((N0 * KT, KP, 3)), .0135, .0055, dn); Q = [(-W, 0, 0), (W, 0, 0), (W, 0, -H), (-W, 0, -H)]; bd = tube([(p[0], p[1], p[2]) for a_, b_ in zip(Q, Q[1:] + Q[:1]) for p in [tuple(lerp(a_[i], b_[i], u) for i in range(3)) for u in np.linspace(0, 1, 40)[:-1]]], .34, "pipe", True, 8, pi_); d["st"] = []
        for o in (d["back"], d["front"], d["hair"], bd): o.parent = d["e"]
        for i, z in enumerate(SEAM):
            q = []
            for s in range(NST): x = -W + .75 + s * (2 * W - 1.5) / (NST - 1); o = link(D.objects.new("st", stm)); o.location = (x, -.16, z); o.parent = d["e"]; q.append((o, x))
            d["st"].append(q)
        for sx in (-1, 1): o = obj("clip", box(2.2, 5.0, 3.0, .25, 3), brs, 40); o.location = (x0 + sx * 5.2, 0, -.2); o.parent = R_
        S["pan"].append(d)
    # the heat camera: a dark frame with a handle, its screen is worked out from the down behind it
    T = S["cam2"] = link(D.objects.new("dev", None)); dk = grime(mat("dev", (.028, .030, .034), .42, 0), .6, .05, .02); fr = obj("fr", prism(rrect(44, 25, 2.6, 12), -1.2, 1.2, "fr", .5, 4), dk, 40); fr.rotation_euler = (math.pi / 2, 0, 0); fr.parent = T; gr = mat("grip", hexc("#f2a516"), .5); o = obj("grip", box(2.4, 3.0, 17, .7, 4), gr, 40); o.location = (-22.6, 0, 0); o.parent = T; o = obj("grip", box(2.4, 3.0, 17, .7, 4), gr, 40); o.location = (22.6, 0, 0); o.parent = T; im = S["im"] = D.images.new("heat", 400, 200, float_buffer=True); im.colorspace_settings.name = "Linear Rec.709"; m = mat("heat", (0, 0, 0), .25, 0, Coat_Weight=.35, Coat_Roughness=.08); n, l, b = nodes(m); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = im; t.interpolation = "Cubic"; l.new(uv.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.; q = grid(2, 2, "scr"); setv(q, np.array([(-20.4, -1.26, -10.2), (20.4, -1.26, -10.2), (-20.4, -1.26, 10.2), (20.4, -1.26, 10.2)])); o = obj("scr", q, m); o.parent = T; S["nz"] = gf(rng.normal(0, 1, (200, 400)), 1.2)
    # a needle with an eye, lying along x, and the thread that follows it
    K = S["ndl"] = link(D.objects.new("ndl", None)); nd = []
    for i in range(41): u = i / 40; r_ = .27 * min(1., (u / .55) ** .75 + .02) if u < .55 else .27 - .04 * (u - .55) / .45; nd.append((r_ if i < 40 else .0, -u * 8.2))
    o = obj("needle", lathe(nd[::-1], 24), stl, 60); o.rotation_euler = (0, math.pi / 2, 0); o.parent = K; o = tube([(-7.55 + .46 * math.cos(a), -.10, .17 * math.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]], .09, "eye", True, 8, stl); o.parent = K; S["tail"] = tube([(i * .1, 0, 0) for i in range(30)], .10, "tail", False, 8, th)
    w_ = obj("wallq", box(900, 2, 900), mat("wallq", bg, .9, 0, Emission_Color=bg, Emission_Strength=.15)); w_.location = (0, 42, 0); 
    for L in (area((-42, -60, 26), (0, 0, -20), 30, 82000, (1., .98, .95)), area((48, -50, -30), (0, 0, -24), 28, 34000, (.94, .97, 1.)), area((0, 26, 24), (0, 0, -20), 26, 22000, (1., 1., 1.))): L.visible_glossy = False
    S["cam"] = Cam(40); S["w1"] = 0
def heat(t, loc, cam, PP):
    """what the screen shows: for every dot the place on the panels behind it, seen from the camera"""
    u, v = np.meshgrid(np.linspace(-20.4, 20.4, 400), np.linspace(-10.2, 10.2, 200)); q = (cam[1]) / (cam[1] - (loc[1] - 1.26)); X = cam[0] + (loc[0] + u - cam[0]) * q; Z = cam[2] + (loc[2] + v - cam[2]) * q - rail(t); out = np.full(X.shape, .06) + .010 * S["nz"]
    for j, x0 in enumerate(X0):
        P = PP[j]; x = X - x0; ins = (np.abs(x) < W + .2) & (Z < .2) & (Z > -H - .2); xi, zi = x[ins], Z[ins]; d = np.zeros(len(xi))
        for p in P: d += np.exp(-((xi - p[0]) ** 2 + (zi - p[2]) ** 2) / 5.2)
        h = .22 + .66 * np.exp(-1.30 * d)
        if j: h = h + sum(.13 * np.exp(-((zi - z) / .45) ** 2) for z in SEAM)
        out[ins] = h + .012 * S["nz"][ins]
    a = np.ones((200, 400, 4), "f4"); a[..., :3] = palette(gf(out, 1.1)); S["im"].pixels.foreach_set(a.ravel()); S["im"].update()
def frame(t):
    w = math.sin; late = t >= CUTS[1] - 1e-6; S["rail"].location = (.5 * w(t * 1.1), 0, rail(t)); S["rail"].rotation_euler = (0, .006 * w(t * 1.3) + .012 * rail(t) * .4, 0); zs, xs = S["zs"], S["xs"]; Zg, Xg = np.meshgrid(zs, xs, indexing="ij"); sw = sewn(t) if late else None; PP = []
    for d in S["pan"]:
        j = d["j"]; sim = S["sim"][j]; P = sim[min(int(round(t * 25)), len(sim) - 1)] if not late or j else S["sim"][0][0]; P = P.copy(); lag = .22 * (rail(t) - rail(max(0, t - .06)))
        if late and j == 0:                                          # the needle pushes the flakes to both sides of every seam
            for i, z in enumerate(SEAM): g = P[:, 2] - z; near = np.clip(1.5 - np.abs(g), 0, None) * np.where(g >= 0, 1, -1); P[:, 2] += near * ss((sw[i] * (2 * W + 1) - way(i, P[:, 0])) / 2.)
        PP.append(P); rho = g1(density(P, zs), 6, mode="nearest"); Tz = thick(Zg, Xg, rho[:, None], j == 1, sw if j == 0 else None); V = np.stack([Xg, Tz * .8, Zg], -1).reshape(-1, 3); setv(d["back"].data, V); V = np.stack([Xg, -Tz, Zg], -1).reshape(-1, 3); setv(d["front"].data, V)
        sq = np.clip(1.22 - .30 * np.interp(-P[:, 2], -zs, rho), .62, 1.1)[:, None, None]; X = P[:, None, None, 0] + d["F"][..., 0]; Z = P[:, None, None, 2] + d["F"][..., 2] * sq - lag; Y = P[:, None, None, 1] + d["F"][..., 1] * .8; X = np.clip(X, -W + .25, W - .25); Z = np.clip(Z, -H + .25, -.25)
        if j or late:
            for i, zz in enumerate(SEAM):                            # threads do not cross a seam
                on = np.ones(X.shape, bool) if j else (way(i, X) < sw[i] * (2 * W + 1.)); c = P[:, None, None, 2] - zz; side = np.where(c >= 0, 1., -1.); bad = on & ((Z - zz) * side < .12); Z = np.where(bad, zz + side * (.12 + .25 * np.abs(Z - zz)), Z)
        lim = np.interp((-Z).ravel(), -zs, np.arange(RN)).round().astype(int).reshape(Z.shape); ix = np.abs(X[..., None] - 0) if False else np.clip(np.searchsorted(xs, X.ravel()), 0, len(xs) - 1).reshape(X.shape); T_ = Tz[lim, ix]; Y = np.clip(Y, -T_ + .07, T_ * .8 - .07); move(d["hair"], np.stack([X, Y, Z], -1).reshape(-1, KP, 3))
        for i, q in enumerate(d["st"]):
            for o, x in q: o.hide_render = bool(not (j == 1 or (late and way(i, x) < sw[i] * (2 * W + NL) - NL - .3)))
    cam = S["cam"]; T = S["cam2"]
    if not late:
        d = io(seg(t, 0, 3.0)); loc = (lerp(7, 2.5, d), lerp(-104, -98, d), lerp(-13, -17, d)); e = io(seg(t, 3.1, 7.0)); loc = (loc[0] - 1.5 * e, loc[1] + 4 * e, loc[2]); cam.at(loc, (0, 0, -18.5), 41, focus=(0, -2, -18), fstop=8.); z = keys(t, (2.95, 30.), (3.85, -10.5), (4.95, -10.5), (5.95, -31.), (6.5, -31.), (7.0, -31.)); T.location = (.25 * w(t * 2.1), -12.5, z + .2 * w(t * 2.7)); T.rotation_euler = (0, .008 * w(t * 1.9), 0); vis = 2.9 < t; [setattr(o, "hide_render", not vis) for o in T.children]; vis and heat(t, T.location, loc, PP); [setattr(o, "hide_render", True) for o in (*S["ndl"].children, S["tail"])]; return
    [setattr(o, "hide_render", True) for o in T.children]; i = next((i for i, s in enumerate(sw) if s < 1.), None); on = i is not None; [setattr(o, "hide_render", not on) for o in (*S["ndl"].children, S["tail"])]
    if on:                                                           # the point of the needle runs along the seam, dips through the cloth and leaves the thread behind
        dr = 1 if i % 2 == 0 else -1; u = sw[i] * (2 * W + NL + 1.) - 1. if t >= SEW0 else -1. - 30 * float(seg(t, SEW0, CUTS[1])) ** 1.5; x = dr * (u - W); wv = math.cos(u / (2 * W - 1.5) * (NST - 1) * TAU * .5); K = S["ndl"]; e_ = rail(t); K.location = (X0[0] + x + .5 * w(t * 1.1), -.72 + .10 * wv, SEAM[i] + e_); K.rotation_euler = (0, .02 * wv, (0 if dr > 0 else math.pi) + dr * .045 * wv); xe = x - dr * 7.6; n_ = 30; q = np.linspace(0, 1, n_); back = np.clip(way(i, xe) + .0, 0, 3.2); px = xe - dr * q * (back if back > .05 else .05); py = -.64 + .46 * q ** 2; tube_move(S["tail"], np.stack([X0[0] + px + .5 * w(t * 1.1), py, SEAM[i] + e_ + .10 * np.sin(q * math.pi) * back / 3.2], 1))
    d = io(seg(t, 9.75, 10.7)); f_ = float(seg(t, 7.3, 9.9)); zf = lerp(-12., -31., f_); cam.at((lerp(-1., 3., d), lerp(-57, -100, d), lerp(zf + 7, -14, d)), (lerp(-7.2, 0, d), 0, lerp(zf, -18.5, d)), lerp(35, 41, d), focus=(lerp(-9, 0, d), -2, lerp(zf, -20, d)), fstop=8.)
