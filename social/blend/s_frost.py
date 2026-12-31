"""Stop-motion clay film: why a phone switches itself off in the frost. Inside the battery small orange balls carry the current from one side to the other; cold makes them slow. Under the coat they get going again, and the picture of man, dog and cat can be taken. No words. Unit 10 cm."""
from clay import *
from yarn import knit
from s_perfume import clear
import s_bench as B, s_wash as W, s_trio as TR
FPS = 12.5; DUR = 13.4; SPP = 28; S = {}; CUTS = (0., 3.36, 7.12, 9.36, 11.68); TAU = 2 * math.pi; hide = W.hide; XM, XP = 200., 300.
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def phone():
    """a phone held upright, screen towards -y, 2.1 x 4.3; battery sign and the name are drawn by light"""
    e = node(); bd = claymat("#2b2d33", .35, .2, .02, "phbody"); put(kneaded(box(2.25, .34, 4.5, .15, 5), .008, 1.), bd, e); sc = S["scr"] = mat("scr", (.012, .014, .022), .10, 0, Coat_Weight=1.); put(box(2.02, .04, 4.24, .02, 2), sc, e, (0, -.175, 0)); o1 = S["ico"] = mat("ico", (0, 0, 0), .5, 0, Emission_Color=(1, 1, 1), Emission_Strength=1.2); f1 = S["fill"] = mat("fill", (0, 0, 0), .5, 0, Emission_Color=hexc("#38d86b"), Emission_Strength=1.3)
    z0 = .1; w, h, t = 1.05, 1.95, .10; [put(box(a, .02, b, .008, 1), o1, e, (x, -.205, z0 + z)) for a, b, x, z in ((w, t, 0, h / 2), (w, t, 0, -h / 2), (t, h, w / 2 - t / 2, 0), (t, h, -w / 2 + t / 2, 0), (.42, .16, 0, h / 2 + .14))]; g = S["lev"] = put(box(1., .02, 1., 0), f1, e, (0, -.205, 0)); S["lz"] = (z0 - h / 2 + .16, h - .32, w - .34); q = decal("logo", lambda u, v: (-.46 + .92 * u, -.208 + 0 * u, 1.70 + (v - .5) * .234), (1, 1, 1), .5, 0, 30, 8, e, emit=1.1); S["logo"] = q; S["pm"] = [m for m in q.data.materials]; return e
def level(v): z, h, w = S["lz"]; g = S["lev"]; g.scale = (w, 1, max(.001, h * v)); g.location.z = z + h * v / 2
def glow_(on, v):
    level(v); red = ss((.30 - v) / .1); nodes(S["fill"])[2].inputs["Emission Color"].default_value = tuple(np.append(np.array(hexc("#38d86b")) * (1 - red) + np.array(hexc("#ff3b2f")) * red, 1))
    for q, e in (("ico", 1.2), ("fill", 1.3)): nodes(S[q])[2].inputs["Emission Strength"].default_value = e * on
    S["lev"].hide_render = on < .5; nodes(S["pm"][0])[2].inputs["Emission Strength"].default_value = .25 + .85 * on
def scene():
    W.scene(); m = S["m"] = W.S["p"]; dog = S["dog"] = W.S["dog"]; keep = set()
    for q in (m.root, dog.root, *[a.o for a in m.arms], *m.mits, *m.cuff, *[l.o for l in m.legs], *m.shoes): keep |= {q, *q.children_recursive}
    for q in list(D.objects):
        if q not in keep and q.type != "CAMERA": D.objects.remove(q)
    for q in list(m.h.children):                                   # the hat takes the place of the hair on top
        if q.type in ("CURVE", "MESH") and q.data.materials and q.data.materials[0].name.startswith("hair") and (q.name.startswith("cap") or (q.type == "CURVE" and max(p.co[2] for sp in q.data.splines for p in sp.points) > .9)): keep.discard(q); q.hide_render = True; S.setdefault("bald", []).append(q)
    S["cam"] = W.S["cam"]; B.scene(); fl = {f[0] for f in B.S["fl"]}
    for q in list(D.objects):
        if q in keep or q in fl or q == S["cam"].o or q in S["bald"]: continue
        if q.type in ("LIGHT", "CAMERA") or not (q.name.startswith("ground") or q.location.y > 30): D.objects.remove(q)
    for x in D.materials:
        if x.name.startswith("window"): x.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.6
    bpy.context.scene.camera = S["cam"].o; rng = np.random.default_rng(8); bpy.context.scene.render.use_motion_blur = False; world("studio", .55, rot=1.2, tint=(.84, .90, 1.), bg=hexc("#8f9fd0")); gm = S["gm"] = [q for q in D.objects if q.name.startswith("ground")][0]; c = co(gm); c[:, 2] = np.where(c[:, 1] < 12, .06 * np.sin(c[:, 0] * .9) * np.cos(c[:, 1] * .7) + .04 * np.sin(c[:, 0] * 2.3 + c[:, 1]) - .06, c[:, 2]); setv(gm.data, c); S["set"] = [gm] + [q for q in D.objects if q.location.y > 30]
    sn = claymat("#f7faff", .7, .35, .28, "snowc"); gr = claymat("#2f6b4f", .8, .5, .03, "fir"); tk = claymat("#5a3a2a", .7, .4, .02, "trunk")
    for x, y, s_ in ((-6.4, 9, 1.0), (7.2, 12, 1.25)):
        S["set"].append(put(lathe([(0, 0), (.55 * s_, 0), (.45 * s_, 3), (0, 3)], 24), tk, None, (x, y, 0)))
        for i in range(4): r = (2.9 - .62 * i) * s_; z = (1.7 + 1.9 * i) * s_; S["set"].append(put(kneaded(lathe([(0, 2.7 * s_), (r * .45, 1.3 * s_), (r, 0), (r * .8, -.12), (0, .2)], 48), .10, 1.3, i), gr, None, (x, y, z))); S["set"].append(put(kneaded(lathe([(0, 2.8 * s_), (r * .40, 1.55 * s_), (r * .60, .95 * s_), (r * .5, .95 * s_), (0, 2.2 * s_)], 40), .10, 2., i), sn, None, (x, y, z)))
    # winter clothes for the man: a hat with a bobble, a scarf; the coat stays blue
    rd, wt = claymat("#cf4a2f", .72, .25, .05, "wool"), claymat("#f6ecdc", .72, .25, .05, "wool2"); HA = lambda v: float(np.interp(v, (0, .15, .35, .6, .82, 1.), (1.98, 2.0, 1.95, 1.66, 1.10, .40))); hk = knit(lambda v: (0, .22, .52 + 2.05 * v), HA, lambda v: HA(v) * .92, lambda v: (1, 0, 0), lambda v: (0, .98, -.14 * (1 - v)), 60, 27, lambda i, j: 1 if j in (5, 9, 10, 14) else 0, [rd, wt], lambda j: j < 5, dep=.075, p=2.1, close=(False, True)); h = obj("hat", hk, None, 180); h.parent = m.h; pm = [put(ball(.20, .20, .30, 14, "pom", .05, i), wt, m.h, tuple(Vector((0, .22, 2.86)) + v * .32), tuple(v.to_track_quat("Z", "Y").to_euler())) for i, v in enumerate(Vector(rng.normal(0, 1, 3)).normalized() for _ in range(44))]; sc = claymat("#e8b23a", .78, .55, .05, "shawl"); sh = [Limb(.38, sc, 6, None, m.neck) for _ in (0, 1)]; [q.at((-1.3, -.30, .02 + k * .30), (-.75, -1.25, -.18 + k * .30), (.75, -1.25, -.22 + k * .30), (1.35, -.25, .0 + k * .30), (.5, .95, .15 + k * .30), (-.7, .95, .15 + k * .30)) for k, q in enumerate(sh)]; keep |= {h, *pm, *[q.o for q in sh]}
    S["who"] = [q for q in keep if q.type != "EMPTY"]; c_ = S["cat"] = TR.Cat(claymat("#e08a35", .75, .55, .06, "cfur"), claymat("#a9551c", .75, .5, .04, "cdark"), claymat("#f7ead8", .75, .5, .08, "ccream"), [rd, wt, sc]); hide(c_.wear, True); S["ph"] = phone(); S["ice"] = []; icm = clear("ice", (.90, .96, 1.), .12, 1.31, (.95, .98, 1.))
    for i in range(16): a = rng.uniform(0, TAU); S["ice"].append((put(kneaded(ball(rng.uniform(.10, .2), .05, rng.uniform(.10, .22), 14, "rime", .2, i), .03, 6.), sn, S["ph"], (1.05 * math.copysign(1, math.cos(a)) * (1 if abs(math.cos(a)) > .45 else abs(math.cos(a)) * 2), -.16, 2.15 * math.copysign(1, math.sin(a)) * (1 if abs(math.sin(a)) >= .89 or abs(math.cos(a)) <= .45 else abs(math.sin(a)) * 1.1))), i / 16))
    S["glow"] = D.objects.new("glow", D.lights.new("glow", "POINT")); link(S["glow"]); S["glow"].data.color = (1., .52, .18); S["glow"].data.shadow_soft_size = .8
    # --- inside the battery: dark layers below, blue layers above, a liquid between; the balls climb and light a lamp
    G = S["mac"] = []; dk, bl = claymat("#3c3f47", .55, .4, .02, "graphite"), claymat("#2f6fb5", .45, .35, .05, "oxide"); S["slab"] = []
    for i in range(5): G.append(put(kneaded(box(6.2, 3.0, .52, .16, 4), .03, 1., i), dk, None, (XM, 0, -5.6 + i * .92)))
    for i in range(5): G.append(put(kneaded(box(6.2, 3.0, .52, .16, 4), .03, 1., i + 7), bl, None, (XM, 0, 2.6 + i * .92)))
    S["liq"] = clear("liq", (.95, .985, .98), .02, 1.05, (.95, .99, .99)); G.append(put(kneaded(box(6.6, 3.2, 14.2, .3, 4), .01, .6), S["liq"], None, (XM, .1, .1))); sh_ = claymat("#d9dde2", .35, .3, .04, "case"); G += [put(kneaded(box(.55, 3.8, 14.8, .2, 4), .02, .6, s), sh_, None, (XM + s * 3.62, .1, 0)) for s in (-1, 1)] + [put(kneaded(box(7.8, 3.8, .6, .2, 4), .02, .6, 3.), sh_, None, (XM, .1, -7.3))]; bk = S["bk"] = claymat("#f3cfa0", .78, .35, .03, "warmwall"); G.append(put(box(60, .4, 60, 0), bk, None, (XM, 7, 0)))
    om = S["om"] = claymat("#f0801f", .40, .3, .10, "ion"); S["ion"] = []
    for i in range(34): r = .27; q = put(ball(r, r, r, 28, "ion", .04, i), om); S["ion"].append((q, i / 34, rng.uniform(-2.6, 2.6), int(rng.integers(0, 4)), int(rng.integers(0, 4)), rng.uniform(0, TAU), rng.uniform(.85, 1.2), rng.uniform(-2.6, 2.6))); G.append(q)
    S["fr"] = []
    for i in range(46): s_ = 1 if i % 2 else -1; z = rng.uniform(-1.6, 2.2); L = rng.uniform(.9, 2.6); q = put(kneaded(lathe([(0, L), (.07, L * .72), (.16, L * .35), (.24, 0), (0, -.1)], 9), .03, 3., i), icm if i % 3 else sn, None, (XM + s_ * 3.3, rng.uniform(-1.4, -.2), z), (0, -s_ * (math.pi / 2 + rng.uniform(-.45, .45)), 0)); S["fr"].append((q, rng.uniform(0, 1))); G.append(q)
    S["ml"] = [area((XM - 12, -15, 13), (XM, 0, 0), 8, 3300, (1., .95, .88)), area((XM + 13, -12, 3), (XM, 0, 0), 9, 1500, (.88, .95, 1.)), area((XM, 5.5, 3), (XM, 0, 0), 6, 700, (1., 1., 1.))]; S["ml"][2].visible_camera = S["ml"][2].visible_transmission = False
    # --- the picture they took
    fw, fh = 5.2, 8.6; pp = S["pic"] = [put(kneaded(box(fw + .9, .25, fh + 2.0, .06, 3), .01, .8), claymat("#fbf7ee", .6, .25, .06, "paper"), None, (XP, 0, -.55))]; im = os.path.join(HERE, "..", "data", "frost-photo.jpg"); pm_ = mat("photo", (.8, .8, .8), .32, 0, Coat_Weight=.5, Coat_Roughness=.1); q = grid(2, 2, "photo"); setv(q, np.array([(-fw / 2, 0, -fh / 2), (fw / 2, 0, -fh / 2), (-fw / 2, 0, fh / 2), (fw / 2, 0, fh / 2)])); o = obj("photo", q, pm_); o.location = (XP, -.14, 0); pp.append(o)
    if os.path.exists(im): n, l, b = nodes(pm_); t = N(n, "TexImage"); t.image = image(im, False); t.interpolation = "Cubic"; l.new(t.outputs[0], b.inputs["Base Color"])
    pp.append(decal("logo", lambda u, v: (XP - .75 + 1.5 * u, -.150 + 0 * u, -4.88 + (v - .5) * .381), (.86, .13, .07), .5, 0, 40, 10)); pp.append(put(box(80, .4, 60, 0), claymat("#5c78b8", .78, .4, .03, "wallp"), None, (XP, 1.2, 0))); S["pl"] = [area((XP - 11, -14, 12), (XP, 0, 0), 8, 2900, (1., .95, .88)), area((XP + 12, -12, 3), (XP, 0, 0), 9, 1300, (.88, .95, 1.))]; pn = claymat("#e4573d", .35, .3, .05, "pin"); pp.append(put(ball(.34, .24, .34, 30, "pin", .03), pn, None, (XP, -.32, 4.75))); S["tilt"] = pp[:3] + [pp[-1]]
    S["key"] = [area((-14, -17, 18), (0, 0, 5), 9, 3900, (1., .93, .84)), area((14, -13, 10), (0, 0, 5), 10, 1900, (.78, .88, 1.)), area((2, 13, 19), (0, 2, 7), 9, 2300, (.95, .96, 1.))]; S["fla"] = area((0, -26, 10), (0, 0, 6), 2., 1, (1., 1., 1.))
def co(o): c = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", c); return c.reshape(-1, 3)
def frame(t):
    t = math.floor(t * FPS + 1e-4) / FPS; A = lambda *q: keys(t, *q); w = math.sin; rn = np.random.default_rng(int(round(t * FPS)) + 5); jit = lambda a=.008: float(rn.uniform(-a, a)); k = max(i for i, c in enumerate(CUTS) if t >= c - 1e-4); still = os.environ.get("PHOTO"); k = 3 if still else k; m, dog, cat, cam, ph = S["m"], S["dog"], S["cat"], S["cam"], S["ph"]; blink = lambda *q: max([0.] + [1. - abs(t - x) / .10 for x in q if abs(t - x) < .10]); mac, pic = k == 1, k == 4; out_ = not (mac or pic)
    [setattr(q, "hide_render", not out_) for q in S["who"] + S["set"] + S["key"]]; [setattr(f[0], "hide_render", not out_) for f in B.S["fl"]]; [setattr(q, "hide_render", not mac) for q in S["mac"] + S["ml"]]; [setattr(q, "hide_render", not pic) for q in S["pic"] + S["pl"]]; hide(ph, not out_ or k == 3); hide(cat.root, k != 3); hide(cat.wear, True); hide(dog.wear, True); S["glow"].hide_render = k != 2; S["fla"].hide_render = k != 3
    for f, x, y, z0, v, p_ in B.S["fl"]: f.location = (x * .8 + .5 * w(t * .8 + p_), y, (z0 - t * v) % 22 - .2)
    if pic:
        d = seg(t, 11.68, 13.4); r = -.05 + .03 * w((t - 11.68) * 5) * math.exp(-(t - 11.68) * 2.2)
        for q in S["tilt"]: q.rotation_euler = (0, r, 0) if q.name.startswith(("photo", "c")) else (0, 0, 0)
        R = Matrix.Rotation(r, 3, "Y"); pv = Vector((XP, 0, 4.75)); base = {0: Vector((XP, 0, -.55)), 1: Vector((XP, -.14, 0))}; [setattr(S["tilt"][i], "location", pv + R @ (base[i] - pv)) for i in (0, 1)]; S["tilt"][2].rotation_euler = (0, r, 0); S["tilt"][2].location = pv - R @ pv; cam.at((XP + .9 - .5 * d, -27.6 + 1.3 * d, .7), (XP + .1, 0, -.35), 28, focus=(XP, 0, 0), fstop=1.4); return
    if mac:
        u = t - 3.36; cold = A((4.35, 0), (5.7, 1.)); n_ = nodes(S["liq"])[2]; n_.inputs["Base Color"].default_value = tuple(np.append(np.array((.95, .985, .98)) * (1 - cold) + np.array((.84, .92, 1.)) * cold, 1)); b = S["bk"].node_tree; hs = [q for q in b.nodes if q.type == "HUE_SAT"][0]; hs.inputs["Color"].default_value = tuple(np.append(np.array(hexc("#f3cfa0")) * (1 - cold) + np.array(hexc("#7fa4cf")) * cold, 1)); T = np.linspace(3.36, t, 80); sp = np.interp(T, (3.36, 4.35, 5.5, 5.9, 7.12), (.62, .62, .06, .0, .0)); dist = float(np.trapezoid(sp, T)) if t > 3.37 else 0.
        for q, u0, x0, a, b_, p_, v, x1 in S["ion"]:
            s_ = (u0 + dist * v) % 1.; z0, z1 = -5.14 + a * .92, 3.06 + b_ * .92; y0 = -1.62
            if s_ < .16: e = s_ / .16; P = (x0, y0 + .02, z0) if e < .5 else (x0 + .35 * w(p_) * ss((e - .5) * 2), y0 - .28 * ss((e - .5) * 2), z0)
            elif s_ < .84: e = (s_ - .16) / .68; P = (lerp(x0 + .35 * w(p_), x1, ss(e)) + .30 * w(e * 9 + p_), y0 - .28 + .12 * w(e * 7), lerp(z0, z1, e))
            else: e = (s_ - .84) / .16; P = (x1, y0 - .28 * (1 - ss(e * 2)), z1)
            sh = .035 * cold; q.location = (XM + P[0] + float(rn.normal(0, sh)), P[1] + float(rn.normal(0, sh)), P[2] + float(rn.normal(0, sh)))
        for q, r in S["fr"]: s_ = float(ss((cold - .35 * r) / .6)); q.scale = (max(.001, s_ ** .5),) * 2 + (max(.001, s_),); q.hide_render = s_ < .02
        S["om"].node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1., .35, .05, 1); S["om"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .16 * (1 - cold); S["ml"][0].data.color = (lerp(1., .72, cold), lerp(.95, .85, cold), lerp(.88, 1., cold)); d = seg(t, 3.36, 7.12); cam.at((XM + 1.0 - 1.6 * d, -30. + 2.4 * d, 1.0), (XM, 0, -.10), 28, focus=(XM, -1.7, 0), fstop=1.4); return
    # --- outside in the snow
    x, y, z = (-.55, 2.0, 2.95); m.root.location = (x, y, z); dog.root.location = (2.55, -1.6, 0); lid = joy = False; shv = .03 * w(t * 38) * (k == 0 and t > 1.6)
    if k == 0:
        dead = A((2.42, 0), (2.5, 1.)); lv = A((0, .78), (.9, .72), (1.5, .55), (2.4, .06)); glow_(1 - dead, lv); c = Vector((1.05, -1.75, 7.35 + .05 * w(t * 3))); tap = .10 * abs(w((t - 2.7) * 16)) * (t > 2.7); ph.location = c + Vector((shv, 0, 0)); ph.rotation_euler = (.04, .06 + tap, -.10); m.pose(.04, 0, 0, A((0, .34), (3., .40)) + jit() + shv, .10 + jit(), .03 + jit(.006), .004 * w(t * 2)); m.face(A((0, 1.1), (1.4, .8), (2.4, .3), (2.8, -.7)), A((0, .4), (2.4, .3), (2.7, 1.1)), A((2.5, 0), (2.8, .8)), (A((0, .5), (3, .6)), A((0, -.3), (3., -.45))), blink(.8, 2.0, 3.0), A((0, .5), (2.8, .30))); h1 = c + Vector((.55, -.05, -1.75)); h0 = Vector((-2.7, .6, 5.2)); dog.pose(A((0, -.30), (3., -.40)) + jit(), -.06 + jit(), .05 * w(t * 2) + jit(), .7 * w(t * 12), blink(1.3), 1., .3)
        for q, r in S["ice"]: s_ = float(ss((t - .7 - 1.3 * r) / .4)); q.scale = (max(.001, s_),) * 3; q.hide_render = s_ < .02
    elif k == 2:
        ins = A((7.12, 0), (7.70, 1.), (8.50, 1.), (8.92, 0)); back = t > 8.3; c = Vector((1.0, -1.9, 6.6)).lerp(Vector((-.35, -.10, 6.0)), ins); c.y -= .8 * math.sin(math.pi * ins); ph.location = c; ph.rotation_euler = (.05, .10 * (1 - ins), -.10 * (1 - ins)); hide(ph, ins > .97); glow_(float(back), .72); wm = A((7.75, 0), (8.2, 1.), (8.5, 1.), (8.8, 0)); S["glow"].location = (-.40, -.65, 6.0); S["glow"].data.energy = 420 * wm * (.85 + .15 * w(t * 5)); m.pose(.10, .03 * w(t * 2), 0, A((7.12, .2), (7.8, 0.)) + jit(), .22 + jit(), jit(.006), .004 * w(t * 2)); m.face(A((7.12, .1), (8.3, 1.2)), A((7.12, .8), (8.3, .5)), .2, (A((8.5, 0), (8.8, .4)), A((8.5, -.5), (8.8, -.2))), 0., .48); lid = joy = t > 8.85; h1 = c + Vector((.35, -.45, -.9)) if ins < .97 else Vector((.35, -.75, 5.55)); h0 = Vector((-2.7, .6, 5.2)).lerp(Vector((-1.35, -.75, 6.15)), A((7.5, 0), (7.9, 1.), (8.5, 1.), (8.9, 0))); dog.pose(-.45 + jit(), -.20 + jit(), .16 + jit(), .5 * w(t * 11), blink(8.3), .6, .6)
        [setattr(q, "hide_render", True) for q, r in S["ice"]]
    else:
        # everybody into the picture; the cat drops onto the hat
        T0 = 9.36; lean = A((T0, 0), (T0 + .45, 1.)); dr = A((10.05, 0), (10.32, 1.)); u = 11. if still else t; fl = max([0.] + [math.exp(-(t - q) / .10) for q in (11.36,) if t >= q]); S["fla"].data.energy = 1 + 26000 * fl * (not still)
        if still: lean = dr = 1.
        m.root.location = (x + .15 * lean, y - .4, z); sq = .06 * math.exp(-max(0, t - 10.32) * 5) * w((t - 10.32) * 20) * (t > 10.32) if not still else 0; m.pose(.05, .06 * lean, 0, .06 + jit(), .02 + .16 * dr * (0 if t > 10.9 or still else 1) + sq + jit(), .08 * lean + jit(.006)); m.face(1.25, A((T0, .5), (10.3, .5), (10.45, 1.2), (11., .6)), 0, (0, A((10.3, 0), (10.45, .8), (10.9, .8), (11.05, 0))), 0., .56); joy = lid = (t > 11.1 or bool(still)); h1 = Vector((1.75, -.1, 3.7)); h0 = Vector((-1.9, -6.2, 6.6)) if not still else Vector((-2.7, .6, 5.2)); dog.root.location = (2.35 - .35 * lean, -1.4, .95 * lean); dog.pose(-.10 + jit(), -.05 + jit(), -.14 * lean + jit(), .8 * w(t * 13), 1. if joy else blink(10.0), 1., .5); bpy.context.view_layer.update(); hm = m.h.matrix_world; cat.root.scale = (.66,) * 3; top = hm @ Vector((0, .15, 2.30)); cat.root.location = top + Vector((0, 0, lerp(7.5, 0, dr ** 2 if dr < 1 else 1.))); cat.root.rotation_euler = (hm.to_euler().x, hm.to_euler().y, 0); cat.pose(0 + jit(.005), .06 + jit(.005), jit(.004), .42 if not still else .40, 0., .1, 0. if still else blink(10.7), .5 + .5 * w(t * 4), 1., 0.); hide(cat.root, dr < .02); hide(cat.wear, True)
    m.root.location.z = z; X, Y, _ = m.root.location
    for i, h_ in enumerate((h0, h1)): m.arm(i, h_, .8); m.mits[i].location = h_; m.mits[i].rotation_euler = (.35, (.25, -.25)[i], (.25, -.25)[i])
    for i, sx in enumerate((-1, 1)): m.legs[i].at((X + sx * .85, Y, z + .4), (X + sx * .95, Y - .1, 2.2), (X + sx * .98, Y - .1, 1.2), (X + sx * .98, Y, .35)); m.shoes[i].location = (X + sx * 1.0, Y - .42, .42); m.shoes[i].rotation_euler = (0, 0, sx * .12)
    for (e, sx, y_), ld, a in zip(m.eyes, m.lids, m.arc):
        sh = lid or e.scale.z < .62; hide(e, sh); hide(ld, True); hide(a.o, not sh); up_ = .13 if joy else -.03; r_ = m.r; f = lambda x_, z_: (x_, -math.sqrt(max(.01, 1 - (x_ / r_) ** 2 - (z_ / r_ / 1.04) ** 2)) * r_ * .93 - .035, z_); a.at(f(sx * .62 - .24, .27), f(sx * .62 - .09, .27 + up_), f(sx * .62 + .09, .27 + up_), f(sx * .62 + .24, .27))
    bpy.context.view_layer.update()
    for i in (0, 1): q = m.arms[i].s.points; a, b = Vector(q[-7].co[:3]), Vector(q[-2].co[:3]); m.cuff[i].location = a.lerp(b, .55); m.cuff[i].rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    if k == 0: d = seg(t, 0, 3.36); cam.at((.8, -27.6 + 1.2 * d, 8.0), (.35, 0, 7.2), 28, focus=(.4, -1.4, 7.6), fstop=1.2)
    elif k == 2: d = seg(t, 7.12, 9.36); cam.at((.6, -26.4 + 1.2 * d, 8.0), (.25, 0, 7.0), 28, focus=(0, -.4, 7.), fstop=1.2)
    else: d = 0 if still else seg(t, 9.36, 11.68); cam.at((.35, -32.6 + .8 * d, 9.0), (.35, 0, 8.05), 28, focus=(.4, -.4, 8.), fstop=1.4)
