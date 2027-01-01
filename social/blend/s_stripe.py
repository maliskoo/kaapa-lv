"""How stripes get on toothpaste: a ribbon on the brush, then the tube cut open. White paste runs through an inner pipe, blue paste waits round the pipe and comes in through six small holes. Unit 1 cm, nozzle at the origin pointing down."""
from kit import *
import numpy as np
DUR = 13.4; SPP = 36; SHUTTER = .5; S = {}; CUTS = (0., 2.72, 9.72); BG = "#ffc62e"; RT, RP, RC, ZH, ZTOP, ZI = 1.90, .56, .42, 1.62, 3.42, 3.05; HA = [math.radians(a) for a in (0, 60, 120, 180, 240, 300)]; SW = .20; ZB = -1.55
def sm(x, a, b): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def shot(t): return 0 if t < CUTS[1] - 1e-6 else (1 if t < CUTS[2] - 1e-6 else 2)
def flow(t):
    """length of ribbon pressed out since the beginning of the shot"""
    k = shot(t); return .95 * t + 1.2 if k == 0 else (.62 * max(0., t - 4.25 + .35 * math.exp(-max(0, t - 4.25) / .35) - .35) if k == 1 else .95 * (min(t, 12.0) - CUTS[2]) + .15)
def R0(z): return .80 + (RT - .80) * sm(z, 1.18, 2.05)
def squash(z, t):
    """rollers press the upper tube flat: factor for the half width"""
    q = keys(t, (3.55, 0.), (4.35, 1.), (9.8, 1.)); zr = 8.0 - .16 * max(0, t - 4.35) * q; return 1 - q * .66 * np.exp(-((np.asarray(z, float) - zr) / 1.15) ** 2) - q * .50 * sm(z, zr, zr + 1.4), zr, q
def tubular(rin, rout, zs, a0, a1, na, close=True):
    """a turned wall between two radii (functions of row) from angle a0 to a1, with its cut edges"""
    n = len(zs); A = np.linspace(a0, a1, na); V = []; F = []
    for r in (rin, rout): V.append(np.stack([r[:, None] * np.cos(A)[None], r[:, None] * np.sin(A)[None], np.repeat(zs[:, None], na, 1)], -1).reshape(-1, 3))
    V = np.concatenate(V); G = np.arange(n * na).reshape(n, na); H = G + n * na; q = lambda M, f: np.stack([M[:-1, :-1], M[:-1, 1:], M[1:, 1:], M[1:, :-1]], -1).reshape(-1, 4)[:, ::(1 if f else -1)]; F = [q(G, 0), q(H, 1)]
    e = lambda a, b, a2, b2: F.append(np.stack([a, b, b2, a2], -1).reshape(-1, 4))
    e(G[0, :-1], G[0, 1:], H[0, :-1], H[0, 1:]); e(G[-1, 1:], G[-1, :-1], H[-1, 1:], H[-1, :-1]); e(G[1:, 0], G[:-1, 0], H[1:, 0], H[:-1, 0]); e(G[:-1, -1], G[1:, -1], H[:-1, -1], H[1:, -1]); return V, np.concatenate(F)
def paste(name, col, rough=.26, sss=.30, **k):
    """toothpaste: soft, dense, glossy, with the fine drag marks of something thick"""
    m = mat(name, col, rough, 0, Subsurface_Weight=sss, Subsurface_Radius=(1., .85, .7), Subsurface_Scale=.10, Coat_Weight=.6, Coat_Roughness=.10, **k); n, l, b = nodes(m); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (3.2, 3.2, .9); l.new(c.outputs["Object"], mp.inputs[0]); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 1.6; a.inputs["Detail"].default_value = 5; l.new(mp.outputs[0], a.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .35; B.inputs["Distance"].default_value = .05; l.new(a.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
NR, NQ = 460, 240
def ribbon_mesh():
    G = np.arange(NR * NQ).reshape(NR, NQ); k = np.roll(G, -1, 1); F = np.stack([G[:-1], k[:-1], k[1:], G[1:]], -1).reshape(-1, 4); me = fast(np.zeros((NR * NQ, 3)), F, "ribbon", S["mix"]).data; at = me.attributes.new("st", "FLOAT", "POINT"); return me
def sweep(P, r, twist, on, bulge=1., front=None):
    """the ribbon along P (n x 3) with radius r (n), stripes where on (n) is 1; stripes stand out a trace"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; ref = np.array((0., -1., 0.)); X = np.cross(ref, T); X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-9; Y = np.cross(T, X); A = np.linspace(0, 2 * np.pi, NQ, endpoint=False)[None] + np.asarray(twist)[:, None]; a = np.linspace(0, 2 * np.pi, NQ, endpoint=False)[None] * np.ones((len(P), 1)); d = np.min(np.stack([np.abs((a - h + np.pi) % (2 * np.pi) - np.pi) for h in HA]), 0); st = 1 - sm(d, SW - .05, SW + .05); st = st * on[:, None]; st = st if front is None else st * sm(P[:, 2][:, None] - front - .16 * np.clip(d / SW, 0, 1.4) ** 2, 0, .035); rr = r[:, None] * (1 + .022 * st * bulge); V = P[:, None] + X[:, None] * (rr * np.cos(A))[..., None] + Y[:, None] * (rr * np.sin(A))[..., None]; return V.reshape(-1, 3), st.ravel()
def laid(m):
    """where paste that left the nozzle at length m lies on the brush (brush coordinates): a soft wave, rounded start"""
    m = np.asarray(m, float); x = -1.30 + .80 * m; return np.stack([x, .05 * np.sin(m * 2.4 + 1), ZB + .33 + .115 * np.sin(m * 4.1) + .04 * np.sin(m * 1.9)], -1)
def scene():
    bpy.context.scene.cycles.transparent_max_bounces = 24; vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .62, rot=2.2, tint=(1., .98, .95), bg=hexc(BG)); rng = np.random.default_rng(7)
    wh, bl = paste("white", (.90, .905, .90)), paste("blue", (.010, .16, .62), .20, .12); mx = S["mix"] = paste("mix", (.90, .905, .90)); n, l, b = nodes(mx); at = N(n, "Attribute"); at.attribute_name = "st"; q = N(n, "Mix"); q.data_type = "RGBA"; q.inputs[6].default_value = (.90, .905, .90, 1); q.inputs[7].default_value = (.010, .16, .62, 1); l.new(at.outputs["Fac"], q.inputs[0]); l.new(q.outputs[2], b.inputs["Base Color"])
    wall = grime(mat("wall", (.94, .94, .93), .30, 0, Coat_Weight=.5, Coat_Roughness=.12), 3., .06, .02); red = mat("red", "#e23c2e", .28, 0, Coat_Weight=.8, Coat_Roughness=.08); clear = mat("clear", (.93, .97, 1.), .05); n, l, b = nodes(clear); tr = N(n, "BsdfTransparent"); tr.inputs[0].default_value = (.965, .985, .995, 1); gl = N(n, "BsdfGlossy"); gl.inputs["Roughness"].default_value = .06; lw = N(n, "LayerWeight"); lw.inputs[0].default_value = .30; mr = N(n, "MapRange"); mr.inputs[3].default_value = .05; mr.inputs[4].default_value = .62; l.new(lw.outputs["Facing"], mr.inputs[0]); ms = N(n, "MixShader"); l.new(mr.outputs[0], ms.inputs[0]); l.new(tr.outputs[0], ms.inputs[1]); l.new(gl.outputs[0], ms.inputs[2]); l.new(ms.outputs[0], next(x for x in n if x.type == "OUTPUT_MATERIAL").inputs[0]); steel = grime(mat("steel", (.70, .71, .73), .20, 1.), 6., .06, .01); hard = mat("neck", (.93, .93, .92), .32, 0)
    # tube cut in half: wall, white paste, blue paste, neck
    S["zs"] = np.concatenate([np.linspace(1.18, 2.1, 26), np.linspace(2.15, 11., 90)]); S["A"] = []
    o = S["shell"] = fast(*tubular(R0(S["zs"]) + .02, R0(S["zs"]) + .11, S["zs"], 0, math.pi, 72), "shell", wall); S["shellV"] = tubular(R0(S["zs"]) + .02, R0(S["zs"]) + .11, S["zs"], 0, math.pi, 72)[0]; S["A"].append(o); shade(o, 40)
    zw = S["zw"] = np.linspace(0., 1., 110); V, F = tubular(np.zeros(110) + 1e-3, np.ones(110), zw, 0, math.pi, 72); o = S["white"] = fast(V, F, "body", wh); S["whiteV"] = V; S["A"].append(o); shade(o, 40)
    zb = S["zb"] = np.linspace(1.20, ZI, 40); V, F = tubular(np.full(40, RP + .005), R0(zb) + .015, zb, 0, math.pi, 72); o = S["blue"] = fast(V, F, "collar", bl); S["blueV"] = V; S["A"].append(o); shade(o, 40)
    zn = np.linspace(0, 1.22, 160); thr = .035 * np.sin(zn / .26 * 2 * np.pi) * (zn > .12) * (zn < 1.05); o = fast(*tubular(np.full(160, .60), .80 + thr, zn, 0, math.pi, 90), "neck", hard); S["A"].append(o); shade(o, 40)
    # inner pipe of clear plastic with six holes
    import watch_geo                                               # only so that shapely is known to be there
    from shapely.geometry import box as sb, Point; from shapely.ops import unary_union
    U = 2 * math.pi * RP; flat = sb(0, 0, U, ZTOP); nz, na = 220, 288; zz = np.linspace(0, ZTOP, nz); aa = np.linspace(0, 2 * np.pi, na, endpoint=False); G = np.arange(nz * na).reshape(nz, na); K = np.roll(G, -1, 1); cz = (zz[:-1] + zz[1:]) / 2; ca = aa + np.pi / na; keep = np.ones((nz - 1, na), bool)
    for h in HA: d = (ca - h + np.pi) % (2 * np.pi) - np.pi; keep &= ~((d[None] * RP / .105) ** 2 + ((cz[:, None] - ZH) / .15) ** 2 < 1)
    V = np.concatenate([np.stack([r * np.cos(aa)[None] * np.ones((nz, 1)), r * np.sin(aa)[None] * np.ones((nz, 1)), zz[:, None] * np.ones((1, na))], -1).reshape(-1, 3) for r in (RC + .015, RP)]); q = np.stack([G[:-1], K[:-1], K[1:], G[1:]], -1)[keep]; F = [q[:, ::-1], q + nz * na]; M = nz * na
    kr = np.roll(keep, -1, 1); i, j = np.nonzero(keep != kr); jn = (j + 1) % na; F.append(np.stack([G[i, jn], G[i + 1, jn], G[i + 1, jn] + M, G[i, jn] + M], -1)); i, j = np.nonzero(keep[:-1] != keep[1:]); jn = (j + 1) % na; F.append(np.stack([G[i + 1, j], G[i + 1, jn], G[i + 1, jn] + M, G[i + 1, j] + M], -1)); F.append(np.stack([G[-1], K[-1], K[-1] + M, G[-1] + M], -1)); F.append(np.stack([G[0], K[0], K[0] + M, G[0] + M], -1)); o = S["pipe"] = fast(V, np.concatenate(F), "pipe", clear); b_ = bmesh.new(); b_.from_mesh(o.data); bmesh.ops.recalc_face_normals(b_, faces=b_.faces); b_.to_mesh(o.data); b_.free(); shade(o, 40); S["A"].append(o)
    S["plug"] = []
    for h in HA: o = put_ball(bl, .10, (RP - .055) * math.cos(h), (RP - .055) * math.sin(h), ZH, (.115, .115, .145), h); S["plug"].append(o); S["A"].append(o)
    bd = mat("bead", (.18, .72, .66), .25, 0, Subsurface_Weight=.2, Coat_Weight=.6); S["beads"] = []
    for i in range(150): o = put_ball(bd, 1., 0, 0, 0, (.040 + .018 * rng.random(),) * 3, 0); S["beads"].append((o, rng.uniform(-1, 1), rng.uniform(0, 34.))); S["A"].append(o)
    for sx in (-1, 1): o = obj("roller", lathe([(0, -2.9), (.62, -2.9), (.70, -2.82), (.70, 2.82), (.62, 2.9), (.24, 2.9), (.24, 3.3), (0, 3.3)], 96), steel, 40); o.rotation_euler = (math.pi / 2, 0, 0); S.setdefault("roll", []).append(o); S["A"].append(o)
    # the whole tube for the outer shots
    zo = np.concatenate([np.linspace(1.18, 2.1, 30), np.linspace(2.15, 12., 60)]); o = fast(*tubular(R0(zo), R0(zo) + .10, zo, 0, 2 * math.pi, 128), "whole", wall); S["B"] = [o]; shade(o, 40); o = fast(*tubular(np.full(160, .46), .80 + thr, zn, 0, 2 * math.pi, 128), "neck2", hard); S["B"].append(o); shade(o, 40)
    band = mat("band", (.012, .17, .60), .28, 0, Coat_Weight=.6); zq = np.linspace(2.75, 4.6, 12); o = fast(*tubular(R0(zq) + .10, R0(zq) + .108, zq, 0, 2 * math.pi, 128), "band", band); S["B"].append(o); shade(o, 40)
    # the brush
    e = S["brush"] = link(D.objects.new("brush", None)); hd = obj("head", prism(rrect(3.5, 1.30, .55, 12), -.30, .22, "head", .12, 4), red, 40); hd.parent = e; hd.location = (0, 0, ZB - 1.22); S["logo"] = decal("logo", lambda u, v: (-.80 + 1.32 * u, 0 * u - .656, ZB - 1.22 - .205 + .335 * v), (.97, .96, .94), .3, parent=e); hn = tube(spline([(1.55, 0, 0), (2.4, 0, -.02), (3.4, 0, .06), (5.6, 0, .22), (9., 0, .18), (13, 0, .0)], 16), .42, "handle", m=red, taper=[float(np.interp(i / 80, (0, .10, .22, .5, 1), (1.10, .72, .80, 1.35, 1.4))) for i in range(81)]); hn.parent = e; hn.location = (0, 0, ZB - 1.26); hn.scale = (1, 1.15, .80)
    V, F, M = [], [], []; k = 0
    for i in range(13):
        for j in range(5):
            x0, y0 = -1.44 + i * .24, -.44 + j * .22
            if abs(x0) > 1.3 and abs(y0) > .3: continue
            for _ in range(46):
                r, a = .088 * math.sqrt(rng.random()), rng.uniform(0, 6.283); dx, dy = r * math.cos(a), r * math.sin(a); tilt = rng.normal(0, .018, 2); L = 1.0 + rng.normal(0, .012) + (.06 if j in (0, 4) else 0); ring = []
                for h, w in ((0, 1.), (.5, 1.), (.93, .95), (1., .45)): V += [(x0 + dx + tilt[0] * h * 2 + .0095 * w * math.cos(q), y0 + dy + tilt[1] * h * 2 + .0095 * w * math.sin(q), ZB - 1.02 + L * h) for q in np.linspace(0, 6.283, 6)[:-1]]
                for s in range(3): F += [(k + s * 5 + q, k + s * 5 + (q + 1) % 5, k + s * 5 + 5 + (q + 1) % 5, k + s * 5 + 5 + q) for q in range(5)]; M += [int(j in (1, 3))] * 5
                k += 20
    bm = mat("bris", (.92, .93, .92), .35, 0, Transmission_Weight=.15); bm2 = mat("bris2", (.03, .30, .75), .35, 0); o = fast(np.array(V), np.array(F), "bristles", bm); o.data.materials.append(bm2); o.data.polygons.foreach_set("material_index", np.array(M, "i4")); o.parent = e
    S["rib"] = ribbon_mesh(); S["ribo"] = next(o for o in D.objects if o.data == S["rib"]); S["cap"] = put_ball(S["mix"], 1., 0, 0, 0, (RC,) * 3, 0)
    area((-7, -9, 8), (0, 0, 1), 5, 900, (1., .97, .92)); area((8, -6, 3), (0, 0, 1), 4, 260, (.92, .96, 1.)); area((2, 6, 9), (0, 0, 2), 5, 330, (1., .97, .93)); area((0, -7, -5), (0, 0, 0), 4, 330, (1., .95, .88)); S["cam"] = Cam(30)
def put_ball(m, r, x, y, z, sc, rot):
    if "ball" not in S or S["ball"].name not in D.meshes: S["ball"] = bm_mesh("ball", lambda b: bmesh.ops.create_uvsphere(b, u_segments=28, v_segments=16, radius=1.))
    me = S["ball"].copy(); me.materials.clear(); me.materials.append(m); o = obj("b", me, None, 180); o.location = (x, y, z); o.scale = sc; o.rotation_euler = (0, 0, rot); return o
Z_ = np.linspace(ZTOP, 14., 1200); RF = RC + (RT - RC) * sm(Z_, ZTOP - .1, ZTOP + 2.3) ** .85; VOL = np.concatenate([[0], np.cumsum(.5 * (RF[1:] ** 2 + RF[:-1] ** 2) * np.diff(Z_))])
def ribbon(P, r, twist, on, front=None):
    V, st = sweep(P, r, twist, on, 1., front); setv(S["rib"], V); S["rib"].attributes["st"].data.foreach_set("value", st.astype("f4")); S["rib"].update()
def relax(P, *C, sg=.29):
    """the same rope with even steps and no sharp bend: thick paste never folds"""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1) + 1e-7)]); u = np.linspace(0, s[-1], NR); I = lambda c: np.interp(u, s, c); Q = np.stack([I(P[:, i]) for i in range(3)], -1); w = max(1, int(round(sg / s[-1] * NR))); k = np.exp(-.5 * (np.arange(-3 * w, 3 * w + 1) / w) ** 2); k /= k.sum(); n = 3 * w
    if n >= NR - 1: n = NR - 2; k = np.exp(-.5 * (np.arange(-n, n + 1) / w) ** 2); k /= k.sum()
    E = np.concatenate([2 * Q[0] - Q[n:0:-1], Q, 2 * Q[-1] - Q[-2:-n - 2:-1]]); return np.stack([np.convolve(E[:, i], k, "valid") for i in range(3)], -1), u, *[np.convolve(np.concatenate([2 * c_[0] - c_[n:0:-1], c_, 2 * c_[-1] - c_[-2:-n - 2:-1]]), k, "valid") for c_ in map(I, C)]
def frame(t):
    k = shot(t); [setattr(o, "hide_render", k != 1) for o in S["A"]]; [setattr(o, "hide_render", k == 1) for o in S["B"]]; [setattr(o, "hide_render", k == 1) for o in [S["brush"], *S["brush"].children]]; S["cap"].hide_render = True; c = S["cam"]; f = flow(t)
    if k == 1:
        sq, zr, q = squash(S["zs"], t); n = len(S["zs"]); fy = 1 + (1 - sq) * .35
        def press(V, z):
            s_, _, _ = squash(z, t); W = V.copy(); W[:, 0] *= s_; W[:, 1] *= 1 + (1 - s_) * .35; return W
        setv(S["shell"].data, press(S["shellV"], S["shellV"][:, 2])); zi = ZI - .035 * f; V = S["whiteV"].copy(); z = zi + (10.9 - zi) * V[:, 2]; r = np.hypot(V[:, 0], V[:, 1]); R = R0(z) + .015; ang = np.arctan2(V[:, 1], V[:, 0]); rin = np.where(z < ZTOP, RP + .004, 1e-3); rr = np.where(r > .5, R, rin); V = np.stack([rr * np.cos(ang), rr * np.sin(ang), z], -1); V = press(V, z); setv(S["white"].data, V)
        B = S["blueV"].copy(); B[:, 2] = 1.20 + (B[:, 2] - 1.20) * (zi - 1.20) / (ZI - 1.20); r = np.hypot(B[:, 0], B[:, 1]); a = np.arctan2(B[:, 1], B[:, 0]); ro = np.where(r > RP + .1, R0(B[:, 2]) + .015, RP + .005); B[:, 0], B[:, 1] = ro * np.cos(a), ro * np.sin(a); setv(S["blue"].data, B)
        for o, s0, v0 in S["beads"]:
            v = (v0 - f * RC ** 2) % 34.; z = float(np.interp(v, VOL, Z_)); x = s0 * float(np.interp(z, Z_, RF)) * .93; s_ = float(squash(z, t)[0]); o.location = (x * s_, -.012, z); o.hide_render = z < ZTOP + .02 or z > 10.5
        for o, sx in zip(S["roll"], (-1, 1)): w_ = float(squash(zr, t)[0]) * RT + .11 + .70; o.location = (sx * lerp(3.4, w_, min(1., q * 1.0 + keys(t, (2.72, .55), (3.55, .62)) * (1 - q))), 2.5, zr); o.rotation_euler = (math.pi / 2, sx * (t * .35), 0)
        # the column in the pipe: white from above, a stripe under every hole, growing with the flow
        z = np.linspace(ZTOP + .02, -2.6, NR); fr = ZH - f; hp = keys(t, (4.1, 0.), (4.6, 1.)); on = ((z < ZH + .10) & (z > fr)).astype(float) * hp; r = np.full(NR, RC); out_ = z < 0; r = np.where(out_, RC * (1 + .05 * np.exp(z / .25)), r); end = -.42 - f; r = np.where(z < end + .40, r * np.sqrt(np.clip(1 - ((end + .40 - z) / .40) ** 2, 0, 1)), r); r = np.maximum(r, 1e-4); z = np.maximum(z, end); ribbon(np.stack([0 * z, 0 * z, z], -1), r, 0 * z, on, fr)
        for o, h in zip(S["plug"], HA): u = lerp(.03, -.075, hp); o.location = ((RP + u - .02) * math.cos(h), (RP + u - .02) * math.sin(h), ZH)
        K = ((2.72, (.9, -19.5, 5.2), (0, 0, 4.15), 30., 7.), (4.3, (.5, -18.4, 5.0), (0, 0, 4.0), 29., 7.), (6.1, (-.9, -9.4, 2.75), (0, 0, 1.75), 24., 5.), (7.6, (.5, -8.6, 2.0), (0, 0, 1.22), 24., 5.), (9.72, (1.6, -10.2, .2), (0, 0, -.30), 27., 5.))
    else:
        # brush glides left under the nozzle, the paste lies down in a soft wave
        T0 = 0. if k == 0 else CUTS[2]; end = t > 12.0 and k == 2; f0 = f; bx = -(-1.30 + .80 * f0) + .10; drop = 0.; lift = 0.
        if k == 2: u = max(0., t - 12.0); drop = .95 * io(cl((u - .05) / .7)); bx -= 0.; 
        S["brush"].location = (bx, 0, -drop); L = max(.05, f0 - .62); m = np.concatenate([np.linspace(0, L, NR - 120), np.linspace(L, f0, 121)[1:]]); G = laid(m); G[:, 0] += bx; G[:, 2] -= drop; w = np.clip((m - L) / (f0 - L), 0, 1); lay = G[NR - 121]; top = np.array((0., 0., .02)); d1 = np.array((.80, 0, 0)) * .55; u_ = w[:, None]; H = (2 * u_ ** 3 - 3 * u_ ** 2 + 1) * lay + (u_ ** 3 - 2 * u_ ** 2 + u_) * d1 + (3 * u_ ** 2 - 2 * u_ ** 3) * top + (u_ ** 3 - u_ ** 2) * np.array((0, 0, 1.5)); P = np.where(m[:, None] <= L, G, H); r = np.full(NR, RC * 1.03)
        if end:
            # the last bit is pulled thin, breaks and leaves a tip that leans over
            q = cl((t - 12.05) / .55); thin = np.exp(-((w - .52) / .16) ** 2); r = r * (1 - np.clip(q * 1.25, 0, 1) * thin); br = w > .52
            if q > .8: tip = lay + np.array((.42, 0, .55)); g = cl((t - 12.5) / .6); u2 = np.clip(w / .52, 0, 1)[:, None]; Q = (1 - u2) ** 2 * lay + 2 * u2 * (1 - u2) * (lay + np.array((.34, 0, .02))) + u2 ** 2 * (tip + np.array((.20, 0, -.30)) * io(g)); P = np.where((m > L)[:, None], Q, P); r = np.where(m > L, RC * 1.03 * np.clip(1 - u2[:, 0], .02, 1) ** .62, r)
        on = np.ones(NR); P, s_, r, m = relax(P, r, m); r = np.maximum(r, 1e-4); r = np.where(s_ < .44, np.minimum(r, RC * 1.03 * np.sqrt(np.clip(1 - ((.44 - s_) / .44) ** 2, .0004, 1))), r); ribbon(P, r, .35 * np.sin(m * .8), on); S["cap"].hide_render = not (end and (t - 12.05) / .55 > .8)
        if end: S["cap"].location = (0, 0, .10); S["cap"].scale = (RC, RC, .16); 
        K = ((0., (-2.4, -7.6, .9), (-.35, 0, -1.24), 27., 4.), (2.72, (-1.0, -7.2, .55), (-.25, 0, -1.20), 27., 4.)) if k == 0 else ((9.72, (1.7, -9.6, .15), (.05, 0, -.98), 27., 4.5), (12.0, (-1.5, -8.6, .9), (-.35, 0, -1.40), 27., 4.5), (13.4, (-2.2, -8.0, 1.0), (-.65, 0, -2.02), 27., 4.5))
    g = lambda i: smooth(t, [q[0] for q in K], [q[i] for q in K]); c.at(tuple(g(1)), tuple(g(2)), float(g(3)[0]), focus=(g(2)[0], -.35, g(2)[2]), fstop=float(g(4)[0]))
def smooth(t, X, Y):
    """one flowing camera path through all points (no stop at each one)"""
    Y = [np.atleast_1d(np.array(y, float)) for y in Y]
    if t <= X[0]: return Y[0]
    if t >= X[-1]: return Y[-1]
    i = max(j for j in range(len(X) - 1) if X[j] <= t); h = X[i + 1] - X[i]; u = (t - X[i]) / h
    def m(j):
        if j in (0, len(X) - 1): return 0 * Y[0]
        a, b = (Y[j] - Y[j - 1]) / (X[j] - X[j - 1]), (Y[j + 1] - Y[j]) / (X[j + 1] - X[j]); return np.where(a * b <= 0, 0, 2 * a * b / np.where(a + b == 0, 1, a + b))
    return (2 * u ** 3 - 3 * u * u + 1) * Y[i] + (u ** 3 - 2 * u * u + u) * h * m(i) + (3 * u * u - 2 * u ** 3) * Y[i + 1] + (u ** 3 - u * u) * h * m(i + 1)
