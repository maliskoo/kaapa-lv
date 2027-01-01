"""Why a jumper gets little balls: a shaver mows them off; close up, loose fibre ends are rubbed by a bag strap and roll themselves into a ball; the last stroke, the clear cup is full of fluff. Units: cm; the close-up at x = 1000, one unit = one millimetre."""
from kit import *
import numpy as np
from s_velvet import hairs, move
TRIM = ((0, .5), (4.25, 4.7), (8.7, 9.1), (12.5, 13.2))
DUR = 13.2; SPP = 40; SHUTTER = .45; S = {}; CUTS = (0., 4.7, 9.1); OX, TAU = 1000., 2 * math.pi; K = .40
LILA = (.42, .27, .52); HEAD = 2.75
ST = ((3.7, -10.5, 10.5, .25, 2.10), (-1.35, 10.5, -10.5, 2.45, 4.60), (-6.1, -10.5, 5.2, 9.15, 10.95))     # y, x from, x to, start, end
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def drape(x, y): return .22 * np.sin(.32 * x + .21 * y + 1.) + .13 * np.sin(-.24 * x + .43 * y + 2.2)
def yarnmat(name, col, v=.16):
    m = mat(name, col, .72, 0, Sheen_Weight=.5, Sheen_Roughness=.45, Specular_IOR_Level=.2); n, l, b = nodes(m); hi = N(n, "HairInfo"); r = N(n, "MapRange"); r.inputs[3].default_value = 1 - v; r.inputs[4].default_value = 1 + v; l.new(hi.outputs["Random"], r.inputs[0]); hs = N(n, "HueSaturation"); hs.inputs["Color"].default_value = (*col, 1); l.new(r.outputs[0], hs.inputs["Value"]); l.new(hs.outputs[0], b.inputs["Base Color"]); return m
def tangle(rng, n, k, r, core=.55):
    """fibres wound round each other into a ball: pieces of tilted circles that wander in and out"""
    ax = rng.normal(0, 1, (n, 3)); ax /= np.linalg.norm(ax, axis=1, keepdims=True); u = np.cross(ax, rng.normal(0, 1, (n, 3))); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(ax, u); a0, L = rng.uniform(0, TAU, n), rng.uniform(1.4, 4.6, n); s = np.linspace(0, 1, k)[None]; a = a0[:, None] + L[:, None] * s; rad = r * (core + (1 - core) * rng.random(n) ** .5)[:, None] * (1 + .16 * np.sin(rng.uniform(3, 9, n)[:, None] * s + a0[:, None])); off = r * rng.uniform(-.45, .45, n)[:, None]; P = (rad * np.cos(a))[..., None] * u[:, None] + (rad * np.sin(a))[..., None] * v[:, None] + off[..., None] * ax[:, None]
    loose = rng.random(n) < .13; P[loose] *= (1 + .55 * s[0] ** 2)[None, :, None]; return P
def scene():
    rng = np.random.default_rng(21); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bg = hexc("#f1d488"); world("studio", .55, rot=.9, tint=(1., .985, .97), bg=bg); ym = yarnmat("wool", LILA); fm = yarnmat("fibre", tuple(min(1, 1.18 * c) for c in LILA), .25); A = S["A"] = []
    # ---- the jumper: rows of real loops, each of three plies
    NT, ni, nj = 20, 66, 128; s = np.linspace(0, ni, ni * NT + 1); f = s % 1.; a = f * TAU; J = np.arange(nj)[:, None]; jx, jy = .035 * np.sin(1.7 * J + .9 * np.floor(s)[None]) * np.sin(math.pi * f)[None], .03 * np.sin(2.3 * J + 1.3 * np.floor(s)[None]) * np.sin(math.pi * f)[None]; X = (s + .215 * np.sin(2 * a))[None] + jx - ni / 2; Y = J * .78 - .76 * np.cos(a)[None] + jy - nj * .78 * .355; Z = np.repeat(-.19 * np.cos(2 * a)[None], nj, 0); P = np.stack([X * K, Y * K, Z * K], -1); T = np.gradient(P, axis=1); T /= np.linalg.norm(T, axis=-1, keepdims=True); n1 = np.cross(T, [0, 0, 1.]); n1 /= np.linalg.norm(n1, axis=-1, keepdims=True); n2 = np.cross(T, n1); tw = np.cumsum(np.r_[0, np.linalg.norm(np.diff(P[0], axis=0), axis=1)]) * 9.; Q = []
    for i in range(3): h = tw + i * TAU / 3; Q.append(P + .088 * K * (np.cos(h)[None, :, None] * n1 + np.sin(h)[None, :, None] * n2))
    Q = np.concatenate(Q); Q[..., 2] += drape(Q[..., 0], Q[..., 1]); A.append(hairs("yarn", Q, .108 * K, .108 * K, ym))
    under = fast(np.stack([*np.meshgrid(np.linspace(-14, 14, 60), np.linspace(-14, 26, 60), indexing="ij"), np.zeros((60, 60))], -1).reshape(-1, 3), lattice(60, 60, False), "under", mat("under", tuple(.35 * c for c in LILA), .9)); co = np.empty(3600 * 3, "f4"); under.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); co[:, 2] = drape(co[:, 0], co[:, 1]) - .10; setv(under.data, co); A.append(under)
    # fuzz: fibre ends along the yarn
    nf = 78000; ri, pi_ = rng.integers(0, len(P), nf), rng.integers(0, P.shape[1], nf); B0 = P[ri, pi_] + np.c_[rng.normal(0, .035, (nf, 2)), .055 + .03 * rng.random(nf)]; B0[:, 2] += drape(B0[:, 0], B0[:, 1]); an = rng.uniform(0, TAU, nf); S["fz"] = dict(b=B0, d=np.c_[np.cos(an), np.sin(an)], L=rng.gamma(2., .115, nf), c=rng.normal(0, 1, (nf, 4))); S["fuzz"] = hairs("fuzz", np.zeros((nf, 6, 3)), .0046, .0026, fm); A.append(S["fuzz"])
    # little balls: a few kinds, used many times
    kinds = []
    for i in range(7): P_ = tangle(rng, 330, 12, 1.); o = hairs(f"ball{i}", P_, .040, .028, fm); D.objects.remove(o); kinds.append(D.hair_curves[f"ball{i}"])
    def ball(i, r, par=None): o = link(D.objects.new("pill", kinds[i % 7])); o.scale = (r, r * rng.uniform(.8, 1.1), r * rng.uniform(.65, .9)); o.rotation_euler = tuple(rng.uniform(0, TAU, 3)); o.parent = par; return o
    S["pl"] = []; pts = []
    while len(pts) < 330:
        p = np.array([rng.uniform(-9.5, 9.5), rng.uniform(-10.5, 16.)]); r = .085 + .20 * rng.random() ** 2.
        if all(np.hypot(*(p - q[:2])) > r + q[2] + .06 for q in pts): pts.append((*p, r))
    for i, (x, y, r) in enumerate(pts): o = ball(i, r); o.location = (x, y, drape(x, y) + .10 + r * .52); S["pl"].append((o, x, y, r, rng.random())); A.append(o)
    # ---- the shaver: steel foil, clear cup, white body with a handle that leans away
    G = S["G"] = link(D.objects.new("shaver", None)); wh = mat("white", (.86, .85, .82), .24, 0, Coat_Weight=.6, Coat_Roughness=.05); cor = mat("coral", (.86, .17, .09), .30, 0, Coat_Weight=.6, Coat_Roughness=.06); st = grime(mat("steel", (.70, .71, .73), .22, 1.), 2., .04); clr = D.materials.new("clear"); clr.use_nodes = True; nn, l = clr.node_tree.nodes, clr.node_tree.links; nn.clear(); ou = N(nn, "OutputMaterial"); tr = N(nn, "BsdfTransparent"); tr.inputs[0].default_value = (.93, .96, .97, 1); gl = N(nn, "BsdfGlossy"); gl.inputs["Roughness"].default_value = .04; lw = N(nn, "LayerWeight"); lw.inputs[0].default_value = .22; mr = N(nn, "MapRange"); mr.inputs[3].default_value = .06; mr.inputs[4].default_value = .62; l.new(lw.outputs["Fresnel"], mr.inputs[0]); x = N(nn, "MixShader"); l.new(mr.outputs[0], x.inputs[0]); l.new(tr.outputs[0], x.inputs[1]); l.new(gl.outputs[0], x.inputs[2]); l.new(x.outputs[0], ou.inputs[0])
    A += [obj("foil", lathe([(0, .02), (2.30, .02), (2.42, .06), (2.45, .14), (2.45, .30), (0, .30)], 140), st, 40, G), obj("ring", lathe([(2.38, .10), (2.62, .06), (2.74, .16), (2.76, .34), (2.70, .78), (2.60, .84), (2.40, .84), (2.38, .10)], 160), cor, 50, G), obj("cup", lathe([(2.56, .84), (2.60, .90), (2.64, 2.75), (2.60, 2.85), (2.50, 2.85), (2.52, 2.74), (2.48, .92), (2.56, .84)], 160), clr, 50, G), obj("floor", lathe([(0, .84), (2.46, .84), (2.46, .90), (0, .90)], 100), wh, 40, G), obj("hub", lathe([(0, .9), (.62, .9), (.55, 2.8), (0, 2.8)], 60), wh, 50, G)]
    def body(ts, n=72):
        V = []
        for t_ in ts:
            q = cl(t_); c = np.array([0, 9.6 * q ** 1.05 * (q > 0) + 0., 3.35 + 2.6 * math.sin(q * math.pi * .5) ** 1.2 * 1.35]); rx = lerp(2.70, 1.62, ss(q / .55)) * (1 if q < .93 else math.sqrt(max(1e-4, 1 - ((q - .93) / .07) ** 2))); ry = lerp(2.70, 1.30, ss(q / .55)) * (1 if q < .93 else math.sqrt(max(1e-4, 1 - ((q - .93) / .07) ** 2))); th = lerp(0, 1.22, ss(q / .42)); aa = np.linspace(0, TAU, n, endpoint=False); e1 = np.array([1., 0, 0]); e2 = np.array([0, math.cos(th), -math.sin(th)]); V.append(c + (rx * np.cos(aa))[:, None] * e1 + (ry * np.sin(aa))[:, None] * e2)
        return np.concatenate(V)
    ts = np.r_[np.linspace(0, .93, 60), .93 + .07 * np.sin(np.linspace(0, math.pi / 2, 16)[1:])]; V = body(ts); V[:, 1] = np.where(V[:, 1] < -2.7, -2.7, V[:, 1]); o = fast(V, lattice(len(ts), 72), "body", wh); shade(o, 60); o.parent = G; A.append(o); bo = o; q = obj("skirt", lathe([(2.50, 2.80), (2.72, 2.84), (2.76, 2.95), (2.74, 3.30), (2.70, 3.40), (2.3, 3.40), (2.3, 2.8), (2.50, 2.80)], 160), cor, 50, G); A.append(q)
    from mathutils.bvhtree import BVHTree
    T_ = BVHTree.FromPolygons([v.co[:] for v in bo.data.vertices], [tuple(p.vertices) for p in bo.data.polygons]); LW = 3.5; next(o for o in A if o.name.startswith("cup")).visible_shadow = False
    def lay(u, v):
        out_ = np.zeros((*u.shape, 3))
        for i in np.ndindex(u.shape): p = T_.ray_cast(Vector(((u[i] - .5) * LW, -20, 4.72 + (v[i] - .5) * LW / 3.94)), Vector((0, 1, 0)))[0]; out_[i] = (*(p + Vector((0, -.014, 0)))[:],) if p else (0, 0, 3)
        return out_[..., 0], out_[..., 1], out_[..., 2]
    A.append(decal("logo", lay, (.03, .028, .03), .4, 0, 100, 26, G)); p = T_.ray_cast(Vector((0, 2.6, 20)), Vector((0, 0, -1))); q = obj("btn", lathe([(0, -.2), (.70, -.2), (.70, .10), (.62, .20), (0, .22)], 60), cor, 45, G); q.location = p[0]; q.rotation_euler = p[1].to_track_quat("Z", "Y").to_euler(); A.append(q)
    S["fl"] = []
    for i in range(230): r = rng.uniform(.20, .42); o = ball(i, r, G); S["fl"].append((o, rng.uniform(.95, 2.12), rng.uniform(0, TAU), rng.random(), rng.random())); A.append(o)
    # ---- close-up: a thick yarn, loose ends, a strap that rubs them
    B = S["B"] = []; y3 = yarnmat("wool3", LILA, .1)
    for j, (yy, zz) in enumerate(((-.0, 0), (3.1, -.35), (-3.1, -.45), (6.2, -.6))):
        x = np.linspace(-13, 13, 280); Q = []; na = 420; aa = rng.uniform(0, TAU, na); rr = np.sqrt(rng.random(na)) * .62
        for i in range(3): h = x * .95 + i * TAU / 3 + j; cy, cz = .66 * np.cos(h), .66 * np.sin(h); tt = aa[:, None] + x[None] * -1.6; w = rr[:, None] * (1 + .08 * np.sin(x[None] * rng.uniform(.6, 2.2, (na, 1)) + aa[:, None])); Q.append(np.stack([np.repeat(OX + x[None], na, 0), yy + cy[None] + w * np.cos(tt), zz + cz[None] + w * np.sin(tt)], -1))
        B.append(hairs("thick", np.concatenate(Q), .027, .027, y3))
    n = 1500; k = 34; s = np.linspace(0, 1, k)[None]; bx = np.r_[rng.normal(.4, 1.9, 1150), rng.uniform(-11, 11, 350)]; act = np.r_[np.ones(1150), np.zeros(350)]; h0 = rng.uniform(.2, math.pi - .2, n); by, bz = 1.28 * np.cos(h0) * .9, 1.28 * np.sin(h0) * .82; L = np.r_[rng.uniform(2.6, 6.0, 1150), rng.uniform(.8, 3.2, 350)]; an = rng.uniform(0, TAU, n); cu = rng.normal(0, 1, (n, 6)); lift = rng.uniform(.35, .75, n); px = bx[:, None] + L[:, None] * s * np.cos(an)[:, None] * .75 + .30 * s * cu[:, 0:1] * np.sin(5 * s + cu[:, 1:2] * 2); py = by[:, None] * (1 + .4 * s) + L[:, None] * s * np.sin(an)[:, None] * .40 + .28 * s * cu[:, 2:3] * np.sin(6 * s + cu[:, 3:4] * 2); pz = bz[:, None] + np.minimum(L, 4.6)[:, None] * lift[:, None] * (1.15 * s - .55 * s * s) + .18 * s * cu[:, 4:5] * np.sin(7 * s)
    S["loose"] = np.stack([px, py, np.maximum(pz, bz[:, None] * .9)], -1); BR = 1.38; tg = tangle(rng, n, k, BR, .22); wv = rng.uniform(4, 15, (n, 3)); wp = rng.uniform(0, TAU, (n, 3)); tg = tg + .10 * np.sin(wv[:, None] * s[0][None, :, None] + wp[:, None]); foot = np.stack([bx * .42 + .25, by * .5, bz], -1)[:, None]; mix = ss((s - .02) / .22)[..., None]; S["wound"] = foot * (1 - mix) + (tg * [1.12, 1., .86] + [.35, 0, 2.05]) * mix; S["act"] = act; S["dl"] = rng.uniform(0, .45, n); S["ff"] = hairs("loose", np.zeros((n, k, 3)), .0150, .0095, yarnmat("fib3", tuple(min(1, 1.2 * c) for c in LILA), .22)); B.append(S["ff"])
    lea = mat("leather", (.33, .125, .045), .46, 0, Coat_Weight=.12, Coat_Roughness=.3); nn, l, b = nodes(lea); c = N(nn, "TexCoord"); vo = N(nn, "TexVoronoi"); vo.inputs["Scale"].default_value = 4.6; l.new(c.outputs["Object"], vo.inputs["Vector"]); bu = N(nn, "Bump"); bu.inputs["Strength"].default_value = .22; bu.inputs["Distance"].default_value = .05; l.new(vo.outputs[0], bu.inputs["Height"]); l.new(bu.outputs[0], b.inputs["Normal"]); sp = S["strap"] = obj("strap", box(70, 13., 16., 1.3, 8), lea, 50); B.append(sp); thm = mat("sew", (.80, .70, .52), .6)
    for yy in (-5.2, 5.2):
        for i in range(24): xx = -34 + i * 2.9; q = tube(spline([(xx, yy, -7.9), (xx + .22, yy, -8.12), (xx + .6, yy, -8.2), (xx + 1.5, yy, -8.2), (xx + 1.88, yy, -8.12), (xx + 2.1, yy, -7.9)], 6), .19, "sew", m=thm); q.parent = sp; B.append(q)
    S["LA"] = [area((-22, 12, 20), (0, 0, 0), 9, 13500, (1., .97, .92)), area((18, -18, 22), (0, 0, 1), 14, 6000, (.94, .97, 1.)), area((4, 26, 18), (0, 2, 0), 16, 7600, (1., .97, .94))]; S["LB"] = [area((OX - 16, -13, 15), (OX, 0, 1.5), 7, 4600, (1., .97, .92)), area((OX + 15, -10, 7), (OX, 0, 1), 7, 2500, (.94, .97, 1.)), area((OX + 3, 16, 9), (OX, 0, 2), 8, 4200, (1., .97, .94))]; S["cam"] = Cam(36)
def head(t):
    """where the middle of the shaver's foil is, how high, how far it leans back"""
    for i, (y, x0, x1, t0, t1) in enumerate(ST[:2]):
        if t < t1 or i == 1:
            if i == 1 and t < t0: q = io(cl((t - ST[0][4]) / (t0 - ST[0][4]))); return x0 + 1.5 * math.sin(math.pi * q), ST[0][0] + (y - ST[0][0]) * q, 0., 0.
            if t < CUTS[1] + .1: return x0 + (x1 - x0) * io(cl((t - t0) / (t1 - t0))) ** 1., y, 0., 0.
            break
    y, x0, x1, t0, t1 = ST[2]; a = 1 - (1 - cl((t - t0) / (t1 - t0))) ** 2.2; q = io(cl((t - 11.05) / 1.25)); return x0 + (x1 - x0) * a - 5.7 * q, y + 3.6 * q, 3.4 * q, -.50 * q
def frame(t):
    k = 0 if t < CUTS[1] else 1 if t < CUTS[2] else 2; c = S["cam"]
    for o in (*S["A"], *S["LA"]): o.hide_render = k == 1
    for o in (*S["B"], *S["LB"]): o.hide_render = k != 1
    if k == 1:
        u = t - CUTS[1]; mv = 5.4 * math.sin(TAU * .68 * u - .6); sp = S["strap"]; dn = io(cl((u - .10) / .45)) * (1 - io(cl((u - 3.15) / .65))); sp.location = (OX + mv, 1.2, 20.5 - 8.65 * dn); g = cl((u - .55) / 2.55); q = ss(np.clip((g - S["dl"]) / .55, 0, 1)) * S["act"]; push = .55 * math.cos(TAU * .68 * u - .6) * dn; Pl, Pw = S["loose"].copy(), S["wound"]; s = np.linspace(0, 1, Pl.shape[1])[None, :, None]; Pl[..., 0] += (push * 2.0 * s ** 1.3)[..., 0]; low = np.minimum(Pl[..., 2], 3.62 + 9 * (1 - dn)); Pl[..., 2] = low; an = 1.5 * TAU * (1 - (1 - g) ** 1.6) + .5 * push; ce = np.array([.35 + .30 * push, 0, 2.05]); W = Pw.copy(); w = ss((np.linspace(0, 1, Pl.shape[1]) - .1) / .2)[None, :, None]; R = W - [.35, 0, 2.05]; ca, sa = math.cos(an), math.sin(an); R = np.stack([R[..., 0] * ca + R[..., 2] * sa, R[..., 1], -R[..., 0] * sa + R[..., 2] * ca], -1); swell = 1.55 - .55 * q[:, None, None]; W = W * (1 - w) + (ce + R * swell) * w; P = Pl * (1 - q[:, None, None]) + W * q[:, None, None]; P[..., 2] = np.maximum(P[..., 2], .3 * (1 - s[..., 0]) + .9 * s[..., 0] * 0 + .2); P[..., 0] += OX; move(S["ff"], P); z_ = io(cl(u / 4.4)); c.at((OX - 5 + 6 * z_, -17.5 + 2.6 * z_, 8.6 - 1.7 * z_), (OX + .3, 0, 1.9 + .1 * z_), 30, focus=(OX + .3, -.9, 2.), fstop=2.4); return
    x, y, h, le = head(t); G = S["G"]; G.location = (x, y, .20 + h + float(drape(x, y)) * .8); jit = .015 * math.sin(150 * t) * (h < .1); G.rotation_euler = Matrix.Rotation(-.42 - .25 * (h / 4), 3, "Z").__matmul__(Matrix.Rotation(le, 3, "X")).to_euler(); G.location.x += jit
    def cutat(px, py):
        """has the foil been over this place?"""
        m = np.zeros(np.shape(px))
        for i, (ys, x0, x1, t0, t1) in enumerate(ST):
            if t < t0: continue
            xh = head(t)[0] if t < t1 else x1; d = np.abs(py - ys); r = np.sqrt(np.clip(2.35 ** 2 - d ** 2, 0, None)); in_ = (d < 2.35) & ((px < xh + r - .3) if x1 > x0 else (px > xh - r + .3)); m = np.maximum(m, in_)
        if k == 2: m = np.maximum(m, py > -3.6)              # between the cuts the upper part was finished too
        return m
    n = 0
    for o, px, py, r, rn in S["pl"]: q = bool(cutat(np.array([px]), np.array([py]))[0]); o.hide_render = q; n += q
    F = S["fz"]; b = F["b"]; m = cutat(b[:, 0], b[:, 1]); s = np.linspace(0, 1, 6)[None]; L = (F["L"] * np.where(m > 0, .22, 1.))[:, None]; cr = F["c"]; move(S["fuzz"], np.stack([b[:, 0:1] + L * s * F["d"][:, 0:1] + .35 * L * s * cr[:, 0:1] * np.sin(5 * s + cr[:, 1:2]), b[:, 1:2] + L * s * F["d"][:, 1:2] + .35 * L * s * cr[:, 2:3] * np.sin(6 * s + cr[:, 3:4]), b[:, 2:3] + L * (.95 * s - .5 * s * s) * (.35 + .5 * np.abs(cr[:, 3:4]))], -1))
    full = cl(n / 185); spin = 1.6 * t if t < 11.2 else 1.6 * 11.2 + 1.6 * (1 - math.exp(-1.6 * (t - 11.2))) / 1.6; calm = cl((t - 11.2) / 1.2)
    for i, (o, r, a, z, p) in enumerate(S["fl"]): o.hide_render = i > 8 + 222 * full; aa = a + TAU * spin * (.6 + .4 * p); lvl = 1.12 + (.30 + 1.25 * full) * z; o.location = (r * math.cos(aa), r * math.sin(aa), lvl + .10 * math.sin(9 * t + 7 * p) * (1 - calm))
    if k == 0: z_ = cl(t / 4.7); c.at((-5.5 + 2.2 * z_, -16. + .8 * z_, 23.5 - 1. * z_), (0, -.1, .4), 36, focus=(-.5, -1., .3), fstop=5.6)
    else: z_ = io(cl((t - 9.3) / 3.2)); c.at((-3.3 + 1.2 * z_, -15.2 - 2.6 * z_, 22.5 - 1.5 * z_), (0 + .7 * z_, -.1 + .1 * z_, .4 + 1.5 * z_), 36, focus=(x - .5, y - 2.2, 1.6 + h), fstop=5.6)
