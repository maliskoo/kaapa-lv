"""Why one USB-C cable charges fast and the other slowly although they look the same: a blade cuts both, the wires fan out: four thin ones above, thick ones and a whole bundle under a braid below. In the plugs: the charger sends a question down a wire; the small chip in the good plug answers, in the plain one nobody does. Two phones fill up. Millimetres; the cut is y = 0 and looks at us; three places far apart."""
from kit import *
import numpy as np, s_usbc as U
from PIL import Image, ImageDraw, ImageFont
DUR = 13.6; SPP = 38; SHUTTER = .4; S = {}; TAU = 2 * math.pi; CUTS = (0., 6.56, 10.56); BG = "#c9b6f0"; ZC = (6.6, -6.6); XP, XD = 600., 1500.; CUT = 1.14; BACK = 10.
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def rounds(P, r, k):
    T = np.gradient(P, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; A = np.zeros_like(P); A[..., 2] = 1.; X = np.cross(T, A); X /= np.linalg.norm(X, axis=2, keepdims=True) + 1e-9; W = np.cross(X, T); a = np.arange(k) * TAU / k; return P[:, :, None] + np.asarray(r)[..., None, None] * (np.cos(a)[None, None, :, None] * X[:, :, None] + np.sin(a)[None, None, :, None] * W[:, :, None])
RED, BLK, GRN, WHT = "#d8202a", "#17181b", "#1fa35a", "#eeeae2"
WA = [(-.50, .42, .44, .20, RED), (.50, -.42, .44, .20, BLK), (.46, .46, .33, .12, GRN), (-.46, -.48, .33, .12, WHT)]
WB = [(.72 * math.cos(a), .72 * math.sin(a), .50, .35, c) for a, c in ((math.pi * .75, RED), (math.pi * .25, RED), (-math.pi * .25, BLK), (-math.pi * .75, BLK))] + [(1.52 * math.cos(a), 1.52 * math.sin(a), .25, .11, c) for a, c in zip(np.arange(11) / 11 * TAU + .2, ("#2f6bff", "#f4b81c", GRN, WHT, "#8a3fd0", "#f07a1f", "#7a4a2b", "#9aa0a8", "#35c3e8", "#f26d9c", "#2f6bff"))]
NY = 46
class Bundle:
    """wires of one cable: coloured skins, copper inside; e = how far they have fanned out"""
    def __init__(s, W, zc, rj, ri, braid, mats, rng):
        s.zc, s.rj, s.L = zc, rj, []; cu = mats["cu"]; s.y = np.r_[0, .03, np.linspace(.12, BACK + 2, NY - 8), np.linspace(BACK + 3.5, 46, 6)]
        for x, z, r, c, col in W:
            ny = len(s.y); sk = fast(np.random.rand(ny * 20, 3), lattice(ny, 20), "skin", mats["ins"](col)); st = 7 if c > .15 else 3; h = [(0, 0)] + [(math.cos(a), math.sin(a)) for a in np.arange(6) / 6 * TAU] if st == 7 else [(.58 * math.cos(a), .58 * math.sin(a)) for a in np.arange(3) / 3 * TAU]; rs = c / 3 if st == 7 else c / 2.15; F = (lattice(ny, 9)[None] + (np.arange(st) * ny * 9)[:, None, None]).reshape(-1, 4); co = fast(np.random.rand(st * ny * 9, 3), F, "strand", cu); s.L.append((x, z, r, c, sk, co, np.array(h) * (2 * rs if st == 7 else c), rs, rng.normal(0, 1, 4)))
        s.br = None
        if braid:
            n = 110; ny = len(s.y); F = (lattice(ny, 5)[None] + (np.arange(n) * ny * 5)[:, None, None]).reshape(-1, 4); s.br = fast(np.random.rand(n * ny * 5, 3), F, "braid", mats["tin"]); s.ba = np.arange(n) / n * TAU; s.bd = np.where(np.arange(n) % 2, 1., -1.); s.bq = rng.normal(0, 1, (n, 3)); s.bn = n
        n = 26 if not braid else 30; ny = len(s.y); F = (lattice(ny, 5)[None] + (np.arange(n) * ny * 5)[:, None, None]).reshape(-1, 4); s.fl = fast(np.random.rand(n * ny * 5, 3), F, "filler", mats["cot"]); q = rng.uniform(0, 1, (4000, 2)) * 2 - 1; q *= ri * .95; ok = np.hypot(q[:, 0], q[:, 1]) < ri * .92
        for x, z, r, *_ in W: ok &= np.hypot(q[:, 0] - x, q[:, 1] - z) > r + .07
        q = q[ok]; keep = []
        for p in q:
            if all((p[0] - a[0]) ** 2 + (p[1] - a[1]) ** 2 > .022 for a in keep): keep.append(p)
            if len(keep) == n: break
        while len(keep) < n: keep.append(keep[-1] * .99)
        s.fp = np.array(keep); s.fq = rng.normal(0, 1, (n, 3)); s.ri = ri; s.jk = obj("jacket", lathe([(ri, 0), (rj - .10, 0), (rj, .10), (rj, 60), (ri, 60), (ri, 0)], 120), mats["jk"], 40); s.jk.rotation_euler = (-math.pi / 2, 0, 0)
    def objs(s): return [q for w in s.L for q in (w[4], w[5])] + [s.fl, s.jk] + ([s.br] if s.br else [])
    def at(s, e, t):
        y = s.y; u = np.clip((BACK - y) / BACK, 0, 1); f = e * u ** 1.7; s.jk.location = (0, BACK * .82 * e, s.zc)
        for x, z, r, c, sk, co, h, rs, q in s.L:
            d = math.hypot(x, z); k = (2.5 if s.br else 2.3) * f; X = x * (1 + k) + .25 * q[0] * f + .05 * f * math.sin(t * 2 + q[2]); Z = s.zc + z * (1 + k) + .25 * q[1] * f - .5 * f * u; cut = 2.3 * e; Y = np.maximum(y, 0); P = np.stack([X, Y, Z], -1); ys = np.r_[cut, cut + .03, y[2:]]; ys = np.maximum(ys, cut + np.arange(len(y)) * .004); I = lambda a: np.interp(ys, y, a); Ps = np.stack([I(X), ys, I(Z)], -1); ra = np.full(len(y), r); ra[0] = c * .98; setv(sk.data, rounds(Ps[None], ra[None], 20).reshape(-1, 3)); tw = y * .55; A = np.stack([np.cos(tw), np.sin(tw)]); fr = 1 + .55 * e * np.clip((cut - y) / 2.3, 0, 1) ** 1.5; hx, hz = h[:, :1] * A[0] - h[:, 1:] * A[1], h[:, :1] * A[1] + h[:, 1:] * A[0]; C = np.stack([X + hx * fr, np.broadcast_to(Y, hx.shape), Z + hz * fr], -1); rr = np.full(hx.shape, rs * .98); rr[:, 0] = .002; setv(co.data, rounds(C, rr, 9).reshape(-1, 3))
        g = e * u ** 1.25; R = s.fp * 1.; ang = np.arctan2(R[:, 1], R[:, 0]); rad = np.hypot(R[:, 0], R[:, 1]); X = R[:, :1] * (1 + 1.5 * g) + .5 * s.fq[:, :1] * g * np.sin(y * .5 + s.fq[:, 2:]); Z = s.zc + R[:, 1:] * (1 + 1.5 * g) + .5 * s.fq[:, 1:2] * g * np.cos(y * .4 + s.fq[:, 2:]) - 1.3 * g * u; Yf = np.broadcast_to(y * 1. + 3.2 * g * (1 - y / 46), X.shape); rr = np.full(X.shape, .055); rr[:, 0] = .002; setv(s.fl.data, rounds(np.stack([X, Yf, Z], -1), rr, 5).reshape(-1, 3))
        if s.br:
            g = e * u ** 1.1; a = s.ba[:, None] + s.bd[:, None] * y * .33 * (1 - .8 * e * (u > 0)) + .06 * s.bq[:, :1] * g; r = s.ri - .09 + .03 * s.bd[:, None] + 3.4 * g ** 1.25 * (1 + .12 * s.bq[:, 1:2]); Y = y + 4.2 * g ** 1.6; rr = np.full(a.shape, .040); rr[:, 0] = .002; setv(s.br.data, rounds(np.stack([r * np.cos(a), np.broadcast_to(Y, a.shape), s.zc + r * np.sin(a)], -1), rr, 5).reshape(-1, 3))
def battery(v, good):
    """a phone lying on its side: a battery that fills"""
    W, H = 1180, 560; im = Image.new("RGB", (W, H), "#0b0d14"); d = ImageDraw.Draw(im); x0, y0, x1, y1 = 130, 130, 760, 430; d.rounded_rectangle([x0, y0, x1, y1], 54, outline="#f4f5f8", width=14); d.rounded_rectangle([x1 + 16, 226, x1 + 46, 334], 14, fill="#f4f5f8"); c = "#35d07f" if good else "#ffb21c"; w = int((x1 - x0 - 56) * v); d.rounded_rectangle([x0 + 28, y0 + 28, x0 + 28 + max(w, 40), y1 - 28], 30, fill=c); f = ImageFont.truetype(os.path.join(HERE, "..", "fonts", "kaapa-pdf-bold.ttf"), 122); s = f"{round(v * 100)} %"; b = d.textbbox((0, 0), s, font=f); d.text((1000 - (b[2] - b[0]) / 2 - b[0], 280 - (b[3] - b[1]) / 2 - b[1]), s, font=f, fill="#f4f5f8"); return np.asarray(im, "f4") / 255
def putimg(img, a): img.pixels.foreach_set(np.concatenate([a[::-1], np.ones((*a.shape[:2], 1), "f4")], -1).ravel()); img.update()
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bg = hexc(BG); world("studio", .72, rot=2.3, tint=(1., .99, .98), bg=bg); rng = np.random.default_rng(8); ins = {}
    def im_(c):
        if c not in ins: ins[c] = mat("ins", hexc(c), .34, 0, Coat_Weight=.3, Coat_Roughness=.15)
        return ins[c]
    jk = grime(mat("jacket", (.83, .83, .82), .46, 0, Subsurface_Weight=.06, Subsurface_Scale=.4), .9, .05, .03); M = dict(cu=mat("copper", (.93, .48, .27), .22, 1.), tin=mat("tin", (.74, .74, .76), .24, 1.), cot=mat("cotton", (.90, .88, .83), .8), ins=im_, jk=jk); A = S["A"] = []; E = lambda o: (A.append(o), o)[-1]; steel = grime(mat("shell", (.76, .77, .80), .30, .85), 1.2, .02); white = mat("white", (.86, .86, .85), .40, 0, Subsurface_Weight=.08, Subsurface_Scale=.6); dk = mat("dark", "#121317", .5); gold = mat("gold", (1., .68, .28), .25, .9)
    S["bn"] = [Bundle(WA, ZC[0], 1.95, 1.50, False, M, rng), Bundle(WB, ZC[1], 2.35, 1.98, True, M, rng)]; A += [o for b in S["bn"] for o in b.objs()]; S["pl"] = []
    for j, zc in enumerate(ZC):
        R = link(D.objects.new("plug", None)); R.rotation_euler = (0, 0, math.pi); S["pl"].append((R, zc))
        for o in (obj("sh", U.tubeform(8.25, 2.40, 1.18, 7.62, 1.80, .88, -6.8, 0, -6.3), steel, 40), obj("hs", U.along(prism(rrect(11.0, 5.2, 2.3, 20), 0, 17.5, "hs", .55, 6)), white, 50), obj("tong", box(6.9, 5.2, .62, .08, 2), dk, 40), obj("rel", U.along(lathe([(0, 0), (1.9 if j == 0 else 2.3, 0), (2.5, .6), (2.5, 5.2), (2.1, 6.), (0, 6.)], 60)), white, 50)): o.parent = R; E(o); o.location = {"sh": (0, 31.2, 0), "hs": (0, 7.0, 0), "tong": (0, 27.9, 0), "rel": (0, .05, 0)}[o.name.split(".")[0]]
        for i in range(12):
            for s in (-1, 1): o = E(obj("pin", box(.28, 4.2, .05), gold)); o.parent = R; o.location = ((i - 5.5) * .5, 28., s * .33)
    bl = E(obj("blade", prism([(-26, 0), (26, 0), (26, 44), (-26, 44)], -.35, .35, "blade", .04, 1), grime(mat("blade", (.70, .71, .74), .20, 1.), .12, .05, .01), 30)); bl.rotation_euler = (math.pi / 2, 0, 0); S["blade"] = bl; lg = E(decal("logo", lambda u, v: (-8 + 16 * u, 24 + (v - .5) * 4.06, .365 + 0 * u), (.05, .05, .06), .5, .2, 60, 16, bl)); wl = E(obj("wallc", box(600, 2, 600), mat("wallc", bg, .9, 0, Emission_Color=bg, Emission_Strength=.12))); wl.location = (0, 70, 0)
    A += [area((-34, -42, 40), (0, 0, 0), 24, 46000, (1., .98, .95)), area((40, -36, 4), (0, 0, 0), 22, 20000, (.94, .97, 1.)), area((0, 30, 46), (0, 20, 0), 24, 18000, (1., 1., 1.))]
    # --- the boards inside the plugs: above without, below with the chip
    B = S["B"] = []; F = lambda o: (B.append(o), o)[-1]; pcb = grime(mat("pcb", hexc("#14513c"), .32, 0, Coat_Weight=.6), 2., .05); S["pu"] = []; lit = S["lit"] = {}
    def glow(n_, c, e=0.): m = mat(n_, hexc(c), .3, 0, Coat_Weight=.5, Emission_Color=hexc(c)); nodes(m)[2].inputs["Emission Strength"].default_value = e; lit[n_] = nodes(m)[2].inputs["Emission Strength"]; return m
    for j, zc in enumerate((8.2, -8.2)):
        y0 = 0.; X = lambda x: XP + x; o = F(obj("bd", prism(rrect(10.4, 17.5, .8, 6), -.4, .4, "bd", .05, 2), pcb, 40)); o.location = (XP, 0, zc); o = F(obj("sh", U.tubeform(8.25, 2.40, 1.18, 7.62, 1.80, .88, -6.8, 0, -6.3), steel, 40)); o.rotation_euler = (0, 0, math.pi); o.location = (XP, -15.3, zc)
        for i in range(8): x = (i - 3.5) * 1.12; o = F(obj("pad", box(.62, 1.9, .06, .02, 1), gold)); o.location = (X(x), -7.3, zc + .42)
        Wr = [(-3.4, RED, .62 if j else .36), (3.4, BLK, .62 if j else .36), (-1.15, "#35c3e8", .30), (1.15, GRN, .26)] + ([(-4.5 + 9 * k / 1, c, .22) for k, c in ((0, "#f4b81c"), (1, "#8a3fd0"))] if j else [])
        for x, c, r in Wr: m = glow(f"w{j}{c}", c) if c in (RED, "#35c3e8") else im_(c); P = spline([(X(x), 6.4, zc + .55 + r), (X(x), 9., zc + .6 + r), (X(x * .8), 13, zc + .5 + r * .5), (X(x * .5), 20, zc + .2), (X(x * .42), 40, zc)], 14); F(tube(P, r, "wr", False, 10, m)); cu_ = F(tube([(X(x), 4.9, zc + .50 + r * .55), (X(x), 6.5, zc + .55 + r)], r * .55, "cu", False, 8, M["cu"])); o = F(obj("solder", lathe([(0, .75), (.3, .68), (.62, .35), (.85, 0), (0, 0)], 30), M["tin"], 180)); o.location = (X(x), 5.2, zc + .38); o.scale = (1, 1.25, .9)
        jt = F(tube([(XP, 12.5, zc), (XP, 48, zc)], 1.95 if j == 0 else 2.35, "jk", False, 20, jk)); tr = mat("trace", hexc("#2b8a66"), .3, 0, Coat_Weight=.6); gl = glow(f"t{j}", "#35c3e8"); F(tube([(X(-1.15), 5.0, zc + .42), (X(-1.15), 1.9, zc + .42), (X(-.5), 1.2, zc + .42)], .10, "trc", False, 4, gl))
        for a, b in ((-3.4, -3.1), (3.4, 3.1), (1.15, 1.2)): F(tube([(X(a), 5., zc + .41), (X(a), -1., zc + .41), (X(b), -3, zc + .41), (X(b), -6.6, zc + .41)], .16 if abs(a) > 2 else .08, "trc", False, 4, tr))
        if j:
            ch = F(obj("chip", prism(rrect(4.6, 4.0, .18, 4), 0, 1.05, "chip", .07, 2), grime(mat("chipm", (.020, .021, .024), .42), 3., .05), 40)); ch.location = (XP, -1.1, zc + .42); F(decal("logo", lambda u, v: (XP - 1.72 + 3.44 * u, -1.1 + (v - .5) * .874, zc + 1.482 + 0 * u), (.86, .87, .88), .5)); rg = F(obj("ring", lathe([(0, 0), (.16, 0), (.16, .03), (0, .03)], 24), glow("led", "#38e08a"))); rg.location = (XP + 1.85, .45, zc + 1.47); S["lp"] = D.lights.new("lp", "POINT"); S["lp"].color = (.2, 1., .5); S["lp"].shadow_soft_size = .3; F(link(D.objects.new("lp", S["lp"]))).location = (XP + 1.2, 1.5, zc + 3.2)
            for i in range(5):
                for s in (-1, 1): o = F(obj("leg", box(.5, .26, .12, .02, 1), M["tin"])); o.location = (XP + s * 2.42, -2.7 + i * .8, zc + .47)
        else:
            for i in range(5):
                for s in (-1, 1): o = F(obj("fp", box(.7, .34, .05, .01, 1), gold)); o.location = (XP + s * 2.3, -2.7 + i * .8, zc + .42)
            o = F(obj("silk", grid(2, 2, "silk"), mat("silkm", (.62, .74, .68), .6))); fr = [(-2.0, -3.3), (2.0, -3.3), (2.0, 1.1), (-2.0, 1.1), (-2.0, -3.3)]; D.objects.remove(B.pop()); F(tube([(XP + a, b, zc + .41) for a, b in fr], .05, "silk", False, 2, mat("silkm", (.75, .86, .80), .6)))
    pg, qg = glow("pulse", "#8fe9ff", 9.), glow("reply", "#4dff9a", 9.); cg = glow("amp", "#ffd23c", 2.2); me = lathe([(0, -.9), (.20, -.75), (.27, -.3), (.27, .3), (.20, .75), (0, .9)], 20)
    for j in (0, 1):
        for k, m in enumerate((pg, qg)): mm = me.copy(); mm.materials.clear(); mm.materials.append(m); o = F(obj("pl", mm, None, 180)); o.visible_shadow = False; S["pu"].append((o, j, k))
    bm_ = lathe([(.40 * math.sin(a), -.40 * math.cos(a)) for a in np.linspace(0, math.pi, 12)], 18); bm_.materials.append(cg); S["amp"] = [(F(obj("amp", bm_, None, 180)), j, i) for j, n in ((0, 5), (1, 16)) for i in range(n)]
    w2 = F(obj("wallp", box(600, 2, 600), mat("wallp", tuple(.30 * q for q in bg), .9))); w2.location = (XP, 60, 0); B += [area((XP - 30, -34, 40), (XP, 0, 0), 20, 24000, (1., .97, .94)), area((XP + 34, -26, 14), (XP, 0, 0), 20, 9000, (.86, .93, 1.)), area((XP, 30, 34), (XP, 4, 0), 18, 9000, (.95, .97, 1.))]
    # --- two phones on their sides
    C = S["D"] = []; G = lambda o: (C.append(o), o)[-1]; fr_ = grime(mat("phf", (.20, .21, .24), .26, .9), .05, .05); S["im"] = []
    for j, zc in enumerate((46., -46.)):
        o = G(obj("phone", prism(rrect(150, 74, 11, 20), -4, 4, "phone", 1.6, 5), fr_, 40)); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (XD, 0, zc); o = G(obj("glassb", prism(rrect(145, 69, 9, 20), 0, .3, "gb", .1, 2), mat("gb", (.004, .004, .006), .05, 0, Coat_Weight=1.), 40)); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (XD, -4.0, zc); im = D.images.new(f"bat{j}", 1180, 560, float_buffer=False); m = mat(f"scr{j}", (0, 0, 0), .3); n, l, b = nodes(m); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = im; l.new(uv.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.; q = grid(2, 2, "scr"); setv(q, np.array([(XD - 69, -4.45, zc - 32.7), (XD + 69, -4.45, zc - 32.7), (XD - 69, -4.45, zc + 32.7), (XD + 69, -4.45, zc + 32.7)])); G(obj("scr", q, m)); S["im"].append(im)
        hs = G(obj("hs", U.along(prism(rrect(11.0, 5.2, 2.3, 20), 0, 19., "hs", .55, 6)), white, 50)); hs.rotation_euler = (0, 0, -math.pi / 2); hs.location = (XD + 77.5, 0, zc); G(tube(spline([(XD + 94, 0, zc), (XD + 104, 0, zc), (XD + 118, 0, zc - 4), (XD + 150, 4, zc - 22)], 16), 2.0 if j == 0 else 2.4, "cb", False, 14, jk))
    w3 = G(obj("walld", box(3000, 4, 3000), mat("walld", bg, .9, 0, Emission_Color=bg, Emission_Strength=.1))); w3.location = (XD, 60, 0); C += [area((XD - 150, -210, 190), (XD, 0, 0), 120, 1100000, (1., .98, .95)), area((XD + 190, -180, 0), (XD, 0, 0), 120, 420000, (.94, .97, 1.))]; S["cam"] = Cam(30)
def frame(t):
    w = math.sin; cam = S["cam"]; k = max(i for i, c in enumerate(CUTS) if t >= c - 1e-6)
    for L, on in ((S["A"], k == 0), (S["B"], k == 1), (S["D"], k == 2)): [setattr(o, "hide_render", not on) for o in L]
    if k == 0:
        # the blade goes down through both; what was in front of it falls
        zb = keys(t, (.55, 30.), (CUT - .10, 12.)) if t < CUT - .10 else 12. - 420 * (t - CUT + .10) ** 1.35; S["blade"].location = (1.5, .36, zb); S["blade"].hide_render = S["blade"].location.z < -70; off = [CUT - .10 + ((12. - z) / 420) ** (1 / 1.35) for z in ZC]
        for (R, zc), t0, q in zip(S["pl"], off, (1, -1)): u = max(0., t - t0); R.location = (.6 * q * u, -.10 - 16 * u, zc - 330 * u * u); R.rotation_euler = (1.9 * u, .8 * q * u, math.pi + .4 * q * u); [setattr(o, "hide_render", R.location.z < -75) for o in R.children]
        for b, t1, t2 in zip(S["bn"], (2.35, 2.75), (3.55, 4.15)): b.at(float(io(seg(t, t1, t2))) * (1 + .05 * math.exp(-max(0, t - t2) * 4) * w((t - t2) * 16) * (t > t2)), t)
        d = io(seg(t, .9, 2.3)); e = io(seg(t, 2.3, 6.5)); cam.at((lerp(lerp(-50, -16, d), 9, e), lerp(lerp(-78, -66, d), -64, e), lerp(lerp(26, 9, d), 3, e)), (lerp(1.5, 0, d), lerp(-15, 0, d), 0), lerp(37, 26, d) - 2.5 * e, focus=(0, lerp(-20, .5, d), 0), fstop=5.6); return
    if k == 1:
        t0 = CUTS[1]
        for o, j, kind in S["pu"]:
            zc = (8.2, -8.2)[j]; q = keys(t, (t0 + .25, 0.), (t0 + 1.0, 1.)) if kind == 0 else keys(t, (t0 + 1.45, 1.), (t0 + 2.1, 0.)); vis = (t0 + .25 < t < (t0 + 1.9 if j == 0 else t0 + 1.05)) if kind == 0 else (j == 1 and t0 + 1.45 < t < t0 + 2.1); o.hide_render = not vis; P = [(XP - .5, 34, zc), (XP - .6, 20, zc + .5), (XP - .92, 13, zc + 1.0), (XP - 1.15, 9, zc + 1.25), (XP - 1.15, 5.2, zc + 1.0), (XP - 1.15, 2.4, zc + .75), (XP - .75, 1.3, zc + .75)]; s = np.linspace(0, 1, len(P)); p = [float(np.interp(q, s, [a[i] for a in P])) for i in range(3)]; p2 = [float(np.interp(min(1, q + .02), s, [a[i] for a in P])) for i in range(3)]; v = Vector(p2) - Vector(p); o.location = p; fade = 1. if not (j == 0 and t > t0 + 1.05) else max(.02, 1 - (t - t0 - 1.05) / .8) * (1 if int((t - t0) * 12) % 2 else .55); o.scale = (fade,) * 3
            if v.length > 1e-4: o.rotation_mode = "QUATERNION"; o.rotation_quaternion = v.to_track_quat("Z", "Y")
        an = float(ss((t - t0 - 1.05) / .12)); S["lit"]["led"].default_value = 14 * an; S["lp"].energy = 90 * an; S["lit"]["t1"].default_value = 1.4 * an; S["lit"]["t0"].default_value = .9 * max(0., 1 - abs(t - t0 - 1.1) / .25); on = float(ss((t - t0 - 2.15) / .3)); S["lit"]["w1" + RED].default_value = .55 * on; S["lit"]["w0" + RED].default_value = .10 * on
        for o, j, i in S["amp"]: n, v = ((5, 7.), (16, 21.))[j]; u = ((t - t0) * v / 52 + i / n) % 1.; y = 40 - 52 * u; zc = (8.2, -8.2)[j]; r = (.36, .62)[j]; yy = [-7, -3, 6.4, 9, 13, 20, 40]; x = float(np.interp(y, yy, [-3.1, -3.1, -3.4, -3.4, -2.72, -1.7, -1.43])); z = zc + float(np.interp(y, yy, [.9, .9, .55 + 2 * r + .3, .6 + 2 * r + .3, .5 + 1.5 * r + .3, .2 + r + .3, r])); o.hide_render = not (t > t0 + 2.2 + (1 - u) * 0 and -7 < y < 12.3) or on < .5; o.location = (XP + x, y, z); o.scale = ((.55, 1.)[j],) * 3
        d = io(seg(t, t0, CUTS[2])); cam.at((XP - 15 + 9 * d, -40 + 1.5 * d, 27 - 2 * d), (XP - .3, 1.2, .2), 37, focus=(XP, 0, 0), fstop=5.6); return
    u = seg(t, CUTS[2] + .25, 13.45); putimg(S["im"][0], battery(.04 + .13 * u, False)); putimg(S["im"][1], battery(.04 + .78 * (1 - (1 - u) ** 1.35), True)); d = io(seg(t, CUTS[2], 13.6)); cam.at((XD + 42 - 30 * d, -395 + 20 * d, 26 - 14 * d), (XD + 7, 0, 0), 45, focus=(XD, -4, 0), fstop=8.)
