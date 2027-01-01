"""Stop-motion clay film: three thin layers are warmer than one thick one. The warm air slips out through a single jumper; between three layers it stays and the wind stays outside. The cat wears three as well and tips over. No words. Unit 10 cm."""
from clay import *
from yarn import knit
from s_velvet import hairs
import s_bench as B, s_wash as W, s_trio as TR, s_parcel as PA, s_tennis as TN
from s_quiet import Yarn
FPS = 12.5; DUR = 13.4; SPP = 28; S = {}; CUTS = (0., 2.88, 5.84, 9.6); TAU = 2 * math.pi; hide = W.hide; XC = 80.; XS = -2.98; LX = (-1.78, .12, 2.35); LT = (6.24, 6.80, 7.36); GAP = ((-2.72, -2.38), (-1.20, -.76), (1.02, 1.92))
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def drop(t, t0): u = (t - t0 + .42) / .42; return 15. * (1 - u) ** 2 if 0 <= u < 1 else (15. if u < 0 else -.35 * math.exp(-(t - t0) * 7) * math.sin((t - t0) * 20))
def huemat(col, name, rough=.45):
    """clay whose colour is set on each object"""
    m = claymat(col, rough, .3, .12, name); n, l, b = nodes(m); o = N(n, "ObjectInfo"); h = [q for q in n if q.type == "HUE_SAT"][0]; l.new(o.outputs["Color"], h.inputs["Color"]); return m
def scene():
    W.scene(); dog = W.S["dog"]; keep = {dog.root, *dog.root.children_recursive}
    for q in list(D.objects):
        if q.type != "CAMERA": D.objects.remove(q)
    S["cam"] = W.S["cam"]; B.scene(); fl = {f[0] for f in B.S["fl"]}
    for q in list(D.objects):
        if q in fl or q == S["cam"].o: continue
        if q.type in ("LIGHT", "CAMERA") or not (q.name.startswith("ground") or q.location.y > 30): D.objects.remove(q)
    for x in D.materials:
        if x.name.startswith("window"): x.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.5
    bpy.context.scene.camera = S["cam"].o; rng = np.random.default_rng(15); bpy.context.scene.render.use_motion_blur = False; world("studio", .55, rot=1.2, tint=(1., .93, .90), bg=hexc("#f0b3a4")); gm = [q for q in D.objects if q.name.startswith("ground")][0]; c = TN.np.empty(len(gm.data.vertices) * 3); gm.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); c[:, 2] = np.where(c[:, 1] < 12, .06 * np.sin(c[:, 0] * .9) * np.cos(c[:, 1] * .7) + .04 * np.sin(c[:, 0] * 2.3 + c[:, 1]) - .06, c[:, 2]); setv(gm.data, c); S["set"] = [gm] + [q for q in D.objects if q.location.y > 30]
    sn = claymat("#fbf7fa", .7, .35, .28, "snowc"); gr = claymat("#2f6b4f", .8, .5, .03, "fir"); tk = claymat("#5a3a2a", .7, .4, .02, "trunk")
    for x, y, s_ in ((-7.4, 11, 1.1), (7.6, 10, 1.2)):
        S["set"].append(put(lathe([(0, 0), (.55 * s_, 0), (.45 * s_, 3), (0, 3)], 24), tk, None, (x, y, 0)))
        for i in range(4): r = (2.9 - .62 * i) * s_; z = (1.7 + 1.9 * i) * s_; S["set"].append(put(kneaded(lathe([(0, 2.7 * s_), (r * .45, 1.3 * s_), (r, 0), (r * .8, -.12), (0, .2)], 48), .10, 1.3, i), gr, None, (x, y, z))); S["set"].append(put(kneaded(lathe([(0, 2.8 * s_), (r * .40, 1.55 * s_), (r * .60, .95 * s_), (r * .5, .95 * s_), (0, 2.2 * s_)], 40), .10, 2., i), sn, None, (x, y, z)))
    # the girl: a thin mustard jumper first, later a green down jacket, a hat and a scarf
    p = S["p"] = Person(-2.15, 2.95, SKIN["zane"], "#e2a438", scale=1., seed=1.2, hips=1.95, tall=5.6); p.root.location.y = 1.6; h = p.head(1.66, eye=.18, nose=(.24, .33, .24)); PA.bob(p, claymat("#4a2a20", .5, .5, .03, "hair")); p.arc = [Limb(.052, p.browm, 4, [.6, 1.1, 1.1, .6], h) for _ in (0, 1)]; sk = p.sk; S["blush"] = [put(ball(.27, .05, .21, 28, "bl", .02), claymat("#dd6a5c", .55, .3, .25, "blush"), h, (sx * .92, -1.24, -.30), (0, 0, sx * .62)) for sx in (-1, 1)]; S["cold"] = put(ball(.255, .345, .255, 36, "nose2", .03), claymat("#e8604f", .45, .3, .25, "nosered"), h, (0, -1.66 * .97, -.12)); rb = claymat("#c98a24", .8, .6, .05, "rib"); S["thin"] = [put(kneaded(lathe([(.72, -.25), (.98, -.26), (1.06, 0), (.96, .24), (.72, .24)], 48), .03, 2.), rb, p.up, (0, 0, p.tall - .05))]
    p.mits = [p.mitten(0, sk, .54), p.mitten(1, sk, .54)]; p.cuff = [put(kneaded(lathe([(.44, -.22), (.60, -.25), (.67, 0), (.61, .24), (.44, .22)], 40), .04, 2., i), rb) for i in (0, 1)]; gp = S["gp"] = claymat("#1f8a78", .34, .35, .05, "nylon"); dk = claymat("#0f4a42", .5, .3, 0, "zipm"); S["pc"] = [put(kneaded(lathe([(.44, -.26), (.66, -.28), (.76, 0), (.66, .26), (.44, .24)], 40), .04, 2., i), gp) for i in (0, 1)]; S["W"] = TN.Worn(p, gp, dk); jn = claymat("#4a5f94", .7, .5, .02, "jeans"); p.legs = [Limb(.74, jn, 4, [1.15, 1.05, .95, .9]) for _ in (0, 1)]; bo = claymat("#7a3b2a", .5, .4, .02, "bootl"); p.shoes = [put(ball(.70, 1.08, .58, 44, "bt", .04, i), bo) for i in (0, 1)]
    rd, wt = claymat("#cf3f37", .72, .25, .05, "wool"), claymat("#f6ecdc", .72, .25, .05, "wool2"); HA = lambda v: float(np.interp(v, (0, .15, .35, .6, .82, 1.), (2.02, 2.05, 2.0, 1.70, 1.12, .40))); hk = knit(lambda v: (0, .20, .62 + 2.0 * v), HA, lambda v: HA(v) * .94, lambda v: (1, 0, 0), lambda v: (0, .98, -.14 * (1 - v)), 60, 27, lambda i, j: 1 if j in (5, 9, 10, 14) else 0, [rd, wt], lambda j: j < 5, dep=.075, p=2.1, close=(False, True)); hh = obj("hat", hk, None, 180); hh.parent = h; S["warm"] = [hh] + [put(ball(.20, .20, .30, 14, "pom", .05, i), wt, h, tuple(Vector((0, .20, 2.90)) + v * .32), tuple(v.to_track_quat("Z", "Y").to_euler())) for i, v in enumerate(Vector(rng.normal(0, 1, 3)).normalized() for _ in range(40))]; sc = claymat("#f4c343", .78, .55, .05, "shawl"); sh = [Limb(.40, sc, 6, None, p.neck) for _ in (0, 1)]; [q.at((-1.45, -.30, -.10 + k * .32), (-.85, -1.40, -.32 + k * .32), (.85, -1.40, -.36 + k * .32), (1.50, -.25, -.12 + k * .32), (.5, 1.05, .05 + k * .32), (-.7, 1.05, .05 + k * .32)) for k, q in enumerate(sh)]; S["warm"] += [q.o for q in sh]; S["cap"] = [q for q in h.children if q.type == "CURVE" and q.data.materials and q.data.materials[0].name.startswith("hair") and q.data.bevel_depth > .3 and max(a.co[2] for a in q.data.splines[0].points) > 1.5]
    S["who"] = [p.root, *[a.o for a in p.arms], *p.mits, *p.cuff, *[l.o for l in p.legs], *p.shoes, *S["pc"], *S["W"].a[0], *S["W"].a[1]]
    # the cat, its own jumper, one more, a down vest; the sledge with the name
    c_ = S["cat"] = TR.Cat(claymat("#e08a35", .75, .55, .06, "cfur"), claymat("#a9551c", .75, .5, .04, "cdark"), claymat("#f7ead8", .75, .5, .08, "ccream"), [rd, wt, sc]); w2 = S["w2"] = node(c_.up, (0, 0, .10)); w2.scale = (1.22, 1.22, .90); bl = claymat("#3f6fc0", .72, .25, .05, "woolb"); mp = {rd.name: bl, wt.name: wt, sc.name: wt}
    for q in c_.wear.children: me = q.data.copy(); [me.materials.__setitem__(i, mp[x.name]) for i, x in enumerate(me.materials)]; o = obj("k2", me, None, 180); o.parent = w2; o.location = q.location; o.rotation_euler = q.rotation_euler
    S["vest"] = [put(kneaded(lathe([(.6, -.34)] + [(R + .44 * math.cos(a), .42 * math.sin(a)) for a in np.linspace(-1.35, 1.35, 11)] + [(.6, .34)], 64), .05, 1.4, i), gp, c_.up, (0, -.14, 1.12 + i * .58)) for i, R in enumerate((1.18, 1.10, .84))]; S["cw"] = [c_.wear, w2, *S["vest"]]
    wd, wd2 = claymat("#c98a4c", .5, .35, .02, "sled"), claymat("#b2743b", .5, .35, .02, "sled2"); L = S["sled"] = node(); [put(kneaded(box(6.6, .62, .22, .08, 3), .02, .9, i), wd, L, (0, -.95 + i * .72, 1.02)) for i in range(4)]; put(kneaded(box(6.2, .16, .74, .07, 3), .015, .9, 5.), wd2, L, (0, -1.34, .66)); [Limb(.15, grime(mat("steel", (.72, .73, .75), .28, 1.), 4., .05) if "st" not in S else S["st"], 6, None, L).at((3.0, y, .18), (.8, y, .14), (-1.6, y, .14), (-3.2, y, .18), (-4.0, y, .62), (-3.7, y, 1.22)) for y in (-1.05, 1.25)]; decal("logo", lambda u, v: (.2 - .95 + 1.9 * u, -1.432 + 0 * u, .66 + (v - .5) * .482), hexc("#4a2410"), .7, 0, 44, 12, L)
    wn = S["wind"] = claymat("#eaf3ff", .5, .3, .20, "windm"); S["gust"] = [Yarn(.085, wn, 70) for _ in range(9)]; S["puff"] = [put(kneaded(ball(r_, r_, r_ * .8, 20, "pf", .2, i), .05, 4.), sn) for i, r_ in enumerate(rng.uniform(.10, .26, 14))]
    # --- cut through the clothes: skin on the left, the wind from the right
    G = S["mac"] = []; G.append(put(box(70, .4, 60, 0), claymat("#bccbea", .78, .35, .03, "backm"), None, (XC, 9, 0))); G.append(put(kneaded(kneaded(box(4.0, 7.0, 20., 1.0, 6), .10, .7), .03, 2.2), sk, None, (XC + XS - 2.0, 1.0, 0))); ON = S["one"] = []; my = claymat("#e2a438", .75, .5, .06, "yarn1")
    def thread(r_, m, x, z, lst, y0=-2.2, y1=4.): a = .10 * rng.normal(); n_ = 15; P = [(XC + x + .05 * math.sin(k * 1.1 + z * 3), y0 + (y1 - y0) * k / (n_ - 1), z + a * (k / n_ - .2) + .04 * math.cos(k * 1.3 + x)) for k in range(n_)]; q = tube(P, r_, "th", False, 10, m); lst.append(q); e = put(ball(r_, r_ * .5, r_, 24, "the", .04), m, None, (P[0][0], P[0][1], P[0][2])); lst.append(e)
    for i in range(13):
        for j, x in enumerate((-.78, 0, .78)): thread(.40, my, x, -8.4 + i * 1.42 + (j % 2) * .71, ON)
    for s_ in (-1, 1): ON.append(tube([(XC + s_ * 1.02 * math.sin((z + 8.4) / 1.42 * math.pi + .5), -1.35 + .12 * s_, z) for z in np.linspace(-9, 9, 240)], .17, "wv", False, 8, my))
    G += ON; S["lay"] = []; cb = claymat("#f8efdf", .70, .4, .10, "base"); fc = claymat("#35a58c", .85, .5, .06, "fleece"); A_ = []
    for i in range(44): [thread(.17, cb, LX[0] + x, -9.2 + i * .42 + (.21 if x > 0 else 0), A_) for x in (-.17, .17)]
    S["lay"].append(A_); A_ = [put(kneaded(box(.34, 6.2, 19., .12, 3), .03, 2.), fc, None, (XC + LX[1], .9, 0))]; n_ = 9000; side = rng.choice((-1, 1), n_); P0 = np.stack([XC + LX[1] + side * .15, rng.uniform(-2.2, .6, n_), rng.uniform(-9, 9, n_)], 1); dr = np.stack([side * 1., rng.normal(0, .5, n_), rng.normal(0, .5, n_)], 1); cu = rng.normal(0, 1, (n_, 3)); s_ = np.linspace(0, 1, 6)[None, :, None]; P = P0[:, None] + dr[:, None] * s_ * .46 + cu[:, None] * np.sin(s_ * 4.5) * .10; P[..., 0] = np.where(side[:, None] > 0, np.minimum(P[..., 0], XC + LX[1] + .74), np.maximum(P[..., 0], XC + LX[1] - .74)); A_.append(hairs("pile", P, .030, .016, mat("pilem", "#3fb096", .7, 0, Sheen_Weight=.5))); S["lay"].append(A_)
    S["lay"].append([put(kneaded(box(.46, 6.4, 19., .16, 4), .03, 1.1, 2.), claymat("#d8433a", .26, .3, .04, "shell"), None, (XC + LX[2], .9, 0))]); G += [q for a in S["lay"] for q in a]
    bm_ = huemat("#f0801f", "airm", .42); S["air"] = []; me = [ball(.235, .235, .235, 28, "air", .05, i) for i in range(4)]; [m_.materials.append(bm_) for m_ in me]
    for i in range(54): o = obj("air", me[i % 4], None, 180); S["air"].append((o, rng.random(), rng.uniform(-6.4, 6.4), rng.uniform(-1.9, -.2), i % 3, rng.uniform(0, TAU), rng.uniform(.8, 1.25))); G.append(o)
    S["blow"] = [Yarn(.13, wn, 90) for _ in range(8)]; G += [q.o for q in S["blow"]]; S["ml"] = [area((XC - 11, -16, 13), (XC, 0, 0), 8, 3300, (1., .94, .86)), area((XC + 13, -12, 3), (XC, 0, 0), 9, 1600, (.88, .94, 1.)), area((XC, -12, -9), (XC, 0, 0), 6, 500, (1., .97, .95))]
    S["key"] = [area((-14, -17, 18), (0, 0, 5), 9, 3900, (1., .90, .80)), area((14, -13, 10), (0, 0, 5), 10, 1900, (.86, .88, 1.)), area((2, 13, 19), (0, 2, 7), 9, 2300, (1., .92, .92))]
def frame(t):
    t = math.floor(t * FPS + 1e-4) / FPS; A = lambda *q: keys(t, *q); w = math.sin; rn = np.random.default_rng(int(round(t * FPS)) + 17); jit = lambda a=.008: float(rn.uniform(-a, a)); k = max(i for i, c in enumerate(CUTS) if t >= c - 1e-4); p, cat, cam = S["p"], S["cat"], S["cam"]; blink = lambda *q: max([0.] + [1. - abs(t - x) / .10 for x in q if abs(t - x) < .10])
    mac = k in (1, 2); [setattr(q, "hide_render", not mac) for q in S["mac"] + S["ml"]]; [hide(q, mac) for q in S["who"]]; [setattr(q, "hide_render", mac) for q in S["set"] + S["key"]]; [setattr(f[0], "hide_render", mac) for f in B.S["fl"]]; hide(cat.root, mac); hide(S["sled"], mac); [setattr(y.o, "hide_render", k != 0) for y in S["gust"]]; [setattr(q, "hide_render", True) for q in S["puff"]]
    if mac:
        one = k == 1; [setattr(q, "hide_render", not one) for q in S["one"]]
        for i, L in enumerate(S["lay"]):
            dz = drop(t, LT[i])
            for q in L:
                if "z0" not in q: q["z0"] = q.location.z
                q.hide_render = one or dz > 14.9; q.location.z = q["z0"] + dz
        hot, cool = np.array((*hexc("#f0761a"), 1.)), np.array((*hexc("#a9c4ee"), 1.))
        for o, u0, z0, y0, g, ph, v in S["air"]:
            u = (u0 + (t - 2.88) * .30 * v) % 1.; x = lerp(XS - .2, 5.0, u); wob = .22 * w(t * 3.1 * v + ph); fx, fz = x, z0 + wob + 1.2 * u; c = float(ss((x - .2) / 2.2)); s_ = float(min(1, u / .06)) * (1 - float(ss((u - .86) / .14)))
            if one: squeeze = math.exp(-(x / 1.0) ** 2); o.scale = (s_ * (1 + .25 * squeeze), s_, s_ * (1 - .25 * squeeze))
            else:
                b = float(ss((t - LT[g] - .02) / .5)); lo, hi = GAP[g]; gx = (lo + hi) / 2 + (hi - lo) / 2 * w(t * 2.3 * v + ph); gz = (z0 + .55 * w(t * 1.4 * v + ph * 1.7) + 7) % 13.4 - 6.7; fx, fz = lerp(fx, gx, b), lerp(fz, gz, b); c = c * (1 - b); s_ = lerp(s_, .98, b); o.scale = (s_, s_, s_)
            o.location = (XC + fx, y0 - .25, fz); o.color = tuple(hot * (1 - c) + cool * c)
        for j, Y in enumerate(S["blow"]):
            zj = -6.2 + j * 1.75; b = 0. if one else float(ss((t - LT[2] + .06) / .30)); s_ = np.linspace(0, 1, 90); x0 = 6.5; xe = -2.2 if one else lerp(-.9 if t > LT[1] else -2.2, 3.05, b); X = x0 + (xe - x0) * s_; Z = zj + (.30 + .1 * w(j)) * np.sin(X * 1.5 + t * 7.5 + j * 1.9) * np.clip(s_ * 4, 0, 1) + .25 * w(t * 2 + j); up = 1; f = np.clip((s_ - .52) / .48, 0, 1); Xb = x0 + (3.15 - x0) * np.sin(np.clip(s_ / .62, 0, 1) * math.pi / 2); Xb = Xb + .55 * f ** 2 + .07 * np.sin(s_ * 18 - t * 9); Zb = zj + .26 * np.sin(X * 1.5 + t * 7.5 + j) * (1 - f) + up * 1.35 * f ** 1.2; X = X * (1 - b) + Xb * b; Z = Z * (1 - b) + Zb * b; Y.at(np.stack([XC + X, -1.9 + .12 * np.sin(s_ * 9 + j), Z], 1))
        d = seg(t, 2.88, 5.84) if one else seg(t, 5.84, 9.6); cam.at((XC + 1.1 - .5 * d, -28.2 + 1.0 * d, .8), (XC + .34, 0, 0), 28, focus=(XC, -1.8, 0), fstop=1.3); return
    x, y = -2.15, 1.6; p.root.location = (x, y, 2.95); cold = k == 0; [setattr(q, "hide_render", cold) for q in S["W"].all + S["pc"] + S["warm"]]; [setattr(q, "hide_render", not cold) for q in S["thin"] + p.cuff + [S["cold"]]]; [setattr(q, "hide_render", not cold) for q in S["cap"]]; lid = joy = False; S["sled"].location = (2.0, -1.1, 0)
    for f, fx, fy, z0, v, p_ in B.S["fl"]:
        sp = 6.5 if cold else .4; f.location = ((fx * .8 - sp * t + p_ * 3 + 10) % 20 - 10 + .5 * w(t * .8 + p_), fy, (z0 - t * v * 1.1) % 22 - .2)
    if cold:
        sh = .05 * w(t * 46); p.pose(.10, sh * .5, 0, .10 * w(t * 2) + sh, .16 + jit(), sh * .6, .004 * w(t * 5)); p.face(A((0, -.1), (1.2, -.7)), A((0, .1), (1.2, .4)), .8, (.25, -.1), blink(.7, 1.9), .30 + .04 * w(t * 46)); hs = [Vector((x - .05 + sh, y - 2.35, 6.05 + .05 * w(t * 9))), Vector((x + .15 + sh, y - 2.70, 5.45 + .05 * w(t * 9 + 1)))]; ho = 1.7; rot = [(.2, .9, .2), (.2, -.9, -.2)]; cat.root.location = (3.5, -1.1, 1.13); cat.root.rotation_euler = (0, 0, 0); cat.root.scale = (.92,) * 3; cat.pose(-.2 + sh * 1.2, .10 + jit(), sh, .62, 0., 1., blink(1.3), .2, 1., 0.); [hide(q, True) for q in S["cw"]]
        for j, Y in enumerate(S["gust"]):
            s_ = np.linspace(0, 1, 70); L_ = 7.5; u = ((t * .62 + j * .37) % 1.35) / 1.35; x0 = 8.5 - 24 * u; X = x0 + L_ * s_; zc = (11.6, 3.4, 7.4, 1.9, 11.4, 5.4, 8.9, 4.4, 13.2)[j]; yy = (-3.2, -3.4, 4.2, -3.6, 3.6, -3.3, 4.6, 3.8, -3.0)[j]; Y.at(np.stack([X, yy + 0 * s_, zc + .42 * np.sin(X * .95 + t * 3 + j) * (.35 + .65 * np.sin(s_ * math.pi))], 1))
        d = seg(t, 0, 2.88); cam.at((.45, -36.0 + 1.3 * d, 8.9), (.30, 0, 6.9), 28, focus=(-.5, -.4, 6.), fstop=1.2)
    else:
        T0 = 9.6; tip = 0. if t < 11.52 else min(1., ((t - 11.52) / .46) ** 2.2); bn = math.exp(-max(0, t - 11.98) * 6) * abs(w((t - 11.98) * 13)) * (t > 11.98); rock = .07 * w((t - 10.3) * 7) * float(ss((t - 10.3) / 1.0)) * (t < 11.52); ang = -(1.36 * tip - .20 * bn) + rock; jo = t > 12.3; p.pose(.04, .02 * w(t * 2), 0, A((T0, .05), (10.5, .45), (12.9, .55)) + jit(), A((T0, .02), (10.6, .14), (11.9, .30)) + jit(), .05 * w(t * 2.2) + jit(.006), .004 * w(t * 2)); p.face(A((T0, 1.2), (11.5, 1.1), (11.75, -.1), (12.2, .2), (12.4, 1.3)), A((11.5, .1), (11.75, 1.2)), 0, (A((T0, 0), (10.5, .6)), A((T0, 0), (10.5, -.5))), blink(10.2), .48); joy = lid = jo; hs = [Vector((x - 3.0, y - .9, 5.0 + .05 * w(t * 3))), Vector((x + 2.75, y - 1.3, lerp(4.9, 5.8, float(ss((t - 11.6) / .3)))))]; ho = .9; rot = [(.35, .25, .25), (.35, -.25, -.25)]
        [hide(q, False) for q in S["cw"]]; cat.root.scale = (.92,) * 3; pv = Vector((3.5 - 1.15, -1.1, 1.13)); R = Matrix.Rotation(ang, 3, "Y"); base = Vector((3.55, -1.1, 1.13)); cat.root.location = pv + R @ (base - pv) if ang < 0 else base; cat.root.rotation_euler = (0, ang, 0); cat.pose(.05 + jit(.004), .04 + jit(.004), -.10 * rock * 10 * .3 + jit(.004), .48, -.4 if tip > .5 else 0., .15 + .6 * (11.5 < t < 12.1), blink(10.9, 12.8), .5, 1., 0.); S["W"].set(1.)
        for i, q in enumerate(S["puff"]): u = (t - 11.96) / .7; q.hide_render = not 0 < u < 1; a = i / 14 * math.pi; q.location = (.4 + math.cos(a) * (1.2 + 2.2 * u), -2.4 - .6 * w(i * 2.), .6 + math.sin(a) * 1.9 * math.sin(math.pi * min(1, u * .9)) ); q.scale = (1 - .8 * u,) * 3 if 0 < u < 1 else (1, 1, 1)
        d = seg(t, 9.6, 13.4); cam.at((.45, -36.0 + 1.9 * d, 8.9), (.30, 0, 6.9 - .2 * d), 28, focus=(.5, -.8, 5.), fstop=1.3)
    X, Y, z = p.root.location; mt = p.co if cold else S["gp"]; bpy.context.view_layer.update()
    for i, h_ in enumerate(hs):
        m_ = p.arms[i].c.materials
        if m_[0] != mt: m_[0] = mt
        p.arm(i, h_, ho); p.mits[i].location = h_; p.mits[i].rotation_euler = rot[i]
    for i, sx in enumerate((-1, 1)): p.legs[i].at((X + sx * .85, Y, z + .4), (X + sx * .95, Y - .1, 2.2), (X + sx * .98, Y - .1, 1.2), (X + sx * .98, Y, .35)); p.shoes[i].location = (X + sx * 1.0, Y - .42, .48); p.shoes[i].rotation_euler = (0, 0, sx * .12)
    for (e, sx, y_), ld, a in zip(p.eyes, p.lids, p.arc):
        hide(e, lid); hide(ld, True); hide(a.o, not lid); r_ = p.r; f = lambda x_, z_: (x_, -math.sqrt(max(.01, 1 - (x_ / r_) ** 2 - (z_ / r_ / 1.04) ** 2)) * r_ * .93 - .035, z_); a.at(f(sx * .62 - .24, .27), f(sx * .62 - .09, .40), f(sx * .62 + .09, .40), f(sx * .62 + .24, .27))
    bpy.context.view_layer.update()
    for i in (0, 1):
        q = p.arms[i].s.points; a, b = Vector(q[-7].co[:3]), Vector(q[-2].co[:3])
        for c_ in (p.cuff[i], S["pc"][i]): c_.location = a.lerp(b, .55); c_.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    if not cold: S["W"].set(1.)
