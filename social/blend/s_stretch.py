"""Why some jeans go baggy at the knee: two pieces of denim in steel rings, a steel ball pushes up into both like a knee; the upper cloth keeps the bump, the lower one jumps back flat. Large: two blue yarns are pulled; the cotton one stays long and hangs, the one with a rubbery core (elastane) pulls itself back. Cloth unit 1 mm x 1.6, yarn shots far to the side."""
from kit import *
import numpy as np
DUR = 12.96; SPP = 38; SHUTTER = .4; S = {}; TAU = 2 * math.pi; CUTS = (0., 3.84, 9.28); BG = "#f6c3cf"; R = 27.; RB = 11.; PI_ = .50; ZT, ZL = 34., -30.; XY = 1000.
BLUE, PALE, WHITE = np.array([.012, .030, .105]), np.array([.10, .17, .33]), np.array([.74, .71, .64])
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def rounds(P, r, k):
    """round threads along P (n, m, 3) with radius r"""
    T = np.gradient(P, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; A = np.zeros_like(P); A[..., 2] = 1.; U = np.cross(T, A); U /= np.linalg.norm(U, axis=2, keepdims=True) + 1e-9; W = np.cross(U, T); a = np.arange(k) * TAU / k; return P[:, :, None] + np.asarray(r)[..., None, None] * (np.cos(a)[None, None, :, None] * U[:, :, None] + np.sin(a)[None, None, :, None] * W[:, :, None])
NT, NP, KT = 112, 230, 6
def weave():
    """two sets of threads, 3/1 twill: where each runs and how high it rides at every point"""
    c = (np.arange(NT) - (NT - 1) / 2) * PI_; half = np.sqrt(np.maximum(.5, (R + 1.2) ** 2 - c ** 2)); u = np.linspace(-1, 1, NP)[None] * half[:, None]; j = u / PI_ + (NT - 1) / 2; i = np.arange(NT)[:, None]
    def ride(f):
        a = np.floor(j); q = j - a; q = ss(np.clip((q - .5) * 1.5 + .5, 0, 1)); return f(i, a) * (1 - q) + f(i, a + 1) * q
    over = lambda i, j: np.where((i + j) % 4 == 3, -1., 1.); under = lambda i, j: np.where((i + j) % 4 == 3, 1., -1.); return np.broadcast_to(c[:, None], u.shape), u, ride(over) * .14, ride(under) * .15
def dome(r, H, bag):
    """height of the cloth at radius r when the ball stands H above the ring, or the soft bump that is left"""
    if H <= .02: z = 0 * r; dz = 0 * r
    else:
        a = np.linspace(.01, RB * .999, 400); sl = a / np.sqrt(RB ** 2 - a ** 2); top = H - RB + np.sqrt(RB ** 2 - a ** 2); k = int(np.argmin(np.abs(top - sl * (R - a) * .80))); a0, s0, z0 = a[k], sl[k], top[k]; ri = np.minimum(r, a0); zi = H - RB + np.sqrt(RB ** 2 - ri ** 2); q = np.clip((r - a0) / (R - a0), 0, 1); zo = z0 * (1 - q) ** (s0 * (R - a0) / max(z0, 1e-6)); z = np.where(r < a0, zi, zo)
    zb = bag * np.where(r < R, (1 - np.clip(r / (R * .80), 0, 1) ** 2) ** 2, 0); return np.maximum(z, zb)
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .62, rot=2.1, tint=(1., .98, .97)); rng = np.random.default_rng(4); A = S["A"] = []; E = lambda o, p=None: (setattr(o, "parent", p) if p else None, A.append(o), o)[-1]
    th = mat("thread", (.8, .8, .8), .78, 0, Sheen_Weight=.30, Sheen_Roughness=.5, Specular_IOR_Level=.25); n, l, b = nodes(th); at = N(n, "Attribute"); at.attribute_name = "col"; l.new(at.outputs[0], b.inputs["Base Color"]); uv = N(n, "UVMap"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1., 1., 1); l.new(uv.outputs[0], mp.inputs[0]); wv = N(n, "TexWave", bands_direction="DIAGONAL"); wv.inputs["Scale"].default_value = 1.; l.new(mp.outputs[0], wv.inputs[0]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .45; B.inputs["Distance"].default_value = .06; l.new(wv.outputs[1], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    F = (lattice(NP, KT)[None] + (np.arange(NT) * NP * KT)[:, None, None]).reshape(-1, 4); S["W"] = weave(); S["cl"] = []
    from scipy.ndimage import gaussian_filter as gf
    for z0 in (ZT, ZL):
        q = []
        for w_, base in ((0, BLUE), (1, WHITE)):
            o = E(fast(np.random.rand(NT * NP * KT, 3), F, "cloth", th)); me = o.data; vi = np.zeros(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", vi); U = me.uv_layers.new(name="UVMap"); uu = np.stack(np.broadcast_arrays(np.arange(KT)[None, None] / KT * 3, np.linspace(0, 90, NP)[None, :, None] + np.zeros((NT, 1, 1))), -1).reshape(-1, 2); U.data.foreach_set("uv", uu[vi].astype("f4").ravel()); nz = gf(rng.normal(0, 1, (NT, NP)), (0, 2.2)); nz /= nz.std(); tn = rng.normal(0, 1, (NT, 1)); f = np.clip(.16 + .12 * nz + .07 * tn, 0, .6)[..., None]; c = (base * (1 - f) + PALE * f if w_ == 0 else base * (1 + .05 * nz[..., None])); cc = np.repeat(c.reshape(-1, 3), KT, 0); a = np.ones((len(cc), 4), "f4"); a[:, :3] = cc; me.attributes.new("col", "FLOAT_COLOR", "POINT"); me.attributes["col"].data.foreach_set("color", a.ravel()); q.append(o)
        S["cl"].append((q, z0))
    # the stand: a cream frame with two floors, steel rings, a steel ball on a rod in each
    cr = grime(mat("cream", hexc("#f7efe2"), .34, 0, Coat_Weight=.5, Coat_Roughness=.12), .25, .06, .02); stl = grime(mat("steel", (.74, .75, .77), .33, 1.), .9, .03, .01); chm = mat("ball", (.80, .81, .83), .045, 1.); S["ball"] = []
    for sx in (-1, 1): o = E(obj("post", box(5.4, 7., 176., 1.4, 4), cr, 40)); o.location = (sx * 36.5, 16., -4.)
    for z0 in (ZT, ZL):
        o = E(obj("arm", box(78.4, 7.2, 5.0, 1.2, 4), cr, 40)); o.location = (0, 16.05, z0 - 26.); pl = E(obj("plate", box(67.5, 40., 3.2, 1.0, 4), cr, 40)); pl.location = (0, -2., z0 - 27.)
        rg = lathe([(R - .2, -1.5), (R + 4.4, -1.5), (R + 4.8, -1.1), (R + 4.8, 1.1), (R + 4.4, 1.5), (R + .2, 1.5), (R - .3, 1.1), (R - .3, -1.1), (R - .2, -1.5)], 220); o = E(obj("ring", rg, stl, 40)); o.location = (0, 0, z0 + 1.75); o = E(obj("ring", rg, stl, 40)); o.location = (0, 0, z0 - 1.85)
        for i in range(8): a = TAU * (i + .5) / 8; o = E(obj("bolt", prism([(1.25 * math.cos(q), 1.25 * math.sin(q)) for q in np.linspace(0, TAU, 7)[:-1]], 0, 1.3, "bolt", .15, 2), stl, 40)); o.location = ((R + 2.3) * math.cos(a), (R + 2.3) * math.sin(a), z0 + 3.2)
        for i in range(4): a = TAU * (i + .5) / 4; o = E(obj("leg", lathe([(0, -23.5), (1.1, -23.5), (1.1, -3.2), (0, -3.2)], 30), stl, 40)); o.location = ((R + 2.3) * math.cos(a), (R + 2.3) * math.sin(a), z0)
        o = E(obj("cyl", lathe([(0, 0), (4.6, 0), (5., .4), (5., 7.6), (4.6, 8.), (2.3, 8.), (2.3, 7.), (0, 7.)], 80), stl, 40)); o.location = (0, 0, z0 - 25.5); rod = E(obj("rod", lathe([(0, -20), (1.7, -20), (1.7, 0), (0, 0)], 40), chm, 40)); bl = E(obj("ball", ball_(RB - .55), chm, 180)); S["ball"].append((bl, rod, z0))
    E(decal("logo", lambda u, v: (-11.5 + 23 * u, 12.42 + 0 * u - .0, ZT - 26. + (v - .5) * 5.84 * .68), hexc("#b5263a"), .4)) if False else None; q = E(obj("name", box(40, 2., 9., .8, 4), cr, 40)); q.location = (0, -22.6, ZT - 27.); E(decal("logo", lambda u, v: (-12.5 + 25 * u, -23.64 + 0 * u, ZT - 27. + (v - .5) * 6.35), hexc("#b5263a"), .4))
    bg = hexc(BG); wl = mat("wall", bg, .85); Y_ = np.r_[-500, np.linspace(-300, 60, 20), 60 + 90 * np.sin(np.linspace(0, math.pi / 2, 30)), 150, 150]; Z_ = np.r_[-92, np.full(20, -92.), -92 + 90 * (1 - np.cos(np.linspace(0, math.pi / 2, 30))), 300, 900]; nn = len(Y_); E(fast(np.stack([np.repeat([-900., 900.], nn), np.tile(Y_, 2), np.tile(Z_, 2)], -1), np.stack([np.arange(nn - 1), np.arange(nn - 1) + nn, np.arange(1, nn) + nn, np.arange(1, nn)], -1), "wall", wl))
    A += [area((-120, -130, 150), (0, 0, 0), 70, 620000, (1., .98, .95)), area((140, -110, 40), (0, 0, 0), 70, 260000, (.92, .96, 1.)), area((20, 90, 150), (0, 0, 0), 80, 300000, (1., .97, .96))]
    # --- two yarns between clamps: fibres wound round each other; the lower one round a soft clear core
    G = S["Y"] = []; H = lambda o: (G.append(o), o)[-1]; S["yn"] = []; fb = mat("fibre", (.8, .8, .8), .56, 0, Sheen_Weight=.3, Specular_IOR_Level=.35); n, l, b = nodes(fb); at = N(n, "Attribute"); at.attribute_name = "col"; l.new(at.outputs[0], b.inputs["Base Color"]); k, NX = 8, 150
    for j, (nf, zc) in enumerate(((330, 8.2), (330, -8.2))):
        i = np.arange(nf); FF = (lattice(NX, k)[None] + (np.arange(nf) * NX * k)[:, None, None]).reshape(-1, 4); o = H(fast(np.random.rand(nf * NX * k, 3), FF, "fib", fb)); q = rng.normal(0, 1, (nf, 6)).clip(-2, 2)
        if j == 0: rr = 2.25 * np.sqrt((i + .5) / nf) * (1 + rng.normal(0, .02, nf)); an = i * 2.399963
        else: bd = i % 6; rr = 1.32 + .98 * np.sqrt(rng.uniform(0, 1, nf)); an = bd * TAU / 6 + rng.uniform(-.5, .5, nf) * TAU / 6 * .98
        d = ss((rr / 2.25 - .60 + .06 * q[:, 0]) / .22)[:, None]; c = (WHITE * 1.05 * (1 - d) + BLUE * 2.0 * d) * (.85 + .18 * (q[:, 1:2] * .5 + .5)); cc = np.repeat(c, NX * k, 0); a = np.ones((len(cc), 4), "f4"); a[:, :3] = cc; o.data.attributes.new("col", "FLOAT_COLOR", "POINT"); o.data.attributes["col"].data.foreach_set("color", a.ravel()); S["yn"].append(dict(o=o, rr=rr, an=an, q=q, zc=zc, j=j, sp=(an - (i % 6) * TAU / 6) if j else None, bd=(i % 6) * TAU / 6 if j else None, u0=rng.uniform(-.02, .0, nf), cut=rng.uniform(.2, .9, nf)))
    rub = mat("core", (1., .42, .10), .16, 0, Transmission_Weight=.55, IOR=1.35, Subsurface_Weight=.4, Subsurface_Scale=1.2, Coat_Weight=.6, Emission_Color=(1., .36, .07), Emission_Strength=.18); S["core"] = H(fast(np.random.rand(NX * 40, 3), lattice(NX, 40), "core", rub)); S["NX"] = NX
    S["jaw"] = []
    for zc in (8.2, -8.2):
        for sx in (-1, 1):
            e = link(D.objects.new("jaw", None)); S["jaw"].append((e, sx, zc))
            for s in (-1, 1): o = H(obj("jaw", box(4.2, 7.4, 3.0, .45, 4), stl, 40)); o.parent = e; o.location = (sx * 2.1, 0, s * 2.75); r_ = H(obj("rubber", box(3.9, 6.6, .55, .12, 2), mat("pad", (.03, .03, .035), .7), 40)); r_.parent = e; r_.location = (sx * 2.1, 0, s * 1.30)
            o = H(obj("screw", lathe([(0, 0), (1.5, 0), (1.5, .8), (1.3, 1.), (0, 1.)], 40), stl, 40)); o.parent = e; o.location = (sx * 2.1, 0, 4.25); o = H(obj("arm2", box(60, 2.6, 2.6, .3, 3), stl, 40)); o.parent = e; o.location = (sx * 34, .6, 0); o = H(obj("blk", box(3.4, 6.6, 8.6, .4, 3), stl, 40)); o.parent = e; o.location = (sx * 5.6, .2, 0)
    w_ = H(obj("wy", box(900, 2, 900), mat("wally", bg, .85))); w_.location = (XY, 60, 0); G += [area((XY - 30, -36, 32), (XY, 0, 0), 18, 30000, (1., .98, .95)), area((XY + 32, -34, 4), (XY, 0, 0), 20, 13000, (.94, .97, 1.)), area((XY, 10, 34), (XY, 0, 0), 20, 12000, (1., .97, .95)), area((XY, 20, -5), (XY, 58, 0), 40, 26000, (1., .98, .98))]
    S["cam"] = Cam(28)
def ball_(r): return lathe([(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(0, math.pi, 90)], 120)
PUSH = ((.25, 1.15, 1.95, 2.75), (10.05, 10.55, 10.75, 11.15), (11.25, 11.70, 11.90, 12.35))     # start, up, lets go, down
def hub(t):
    """height of the ball over the ring"""
    z = -14.
    for a, b, c, d in PUSH: z = max(z, lerp(-14., 15.5, io(seg(t, a, b))) if t < c else lerp(15.5, -14., io(seg(t, c, d))) if t < d else -14.)
    return z
def ystretch(t): return keys(t, (4.48, 0.), (5.0, 0.), (6.25, 1.), (6.75, 1.), (7.35, 0.), (7.9, 0.), (8.55, 1.), (8.85, 1.), (9.35, 0.))
def frame(t):
    if t >= CUTS[1] - 1e-6: t += .64                            # the first look at the cloth was too long
    w = math.sin; cam = S["cam"]; k = 1 if 4.48 <= t + 1e-6 < 9.92 else 0; [setattr(o, "hide_render", k == 1) for o in S["A"]]; [setattr(o, "hide_render", k == 0) for o in S["Y"]]
    if k == 0:
        H = hub(t); c, u, z1, z2 = S["W"]
        for i, (q, z0) in enumerate(S["cl"]):
            if i == 0: bag = 3.4 * float(ss((t - .7) / .5)) * (t > .5) + 0.; bag = (6.8 if t > 1.1 else 0.) + (1.4 if t > 10.5 else 0) + (1.2 if t > 11.7 else 0); H_ = max(H, 0.)
            else:
                H_ = max(H, 0.); bag = 0.
                for a, b, cc, d in PUSH:
                    tz = cc + (d - cc) * .50
                    if t > tz: bag = 1.5 * math.exp(-(t - tz) * 9) * w((t - tz) * 46)
            Z = lambda x, y: dome(np.hypot(x, y), H_, 0.) if i else np.maximum(dome(np.hypot(x, y), H_, 0.), (lambda r: bag * (1 - np.clip(r / (R * .86), 0, 1) ** 2) ** 1.6 * (1 + .13 * np.sin(np.arctan2(y, x) * 3 + 1.) * ss((r - 5) / 11) + .10 * np.sin(np.arctan2(y, x) * 7 + r * .2) * ss((r - 7) / 9)) - .6 * np.exp(-((r - R * .86) / 3.) ** 2) * (bag > 1))(np.hypot(x, y)) if bag else 0.)
            zf = (lambda x, y: Z(x, y) + bag * np.where(np.hypot(x, y) < R, 1 - (np.hypot(x, y) / R) ** 2, 0)) if i else Z
            for o, x, y, h in ((q[0], c, u, z1), (q[1], u, c, z2)):
                e = .05; z = zf(x, y); nx = -(zf(x + e, y) - zf(x - e, y)) / (2 * e); ny = -(zf(x, y + e) - zf(x, y - e)) / (2 * e); ln = np.sqrt(nx ** 2 + ny ** 2 + 1); P = np.stack([x + h * nx / ln, y + h * ny / ln, z0 + z + h / ln], -1); setv(o.data, rounds(P, np.full(x.shape, PI_ * .47), KT).reshape(-1, 3))
        for b, r, z0 in S["ball"]: b.location = (0, 0, z0 + H - RB - .1); r.location = (0, 0, z0 + H - 2 * RB + .8); b.rotation_euler = (0, 0, t * .2)
        d = io(seg(t, 0, 4.48)) if t < 4.47 else io(seg(t, 9.92, 13.6)); cam.at((lerp(34, 14, d), lerp(-226, -200, d), lerp(112, 100, d)) if t < 4.47 else (lerp(-28, -12, d), lerp(-208, -188, d), 98), (0, 0, 3.), 33, focus=(0, -18, 2), fstop=7.); return
    s = ystretch(t); L0 = 12.4; L = L0 * (1 + .36 * s); NX = S["NX"]; U = np.linspace(0, 1, NX); first = t < 7.0; perm = .25 * (float(ss((t - 5.2) / 1.0)))
    for e, sx, zc in S["jaw"]: e.location = (XY + (-7.4 + 1.7 if sx < 0 else -7.4 + L - 1.7), 0, zc)
    for y in S["yn"]:
        rest = L0 * (1 + (perm if y["j"] == 0 else 0.)); slack = max(0., rest / L - 1.); sag = L * math.sqrt(max(0., 3 / 8 * slack)); sag *= 1 + .05 * w((t - 7.2) * 9) * math.exp(-max(0, t - 7.2) * 2.) * (t > 7.2); xx = L * U; u_ = np.clip((xx - 1.9) / (L - 3.8), 0, 1); u_ = u_ - .05 * np.sin(TAU * u_) * 0; zz = -4 * sag * .86 * np.clip(u_ * (1 - u_) - .012, 0, 1) * 1.05; zz = np.convolve(np.pad(zz, 4, mode="edge"), np.ones(9) / 9, "valid"); C = np.stack([XY - 7.4 + xx, 0 * U, y["zc"] + zz], -1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); Nn = np.stack([-T[:, 2], 0 * U, T[:, 0]], -1); st = L / L0 if y["j"] else max(L, rest) / L0
        q = y["q"]; grip = np.clip(np.minimum(U, 1 - U) / .17, 0, 1); flat = .50 + .50 * ss((grip - .35) / .65)
        if y["j"] == 0: r = y["rr"][:, None] * st ** -.62 * (1 + .03 * q[:, 2:3] * np.sin(U * 21 + q[:, 3:4] * 4)) + .05 * np.sin(U * 33 + q[:, 4:5] * 6); a = y["an"][:, None] + TAU * 2.3 * U + .05 * np.sin(U * 17 + q[:, 5:6] * 5)
        else: wd = lerp(1.0, .44, s); r = (1.05 + (y["rr"][:, None] - 1.32) * (1.05 - .30 * s) + .12) * lerp(1., .90, s) * (1 + .03 * q[:, 2:3] * np.sin(U * 23 + q[:, 3:4] * 4)) + .05 * np.sin(U * 31 + q[:, 4:5] * 6) * (1 - .5 * s); a = y["bd"][:, None] + y["sp"][:, None] * wd + TAU * 2.6 * U + .05 * np.sin(U * 17 + q[:, 5:6] * 5)
        P = C[None] + (r * np.cos(a) * flat)[..., None] * Nn[None] + (r * np.sin(a) / flat ** .6)[..., None] * np.array((0, 1., 0)); rad = np.full(r.shape, .125 if y["j"] == 0 else .118); setv(y["o"].data, rounds(P, rad, 8).reshape(-1, 3))
    zc = -8.2; C = np.stack([XY - 7.4 + L * U, 0 * U, zc + 0 * U], -1)[None]; setv(S["core"].data, rounds(C, np.full((1, NX), 1.12 * lerp(1., .84, s)), 40).reshape(-1, 3))
    d = io(seg(t, 4.48, 9.92)); cam.at((XY + 3.5 - 5 * d, -70 + 4 * d, 5 - 3 * d), (XY + .3, 0, -.9), 31, focus=(XY, -1.8, 0), fstop=3.2)
