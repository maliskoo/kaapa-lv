"""Stop-motion clay film: the favourite jumper, the dial turned to 90, a jumper for a doll, and somebody it fits perfectly. No words. Unit 10 cm."""
from clay import *
from yarn import knit, fair
from s_perfume import clear
FPS = 12.5; DUR = 13.2; SPP = 26; S = {}; MX = 3.75; MY = .7                    # the washing machine: middle and front
W_ = [(0., 0), (2.4, 1), (3.92, 2), (5.68, 3), (8.32, 4), (10.24, 5)]          # when each shot begins
def shot(t): return [k for a, k in W_ if t >= a - 1e-4][-1]
def hide(o, h): [setattr(q, "hide_render", h) for q in [o, *o.children_recursive]]
def jumper(mats, parent):
    """laid flat, hanging from its shoulders at z = 0, 4.4 wide, 4.7 long"""
    e = node(parent); w = lambda v: float(np.interp(v, (0, .06, .12, .80, .93, 1.), (2.02, 2.05, 2.16, 2.20, 2.05, 1.25))); d = lambda v: float(np.interp(v, (0, .1, .85, .96, 1.), (.40, .42, .40, .26, .10))); top = 25; b_ = knit(lambda v: (0, .10 * math.sin(v * 5), -4.7 * (1 - v)), w, d, lambda v: (1, 0, 0), lambda v: (0, 1, 0), 52, 30, lambda i, j: fair(i, j, top) if j > 3 else (1 if j == 3 else 0), mats, lambda j: j < 3, p=2.9)
    warp(b_, lambda c: c + np.stack([0 * c[:, 0], .10 * np.sin(c[:, 0] * 2.1 + .6) * np.clip(-c[:, 2] / 4.7, 0, 1), -.22 * np.clip(1 - np.abs(c[:, 0]) / 1.2, 0, 1) * np.clip(1 + c[:, 2] / 1.1, 0, 1)], 1)); obj("body", b_, None, 180).parent = e
    n_ = knit(lambda v: (0, 0, -.40 + .62 * v), lambda v: 1.02 - .05 * v, lambda v: .44, lambda v: (1, 0, 0), lambda v: (0, 1, 0), 26, 3, lambda i, j: 1 if j == 2 else 0, mats, lambda j: True, p=2.2); obj("neck", n_, None, 180).parent = e; ins = put(prism([(.93 * math.cos(a), .36 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .02, .06), S["dark"], e)
    arms = []
    for sx in (-1, 1):
        a = node(e, (sx * 1.86, 0, -.62)); P = [(0, 0, .15), (sx * .62, -.02, -.75), (sx * .92, -.04, -2.0), (sx * .98, -.06, -3.45)]; q = np.array(spline(P, 12)); T = np.gradient(q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); f = lambda A: (lambda v: np.array([np.interp(1 - v, np.linspace(0, 1, len(A)), A[:, k]) for k in range(3)])); N_ = np.stack([-T[:, 2], 0 * T[:, 0], T[:, 0]], 1)
        s_ = knit(f(q), lambda v: float(np.interp(v, (0, .13, .16, 1.), (.40, .42, .56, .70))), lambda v: float(np.interp(v, (0, .13, .16, 1.), (.32, .33, .38, .40))), f(N_), lambda v: (0, 1, 0), 18, 23, lambda i, j: fair(i, j, 18, 6) if j > 3 else (1 if j == 3 else 0), mats, lambda j: j < 3, p=2.3, close=(True, True)); obj("sleeve", s_, None, 180).parent = a; arms.append(a)
    return e, arms
class Dog:
    """a small wire-haired dog that sits and looks at us"""
    def __init__(s, x, y, body, ear, mats):
        r = s.root = node(None, (x, y, 0)); s.up = node(r, (0, .2, .5)); nose = mat("dnose", "#17110f", .12, 0, Coat_Weight=1.); bead = mat("dbead", "#0d0b0c", .06, 0, Coat_Weight=1.); s.pink = claymat("#d9737a", .35, .2, .2, "tongue"); dark = claymat("#3a2a22", .5, .2, 0, "dmouth")
        put(ball(1.12, 1.15, 1.0, 56, "hip", .05, 1.), body, r, (0, .55, .95)); put(ball(.98, .86, 1.62, 60, "chest", .05, 2.), body, s.up, (0, -.12, 1.45), (-.10, 0, 0)); s.legs = []
        for sx in (-1, 1):
            put(ball(.55, .84, .62, 40, "haunch", .05, sx), body, r, (sx * .98, .02, .66)); put(ball(.36, .58, .27, 36, "hpaw", .05, sx + 2), body, r, (sx * 1.10, -.82, .25)); L = Limb(.33, body, 4, [1.15, 1., .92, .95], r); s.legs.append(L); L.at((sx * .46, -.42, 2.0), (sx * .50, -.70, 1.3), (sx * .48, -.86, .75), (sx * .47, -.92, .25)); put(ball(.38, .50, .27, 36, "paw", .05, sx + 4), body, r, (sx * .47, -1.08, .25))
            for k in (-1, 0, 1): Limb(.028, dark, 3, None, r).at((sx * .47 + k * .13, -1.55, .20), (sx * .47 + k * .13, -1.50, .34), (sx * .47 + k * .12, -1.36, .44))
        s.neck = node(s.up, (0, -.30, 2.85)); h = s.head = node(s.neck, (0, 0, .85)); put(ball(1.18, 1.06, 1.04, 64, "dhead", .03, 3.), body, h); put(ball(.72, .66, .50, 48, "muzzle", .04, 4.), body, h, (0, -.86, -.30)); put(ball(.25, .17, .19, 36, "nose", .02), nose, h, (0, -1.50, -.06)); put(ball(.52, .5, .7, 36, "nk", .03), body, s.neck, (0, .12, .05)); s.eyes = []
        put(ball(.46, .30, .50, 40, "patch", .04), ear, h, (.50, -.80, .36), (-.3, 0, .35))
        for sx in (-1, 1): e = put(ball(.165, .14, .18, 32, "deye", 0.), bead, h, (sx * .46, -1.035 if sx > 0 else -.955, .26)); s.eyes.append(e)
        s.brow = [Limb(.075, body if sx < 0 else ear, 3, [.7, 1.1, .6], h) for sx in (-1, 1)]; s.ears = []
        for sx in (-1, 1): a = node(h, (sx * .86, .02, .66)); put(ball(.42, .17, .74, 40, "ear", .06, sx), ear, a, (sx * .20, 0, -.52), (0, sx * -.22, 0)); s.ears.append(a)
        rng = np.random.default_rng(3)
        for i in range(9): a = -1. + i * .25; Limb(.115, body, 3, [1.1, 1., .4], h).at((math.sin(a) * .40, .05, .86), (math.sin(a) * .52, -.14, 1.10 + .05 * (i % 2)), (math.sin(a) * .62 + rng.uniform(-.06, .06), -.38, 1.16 + .1 * math.cos(a)))
        for i in range(10): a = -1.15 + i * .255; Limb(.095, body, 3, [1.1, 1., .35], h).at((math.sin(a) * .58, -1.02 - .22 * math.cos(a), -.42), (math.sin(a) * .72, -1.08 - .28 * math.cos(a), -.68), (math.sin(a) * .74, -1.02 - .26 * math.cos(a), -.92 + .04 * (i % 2)))
        s.mouth = [Limb(.040, dark, 4, None, h) for _ in (0, 1)]; s.ton = put(ball(.17, .08, .26, 32, "ton", .03), s.pink, h, (0, -1.44, -.62), (.35, 0, 0)); s.tail = Limb(.21, body, 5, [1.2, 1.1, 1., .85, .5], r); s.arc = [Limb(.042, dark, 4, [.6, 1.1, 1.1, .6], h) for _ in (0, 1)]
        # its new jumper: round the chest, with two short sleeves
        s.wear = node(s.up); cx = lambda v: (0, -.17 - .10 * v, .42 + 2.08 * v); k_ = knit(cx, lambda v: float(np.interp(v, (0, .15, .5, .85, 1.), (1.08, 1.12, 1.14, .92, .66))), lambda v: float(np.interp(v, (0, .15, .5, .85, 1.), (1.0, 1.02, 1.0, .82, .60))), lambda v: (1, 0, 0), lambda v: (0, 1, 0), 40, 22, lambda i, j: fair(i, j, 18) if j > 2 else (1 if j == 2 else 0), mats, lambda j: j < 2 or j > 19, dep=.06, p=2.1); obj("dogknit", k_, None, 180).parent = s.wear
        for sx in (-1, 1):
            P = np.array(spline([(sx * .47, -.86, .42), (sx * .50, -.86, .80), (sx * .48, -.66, 1.35)], 10)); f = lambda v, P=P: np.array([np.interp(v, np.linspace(0, 1, len(P)), P[:, k]) for k in range(3)]); q = knit(f, lambda v: .43 + .05 * v, lambda v: .43 + .05 * v, lambda v: (1, 0, 0), lambda v: (0, .97, .2), 16, 8, lambda i, j: 1 if j == 1 else 0, mats, lambda j: j < 1, dep=.05, p=2.); obj("dsl", q, None, 180).parent = s.wear
    def pose(s, yaw=0., pitch=0., roll=0., tail=0., lid=0., happy=0., ear=0., sit=0.):
        s.neck.rotation_euler = (pitch, roll, yaw); s.up.rotation_euler = (-.02 * sit, 0, 0)
        for e, a, sx in zip(s.eyes, s.arc, (-1, 1)):
            sh = lid > .6; e.hide_render = sh; a.o.hide_render = not sh; e.scale = (1, 1, 1 - .5 * lid); y = -1.09 if sx > 0 else -1.02; a.at((sx * .46 - .20, y + .03, .20), (sx * .46 - .08, y - .02, .30), (sx * .46 + .08, y - .02, .30), (sx * .46 + .20, y + .03, .20))
        for b, sx in zip(s.brow, (-1, 1)): z = .60 + .10 * ear; b.at((sx * .26, -1.0, z + .06 * happy), (sx * .46, -1.0, z + .10), (sx * .70, -.86, z - .02))
        for a, sx in zip(s.ears, (-1, 1)): a.rotation_euler = (-.10 - .25 * ear, sx * -(.35 * ear), 0)
        for m, sx in zip(s.mouth, (-1, 1)): w = .10 + .10 * happy; m.at((0, -1.50, -.26), (sx * .05, -1.50, -.42), (sx * .26, -1.42, -.50 + w * .2), (sx * .46, -1.24, -.42 + w))
        s.ton.hide_render = happy < .5; g = tail; s.tail.at((.1, 1.45, .75), (.5 + .35 * g, 1.95, 1.15), (.95 + .75 * g, 2.0, 1.75), (1.12 + 1.15 * g, 1.9, 2.35), (1.0 + 1.35 * g, 1.75, 2.85))
def scene():
    rng = np.random.default_rng(6); bpy.context.scene.render.use_motion_blur = False; world("studio", .48, rot=1.4, tint=(1., .97, .92), bg=hexc("#e2a93c"))
    # room: ochre wall with pressed stripes, white panelling, sage and cream tiles
    wl = claymat("#e3a83a", .72, .35, .02, "wall"); wl2 = claymat("#d99b2d", .72, .35, .02, "wall2"); wh = claymat("#f4eadb", .5, .3, .04, "white"); put(box(44, .4, 20, 0), wl, None, (0, 6.6, 12)); [put(kneaded(box(.62, .22, 15, .09, 2), .02, .5, i), wl2, None, (-13.2 + i * 2.05, 6.42, 12.3)) for i in range(14)]
    put(box(44, .3, 5.2, 0), wh, None, (0, 6.45, 2.4)); [put(kneaded(box(1.94, .34, 4.7, .14, 3), .03, .8, i * 1.3), wh, None, (-13.2 + i * 2.05, 6.3, 2.5)) for i in range(14)]; put(kneaded(box(44, .7, .42, .15, 3), .02, .3, 2.), wh, None, (0, 6.2, 5.05))
    fl = [claymat(c, .42, .3, .02, "tile") for c in ("#7fa088", "#f0e2c8")]; put(box(44, 40, .3, 0), claymat("#cbbd9f", .8, .3, 0, "grout"), None, (0, -6, -.33)); tm = [kneaded(box(1.9, 1.9, .3, .09, 3), .03, 1.2, i * 1.9) for i in range(4)]
    for i, me in enumerate(tm): me.materials.append(fl[i % 2])
    for i in range(-7, 8):
        for j in range(-9, 6): q = obj("t", tm[(i + j) % 2 + 2 * ((i * 3 + j) % 2)], None, 180); q.location = (i * 2.0, j * 2.0 - 1.0, -.15 + .02 * math.sin(i * 5 + j * 3)); q.rotation_euler = (.012 * math.sin(i * 7 + j), .012 * math.cos(i + j * 5), .015 * math.sin(i * 3 + j * 2))
    S["dark"] = claymat("#5a1613", .8, .3, 0, "dark"); wood = claymat("#a8683a", .6, .3, 0, "wood")
    # shelf, soap box without words, a plant, a round clock is not needed
    put(kneaded(box(6.6, 1.7, .32, .10, 3), .03, .8, 1.), wood, None, (3.9, 5.5, 9.6)); bx = claymat("#2f7f8f", .5, .3, .02, "soap"); put(kneaded(box(1.5, .95, 2.2, .10, 3), .03, 1., 3.), bx, None, (2.3, 5.4, 10.9), (0, .02, .12)); put(ball(.46, .12, .46), wh, None, (2.36, 4.88, 11.0)); put(ball(.26, .10, .26), claymat("#f2c14e", .5, .3, 0, "sun"), None, (2.37, 4.80, 11.0))
    bo = claymat("#ef8b6c", .32, .25, .05, "bottle"); put(kneaded(lathe([(0, 0), (.62, 0), (.68, .1), (.66, 1.4), (.30, 1.8), (.30, 2.0), (0, 2.0)], 48), .03, 2.), bo, None, (4.0, 5.4, 9.78)); put(lathe([(0, 1.95), (.36, 1.95), (.36, 2.3), (0, 2.34)], 36), wh, None, (4.0, 5.4, 9.78))
    gl = claymat("#4c8a4a", .5, .4, .1, "leaf"); put(kneaded(lathe([(0, 0), (.62, 0), (.80, 1.0), (.86, 1.02), (.86, 1.2), (.7, 1.2), (.6, .9), (0, .9)], 48), .03, 2.), claymat("#b9533a", .6, .4, 0, "pot"), None, (5.9, 5.4, 9.78))
    for i in range(10): a = i * 2.4; r = 1.2 + .3 * math.sin(i * 3.); Limb(.20, gl, 4, [.6, 1.1, 1., .35]).at((5.9, 5.4, 10.7), (5.9 + math.cos(a) * r * .45, 5.4 + math.sin(a) * r * .3, 11.7), (5.9 + math.cos(a) * r * .95, 5.4 + math.sin(a) * r * .6, 11.8 + .2 * (i % 3)), (5.9 + math.cos(a) * r * 1.3, 5.4 + math.sin(a) * r * .8, 11.1 + .3 * (i % 3)))
    # washing machine with a real hole behind the glass
    M = S["M"] = node(None, (MX, MY, 0)); en = claymat("#f3f1ec", .22, .18, .06, "enamel"); b_ = put(kneaded(box(5.5, 5.0, 6.5, .34, 5), .012, .35, 2.), en, M, (0, 2.5, 3.4)); cy = obj("x", lathe([(0, -4), (1.62, -4), (1.62, 4), (0, 4)], 90)); cy.rotation_euler = (math.pi / 2, 0, 0); cy.location = (0, 0, 2.95); cy.parent = M; bpy.context.view_layer.update(); mods(b_, ("BOOLEAN", {"object": cy, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(cy); shade(b_, 40)
    ch = grime(mat("chrome", (.80, .81, .82), .16, 1.), 3., .06); ri = obj("ring", lathe([(1.50, .06), (1.52, -.34), (1.70, -.46), (1.98, -.40), (2.08, -.20), (2.06, .06)], 120), ch, 60); ri.rotation_euler = (math.pi / 2, 0, 0); ri.location = (0, 0, 2.95); ri.parent = M; ri.data.transform(Matrix.Scale(-1, 4, (0, 0, 1))); rb = obj("rub", lathe([(1.36, .10), (1.40, -.10), (1.52, -.14), (1.60, .30), (1.50, .5)], 100), mat("rubber", "#4d5358", .55), 60); rb.rotation_euler = (math.pi / 2, 0, 0); rb.location = (0, .1, 2.95); rb.parent = M
    g = clear("glass", (.97, .99, .99), .0, 1.03, (.97, .98, .98)); gb = obj("dome", lathe([(1.50, 0)] + [(1.50 * math.cos(a), -.55 * math.sin(a)) for a in np.linspace(.1, math.pi / 2 - .001, 20)], 90), g, 180); gb.rotation_euler = (math.pi / 2, 0, 0); gb.location = (0, -.10, 2.95); gb.parent = M; gb.data.transform(Matrix.Scale(-1, 4, (0, 0, 1))); hd = Limb(.17, ch, 4, None, M); hd.at((-1.92, -.42, 3.65), (-2.10, -.72, 3.25), (-2.10, -.72, 2.65), (-1.92, -.42, 2.25))
    dr = S["drum"] = node(M, (0, .5, 2.95)); st = grime(mat("steel", (.62, .64, .66), .30, 1.), 4., .06); d_ = obj("drum", lathe([(1.60, 0), (1.60, 3.4), (0, 3.4)], 100), st, 40); d_.rotation_euler = (-math.pi / 2, 0, 0); d_.parent = dr; dk = mat("hole", "#101214", .7)
    hm = lathe([(0, 0), (.055, 0), (.055, .02), (0, .02)], 12); hm.materials.append(dk)
    for r in range(1, 7):
        for k in range(r * 6): a = k / (r * 6) * 2 * math.pi; q = obj("h", hm, None); q.parent = dr; q.location = (r * .24 * math.cos(a), 3.37, r * .24 * math.sin(a)); q.rotation_euler = (math.pi / 2, 0, 0)
    for k in range(3): a = k * 2 * math.pi / 3; q = put(box(.34, 3.0, .42, .14, 3), st, dr, (1.45 * math.cos(a), 1.7, 1.45 * math.sin(a)), (0, -a + math.pi / 2, 0))
    red, cre, grn = claymat("#c9302a", .72, .35, .05, "red"), claymat("#f7ecd6", .74, .35, .06, "cream"), claymat("#2f7a5c", .74, .35, .04, "green"); mats = [red, cre, grn]
    # the jumper on its way round: a soft bundle of the same knitting
    B = S["bun"] = node(M); q_ = lambda f, w=(.62, .50): (lambda v: (w[0] + .12 * math.sin(v * 9 + f)) * math.sin(math.pi * (.06 + .88 * v)) ** .45)
    for i, (P, r) in enumerate((([(-.55, 0, -.25), (-.1, -.25, .22), (.45, .05, .05), (.62, .15, -.35)], .52), ([(-.62, .15, .15), (-.15, -.15, -.30), (.35, -.25, -.38), (.70, 0, .12)], .44), ([(-.2, .2, .55), (.2, -.2, .48), (.55, -.05, .30), (.40, .1, -.1)], .38))):
        A = np.array(spline(P, 10)); f = lambda v, A=A: np.array([np.interp(v, np.linspace(0, 1, len(A)), A[:, k]) for k in range(3)]); o = obj("bundle", knit(f, lambda v, r=r, i=i: r * (.35 + .65 * math.sin(math.pi * min(1, max(0, .10 + .80 * v))) ** .6), lambda v, r=r: r * .85 * (.35 + .65 * math.sin(math.pi * min(1, max(0, .10 + .80 * v))) ** .6), lambda v: (.12, .3, .95), lambda v: (0, .95, -.3), 18, 14, lambda a, b_: fair(a, b_, 12, 6), mats, lambda j: j < 2, dep=.055, p=2., close=(True, True)), None, 180); o.parent = B
    fo = mat("foam", "#ffffff", .30, 0, Subsurface_Weight=.4, Subsurface_Radius=(1, 1, 1), Subsurface_Scale=.15); S["foam"] = []
    fm = [ball(1., None, None, 24, "bub", .02, i) for i in range(3)]; [m_.materials.append(fo) for m_ in fm]
    for i in range(190): r = rng.uniform(.08, .26); q = obj("bub", fm[i % 3], None, 180); q.parent = M; q.scale = (r, r, r); S["foam"].append((q, rng.uniform(-1, 1), rng.uniform(.12, 1.3), rng.uniform(0, 1), rng.uniform(0, 6.28), r))
    # panel: soap drawer, three lamps, the dial with its numbers
    put(kneaded(box(1.7, .16, .72, .08, 3), .02, 1.), en, M, (-1.55, -.02, 6.02)); put(box(1.0, .10, .10, .04), ch, M, (-1.55, -.12, 5.86)); ink = mat("ink", "#23303a", .5); S["dial"] = node(M, (1.35, -.02, 5.92))
    ds = put(lathe([(0, -.03), (.36, -.03), (.40, .0), (.40, .24), (.36, .28), (0, .28)], 72), claymat("#2f7f8f", .35, .25, .02, "knob"), S["dial"], (0, 0, 0), (math.pi / 2, 0, 0)); put(box(.09, .06, .32, .02), wh, S["dial"], (0, -.29, .16)); put(kneaded(box(.20, .20, .74, .08, 3), .02), S.setdefault("knobm", claymat("#276b79", .35, .25, .02, "grip")), S["dial"], (0, -.33, 0)); put(box(.07, .05, .26, .015), wh, S["dial"], (0, -.445, .22))
    S["ang"] = {n: math.radians(a) for n, a in (("30", -108), ("40", -48), ("60", 22), ("90", 92))}
    for n, a in S["ang"].items(): o = obj("n" + n, text(n, .20 if n != "90" else .25, "kaapa-pdf-display.ttf", .04, .006), claymat("#c9302a", .4, .2, 0, "hot") if n == "90" else ink, 30); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (1.35 + math.sin(a) * .74, -.02, 5.92 + math.cos(a) * .66); o.parent = M
    for i, c in enumerate(("#f2c14e", "#9fc7a4", "#e6ded0")): put(ball(.09, .06, .09, 20), mat("lamp", c, .3, 0, Emission_Color=hexc(c), Emission_Strength=1.2 if i == 0 else 0.), M, (-.35 + i * .32, -.04, 6.02))
    # Mārtiņš: blue shirt, brown hair, short beard
    p = S["p"] = Person(-1.45, 2.95, SKIN["martins"], "#3f6f9e", scale=1., seed=1.7, hips=2.0, tall=5.6); p.root.location.y = 2.2; h = p.head(1.66, eye=.17, nose=(.30, .40, .32)); sk = p.sk; hr = claymat("#4b2d1e", .55, .5, .03, "hair"); R = p.r; p.arc = [Limb(.052, p.browm, 4, [.6, 1.1, 1.1, .6], h) for _ in (0, 1)]
    put(ball(1.70, 1.50, 1.30, 56, "cap", .06, 2.), hr, h, (0, .34, .72))
    for i in range(13): a = -1.25 + i * 2.5 / 12; k = math.sin(i * 2.7); Limb(.30, hr, 4, [.8, 1.1, 1., .45], h).at((math.sin(a) * .7 + .15, -.2, 1.72), (math.sin(a) * 1.18 + .10, -.95 * math.cos(a) - .10, 1.62 + .06 * k), (math.sin(a) * 1.48, -1.34 * math.cos(a) - .05, 1.28), (math.sin(a + .16) * 1.58, -1.44 * math.cos(a) - .02, .98 + .07 * k))
    for i in range(9): a = i / 9 * 2 * math.pi; Limb(.30, hr, 3, [.9, 1.1, .45], h).at((.2 * math.cos(a), .2 + .2 * math.sin(a), 1.88), (.75 * math.cos(a), .2 + .7 * math.sin(a), 1.86), (1.2 * math.cos(a + .3), .25 + 1.1 * math.sin(a + .3), 1.52))
    for i in range(15):
        a = -1.62 + i * 3.24 / 14; z = lerp(-1.42, -.35, abs(a / 1.62) ** 2.2); put(ball(.27, .22, .30, 24, "beard", .10, i), hr, h, (math.sin(a) * 1.50, -math.cos(a) * 1.30 - .06, z), (0, 0, a)); 
        if abs(a) < 1.2: put(ball(.25, .20, .26, 24, "beard", .10, i + 20), hr, h, (math.sin(a + .1) * 1.26, -math.cos(a) * 1.22 - .02, z - .26))
    for sx in (-1, 1): Limb(.15, hr, 4, [.9, 1.1, .9, .4], h).at((sx * .05, -1.70, -.46), (sx * .28, -1.70, -.50), (sx * .52, -1.60, -.60), (sx * .70, -1.48, -.76))
    lp = claymat("#e9e2d2", .75, .5, .05, "tee"); put(ball(.95, .72, .95, 40, "tee", .02), lp, p.up, (0, -1.02, p.tall - .78)); cl = claymat("#36618c", .62, .55, .06, "collar")
    for sx in (-1, 1): Limb(.24, cl, 4, [.8, 1.1, 1.1, .6], p.up).at((sx * .95, .3, p.tall + .16), (sx * .98, -.8, p.tall - .02), (sx * .72, -1.52, p.tall - .55), (sx * .40, -1.66, p.tall - 1.15)); Limb(.10, cl, 3, None, p.up).at((sx * .34, -1.66, p.tall - 1.2), (sx * .12, -1.74, p.tall - 2.), (sx * .06, -1.76, p.tall - 3.3))
    p.mits = [p.mitten(0, sk, .54), p.mitten(1, sk, .54)]; p.cuff = [put(kneaded(lathe([(.44, -.22), (.60, -.25), (.67, 0), (.61, .24), (.44, .22)], 40), .04, 2., i), cl) for i in (0, 1)]
    tr = claymat("#4a4238", .7, .5, .02, "trousers"); p.legs = [Limb(.74, tr, 4, [1.15, 1.05, .95, .9]) for _ in (0, 1)]; sl = claymat("#8a3b2e", .6, .4, .02, "slipper"); p.shoes = [put(ball(.66, 1.05, .46, 44, "slip", .04, i), sl) for i in (0, 1)]
    S["J"], S["Ja"] = jumper(mats, None); S["dog"] = Dog(1.75, -1.5, claymat("#efe4d2", .8, .6, .10, "dogfur"), claymat("#b5713c", .75, .6, .05, "dogear"), mats)
    area((-12, -15, 17), (0, 0, 6), 8, 3700, (1., .93, .82)); area((13, -13, 9), (0, 0, 4), 10, 1300, (.86, .94, 1.)); area((2, 4.6, 17), (0, 2, 6), 7, 1100, (1., .95, .86)); S["lamp"] = area((MX, MY + 1.2, 4.35), (MX, MY + 2.6, 2.6), 1.6, 330, (1, .98, .94)); S["cam"] = Cam(28)
def frame(t):
    t = math.floor(t * FPS + 1e-4) / FPS; k = shot(t); p, J, dog, M = S["p"], S["J"], S["dog"], S["M"]; A = lambda *q: keys(t, *q); rn = np.random.default_rng(int(round(t * FPS)) + 9); jit = lambda a=.009: float(rn.uniform(-a, a)); cam = S["cam"]; w = math.sin
    vis = lambda o, on: hide(o, not on); vis(dog.root, k >= 3 or k == 0 and False); vis(J, k in (0, 3, 4)); big = k == 0; blink = lambda *q: max([0.] + [1. - abs(t - x) / .10 for x in q if abs(t - x) < .10]); per = k in (0, 3, 4, 5); [vis(o, per) for o in (p.root, p.arms[0].o, p.arms[1].o, *p.mits, *p.cuff, *p.shoes, p.legs[0].o, p.legs[1].o)]
    vis(dog.wear, k == 5); lid = 0.; happyeyes = False
    # --- washing machine: turns only in its own shot
    spin = 0. if k != 2 else 2 * math.pi * (1.05 * (t - 3.92) + .16 * (t - 3.92) ** 2); S["drum"].rotation_euler = (0, spin, 0); M.location = (MX + (jit(.03) if k == 2 else 0), MY, jit(.018) if k == 2 else 0); a = spin * .92 + .5; lift = 0; vis(S["bun"], k == 2); ang = (a % (2 * math.pi))
    # carried up the wall, then it falls through the middle
    u = (spin * .92 / (2 * math.pi) + .1) % 1.; q = (lerp(-.4, 2.35, u / .62), .82) if u < .62 else (lerp(2.35, 5.88, (u - .62) / .38), .82 - .55 * math.sin(math.pi * (u - .62) / .38)); S["bun"].location = (q[1] * math.sin(q[0]), .95, 2.95 - q[1] * math.cos(q[0])); S["bun"].rotation_euler = (.4 * w(spin * .5), spin * 1.1, .3 * w(spin * .7))
    for o, x, y, z, ph, r in S["foam"]:
        o.hide_render = k != 2
        if k == 2: X = x * 1.42; zz = 2.95 - math.sqrt(max(0, 1.50 ** 2 - X * X)) + r * .6 + z ** 1.4 * (.75 + .25 * w(spin * .9 + X * 1.7)) * (.9 + .35 * (X * .5)); o.location = (X * .97, y, zz + .04 * w(spin * 1.3 + ph)); 
    th = {0: -108, 1: A((2.4, -108), (2.78, -108), (3.42, 92), (3.92, 92))}.get(k, 92); S["dial"].rotation_euler = (0, math.radians(th), 0)
    # --- people
    stand = (-1.45, 2.2, 2.95)
    if k in (0, 3):
        p.root.location = stand; T0 = 0. if k == 0 else 5.68; u = t - T0; big_ = k == 0; sc = 1. if big_ else .40
        if big_: zt = 7.72 + .10 * A((0, 1), (.35, 0)) + .05 * w(u * 5.) * (u > 1.3); c = Vector((-1.45, -.75, zt)); dx = 1.88; J.rotation_euler = (.03, .025 * w(u * 3.4), 0)
        else:
            pl = A((5.68, 0), (6.55, 0), (6.75, 1), (6.95, 0), (7.15, 1), (7.4, 0)); zt = 7.05; c = Vector((-1.45, -1.05, zt)); dx = .80 + .10 * pl; J.rotation_euler = (.03, .04 * w(u * 3.), 0)
        J.location = c; J.scale = (sc * (1 + (.10 * pl if not big_ else 0)), sc, sc); [setattr(q, "rotation_euler", (0, sx * (.06 * w(u * 4 + 1) + .04), 0)) for q, sx in zip(S["Ja"], (-1, 1))]
        for i, sx in enumerate((-1, 1)): h_ = c + Vector((sx * dx, -.28 if big_ else -.12, .02 if big_ else .10)); p.arm(i, h_, 1.0 if big_ else 1.25); p.mits[i].location = h_; p.mits[i].rotation_euler = (.3, sx * -.35, sx * .2)
        if big_: dn = A((0, 1.), (.55, 1.), (.85, 0.)); p.pose(.02 + .10 * dn, 0, 0, .03 * w(u * 2) + jit(), .22 * dn + .02 + jit(), .06 * w(u * 1.7) + jit(.006), .004 * w(u * 2)); p.face(A((0, .6), (.9, 1.2)), .25 + .35 * (1 - dn), 0, (0, -.7 * dn), blink(1.0), .50); lid = A((1.5, 0), (1.62, 1.), (2.05, 1.), (2.16, 0)); happyeyes = True
        else:
            lk = A((5.68, 1.), (6.35, 1.), (7.42, 1.), (7.62, 0.)); sad = A((5.68, .55), (5.95, 1.)); p.pose(.10 * lk, 0, 0, jit() + A((7.9, 0), (8.2, -.55)), .30 * lk + jit(), .05 * A((7.5, 0), (7.8, 1)) + jit(.006), .004 * w(u * 2)); p.face(-.55 * sad, A((5.68, .8), (6.4, .8), (6.7, -.4), (7.42, -.4), (7.62, .45)), A((5.68, .2), (7.42, .2), (7.65, 1.)), (A((7.9, 0), (8.15, -.5)), -.8 * lk), blink(6.05, 7.70), A((5.68, .20), (6.4, .24), (6.7, .5), (7.4, .5), (7.65, .36)))
        dog.root.location = (1.75, -1.5, 0); dog.pose(-.55, -.25, .0, .0, 0, 0, .3); vis(dog.root, False)
    elif k == 4:
        # the dog, the little jumper comes down in front of it
        p.root.location = (1.75, 3.4, 2.95); dn = A((8.32, 0), (8.95, 1.)); zt = lerp(5.6, 2.62, dn); c = Vector((1.75, -3.30, zt)); J.location = c; J.scale = (.40, .40, .40); J.rotation_euler = (-.06, .04 * w(t * 3.), 0); [setattr(q, "rotation_euler", (0, sx * .05, 0)) for q, sx in zip(S["Ja"], (-1, 1))]
        for i, sx in enumerate((-1, 1)):
            h_ = c + Vector((sx * .84, .12, .12)); a_ = Vector((1.75 + sx * 2.3, 1.2, 8.6)); p.arms[i].at(tuple(a_), (1.75 + sx * 2.75, -1.2, lerp(6.6, 5.0, dn)), tuple(h_ + Vector((sx * .25, .1, .35)))); p.mits[i].location = h_; p.mits[i].rotation_euler = (math.pi - .5, sx * .3, sx * .3)
        p.pose(.35, 0, 0, 0, .3); p.face(); lo = A((8.32, 0), (8.75, .3), (9.0, 1.), (9.45, 1.), (9.65, 0.)); til = A((9.62, 0), (9.82, 1.)); dog.root.location = (1.75, -1.5, 0); dog.pose(A((8.32, -.35), (8.7, 0.)) + jit(), -.10 * (1 - lo) * (t < 9.) + .34 * lo - .02 + jit(), .24 * til + jit(), .5 * w(t * 13) * (t > 9.62), blink(8.6, 9.5), .7 * (t > 9.62), A((8.32, .6), (9.0, 0), (9.6, 0), (9.8, 1.)))
    elif k == 5:
        p.root.location = (-1.95, .9, 1.10); u = t - 10.24; pat = w(u * 2 * math.pi * 1.5); dog.root.location = (1.55, -1.5, 0); dog.pose(-.16 + .05 * w(u * 3) + jit(), -.10 + .05 * max(0, pat) + jit(), -.12 + jit(), .9 * w(t * 15), 1. if 11.05 < t < 12.4 else 0., 1., .2 + .2 * w(u * 5))
        bpy.context.view_layer.update(); hd = dog.head.matrix_world @ Vector((-.35 + .16 * pat, -.05, 1.24)); p.pose(.06, .10, .10, .42 + .05 * w(u * 1.6) + jit(), .20 + jit(), .10 + jit(.006), .004 * w(u * 2)); p.face(A((10.24, .9), (10.8, 1.3)), .35, 0, (.6, -.35), 0., .56); lid = 1. if 11.6 < t < 12.7 else 0.; happyeyes = True
        p.arm(1, hd, .9); p.mits[1].location = hd; p.mits[1].rotation_euler = (math.pi / 2 + .35, 0, .25); g = Vector((-2.7, -1.35, 1.35)); p.arm(0, g, .7); p.mits[0].location = g; p.mits[0].rotation_euler = (1.2, 0, .3)
    # legs and slippers
    if k in (0, 3, 4):
        x, y, z = p.root.location
        for i, sx in enumerate((-1, 1)): p.legs[i].at((x + sx * .85, y, z + .4), (x + sx * .95, y - .1, 2.2), (x + sx * .98, y - .1, 1.2), (x + sx * .98, y, .35)); p.shoes[i].location = (x + sx * 1.0, y - .42, .42); p.shoes[i].rotation_euler = (0, 0, sx * .12)
    elif k == 5:
        x, y, z = p.root.location
        for i, sx in enumerate((-1, 1)): p.legs[i].at((x + sx * .8, y - .4, .95), (x + sx * 1.35, y - 1.7, 1.05), (x + sx * 1.0, y - 2.6, .85), (x + sx * -.15, y - 2.75 - .3 * i, .62)); p.shoes[i].location = (x - sx * .55, y - 2.95 - .35 * i, .50); p.shoes[i].rotation_euler = (0, 0, sx * 1.3)
    # shut eyes are drawn
    for (e, sx, y), ld, a in zip(p.eyes, p.lids, p.arc):
        sh = lid > .5 or e.scale.z < .62; vis(e, per and not sh); vis(ld, False); vis(a.o, per and sh); up = .13 if happyeyes else -.03; f = lambda x_, z_: (x_, -math.sqrt(max(.01, 1 - (x_ / p.r) ** 2 - (z_ / p.r / 1.04) ** 2)) * p.r * .93 - .035, z_); a.at(f(sx * .62 - .24, .27), f(sx * .62 - .09, .27 + up), f(sx * .62 + .09, .27 + up), f(sx * .62 + .24, .27))
    bpy.context.view_layer.update()
    for i in (0, 1): q = p.arms[i].s.points; a, b = Vector(q[-7].co[:3]), Vector(q[-2].co[:3]); p.cuff[i].location = a.lerp(b, .55); p.cuff[i].rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    # the hand on the dial
    if k == 1:
        x = A((2.4, 1.), (2.72, 0.), (3.48, 0.), (3.8, 1.)); m = p.mits[1]; hide(m, False); c = Vector((MX + 1.35, MY - .80, 5.80)) + Vector((1.5, -1.4, -2.2)) * x; m.location = c; m.rotation_euler = (math.pi / 2 - .15, math.radians(th) * .35, 0); L = p.arms[1]; hide(L.o, False); L.at((c.x + 2.4, c.y - 3.4, c.z - 4.4), (c.x + 1.0, c.y - 1.8, c.z - 1.9), tuple(c + Vector((.15, -.25, -.28)))); q = L.s.points; a, b = Vector(q[-7].co[:3]), Vector(q[-2].co[:3]); hide(p.cuff[1], False); p.cuff[1].location = a.lerp(b, .5); p.cuff[1].rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    # --- camera
    if k == 0: d = seg(t, 0, 2.4); cam.at((.1, -22.4 + .5 * d, 8.4), (-1.12, 0, 7.0), 30, focus=(-1.4, -.9, 8.), fstop=1.0)
    elif k == 1: cam.at((MX + 1.0, -8.0, 6.45), (MX + 1.46, MY, 5.84), 25, focus=(MX + 1.35, MY - .2, 5.95), fstop=.7)
    elif k == 2: d = seg(t, 3.92, 5.68); cam.at((MX - .5, -12.2 + .9 * d, 3.7), (MX - .04, MY, 3.02), 26, focus=(MX, MY + .3, 2.95), fstop=1.2)
    elif k == 3: d = seg(t, 5.68, 8.32); cam.at((.1, -22.4 + 1.8 * d, 8.4), (-1.12 - .2 * d, 0, 7.0 + .7 * d), 30, focus=(-1.4, -1., 7.8), fstop=1.0)
    elif k == 4: d = seg(t, 8.32, 10.24); cam.at((1.5, -16.2 + .5 * d, 3.5), (1.72, -1.5, 2.72), 26, focus=(1.75, -2.6, 3.4), fstop=.9)
    else: d = seg(t, 10.24, 13.2); cam.at((.5, -24.2 + 1.2 * d, 6.3), (-.15, 0, 4.75), 27, focus=(.6, -1.9, 3.6), fstop=1.1)
