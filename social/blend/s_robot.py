"""Stop-motion clay film: the cat rides the robot vacuum cleaner. A laser spins in the little tower, measures the way to every wall and leg, dot by dot the room becomes a map, and the robot goes round the dog. No words. Unit 10 cm."""
from clay import *
import s_trio as TR, s_wash as W
FPS = 12.5; DUR = 13.4; SPP = 28; S = {}; CUTS = (0., 3.12, 6.0, 9.84); TAU = 2 * math.pi; RR = 1.95; DOG = (1.9, -3.4); TU, LG = 1.0, 3.7; XW, Y0, Y1 = 8.6, -20.6, 9.
hide = W.hide
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def rail(P, u):
    """a point u (0..1) along a soft line through points, and the way it looks"""
    q = rail.c.setdefault(id(P), np.array(spline([(*p, 0) for p in P], 24))[:, :2]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); f = lambda v: np.array([np.interp(v * s[-1], s, q[:, i]) for i in (0, 1)]); d = f(min(1, u + .01)) - f(max(0, u - .01)); return f(u), math.atan2(d[1], d[0]) + math.pi / 2
rail.c = {}
IN = [(-9.5, 3.4), (-5., 1.6), (-1.6, -1.8), (-.2, -5.4)]; LANE = [(-3.6, -13.6), (-3.6, -8.), (-3.4, -3.), (-2.2, .4), (.6, 1.7), (3.6, 1.5), (5.6, -.6)]; ROUND = [(-6.4, 3.2), (-4.2, .9), (-1.75, -1.7), (-2.0, -4.4), (-1.6, -6.6), (-1.15, -8.4)]
def walls():
    """what the laser can meet, seen from above: walls and boxes as lines, legs as circles"""
    box_ = lambda x0, y0, x1, y1: [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]; L = box_(-XW, Y0, XW, Y1) + box_(-7.6, 4.3, 1.8, 8.6); C = [(x, y, .30) for x in (2.2, 7.0) for y in (-16.4, -12.2)] + [(-6.3, -17.6, 1.05), (6.4, 6.6, .95), (*DOG, 1.55)]; return np.array(L, float), np.array(C, float)
def cast(p, a, L, C):
    """distance from p along angle a to the nearest thing"""
    d = np.array((math.cos(a), math.sin(a))); best = 60.
    for A, B in L:
        e = B - A; det = d[0] * -e[1] + d[1] * e[0]
        if abs(det) < 1e-9: continue
        w = A - p; s = (w[0] * -e[1] + w[1] * e[0]) / det; u = (d[0] * w[1] - d[1] * w[0]) / det
        if s > .01 and 0 <= u <= 1: best = min(best, s)
    for x, y, r in C:
        w = p - (x, y); b = w @ d; c = w @ w - r * r; q = b * b - c
        if q > 0 and -b - math.sqrt(q) > .01: best = min(best, -b - math.sqrt(q))
    return best
def spin(t): return .9 + (t - 6.3) * TAU / 1.75                              # the sweep in the picture from above
def inu(t): return .20 + .78 * (1 - (1 - seg(t, -.35, 2.55)) ** 1.7)
def place(t):
    if t < CUTS[1]: return rail(IN, inu(t))
    if t < CUTS[2]: return rail(IN, .98)
    if t < CUTS[3]: return rail(LANE, keys(t, (7.95, 0.), (9.84, .80)))
    return rail(ROUND, keys(t, (9.84, .06), (10.80, .475), (11.30, .49), (13.0, .97), (13.4, .98)))
def scene():
    rng = np.random.default_rng(23); bpy.context.scene.render.use_motion_blur = False; world("studio", .46, rot=1.6, tint=(1., .97, .93), bg=hexc("#d98a6a"))
    wl, wl2, crm = claymat("#cf6f55", .74, .35, .02, "wall"), claymat("#c4644b", .74, .35, .02, "wall2"), claymat("#f2e7d6", .5, .3, .04, "cream"); S["back"] = [put(box(2 * XW + 14, .4, 18., 0), wl, None, (0, Y1 + .2, 9.))]; S["back"] += [put(kneaded(box(.5, .2, 17, .08, 2), .02, .5, i), wl2, None, (-11.4 + i * 1.9, Y1 - .02, 9.5)) for i in range(13)]; S["back"].append(put(kneaded(box(2 * XW, .5, 1.1, .14, 3), .03, .6), crm, None, (0, Y1 - .15, .55)))
    S["side"] = [put(box(.5, 50, 20, 0), wl, None, (-XW - .3, -8, 10))] + [put(kneaded(box(.2, .5, 19, .08, 2), .02, .5, i), wl2, None, (-XW - .02, 7.4 - i * 1.9, 9.8)) for i in range(16)] + [put(kneaded(box(.5, 34, 1.1, .14, 3), .03, .6), crm, None, (-XW + .1, -8, .55))]; S["plan"] = [put(box(.6, Y1 - Y0, 2.4, .1, 2), wl, None, (s * (XW + .3), (Y0 + Y1) / 2, 1.2)) for s in (-1, 1)] + [put(box(2 * XW + 1.2, .6, 2.4, .1, 2), wl, None, (0, y, 1.2)) for y in (Y0 - .3, Y1 + .3)]
    pl = [claymat(c, .46, .35, .02, "plank") for c in ("#d9ab74", "#d1a069", "#e0b581", "#cb9860")]; pm = [kneaded(box(1.32, 7.2, .3, .06, 2), .025, .7, i * 2.1) for i in range(4)]; [me.materials.append(pl[i]) for i, me in enumerate(pm)]
    for i in range(-9, 10):
        for j in range(-4, 4): q = obj("pl", pm[(i * 5 + j * 3) % 4], None, 180); q.location = (i * 1.36, -2.6 + j * 7.3 + (i % 4) * 1.8, -.15 + .010 * math.sin(i * 3 + j))
    ru = claymat("#f0e2c6", .88, .6, .03, "rug"); r2 = claymat("#2f7f86", .88, .6, .03, "rug2"); RX, RY = 1.9, -4.6; put(kneaded(lathe([(0, 0), (4.3, 0), (4.45, .05), (4.38, .11), (0, .10)], 110), .04, .8), ru, None, (RX, RY, .01)); [tube([(RX + r * math.cos(a), RY + r * math.sin(a), .12) for a in np.linspace(0, TAU, 120, endpoint=False)], .07, "rr", True, 5, r2) for r in (3.9, 3.5, 2.2)]
    # sofa, lamp, plant, table: the table stands behind the camera and shows only from above
    so, cu = claymat("#2f6f8f", .72, .5, .03, "sofa"), claymat("#f2c14e", .75, .5, .04, "cush"); SO = [((9.4, 3.9, 1.5), (-2.9, 6.5, .95)), ((9.4, 1.3, 3.4), (-2.9, 8.0, 2.2)), ((1.3, 4.3, 2.4), (-7.0, 6.45, 1.3)), ((1.3, 4.3, 2.4), (1.2, 6.45, 1.3))]; [put(kneaded(box(*s, .35, 5), .06, .9, i), so, None, l) for i, (s, l) in enumerate(SO)]; [put(kneaded(box(3.2, 2.7, .75, .28, 5), .05, 1.1, i), so, None, (-4.6 + i * 3.4, 5.9, 1.95)) for i in (0, 1)]; put(kneaded(box(2.1, .8, 2.0, .34, 5), .06, 1.3), cu, None, (-5.4, 6.7, 3.0), (-.25, .2, .1))
    br = grime(mat("brass", (.90, .68, .36), .26, 1.), 4., .06); put(kneaded(lathe([(0, 0), (.95, 0), (.95, .14), (.2, .24), (.12, .5), (0, .5)], 48), .02, 1.), br, None, (6.4, 6.6, 0)); tube([(6.4, 6.6, .3), (6.4, 6.6, 8.6)], .10, "pole", m=br); lp = claymat("#fff1cf", .7, .3, .3, "shade"); put(kneaded(lathe([(1.9, 7.4), (1.15, 9.6), (1.05, 9.6), (1.8, 7.4)], 56), .03, 1.), lp, None, (6.4, 6.6, 0))
    po = claymat("#e6e0d2", .5, .4, .03, "pot"); put(kneaded(lathe([(0, 0), (.8, 0), (1.05, 1.5), (1.05, 1.7), (.85, 1.7), (.8, 1.3), (0, 1.3)], 48), .04, 1.2), po, None, (-6.3, -17.6, 0)); lf = claymat("#3f8f57", .55, .4, .08, "leaf"); S["leaf"] = [Limb(.40, lf, 4, [.25, 1.1, .9, .15]) for _ in range(9)]
    for i, q in enumerate(S["leaf"]): a = i * TAU / 9 + .2; r_ = 1.3 + .5 * (i % 2); q.at((-6.3, -17.6, 1.4), (-6.3 + .5 * r_ * math.cos(a), -17.6 + .5 * r_ * math.sin(a), 2.8), (-6.3 + r_ * math.cos(a), -17.6 + r_ * math.sin(a), 3.3), (-6.3 + 1.5 * r_ * math.cos(a), -17.6 + 1.5 * r_ * math.sin(a), 2.9))
    wd = claymat("#8a5233", .5, .35, .02, "table"); S["tab"] = [put(kneaded(box(6.2, 5.6, .4, .16, 4), .03, .8), wd, None, (4.6, -14.3, 3.2))] + [put(kneaded(lathe([(0, 0), (.24, 0), (.32, 3.), (0, 3.)], 28), .02, 1.), wd, None, (x, y, 0)) for x in (2.2, 7.0) for y in (-16.4, -12.2)] + [put(kneaded(lathe([(0, 0), (.9, 0), (1.25, .5), (1.18, .52), (.85, .1), (0, .1)], 44), .03, 1.4), claymat("#f2e7d6", .4, .3, .05, "bowl"), None, (4.6, -14.3, 3.4))] + [put(ball(.42, .42, .40, 30, "or", .04, i), claymat("#ef8f2a", .5, .3, .08, "orange"), None, (4.6 + .45 * math.cos(i * 2.1), -14.3 + .45 * math.sin(i * 2.1), 3.95)) for i in range(3)]
    # the robot
    R = S["R"] = node(); wh = mat("shell", "#f4f3f0", .22, 0, Coat_Weight=.5, Coat_Roughness=.08); dk = mat("bumper", "#25272c", .30, 0, Coat_Weight=.3); rub = mat("rub", "#111214", .7); put(lathe([(0, .16), (RR - .12, .16), (RR - .02, .24), (RR, .40), (RR, .92), (RR - .05, 1.02), (RR - .22, 1.07), (0, 1.07)], 120), wh, R); put(lathe([(RR - .30, 1.071), (RR - .33, 1.085), (RR - .36, 1.071)], 120), dk, R)
    a0 = 1.72; pr = [(RR + .012, .28), (RR + .085, .36), (RR + .095, .55), (RR + .085, .78), (RR + .012, .86)]; th = np.linspace(-a0, a0, 90); V = np.array([[(r * math.sin(a), -r * math.cos(a), z) for r, z in pr] for a in th]).reshape(-1, 3); F = [(i * 5 + j, (i + 1) * 5 + j, (i + 1) * 5 + j + 1, i * 5 + j + 1) for i in range(89) for j in range(4)]; q = fast(V, F, "bump", dk); q.parent = R; decal("logo", lambda u, v: ((RR + .105) * np.sin((u - .5) * .98), -(RR + .105) * np.cos((u - .5) * .98), .565 + (v - .5) * .50), (.96, .96, .94), .45, 0, 60, 14, R)
    S["br"] = node(R, (-1.35, -1.25, .10)); [Limb(.035, dk, 3, [1., 1., .5], S["br"]).at((0, 0, .06), (.42 * math.cos(a), .42 * math.sin(a), .04), (.86 * math.cos(a + .15), .86 * math.sin(a + .15), .03)) for a in (0, TAU / 3, 2 * TAU / 3)]
    T = S["T"] = node(R, (0, -1.12, 1.07)); cap = mat("cap", "#25272c", .28, 0, Coat_Weight=.4); S["cap"] = [put(lathe([(.50, 0), (.52, .03), (.52, .10), (0, .10)], 72), cap, T), put(lathe([(0, .36), (.50, .36), (.52, .39), (.52, .46), (.48, .50), (0, .50)], 72), cap, T)]; S["post"] = [put(box(.05, .05, .30, .01, 2), cap, T, (.47 * math.cos(a), .47 * math.sin(a), .23), (0, 0, a)) for a in (2.4, 3.9, 5.5)]
    D_ = S["D"] = node(T, (0, 0, .10)); gr = mat("pcb", "#1d6b45", .35, 0, Coat_Weight=.4); put(lathe([(0, .0), (.42, .0), (.42, .03), (0, .03)], 64), gr, D_); put(box(.62, .26, .20, .03, 3), mat("hous", "#3a3d44", .4), D_, (0, -.10, .13)); gl = mat("lens", (.9, .95, 1.), .02, 0, Transmission_Weight=1., IOR=1.5); ir = mat("irisr", (.02, .0, .0), .1, 0, Coat_Weight=1.); put(ball(.105, .06, .105, 36, "l1", 0.), ir, D_, (.15, -.235, .135)); put(ball(.055, .05, .055, 28, "l2", 0.), mat("diode", (.3, .0, .0), .2, 0, Emission_Color=(1., .03, .01), Emission_Strength=6.), D_, (-.17, -.24, .135)); [put(box(.07, .05, .04, .008, 2), rub, D_, (x, y, .045)) for x, y in ((.1, .16), (-.1, .2), (.25, .12), (-.27, .1))]
    las = mat("laser", (0, 0, 0), .4, 0, Emission_Color=(1., .035, .015), Emission_Strength=2.0); lb = mat("laser2", (0, 0, 0), .4, 0, Emission_Color=(1., .10, .03), Emission_Strength=1.1); S["beam"] = [obj("beam", grid(2, 2, "beam"), las)]; S["beam"][0].hide_render = True; S["b1"] = Limb(.026, las, 3); S["b2"] = Limb(.020, lb, 3); S["pu"] = [put(ball(.075, .075, .075, 18, "pu", 0.), las) for _ in range(5)]; S["pv"] = [put(ball(.066, .066, .066, 18, "pv", 0.), lb) for _ in range(5)]; S["spot"] = put(ball(.13, .13, .13, 20, "spot", 0.), las); S["b3"] = Limb(.045, las, 3)
    S["leg"] = put(kneaded(lathe([(0, 0), (.30, 0), (.36, 8.), (0, 8.)], 44), .02, 1.), wd, None, (0, 0, -40))
    # the dots of the map: each one is where the beam really ends at that moment
    L, C = walls(); H = []; t = 6.3
    while t < 9.84:
        p, _ = place(t); h = place(t)[1]; q = p + 1.12 * np.array((math.sin(h), -math.cos(h))); a = spin(t); d = cast(q, a, L, C); H.append((t, *(q + (d - .08) * np.array((math.cos(a), math.sin(a)))))); t += .0052
    H = np.array(H); S["H"] = H; S["dots"] = D.meshes.new("dots"); ico = ball(.115, .115, .115, 10, "ico", 0.); v0 = np.empty(len(ico.vertices) * 3); ico.vertices.foreach_get("co", v0); v0 = v0.reshape(-1, 3); f0 = [tuple(p.vertices) for p in ico.polygons]; nv = len(v0); S["v0"] = v0; dm = mat("dotm", (0, 0, 0), .4, 0, Emission_Color=(1., .045, .018), Emission_Strength=1.5); me = S["dots"]; me.from_pydata(np.concatenate([v0 + (x, y, 1.4) for _, x, y in H]).tolist(), [], [tuple(i + k * nv for i in f) for k in range(len(H)) for f in f0]); S["do"] = obj("dots", me, dm, 180); setattr(S["do"], "visible_shadow", False)
    # crumbs, the riders and the one who is in the way
    cr = claymat("#b9803f", .8, .3, .05, "crumb"); S["cr"] = [(put(ball(r_, r_ * .8, r_ * .7, 14, "cr", .2, r_ * 40), cr), x, y) for r_, x, y in [(rng.uniform(.06, .13), *(rail(IN, u)[0] + rng.normal(0, .75, 2))) for u in rng.uniform(.25, .95, 34)]]; [setattr(o, "location", (x, y, .06)) for o, x, y in S["cr"]]
    rd, wt, gn = claymat("#d02f2a", .72, .25, .05, "wool"), claymat("#f6ecdc", .72, .25, .05, "wool2"), claymat("#1f7a55", .72, .25, .05, "wool3"); mats = [rd, wt, gn]; W.S["dark"] = claymat("#7c1a18", .8, .2, 0, "inside")
    c = S["cat"] = TR.Cat(claymat("#e08a35", .75, .55, .06, "cfur"), claymat("#a9551c", .75, .5, .04, "cdark"), claymat("#f7ead8", .75, .5, .08, "ccream"), mats); c.root.scale = (.82,) * 3; S["dog"] = W.Dog(*DOG, claymat("#efe4d2", .8, .6, .10, "dogfur"), claymat("#b5713c", .75, .6, .05, "dogear"), mats)
    S["key"] = [area((-11, -15, 17), (0, -2, 1), 8, 3700, (1., .93, .82)), area((13, -13, 10), (0, 0, 2), 10, 1300, (.86, .94, 1.)), area((3, 7.4, 15), (0, -1, 1), 7, 900, (1., .93, .82))]; S["top"] = [area((-10, -16, 34), (0, -5, 0), 14, 3900, (.74, .84, 1.)), area((14, 6, 30), (0, -5, 0), 10, 1500, (1., .84, .66))]; S["cam"] = Cam(28)
def frame(t):
    t = math.floor(t * FPS + 1e-4) / FPS; A = lambda *q: keys(t, *q); w = math.sin; rn = np.random.default_rng(int(round(t * FPS)) + 21); jit = lambda a=.008: float(rn.uniform(-a, a)); k = max(i for i, c in enumerate(CUTS) if t >= c - 1e-4); cat, dog, R, cam = S["cat"], S["dog"], S["R"], S["cam"]; blink = lambda *q: max([0.] + [1. - abs(t - x) / .10 for x in q if abs(t - x) < .10])
    p, h = place(t)
    if k == 3: h += A((10.80, 0), (11.02, .16), (11.25, -.12), (11.6, 0))      # it stops, looks, chooses its way
    R.location = (p[0], p[1], .012 * abs(w(t * 11))); R.rotation_euler = (0, 0, h); R.scale = (1, 1, 1); S["br"].rotation_euler = (0, 0, t * 9.); near = k == 1; above = k == 2
    [hide(o, k != 2) for o in S["plan"]]; [(setattr(o, "hide_render", k != 1), setattr(o, "visible_shadow", False)) for o in S["side"]]; [setattr(o, "hide_render", above) for o in S["back"]]; [setattr(o, "hide_render", not above) for o in S["tab"]]; [setattr(q.o, "hide_render", not above) for q in S["leaf"]]; [setattr(o, "hide_render", above) for o in S["key"]]; [setattr(o, "hide_render", not above) for o in S["top"]]; hide(dog.root, k in (0, 1)); hide(cat.root, False)
    S["do"].hide_render = not above; S["leg"].hide_render = not near; [setattr(o, "hide_render", not near) for o in (S["b1"].o, S["b2"].o, *S["pu"], *S["pv"], S["spot"])]; S["b3"].o.hide_render = True
    for o, x, y in S["cr"]: o.hide_render = bool(k != 0 or math.hypot(x - p[0], y - p[1]) < RR + .1 or rail_done(t, x, y))
    # --- the tower: slow enough in the close-up to see what it does
    if near: a = lerp(-TU - TAU * 1.12, -TU, A((3.0, 0), (4.44, 1.))); S["D"].rotation_euler = (0, 0, a - (0 if t < 5.45 else (t - 5.45) ** 2 * 9.))
    else: S["D"].rotation_euler = (0, 0, t * 15.)
    # --- riders
    if True:
        cs = R.matrix_basis; off = Matrix.Rotation(h, 3, "Z") @ Vector((0, .42, 1.09)); cat.root.location = Vector((p[0], p[1], 0)) + off; sway = .035 * w(t * 7.); cat.root.rotation_euler = (0, sway, h + (A((0, .15), (1.6, .15), (2.4, .05)) if k == 0 else 0)); hd = 0.
        if k == 3: to = math.atan2(DOG[1] - p[1], DOG[0] - p[0]) + math.pi / 2 - h; to = (to + math.pi) % TAU - math.pi; hd = max(-1.15, min(1.15, to)) * A((10.4, 0), (10.8, 1.), (12.2, 1.), (12.6, 0.))
        elif k == 1: hd = -1.0 * A((4.2, 0), (4.62, 1.), (5.5, 1.), (5.8, .3))
        elif k == 0: hd = A((0, .3), (1.2, .3), (1.6, -.10), (2.6, -.10), (3.0, .15))
        cat.pose(hd + jit(.006), .02 + jit(.006), -sway * .7 + jit(.005), A((0, .42), (4.2, .42), (4.6, .95), (5.5, .95), (5.9, .42), (10.5, .42), (10.9, .62), (11.6, .30)), 0., A((0, .2), (10.4, .2), (10.7, .6), (11.4, .1)), blink(1.3, 1.44, 2.7, 10.25, 12.92), .5 + .5 * w(t * 3.2), 1., 0.)
    if k == 3:
        to = math.atan2(p[1] - DOG[1], p[0] - DOG[0]) + math.pi / 2; to = (to + math.pi) % TAU - math.pi; dog.pose(max(-.75, min(.75, to)) + jit(), .04 + jit(), .12 * w(t * 2.1) + jit(), .9 * w(t * 12) * (t > 11.2), blink(10.4, 12.0), A((11.0, .2), (11.4, 1.)), A((9.84, .3), (10.6, 1.), (11.4, .5)))
    elif above: dog.pose(.3 * w(t * .9) + jit(), .06, 0, .5 * w(t * 8), 0, .3, .4)
    if near:                                                                 # the beam goes to a table leg and comes back
        bpy.context.view_layer.update(); M = S["D"].matrix_world; e0, r0 = M @ Vector((-.17, -.29, .135)), M @ Vector((.15, -.30, .135)); dr = (M.to_3x3() @ Vector((0, -1, 0))).normalized(); lg = R.matrix_world @ Vector((0, -1.12, 0)) + (Matrix.Rotation(h - TU, 3, "Z") @ Vector((0, -1, 0))) * LG; S["leg"].location = (lg.x, lg.y, 0); toleg = (Vector((lg.x, lg.y, 0)) - Vector((e0.x, e0.y, 0))); hitl = abs(((a + TU + math.pi) % TAU) - math.pi) < .10 and t < 5.45; far = LG - .29 - .31 if hitl else 14.; e1 = e0 + dr * far; S["b1"].at(tuple(e0), tuple(e0.lerp(e1, .5)), tuple(e1)); S["spot"].location = e1 - dr * .03; S["spot"].hide_render = not hitl; on2 = hitl and t > 4.62; S["b2"].o.hide_render = not on2; S["b2"].at(tuple(e1), tuple(e1.lerp(r0, .5)), tuple(r0))
        for i, (o, q) in enumerate(zip(S["pu"], S["pv"])): u = (t * .62 + i / 5) % 1.; o.location = e0.lerp(e1, u); q.location = e1.lerp(r0, u); o.hide_render = not hitl; q.hide_render = not on2
    if above:
        H = S["H"]; n = len(H); on = H[:, 0] <= t; ag = np.clip((t - H[:, 0]) / .12, 0, 1); sc = np.where(on, .55 + .45 * ag + .9 * np.exp(-np.clip(t - H[:, 0], 0, 9) * 9.), 0.); V = S["v0"][None] * sc[:, None, None] + np.stack([H[:, 1], H[:, 2], np.where(on, 1.4, -30.)], 1)[:, None]; setv(S["dots"], V.reshape(-1, 3))
        if on.any(): i = np.where(on)[0][-1]; q = p + 1.12 * np.array((math.sin(h), -math.cos(h))); z = 1.40; S["b3"].o.hide_render = False; S["b3"].at((q[0], q[1], z), ((q[0] + H[i, 1]) / 2, (q[1] + H[i, 2]) / 2, z), (H[i, 1], H[i, 2], z))
    if k == 0: d = seg(t, 0, 3.12); cam.at((1.2 - .5 * d, -20.4 + .5 * d, 3.5), (-1.3 + .9 * d, 0, 2.7), 27, focus=(p[0], p[1] - 1., 2.2), fstop=1.1)
    elif k == 1: d = seg(t, 3.12, 6.0); T = R.matrix_world @ Vector((0, -1.12, 1.25)); s_ = Matrix.Rotation(h - TU, 3, "Z") @ Vector((0, -1, 0)); n_ = Vector((-s_.y, s_.x, 0)); m = T + s_ * 1.62; cam.at(tuple(m + n_ * (16.2 - .8 * d) + s_ * (.9 - .5 * d) + Vector((0, 0, 3.0))), tuple(m - s_ * .25 + Vector((0, 0, .85))), 32.5, focus=tuple(T + n_ * .4), fstop=1.0)
    elif k == 2: d = seg(t, 6.0, 9.84); cam.at((0, -5.81, 53.5 - 1.2 * d), (0, -5.8, 0), 36, focus=(0, -5.8, 1), fstop=4.)
    else: d = seg(t, 9.84, 13.4); cam.at((-1.2 + .8 * d, -31.0 + 1.0 * d, 6.4), (.1 + .1 * d, 0, 2.75), 29, focus=(0., -4.8 - 2.2 * d, 2.4), fstop=1.3)
def rail_done(t, x, y):
    """has the robot been here already?"""
    u = np.linspace(0, inu(t), 30); return any(math.hypot(x - q[0], y - q[1]) < RR * .95 for q in (rail(IN, float(v))[0] for v in u))
