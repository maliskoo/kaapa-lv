"""Stop-motion clay film: a parcel as big as a cupboard, a dive into the packing paper, one lipstick at the bottom, and the cat who gets the best part: the box. No words. Unit 10 cm."""
from clay import *
FPS = 12.5; DUR = 13.2; SPP = 48; S = {}; BW, BD, BH = 5.9, 4.9, 6.3; T_ = .16
W_ = [(0., 0), (2.40, 1), (4.96, 2), (7.60, 3), (9.28, 4)]
def shot(t): return [k for a, k in W_ if t >= a - 1e-4][-1]
def hide(o, h): [setattr(q, "hide_render", h) for q in [o, *o.children_recursive]]
def board(name="board", col="#c8955f"):
    """corrugated cardboard: paper fibres and the faint lines of the wave inside"""
    m = mat(name, col, .82, 0, Specular_IOR_Level=.3); n, l, b = nodes(m); c = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 9; a.inputs["Detail"].default_value = 9; mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1, 1, .16); l.new(c.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], a.inputs["Vector"]); wv = N(n, "TexWave", wave_type="BANDS", bands_direction="X"); wv.inputs["Scale"].default_value = 2.6; wv.inputs["Distortion"].default_value = .3; l.new(c.outputs["Object"], wv.inputs[0])
    hs = N(n, "HueSaturation"); hs.inputs["Color"].default_value = (*hexc(col), 1); k = N(n, "MapRange"); k.inputs[1].default_value = .3; k.inputs[2].default_value = .7; k.inputs[3].default_value = .86; k.inputs[4].default_value = 1.10; l.new(a.outputs[0], k.inputs[0]); l.new(k.outputs[0], hs.inputs["Value"]); l.new(hs.outputs[0], b.inputs["Base Color"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .22; B.inputs["Distance"].default_value = .03; l.new(wv.outputs[1], B.inputs["Height"]); B2 = N(n, "Bump"); B2.inputs["Strength"].default_value = .3; B2.inputs["Distance"].default_value = .02; l.new(a.outputs[0], B2.inputs["Height"]); l.new(B.outputs[0], B2.inputs["Normal"]); l.new(B2.outputs[0], b.inputs["Normal"]); return m
def sheet(w, h, m, edge, parent, loc=(0, 0, 0), rot=(0, 0, 0), wave=True):
    """a board w x h standing in x-z, its open edge shows the wave between two papers"""
    e = node(parent, loc); e.rotation_euler = rot; o = obj("sheet", box(w, T_, h, .03, 2), m, 30); o.location = (0, 0, h / 2); o.parent = e
    if wave: tube([(x, .045 * math.sin(x * 26), h + .012) for x in np.linspace(-w / 2 + .05, w / 2 - .05, int(w * 40))], .016, "wave", m=edge, res=2).parent = e
    return e
class Cat:
    """ginger cat, only what looks over the edge of a box: head, two paws, tail"""
    def __init__(s, fur, dark, cream):
        s.root = node(); h = s.head = node(s.root, (0, 0, 0)); put(ball(1.16, 1.0, .98, 64, "chead", .03, 2.), fur, h); bead = mat("cbead", "#0c0a0a", .06, 0, Coat_Weight=1.); pink = claymat("#e58e8c", .35, .2, .2, "cnose"); ink = claymat("#3c241a", .5, .2, 0, "cink"); ir = mat("iris", "#8fae3a", .12, 0, Coat_Weight=1.)
        for sx in (-1, 1):
            put(ball(.46, .40, .34, 40, "cheek", .04, sx), cream, h, (sx * .30, -.84, -.34)); put(ball(.40, .3, .3, 36, "jowl", .03), fur, h, (sx * .80, -.42, -.30))
            e = put(kneaded(lathe([(0, 1.05), (.10, 1.0), (.30, .55), (.46, 0), (.40, -.2), (0, -.25)], 40), .04, 2., sx), fur, h, (sx * .66, .05, .74), (.10, sx * .30, 0)); e.scale = (1, .55, 1); i = put(lathe([(0, .74), (.18, .40), (.28, .05), (0, 0)], 32), pink, h, (sx * .66, -.16, .80), (.20, sx * .30, 0)); i.scale = (1, .45, 1)
        put(ball(.30, .24, .22, 32, "chin", .03), cream, h, (0, -.86, -.58)); put(ball(.13, .10, .10, 28, "cn", .02), pink, h, (0, -1.24, -.16)); s.eyes = []; s.arc = [Limb(.048, ink, 4, [.6, 1.1, 1.1, .6], h) for _ in (0, 1)]
        for sx in (-1, 1): g = node(h, (sx * .44, -.86, .14)); put(ball(.23, .13, .22, 36, "iris", 0.), ir, g); put(ball(.10, .06, .19, 28, "pupil", 0.), bead, g, (0, -.10, 0)); s.eyes.append(g)
        for sx in (-1, 1): Limb(.032, ink, 4, None, h).at((0, -1.24, -.24), (sx * .06, -1.24, -.36), (sx * .22, -1.18, -.42), (sx * .38, -1.08, -.34))
        wh = mat("whisk", "#fffaf2", .4)
        for sx in (-1, 1):
            for k in (-1, 0, 1): tube(spline([(sx * .52, -1.08, -.30 + k * .08), (sx * 1.1, -1.12, -.24 + k * .17), (sx * 1.62, -1.0, -.34 + k * .26)], 8), .013, "wh", m=wh, taper=[1.2 - i / 17 for i in range(17)]).parent = h
        for x in (-.30, 0, .30): Limb(.075, dark, 4, [.5, 1.1, 1., .5], h).at((x * .8, -.90 + abs(x) * .1, .52), (x, -.74, .74), (x * 1.15, -.48, .92), (x * 1.3, -.15, 1.0))
        for sx in (-1, 1): [Limb(.07, dark, 3, [.5, 1.1, .5], h).at((sx * .92, -.62, -.02 + k * .26), (sx * 1.08, -.38, .02 + k * .28), (sx * 1.12, -.05, .06 + k * .28)) for k in (0, 1)]
        s.paws = []
        for sx in (-1, 1):
            g = node(s.root); put(ball(.40, .50, .30, 40, "cpaw", .05, sx + 3), cream, g, (0, -.10, 0)); Limb(.32, fur, 3, [.95, 1.05, 1.1], g).at((0, .08, .02), (0, .55, -.05), (0, .95, -.55)); [Limb(.024, ink, 3, None, g).at((k * .13, -.56, -.05), (k * .13, -.54, .08), (k * .12, -.42, .18)) for k in (-1, 0, 1)]; s.paws.append(g)
        s.tail = Limb(.24, fur, 5, [1.05, 1.05, 1., 1., .7]); s.rings = [Limb(.255, dark, 3) for _ in range(4)]
    def tailat(s, *P):
        s.tail.at(*P); q = [Vector(a.co[:3]) for a in s.tail.s.points]
        for k, r in enumerate(s.rings): i = 18 + k * 5; r.at(tuple(q[i]), tuple(q[i + 1]), tuple(q[i + 2]))
def bob(z, hr):
    R = z.r
    for i in range(15):
        a = -1.95 + i * 3.9 / 14; x0, y0 = math.sin(a) * R, math.cos(a) * R; Limb(.34, hr, 4, [.8, 1.05, 1.05, .6], z.h).at((x0 * .74, y0 * .74, 1.15), (x0 * 1.02, y0 * 1.02, .35), (x0 * 1.09, y0 * 1.08, -.55), (x0 * .98, y0 * .97, -1.20 + .1 * math.sin(i * 2.)))
    for i in range(9): a = -1.12 + i * .28; Limb(.26, hr, 4, [.8, 1.1, 1.1, .6], z.h).at((math.sin(a) * .35, -.10, 1.76), (math.sin(a) * .95, -math.cos(a) * .95, 1.55), (math.sin(a) * 1.42, -math.cos(a) * 1.42, 1.18), (math.sin(a + .1) * 1.60, -math.cos(a + .1) * 1.50, .84 - .04 * (i % 2)))
    for i in range(13): a = i / 13 * 2 * math.pi; Limb(.34, hr, 3, [.9, 1.1, .8], z.h).at((.15 * math.cos(a), .15 + .15 * math.sin(a), 1.84), (.85 * math.cos(a), .15 + .85 * math.sin(a), 1.62), (1.35 * math.cos(a), .15 + 1.32 * math.sin(a), 1.02))
def scene():
    rng = np.random.default_rng(14); bpy.context.scene.render.use_motion_blur = False; world("studio", .46, rot=1.9, tint=(1., .95, .96), bg=hexc("#7565a6"))
    wl, wl2, crm = claymat("#7d6bb3", .72, .35, .02, "wall"), claymat("#8a79bf", .72, .35, .02, "wall2"), claymat("#efe6da", .5, .3, .04, "cream"); put(box(46, .4, 24, 0), wl, None, (0, 7.6, 12))
    # wallpaper: pressed leaves in rows
    lf = kneaded(ball(.20, .07, .46, 24, "leaf", .04), .03, 2.); lf.materials.append(wl2)
    for i in range(-9, 10):
        for j in range(9):
            for s in (-1, 1): q = obj("lf", lf, None, 180); x, z = i * 1.7 + (j % 2) * .85, 2.4 + j * 1.75; q.location = (x + s * .26, 7.38, z); q.rotation_euler = (0, s * .6, 0)
    pl = [claymat(c, .5, .35, .02, "plank") for c in ("#7a4a30", "#87543a", "#6e4029")]; pm = [kneaded(box(1.5, 13.8, .3, .07, 2), .03, .7, i * 2.1) for i in range(3)]; [me.materials.append(pl[i]) for i, me in enumerate(pm)]
    for i in range(-11, 12):
        for j in range(3): q = obj("pl", pm[(i * 5 + j * 2) % 3], None, 180); q.location = (i * 1.56, 0.6 - j * 14.0 + (i % 3) * 3.1, -.15 + .012 * math.sin(i * 3 + j))
    put(box(46, .34, 1.0, .12, 3), crm, None, (0, 7.3, .5)); ru = claymat("#3f9c86", .85, .6, .03, "rug"); put(kneaded(lathe([(0, 0), (5.4, 0), (5.6, .08), (5.5, .16), (0, .15)], 110), .04, .8), ru, None, (0, -1.0, .02)); r2 = claymat("#f0c86a", .85, .6, .03, "rug2"); [tube([(r * math.cos(a), -1. + r * math.sin(a), .19) for a in np.linspace(0, 2 * math.pi, 120, endpoint=False)], .10, "rr", True, 5, r2) for r in (4.9, 3.6)]
    # front door with a round window, coat hooks, a yellow raincoat, a picture without a motif
    dm = claymat("#d9653b", .5, .3, .03, "door"); put(kneaded(box(6.4, .3, 15.4, .16, 3), .03, .5, 1.), crm, None, (4.6, 7.2, 7.7)); put(kneaded(box(5.3, .4, 14.6, .16, 3), .03, .5, 2.), dm, None, (4.6, 7.0, 7.3)); ringm = claymat("#f3dcae", .4, .3, .03, "ring"); tube([(4.6 + 1.25 * math.cos(a), 6.74, 11.2 + 1.25 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 60, endpoint=False)], .19, "wr", True, 8, ringm); wm = mat("wglass", "#bfe3ee", .2, 0, Emission_Color=hexc("#cfeaf5"), Emission_Strength=1.1); q = obj("wg", lathe([(0, 0), (1.2, 0)], 60), wm); q.rotation_euler = (math.pi / 2, 0, 0); q.location = (4.6, 6.78, 11.2)
    for z in (3.6, 6.7): put(kneaded(box(3.6, .22, 2.4, .14, 3), .03, .8, z), dm, None, (4.6, 6.72, z))
    gd = grime(mat("brass", (.90, .68, .36), .22, 1.), 4., .06); put(ball(.32, .32, .32, 36, "knob", .02), gd, None, (2.55, 6.45, 7.4)); wood = claymat("#5a3a2a", .6, .3, 0, "wood"); put(kneaded(box(5.4, .34, .72, .10, 3), .03, .9), wood, None, (-3.4, 7.2, 12.4)); [Limb(.10, gd, 3).at((x, 7.0, 12.4), (x, 6.5, 12.2), (x, 6.45, 12.65)) for x in (-5.4, -4.0, -2.6, -1.3)]
    yc = claymat("#f0b52e", .42, .4, .04, "coat"); put(kneaded(lathe([(0, 0), (.6, -.1), (1.0, -.8), (1.25, -3.4), (1.45, -5.4), (1.30, -5.5), (0, -5.3)], 48), .10, 1.0, 3.), yc, None, (-4.0, 6.5, 12.3)).scale = (1, .55, 1); [Limb(.46, yc, 4, [1., 1., .9, .85]).at((-4.0 + s * .7, 6.4, 11.6), (-4.0 + s * 1.35, 6.3, 10.2), (-4.0 + s * 1.55, 6.25, 8.8), (-4.0 + s * 1.55, 6.2, 7.6)) for s in (-1, 1)]; put(ball(.62, .4, .55, 36, "hood", .06), yc, None, (-4.0, 6.3, 12.0))
    # the box
    cb, ed = board(), mat("edge", "#a9763f", .85); S["B"] = B = node(); hd = S["bx"] = node(B); FL = S["fl"] = []
    sheet(BW, BH, cb, ed, hd, (0, -BD / 2, 0), wave=False); sheet(BW, BH, cb, ed, hd, (0, BD / 2, 0), wave=False); [sheet(BD - T_, BH, cb, ed, hd, (s * (BW / 2 - T_ / 2), 0, 0), (0, 0, math.pi / 2), False) for s in (-1, 1)]; put(box(BW, BD, .16, .02), cb, hd, (0, 0, .09))
    for (x, y, rz, w) in ((0, -BD / 2, 0, BW - .06), (0, BD / 2, math.pi, BW - .06), (BW / 2 - T_ / 2, 0, math.pi / 2, BD - .1), (-BW / 2 + T_ / 2, 0, -math.pi / 2, BD - .1)): h = node(hd, (x, y, BH + .02)); h.rotation_euler = (0, 0, rz); f = sheet(w, BD / 2 - .06, cb, ed, h); FL.append(f)
    tp = mat("tape", "#e9d7b0", .22, 0, Coat_Weight=.5, Transmission_Weight=.15); S["tape"] = [put(box(.9, .012, 1.5, .004, 1), tp, hd, (0, -BD / 2 - .092, BH - .75)), ]
    lb = mat("label", "#fbf8f2", .55); put(box(2.0, .014, 1.35, .01, 1), lb, hd, (1.55, -BD / 2 - .09, 3.9), (0, -.03, 0)); ink = mat("ink", "#1d1a20", .6); x = .72
    while x < 2.35: w = rng.choice([.022, .04, .07]); put(box(w, .01, .55, 0), ink, hd, (x + w / 2, -BD / 2 - .102, 3.68 + (x - 1.55) * .03), (0, -.03, 0)); x += w + rng.choice([.03, .05])
    [put(box(w, .01, .07, 0), ink, hd, (x_, -BD / 2 - .102, z), (0, -.03, 0)) for w, x_, z in ((1.0, 1.25, 4.40), (.7, 1.10, 4.24))]
    for s in (0, 1): ar = put(prism([(-.13, 0), (.13, 0), (.13, .62), (.34, .62), (0, 1.12), (-.34, .62), (-.13, .62)], 0, .012), ink, hd, (-2.25 + s * .86, -BD / 2 - .088, 3.55), (math.pi / 2, 0, 0))
    put(box(1.55, .012, .09, 0), ink, hd, (-1.82, -BD / 2 - .094, 3.38))
    # packing paper: crumpled strips
    kp = claymat("#d9b283", .85, .25, .08, "kraft"); wp = claymat("#fbf6ee", .85, .25, .15, "tissue"); S["pap"] = []
    def crumple(c, s_): return c * (1 + .24 * np.abs(np.sin(c[:, 0] * 5 + s_) * np.sin(c[:, 1] * 6 + s_ * 2)) + .20 * np.abs(np.sin(c[:, 2] * 8 + c[:, 0] * 4 + s_)))[:, None]
    for i in range(30): r = rng.uniform(.34, .72); me = warp(ball(r, r * .9, r * .8, 48, "pap", 0.), lambda c, i=i: crumple(c, i * 1.3)); S["pap"].append((put(me, kp if i % 3 else wp), rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0, 1), rng.uniform(.7, 1.3), rng.uniform(0, 6.28)))
    S["str"] = [Limb(.16, kp if i % 2 else wp, 8, [.6, 1.2, .8, 1.25, .8, 1.2, .8, .5]) for i in range(7)]
    # Zane
    p = S["p"] = Person(0, 0, SKIN["zane"], "#2f8a5f", scale=1., seed=1.2, hips=1.95, tall=5.6); h = p.head(1.66, eye=.18, nose=(.24, .33, .24)); bob(p, claymat("#33211c", .5, .5, .03, "hair")); p.arc = [Limb(.052, p.browm, 4, [.6, 1.1, 1.1, .6], h) for _ in (0, 1)]; sk = p.sk; p.lipm = p.mouth.c.materials[0]; S["red"] = claymat("#d3122b", .22, .12, .06, "redlip"); cl = claymat("#f3ead9", .75, .55, .05, "collar")
    put(ball(.92, .70, 1.0, 40, "neck", .02), sk, p.up, (0, -.95, p.tall - .50)); [Limb(.30, cl, 5, None, p.up).at((-1.15, -.10, p.tall + .10 - k * .10), (-.85, -1.15, p.tall - .32 - k * .30), (0, -1.52 - .06 * k, p.tall - .62 - k * .34), (.85, -1.15, p.tall - .32 - k * .30), (1.15, -.10, p.tall + .10 - k * .10)) for k in (0, 1)]
    p.mits = [p.mitten(0, sk, .54), p.mitten(1, sk, .54)]; p.cuff = [put(kneaded(lathe([(.44, -.22), (.60, -.25), (.67, 0), (.61, .24), (.44, .22)], 40), .04, 2., i), cl) for i in (0, 1)]
    # her legs in the air: jeans, striped socks
    jn, so1, so2 = claymat("#2b4c7e", .7, .5, .02, "jeans"), claymat("#f3ead9", .75, .5, .05, "sock"), claymat("#d9653b", .75, .5, .03, "sock2"); S["hip"] = put(ball(1.75, 1.35, 1.35, 56, "hip", .04), jn); S["leg"] = [Limb(.74, jn, 4, [1.25, 1.1, .95, .9]) for _ in (0, 1)]; S["foot"] = []
    for i in (0, 1):
        f = node(); [put(kneaded(lathe([(.52, -.16), (.60, -.12), (.62, 0), (.60, .12), (.52, .16)], 40), .03, 2., k), so1 if k % 2 else so2, f, (0, 0, k * .27)) for k in range(4)]; put(ball(.56, 1.02, .46, 44, "foot", .04, i), so1, f, (0, -.42, 1.18)); put(ball(.50, .50, .40, 36, "toe", .04, i), so2, f, (0, -1.05, 1.22)); put(ball(.50, .46, .42, 36, "heel", .04, i), so2, f, (0, .28, 1.08)); S["foot"].append(f)
    # the lipstick
    L = S["lip"] = node(); go = mat("gold", (.93, .70, .36), .22, 1.); grime(go, 5., .05); put(kneaded(lathe([(0, 0), (.150, 0), (.160, .012), (.160, .30), (.150, .312), (.120, .312), (.120, .26), (0, .26)], 64), .008, 5.), go, L); put(lathe([(.166, .115), (.172, .12), (.172, .14), (.166, .145)], 64), go, L); S["cup"] = node(L); put(lathe([(0, .27), (.112, .27), (.112, .44), (.100, .452), (.094, .44), (0, .44)], 56), go, S["cup"])
    me = lathe([(0, .40), (.090, .40), (.092, .60), (.086, .66), (.066, .715), (.030, .74), (0, .745)], 48); warp(me, lambda c: np.stack([c[:, 0], c[:, 1], np.minimum(c[:, 2], .665 + c[:, 1] * .95 + .02)], 1)); put(kneaded(me, .012, 6.), claymat("#d3122b", .20, .12, .06, "bullet"), S["cup"])
    S["palm"] = node(); pm_ = put(ball(.98, .86, .34, 56, "palm", .05, 4.), sk, S["palm"]); [put(ball(.24, .56, .22, 32, "fg", .05, i), sk, S["palm"], (-.63 + i * .42, .86 - .06 * abs(i - 1.5), .12), (.30, 0, (i - 1.5) * -.10)) for i in range(4)]; put(ball(.24, .52, .24, 32, "th", .05), sk, S["palm"], (-1.02, .05, .18), (.2, 0, .7)); S["wr"] = Limb(.52, sk, 3, [1., .95, 1.])
    S["cat"] = Cat(claymat("#e58a35", .75, .6, .05, "ginger"), claymat("#b85f1c", .75, .6, .03, "gstripe"), claymat("#fbeedb", .78, .55, .08, "gcream"))
    area((-12, -15, 17), (0, 0, 6), 8, 3700, (1., .93, .84)); area((13, -13, 9), (0, 0, 5), 10, 1400, (.88, .92, 1.)); area((0, 5.4, 18), (0, 2, 7), 7, 1200, (1., .94, .86)); area((-4, -3, 14.5), (0, 7, 9), 5, 500, (1, .95, .9)); S["cam"] = Cam(28)
def frame(t):
    t = math.floor(t * FPS + 1e-4) / FPS; k = shot(t); p, cat, B, L = S["p"], S["cat"], S["B"], S["lip"]; A = lambda *q: keys(t, *q); rn = np.random.default_rng(int(round(t * FPS)) + 21); jit = lambda a=.009: float(rn.uniform(-a, a)); cam = S["cam"]; w = math.sin; vis = lambda o, on: hide(o, not on); blink = lambda *q: max([0.] + [1. - abs(t - x) / .10 for x in q if abs(t - x) < .10])
    she = k in (0, 2, 4); [vis(o, she) for o in (p.root, p.arms[0].o, p.arms[1].o, *p.mits, *p.cuff)]; [vis(o, k == 1) for o in (S["hip"], S["leg"][0].o, S["leg"][1].o, *S["foot"])]; vis(S["palm"], k == 3); vis(S["wr"].o, k == 3); vis(B, k != 3); vis(L, k in (2, 3)); up = 0.; B.scale = (1, 1, 1); B.rotation_euler = (0, 0, 0); B.location = (0, 0, .2); lid = 0.; joy = False
    # --- the box: lands with a thump, its flaps fall open
    if k == 0:
        z = A((0, 1.5), (.24, 0)) if t < .24 else 0.; sq = A((.20, 0), (.34, 1.), (.60, 0)); B.location.z = .2 + z; B.scale = (1 + .035 * sq, 1 + .035 * sq, 1 - .06 * sq); of = A((1.30, 0), (1.78, 1.)); os_ = A((1.62, 0), (2.10, 1.)); op = [of, of, os_, os_]
    else: op = [1.] * 4
    if k == 1: B.rotation_euler = (.0, .022 * w(t * 15), .012 * w(t * 11)); B.location.x = .05 * w(t * 13)
    for f, o, i in zip(S["fl"], op, range(4)): f.rotation_euler = (lerp(-math.pi / 2 + (.012 if i < 2 else -.012), math.pi - .62 + .06 * w(i * 2.) + (.05 * w(t * 14 + i) if k == 1 else 0) - (1.02 if i > 1 else 0), o), 0, 0)
    [vis(q, k == 0 and t < 1.3) for q in S["tape"]]
    # --- packing paper: flies in the second shot, later lies on the rim and round the box
    for i, (o, x, y, d, v, ph) in enumerate(S["pap"]):
        T0 = 2.52 + i * .092; u = t - T0
        if k in (0, 3) or (k == 1 and u < 0): o.hide_render = True; continue
        o.hide_render = False
        if k == 1: vz = 9.5 * v + 3.; X = x * 1.2 + x * 3.2 * v * u; Z = BH - .4 + vz * u - 9.0 * u * u; gz = .55; Y = y * 1.2 - 1.6 * v * u * (1.2 if i % 2 else -.4); o.location = (X, Y, max(gz, Z)) if u < 2.6 else (X, Y, gz); o.rotation_euler = (ph + u * 6 * v, u * 5, ph)
        else: a = ph; r = 3.9 + 1.6 * d; o.location = (r * math.cos(a) * .95, -1.4 + r * math.sin(a) * .75, .55); o.rotation_euler = (ph, a, 0); o.hide_render = abs(o.location.x) < BW / 2 + .7 and abs(o.location.y) < BD / 2 + .7
    for i, q in enumerate(S["str"]):
        q.o.hide_render = k in (0, 3)
        if k in (0, 3): continue
        x = -2.4 + i * .8; f_ = i % 2; y0 = -BD / 2 + .35 if f_ else BD / 2 - .5; dr = -.2 - .9 * (i in (1, 5)); q.at((x - .5, y0 + .6, BH - .5), (x - .2, y0 + .1, BH + .42), (x + .15, y0 - .35 * f_, BH + .30 + .12 * w(i)), (x + .45, y0 - .55 * f_ - .1, BH + .55), (x + .75, y0 + .1, BH + .15 + .1 * w(i * 3)), (x + .9, y0 + .7, BH - .5))
    # --- faces and hands
    vis(cat.root, k == 4); [vis(q.o, k in (2, 4)) for q in (cat.tail, *cat.rings)]
    if k == 0:
        hop = .28 * max(0, w((t - .55) * 2 * math.pi * 2.2)) * (.55 < t < 1.25); p.root.location = (0, BD / 2 + 1.75, .95 + hop + A((0, .5), (.24, 0)) * 0); p.pose(.10 + A((1.25, 0), (1.6, .16), (2.4, .22)), 0, 0, .04 * w(t * 3) + jit(), A((0, -.12), (.3, .20), (.6, .02), (1.3, .05), (1.8, .30)) + jit(), .05 * w(t * 2.3) + jit(.006))
        p.face(A((0, .5), (.4, 1.2)), A((0, .6), (.3, 1.), (1.2, .55)), 0, (0, A((0, 0), (.25, -.6), (.6, -.1), (1.3, -.2), (1.7, -.8))), blink(1.22), A((0, .4), (.5, .60))); lid = 1. if .62 < t < 1.12 else 0.; joy = True
        for i, sx in enumerate((-1, 1)):
            clap = A((.5, 0), (.62, 1), (1.12, 1), (1.3, 0)); rim = Vector((sx * lerp(1.9, 2.25, os_), BD / 2 - lerp(.1, 1.4, of) * (1 - os_), BH + .42 + .8 * math.sin(math.pi * of))); c = Vector((sx * (.42 + .22 * w((t - .5) * 2 * math.pi * 2.6)), BD / 2 + .1, BH + 1.30 + hop)); h_ = rim.lerp(c, clap); p.arm(i, h_, .9); p.mits[i].location = h_; p.mits[i].rotation_euler = (.5 - .5 * clap, sx * -.3, sx * (.3 + .6 * clap))
    elif k == 1:
        u = t - 2.40; S["hip"].location = (.0, .15, BH + .12 + .12 * w(t * 9)); S["hip"].rotation_euler = (0, .10 * w(t * 6), 0)
        for i, sx in enumerate((-1, 1)):
            kk = w(t * 2 * math.pi * 1.55 + (math.pi if i else 0)); hp = Vector((sx * .80, .15, BH + .9)); kn = Vector((sx * (1.12 + .10 * kk), .15 - .75 * kk - .2, BH + 2.75)); an = Vector((sx * (1.02 + .20 * w(t * 7 + i)), .4 + .65 * kk, BH + 4.55 - .55 * max(0, kk))); S["leg"][i].at(tuple(hp), tuple(hp.lerp(kn, .55)), tuple(kn), tuple(an)); f = S["foot"][i]; f.location = an - (an - kn).normalized() * .25; f.rotation_euler = ((an - kn).to_track_quat("Z", "Y").to_matrix() @ Matrix.Rotation(.25 * w(t * 12 + i), 3, "X")).to_euler()
    elif k == 2:
        ri = A((4.96, 0), (5.36, 1.)); look = A((5.6, 0), (5.95, 1.), (6.72, 1.), (6.95, 0.)); p.root.location = (-.15, .35, lerp(-1.3, 2.15, ri)); p.pose(.04, 0, 0, -.50 * look + jit(), .02 + .06 * look + jit(), .06 * A((6.9, 0), (7.1, 1)) + jit(.006)); p.face(A((4.96, 1.), (5.9, .8), (6.35, -.25), (7.6, -.4)), A((4.96, .8), (5.9, .8), (6.4, .1), (6.95, .45)), 0., (-.55 * look * 0 + .75 * look, .10 * look), blink(5.55, 7.05, 7.30), A((4.96, .55), (6.35, .34)))
        h1 = Vector((1.75, -1.15, lerp(5.2, 8.55, ri) + .03 * w(t * 4))); h0 = Vector((-2.15, -BD / 2 + .15, lerp(5.0, BH + .55, ri)))
        for i, h_ in ((0, h0), (1, h1)): p.arm(i, h_, .9); p.mits[i].location = h_; p.mits[i].rotation_euler = (.6, .2, .2) if i == 0 else (.1, -.25, -.4)
        L.location = h1 + Vector((-.10, -.46, .30)); L.rotation_euler = (.10, -.12, .3); L.scale = (1.15,) * 3; S["cup"].location.z = -.16
        # an orange tail sails past in front of the box
        x = lerp(-5.4, 5.6, seg(t, 5.7, 7.5)); cat.tailat((x + .7, -BD / 2 - 1.5, 2.0), (x + .35, -BD / 2 - 1.5, 2.9), (x + .02, -BD / 2 - 1.5, 4.0), (x + .10 + .18 * w(t * 5), -BD / 2 - 1.5, 5.0), (x + .55 + .3 * w(t * 5), -BD / 2 - 1.5, 5.75))
    elif k == 3:
        u = t - 7.60; S["palm"].location = (0, 0, 9.0); S["palm"].rotation_euler = (.16 + jit(.006), .02 + jit(.006), 0); S["wr"].at((.10, -.55, 8.92), (.35, -1.5, 8.6), (.8, -2.8, 7.8)); rise = A((8.0, 0), (8.75, 1.)); L.location = (.02, -.05, 9.30); L.rotation_euler = (.06, 0, 1.2 * rise); L.scale = (1.35,) * 3; S["cup"].location.z = -.17 * (1 - rise)
    else:
        hi = A((9.92, 0), (10.30, 1.)); pr = A((10.55, 0), (10.8, 1.)); cx = -1.25; p.root.location = (1.15, BD / 2 + 1.55, .60); p.pose(.24, .02 * w(t * 1.7), 0, A((9.6, .0), (10.05, .55), (13.2, .55)) + jit(), A((9.28, .0), (9.7, .02), (10.1, .30)) + jit(), A((10.6, 0), (11.2, .12)) + jit(.006)); p.face(A((9.28, 1.0), (9.9, .8), (10.2, .35), (11.0, 1.25)), A((9.28, .3), (9.95, .3), (10.15, 1.), (11.0, .4)), .25, (A((9.75, 0), (10.0, -.7)), A((9.75, 0), (10.0, -.55))), blink(9.62, 10.9), .52); lid = 1. if 11.9 < t < 12.7 else 0.; joy = True
        for i, h_ in enumerate((Vector((.25, BD / 2 + .1, BH + .55)), Vector((2.35, BD / 2 + .1, BH + .55)))): p.arm(i, h_, .8); p.mits[i].location = h_; p.mits[i].rotation_euler = (.7, (.2, -.2)[i], (.3, -.3)[i])
        z = lerp(-1.6, 1.02, hi) + .05 * w(t * 2.2) * pr; cat.head.location = (cx, -BD / 2 + 1.35, BH + z); cat.head.rotation_euler = (.05 + .04 * w(t * 2.2) + jit(.006), .10 * A((11., 0), (11.6, 1.)) + jit(.006), A((10.3, .5), (10.7, .5), (11.0, 0.)) + jit(.006)); sh = t > 11.15
        for e in cat.eyes: hide(e, sh)
        for a, sx in zip(cat.arc, (-1, 1)): a.o.hide_render = not sh; a.at((sx * .44 - .24, -.98, .20), (sx * .44 - .09, -1.06, .08), (sx * .44 + .09, -1.06, .08), (sx * .44 + .24, -.98, .20))
        for g, sx in zip(cat.paws, (-1, 1)): q = A((10.45 + .1 * sx, 0), (10.72 + .1 * sx, 1.)); g.location = (cx + sx * .62, lerp(-BD / 2 + 1.1, -BD / 2 - .10, q), BH + lerp(-.8, .22, q) + .5 * math.sin(math.pi * q)); g.rotation_euler = (.25 * q, 0, 0); hide(g, q < .05)
        g = .5 * w(t * 2.4); cat.tailat((cx - .9, BD / 2 - .9, BH - .8), (cx - 1.05, BD / 2 - .9, lerp(BH - .9, BH + .9, hi)), (cx - 1.15, BD / 2 - .9, lerp(BH - 1., BH + 2.2, hi)), (cx - 1.0 + .5 * g, BD / 2 - .9, lerp(BH - 1.1, BH + 3.3, hi)), (cx - .55 + 1.1 * g, BD / 2 - .9, lerp(BH - 1.2, BH + 4.0, hi)))
    lips = k == 4; p.mouth.c.materials[0] = S["red"] if lips else p.lipm; p.mouth.c.bevel_depth = .125 if lips else .062
    # shut eyes are drawn
    for (e, sx, y), ld, a in zip(p.eyes, p.lids, p.arc):
        sh = lid > .5 or e.scale.z < .62; vis(e, she and not sh); vis(ld, False); vis(a.o, she and sh); u_ = .13 if joy else -.03; f = lambda x_, z_: (x_, -math.sqrt(max(.01, 1 - (x_ / p.r) ** 2 - (z_ / p.r / 1.04) ** 2)) * p.r * .93 - .035, z_); a.at(f(sx * .62 - .24, .27), f(sx * .62 - .09, .27 + u_), f(sx * .62 + .09, .27 + u_), f(sx * .62 + .24, .27))
    bpy.context.view_layer.update()
    for i in (0, 1): q = p.arms[i].s.points; a, b = Vector(q[-7].co[:3]), Vector(q[-2].co[:3]); p.cuff[i].location = a.lerp(b, .55); p.cuff[i].rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    # --- camera
    if k == 0: d = seg(t, 0, 2.4); cam.at((1.2, -23.6 + .6 * d, 8.6), (.08, 0, 6.15), 29, focus=(0, -.6, 7), fstop=1.1)
    elif k == 1: cam.at((-1.0, -24.4, 8.0), (.0, 0, 7.0), 30, focus=(0, -1., 8), fstop=1.3)
    elif k == 2: d = seg(t, 4.96, 7.6); cam.at((.9, -21.6 + 1.2 * d, 9.0), (.12, 0, 7.45), 28, focus=(.4, -.9, 8.4), fstop=1.0)
    elif k == 3: d = seg(t, 7.6, 9.28); cam.at((.55 - .2 * d, -4.6 + .2 * d, 11.2), (0, .06, 9.62), 26, focus=(0, -.1, 9.8), fstop=.55)
    else: d = seg(t, 9.28, 13.2); cam.at((.5, -23.0 + 1.6 * d, 8.9), (-.05, 0, 7.35), 28, focus=(0, .4, 8.), fstop=1.2)
