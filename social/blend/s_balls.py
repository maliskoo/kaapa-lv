"""Stop-motion clay film: a washed down jacket is flat, the wet down sticks together in lumps. In the dryer three tennis balls knock the lumps apart, the jacket comes out like a cloud, and the dog gets a ball. No words. Unit 10 cm."""
from clay import *
from s_perfume import clear
from s_velvet import hairs, move
import s_wash as W, s_parcel as PA
FPS = 12.5; DUR = 13.4; SPP = 28; S = {}; CUTS = (0., 2.88, 6.24, 9.44); TAU = 2 * math.pi; hide = W.hide; XC = 80.; MX, MY = W.MX, W.MY
HIT = (3.92, 4.56, 5.20)
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def unit(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
def tennis(r, rng, parent=None, fuzz=2600):
    """a tennis ball: felt, the white seam, the name"""
    e = node(parent); fe = S.setdefault("felt", claymat("#cfe03a", .95, .3, .10, "felt")); put(ball(r, r, r, 72, "tball", .006), fe, e); t = np.linspace(0, TAU, 160, endpoint=False); a, b = .75, .25; c = 2 * math.sqrt(a * b); P = np.stack([a * np.cos(t) + b * np.cos(3 * t), a * np.sin(t) - b * np.sin(3 * t), c * np.sin(2 * t)], 1); Q = Matrix.Rotation(.62, 3, "X") @ Matrix.Rotation(.5, 3, "Z"); P = np.array([Q @ Vector(p) for p in P]) * r * 1.004; q = tube([tuple(p) for p in P], r * .042, "seam", True, 6, S.setdefault("seam", claymat("#f7f4ea", .8, .3, .05, "seam"))); q.parent = e
    v = unit(rng.normal(0, 1, (fuzz, 3))); far = np.array([np.min(np.linalg.norm(P - x * r, axis=1)) for x in v]) > r * .07; L = lambda x: np.abs(np.arctan2(x[:, 0], -x[:, 1])) < .62; nolog = ~(L(v) & (np.abs(v[:, 2]) < .19) & (v[:, 1] < 0)); v = v[far & nolog]; T = unit(np.cross(v, rng.normal(0, 1, v.shape))); s_ = np.linspace(0, 1, 4)[None, :, None]; hr = hairs("fuzz", v[:, None] * (r * .99 + r * .045 * s_) + T[:, None] * r * .06 * s_ ** 2, r * .006, r * .002, S.setdefault("fz", mat("fz", (.70, .80, .10), .8, 0, Sheen_Weight=.4))); hr.parent = e
    lw = 1.16; decal("logo", lambda u, w: (r * 1.012 * np.sin((u - .5) * lw) * np.cos((w - .5) * lw * .254), -r * 1.012 * np.cos((u - .5) * lw) * np.cos((w - .5) * lw * .254), r * 1.012 * np.sin((w - .5) * lw * .254)), hexc("#14264a"), .6, 0, 40, 12, e); return e
class Puffer:
    """a quilted jacket held up by its shoulders; z = 0 at the shoulders. puff: 0 wet and flat, 1 like a cloud"""
    def __init__(s, m, dark, rng):
        s.e = node(); s.b = []; s.a = []; s.l = []; s.m = m
        for i in range(6): s.b.append(put(kneaded(box(4.1, 1.0, .92, .40, 6), .04, 1.3, i * 1.3), m, s.e))
        s.col = put(kneaded(lathe([(.62, -.22), (.95, -.26), (1.10, 0), (.98, .26), (.66, .24)], 48), .03, 2.), m, s.e)
        for sx in (-1, 1): s.a.append([put(kneaded(ball(.62, .62, .46, 40, "sl", .05, i + sx), .03, 2., i), m, s.e) for i in range(6)])
        for i in range(17): s.l.append((put(kneaded(ball(rng.uniform(.26, .50), .26, rng.uniform(.20, .30), 36, "lp", .10, i), .03, 4.), m, s.e), rng.uniform(-1.75, 1.75), int(rng.integers(0, 6)), rng.uniform(-.08, .05)))
        s.zip = put(box(.13, .10, 5.0, .03, 2), dark, s.e); s.pull = put(kneaded(box(.20, .08, .42, .04, 3), .01, 2.), mat("zp", (.82, .83, .84), .22, 1.), s.e)
    def set(s, puff, t=0., sway=0.):
        d = lerp(.30, 1.75, puff); hgt = lerp(.98, 1.06, puff)
        for i, q in enumerate(s.b): w_ = (1.02, 1.0, .98, .98, 1.0, 1.02)[i] * lerp(.94, 1.10, puff); q.scale = (w_, d, lerp(.86, 1.16, puff)); q.location = (sway * i * .05, 0, -.42 - i * .80); q.rotation_euler = (0, .015 * math.sin(i * 2.1) * (1 - puff), 0)
        s.col.location = (0, 0, .12); s.col.scale = (lerp(.9, 1.06, puff), lerp(.45, 1.05, puff), lerp(.9, 1.3, puff))
        for sx, A in zip((-1, 1), s.a):
            for i, q in enumerate(A): f = i / 5; q.location = (sx * (2.02 + lerp(.35, 1.0, puff) * math.sin(f * 1.5)) + sway * f * .3, 0, -.52 - lerp(3.75, 3.3, puff) * f); q.scale = (lerp(.72, 1.18, puff), lerp(.36, 1.18, puff), lerp(1.05, 1.0, puff)); q.rotation_euler = (0, -sx * lerp(.10, .30, puff) * (1 - f), 0)
        for q, x, i, dz in s.l: q.hide_render = puff > .5; q.location = (x + sway * i * .05, -.04 - .5 * d * .42, -.60 - i * .80 + dz)
        s.zip.location = (sway * .12, -.5 * d * 1.0 - .02, -2.45); s.pull.location = (sway * .1, -.5 * d - .08, -.35)
class Worn:
    """the same jacket on her: rings round the body, round pillows along the arms"""
    def __init__(s, p, m, dark):
        s.p = p; s.r = []; s.a = [[put(kneaded(ball(.80, .80, .52, 40, "sl", .05, i + k * 7), .03, 2., i), m) for i in range(5)] for k in (0, 1)]
        for i in range(7):
            z = .10 + i * .80; R = float(np.interp(z, (0, 1, 2.2, 3.3, 4.2, 4.95), (1.96, 1.99, 1.81, 1.66, 1.56, 1.16))); g = lathe([(R - .5, -.40)] + [(R + .52 * math.cos(a), .50 * math.sin(a)) for a in np.linspace(-1.35, 1.35, 11)] + [(R - .5, .40)], 80); g.transform(Matrix.Diagonal((1, .82, 1, 1))); s.r.append((put(kneaded(g, .05, 1.2, i * 1.4), m, p.up), z, i))
        s.c = put(kneaded(lathe([(.70, -.35), (1.35, -.36), (1.62, 0), (1.42, .38), (.95, .36)], 56), .04, 1.8), m, p.up, (0, 0, p.tall - .12)); s.z = Limb(.095, dark, 6, None, p.up); s.z.at((0, -2.02, -.2), (0, -2.10, 1.0), (0, -1.96, 2.2), (0, -1.80, 3.4), (0, -1.66, 4.55), (0, -1.36, 5.55)); s.all = [q[0] for q in s.r] + [s.c, s.z.o] + s.a[0] + s.a[1]
    def set(s, puff):
        for q, z, i in s.r: q.location = (0, 0, z); q.scale = (lerp(.86, 1.0, puff), lerp(.86, 1.0, puff), lerp(.92, 1.02, puff))
        for k in (0, 1):
            P = np.array([q.co[:3] for q in s.p.arms[k].s.points]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
            for i, q in enumerate(s.a[k]): f = (i + .35) / 5.3 * L[-1]; at = lambda u: Vector([float(np.interp(u, L, P[:, j])) for j in range(3)]); q.location = at(f); q.rotation_euler = (at(min(L[-1], f + .1)) - at(max(0, f - .1))).to_track_quat("Z", "Y").to_euler(); g = lerp(.84, 1.06, puff) * (1. - .04 * i); q.scale = (g, g, 1.05)
def scene():
    W.scene(); S["cam"] = W.S["cam"]; M = S["M"] = W.S["M"]; dog = S["dog"] = W.S["dog"]; p0 = W.S["p"]; rng = np.random.default_rng(21); gone = [p0.root, *[a.o for a in p0.arms], *p0.mits, *p0.cuff, *[l.o for l in p0.legs], *p0.shoes, W.S["J"], W.S["bun"], *[f[0] for f in W.S["foam"]]]
    for q in {x for g in gone for x in (g, *g.children_recursive)}: D.objects.remove(q)
    bpy.context.scene.render.use_motion_blur = False; pk = S["pk"] = claymat("#d8356b", .34, .35, .05, "nylon"); dk = claymat("#5e1230", .5, .3, 0, "zipm")
    p = S["p"] = Person(-1.45, 2.95, SKIN["zane"], "#2f8a6a", scale=1., seed=1.2, hips=1.95, tall=5.6); p.root.location.y = 2.2; h = p.head(1.66, eye=.18, nose=(.24, .33, .24)); PA.bob(p, claymat("#33211c", .5, .5, .03, "hair")); p.arc = [Limb(.052, p.browm, 4, [.6, 1.1, 1.1, .6], h) for _ in (0, 1)]; sk = p.sk; [put(ball(.25, .05, .19, 28, "bl", .02), claymat("#d9715f", .55, .3, .25, "blush"), h, (sx * .92, -1.24, -.30), (0, 0, sx * .62)) for sx in (-1, 1)]; cl = claymat("#f3ead9", .75, .55, .05, "collar"); S["nk"] = [put(ball(.92, .70, 1.0, 40, "neck", .02), sk, p.up, (0, -.95, p.tall - .50))]
    for k in (0, 1): L = Limb(.30, cl, 5, None, p.up); L.at((-1.15, -.10, p.tall + .10 - k * .10), (-.85, -1.15, p.tall - .32 - k * .30), (0, -1.52 - .06 * k, p.tall - .62 - k * .34), (.85, -1.15, p.tall - .32 - k * .30), (1.15, -.10, p.tall + .10 - k * .10)); S["nk"].append(L.o)
    p.mits = [p.mitten(0, sk, .54), p.mitten(1, sk, .54)]; p.cuff = [put(kneaded(lathe([(.44, -.22), (.60, -.25), (.67, 0), (.61, .24), (.44, .22)], 40), .04, 2., i), cl) for i in (0, 1)]; S["pkc"] = [put(kneaded(lathe([(.44, -.26), (.66, -.28), (.76, 0), (.66, .26), (.44, .24)], 40), .04, 2., i), pk) for i in (0, 1)]; jn = claymat("#3f5f94", .7, .5, .02, "jeans"); p.legs = [Limb(.74, jn, 4, [1.15, 1.05, .95, .9]) for _ in (0, 1)]; sl = claymat("#f4eadb", .7, .5, .05, "slipper"); p.shoes = [put(ball(.66, 1.05, .46, 44, "slip", .04, i), sl) for i in (0, 1)]; S["who"] = [p.root, *[a.o for a in p.arms], *p.mits, *p.cuff, *[l.o for l in p.legs], *p.shoes]
    S["J"] = Puffer(pk, dk, rng); S["W"] = Worn(p, pk, dk); wt = S["wat"] = clear("drop", (.80, .93, 1.), .0, 1.33, (.85, .95, 1.)); S["dr"] = [(put(ball(.085, .085, .12, 20, "drop", 0.), wt), rng.uniform(-1.8, 1.8), rng.uniform(0, 1)) for _ in range(9)]
    # in the drum: the jacket as a bundle of pillows, three balls
    B = S["bun"] = node(M); S["pil"] = []
    for i in range(5): S["pil"].append((put(kneaded(box(1.62, .62, .46, .20, 5), .03, 2., i), pk, B), Vector((.10 * math.sin(i * 1.3), .10 * math.cos(i * 1.7), .80 - i * .40)), i, (.12 * math.sin(i * 2.), .16 * math.sin(i * 1.4), .10 * math.cos(i * 2.2))))
    for sx in (-1, 1):
        for i in range(4): S["pil"].append((put(kneaded(ball(.30, .28, .23, 32, "sl", .05, i + sx), .03, 2., i), pk, B), Vector((sx * (.92 + .16 * math.sin(i * 1.1)), -.10 - .12 * i, .66 - i * (.34 if sx < 0 else .20) + (0 if sx < 0 else .03 * i * i))), i + 5, (0, -sx * .3, 0)))
    S["bzip"] = put(box(.05, .05, 1.9, .02, 2), dk, B, (0, -.36, 0)); S["tb"] = [tennis(.40, rng, M, 1500) for _ in range(3)]; S["hot"] = area((MX, MY + 1.6, 4.3), (MX, MY + 2.2, 2.6), 1.2, 1, (1., .72, .42)); S["hot"].visible_camera = False
    S["mb"] = tennis(.62, rng, None, 4200)                                      # the ball for the dog
    # one chamber of the jacket, cut open
    G = S["mac"] = []; bk = claymat("#f0b84a", .78, .35, .03, "back"); G.append(put(box(70, .4, 60, 0), bk, None, (XC, 8, 0))); n = 96; S["ring"] = fast(np.zeros((n * 12, 3)), np.array([(i * 12 + j, ((i + 1) % n) * 12 + j, ((i + 1) % n) * 12 + (j + 1) % 12, i * 12 + (j + 1) % 12) for i in range(n) for j in range(12)]), "ring", pk); G.append(S["ring"]); S["inn"] = fast(np.zeros((n * 2, 3)), np.array([(i * 2, i * 2 + 1, ((i + 1) % n) * 2 + 1, ((i + 1) % n) * 2) for i in range(n)]), "inside", claymat("#f0a3bd", .6, .35, .05, "lining")); G.append(S["inn"]); S["lid"] = put(prism([(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 72, endpoint=False)], -.05, .05), S["inn"].data.materials[0], None, (XC, 2.6, 0), (math.pi / 2, 0, 0)); G.append(S["lid"])
    for sx in (0, 1): q = put(kneaded(kneaded(box(6.2, 3.4, 3.5, 1.35, 10), .05, .9, sx * 2.), .02, 3., sx), pk, None, (XC, 1.0, (4.75, -4.75)[sx])); G.append(q); S.setdefault("nb", []).append(q)
    N_, K, m = 34, 330, 8; q = unit(rng.normal(0, 1, (N_, K, 3))); s_ = np.linspace(0, 1, m); R = rng.uniform(.74, 1.12, (N_, 1, 1)) * rng.uniform(.75, 1.05, (N_, K, 1)); bend = unit(rng.normal(0, 1, (N_, K, 3))); S["q"], S["s"], S["R"], S["bend"] = q, s_, R, bend
    P = []; 
    while len(P) < N_:
        c = np.array((rng.uniform(-2.5, 2.5), rng.uniform(-.55, 1.5), rng.uniform(-2.5, 2.5)))
        if np.hypot(c[0] / 2.35, c[2] / 2.0) < .80 and all(np.linalg.norm(c - x) > .80 for x in P): P.append(c)
        elif rng.random() < .002: P.append(c * (.7, 1, .7))
    S["dry"] = np.array(P); a = rng.uniform(0, TAU, N_); r_ = rng.random(N_) ** .5; S["wet"] = np.stack([r_ * np.cos(a) * 1.35 - .10, rng.uniform(-.60, .7, N_), -1.02 + r_ * np.sin(a) * .42 + .30 * np.cos(r_ * 2) * rng.random(N_)], 1); S["grp"] = np.argsort(np.argsort(-S["wet"][:, 0] + rng.normal(0, .5, N_))) * 3 // N_; dm = S["dm"] = mat("downm", (.93, .91, .88), .6, 0, Sheen_Weight=.5, Specular_IOR_Level=.25); S["down"] = hairs("down", np.zeros((N_ * K, m, 3)), .0062, .0025, dm); G.append(S["down"]); hm = claymat("#fff8ee", .7, .3, .3, "heart"); S["heart"] = [put(ball(.10, .10, .12, 18, "ht", .05), hm) for _ in range(N_)]; G += S["heart"]
    S["mdr"] = [(put(ball(r, r, r * 1.1, 22, "md", 0.), wt), i) for i, r in enumerate(rng.uniform(.05, .13, 26))]; G += [x[0] for x in S["mdr"]]; S["big"] = tennis(1.55, rng, None, 11000); G += [q for q in S["big"].children]; S["ml"] = [area((XC - 12, -15, 13), (XC, 0, 0), 8, 3000, (1., .94, .86)), area((XC + 13, -12, 3), (XC, 0, 0), 9, 1400, (.9, .95, 1.)), area((XC + 1, -6, 12), (XC, 0, 0), 5, 700, (1., .96, .9)), area((XC - .5, -13, .6), (XC, 0, 0), 3.5, 1100, (1., .95, .92))]
def frame(t):
    t = math.floor(t * FPS + 1e-4) / FPS; A = lambda *q: keys(t, *q); w = math.sin; rn = np.random.default_rng(int(round(t * FPS)) + 11); jit = lambda a=.008: float(rn.uniform(-a, a)); k = max(i for i, c in enumerate(CUTS) if t >= c - 1e-4); p, dog, cam, M, J = S["p"], S["dog"], S["cam"], S["M"], S["J"]; blink = lambda *q: max([0.] + [1. - abs(t - x) / .10 for x in q if abs(t - x) < .10])
    mac = k == 1; [setattr(q, "hide_render", not mac) for q in S["mac"] + S["ml"]]; per = k in (0, 3); [hide(q, not per) for q in S["who"]]; hide(J.e, k != 0); [setattr(q, "hide_render", k != 3) for q in S["W"].all + S["pkc"]]; [setattr(q, "hide_render", k != 0) for q in p.cuff + S["nk"]]; hide(dog.root, k not in (2, 3)); hide(dog.wear, True); hide(S["bun"], k != 2); [hide(q, k != 2) for q in S["tb"]]; hide(S["mb"], k != 3); [setattr(q[0], "hide_render", True) for q in S["dr"]]; S["hot"].data.energy = 260 * (k == 2) + .1; S["dial"] = W.S["dial"]; S["dial"].rotation_euler = (0, math.radians(-108), 0); M.location = (MX, MY, 0); lid = joy = False
    if mac:
        # the chamber: soft fabric, wet lumps, three knocks
        warm = A((3.1, 0), (4.6, 1.)); e = np.array([0. if t < h_ else 1 - math.exp(-(t - h_) * 4.2) * math.cos((t - h_) * 9) for h_ in HIT]); hit = sum(math.exp(-max(0, t - h_) * 6.) * math.cos((t - h_) * 13) * (t >= h_ - .04) for h_ in HIT); full = float(np.mean(e)); n = 96; a = np.linspace(0, TAU, n, endpoint=False); rx = lerp(2.62, 2.75, full); rz = lerp(1.62, 2.42, full); X = rx * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .86; Z = rz * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .80; den = np.exp(-((a + np.pi) % TAU - np.pi - .10) ** 2 / .30); X = X - 1.05 * den * max(0, hit); Z = Z * (1 + .10 * max(0, hit)); sag = (1 - full) * .22 * np.exp(-(X / 1.4) ** 2) * (Z > 0); Z = Z - sag * 1.6; Z += .03 * np.sin(a * 7 + 1) * (1 - full)
        C = np.stack([X, 0 * X, Z], 1); T = unit(np.roll(C, -1, 0) - np.roll(C, 1, 0)); Nn = np.stack([T[:, 2], 0 * a, -T[:, 0]], 1); V = []
        for j in range(12): b = TAU * j / 12; V.append(C + Nn * (.13 * math.cos(b))[..., None] if False else C + Nn * (.13 * math.cos(b)) + np.array((0, 1.75 * math.copysign(abs(math.sin(b)) ** .35, math.sin(b)) + .55, 0)))
        setv(S["ring"].data, (np.stack(V, 1).reshape(-1, 3) + (XC, 0, 0))); Ci = C - Nn * .10; setv(S["inn"].data, (np.stack([Ci + (0, -1.0, 0), Ci + (0, 2.6, 0)], 1).reshape(-1, 3) + (XC, 0, 0))); S["lid"].scale = (rx * 1.02, rz * 1.02, 1); S["nb"][0].location.z = rz + 1.62 + .1 * max(0, hit); S["nb"][1].location.z = -rz - 1.62 - .1 * max(0, hit)
        g = e[S["grp"]][:, None]; gs = np.clip(g, 0, 1.15); sc_ = np.array((lerp(.9, 1., full), 1., lerp(.80, 1., full))); pos = S["wet"] * (1 - gs) + S["dry"] * sc_ * gs; pos[:, 0] -= .35 * max(0, hit) * np.clip(pos[:, 0] / 2 + .5, 0, 1); pos += .03 * np.sin(t * 3 + np.arange(len(pos))[:, None] * (1.3, 2.1, 1.7)); g3 = np.clip(g, 0, 1)[..., None]; q, R, s_ = S["q"], S["R"], S["s"][None, None, :, None]; L = R * (.40 + .60 * g3); d = unit(q * (1 - .0 * g3) + np.array((0, 0, -.9)) * (1 - g3)); P_ = pos[:, None, None] + (d * L)[:, :, None] * s_ + (S["bend"] * L * (.75 - .10 * g3))[:, :, None] * s_ ** 2; r2 = np.hypot(P_[..., 0] / (rx - .22), P_[..., 2] / (rz - .22)); f = np.where(r2 > 1, 1 / np.maximum(r2, 1), 1.); P_[..., 0] *= f; P_[..., 2] *= f; move(S["down"], P_.reshape(-1, len(S["s"]), 3) + (XC, 0, 0))
        dk_ = 1 - (.42 * (1 - warm) * (1 - full * .7)); nodes(S["dm"])[2].inputs["Base Color"].default_value = (.93 * dk_ * lerp(.90, 1, warm), .91 * dk_ * lerp(.96, 1, warm), .88 * dk_ * lerp(1.06, 1, warm), 1); nodes(S["dm"])[2].inputs["Roughness"].default_value = lerp(.25, .6, warm)
        for o, x in zip(S["heart"], pos): o.location = (XC + x[0], x[1], x[2])
        for o, i in S["mdr"]: c = S["wet"][i % len(pos)]; s0 = max(.01, 1 - warm * 1.2); o.hide_render = s0 < .05; o.scale = (s0,) * 3; o.location = (XC + c[0] * 1.12, min(-.62, c[1] - .55), c[2] + .10 * w(i * 2.))
        B = S["big"]; bx = 9.
        for i, h_ in enumerate(HIT):
            if h_ - .40 <= t <= h_ + .42: bx = 3.55 + 5.6 * ((t - h_) / .40) ** 2 if t < h_ else 3.55 + 5.6 * ((t - h_) / .42) ** 1.6; bx -= .75 * math.exp(-((t - h_) / .07) ** 2)
        B.location = (XC + bx, -.35, .30 + .25 * w(t * 5)); B.rotation_euler = (.10, .5 * w(t * 4.), -.30 - .12 * (bx - 3.)); d = seg(t, 2.88, 6.24); cam.at((XC + 1.8 - .6 * d, -27.0 + 1.6 * d, 1.0), (XC + .58, 0, .0), 28, focus=(XC, -.9, 0), fstop=1.3); return
    if k == 0:
        c = Vector((-1.45, -1.15, 7.45 + .05 * w(t * 4))); shake = .22 * w(t * 26) * math.exp(-((t - 1.55) / .22) ** 2); J.set(0., t, shake * 2.2); J.e.location = c + Vector((shake * .3, 0, 0)); J.e.rotation_euler = (.04, .02 * w(t * 3) + shake * .25, 0)
        for q, x, u0 in S["dr"]: u = (t * .85 + u0) % 1.; q.hide_render = False; q.location = (c.x + x, c.y - .12, lerp(2.35, .1, u ** 2)); q.scale = (1, 1, 1 + .5 * u)
        hs = [c + Vector((sx * 1.72 + shake * .3, -.18, .05)) for sx in (-1, 1)]; p.root.location = (-1.45, 2.2, 2.95); p.pose(.06, 0, 0, .06 * w(t * 2) + jit(), A((0, .10), (.8, .30), (2.2, .30), (2.6, .02)) + jit(), .06 * w(t * 1.7) + jit(.006), .004 * w(t * 2)); p.face(A((0, .3), (.8, -.7)), A((0, .4), (.8, -.1)), A((0, 0), (.8, 1.)), (0, A((0, -.4), (.8, -.8), (2.2, -.8), (2.6, 0))), blink(.6, 2.35), .34); ho = 1.05
    if k == 2:
        # round and round; the dog cannot look away
        T0 = 6.24; u = t - T0; spin = TAU * (.95 * u + .02 * u * u); S["drum"] = W.S["drum"]; S["drum"].rotation_euler = (0, spin, 0); M.location = (MX + jit(.02), MY, jit(.012)); pf = A((6.24, .25), (8.9, 1.)); a = spin * .55 + .4
        def fall(x): x = x % 1.; return (lerp(-.4, 2.35, x / .62), .86) if x < .62 else (lerp(2.35, 5.88, (x - .62) / .38), .86 - .50 * math.sin(math.pi * (x - .62) / .38))
        q = fall(spin * .55 / TAU + .1); r_ = q[1] * lerp(1., .55, pf); S["bun"].location = (r_ * w(q[0]), 1.05, 2.95 - r_ * math.cos(q[0])); S["bun"].rotation_euler = (.4 * w(spin * .4), spin * .7, .3 * w(spin * .6))
        for o, P, i, R_ in S["pil"]: g = lerp(.55, 1.12, pf) * (1 + .04 * w(spin * 2 + i)); o.scale = (lerp(.80, 1.02, pf), g, lerp(.70, 1.10, pf)); o.location = (P.x * lerp(.82, 1.02, pf) + .10 * w(spin * .9 + P.z * 1.6), P.y * lerp(.6, 1.2, pf), P.z * lerp(.78, 1.04, pf)); o.rotation_euler = (R_[0] + .15 * w(spin * .7 + i), R_[1], R_[2])
        L0 = None
        for i, o in enumerate(S["tb"]):
            q = fall(spin * .80 / TAU + i * .333); r_ = 1.08 + .04 * w(i * 3 + spin); o.location = (r_ * w(q[0]) * (q[1] / .86) ** .5, .12 + .10 * w(i * 2.), 2.95 - r_ * math.cos(q[0]) * (q[1] / .86) ** .5); o.rotation_euler = (.5 * w(spin + i), .6 * w(spin * .8 + i), .55 * w(spin * .6 + i * 2))
        c_ = spin * .80; aim = Vector((1.5 * w(c_), 0, 2.2 * math.cos(c_ + math.pi))); dog.root.location = (1.62, -4.4, 0); dog.root.scale = (.72,) * 3; dog.root.rotation_euler = (0, 0, math.pi - .34); yaw = -(.30 * aim.x) - .10; dog.pose(yaw + jit(), -.22 - .20 * aim.z / 2.2 + jit(), .10 * aim.x + jit(), .9 * w(t * 15), 0., 1., .5); d = seg(t, 6.24, 9.44); cam.at((2.0 + .3 * d, -20.4 + 1.0 * d, 5.3), (3.02, MY, 2.72), 28, focus=(MX, MY - .2, 3.0), fstop=1.3)
    if k == 3:
        T0 = 9.44; p.root.location = (-1.5, 1.6, 2.95); y = 1.6; pat = [math.exp(-max(0, t - h_) * 7) * math.cos((t - h_) * 17) * (t >= h_) for h_ in (10.35, 10.85, 12.35)]; sq = sum(pat); S["W"].set(1. - .55 * max(0, sq) + .12 * max(0, -sq)); hug = A((T0, 0), (10.3, 1.), (11.0, 1.), (11.5, .0)); near = sum(math.exp(-((t - h_) / .10) ** 2) for h_ in (10.35, 10.85)); hs = [Vector((-1.5 + sx * lerp(4.05, 2.35 - .25 * near, hug), y - lerp(.9, 2.35, hug), lerp(4.7, 5.4, hug) + .06 * w(t * 5))) for sx in (-1, 1)]; ho = 1.0; joy = lid = 9.9 < t < 11.5 or t > 12.5; p.pose(.03, .03 * w(t * 3), 0, A((T0, 0), (11.4, 0), (11.9, .50)) + jit(), A((T0, .16), (10.2, .16), (11.2, 0), (11.9, .22)) + jit(), .05 * w(t * 2.4) + jit(.006), .004 * w(t * 2)); p.face(1.25, .6, 0, (A((11.3, 0), (11.8, .6)), A((11.3, 0), (11.8, -.4))), 0., .50)
        dog.root.scale = (1,) * 3; dog.root.rotation_euler = (0, 0, 0); run = A((11.0, 0), (11.75, 1.)); hop = abs(w((t - 11.0) * 12)) * .35 * (0 < run < 1); dog.root.location = (lerp(7.2, 2.35, run), -1.7, hop); hide(dog.root, run <= 0); hide(dog.wear, True); dog.pose(-.30 * (1 - run) - .12 + jit(), -.06 + jit(), .08 * w(t * 4) + jit(), .95 * w(t * 16), 1. if t > 12.1 else 0, .3, .6); hide(S["mb"], run <= 0); bpy.context.view_layer.update(); hm = dog.head.matrix_world; S["mb"].location = hm @ Vector((0, -1.60, -.62)); S["mb"].rotation_euler = (hm.to_euler().x + .05, hm.to_euler().y + .08, hm.to_euler().z)
    if per:
        X, Y, z = p.root.location; mt = p.co if k == 0 else S["pk"]
        for i, h_ in enumerate(hs):
            m_ = p.arms[i].c.materials
            if m_[0] != mt: m_[0] = mt
            p.arm(i, h_, ho if k == 0 else 1.0); p.mits[i].location = h_; p.mits[i].rotation_euler = (.3, (.35, -.35)[i], (-.2, .2)[i])
        for i, sx in enumerate((-1, 1)): p.legs[i].at((X + sx * .85, Y, z + .4), (X + sx * .95, Y - .1, 2.2), (X + sx * .98, Y - .1, 1.2), (X + sx * .98, Y, .35)); p.shoes[i].location = (X + sx * 1.0, Y - .42, .42); p.shoes[i].rotation_euler = (0, 0, sx * .12)
        for (e, sx, y_), ld, a in zip(p.eyes, p.lids, p.arc):
            hide(e, lid); hide(ld, True); hide(a.o, not lid); r_ = p.r; f = lambda x_, z_: (x_, -math.sqrt(max(.01, 1 - (x_ / r_) ** 2 - (z_ / r_ / 1.04) ** 2)) * r_ * .93 - .035, z_); a.at(f(sx * .62 - .24, .27), f(sx * .62 - .09, .40), f(sx * .62 + .09, .40), f(sx * .62 + .24, .27))
        bpy.context.view_layer.update()
        for i in (0, 1):
            q = p.arms[i].s.points; a, b = Vector(q[-7].co[:3]), Vector(q[-2].co[:3])
            for c_ in (p.cuff[i], S["pkc"][i]): c_.location = a.lerp(b, .55); c_.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
        if k == 3: S["W"].set(1. - .55 * max(0, sq) + .12 * max(0, -sq))
    if k == 0: d = seg(t, 0, 2.88); cam.at((-.2, -25.4 + .8 * d, 8.0), (-1.05, 0, 6.5), 30, focus=(-1.4, -1.2, 6.8), fstop=1.0)
    elif k == 3: d = seg(t, 9.44, 13.4); cam.at((.6, -28.6 + 1.2 * d, 7.4), (-.10, 0, 5.85), 28, focus=(0, -.6, 5.), fstop=1.2)
