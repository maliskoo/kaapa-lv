"""Why thread does not fall apart although cotton fibres are only about three centimetres long: a loose strand of cotton lets a weight go, the same strand twisted holds it. Units: cm. The strand is made of real curves, one for each fibre."""
from kit import *
import numpy as np
from s_velvet import hairs, move
from s_pleat import smooth
DUR = 11.1; SPP = 44; SHUTTER = .35; S = {}; CUTS = (0., 4.1, 8.8); BG = "#4f78bd"; TAU = 2 * math.pi
LEN, TOP, NF, NP, STAPLE = 17., 17., 15000, 20, 3.1     # strand, height of the upper clamp above the weight's, fibres, points on each, their length
R0, R1, TWIST = .58, .185, 2.75                          # loose and twisted radius, turn per centimetre of the finished yarn
BRK = 8.2
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def scene():
    rng = np.random.default_rng(5); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bg = hexc(BG); world("studio", .55, rot=1.2, tint=(1., .98, .95), bg=bg)
    # fibres: where the middle lies, how far from the axis, how they wander, which ones stick out
    q = S["q"] = {}; q["c"] = rng.uniform(-1.2, LEN + 1.2, NF); q["L"] = STAPLE * rng.uniform(.72, 1.18, NF); q["r"] = np.sqrt(rng.random(NF)) * np.where(rng.random(NF) < .22, rng.uniform(1., 1.35, NF), 1.); q["a"] = rng.uniform(0, TAU, NF); q["tilt"] = rng.normal(0, .16, NF); q["dr"] = rng.normal(0, .10, NF); q["w"] = rng.uniform(0, TAU, (NF, 4)); q["f"] = rng.uniform(1.4, 5.2, (NF, 2)); q["wa"] = rng.uniform(.3, 1., (NF, 2)); q["n"] = rng.normal(0, 1, (NF, 3)); q["fly"] = np.where(rng.random(NF) < .24, rng.gamma(1.6, .42, NF), .06 * rng.random(NF)); q["k"] = rng.uniform(5., 13., (NF, 2)); q["kw"] = rng.uniform(0, TAU, (NF, 2)); q["ka"] = rng.gamma(2., .5, NF); q["end"] = rng.integers(0, 2, NF)
    q["lump"] = [(rng.uniform(.5, 1.5), rng.uniform(0, TAU), rng.uniform(.03, .07)) for _ in range(6)]
    cm = mat("cotton", (.90, .87, .80), .62, 0, Sheen_Weight=.35, Sheen_Roughness=.4, Specular_IOR_Level=.35, Subsurface_Weight=0.); nn, l, b = nodes(cm); hi = N(nn, "HairInfo"); mr = N(nn, "MapRange"); mr.inputs[3].default_value = .86; mr.inputs[4].default_value = 1.08; l.new(hi.outputs["Random"], mr.inputs[0]); hs = N(nn, "HueSaturation"); hs.inputs["Color"].default_value = (.90, .87, .80, 1); l.new(mr.outputs[0], hs.inputs["Value"]); l.new(hs.outputs[0], b.inputs["Base Color"]); S["str"] = hairs("cotton", np.zeros((NF, NP, 3)), .0036, .0028, cm)
    # brass and wood
    br = grime(mat("brass", (.80, .53, .20), .27, 1.), .7, .035); dk = grime(mat("steel", (.42, .43, .45), .30, 1.), 3., .07); wd = mat("maple", (.72, .50, .30), .42, 0, Coat_Weight=.25, Coat_Roughness=.2); nn, l, b = nodes(wd); c = N(nn, "TexCoord"); mp = N(nn, "Mapping"); mp.inputs["Scale"].default_value = (.10, 1.5, 1.5); l.new(c.outputs["Object"], mp.inputs[0]); a = N(nn, "TexNoise"); a.inputs["Scale"].default_value = 1.8; a.inputs["Detail"].default_value = 7; l.new(mp.outputs[0], a.inputs["Vector"]); mx = N(nn, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.56, .35, .18, 1); mx.inputs[7].default_value = (.78, .56, .34, 1); l.new(a.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"])
    def clamp(name, up):
        """two brass jaws and a knurled screw; the strand comes out at z = 0 and goes up (up = 1) or down"""
        g = link(D.objects.new(name, None)); P = []
        for s_ in (-1, 1): o = obj("jaw", box(2.1, .42, 1.5, .09, 4), br, 40, g); o.location = (0, s_ * .36, -up * .75); P.append(o)
        o = obj("back", box(2.1, .34, .42, .06, 3), br, 40, g); o.location = (0, 0, -up * 1.28); P.append(o)
        for s_ in (-.72, .72):
            k = 40; prof = [(0, 0), (.30, 0), (.34, .05), (.34, .30), (.30, .36), (0, .36)]; o = obj("knob", lathe(prof, 60), dk, 40, g); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (s_, -.56, -up * .78); P.append(o); o = obj("slot", box(.44, .07, .05, .01, 1), mat("dark", (.03, .03, .03), .6), 30, g); o.rotation_euler = (math.pi / 2, 0, .5 + s_); o.location = (s_, -.93, -up * .78); o.rotation_euler = (math.pi / 2, .6 + s_, 0); P.append(o)
        return g, P
    S["top"], tp = clamp("top", -1); S["bot"], bp = clamp("bot", 1); rod = obj("rod", lathe([(0, 1.45), (.36, 1.45), (.36, 30), (0, 30)], 48), dk, 40, S["top"]); S["top"].location = (0, 0, TOP)
    # the weight: turned brass with the name cut in
    prof = [(0, 0), (2.86, 0), (3.0, .14), (3.0, 4.30), (2.94, 4.44), (2.80, 4.52), (1.30, 4.72), (.86, 4.92), (.72, 5.25), (.74, 5.62), (.98, 5.86), (1.02, 6.05), (.92, 6.24), (0, 6.30)]; W_ = S["w"] = link(D.objects.new("weight", None)); wt = obj("body", lathe(prof, 160), br, 30, W_); lg = decal("logo", lambda u, v: (3.006 * np.sin((u - .5) * 1.30), -3.006 * np.cos((u - .5) * 1.30), 2.28 + (v - .5) * .99), (.030, .014, .004), .85, 0, 120, 20, W_); rg = [obj("ring", lathe([(3.0, z - .05), (3.022, z - .02), (3.022, z + .02), (3.0, z + .05)], 160), br, 60, W_) for z in (.55, 3.95)]
    # B: the turning head
    sp = [obj("head", lathe([(0, -1.5), (.62, -1.5), (.70, -1.6), (.70, -2.3), (1.55, -2.5), (1.62, -2.62), (1.62, -3.5), (1.5, -3.62), (.62, -3.75), (.62, -14), (0, -14)], 120), dk, 35, S["bot"])]
    for i in range(36): a_ = TAU * i / 36; o = obj("kn", box(.10, .16, .78, .03, 2), dk, 40, S["bot"]); o.location = (1.62 * math.cos(a_), 1.62 * math.sin(a_), -3.06); o.rotation_euler = (0, 0, a_); sp.append(o)
    lf = S["lift"] = obj("lift", box(13., 9., 1.5, .18, 4), wd, 40); leg = obj("leg", lathe([(0, -.75), (.9, -.75), (.9, -40), (0, -40)], 60), dk, 40, lf)
    S["A"] = [wt, lg, *rg, lf, leg]; S["B"] = sp
    S["LA"] = [area((-26, -22, 30), (0, 0, 8), 12, 15500, (1., .97, .92)), area((30, -8, 14), (0, 0, 6), 12, 8800, (.94, .97, 1.)), area((6, 34, 26), (0, 0, 8), 14, 15000, (1., .97, .93)), area((0, -46, 4), (0, 0, 3), 16, 3200, (1., .98, .95))]
    S["LB"] = [area((-19, -4, 12), (0, 0, 5), 5, 8600, (1., .97, .92)), area((18, 5, 9), (0, 0, 5), 6, 4600, (.94, .97, 1.)), area((3, 20, 14), (0, 0, 5), 8, 4600, (1., .97, .93))]
    S["cam"] = Cam(26)
def strand(R, phi, g, pos, mess=1.):
    """every fibre: l along the strand; R(l), phi(l), g(l) say how thick, how far turned, how tight; pos(l, a, b) lays the cross-section into space"""
    q = S["q"]; s = np.linspace(-.5, .5, NP)[None]; l = q["c"][:, None] + s * q["L"][:, None]; lc = np.clip(l, -.9, LEN + .9); G = g(lc); w = q["w"]; f = q["f"]; e = (.018 + .055 * (1 - G)) * mess
    rho = np.clip(q["r"][:, None] + q["dr"][:, None] * np.sin(1.1 * l + w[:, 0:1]) + .0, 0, 1.4); rr = R(lc) * rho; sg = np.where(q["end"][:, None] == 1, s + .5, .5 - s); clampn = np.clip(np.minimum(lc, LEN - lc) / 1.2, 0, 1); rr = rr + q["fly"][:, None] * sg ** 2.6 * (.34 * (1 - G) + .15 * G) * clampn
    th = q["a"][:, None] + q["tilt"][:, None] * s * 2.2 * (1 - .6 * G) + phi(lc); a = rr * np.cos(th) + e * q["wa"][:, 0:1] * np.sin(f[:, 0:1] * l * 1.3 + w[:, 1:2]); b = rr * np.sin(th) + e * q["wa"][:, 1:2] * np.sin(f[:, 1:2] * l * 1.3 + w[:, 2:3])
    cu = (.012 + .016 * (1 - G)) * mess * q["ka"][:, None] * (1 + 2.6 * np.minimum(q["fly"], 1.5)[:, None] * sg ** 1.5); a = a + cu * np.sin(q["k"][:, 0:1] * l + q["kw"][:, 0:1]); b = b + cu * np.sin(q["k"][:, 1:2] * l + q["kw"][:, 1:2])
    k = np.clip(1 - np.minimum(lc, LEN - lc) / 1.3, 0, 1) ** 2; e_ = np.where(lc > LEN / 2, float(phi(np.array([LEN]))[0]), 0.); co, si = np.cos(e_), np.sin(e_); A_, B_ = a * co + b * si, b * co - a * si; B_ = B_ * (1 - k) + np.clip(B_, -.10, .10) * k; A_ = A_ * (1 + .25 * k); a, b = A_ * co - B_ * si, A_ * si + B_ * co; move(S["str"], pos(l, a, b))
def loose(l): return R0 * (1 + sum(h * np.sin(f * l + p) for f, p, h in S["q"]["lump"]))
def frame(t):
    t += .70 if t < 2.6 - 1e-6 else 1.50          # no waiting before the thread parts and after it
    k = max(i for i in range(3) if t >= CUTS[i] - 1e-6); c = S["cam"]; u = t - CUTS[k]
    for o in (*S["A"], *S["LA"]): o.hide_render = k == 1
    for o in (*S["B"], *S["LB"]): o.hide_render = k != 1
    if k == 1:
        # the twist runs up from the turning head
        fr = keys(u, (.35, LEN + 1.5), (3.1, -4.)); amt = io(cl((u - .35) / 3.7)); lg = np.linspace(-1, LEN + 1, 400); T = TWIST * (.25 + .75 * amt) * ss((lg - fr) / 6.) * io(cl((u - .3) / .6)); F = np.r_[0, np.cumsum((T[1:] + T[:-1]) / 2 * np.diff(lg))]; G = np.clip(T / TWIST, 0, 1); phi = lambda l: np.interp(l, lg, F); g = lambda l: np.interp(l, lg, ss(G)); R = lambda l: loose(l) * (1 - g(l)) + R1 * (1 + .25 * (loose(l) / R0 - 1)) * g(l)
        sh = .45 * amt; sw = .10 * (1 - amt) * math.sin(5 * u); strand(R, phi, g, lambda l, a, b: np.stack([a + sw * np.sin(math.pi * np.clip(l / LEN, 0, 1)), b, TOP - l * (LEN - sh) / LEN], -1)); S["bot"].location = (0, 0, sh); S["bot"].rotation_euler = (0, 0, float(phi(LEN))); S["top"].location = (0, 0, TOP); z_ = io(cl(u / 4.7)); c.at((-7 + 5 * z_, -30.5 + 1.5 * z_, 7.2 + .9 * z_), (0, 0, 3.7 + 1.5 * z_), 24, focus=(0, -.3, 6), fstop=4.5); return
    S["bot"].rotation_euler = (0, 0, 0)
    if k == 0:
        # the lift goes away, the strand creeps, parts, and the weight drops
        t0, tb = 1.05, 2.12; lift = -5.6 * io(cl((u - t0) / .85)); D_ = 2.9 * cl((u - t0 - .12) / (tb - t0 - .12)) ** 1.7; v0 = 2.9 * 1.7 / (tb - t0 - .12)
        if u > tb: D_ = 2.9 + v0 * (u - tb) + 190 * (u - tb) ** 2
        fl = -lift
        if D_ >= fl and u > tb:
            ti = tb + (-v0 + math.sqrt(v0 * v0 + 760 * (5.6 - 2.9))) / 380; x = u - ti; D_ = fl - max(0., .42 * math.sin(math.pi * x / .16) if x < .16 else .10 * math.sin(math.pi * (x - .16) / .09) if x < .25 else 0.)
        z = -D_; slack = .55 * (1 - cl((u - t0) / .5)); w = lerp(6., 0.02, cl((u - t0) / (tb - t0 + .10)) ** .7); s_ = max(0., u - tb)
        S["lift"].location = (0, 0, lift - 7.8 - .75); S["w"].location = (0, 0, z - 7.8); S["w"].rotation_euler = (0, 0, -.15 + .07 * (1 - math.exp(-6 * max(0, u - tb)))); S["bot"].location = (0, 0, z); q = S["q"]; sb = BRK + .75 * q["n"][:, 0]; h = ss((q["c"] - sb) / max(w, 1e-3) + .5)[:, None]; h = h + (np.round(h) - h) * cl((u - tb) / .08)
        def R(l): return loose(l) * (1 - .42 * io(cl((u - t0) / (tb - t0))) * np.exp(-((l - BRK) / 2.4) ** 2) * math.exp(-2.5 * s_))
        flop = io(cl(s_ / .62)); ka = .47 * flop + .05 * math.exp(-4 * s_) * math.sin(11 * s_) * flop; sway = .55 * math.exp(-2.2 * s_) * math.sin(6.5 * s_) if s_ else 0.
        def pos(l, a, b):
            up = np.stack([a + slack * np.sin(math.pi * np.clip(l / LEN, 0, 1)) + sway * np.clip(l / BRK, 0, 1.4) ** 2, b, TOP - l + .25 * np.clip(l / BRK, 0, 1) * (1 - math.exp(-7 * s_))], -1); m = LEN - l; mm = np.clip(m, 0, None); an = ka * np.clip(mm - .5, 0, None) ** 1.12 * .62; gm = np.linspace(0, LEN + 2, 300); ga = ka * np.clip(gm - .5, 0, None) ** 1.12 * .62; gx = np.r_[0, np.cumsum(np.sin((ga[1:] + ga[:-1]) / 2) * np.diff(gm))]; gz = np.r_[0, np.cumsum(np.cos((ga[1:] + ga[:-1]) / 2) * np.diff(gm))]; X = np.interp(mm, gm, gx); Z = np.interp(mm, gm, gz) + np.minimum(m, 0); lo = np.stack([X + a * np.cos(an) + slack * np.sin(math.pi * np.clip(l / LEN, 0, 1)), b, z + Z - a * np.sin(an)], -1); H = h[..., None]; return up * (1 - H) + lo * H
        strand(R, lambda l: 0 * l, lambda l: 0 * l, pos); z_ = io(cl(u / 4.4)); f_ = io(cl((u - 1.) / 1.7)); c.at((-13 + 5 * z_, -78 + 2 * z_, 8 - 2.6 * f_), (0, 0, 2.6 - 2.6 * f_), 25.5, focus=(0, -1, 4), fstop=5.6); return
    t0 = .45; lift = -15. * io(cl((u - t0) / 1.0)); x = max(0., u - t0 - .22); z = -.42 * (1 - math.exp(-3.2 * x) * math.cos(13 * x)); z = max(z, lift); slack = .35 * (1 - cl((u - t0) / .32)); z0 = io(cl((u - .5) / 3.7)); ro = -.62 * io(cl((x - .1) / 1.3)) + .62 * io(cl((x - 1.3) / 2.3)); F = lambda l: TWIST * l * (1 - .012 * io(cl(x / 1.))) + ro * np.clip(l / LEN, 0, 1); one = lambda l: 0 * l + 1.
    S["lift"].location = (0, 0, lift - 7.8 - .75); S["w"].location = (0, 0, z - 7.8); S["bot"].rotation_euler = (0, 0, ro); S["w"].rotation_euler = (0, 0, ro - .15 + .13 * z0); S["bot"].location = (0, 0, z); swx = .20 * math.exp(-.5 * x) * math.sin(3.1 * x)
    strand(lambda l: R1 * (1 + .25 * (loose(l) / R0 - 1)), F, one, lambda l, a, b: np.stack([a + slack * np.sin(math.pi * np.clip(l / LEN, 0, 1)), b, TOP - l * (TOP - z) / LEN], -1)); z_ = io(cl((u - .5) / 3.7)); c.at((-13 + 12 * z_, -78 + 29 * z_, 8 - 5 * z_), (0, 0, 2.6 - 3.7 * z_), 25.5, focus=(0, -1 - 2 * z_, 4 - 7 * z_), fstop=5.6)
