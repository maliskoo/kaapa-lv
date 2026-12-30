"""Stop-motion clay cartoon: three women on a bus-stop bench in the same boots, three price tags. Omīte's is the lowest. No words."""
from clay import *
FPS = 12.5; DUR = 12.8; SPP = 48; S = {}; X = {"z": -3.65, "e": 0., "o": 3.55}; SEAT = 4.3
def scene():
    rng = np.random.default_rng(12); bpy.context.scene.render.use_motion_blur = False
    world("night", .55, rot=.6, tint=(.55, .72, 1.), bg=hexc("#1b2c52")); wood = claymat("#8a5a3a", .62, .25, 0, "wood"); iron = mat("iron", "#23272e", .45, .6)
    # snow: ground, a cap on the bench back and the roof
    sn = mat("snow", "#eef3fb", .62, 0, Subsurface_Weight=.35, Subsurface_Radius=(.6, .8, 1.), Subsurface_Scale=.5); n, l, b = nodes(sn); c = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 7; a.inputs["Detail"].default_value = 8; l.new(c.outputs["Object"], a.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .5; B.inputs["Distance"].default_value = .06; l.new(a.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    nx = 260; gx, gy = np.meshgrid(np.linspace(-40, 40, nx), np.linspace(-26, 60, nx)); gx, gy = gx.ravel(), gy.ravel(); h = .22 * np.sin(gx * .55 + .4) * np.cos(gy * .43) + .10 * np.sin(gx * 1.4 + gy * .9) + .9 * np.clip((gy - 3) / 12, 0, 1) - .10
    w_ = np.exp(-((gy + 3.2) / 3.2) ** 4) * np.exp(-(gx / 7.6) ** 8); h = h * (1 - w_) - .13 * w_
    for k, x in X.items():
        for s in (-.86, .86): h += (k != "o") * (.10 * np.exp(-((np.hypot((gx - x - s) / 1.0, (gy + 3.3) / 1.75) - 1.08) / .16) ** 2))      # snow pushed up round the soles
    g = grid(nx, nx, "ground"); setv(g, np.stack([gx, gy, h], 1)); obj("ground", g, sn)
    for y, z, r_ in ((-1.35, SEAT - .28, 0), (-.25, SEAT - .28, 0), (.85, SEAT - .28, 0)): put(kneaded(box(13.6, .92, .34, .10, 3), .02, .8, y), wood, None, (0, y, z))
    for z in (6.2, 7.5): put(kneaded(box(13.6, .30, .95, .09, 3), .02, .8, z), wood, None, (0, 1.75 + (z - 6) * .16, z), (-.14, 0, 0))
    for x in (-5.6, 5.6):
        tube(spline([(x, -1.6, -.2), (x, -1.45, 2.), (x, -1.2, SEAT - .5), (x, .6, SEAT - .5), (x, 1.5, SEAT + .3), (x, 2.0, 8.2)], 10), .20, "leg", m=iron); tube([(x, 1.5, -.2), (x, 1.2, SEAT - .5)], .18, "leg", m=iron)
    cap = grid(140, 24, "cap"); u, v = np.meshgrid(np.linspace(-6.9, 6.9, 140), np.linspace(-1, 1, 24)); u, v = u.ravel(), v.ravel(); hh = (.42 + .16 * np.sin(u * 1.1 + 1) + .10 * np.sin(u * 2.7)) * np.clip((6.9 - np.abs(u)) * 1.6, 0, 1) ** .5; setv(cap, np.stack([u, 2.0 + v * .40 * (1 + .1 * np.sin(u * 2)), 7.95 + hh * np.sqrt(np.clip(1 - v ** 2, 0, 1)) - .12 * np.abs(v)], 1)); obj("cap", cap, sn)
    # bus stop post with a timetable, houses with lit windows far behind, a lamp
    tube([(-7.6, 3.2, -1), (-7.6, 3.2, 17.5)], .17, "post", m=iron); put(box(3.0, .22, 3.0, .12, 3), claymat("#2358b8", .5, .3, 0, "sign"), None, (-7.6, 3.0, 16.2)); wh = claymat("#f2f0ea", .55, .3, 0, "white"); put(box(1.9, .16, 1.15, .22, 4), wh, None, (-7.6, 2.84, 16.35))
    bl = claymat("#2358b8", .5, .3, 0, "sign2"); [put(box(.42, .1, .42, .05), bl, None, (-7.6 + q * .56, 2.74, 16.48)) for q in (-1, 0, 1)]; [put(ball(.20, .10, .20, 24), wh, None, (-7.6 + q * .55, 2.84, 15.72)) for q in (-1, 1)]
    warm = mat("window", (1, .72, .35), .5, 0, Emission_Color=(1., .50, .14), Emission_Strength=2.0); hs = ["#8d3b3a", "#c08a45", "#516a84", "#a5654a", "#6b7f63"]; roof = claymat("#3a3338", .7, .2, 0, "roof"); x = -34.
    for i in range(7):
        w = rng.uniform(8, 11); hgt = rng.uniform(11, 17); m = claymat(hs[i % 5], .7, .3, 0, "house"); put(kneaded(box(w, 5, hgt, .3, 3), .12, .4, i), m, None, (x + w / 2, 38, hgt / 2 + 1)); put(kneaded(prism([(-w / 2 - .5, 0), (w / 2 + .5, 0), (0, w * .42)], -3, 3, "roof", .15, 2), .1, .4, i), sn if i % 2 else roof, None, (x + w / 2, 38, hgt + 1), (math.pi / 2, 0, 0))
        for r in range(int(hgt // 4)):
            for q in range(3):
                if rng.random() < .62: put(box(1.35, .2, 1.8, .1), warm, None, (x + w / 2 + (q - 1) * 2.7, 35.4, 4 + r * 3.9))
        x += w + .6
    tube(spline([(8.4, 6.5, -1), (8.4, 6.5, 15), (8.1, 6.3, 17.6), (6.6, 5.6, 18.6), (5.4, 5.1, 18.3)], 10), .2, "lamp", m=iron); put(lathe([(.10, .75), (.35, .70), (.60, .45), (1.35, -.12), (1.40, -.22), (1.25, -.18), (.5, .3), (.1, .4)], 60), claymat("#2f6b5b", .45, .3, 0, "shade"), None, (5.3, 5.0, 17.7)); q = obj("bulb", ball(.62, .62, .5, 32), mat("bulb", (1, .8, .5), .4, 0, Emission_Color=(1., .66, .30), Emission_Strength=9.)); q.location = (5.3, 5.0, 17.45)
    # people
    bo, so, inn = claymat("#1d1a1c", .34, .35, .02, "boot"), claymat("#121114", .6, .3, 0, "sole"), claymat("#5b5458", .8, .3, 0, "gore")
    P = S["P"] = {}
    for k, skin, coat, trous, sc, tall in (("z", "zane", "#a81f38", "#2c3350", 1., 5.7), ("e", "elza", "#1f7a63", "#6a4a3a", .97, 5.4), ("o", "omite", "#6d5aa6", "#8d8792", .86, 4.6)):
        p = P[k] = Person(X[k], SEAT + .02, SKIN[skin], coat, scale=sc, seed={"z": 1., "e": 2.2, "o": 3.7}[k], hips=2.0 if k != "o" else 2.25, tall=tall); p.legm = claymat(trous, .7, .5, .03, "trousers"); p.legs = [Limb(.60 if k != "o" else .55, p.legm, 4, [1.12, 1.02, .95, .86]) for _ in (0, 1)]; p.boots = [boot(bo, so, inn) for _ in (0, 1)]; p.head(1.66 if k != "o" else 1.72, eye=.18 if k != "o" else .15, nose=(.24, .33, .24) if k != "o" else (.40, .46, .38), lashes=k != "o")
        for i, B_ in enumerate(p.boots): B_.scale = (sc * .98,) * 3
    z, e, o = P["z"], P["e"], P["o"]
    # Zane: red knitted hat with a bobble, dark bob, cream scarf
    hr = claymat("#33211c", .5, .5, .03, "hair"); R = z.r
    for i in range(15):
        a = -1.95 + i * 3.9 / 14; x0, y0 = math.sin(a) * R, math.cos(a) * R; lb = Limb(.34, hr, 4, [.8, 1.05, 1.05, .6], z.h); lb.at((x0 * .80, y0 * .80, .95), (x0 * 1.04, y0 * 1.03, .25), (x0 * 1.09, y0 * 1.08, -.65), (x0 * .98, y0 * .97, -1.35 + .1 * math.sin(i * 2.)))
    for i in range(7): a = -.95 + i * .30; lb = Limb(.25, hr, 3, [.8, 1.1, .7], z.h); lb.at((math.sin(a) * 1.2, -math.cos(a) * 1.25, 1.12), (math.sin(a) * 1.52, -math.cos(a) * 1.50, .86), (math.sin(a + .12) * 1.60, -math.cos(a + .12) * 1.54, .60 - .05 * (i % 2)))
    hat = claymat("#d8b04a", .75, .5, .03, "hat"); t = lathe([(0, 1.05), (.6, 1.0), (1.15, .72), (1.55, .25), (1.72, -.35), (1.70, -.6)], 72); put(kneaded(t, .04, 1.5, 4.), hat, z.h, (0, .06, .92))
    for i in range(30): a = i / 30 * 2 * math.pi; r_ = put(ball(.155, .15, .42, 20, "rib", .03, i), hat, z.h, (math.sin(a) * 1.72, .06 + math.cos(a) * 1.66, .62))
    for i in range(46): v = Vector(rng.normal(0, 1, 3)).normalized(); put(ball(.17, .17, .26, 14, "pom", .04, i), hat, z.h, tuple(Vector((0, .06, 2.32)) + v * .34), tuple(v.to_track_quat("Z", "Y").to_euler()))
    # Elza: fair plait over the shoulder, white ear warmers
    fr = claymat("#9a4a26", .5, .55, .05, "auburn"); R = e.r
    for sd in (-1, 1):                                    # centre parting, two wings that frame the face
        for i in range(9):
            q = i / 8; lb = Limb(.27, fr, 5, [.75, 1.05, 1.1, 1.05, .8], e.h); y0 = lerp(-1.18, .5, q); lb.at((sd * .06, y0 * .98, lerp(1.34, 1.74, math.sin(q * 2.2))), (sd * lerp(.66, .8, q), y0 * 1.06 - .22 * (1 - q), lerp(1.18, 1.52, q)), (sd * lerp(1.22, 1.35, q), y0 * .98 - .10 * (1 - q), lerp(.66, 1.0, q)), (sd * lerp(1.56, 1.68, q), y0 * .72, lerp(-.05, .3, q)), (sd * lerp(1.60, 1.66, q), y0 * .55 + .1, lerp(-.75, -.6, q)))
    put(ball(1.62, 1.35, 1.7, 48, "back", .03), fr, e.h, (0, .34, .10)); 
    for i in range(7): sd = 1 if i % 2 else -1; put(ball(.40 - i * .022, .34, .46, 28, "plait", .05, i), fr, e.h, (1.22 + .10 * sd + i * .02, -.62 - i * .10, -1.15 - i * .46), (0, sd * .45, 0))
    put(ball(.24, .22, .22), claymat("#a81f38", .5, .3, 0, "bow"), e.h, (1.36, -1.34, -4.30)); wl = claymat("#f4efe6", .85, .6, .05, "wool")
    for sx in (-1, 1): put(ball(.42, .66, .70, 36, "muff", .06, sx), wl, e.h, (sx * 1.78, .05, .0))
    Limb(.15, wl, 5, None, e.h).at((-1.78, .1, .5), (-1.35, .12, 1.45), (0, .14, 1.98), (1.35, .12, 1.45), (1.78, .1, .5))
    # Omīte: headscarf with dots, grey fringe, round glasses
    gr = claymat("#cfcdd0", .5, .5, .05, "grey"); R = o.r
    for i in range(9): a = -1. + i * .25; lb = Limb(.27, gr, 3, [.7, 1.1, .7], o.h); lb.at((math.sin(a) * .5, -R * .80, 1.25), (math.sin(a) * 1.0, -R * .90 + abs(a) * .22, .98), (math.sin(a) * 1.42, -R * .62 + abs(a) * .1, .52 - .1 * abs(a)))
    sc_ = claymat("#c8452f", .66, .5, .04, "scarf"); prof = [(1.95 * math.sin(a), 1.95 * math.cos(a)) for a in np.linspace(0, 2.35, 22)]; m_ = lathe(prof, 90)
    b_ = bmesh.new(); b_.from_mesh(m_); dl = [f for f in b_.faces if (lambda c: c.y < -.62 - .22 * c.z and c.z < 1.42)(f.calc_center_median())]; bmesh.ops.delete(b_, geom=dl, context="FACES"); b_.to_mesh(m_); b_.free(); q = put(kneaded(m_, .05, 1.2, 2.), sc_, o.h, (0, .05, .05)); so_ = q.modifiers.new("s", "SOLIDIFY"); so_.thickness = .20; so_.offset = -.3; su = q.modifiers.new("u", "SUBSURF"); su.render_levels = 1
    for sx in (-1, 1): Limb(.24, sc_, 4, [1.2, 1, .9, .8], o.h).at((sx * 1.62, -.55, -.62), (sx * 1.15, -1.1, -1.32), (sx * .5, -1.42, -1.72), (0, -1.5, -1.80)); put(ball(.30, .16, .62, 28, "tail", .05), sc_, o.h, (sx * .30, -1.52, -2.25), (.1, sx * -.35, 0))
    put(ball(.27, .24, .25), sc_, o.h, (0, -1.58, -1.80))
    for i in range(70):
        a, t_ = rng.uniform(0, 6.28), math.acos(rng.uniform(-.55, 1)); v = Vector((math.sin(t_) * math.cos(a), math.sin(t_) * math.sin(a), math.cos(t_)))
        if v.y * 1.95 < -.75 - .22 * v.z * 1.95 and v.z * 1.95 < 1.5: continue
        put(ball(.13, .13, .035, 18, "dot", 0.), wl, o.h, tuple(v * 2.0 + Vector((0, .05, .05))), tuple(v.to_track_quat("Z", "Y").to_euler()))
    wire = mat("wire", (.75, .60, .32), .22, 1.)
    for sx in (-1, 1): tube([(sx * .62 + .47 * math.cos(a), -1.62 - .02 * abs(math.cos(a)), .26 + .45 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .035, "rim", True, 5, wire).parent = o.h; tube([(sx * 1.07, -1.58, .32), (sx * 1.60, -.9, .36), (sx * 1.78, -.1, .30)], .032, "arm", m=wire).parent = o.h
    tube([(-.16, -1.70, .32), (0, -1.76, .38), (.16, -1.70, .32)], .035, "bridge", m=wire).parent = o.h
    for p, col, r_ in ((z, "#a9ccd6", .37), (e, "#efe6d6", .35)): m = claymat(col, .8, .6, .05, "shawl"); [Limb(r_, m, 6, None, p.neck).at((-1.25, -.35, .02 + k * .26), (-.7, -1.25, -.14 + k * .26), (.7, -1.25, -.18 + k * .26), (1.3, -.3, .0 + k * .26), (.5, .9, .15 + k * .26), (-.7, .9, .15 + k * .26)) for k in (0, 1)]; Limb(r_ * 1.05, m, 4, [1, 1, 1.1, 1.15], p.up).at((-.55, -1.2, p.tall - .15), (-.72, -1.70, p.tall - 1.0), (-.78, -1.93, p.tall - 2.), (-.74, -2.0, p.tall - 3.1))
    for p, col in ((z, "#a9ccd6"), (e, "#d8b04a"), (o, "#e7a9b5")): m = claymat(col, .8, .6, .05, "mitts"); p.mits = [p.mitten(0, m), p.mitten(1, m)]
    # thermos cup for Omīte
    cu = S["cup"] = node(); put(lathe([(0, 0), (.42, 0), (.50, .08), (.60, 1.05), (.56, 1.08), (.52, 1.02), (.44, .14), (0, .10)], 48), mat("steel", (.82, .83, .85), .25, 1.), cu); put(lathe([(0, .88), (.505, .88)], 40), mat("tea", "#6a2c0c", .08, 0, Coat_Weight=1.), cu)
    S["tags"] = {k: tag(t, None) for k, t in (("z", "189 €"), ("e", "169 €"), ("o", "122,99 €"))}
    # snowflakes made of wool
    S["fl"] = [(put(ball(rng.uniform(.05, .11), None, None, 10, "flake", .1, i), wl), rng.uniform(-13, 13), rng.uniform(-9, 14), rng.uniform(0, 26), rng.uniform(1.5, 2.4), rng.uniform(0, 6.28)) for i in range(230)]
    area((5.3, 3., 16.8), (0, -1.5, 3), 2.2, 3300, (1., .68, .36)); area((-15, -16, 15), (0, 0, 5), 10, 2600, (.55, .70, 1.)); area((4, -20, 6), (0, 0, 4), 12, 1500, (1., .80, .62)); area((-9, 12, 11), (0, 0, 7), 5, 1800, (.5, .66, 1.)); S["cam"] = Cam(30)
def step(t, *ks): return keys(t, *ks)
def frame(t):
    t = math.floor(t * FPS + 1e-4) / FPS; P = S["P"]; z, e, o = P["z"], P["e"], P["o"]; w = lambda f, p=0.: math.sin(t * f + p); rn = np.random.default_rng(int(round(t * FPS)))
    jit = lambda a=.012: float(rn.uniform(-a, a))
    # --- acting
    A = lambda *k: keys(t, *k)
    zy = A((0, .06), (5.9, .06), (6.25, .62), (7.3, .62), (7.6, .05), (8.5, .05), (8.8, .40)); zp = A((0, .02), (5.9, -.02), (6.25, .34), (7.3, .36), (7.6, .50), (8.5, .50), (8.8, .05)); zl = A((0, .02), (6.2, .02), (6.65, .30), (7.3, .30), (7.65, .16), (8.6, .16), (8.9, .04))
    ey = A((0, -.05), (6.0, -.05), (6.35, .58), (7.35, .58), (7.65, .0), (8.55, .0), (8.85, -.42)); ep = A((0, .02), (6.0, .02), (6.35, .36), (7.35, .38), (7.65, .52), (8.55, .52), (8.85, .05)); el = A((0, .02), (6.25, .02), (6.7, .34), (7.35, .34), (7.7, .18), (8.65, .18), (8.95, .04))
    z.pose(zl + .012 * w(1.7), A((6.2, 0.), (6.65, .10), (7.3, .10), (7.65, 0.)), A((6.2, 0), (6.65, .16), (7.4, .16), (7.7, 0)), zy + jit(), zp + jit(), -.04 + jit(.008), .006 * w(1.9)); e.pose(el + .012 * w(1.6, 1), A((6.25, 0.), (6.7, .08), (7.35, .08), (7.7, 0.)), A((6.25, 0), (6.7, .12), (7.45, .12), (7.75, 0)), ey + jit(), ep + jit(), .03 + jit(.008), .006 * w(1.8, 2))
    close = t >= 9.4; oy = A((0, .02), (9.6, .02), (10.0, -.55), (10.9, -.55), (11.25, .0)); op = A((0, .10), (9.6, .06), (10.0, .02), (11.25, .0)); sip = A((5.4, 0.), (5.9, 0.), (6.5, 1.), (7.5, 1.), (8.1, 0.), (11.2, 0.), (11.7, 1.), (12.8, 1.)); o.pose(.03 + .01 * w(1.5, 2), 0., 0., oy + jit(), op - .24 * sip + jit(), .02 + jit(.008), .006 * w(1.7, 4))
    bk = lambda *ts: max([0.] + [1. - abs(t - q) / .10 for q in ts if abs(t - q) < .10])
    shock = lambda a, b: keys(t, (a, 0.), (a + .25, 1.)) * (t < b)
    s1, s2 = keys(t, (6.55, 0.), (6.8, 1.), (8.5, 1.), (8.8, .55)), keys(t, (6.65, 0.), (6.9, 1.), (8.6, 1.), (8.9, .55))
    z.face(lerp(.75, -.55, s1), lerp(.1, .9, s1), lerp(0., .9, s1), (lerp(.0, .55, s1) if t < 7.4 else 0, -.25 * s1 if t < 8.5 else .0), bk(1.1, 6.0, 7.5, 8.9), lerp(.52, .26, s1)); e.face(lerp(.6, -.6, s2), lerp(.1, 1., s2), lerp(0., 1., s2), (lerp(.0, .5, s2) if t < 7.45 else 0, -.25 * s2 if t < 8.6 else .0), bk(2.4, 6.1, 7.6, 9.0), lerp(.46, .24, s2))
    sm = A((0, .45), (10.2, .45), (10.6, 1.15), (12.8, 1.2)); o.face(sm, A((0, .1), (10.0, .1), (10.35, .95), (11.2, .3)), 0., (A((9.6, 0.), (9.85, -.8), (11., -.8), (11.2, 0.)), 0.), max(bk(3.6, 5.8, 9.9), .75 * sip), A((0, .42), (10.2, .42), (10.6, .66)), -.78)
    # --- feet
    for k, p in P.items():
        sc = p.scale
        for i, sx in enumerate((-1, 1)):
            hip = (X[k] + sx * .85 * sc, -.9, SEAT + .55 * sc)
            if k == "z": tap = .22 * max(0, math.sin(t * 7.5 + 0)) * (t < 1.6) * (i == 1); an = (X[k] + sx * .88, -2.75, .03); rot = (-tap, 0, sx * -.16)
            elif k == "e": q = keys(t, (1.9, 0.), (2.3, 1.), (3.0, 1.), (3.4, 0.)) if i == 1 else 0; an = (X[k] + sx * .84 - 1.1 * q, -2.8 - .95 * q, .03 + .28 * math.sin(math.pi * q) + .15 * q); rot = (.0, -.10 * q, sx * -.14 - .15 * q)
            else: sw = .34 * math.sin(t * 5.2 + (math.pi if i else 0)); an = (X[k] + sx * .78, -2.75 - 1.55 * math.sin(sw), .95 + .9 * (1 - math.cos(sw))); rot = (-sw, 0, sx * -.12)
            B = p.boots[i]; B.location = an; B.rotation_euler = rot; bpy.context.view_layer.update(); top = B.matrix_world @ Vector((0, .05, 2.6)); sh = B.matrix_world @ Vector((0, .05, 3.6)); kn = (hip[0] + sx * .06, -2.75 - (.25 if k == "o" else .1), SEAT + .62 * sc); p.legs[i].at(hip, (hip[0], -1.9, SEAT + .72 * sc), kn, tuple(sh), tuple(top))
        T = S["tags"][k]; B = p.boots[1 if k == "e" else 0]; loop = B.matrix_world @ Vector((0, -.80, 2.98)); T.location = loop; T.rotation_euler = ((min(-.20, B.rotation_euler.x - .30) if k == "o" else -.20) + .03 * w(3.1, X[k]), .09 * w(3.6, X[k]) * (1.7 if k == "o" else 1.), .04)
    # --- hands
    for p, h0, h1 in ((z, (-.75, -2.3, SEAT + 1.55), (.75, -2.3, SEAT + 1.5)), (e, (-.62, -2.25, SEAT + 1.45), (.62, -2.25, SEAT + 1.45))):
        for i, h_ in enumerate((h0, h1)): q = (X["z" if p is z else "e"] + h_[0], h_[1] - .25 * (zl if p is z else el), h_[2]); p.arm(i, q); p.mits[i].location = q; p.mits[i].rotation_euler = (.9, 0, (-1, 1)[i] * -.35)
    ch = Vector((X["o"] + .30, -2.35, SEAT + 2.35)); mo = o.world((0, -1.70, -.84), o.h); ti = -.62 * sip; Rc = Matrix.Rotation(ti, 3, "X"); cup = ch.lerp(mo - Rc @ Vector((0, .54, 1.07)), sip); cup.y -= .5 * math.sin(math.pi * sip); S["cup"].location = cup; S["cup"].rotation_euler = (ti, 0, 0)      # the rim nearest to her touches her lip and the cup tips towards her
    for i, sx in enumerate((-1, 1)): q = cup + Rc @ Vector((sx * .62, .0, .42)); o.arm(i, q, .7); o.mits[i].location = q; o.mits[i].rotation_euler = (.3 + ti * .6, sx * .5, 0)
    for f, x, y, z0, v, ph in S["fl"]: zz = (z0 - t * v) % 26 - .3; f.location = (x + .5 * math.sin(t * .8 + ph) + .25 * t % 1 * 0, y, zz)
    # --- camera
    c = S["cam"]
    if t < 5.4: x = keys(t, (0, X["z"] - .3), (1.35, X["z"] - .2), (2.0, X["e"] - .25), (3.15, X["e"] - .15), (3.8, X["o"] - .3), (5.4, X["o"] - .15)); c.at((x + .5, -17.5, 3.4), (x - .05, -2.6, 2.75), 27, focus=(x, -3.2, 2.6), fstop=.55)
    elif t < 9.4: d = keys(t, (5.4, 46.), (9.4, 42.5)); c.at((.6, -d, 8.6), (-.05, 0, 8.9), 30, focus=(0, -2.2, 8), fstop=1.1)
    else: d = keys(t, (9.4, 0.), (12.8, 1.)); c.at((lerp(1.2, 1.7, d), -17.5 + d * 1.2, 9.6), (X["o"] - .35, -.6, 9.0), 29, focus=(X["o"], -1.6, 9.4), fstop=.55)
