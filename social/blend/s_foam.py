"""Why a running shoe springs back: the sole is foam, fused beads full of closed air bubbles; under the heel they are squeezed flat and push back. Unit 1 mm, shoe cut along y = 0, heel at x = 0, ground z = 0. The close-up block stands at x = 1000."""
from kit import *
import numpy as np
from scipy.spatial import cKDTree
from s_lash import sm
DUR = 13.2; SPP = 32; SHUTTER = .45; S = {}; CUTS = (0., 3.8, 9.7); BG = "#0c6a57"; OX = 1000.; NX, NZ, NY = 760, 96, 26
XS = np.array([-6, 0, 12, 40, 90, 140, 190, 235, 270, 288, 296.]); TOP = np.array([36, 41, 40, 37.5, 34, 31, 28, 27, 31, 37, 41.]); BOT = np.array([17, 9.5, 5.2, 3, 3, 3.2, 3, 4.2, 11, 19, 26.])
def prof(x, Y): from_ = np.interp(x, XS, Y); return from_
def smoothprof(Y):
    x = np.linspace(-6, 296, 600); y = np.interp(x, XS, Y); k = np.hanning(61); k /= k.sum(); return x, np.convolve(np.pad(y, 30, "edge"), k, "valid")
TX, TZ = smoothprof(TOP); BX, BZ = smoothprof(BOT)
def lean(t):
    """the last is stiff: it sinks in by a + b * x, first at the heel, then under the ball of the foot"""
    h = f = 0.
    for t0 in (.95, 10.35):
        u = t - t0; h = max(h, 13.5 * math.sin(math.pi * cl(u / 1.05)) ** 1.2 if 0 < u < 1.05 else 0.); f = max(f, 8.5 * math.sin(math.pi * cl((u - .45) / 1.1)) ** 1.2 if .45 < u < 1.55 else 0.)
    b = (f - h) / 190.; return h - 38 * b, b
def press(x, t):
    """how far the sole is pushed in at x (mm)"""
    a, b = lean(t); d = a + b * x; return np.where(d > 0, d, 0.) if a or b else 0 * x
def pose(t):
    """lift, pitch (toe up positive) and forward move of the shoe"""
    if t < CUTS[1]: return keys(t, (0., 74.), (.95, 0.), (2.35, 0.), (3.1, 22.), (3.8, 96.)), keys(t, (0., .33), (.85, .22), (1.55, 0.), (2.0, 0.), (2.75, -.34), (3.8, -.42)), keys(t, (0., -52.), (.95, 0.), (2.35, 0.), (3.8, 90.))
    return keys(t, (9.6, 92.), (10.35, 0.), (11.7, 0.), (12.3, 30.), (13.2, 118.)), keys(t, (9.6, .30), (10.25, .20), (10.95, 0.), (11.4, 0.), (12.05, -.30), (13.2, -.12)), keys(t, (9.6, -40.), (10.35, 0.), (11.7, 0.), (13.2, 46.))
def beads(P, rng, d, lo, hi, relax=5):
    """evenly loose points in a box, d apart"""
    n = int(np.prod(np.array(hi) - np.array(lo)) / d ** len(lo) * 1.15); C = rng.uniform(lo, hi, (n, len(lo)))
    q = rng.uniform(lo, hi, (n * 40, len(lo)))
    for _ in range(relax): i = cKDTree(C).query(q)[1]; m = np.bincount(i, minlength=n); s = np.stack([np.bincount(i, q[:, k], n) for k in range(len(lo))], 1); C = np.where(m[:, None] > 0, s / np.maximum(m, 1)[:, None], C)
    return C
def cells(P, C):
    """distance to the border between the two nearest points, and which point is nearest"""
    d, i = cKDTree(C).query(P, k=2); a, b = C[i[:, 0]], C[i[:, 1]]; return np.einsum("ij,ij->i", (a + b) / 2 - P, b - a) / (np.linalg.norm(b - a, axis=1) + 1e-9), i[:, 0]
def woodmat():
    m = mat("wood", (.62, .36, .17), .42, 0, Coat_Weight=.25, Coat_Roughness=.25); n, l, b = nodes(m); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (.006, .02, .05); mp.inputs["Rotation"].default_value = (0, .16, 0); l.new(c.outputs["Object"], mp.inputs[0]); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 1.4; a.inputs["Detail"].default_value = 3; l.new(mp.outputs[0], a.inputs["Vector"]); ml = N(n, "Math"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = 58.; l.new(a.outputs[0], ml.inputs[0]); si = N(n, "Math"); si.operation = "SINE"; l.new(ml.outputs[0], si.inputs[0]); f = N(n, "TexNoise"); f.inputs["Scale"].default_value = 1.; f.inputs["Detail"].default_value = 8; m2 = N(n, "Mapping"); m2.inputs["Scale"].default_value = (.05, .6, 1.4); l.new(c.outputs["Object"], m2.inputs[0]); l.new(m2.outputs[0], f.inputs["Vector"]); ad = N(n, "Math"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .22; l.new(si.outputs[0], ad.inputs[0]); l.new(f.outputs[0], ad.inputs[2]); r = N(n, "MapRange"); r.inputs[1].default_value = .2; r.inputs[2].default_value = .85; l.new(ad.outputs[0], r.inputs[0]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.38, .17, .065, 1); mx.inputs[7].default_value = (.80, .52, .27, 1); l.new(r.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"]); return m
def scene():
    rng = np.random.default_rng(3); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .55, rot=2.1, tint=(1., .99, .97), bg=hexc(BG)); foam = S["foam"] = mat("foam", (.90, .885, .85), .50, 0, Subsurface_Weight=.45, Subsurface_Scale=1.6, Subsurface_Radius=(1, .85, .7), Specular_IOR_Level=.35); R = S["R"] = link(D.objects.new("shoe", None)); T_ = S["T"] = link(D.objects.new("lastgroup", None)); T_.parent = R; A = S["A"] = []
    def add(o, p=None): o.parent = p or R; A.append(o); return o
    # midsole: cut face with fused beads, the outside, the top
    C = beads(None, rng, 5.4, (-14, -8, -6), (304, 48, 52)); x = np.linspace(-6., 295.5, NX); v = np.linspace(0, 1, NZ); zb, zt = np.interp(x, BX, BZ), np.interp(x, TX, TZ); X, V_ = np.meshgrid(x, v, indexing="ij"); Z = zb[:, None] + (zt - zb)[:, None] * V_; P = np.stack([X, 0 * X, Z], -1).reshape(-1, 3); e, i = cells(P, C); bulge = 1.25 * (1 - np.clip(1 - e / 2.0, 0, 1) ** 2.2) - 1.25; ed = np.minimum(np.minimum(V_, 1 - V_) * (zt - zb)[:, None], np.minimum(X + 6., 295.5 - X)).ravel(); bulge = bulge + .0; P[:, 1] = -bulge * 1.0 - .9 * 0; P[:, 1] = -(bulge) + 1.0 * np.clip(1 - ed / 1.6, 0, 1) ** 2; S["mid"] = P; o = add(fast(P, lattice(NX, NZ, False), "mid", foam)); shade(o, 180); S["mo"] = o; at = o.data.attributes.new("tint", "FLOAT", "POINT"); at.data.foreach_set("value", rng.random(len(C))[i].astype("f4")); n, l, b = nodes(foam); a = N(n, "Attribute"); a.attribute_name = "tint"; mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.93, .91, .87, 1); mx.inputs[7].default_value = (.84, .82, .78, 1); l.new(a.outputs["Fac"], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"]); no = N(n, "TexNoise"); no.inputs["Scale"].default_value = 1.6; no.inputs["Detail"].default_value = 5; tc = N(n, "TexCoord"); l.new(tc.outputs["Object"], no.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .25; B.inputs["Distance"].default_value = .3; l.new(no.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    w = lambda x: 38 * np.clip(1 - np.clip((8 - x) / 14, 0, 1) ** 2, 0, 1) ** .5 * np.clip(1 - np.clip((x - 250) / 45.5, 0, 1) ** 2.4, 0, 1) ** .5 + 6 * np.exp(-((x - 215) / 40) ** 2) * np.clip((290 - x) / 40, 0, 1); xs = -6. + 301.5 * (.5 - .5 * np.cos(np.pi * np.linspace(0, 1, 300))); q = np.linspace(0, 1, NY); XX, Q = np.meshgrid(xs, q, indexing="ij"); S["side"] = []
    for nme, prf in (("top", (TX, TZ)), ("bot", (BX, BZ))): zz = np.interp(xs, *prf); p = np.stack([XX, .8 + (w(xs)[:, None]) * Q, np.repeat(zz[:, None], NY, 1)], -1).reshape(-1, 3); o = add(fast(p, lattice(300, NY, False), nme, foam)); S["side"].append((o, p, nme))
    z0, z1 = np.interp(xs, BX, BZ), np.interp(xs, TX, TZ); p = np.stack([XX, .8 + w(xs)[:, None] + 3.0 * np.sin(np.pi * Q) * np.clip(w(xs)[:, None] / 14, 0, 1), z0[:, None] + (z1 - z0)[:, None] * Q], -1).reshape(-1, 3); o = add(fast(p, lattice(300, NY, False), "outer", foam)); shade(o, 180); S["side"].append((o, p, "outer"))
    # outsole: rubber feet
    rub = grime(mat("rub", (.022, .022, .025), .5, 0, Specular_IOR_Level=.5), .5, .06); S["lug"] = []
    for i in range(17):
        x0 = 3 + i * 17.2; me = box(13.6, 34, 4.2, .9, 3); o = add(obj("lug", me, rub, 40)); xc = x0 + 6.8; s = (np.interp(xc + 4, BX, BZ) - np.interp(xc - 4, BX, BZ)) / 8.; S["lug"].append((o, xc, np.interp(xc, BX, BZ) - 1.7, math.atan(s)))
    # wooden last inside a knitted upper, both cut open
    L = [(2, 41.5), (-1, 52), (1, 74), (6, 96), (9, 116), (12, 140), (20, 143), (72, 143), (84, 139), (92, 122), (106, 104), (128, 91), (160, 79), (195, 67), (232, 57), (262, 50), (282, 44.5), (289, 40.5), (282, 37), (262, 33.5), (235, 31.0), (190, 32.0), (140, 34.8), (90, 37.8), (40, 41.0), (12, 42)]; pl = np.array([(p[0], p[2]) for p in spline([(a, 0, b_) for a, b_ in L + L[:1]], 9)])[:-1]
    from mathutils.geometry import tessellate_polygon as tess
    def solid(pts, name, m, depth, grow=0., cap=True):
        b = bmesh.new(); k = len(pts); d = np.roll(pts, -1, 0) - np.roll(pts, 1, 0); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.stack([d[:, 1], -d[:, 0]], 1); area2 = (pts[:, 0] * np.roll(pts[:, 1], -1) - np.roll(pts[:, 0], -1) * pts[:, 1]).sum(); nn = nn if area2 > 0 else -nn; rings = []
        for y, s in depth: rings.append([b.verts.new((p[0], y, p[1])) for p in pts + nn * (grow - s)])
        for A_, B_ in zip(rings, rings[1:]): [b.faces.new((A_[j], A_[(j + 1) % k], B_[(j + 1) % k], B_[j])) for j in range(k)]
        if cap: [b.faces.new([rings[0][j] for j in f]) for f in tess([[v.co for v in rings[0]]])]
        bmesh.ops.recalc_face_normals(b, faces=b.faces); me = D.meshes.new(name); b.to_mesh(me); b.free(); return obj(name, me, m, 40)
    prof_y = [(0, 0), (6, .25), (12, 1.0), (18, 2.4), (24, 4.6), (28, 7.0), (30, 8.6)]; S["last"] = add(solid(pl, "last", woodmat(), prof_y), T_); q = add(obj("hinge", lathe([(0, 0), (6, 0), (6.6, .5), (6.6, 1.), (0, 1.)], 48), mat("brass", (.95, .70, .32), .42, 1.), 35), T_); q.rotation_euler = (math.pi / 2, 0, 0); q.location = (62, .8, 112); q = add(obj("slot", box(8.6, 1.2, 1.1), mat("slot", (.1, .06, .02), .6)), T_); q.location = (62, -.1, 112); q.rotation_euler = (0, .5, 0)
    kn = mat("knit", (.90, .13, .075), .78, 0, Sheen_Weight=.35, Sheen_Roughness=.5); n, l, b = nodes(kn); c = N(n, "TexCoord"); wv = N(n, "TexWave", bands_direction="DIAGONAL"); wv.inputs["Scale"].default_value = .32; wv.inputs["Distortion"].default_value = .6; l.new(c.outputs["Object"], wv.inputs[0]); w2 = N(n, "TexWave", bands_direction="X"); w2.inputs["Scale"].default_value = .55; l.new(c.outputs["Object"], w2.inputs[0]); ad = N(n, "Math"); ad.operation = "MULTIPLY"; l.new(wv.outputs[1], ad.inputs[0]); l.new(w2.outputs[1], ad.inputs[1]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .8; B.inputs["Distance"].default_value = .8; l.new(ad.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    sel = pl[(pl[:, 1] > 36.5) | (pl[:, 0] > 240)]; i0 = np.argmin(np.abs(pl[:, 0] - 1) + np.abs(pl[:, 1] - 44)); 
    def shell_(pts, t0, t1, name, m, ys):
        """open strip of cloth round the last: cut edge and outside"""
        d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); d = np.stack([np.convolve(np.pad(d[:, j_], 5, "edge"), np.ones(11) / 11, "valid") for j_ in (0, 1)], 1); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.stack([-d[:, 1], d[:, 0]], 1); k = len(pts); V = []; al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; tp = np.clip(np.minimum(al, al[-1] - al) / 3., 0, 1); tp = np.sqrt(1 - (1 - tp) ** 2); rows = [(t0, 0, -.0), (t1 * .5 + t0 * .5, 0, -.35), (t1, 0, .0)] + [(t1, s, y) for y, s in ys[1:]]
        for t_, s_, y in rows: V.append(np.stack([pts[:, 0] + nn[:, 0] * (t_ * tp - s_), np.full(k, y), pts[:, 1] + nn[:, 1] * (t_ * tp - s_)], -1))
        o = fast(np.stack(V, 1).reshape(-1, 3), lattice(k, len(rows), False), name, m); shade(o, 50); return o
    back = np.array([p for p in pl if p[0] < 13.5 and 43. <= p[1] <= 141.4]); back = back[np.argsort(back[:, 1])]; front = np.array([p for p in pl if (84 < p[0] < 283 and p[1] > np.interp(p[0], [84, 240, 289], [100, 45, 41]))]); front = front[np.argsort(front[:, 0])]; S["cloth"] = [add(shell_(back[::1], .1, 3.4, "heelcup", kn, prof_y), T_), add(shell_(front[::1], .1, 2.8, "vamp", kn, prof_y), T_)]
    lace = mat("lace", (.95, .94, .90), .7, 0, Sheen_Weight=.3)
    for i in range(6): j = int(len(front) * (.10 + .085 * i)); p = front[j]; add(tube([(p[0] + 1.6, y, p[1] + 3.6 - .010 * y ** 2) for y in np.linspace(-.6, 26, 16)], 1.8, "lace", m=lace, res=6), T_)
    ins = add(solid(np.array([(p[0], p[2]) for p in spline([(4, 0, 41.9), (60, 0, 39.9), (120, 0, 36.2), (190, 0, 32.6), (240, 0, 31.5), (270, 0, 34.3)], 8)] + [(p[0], p[2]) for p in spline([(270, 0, 31.0), (240, 0, 27.9), (190, 0, 28.9), (120, 0, 32.4), (60, 0, 36.2), (4, 0, 38.4)], 8)]), "insole", mat("insole", (.10, .30, .62), .8, 0, Sheen_Weight=.3), [(-.12, 0), (30, 0)])); S["ins"] = (ins, np.array([v_.co[:] for v_ in ins.data.vertices]))
    fm_ = mat("floor", tuple(.10 * q for q in hexc(BG)), .8, 0, Specular_IOR_Level=.1); fb = fm_.node_tree.nodes["Principled BSDF"]; fb.inputs["Emission Color"].default_value = (*hexc(BG), 1); fb.inputs["Emission Strength"].default_value = .93; fl = S["floor"] = obj("floor", box(6000, 6000, 4), fm_); fl.location = (0, 0, -48.05); A.append(fl)
    st = obj("step", box(470, 250, 46, 5., 5), mat("step", (.90, .84, .72), .5, 0)); st.location = (120, 62, -23.); A.append(st); lo = decal("logo", lambda u, v: (18 + 118 * u, 0 * u - 63.15, -38.5 + 30.0 * v), hexc(BG), .6); A.append(lo)          # the name stands on the step, not on the shoe
    # close-up: a block of beads, every bead full of closed bubbles
    rng = np.random.default_rng(8); nx, nz = 900, 1150; BWX, BWZ = 25., 32.; x, z = np.linspace(-BWX / 2, BWX / 2, nx), np.linspace(0, BWZ, nz); X, Z = np.meshgrid(x, z, indexing="ij"); P2 = np.stack([X.ravel(), Z.ravel()], 1); CB = beads(None, rng, 6.4, (-20, -8), (20, 40), 8); warp = P2 + .45 * np.stack([np.sin(P2[:, 1] * 1.1 + 1), np.sin(P2[:, 0] * 1.3)], 1); eb, ib = cells(warp, CB); CC = beads(None, rng, .74, (-13.5, -1), (13.5, 33), 4); _, own = cKDTree(CB).query(CC + .45 * np.stack([np.sin(CC[:, 1] * 1.1 + 1), np.sin(CC[:, 0] * 1.3)], 1)); ec = np.empty(len(P2)); 
    d, i = cKDTree(CC).query(P2, k=2); a_, b_ = CC[i[:, 0]], CC[i[:, 1]]; ec = np.einsum("ij,ij->i", (a_ + b_) / 2 - P2, b_ - a_) / (np.linalg.norm(b_ - a_, axis=1) + 1e-9); ec = np.minimum(ec, eb * .9 - .05); dp = rng.uniform(.30, .62, len(CC))[i[:, 0]]; pit = dp * np.clip((ec - .045) / .20, 0, 1) ** .55; Yc = pit + .55 * np.clip(1 - eb / .30, 0, 1) ** 1.5 - .35 * np.clip(eb / 2.2, 0, 1) ** .6; S["blk"] = (P2, Yc); fm = mat("cells", (.93, .91, .86), .38, 0, Subsurface_Weight=.6, Subsurface_Scale=.5, Subsurface_Radius=(1, .85, .7), Coat_Weight=.15, Coat_Roughness=.2); o = S["bo"] = fast(np.stack([OX + P2[:, 0], Yc, P2[:, 1]], -1), lattice(nx, nz, False), "block", fm); shade(o, 180); st = mat("plate", (.62, .36, .17), .4); S["plate"] = obj("plate", box(60, 30, 14, .6, 4), woodmat(), 40); S["base"] = obj("base", box(60, 30, 14, .6, 4), rub, 40); S["base"].location = (OX, 13.5, -7.05); S["B"] = [o, S["plate"], S["base"]]
    S["LA"] = [area((-180, -420, 420), (140, 0, 40), 230, 4200000, (1., .97, .93)), area((560, -200, 240), (140, 0, 50), 170, 2600000, (.92, .95, 1.)), area((160, 380, 330), (140, 0, 60), 200, 2900000, (1., .96, .92))]; S["LB"] = [area((OX - 46, -46, 58), (OX, 0, 15), 26, 56000, (1., .97, .93)), area((OX + 52, -30, 18), (OX, 0, 14), 20, 17000, (.90, .94, 1.)), area((OX, -70, 6), (OX, 0, 15), 30, 9000, (1., .97, .94))]; S["cam"] = Cam(26)
def squash(P, t):
    """rest points of the shoe's sole -> pushed in; the ground side stays, the top comes down"""
    x, z = P[:, 0], P[:, 2]; d = press(x, t); zb, zt = np.interp(x, BX, BZ), np.interp(x, TX, TZ); k = np.clip((z - zb) / (zt - zb), 0, 1.3); f = k ** .9; Q = P.copy(); Q[:, 2] = z - d * f; Q[:, 1] = P[:, 1] - .16 * d * np.sin(np.pi * np.clip(k, 0, 1)) * (P[:, 1] < 4) + .30 * d * np.sin(np.pi * np.clip(k, 0, 1)) * (P[:, 1] > 20); return Q
def frame(t):
    k = max(i for i in range(3) if t >= CUTS[i] - 1e-6); mac = k == 1; [setattr(o, "hide_render", mac) for o in (*S["A"], *S["LA"])]; [setattr(o, "hide_render", not mac) for o in (*S["B"], *S["LB"])]; c = S["cam"]
    if not mac:
        up, pit, fwd = pose(t); setv(S["mo"].data, squash(S["mid"], t)); [setv(o.data, squash(p, t)) for o, p, _ in S["side"]]; ins, p = S["ins"]; setv(ins.data, squash(p, t)); a_, b_ = lean(t); S["T"].location = (0, 0, -a_); S["T"].rotation_euler = (0, math.atan(b_), 0)
        for o, xc, zc, a in S["lug"]: o.location = (xc, 17.4, zc); o.rotation_euler = (0, -a, 0)
        # the shoe turns round its heel on landing and round its toe when leaving
        px = 14. if pit > 0 else 262.; pz = np.interp(px, BX, BZ) - 3.6; R = S["R"]; ca, sa = math.cos(pit), math.sin(pit); R.rotation_euler = (0, -pit, 0); R.location = (px - (px * ca - pz * sa) + fwd, 0, max(0, up) + pz - (px * sa + pz * ca) + .35)
        low = min(float((R.location.z + (x_ * sa + (z_ - 2.2) * ca))) for x_, z_ in ((xc, zc) for _, xc, zc, _ in S["lug"])); R.location.z += max(0., -low + .1); z = seg(t, CUTS[k], CUTS[k] + 3.8)
        if k == 0: c.at((-440 + 200 * z, -600 - 40 * z, 210 - 50 * z), (92 + 2 * z, 12, 70 - 6 * z), 26, focus=(70, 0, 30), fstop=2.2)
        else: c.at((-330 + 60 * z, -680 - 200 * z, 190 + 20 * z), (100 + 42 * z, 10, 70 + 16 * z), 26, focus=(90, 0, 40), fstop=2.2)
        return
    u = t - CUTS[1]; w = .5 - .5 * math.cos(2 * math.pi * cl((u - .5) / 2.55)) if u < 3.05 else .5 - .5 * math.cos(2 * math.pi * cl((u - 3.25) / 2.3)); w = w ** 1.15; s = .50 * w; P2, Y = S["blk"]; H = 32.; z = P2[:, 1]; bump_ = .06 * np.sin(P2[:, 0] * .9 + z * .7) * w; k_ = z / H; zz = z * (1 - s) - .9 * w * np.sin(np.pi * k_) * np.sin(P2[:, 0] * .45 + 1.) * .5 + bump_; X = P2[:, 0] * (1 + .10 * w * np.sin(np.pi * k_)); V = np.stack([OX + X, Y * (1 - .15 * w) - 1.3 * w * np.sin(np.pi * k_) ** .8, zz], -1); setv(S["bo"].data, V); S["plate"].location = (OX, 13.5, H * (1 - s) + 7.05); z = io(seg(t, 3.8, 7.6)); c.at((OX + 5 - 7 * z, -62 + 25 * z, 17 - 4 * z), (OX - .5 * z, 0, 13.5 - 4.2 * z), 26, focus=(OX, -.4, 11 - 2 * z), fstop=1.2)
