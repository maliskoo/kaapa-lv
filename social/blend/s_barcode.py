"""What a till sees in a barcode: a carton slides over the scanner, seen from above and from under the glass; large: a red dot runs over the stripes, white paper sends the light back, black ink swallows it, and out of light and dark come thirteen numbers; two cartons from two shops, the same stripes, the same numbers. Units: till in cm, close-up 1 = one stripe width, two cartons in cm; the three places lie far apart."""
from kit import *
import numpy as np
DUR = 13.6; SPP = 38; SHUTTER = .4; S = {}; TAU = 2 * math.pi; CUTS = (0., 1.84, 4.72, 9.24); CODE = "200002701120"; XB, XC = 1000., 3000.; BG = "#bcd8cd"
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def ean(c):
    """thirteen digits as 95 stripes: 1 = ink"""
    c = c + str((10 - sum(int(q) * (1, 3)[i % 2] for i, q in enumerate(c))) % 10); L = ("0001101", "0011001", "0010011", "0111101", "0100011", "0110001", "0101111", "0111011", "0110111", "0001011"); P = ("LLLLLL", "LLGLGG", "LLGGLG", "LLGGGL", "LGLLGG", "LGGLLG", "LGGGLL", "LGLGLG", "LGLGGL", "LGGLGL")[int(c[0])]
    inv = lambda s: "".join("10"[int(q)] for q in s); return c, "101" + "".join(L[int(d)] if p == "L" else inv(L[int(d)])[::-1] for d, p in zip(c[1:7], P)) + "01010" + "".join(inv(L[int(d)]) for d in c[7:]) + "101"
FULL, BITS = ean(CODE); INK = np.array([int(q) for q in BITS])
RUN = [(i, next((j for j in range(i, 95) if INK[j] != INK[i]), 95)) for i in range(95) if i == 0 or INK[i] != INK[i - 1]]
GUARD = {0, 2, 46, 48, 92, 94}
def bars(m, z0, z1, y=0., th=.02, guard=0., jag=0., name="bars", mat_=None, flip=1, n=40):
    """ink stripes, m wide each, standing from z0 to z1 in the plane y; the edges a little frayed as real print"""
    rng = np.random.default_rng(5); V, F = [], []; k = 0
    for a, b in RUN:
        if not INK[a]: continue
        lo = z0 - (guard if a in GUARD else 0.); z = np.linspace(lo, z1, n); ja, jb = (np.cumsum(rng.normal(0, 1, (2, n)), 1) * 0 + rng.normal(0, jag, (2, n))) if jag else np.zeros((2, n)); xa, xb = a * m + ja, b * m + jb; q = np.stack([np.stack([flip * xa, 0 * z + y, z], -1), np.stack([flip * xa, 0 * z + y - th, z], -1), np.stack([flip * xb, 0 * z + y - th, z], -1), np.stack([flip * xb, 0 * z + y, z], -1)], 1); V.append(q.reshape(-1, 3)); i, j = np.meshgrid(np.arange(n - 1), np.arange(3), indexing="ij"); F.append((np.stack([i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1], -1).reshape(-1, 4)) + k); k += n * 4
    return fast(np.concatenate(V), np.concatenate(F), name, mat_, False)
def glowmat(name, col, gain, power=2.2):
    """soft round patch of light that only adds"""
    m = D.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o = n.new("ShaderNodeOutputMaterial"); c = n.new("ShaderNodeTexCoord"); g = n.new("ShaderNodeTexGradient"); g.gradient_type = "SPHERICAL"; p = n.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = power; k = n.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.name = "gain"; k.inputs[1].default_value = gain; e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*col, 1); t = n.new("ShaderNodeBsdfTransparent"); a = n.new("ShaderNodeAddShader")
    l.new(c.outputs["Object"], g.inputs[0]); l.new(g.outputs[1], p.inputs[0]); l.new(p.outputs[0], k.inputs[0]); l.new(k.outputs[0], e.inputs[1]); l.new(e.outputs[0], a.inputs[0]); l.new(t.outputs[0], a.inputs[1]); l.new(a.outputs[0], o.inputs[0]); return m
def disc(m, name="glow"):
    q = grid(2, 2, name); setv(q, np.array([(-1, 0, -1), (1, 0, -1), (-1, 0, 1), (1, 0, 1)], float)); o = obj(name, q, m); o.visible_shadow = o.visible_diffuse = False; return o
def carton(w, d, h, m, tape=None):
    """folded board: soft corners, a seam on top"""
    e = link(D.objects.new("carton", None)); b = obj("board", box(w, d, h, .16, 3), m, 40); b.parent = e; return e
def clipseg(p, d, rect):
    """part of the line p + s d inside a rectangle (x0, x1, y0, y1)"""
    lo, hi = -1e3, 1e3
    for k in (0, 1):
        a, b = rect[2 * k], rect[2 * k + 1]
        if abs(d[k]) < 1e-9:
            if not a < p[k] < b: return None
            continue
        u, v = sorted(((a - p[k]) / d[k], (b - p[k]) / d[k])); lo, hi = max(lo, u), min(hi, v)
    return (lo, hi) if hi > lo + .02 else None
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; vs.exposure = -.12; world("studio", .62, rot=1.9, tint=(1., .99, .97), bg=hexc(BG)); bpy.context.scene.cycles.transparent_max_bounces = 24; rng = np.random.default_rng(3); red = (1., .035, .02); A = S["A"] = []; E = lambda o, L=A: (L.append(o), o)[-1]
    # --- the till: steel plate with a window, the tower behind it, the belt on the left
    st = grime(mat("steel", (.56, .57, .58), .40, 1.), 3., .07, .02); blk = grime(mat("plastic", (.030, .032, .036), .42, 0), 6., .06, .02); rub = grime(mat("belt", (.022, .022, .024), .72, 0), 9., .06, .06); pl = prism(rrect(44, 52, 1.2, 8), -1.2, 0, "plate", .12, 3); pl = obj("plate", pl, st, 40); cut = obj("cut", prism(rrect(19, 15, 1.1, 8), -3, 2)); mods(pl, ("BOOLEAN", {"object": cut, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(cut); shade(pl, 40); E(pl)
    fr = obj("frame", prism(rrect(19.2, 15.2, 1.15, 8), -1.0, .05, "frame", .05, 2), blk, 40); cut = obj("cut", prism(rrect(17.6, 13.6, .8, 8), -3, 2)); mods(fr, ("BOOLEAN", {"object": cut, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(cut); shade(fr, 40); E(fr)
    pit = E(obj("pit", box(19, 15, .4), mat("pit", (.010, .009, .010), .35))); pit.location = (0, 0, -1.66); S["dark"] = [pit]; gl = mat("glassw", (.02, .02, .022), .02, 0, Coat_Weight=1., Alpha=.16); g_ = E(obj("win", box(17.6, 13.6, .25), gl)); g_.location = (0, 0, -.16); g_.visible_shadow = False; S["win"] = g_
    b = E(obj("belt", box(70, 46, 1.6, .5, 4), rub, 40)); b.location = (-58.5, 0, -.84); [E(obj("edge", box(70, 2.2, 2.2, .3, 3), st, 40)) for _ in (0, 1)]; A[-1].location = (-58.5, 24.4, -.8); A[-2].location = (-58.5, -24.4, -.8); co_ = E(obj("counter", box(240, 90, 20, .4, 3), grime(mat("counter", hexc("#2f6f63"), .48, 0), 4., .05, .02), 40)); co_.location = (0, 0, -11.9); S["dark"].append(co_)
    tw = E(obj("tower", prism(rrect(25, 7, 1.6, 10), 0, 24, "tower", .9, 5), blk, 40)); tw.location = (0, 22.5, 0); w2 = E(obj("win2", prism(rrect(17, 13, 1., 8), 0, .2, "win2", .05, 2), mat("win2", (.012, .010, .012), .03, 0, Coat_Weight=1.), 40)); w2.rotation_euler = (math.pi / 2, 0, 0); w2.location = (0, 18.98, 12.5); pass
    S["lampm"] = mat("lamp", (.02, .25, .09), .15, 0, Coat_Weight=1., Emission_Color=(.05, 1., .30)); lp = E(obj("lamp", lathe([(0, 1.1), (.55, 1.05), (.95, .75), (1.05, .2), (1.05, 0), (0, 0)], 48), S["lampm"], 40)); lp.location = (9.6, 22.3, 24); S["gr"] = D.lights.new("gr", "POINT"); S["gr"].color = (.1, 1., .35); S["gr"].shadow_soft_size = 1.; E(link(D.objects.new("gr", S["gr"]))).location = (9.6, 19., 27.5)
    S["lasm"] = mat("laser", (0, 0, 0), .5, 0, Emission_Color=red, Emission_Strength=5.); S["las2"] = mat("laser2", (0, 0, 0), .5, 0, Emission_Color=red, Emission_Strength=2.2); S["las"] = [E(obj("las", grid(2, 2, "las"), S["lasm"])) for _ in range(5)]; S["lt"] = [E(obj("lt", grid(2, 2, "lt"), S["las2"])) for _ in range(5)]
    for o in S["las"] + S["lt"]: o.visible_shadow = False
    S["rl"] = D.lights.new("rl", "AREA"); S["rl"].color = red; S["rl"].size = 9; S["rl"].energy = 900; r_ = E(link(D.objects.new("rl", S["rl"]))); r_.location = (0, 0, -5.5); r_.rotation_euler = (math.pi, 0, 0); r_.visible_camera = False
    ora = S["ora"] = grime(mat("board", hexc("#f0602a"), .60, 0, Specular_IOR_Level=.3), 2.2, .06, .05); wh = mat("logow", (.95, .93, .88), .55); pap = S["pap"] = grime(mat("paper", (.86, .86, .84), .58, 0, Specular_IOR_Level=.3), 7., .05, .04); ink = S["ink"] = grime(mat("ink", (.010, .010, .012), .36, 0), 8., .07); C = S["box"] = carton(21, 14, 11, ora); A += list(C.children)
    for o in (decal("logo", lambda u, v: (-7.6 + 15.2 * u, -7.03 + 0 * u, (v - .5) * 3.86 + .2), (.96, .94, .89), .55), decal("logo", lambda u, v: (-6. + 12. * u, (v - .5) * 3.05, 5.53 + 0 * u), (.96, .94, .89), .55)): o.parent = C; A.append(o)
    lb = obj("label", prism(rrect(11.4, 7.6, .35, 6), -.03, 0, "label"), pap); lb.parent = C; lb.location = (0, 0, -5.51); A.append(lb); M = .100; q = bars(M, -2.0, 2.9, 0, -.004, .55, 0, "bars", ink, -1, 4); q.parent = C; q.rotation_euler = (-math.pi / 2, 0, 0); q.location = (4.75, 0, -5.562); A.append(q); S["barsA"] = q
    for i, c in enumerate(FULL): x = (-.62 if i == 0 else 3 + 7 * (i - 1) + 3.5 if i < 7 else 50 + 7 * (i - 7) + 3.5) * M; o = obj("dg", text(c, .62, "LiberationSans-Bold.ttf", .003, 0.), ink); o.parent = C; o.rotation_euler = (math.pi, 0, math.pi); o.location = (4.75 - x, -2.50, -5.545); A.append(o)
    wall = E(obj("wallp", box(400, 2, 200), mat("wallp", hexc(BG), .8))); wall.location = (0, 95, 20); ce = E(obj("ceil", box(300, 300, 1), mat("ceil", hexc("#d9ebe2"), .8, 0, Emission_Color=hexc("#d9ebe2"), Emission_Strength=.55))); ce.location = (0, 0, 120)
    A += [area((-78, -34, 58), (0, 0, 4), 44, 44000, (1., .96, .90)), area((0, 40, 60), (0, 94, 16), 40, 60000, (1., .99, .96)), area((56, -30, 40), (0, 0, 6), 30, 17000, (.86, .95, 1.)), area((10, 50, 70), (0, 10, 6), 30, 22000, (1., 1., 1.))]
    # --- the stripes, large
    B = S["B"] = []; F = lambda o: (B.append(o), o)[-1]; p2 = grime(mat("paper2", (.88, .875, .85), .66, 0, Specular_IOR_Level=.25), .55, .05, .22); w_ = F(obj("sheet", box(230, 1, 70, .1, 2), p2)); w_.location = (XB + 47, .5, 30.6); q = F(bars(1., -2., 46., -.0, .07, 0, .014, "bars2", grime(mat("ink2", (.011, .011, .013), .42, 0), .9, .05, .05), 1, 150)); q.location = (XB, 0, 0)
    dk = grime(mat("ledge", (.030, .034, .040), .24, 0, Coat_Weight=.6, Coat_Roughness=.12), .5, .05); l_ = F(obj("ledge", box(260, 60, 6, .3, 3), dk, 40)); l_.location = (XB + 47, -28.9, -19.); k_ = F(obj("back", box(260, 1, 16, .1, 2), dk, 40)); k_.location = (XB + 47, .9, -12.); S["slab"] = []; rm = S["rm"] = mat("redglass", (.74, .018, .012), .10, 0, Coat_Weight=1., Coat_Roughness=.03, Emission_Color=red, Emission_Strength=.22)
    for a, b_ in RUN:
        if INK[a]: continue
        o = F(obj("slab", box(b_ - a - .10, 2.6, 1., .035, 2), rm, 40)); S["slab"].append((o, a, b_))
    dm = grime(mat("digit", (.93, .92, .88), .30, 0, Coat_Weight=.5), 1., .05); S["dig"] = []
    for i, c in enumerate(FULL): x = -4.6 if i == 0 else (3 + 7 * (i - 1) + 3.5 if i < 7 else 50 + 7 * (i - 7) + 3.5); o = F(obj("num", text(c, 5.6, "LiberationSans-Bold.ttf", 1.1, .10), dm, 30)); S["dig"].append((o, x, -.5 if i == 0 else (10 + 7 * (i - 1) if i < 7 else 57 + 7 * (i - 7))))
    S["dot"] = F(disc(glowmat("dotg", red, 26., 1.4), "dot")); S["dot2"] = F(disc(glowmat("dotg2", red, 1.5, 2.6), "dot2")); S["tail"] = F(obj("tail", grid(30, 2, "tail"), S["las2"])); S["tail"].visible_shadow = False; S["rayl"] = D.lights.new("dl", "POINT"); S["rayl"].color = red; S["rayl"].shadow_soft_size = .7; S["dl"] = F(link(D.objects.new("dl", S["rayl"]))); rc = D.curves.new("beam", "CURVE"); rc.dimensions = "3D"; rc.bevel_depth = .10; rc.bevel_resolution = 4; rc.materials.append(S["las2"]); sp = rc.splines.new("POLY"); sp.points.add(1); S["beam"] = (F(link(D.objects.new("beam", rc))), sp, rc); S["beam"][0].visible_shadow = False
    S["bl"] = [F(area((0, 0, 0), (0, 0, 1), 26, 26000, (1., .97, .92))), F(area((0, 0, 0), (0, 0, 1), 22, 9000, (.80, .92, 1.)))]
    # --- two cartons, one code
    G = S["C"] = []; H = lambda o: (G.append(o), o)[-1]; cob = grime(mat("board2", hexc("#2456c8"), .60, 0, Specular_IOR_Level=.3), 2.2, .06, .05); tb = H(obj("tab", box(400, 120, 4, .3, 3), grime(mat("table", hexc("#e9ddc8"), .55, 0), 2., .05, .02), 40)); tb.location = (XC, 10, -21.05); S["c"] = []
    for i, (m, sg) in enumerate(((ora, 1), (cob, -1))):
        e = carton(30, 15, 19, m); G += list(e.children); lb = H(obj("label", box(25.4, .05, 11.0, .02, 1), pap)); lb.parent = e; lb.location = (0, -7.52, -sg * 3.96); q = H(bars(.232, 0, 8.1, 0, .012, 0, 0, "bars3", ink, 1, 4)); q.parent = e; q.location = (-95 * .232 / 2, -7.546, -9.47 if sg > 0 else 1.37); q = H(decal("logo", lambda u, v, sg=sg: (-6.2 + 12.4 * u, -7.53 + 0 * u, sg * 5.4 + (v - .5) * 3.15), (.96, .94, .89), .55)); q.parent = e; G.pop() if sg < 0 else None; D.objects.remove(q) if sg < 0 else None
        for j, c in enumerate(FULL):
            x = (-2.2 if j == 0 else 3 + 7 * (j - 1) + 3.5 if j < 7 else 50 + 7 * (j - 7) + 3.5) * .232 - 95 * .116; o = H(obj("dg3", text(c, 1.12, "LiberationSans-Bold.ttf", .006, 0.), ink)); o.parent = e; o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, -7.545, -.35 if sg > 0 else .38)
        S["c"].append(e)
    S["sw"] = H(obj("sweep", grid(2, 2, "sweep"), S["lasm"])); S["sw"].visible_shadow = False; S["swl"] = D.lights.new("swl", "AREA"); S["swl"].color = red; S["swl"].shape = "RECTANGLE"; S["swl"].size = .6; S["swl"].size_y = 18; H(link(D.objects.new("swl", S["swl"]))); G[-1].rotation_euler = (math.pi / 2, 0, 0); S["swo"] = G[-1]; G[-1].visible_camera = False
    w3 = H(obj("wall3", box(500, 2, 260), mat("wall3", hexc(BG), .8))); w3.location = (XC, 70, 20); G += [area((XC - 42, -66, 52), (XC, 0, 0), 30, 46000, (1., .96, .90)), area((XC + 52, -50, 14), (XC, 0, 0), 30, 17000, (.86, .95, 1.)), area((XC + 10, 40, 60), (XC, 0, 10), 26, 22000, (1., 1., 1.))]
    S["cam"] = Cam(30)
def xd(t):
    """where the red dot is: first slowly, then faster and faster"""
    return float(np.interp(t, *S.setdefault("xt", (lambda T: (T, -3.5 + np.cumsum(np.interp(T, (4.72, 4.95, 6.4, 7.4, 8.9, 9.24), (11., 14., 16.5, 27., 34., 20.))) * (T[1] - T[0])))(np.linspace(4.72, 9.24, 1000)))))
def strip(o, a, b, r, z, up=False):
    """flat ribbon from a to b"""
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); n = np.array((-d[1], d[0])) * r; setv(o.data, np.array([(*(a - n), z), (*(b - n), z), (*(a + n), z), (*(b + n), z)]))
def frame(t):
    w = math.sin; k = max(i for i, c in enumerate(CUTS) if t >= c - 1e-6); cam = S["cam"]
    for q, on in ((S["A"], k < 2), (S["B"], k == 2), (S["C"], k == 3)):
        for o in q: o.hide_render = not on
    if k < 2:
        under = k == 1; C = S["box"]; x = keys(t, (-.5, -34.), (1.05, -2.), (1.9, 24.)) if not under else keys(t, (1.84, -19.5), (2.75, -3.0), (4.72, .9)); C.location = (x, .3, 5.62 + .03 * w(t * 40) * (not under)); C.rotation_euler = (0, 0, .05 if not under else .05 * (1 - float(ss((t - 1.9) / 1.6)))); S["win"].hide_render = under; [setattr(o, "hide_render", under) for o in S["dark"]]; bp = 1.06 if not under else 9.; gn = float(ss((t - bp) / .03) * (1 - ss((t - bp - .34) / .12))); nodes(S["lampm"])[2].inputs["Emission Strength"].default_value = .15 + 9. * gn; S["gr"].energy = 2600 * gn
        rect = (x - 10.4, x + 10.4, -6.6, 6.9); win = (-8.8, 8.8, -6.8, 6.8); u = t * (1.9 if not under else .95)
        for i, (o, o2) in enumerate(zip(S["las"], S["lt"])):
            a = math.pi * (.0, .34, .66, .17, .83)[i] + .06 * w(u * 3 + i); d = (math.cos(a), math.sin(a)); off = 4.6 * w(u * (5.2, 4.4, 4.9, 3.7, 5.6)[i] + i * 1.7); p = (-d[1] * off, d[0] * off); R = (max(rect[0], win[0]), min(rect[1], win[1]), max(rect[2], win[2]), min(rect[3], win[3])); s = clipseg(p, d, R) if R[1] > R[0] + .1 else None; o.hide_render = s is None or not under
            if s: strip(o, (p[0] + d[0] * s[0], p[1] + d[1] * s[0]), (p[0] + d[0] * s[1], p[1] + d[1] * s[1]), .075, .050)
            s = clipseg(p, d, win); o2.hide_render = under or s is None
            if s: strip(o2, (p[0] + d[0] * s[0], p[1] + d[1] * s[0]), (p[0] + d[0] * s[1], p[1] + d[1] * s[1]), .07, -.5)
        S["rl"].energy = 700 if under else 1500
        if not under: d = seg(t, 0, 1.84); cam.at((-13. + 5 * d, -84 + 4 * d, 52 - 2 * d), (-1.2 + 1.0 * d, 6.5, 8.4), 31, focus=(0, 2, 6), fstop=4.)
        else: z_ = float(ss((t - 3.05) / 1.6)); f = 41. * (1 - z_) + 11.5 * z_; c_ = C.matrix_basis @ Vector((4.75 - 1.6, .4, -5.6)); tx, ty = lerp(0., c_.x, z_), lerp(0., c_.y, z_); cam.at((tx * .9 + .2, ty, -25.), (tx, ty, 0), f, focus=(tx, ty, .05), fstop=5.6, upv=(0, 1, 0))
        return
    if k == 2:
        x = xd(t); i = int(math.floor(x)); wh_ = not (0 <= i < 95 and INK[i]); zd = 11.5; S["dot"].location = (XB + x, -.035, zd); S["dot"].scale = (1.05,) * 3; S["dot2"].location = (XB + x, -.030, zd); S["dot2"].scale = (6.5,) * 3; S["dl"].location = (XB + x, -3.2, zd - .5); S["rayl"].energy = 620 if wh_ else 90
        T = np.linspace(0, 1, 30); xs = x - 9. * (1 - T); hw = .16 * T ** 1.5; setv(S["tail"].data, np.concatenate([np.stack([XB + xs, 0 * T - .028, zd - hw], -1), np.stack([XB + xs, 0 * T - .028, zd + hw], -1)]))
        for o, a, b in S["slab"]: g = float(ss((x - a) / max(1.2, b - a + .4))); h = 7.6 * g * (1 + .10 * math.exp(-max(0., x - b) * .30) * w((x - b) * .8) * (x > b)); o.hide_render = g < .01; o.scale = (1, 1, max(.01, h)); o.location = (XB + (a + b) / 2, -2.6, -16. + max(.01, h) / 2)
        for o, x0, x1 in S["dig"]: g = cl((x - x1 + .5) / 5.); e = out(g); z = 5.6 * (1 + .0 * g); o.hide_render = g < .01; a = math.pi / 2 * e * (1 + .14 * math.sin(math.pi * min(1., g * 1.0)) * (1 - g)); o.rotation_euler = (a, 0, 0); o.location = (XB + x0, -9.2, -16. + 2.8 * math.sin(a) + .02 - 1.2 * (1 - e))
        o, sp, c = S["beam"]; o.hide_render = not wh_; sp.points[0].co = (XB + x, -.15, zd - .3, 1); hh = next((7.6 * float(ss((x - a) / max(1.2, b - a + .4))) for _, a, b in S["slab"] if a <= x < b), 0.); sp.points[1].co = (XB + x, -2.6, -16. + hh, 1); c.update_tag()
        d = seg(t, 4.72, 9.24); cx = XB + x - 5.4 + 4.4 * d; cam.at((cx + 7. - 10 * d, -70 - 3 * w(d * 3.), 9.), (cx, 0, -.6), 37, focus=(cx, -2.5, 0), fstop=5.); S["bl"][0].location = (cx - 34, -52, 44); S["bl"][1].location = (cx + 44, -46, 8)
        for l_ in S["bl"]: l_.rotation_euler = (Vector((cx, 0, 0)) - l_.location).to_track_quat("-Z", "Y").to_euler()
        return
    a, b = S["c"]; b.location = (XC + keys(t, (9.24, 30.), (10.25, .0)), 0, -9.52); z = keys(t, (9.9, 46.), (10.85, 9.53)); x = keys(t, (10.95, 1.9), (11.45, 0.)) + 1.2 * (1 - float(ss((t - 9.9) / .9))); a.location = (XC + x, 0, z); a.rotation_euler = (0, .05 * (1 - float(ss((t - 10.3) / .5))), 0); u = (t - 11.85) / .75; on = 0 < u < 1; xs = lerp(-12.6, 12.6, io(cl(u))); S["sw"].hide_render = S["swo"].hide_render = not on; setv(S["sw"].data, np.array([(XC + xs - .10, -7.560, -9.3), (XC + xs + .10, -7.560, -9.3), (XC + xs - .10, -7.560, 9.3), (XC + xs + .10, -7.560, 9.3)])); S["swo"].location = (XC + xs, -10.5, 0); S["swl"].energy = 700; d = seg(t, 9.24, 13.6)
    cam.at((XC + 9 - 9 * d, -128 + 8 * d, 8 - 6 * d), (XC, -4, .6 - .8 * d), 29.5, focus=(XC, -7.5, 0), fstop=5.)
