"""Stop-motion clay film: where to put the router. A doll's house cut open; the router lies on the floor in a corner with the cat on top, its waves die in the ceiling, upstairs granny's tablet only turns a wheel. He lifts router and cat on a shelf in the middle of the house: now it plays. No words. Unit 10 cm, people at .72."""
from clay import *
from PIL import Image, ImageDraw
import s_trio as TR, s_wash as W
from s_quiet import Yarn
FPS = 12.5; DUR = 13.2; SPP = 28; S = {}; CUTS = (0., 3.36, 5.76, 9.04); TAU = 2 * math.pi; hide = W.hide; K = .72; HX, Z1, Z2, ZT = 8.2, 11.0, 11.8, 21.4; RA, RB = Vector((-5.55, .9, .42)), Vector((.35, 2.9, 6.95)); YF = -1.5
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def put_image(img, a): img.pixels.foreach_set(np.concatenate([a[::-1].astype("f4"), np.ones((*a.shape[:2], 1), "f4")], 2).ravel()); img.update()
def screen(t, ok):
    """a wheel that turns, or a dancing cat"""
    q = 2; w, h = 360 * q, 250 * q; im = Image.new("RGB", (w, h), (28, 38, 66)); d = ImageDraw.Draw(im)
    if not ok:
        for i in range(10): a = i / 10 * TAU; f = ((i - int(t * 9)) % 10) / 9; c = tuple(int(lerp(60, 245, f)) for _ in range(3)); r = (9 + 7 * f) * q; x, y = w / 2 + 52 * q * math.cos(a), h / 2 + 52 * q * math.sin(a); d.ellipse((x - r, y - r, x + r, y + r), fill=c)
    else:
        b = math.sin(t * TAU * 1.9); c = (w / 2 + 26 * q * math.sin(t * TAU * .95), h * .56 - 12 * q * abs(b)); d.rectangle((0, 0, w, h), fill=(247, 196, 60))
        for i in range(12): a = i / 12 * TAU + t * .7; d.polygon([(w / 2, h / 2)] + [(w / 2 + 900 * math.cos(a + e), h / 2 + 900 * math.sin(a + e)) for e in (0, TAU / 24)], fill=(252, 214, 104))
        R = 62 * q; L = .22 * b; rot = lambda x, y: (c[0] + (x * math.cos(L) - y * math.sin(L)) * R, c[1] + (x * math.sin(L) + y * math.cos(L)) * R)
        el = lambda x, y, r, f, ry=None: d.polygon([rot(x + r * math.cos(a), y + (ry or r) * math.sin(a)) for a in np.linspace(0, TAU, 40)], fill=f)
        for s in (-1, 1): d.polygon([rot(s * .95, -.45), rot(s * .88, -1.42), rot(s * .22, -.90)], fill=(222, 128, 46)); d.polygon([rot(s * .82, -.62), rot(s * .80, -1.16), rot(s * .42, -.88)], fill=(240, 160, 150))
        el(0, 0, 1.06, (232, 140, 54), .92); [el(s * .25, .36, .33, (250, 236, 214), .27) for s in (-1, 1)]; el(0, .20, .10, (222, 110, 110), .08); [d.polygon([rot(x - .07, -.90), rot(x + .07, -.90), rot(x, -.52)], fill=(176, 88, 28)) for x in (-.26, 0, .26)]
        for s in (-1, 1): d.line([rot(s * .62 + k * .20 / 6, -.10 - .15 * math.cos(k * math.pi / 12)) for k in range(-6, 7)], fill=(40, 24, 20), width=7 * q); [d.line([rot(s * .55, .34 + k * .07), rot(s * 1.30, .26 + k * .20)], fill=(255, 250, 240), width=3 * q) for k in (-1, 0, 1)]
        d.rounded_rectangle((24 * q, h - 24 * q, w - 24 * q, h - 17 * q), 3 * q, fill=(255, 255, 255)); d.rounded_rectangle((24 * q, h - 24 * q, 24 * q + (w - 48 * q) * min(1, .1 + .12 * (t - 9)), h - 17 * q), 3 * q, fill=(222, 50, 44))
    a = np.asarray(im.resize((360, 250), Image.LANCZOS), "f4") / 255; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def scene():
    W.scene(); p = S["man"] = W.S["p"]; keep = set()
    for q in (p.root, *[a.o for a in p.arms], *p.mits, *p.cuff, *[l.o for l in p.legs], *p.shoes): keep |= {q, *q.children_recursive}
    for q in list(D.objects):
        if q not in keep and q.type != "CAMERA": D.objects.remove(q)
    S["cam"] = W.S["cam"]; rng = np.random.default_rng(5); bpy.context.scene.render.use_motion_blur = False; world("studio", .30, rot=1.5, tint=(.80, .90, 1.), bg=hexc("#28506e"))
    # --- the house, cut open at the front
    br, cut = claymat("#c9573f", .72, .45, .03, "brick"), claymat("#f3e7d3", .6, .3, .03, "cutface"); wl = [claymat("#e9b44c", .74, .35, .03, "wlow"), claymat("#d98f8a", .74, .35, .03, "wup")]; wl2 = [claymat("#dda53c", .74, .35, .03, "wlow2"), claymat("#cf817c", .74, .35, .03, "wup2")]; wood = [claymat(c, .5, .35, .02, "wood") for c in ("#b9794a", "#c4854f", "#a9693f")]
    bx = lambda w, d, h, m, x, y, z, b=.10, a=.02, s=0., par=None, rot=(0, 0, 0): put(kneaded(box(w, d, h, b, 3), a, .7, s), m, par, (x, y, z), rot)
    for s in (-1, 1): bx(.75, 8.0, 21.6, br, s * (HX + .38), 3.0, 10.7, .12, .02, s); bx(.77, .12, 21.6, cut, s * (HX + .38), -1.0, 10.7, .04, .0)
    for k, (z0, z1) in enumerate(((0, Z1), (Z2, ZT + 5.0))): rl = lambda x: z1 if k == 0 else ZT - .35 + (HX + 1.5 - abs(x)) * .68; q = put(prism([(-HX, z0), (HX, z0), (HX, rl(HX)), (0, rl(0)), (-HX, rl(HX))], 0, .3, "wallp"), wl[k], None, (0, 7.05, 0), (math.pi / 2, 0, 0)); [bx(.42, .16, rl(abs(-HX + .8 + i * 1.65) + .21) - z0, wl2[k], -HX + .8 + i * 1.65, 6.72, (z0 + rl(abs(-HX + .8 + i * 1.65) + .21)) / 2, .07, .015, i) for i in range(10)]; bx(2 * HX, .3, .75, cut, 0, 6.6, z0 + .36, .08, .02)
    for k, z in enumerate((-.22, Z1 + .42)): [bx(1.60, 8., .40, wood[(i * 2 + k) % 3], -HX + .82 + i * 1.637, 2.9, z, .06, .02, i) for i in range(10)]
    bx(2 * HX + 1.5, .14, .84, cut, 0, -1.20, Z1 + .40, .05, .0); bx(2 * HX + 1.5, .14, .5, cut, 0, -1.20, -.30, .05, .0); bx(2 * HX, 7.9, .3, cut, 0, 2.9, Z1 + .06, .04, .0)
    rf = claymat("#8e3b34", .7, .45, .03, "tiles"); rf2 = claymat("#a2463c", .7, .45, .03, "tiles2"); al = math.atan2(6.6, 9.7)
    for s in (-1, 1):
        E = node(None, (s * (HX + 1.5), 2.9, ZT - 1.0)); E.rotation_euler = (0, s * al - (math.pi if s > 0 else 0) * 0, 0); E.scale = (-s, 1, 1)
        L = 11.9; bx(L, 8.6, .5, cut, L / 2, 0, 0, .1, .01, s, E)
        for i in range(9):
            for j in range(6): bx(1.55, 1.52, .22, (rf, rf2)[(i * 2 + j) % 2], .75 + i * 1.34, -3.6 + j * 1.46 + (i % 2) * .2, .46, .09, .03, i + j, E, (0, -.10, 0))
    bx(1.9, 1.9, 4.6, br, 4.6, 4.2, ZT + 5.2, .12, .03, 2.); bx(2.3, 2.3, .6, cut, 4.6, 4.2, ZT + 7.6, .12, .02, 1.)
    # snow on the ground, flakes, a few trees far behind
    sn = claymat("#eef3f7", .6, .5, .15, "snow"); u, v = np.meshgrid(np.linspace(-40, 40, 90), np.linspace(-34, 40, 90)); g = grid(90, 90, "snow"); setv(g, np.stack([u, v, -.60 + .30 * np.sin(u * .22) * np.cos(v * .19) - .5 * (np.abs(u) < 9.5) * (v > -1.6)], -1).reshape(-1, 3)); put(g, sn); S["fl"] = [(put(ball(rng.uniform(.07, .14), None, None, 10, "flake", .1, i), sn), rng.uniform(-19, 19), rng.uniform(-9, 14), rng.uniform(0, 34), rng.uniform(1.6, 2.5), rng.uniform(0, 6.28)) for i in range(170)]
    # --- downstairs: chair, lamp, pictures, plant, a shelf in the middle
    ru = claymat("#3f8f86", .88, .6, .03, "rug"); put(kneaded(lathe([(0, 0), (3.5, 0), (3.6, .08), (3.5, .15), (0, .13)], 90), .04, .8), ru, None, (3.4, 1.7, .0)); ac = claymat("#4a7fb5", .74, .55, .03, "sofa"); bx(5.2, 1.3, 3.5, ac, 4.4, 5.3, 2.5, .45, .05, 1.); bx(4.6, 2.9, 1.3, ac, 4.4, 4.1, 1.2, .4, .05, 2.); [bx(.95, 3.1, 2.3, ac, 4.4 + s * 2.6, 4.1, 1.5, .4, .05, 3. + s) for s in (-1, 1)]; cu = claymat("#f0e2c4", .8, .5, .05, "cush"); put(kneaded(ball(.95, .45, .85, 36, "cush", .05), .05, 1.), cu, None, (3.2, 4.0, 2.6), (-.2, .15, 0))
    bx(4.2, 1.6, .30, wood[2], RB.x, 5.9, RB.z - .18, .08, .02, 4.); bx(4.2, 3.2, .30, wood[2], RB.x, 4.4, RB.z - .18, .08, .02, 4.); [bx(.25, 1.7, 1.0, wood[0], RB.x + s * 1.5, 5.9, RB.z - .85, .06, .02) for s in (-1, 1)]
    gl = claymat("#4c8a4a", .5, .4, .1, "leaf"); put(kneaded(lathe([(0, 0), (.62, 0), (.80, 1.0), (.86, 1.02), (.86, 1.2), (.7, 1.2), (.6, .9), (0, .9)], 48), .03, 2.), claymat("#b9533a", .6, .4, 0, "pot"), None, (-7.0, 4.9, 0)); [Limb(.17, gl, 4, [.6, 1.1, 1., .35]).at((-7.0, 4.9, .9), (-7.0 + .5 * math.cos(a), 4.9 + .3 * math.sin(a), 2.4), (-7.0 + 1.05 * math.cos(a), 4.9 + .6 * math.sin(a), 3.0 + .3 * (i % 3)), (-7.0 + 1.5 * math.cos(a), 4.9 + .8 * math.sin(a), 2.3 + .4 * (i % 3))) for i, a in enumerate(np.arange(9) * 2.4)]
    fr = claymat("#f0e6d6", .45, .35, .03, "frame"); [(bx(w, .25, h, fr, x, 6.62, z, .1, .02, x), bx(w - .55, .27, h - .55, claymat(c, .6, .4, .03, "pic"), x, 6.57, z, .02, .0)) for x, z, w, h, c in ((5.4, 7.6, 2.9, 2.2, "#e07a5f"), (-3.6, 8.2, 1.9, 2.5, "#3d8f8a"), (6.2, 17.2, 1.8, 2.4, "#4a7fb5"))]
    # --- upstairs: window with the moon, a table with the tablet, granny's chair
    bx(3.6, .3, 4.4, fr, -5.2, 6.62, 17.2, .1, .02, 7.); sky = mat("night", hexc("#1c3350"), .5, 0, Emission_Color=hexc("#1c3350"), Emission_Strength=.5); bx(3.0, .32, 3.8, sky, -5.2, 6.56, 17.2, .02, .0); put(ball(.55, .1, .55, 30, "moon", .02), mat("moon", "#fff1c2", .5, 0, Emission_Color=hexc("#ffe9a8"), Emission_Strength=1.1), None, (-4.7, 6.38, 18.0)); bx(.16, .34, 3.9, fr, -5.2, 6.5, 17.2, .04, .0); bx(3.1, .34, .16, fr, -5.2, 6.5, 17.2, .04, .0)
    gc = claymat("#5f9e6e", .74, .55, .03, "gchair"); cx = S["gx"] = 3.5; bx(4.7, 1.3, 5.4, gc, cx, 4.0, Z2 + 3.2, .55, .05, 1., None, (-.10, 0, 0)); bx(3.7, 3.2, 1.2, gc, cx, 2.3, Z2 + 1.3, .4, .05, 2.); [bx(.95, 3.4, 2.4, gc, cx + s * 2.2, 2.2, Z2 + 1.7, .42, .05, 3. + s) for s in (-1, 1)]
    tb = S["tab"] = node(None, (-1.35, 1.1, Z2)); [Limb(.13, wood[1], 2, None, tb).at((x, y, 0), (x * .9, y * .9, 2.9)) for x, y in ((-1.2, -.6), (1.2, -.6), (-1.2, .6), (1.2, .6))]; put(kneaded(lathe([(0, 0), (1.9, 0), (1.98, .12), (1.9, .28), (0, .28)], 80), .02, 1.), wood[1], tb, (0, 0, 2.85)); T = node(tb, (0, .05, 4.55)); T.rotation_euler = (-.16, 0, .20); tw, th = 3.7, 2.6; put(prism(rrect(tw, th, .25, 8), -.10, .10, "tablet", .05, 3), mat("tabd", "#23262d", .35), T, (0, 0, 0), (math.pi / 2, 0, 0)); im = S["im"] = D.images.new("tab", 360, 250, float_buffer=True); im.colorspace_settings.name = "Linear Rec.709"; m = mat("tabs", (0, 0, 0), .2, 0, Coat_Weight=.4, Coat_Roughness=.05); n, l, b = nodes(m); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; x = N(n, "TexImage"); x.image = im; l.new(uv.outputs[0], x.inputs[0]); l.new(x.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.1; g = grid(2, 2, "scr"); setv(g, np.array([(-tw / 2 + .17, -.106, -th / 2 + .17), (tw / 2 - .17, -.106, -th / 2 + .17), (-tw / 2 + .17, -.106, th / 2 - .17), (tw / 2 - .17, -.106, th / 2 - .17)])); obj("scr", g, m).parent = T; bx(1.2, .9, .25, wood[0], 0, .35, -1.3, .06, .0, 0., T)
    # granny: grey bun, round glasses, lilac cardigan
    o = S["p"] = Person(cx, Z2 + 1.85, SKIN["omite"], "#7a68b3", scale=K, seed=3.7, hips=2.2, tall=4.7); o.root.location.y = 2.0; h = o.head(1.70, eye=.16, nose=(.38, .42, .36)); gr = claymat("#d4d2d6", .5, .5, .05, "grey"); R = o.r; put(ball(1.76, 1.52, 1.30, 56, "cap", .05, 2.), gr, h, (0, .34, .62)); put(ball(.72, .68, .66, 40, "bun", .07, 3.), gr, h, (0, .25, 2.10))
    for i in range(13): a = -1.35 + i * 2.7 / 12; Limb(.25, gr, 4, [.7, 1.1, 1., .6], h).at((math.sin(a) * .25, -.45, 1.80), (math.sin(a) * .95, -1.10 * math.cos(a) - .1, 1.48), (math.sin(a) * 1.50, -1.35 * math.cos(a) - .02, .98), (math.sin(a) * 1.74, -1.10 * math.cos(a) + .10, .40 - .25 * abs(a)))
    wire = mat("gwire", (.75, .60, .32), .22, 1.); [(setattr(tube([(s * .62 + .47 * math.cos(a), -1.64 - .02 * abs(math.cos(a)), .27 + .45 * math.sin(a)) for a in np.linspace(0, TAU, 40, endpoint=False)], .038, "rim", True, 5, wire), "parent", h), setattr(tube([(s * 1.07, -1.58, .33), (s * 1.60, -.9, .37), (s * 1.78, -.1, .30)], .034, "arm", m=wire), "parent", h)) for s in (-1, 1)]; tube([(-.16, -1.70, .33), (0, -1.76, .39), (.16, -1.70, .33)], .036, "bridge", m=wire).parent = h
    o.arc = [Limb(.052, o.browm, 4, [.6, 1.1, 1.1, .6], h) for _ in (0, 1)]; cl = claymat("#f3ead9", .75, .55, .05, "collar"); [Limb(.26, cl, 4, [.8, 1.1, 1.1, .6], o.up).at((s * .95, .2, o.tall + .12), (s * 1.0, -.85, o.tall - .05), (s * .66, -1.52, o.tall - .55), (s * .20, -1.72, o.tall - 1.2)) for s in (-1, 1)]; [put(ball(.13, .08, .13, 20, "btn", 0.), cl, o.up, (0, -1.72 - .03 * i, o.tall - 1.8 - .75 * i)) for i in range(3)]
    o.mits = [o.mitten(0, o.sk, .54), o.mitten(1, o.sk, .54)]; o.cuff = [put(kneaded(lathe([(.44, -.22), (.60, -.25), (.67, 0), (.61, .24), (.44, .22)], 40), .04, 2., i), cl) for i in (0, 1)]; sk = claymat("#54487e", .7, .5, .02, "skirt"); o.legs = [Limb(.80, sk, 4, [1.15, 1.1, 1.0, .9]) for _ in (0, 1)]; sl = claymat("#c9573f", .75, .5, .04, "gslip"); o.ft = [put(ball(.58, .95, .44, 44, "foot", .04, i), sl) for i in (0, 1)]
    for pr in (o, p):
        for L in (*pr.arms, *pr.legs): L.c.bevel_depth *= K
        for q in (*pr.mits, *pr.cuff, *(pr.ft if pr is o else pr.shoes)): q.scale = (K,) * 3
    p.root.scale = (K,) * 3; p.scale = K
    # the router and its cat
    Q = S["rt"] = node(); wh = claymat("#f5f1e8", .30, .22, .08, "rwhite"); put(kneaded(box(3.0, 1.9, .62, .22, 5), .006, 1.), wh, Q, (0, 0, .36)); dk = claymat("#2a2c31", .6, .3, 0, "rdark"); S["ant"] = [Limb(.11, dk, 3, [1.1, 1., .9], Q) for _ in (0, 1)]; [q.at((s * 1.28, .75, .55), (s * 1.36, .80, 1.5), (s * 1.50, .80, 2.5)) for q, s in zip(S["ant"], (-1, 1))]; decal("logo", lambda u, v: (-.66 + 1.32 * u, -.962 + 0 * u, .36 + (v - .5) * .335), (.86, .13, .07), .4, 0, 30, 10, Q); S["led"] = mat("led", (.02, .10, .03), .3, 0, Emission_Color=(.10, 1., .25), Emission_Strength=2.5); [put(ball(.055, .03, .055, 14, "ledb", 0.), S["led"], Q, (.92 + .17 * i, -.96, .36)) for i in range(3)]
    c = S["cat"] = TR.Cat(claymat("#e08a35", .75, .55, .06, "cfur"), claymat("#a9551c", .75, .5, .04, "cdark"), claymat("#f7ead8", .75, .5, .08, "ccream"), [claymat("#2f7f86", .72, .25, .05, "w1"), claymat("#f6ecdc", .72, .25, .05, "w2"), claymat("#f0bd3a", .72, .25, .05, "w3")]); c.root.scale = (.64,) * 3; hide(c.wear, True); c.root.parent = Q; c.root.location = (0, -.02, .66); W.S["dark"] = claymat("#7c1a18", .8, .2, 0, "inside"); S["dog"] = W.Dog(3.6, 1.1, claymat("#efe4d2", .8, .6, .10, "dogfur"), claymat("#b5713c", .75, .6, .05, "dogear"), [claymat("#c9573f", .72, .25, .05, "w4"), claymat("#f6ecdc", .72, .25, .05, "w5"), claymat("#f0bd3a", .72, .25, .05, "w6")]); S["dog"].root.scale = (.66,) * 3
    # waves: clay threads in three colours, strong to weak
    S["w"] = {}
    for k, (c_, e) in enumerate((("#2fae4e", .35), ("#f2a51e", .35), ("#e23b2e", .30))): m = claymat(c_, .6, .4, .05, "wave"); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*hexc(c_), 1); b.inputs["Emission Strength"].default_value = e; S["w"][k] = [Yarn(.13, m, 90) for _ in range(12)]
    area((-16, -26, 30), (0, 0, 12), 14, 5200, (.72, .84, 1.)); area((20, -24, 18), (0, 0, 10), 14, 3300, (.85, .90, 1.)); area((0, -14, 8), (0, 3, 5), 7, 900, (1., .90, .78)); area((0, -14, 19), (0, 3, 16), 7, 800, (1., .90, .80)); area((0, 2.4, Z1 - .5), (0, 2.6, 0), 9, 900, (1., .80, .55)); area((0, 2.4, ZT + 1.5), (0, 2.6, Z2), 8, 820, (1., .80, .58)); area((-4, 24, 30), (0, 5, 16), 12, 3600, (.6, .78, 1.)); S["cam"] = Cam(30) if S["cam"] is None else S["cam"]
def router(t):
    """from the corner, in front of him, up on the shelf: place, how far lifted, how far along"""
    u = io(cl((t - 6.30) / .75)); v = io(cl((t - 6.85) / 1.15)); z = lerp(lerp(RA.z, 3.1, u), RB.z + .55, io(cl((t - 7.05) / 1.05))) - .55 * io(cl((t - 8.22) / .22)); y = lerp(lerp(RA.y, -1.5, u), RB.y, io(cl((t - 7.72) / .55))); return Vector((lerp(RA.x, RB.x, v), y, z)), u, v
def waves(t, c, low, tr):
    """circles round the router, cut by walls and floors; tr = how much the ceiling takes away"""
    pool = {k: list(v) for k, v in S["w"].items()}; [setattr(y.o, "hide_render", True) for v in S["w"].values() for y in v]; th = np.linspace(-math.pi, math.pi, 481); up = lambda x: ZT - 2.3 + (HX + 1.5 - np.abs(x)) * .66
    for i in range(40):
        R = (t - i * .74 + 3.) * 6.2 + .6
        if not 1.2 < R < 27: continue
        x, z = c[0] + R * np.cos(th), c[2] + .6 + R * np.sin(th); ins = (np.abs(x) < HX - .15)
        for fl, M in ((0, ins & (z > .15) & (z < Z1 - .1)), (1, ins & (z > Z2 + .1) & (z < up(x)))):
            s = 1. - R / 27. - tr * fl
            if s < .10: continue
            k = 0 if s > .52 else 1 if s > .30 else 2; idx = np.flatnonzero(M)
            if len(idx) < 4: continue
            for run in np.split(idx, np.flatnonzero(np.diff(idx) > 1) + 1):
                if len(run) < 5 or not pool[k]: continue
                y = pool[k].pop(); a = np.interp(np.linspace(0, len(run) - 1, 90), np.arange(len(run)), th[run]); r_ = R + .05 * np.sin(a * 2.1 * R + i); y.c.bevel_depth = .15 * (.34 + .72 * s); y.o.hide_render = False; y.at(np.stack([c[0] + r_ * np.cos(a), np.full(90, YF), c[2] + .6 + r_ * np.sin(a)], 1))
def frame(t):
    t = math.floor(t * FPS + 1e-4) / FPS; A = lambda *q: keys(t, *q); w = math.sin; rn = np.random.default_rng(int(round(t * FPS)) + 9); jit = lambda a=.008: float(rn.uniform(-a, a)); k = max(i for i, c in enumerate(CUTS) if t >= c - 1e-4); o, p, cam, cat, dog, Q = S["p"], S["man"], S["cam"], S["cat"], S["dog"], S["rt"]; blink = lambda *q: max([0.] + [1. - abs(t - x) / .10 for x in q if abs(t - x) < .10]); ok = t > 9.5
    loc, u, v = router(t); Q.location = loc + Vector((0, 0, 0 if t < 6.3 or t > 8.45 else jit(.02))); Q.rotation_euler = (0, .10 * math.sin(math.pi * u) * (t < 8.4), .12 * (1 - v)); waves(t, loc, k < 3, .36 if t < 8.4 else .12); put_image(S["im"], screen(t, ok)); hide(cat.wear, True); hide(dog.wear, False); p.root.hide_render = False
    for f_, x, y, z, sp, ph in S["fl"]: f_.hide_render = bool(y < -2.2 and k in (1, 2)); f_.location = (x + .5 * w(t * .9 + ph), y if y < -2.2 else 8.5 + y * .5 if abs(x) < 10 else y, (z - t * sp) % 34)
    # granny
    joy = ok and t > 9.9; lk = -(A((0, .72), (1.5, .72), (1.9, .10), (2.6, .10), (3.0, .7)) if k == 0 else A((3.36, .72), (4.4, .72), (4.7, .05), (5.3, .05), (5.6, .6)) if k == 1 else A((9.04, .72), (11.4, .72), (11.8, .15), (12.5, .15), (12.9, .7))); beat = w(t * TAU * 1.9) * joy
    o.pose(.06 * (not joy), .05 * beat, 0, lk + jit(), A((3.9, .05), (4.5, .05), (4.9, .22), (5.5, .10)) if k == 1 else .04 - .05 * joy + jit(), (.06 * w(t * 5) if k == 1 and 4.6 < t < 5.4 else .08 * beat) + jit(.006)); o.face(1.25 if joy else A((9.04, -.6), (9.6, -.2), (9.9, 1.)) if k == 3 else -.65, .8 if joy or t > 9.5 else A((3.36, -.2), (4.5, -.2), (4.9, .6)) if k == 1 else -.1, .8 if k == 1 else .2, (lk, -.25), blink(1.2, 2.4, 3.9, 11.7), .52 if joy else .34); gx, gy, gz = S["gx"], 2.0, Z2 + 1.85; bpy.context.view_layer.update()
    tap = k == 1 and 3.5 < t < 4.5; h0 = Vector((gx - 1.75, .2, gz + 1.5 + .16 * max(0, beat))); hx = Vector((.15, .55, Z2 + 4.3 + .25 * abs(w(t * 11)))); tp = A((3.36, 0), (3.6, 1.), (4.35, 1.), (4.65, 0)) if k == 1 else 0.; h0 = h0.lerp(hx, tp); h1 = Vector((gx + 1.75, .2, gz + 1.5 + .16 * max(0, -beat)))
    for i, q in enumerate((h0, h1)): o.arm(i, q, .6); o.mits[i].location = q; o.mits[i].rotation_euler = (.9, (.3, -.3)[i], 0)
    for i, sx in enumerate((-1, 1)): ft = .22 * max(0, sx * beat); o.legs[i].at((gx + sx * .62, 1.6, gz + .35), (gx + sx * .72, .1, gz + .30), (gx + sx * .74, -.45, gz - .65), (gx + sx * .74, -.40, Z2 + .75)); o.ft[i].location = (gx + sx * .76, -.72, Z2 + .38 + ft); o.ft[i].rotation_euler = (-.5 * ft, 0, sx * .1)
    # the man: bends to the corner, lifts, puts it up
    low = (1 - u) if k == 2 else 0.; pres = k >= 2; [hide(q, not pres) for q in (p.root, p.arms[0].o, p.arms[1].o, *p.mits, *p.cuff, *p.shoes, p.legs[0].o, p.legs[1].o)]; mx = -3.05 if k == 2 else lerp(-3.05, -4.6, io(cl((t - 9.04) / .9))); my = 1.5; rel = A((8.35, 0), (8.75, 1.)) if k == 2 else 1.; dn = .55 * low; p.root.location = (mx, my, 2.95 * K - .45 * low); look = (Q.location.x - mx) / 3.; 
    p.pose(.55 * low + .04, -.30 * low + .10 * v * (1 - rel), 0, (.55 * look * (1 - rel) + .25 * rel * (k == 2) + (.35 if k == 3 else 0)) + jit(), .10 * low - .22 * u * (1 - rel) - .18 * (k == 3) + jit(), jit(.006)); p.face(A((5.76, .1), (6.3, -.1), (7.0, .3), (8.6, 1.1)), A((5.76, .3), (8.4, .5), (8.8, .9)), .1, (.6 * look * (1 - rel) + .2, .4 * v - .4 * low), blink(6.1, 8.9, 11.2), .46); bpy.context.view_layer.update()
    for i, sx in enumerate((-1, 1)):
        g = Q.location + Vector((sx * 1.62, -.25, .36)); rest = Vector((mx + sx * 1.75, .1, 3.4)) if not (k == 3 and i == 1) else Vector((mx + 1.9, -.1, 4.3 + .2 * w(t * 6) * (t < 10.4))); q = g.lerp(rest, rel); p.arm(i, q, .7); p.mits[i].location = q; p.mits[i].rotation_euler = (.3, sx * -.9 * (1 - rel), 0); p.legs[i].at((mx + sx * .62, my, 2.35 - .4 * low), (mx + sx * (.70 + .25 * low), my - .1 - .5 * low, 1.6), (mx + sx * (.72 + .12 * low), my - .1, .95), (mx + sx * .72, my, .30)); p.shoes[i].location = (mx + sx * .74, my - .30, .32); p.shoes[i].rotation_euler = (0, 0, sx * .12)
    # cat and dog
    lift = k == 2 and 6.3 < t < 8.4; cat.pose((A((0, .35), (2.0, .35), (2.4, -.1)) if k < 2 else A((5.76, .5), (6.3, .5), (6.6, 0), (8.6, 0)) if k == 2 else A((9.04, 0), (10.6, 0), (11., .3), (12.4, .3))) + jit(.005), (.05 if k < 3 else .18) + jit(.005), jit(.004), .15 if lift else .5, 0., .9 * lift, (1. if k == 0 and t < 1.7 else 0.) or blink(3.0, 6.0, 9.6, 12.), .5 + .5 * w(t * 2.4) if k != 2 else .1, 1., A((12.0, 0), (12.1, .8), (12.4, .8), (12.5, 0))); bk = max([0.] + [math.exp(-((t - q) / .07) ** 2) for q in (7.3, 7.55, 10.3, 10.55)]); dog.pose(A((0, -.3), (1.6, -.6), (3.3, -.3)) if k < 2 else A((5.76, -.75), (7.2, -.75), (8.3, -.35)) if k == 2 else A((9.04, -.4), (10.8, -.4), (11.2, .1)) + jit(), (-.05 if k < 2 else -.22) - .3 * bk + jit(), .12 * w(t * 2), .8 * w(t * 13) * (k >= 2), blink(1.4, 2.9, 6.7, 11.), .8 if k == 3 or bk > .3 else .2, .2 + .7 * bk)
    for pr, jy, vis in ((o, joy, True), (p, k == 3 and 10.0 < t < 11.6, pres)):
        for (e, sx, y_), ld, a in zip(pr.eyes, pr.lids, pr.arc):
            sh = jy or e.scale.z < .62 or (pr is o and k == 1 and 4.62 < t < 5.3); hide(e, not vis or sh); hide(ld, True); hide(a.o, not (vis and sh)); up = .13 if jy else -.05; r_ = pr.r; f = lambda x_, z_: (x_, -math.sqrt(max(.01, 1 - (x_ / r_) ** 2 - (z_ / r_ / 1.04) ** 2)) * r_ * .93 - .035, z_); a.at(f(sx * .62 - .24, .27), f(sx * .62 - .09, .27 + up), f(sx * .62 + .09, .27 + up), f(sx * .62 + .24, .27))
    bpy.context.view_layer.update()
    for pr in (o, p):
        for i in (0, 1): q = pr.arms[i].s.points; a, b = Vector(q[-7].co[:3]), Vector(q[-2].co[:3]); pr.cuff[i].location = a.lerp(b, .55); pr.cuff[i].rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    if k == 0: d = seg(t, 0, 3.36); cam.at((-5 + 2 * d, -62 + 5 * d, 15.5), (0, 0, 13.2 - .6 * d), 32.5)
    elif k == 1: d = seg(t, 3.36, 5.76); cam.at((-1.5, -28 + 1.5 * d, 17.6), (1.0, 1, 16.0), 28, focus=(1.5, .5, 16.), fstop=1.6)
    elif k == 2: d = io(seg(t, 6.2, 8.5)); cam.at((lerp(-4.5, -2.5, d), lerp(-31, -33, d), 8.), (lerp(-3.2, -1.6, d), 1, lerp(4.6, 6.0, d)), 27, focus=(-3, .5, 5), fstop=1.8)
    else: d = seg(t, 9.04, 13.2); cam.at((4 - 3 * d, -58 + 3 * d, 15.5), (0, 0, 12.6 + .5 * d), 32.5)
