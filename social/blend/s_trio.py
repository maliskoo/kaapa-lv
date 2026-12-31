"""Stop-motion clay film, the second part of s_wash: the dog keeps the small jumper, the man has bought the same one again, and one more for the cat. A family photograph with a self-timer. No words. Unit 10 cm."""
from clay import *
from yarn import knit, fair
import s_wash as W, s_parcel as C_
FPS = 12.5; DUR = 13.2; SPP = 28; S = {}; CUT = (1.76, 10.08); FL = (1.60, 4.96, 9.92); hide = W.hide
DX, KX = 1.78, -1.55                                               # where the dog and the cat sit
def worn(p, mats):
    """the big jumper on a man: body, collar; sleeves are knitted anew for every picture, see sleeve()"""
    h, T = p.hips, p.tall; Z = [-.42, -.2, .35, 1.0, 2.2, 3.3, 4.2, T - .75, T - .22]; R = [h * .86, h * .98, h * 1.0, h * 1.02, h * .93, h * .84, h * .79, h * .66, h * .46]; f = lambda v: float(np.interp(-.42 + v * (T + .2), Z, R))
    b = knit(lambda v: (0, 0, -.42 + v * (T + .2)), lambda v: f(v) + .13, lambda v: f(v) * .80 + .13, lambda v: (1, 0, 0), lambda v: (0, 1, 0), 56, 37, lambda i, j: fair(i, j, 30) if j > 3 else (1 if j == 3 else 0), mats, lambda j: j < 3, dep=.075, p=2.15); obj("wornbody", b, None, 180).parent = p.up
    n = knit(lambda v: (0, -.06 * v, T - .40 + .62 * v), lambda v: 1.06 - .06 * v, lambda v: .84 - .04 * v, lambda v: (1, 0, 0), lambda v: (0, 1, 0), 34, 3, lambda i, j: 1 if j == 2 else 0, mats, lambda j: True, p=2.); obj("collar", n, None, 180).parent = p.up
def sleeve(i, P):
    """knitted tube from shoulder to wrist along the arm of this picture"""
    q = np.array(spline(P, 14)); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); s /= s[-1]; at = lambda u: np.array([np.interp(u, s, q[:, k]) for k in range(3)]); U = np.linspace(0, 1, 40); T = np.gradient(np.array([at(u) for u in U]), axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); ref = np.array((0, 1., .25)); A_ = np.cross(T, ref); A_ /= np.linalg.norm(A_, axis=1, keepdims=True); B_ = np.cross(A_, T); g = lambda M: (lambda v: np.array([np.interp(1 - v, U, M[:, k]) for k in range(3)]))
    r = lambda v: float(np.interp(v, (0, .12, .16, .55, 1.), (.50, .52, .62, .70, .80))); me = knit(lambda v: at(1 - v), r, r, g(A_), g(B_), 24, 24, lambda i_, j: fair(i_, j, 19, 6) if j > 3 else (1 if j == 3 else 0), S["mats"], lambda j: j < 3, dep=.07, p=2., close=(True, True)); o = S["sl"][i]; old = o.data; o.data = me; D.meshes.remove(old) if old.users == 0 else None
class Cat:
    """ginger cat sitting stiffly in its new jumper; it did not ask for this"""
    def __init__(s, fur, dark, cream, mats):
        r = s.root = node(); s.up = node(r); s.neck = node(s.up, (0, -.32, 2.72)); bead = mat("cbead", "#0c0a0a", .06, 0, Coat_Weight=1.); pink = claymat("#e58e8c", .35, .2, .2, "cnose"); ink = claymat("#3c241a", .5, .2, 0, "cink"); ir = mat("iris", "#9ab83e", .12, 0, Coat_Weight=1.)
        put(ball(1.0, 1.02, .92, 52, "chip", .05, 1.), fur, r, (0, .45, .86)); put(ball(.80, .72, 1.42, 56, "cchest", .04, 2.), fur, s.up, (0, -.12, 1.45), (-.08, 0, 0))
        for sx in (-1, 1):
            put(ball(.44, .74, .56, 40, "chaunch", .05, sx), fur, r, (sx * .84, .02, .58)); put(ball(.29, .48, .22, 32, "chp", .05, sx + 2), cream, r, (sx * .92, -.72, .21)); Limb(.25, fur, 4, [1.1, 1., .92, .95], r).at((sx * .34, -.40, 1.8), (sx * .36, -.62, 1.2), (sx * .34, -.74, .7), (sx * .33, -.78, .22)); put(ball(.30, .40, .22, 32, "cp", .05, sx + 4), cream, r, (sx * .33, -.92, .21)); [Limb(.022, ink, 3, None, r).at((sx * .33 + k * .10, -1.29, .16), (sx * .33 + k * .10, -1.27, .27), (sx * .33 + k * .09, -1.16, .36)) for k in (-1, 0, 1)]
        h = s.head = node(s.neck, (0, 0, .72)); put(ball(1.10, .95, .93, 64, "chead", .03, 2.), fur, h); put(ball(.48, .46, .6, 32, "cneck", .03), fur, s.neck, (0, .10, .05)); s.ears = []
        for sx in (-1, 1):
            put(ball(.44, .38, .32, 40, "cheek", .04, sx), cream, h, (sx * .28, -.80, -.33)); put(ball(.38, .28, .28, 36, "jowl", .03), fur, h, (sx * .76, -.40, -.28)); a = node(h, (sx * .60, .04, .58))
            e = put(kneaded(lathe([(0, 1.0), (.10, .95), (.29, .50), (.44, 0), (.38, -.2), (0, -.25)], 40), .04, 2., sx), fur, a, (0, 0, .10)); e.scale = (1, .55, 1); i = put(lathe([(0, .70), (.17, .38), (.27, .05), (0, 0)], 32), pink, a, (0, -.20, .16), (.12, 0, 0)); i.scale = (1, .45, 1); s.ears.append(a)
        put(ball(.28, .22, .20, 32, "chin", .03), cream, h, (0, -.82, -.55)); put(ball(.125, .10, .095, 28, "cn", .02), pink, h, (0, -1.18, -.15)); s.eyes = []; s.lids = []; s.arc = [Limb(.046, ink, 4, [.6, 1.1, 1.1, .6], h) for _ in (0, 1)]; s.mouth = [Limb(.032, ink, 4, None, h) for _ in (0, 1)]; s.om = put(ball(.17, .10, .20, 32, 'om', .02), claymat('#8a2f33', .4, .1, .1, 'cmouth'), h, (0, -1.03, -.50))
        for sx in (-1, 1): g = node(h, (sx * .42, -.82, .13)); put(ball(.225, .13, .22, 36, "iris", 0.), ir, g); q = put(ball(.095, .06, .17, 28, "pupil", 0.), bead, g, (0, -.10, 0)); s.eyes.append((g, q)); s.lids.append(put(ball(.275, .175, .20, 32, "clid", .02), fur, h, (sx * .42, -.815, .32)))
        wh = mat("whisk", "#fffaf2", .4)
        for sx in (-1, 1):
            for k in (-1, 0, 1): tube(spline([(sx * .50, -1.03, -.29 + k * .08), (sx * 1.05, -1.07, -.24 + k * .17), (sx * 1.52, -.95, -.36 + k * .26)], 8), .012, "wh", m=wh, taper=[1.2 - i / 17 for i in range(17)]).parent = h
        for x in (-.28, 0, .28): Limb(.07, dark, 4, [.5, 1.1, 1., .5], h).at((x * .8, -.85 + abs(x) * .1, .56), (x, -.70, .73), (x * 1.15, -.45, .88), (x * 1.3, -.14, .96))
        for sx in (-1, 1): [Limb(.066, dark, 3, [.5, 1.1, .5], h).at((sx * .87, -.59, -.02 + k * .25), (sx * 1.02, -.36, .02 + k * .27), (sx * 1.06, -.05, .06 + k * .27)) for k in (0, 1)]
        s.tail = Limb(.20, fur, 5, [1.05, 1.05, 1., 1., .7], r); s.rings = [Limb(.213, dark, 3, None, r) for _ in range(4)]
        s.wear = node(s.up); cx = lambda v: (0, -.16 - .12 * v, .46 + 1.98 * v); k_ = knit(cx, lambda v: float(np.interp(v, (0, .15, .5, .85, 1.), (.90, .95, .94, .78, .60))), lambda v: float(np.interp(v, (0, .15, .5, .85, 1.), (.84, .88, .86, .72, .54))), lambda v: (1, 0, 0), lambda v: (0, 1, 0), 40, 22, lambda i, j: fair(i, j, 18) if j > 2 else (1 if j == 2 else 0), mats, lambda j: j < 2 or j > 19, dep=.05, p=2.1); obj("catknit", k_, None, 180).parent = s.wear
        for sx in (-1, 1): P = np.array(spline([(sx * .34, -.76, .46), (sx * .37, -.74, .80), (sx * .35, -.56, 1.25)], 10)); f = lambda v, P=P: np.array([np.interp(v, np.linspace(0, 1, len(P)), P[:, k]) for k in range(3)]); q = knit(f, lambda v: .34 + .05 * v, lambda v: .34 + .05 * v, lambda v: (1, 0, 0), lambda v: (0, .97, .2), 16, 7, lambda i, j: 1 if j == 1 else 0, mats, lambda j: j < 1, dep=.045, p=2.); obj("csl", q, None, 180).parent = s.wear
    def pose(s, yaw=0., pitch=0., roll=0., lid=.45, look=0., flat=0., shut=0., tail=0., frown=1., say=0.):
        s.om.hide_render = say < .1; s.om.scale = (.75 + .35 * say, 1, max(.1, say)); s.neck.rotation_euler = (pitch, roll, yaw)
        for (g, q), ld, a, sx in zip(s.eyes, s.lids, s.arc, (-1, 1)):
            sh = shut > .5; hide(g, sh); hide(ld, sh); hide(a.o, not sh); q.location = (look * .07, -.10 + .01 * abs(look), -.02); ld.location = (sx * .42, -.822, lerp(.47, .20, lid)); ld.rotation_euler = (0, sx * .20 * frown, 0); a.at((sx * .42 - .21, -.90, .10), (sx * .42 - .07, -.955, .15 if shut < .9 else .06), (sx * .42 + .07, -.955, .15 if shut < .9 else .06), (sx * .42 + .21, -.90, .10))
        for a, sx in zip(s.ears, (-1, 1)): a.rotation_euler = (.10 + .25 * flat, sx * (.30 + .95 * flat), sx * -.35 * flat)
        for m, sx in zip(s.mouth, (-1, 1)): m.at((0, -1.19, -.23), (sx * .05, -1.19, -.34), (sx * .20, -1.13, -.42 - .03 * frown), (sx * .35, -1.04, -.40 - .10 * frown))
        P = ((-.1, 1.3, .55), (-.55, 1.75, .8), (-1.05, 1.75, 1.35 + .2 * tail), (-1.25 - .25 * tail, 1.6, 1.95), (-1.05 - .55 * tail, 1.5, 2.55)); s.tail.at(*P); q = [Vector(a.co[:3]) for a in s.tail.s.points]
        for k, r in enumerate(s.rings): i = 18 + k * 5; r.at(tuple(q[i]), tuple(q[i + 1]), tuple(q[i + 2]))
def curtain(m, w=30., h=19., y=5.6, n=17):
    """heavy velvet in soft folds, a little uneven like pressed clay"""
    nx, nz = 700, 60; u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(0, 1, nz)); ph = u * n * math.pi + .5 * np.sin(u * 7.3) + .22 * np.sin(v * 3.1 + u * 5); f = np.abs(np.sin(ph)) ** .75; Y = y - .95 * f * (.80 + .20 * v) - .10 * np.sin(v * 9 + u * 21); X = u * w / 2 + .20 * np.sin(2 * ph) * f; me = grid(nx, nz, "curtain"); setv(me, np.stack([X, Y, v * h - .02 + .05 * np.sin(ph * 1.0)], -1).reshape(-1, 3)); return obj("curtain", me, m, None)
def scene():
    bpy.context.scene.render.use_motion_blur = False; world("studio", .44, rot=1.7, tint=(1., .97, .93), bg=hexc("#1f6f68")); vt = claymat("#2b8b80", .80, .45, .03, "velvet"); S["cur"] = curtain(vt)
    pl = [claymat(c, .5, .35, .02, "plank") for c in ("#b9794a", "#c4854f", "#ab6d42")]; pm = [kneaded(box(1.7, 14., .3, .07, 2), .03, .7, i * 2.1) for i in range(3)]; [me.materials.append(pl[i]) for i, me in enumerate(pm)]; S["set"] = [S["cur"]]
    for i in range(-10, 11):
        for j in range(3): q = obj("pl", pm[(i * 5 + j * 2) % 3], None, 180); q.location = (i * 1.76, .6 - j * 14.2 + (i % 3) * 3.1, -.15 + .012 * math.sin(i * 3 + j)); S["set"].append(q)
    S["set"].append(put(box(44, 60, .2, 0), claymat("#4a2c1a", .8, .3, 0, "under"), None, (0, -10, -.44)))
    red, white, green = claymat("#d02f2a", .72, .25, .05, "wool"), claymat("#f6ecdc", .72, .25, .05, "wool2"), claymat("#1f7a55", .72, .25, .05, "wool3"); mats = S["mats"] = [red, white, green]; W.S["dark"] = claymat("#7c1a18", .8, .2, 0, "inside")
    # the man, as in the first part, now in the jumper
    p = S["p"] = Person(0, 0, SKIN["martins"], "#c42c28", scale=1., seed=1.7, hips=2.0, tall=5.6); h = p.head(1.66, eye=.17, nose=(.30, .40, .32)); sk = p.sk; hr = claymat("#4b2d1e", .55, .5, .03, "hair"); p.arc = [Limb(.052, p.browm, 4, [.6, 1.1, 1.1, .6], h) for _ in (0, 1)]; put(ball(1.70, 1.50, 1.30, 56, "cap", .06, 2.), hr, h, (0, .34, .72))
    for i in range(13): a = -1.25 + i * 2.5 / 12; k = math.sin(i * 2.7); Limb(.30, hr, 4, [.8, 1.1, 1., .45], h).at((math.sin(a) * .7 + .15, -.2, 1.72), (math.sin(a) * 1.18 + .10, -.95 * math.cos(a) - .10, 1.62 + .06 * k), (math.sin(a) * 1.48, -1.34 * math.cos(a) - .05, 1.28), (math.sin(a + .16) * 1.58, -1.44 * math.cos(a) - .02, .98 + .07 * k))
    for i in range(9): a = i / 9 * 2 * math.pi; Limb(.30, hr, 3, [.9, 1.1, .45], h).at((.2 * math.cos(a), .2 + .2 * math.sin(a), 1.88), (.75 * math.cos(a), .2 + .7 * math.sin(a), 1.86), (1.2 * math.cos(a + .3), .25 + 1.1 * math.sin(a + .3), 1.52))
    for i in range(15):
        a = -1.62 + i * 3.24 / 14; z = lerp(-1.42, -.35, abs(a / 1.62) ** 2.2); put(ball(.27, .22, .30, 24, "beard", .10, i), hr, h, (math.sin(a) * 1.50, -math.cos(a) * 1.30 - .06, z), (0, 0, a))
        if abs(a) < 1.2: put(ball(.25, .20, .26, 24, "beard", .10, i + 20), hr, h, (math.sin(a + .1) * 1.26, -math.cos(a) * 1.22 - .02, z - .26))
    for sx in (-1, 1): Limb(.15, hr, 4, [.9, 1.1, .9, .4], h).at((sx * .05, -1.70, -.46), (sx * .28, -1.70, -.50), (sx * .52, -1.60, -.60), (sx * .70, -1.48, -.76))
    worn(p, mats); p.mits = [p.mitten(0, sk, .54), p.mitten(1, sk, .54)]; S["sl"] = [link(D.objects.new("sl", D.meshes.new("sl"))) for _ in (0, 1)]; [setattr(a.o, "hide_render", True) for a in p.arms]
    tr = claymat("#4a4238", .7, .5, .02, "trousers"); p.legs = [Limb(.74, tr, 4, [1.15, 1.05, .95, .9]) for _ in (0, 1)]; sl = claymat("#8a3b2e", .6, .4, .02, "slipper"); p.shoes = [put(ball(.66, 1.05, .46, 44, "slip", .04, i), sl) for i in (0, 1)]; S["seat"] = put(kneaded(box(3.4, 2.4, 1.5, .18, 3), .04, .9), claymat("#e3a83a", .6, .4, .02, "seat"), None, (0, 2.1, .75))
    S["dog"] = W.Dog(DX, -1.5, claymat("#efe4d2", .8, .6, .10, "dogfur"), claymat("#b5713c", .75, .6, .05, "dogear"), mats); S["cat"] = Cat(claymat("#e08a35", .75, .55, .06, "cfur"), claymat("#a9551c", .75, .5, .04, "cdark"), claymat("#f7ead8", .75, .5, .08, "ccream"), mats)
    # the finished photograph on the amber wall
    G = S["wall"] = []; wl = claymat("#e3a83a", .72, .35, .02, "wall"); wl2 = claymat("#d99b2d", .72, .35, .02, "wall2"); G.append(put(box(30, .4, 30, 0), wl, None, (60, 6.6, 12))); G += [put(kneaded(box(.62, .22, 30, .09, 2), .02, .5, i), wl2, None, (60 - 9.2 + i * 2.05, 6.42, 12.)) for i in range(10)]
    fw, fh = 4.9, 8.1; wd = claymat("#7a3f24", .45, .4, .02, "frame"); F_ = node(None, (60, 6.05, 7.4)); S["pic"] = F_; F_.rotation_euler = (0, .035, 0)
    for x, z, w_, h_ in ((0, fh / 2 + .28, fw + 1.3, .72), (0, -fh / 2 - .28, fw + 1.3, .72), (-fw / 2 - .28, 0, .72, fh + 1.1), (fw / 2 + .28, 0, .72, fh + 1.1)): G.append(put(kneaded(box(w_, .55, h_, .16, 4), .04, 1.3, x + z), wd, F_, (x, 0, z)))
    im = os.path.join(HERE, "..", "data", "trio-photo.jpg"); ph = mat("photo", (.8, .8, .8), .32, 0, Coat_Weight=.6, Coat_Roughness=.08); q = grid(2, 2, "photo"); setv(q, np.array([(-fw / 2, 0, -fh / 2), (fw / 2, 0, -fh / 2), (-fw / 2, 0, fh / 2), (fw / 2, 0, fh / 2)])); o = obj("photo", q, ph); o.parent = F_; o.location = (0, .02, 0); G.append(o)
    if os.path.exists(im): n, l, b = nodes(ph); t = N(n, "TexImage"); t.image = image(im, False); t.interpolation = "Cubic"; l.new(t.outputs[0], b.inputs["Base Color"])
    br = mat("brass", (.96, .74, .36), .50, .55); q = obj("logoplate", box(1.62, .05, .50, .02, 3), br, 40); q.parent = F_; q.location = (0, -.30, -fh / 2 - .28); G.append(q); q = decal("logo", lambda u, v: (-.60 + 1.2 * u, 0 * u - .328, -fh / 2 - .28 - .152 + .305 * v), (.05, .025, .01), .6, parent=F_); G.append(q)
    S["key"] = [area((-11, -15, 16), (0, 0, 5), 8, 3500, (1., .93, .82)), area((13, -13, 9), (0, 0, 4), 10, 1250, (.86, .94, 1.)), area((3, 4.2, 17), (0, 1.5, 6), 7, 1000, (1., .95, .86))]; S["flash"] = area((1.6, -21, 8.6), (0, 0, 5), 1.6, 1, (1., .99, .97)); S["key2"] = [area((49, -12, 19), (60, 6, 7), 7, 4200, (1., .93, .82)), area((73, -12, 8), (60, 6, 7), 10, 1100, (.86, .94, 1.))]; S["cam"] = Cam(28)
def frame(t):
    t = math.floor(t * FPS + 1e-4) / FPS; A = lambda *q: keys(t, *q); w = math.sin; rn = np.random.default_rng(int(round(t * FPS)) + 21); jit = lambda a=.008: float(rn.uniform(-a, a)); p, dog, cat, cam = S["p"], S["dog"], S["cat"], S["cam"]; sh = 0 if t < CUT[0] - 1e-6 else (1 if t < CUT[1] - 1e-6 else 2); blink = lambda *q: max([0.] + [1. - abs(t - x) / .10 for x in q if abs(t - x) < .10])
    e = max([0.] + [{0: 1., 1: .30}.get(round((t - x) * FPS), 0.) for x in FL]); S["flash"].data.energy = 1 + 34000 * e
    [setattr(o, "hide_render", sh == 2) for o in S["set"]]; [setattr(o, "hide_render", sh != 2) for o in S["wall"]]; [setattr(o, "hide_render", sh == 2) for o in S["key"]]; [setattr(o, "hide_render", sh != 2) for o in S["key2"]]; people = sh == 1; [hide(o, not people) for o in (p.root, *p.mits, *p.shoes, p.legs[0].o, p.legs[1].o, *S["sl"], S["seat"])]; hide(dog.root, sh == 2); hide(cat.root, not (sh == 1 and t > 5.9)) ; S["seat"].hide_render = True
    if sh == 2: u = t - CUT[1]; cam.at((60.3, -20.4 + 1.0 * io(cl(u / 3.4)), 7.8), (60, 6, 7.4), 26, focus=(60, 6, 7.4), fstop=1.2); return
    # --- dog
    dog.root.location = (DX if sh else 0., -1.5, 0)
    if sh == 0: dog.pose(A((0, -.30), (.35, -.30), (.6, 0.)) + jit(), A((0, .10), (.6, -.04)) + jit(), A((.75, 0), (.95, .16), (1.3, .16), (1.5, 0)) + jit(), .8 * w(t * 13), blink(.30), 1. if t > .55 else .3, A((.3, .3), (.6, 1.)))
    else:
        up = A((1.76, 0), (2.25, 0), (2.5, 1.), (3.5, 1.), (3.95, .45), (4.45, 0)); toc = A((5.95, 0), (6.35, 1.), (7.0, 1.), (7.3, .62), (8.7, .62), (8.95, 0), (9.28, 0), (9.44, 1.25)); hp = 1. if (3.4 < t < 5.9 or t > 6.9) else .3; lick = 1. if t > 9.42 else 0.
        dog.pose(-.42 * up - .95 * toc + .05 * w(t * 3) * (1 - lick) + jit(), -.42 * up + .02 + .10 * A((6.9, 0), (7.3, 1), (8.7, 1), (8.95, 0)) + jit(), -.10 * A((4.3, 0), (4.6, 1), (5.2, 0)) + .16 * lick + jit(), .95 * w(t * 15) * (t > 3.3), max(blink(2.9, 5.6, 8.6), 0.), hp, A((1.76, .2), (2.3, 1.), (3.4, .4), (6.1, 1.), (7.2, .3)))
        ln = A((9.28, 0), (9.44, 1.)); dog.up.rotation_euler = (0, -.07 * ln, 0); dog.root.location.x = DX - .52 * ln
        if lick: dog.ton.scale = (1.5, 1.6, 1.75); dog.ton.rotation_euler = (1.25, 0, 0); dog.ton.location = (0, -1.66, -.40)
        else: dog.ton.scale = (1, 1, 1); dog.ton.rotation_euler = (.35, 0, 0); dog.ton.location = (0, -1.44, -.62)
    if sh == 1:
        # --- the man walks in, only the jumper is seen, then he sits down behind the dog
        x = -7.4 * (1 - seg(t, 1.84, 3.475)) ** 1.15; st = w((t - 1.84) * math.pi / .545) * (1.84 < t < 3.475); z = lerp(3.05, 1.55, A((3.45, 0), (3.92, 1.), (4.0, 1.05), (4.12, 1.))) + .10 * abs(st); y = 2.2; g = A((5.15, 0), (5.7, 1.), (6.35, 1.), (6.75, 0)); p.root.location = (x, y, z); lookd = A((3.98, 0), (4.12, 1.), (4.42, 1.), (4.62, 0)); lc = A((6.5, 0), (6.75, 1), (7.75, 1), (8.1, 0)); smile = A((3.6, .6), (4.0, 1.1), (6., .8), (7.3, 1.25)); arc_ = (4.68 < t < 5.1) or t > 9.1
        p.pose(.04 + .22 * g + .06 * lc, -.30 * g + .03 * st, 0, .55 * lookd - .75 * g - .42 * lc + jit(), .30 * lookd + .30 * g + .26 * lc + jit(), .06 * w(t * 1.5) - .08 * lc + jit(.005), .004 * w(t * 2)); p.face(smile, .3, 0, (.6 * lookd - .7 * g - .5 * lc, -.8 * max(lookd, g, lc)), blink(3.95, 6.6, 8.3), .52); bpy.context.view_layer.update()
        # --- the cat comes in from the left like a figurine and is put down
        cz = A((5.9, 3.6), (6.5, 4.0), (6.95, 1.5), (7.2, 0.)); cx = A((5.9, -6.6), (6.55, -2.6), (7.0, KX)); cat.root.location = (cx, -1.55, cz); held = t < 7.28; rock = .05 * w(t * 9) * held; cat.root.rotation_euler = (0, rock, A((5.9, .35), (7.0, 0)))
        ck = A((8.05, 0), (8.6, 1.), (8.95, 1.), (9.25, 0)); wet = t > 9.42; cat.pose(.85 * ck + (-.16 if wet else 0) + jit(.005), .02 + .05 * ck + jit(.005), (-.13 if wet else 0) + jit(.004), A((5.9, .10), (7.1, .10), (7.45, .62)), A((7.8, 0), (8.05, 1.), (8.95, 1.), (9.2, 0)), 1. if wet else A((5.9, .7), (7.2, .7), (7.6, .25)), 1. if wet else blink(7.7) , .5 + .5 * w(t * 4.) * (t > 7.4), 1., A((6.0, 0), (6.2, .5), (6.55, 1.), (7.0, 1.), (7.2, .3), (7.3, 0)))
        # --- hands: on the knees, one round the dog, then both with the cat
        kn = [Vector((x - 1.55, -.35, z + .75)), Vector((x + 1.75, -.25, z + .85))]; rest = [Vector((x - 2.15, 1.2 + .5 * st, z + 1.05)), Vector((x + 2.15, 1.2 - .5 * st, z + 1.05))]; sit = A((3.45, 0), (3.95, 1.)); ho = A((5.15, 0), (5.7, 1.)) * (1 - A((7.28, 0), (7.72, 1.))); L = []
        for i, sx in enumerate((-1, 1)):
            q = rest[i].lerp(kn[i], sit); hold = Vector((cx + sx * 1.18, -1.45, cz + 1.95)) if t > 5.86 else Vector((-6.2 + sx * .6, .2, 4.2)); q = q.lerp(hold, ho); L.append(q)
            a = p.world((sx * p.hips * .60, -.02, p.tall - 1.02)); e_ = (a + q) / 2 + Vector((sx * lerp(.75, .55, ho), .10, lerp(-.45, -.35, ho))); d = (q - a).normalized(); sleeve(i, [tuple(a - Vector((sx * .35, 0, -.10))), tuple(a + Vector((sx * .30, -.05, -.20))), tuple(e_), tuple(q - (q - e_).normalized() * .42)]); m = p.mits[i]; m.location = q; m.rotation_euler = (.35 + .8 * sit, sx * -.35, sx * .25)
        for i, sx in enumerate((-1, 1)):
            step = .95 * w((t - 1.84) * math.pi / .545 + (0 if sx > 0 else math.pi)) * (1.84 < t < 3.475); fz = .36; ky = lerp(y - .1 - step * .5, y - 2.1, sit); p.legs[i].at((x + sx * .85, y, z + .4), (x + sx * lerp(.95, 1.45, sit), ky, lerp(2.2, 1.75, sit)), (x + sx * lerp(.98, 1.6, sit), lerp(y - .1 - step, y - 2.35, sit), 1.1), (x + sx * lerp(.98, 1.62, sit), lerp(y - step, y - 2.3, sit), fz)); p.shoes[i].location = (x + sx * lerp(1., 1.66, sit), lerp(y - .42 - step, y - 2.75, sit), .42); p.shoes[i].rotation_euler = (0, 0, sx * .12)
        for (e, sx, y_), ld, a in zip(p.eyes, p.lids, p.arc):
            s_ = arc_ or e.scale.z < .62; hide(e, s_); hide(ld, True); hide(a.o, not s_); r_ = p.r; up_ = .13 if arc_ else -.03; f = lambda x_, z_: (x_, -math.sqrt(max(.01, 1 - (x_ / r_) ** 2 - (z_ / r_ / 1.04) ** 2)) * r_ * .93 - .035, z_); a.at(f(sx * .62 - .24, .27), f(sx * .62 - .09, .27 + up_), f(sx * .62 + .09, .27 + up_), f(sx * .62 + .24, .27))
    if sh == 0: cam.at((.35, -14.6 + .5 * seg(t, 0, 1.7), 4.0), (.0, -1.5, 3.05), 27, focus=(0, -2.6, 3.4), fstop=.9)
    else: cam.at((.05, -24.6 + .9 * seg(t, 1.76, 9.9), 6.1), (.05, 0, 5.15), 28.5, focus=(0, -1.9, 4.2), fstop=1.25)
