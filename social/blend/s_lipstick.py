"""How a lipstick comes out of its case: cap off, base turned, the case slides away: two pins of the cup ride in a spiral. Then one stroke on paper. Unit: millimetres."""
from kit import *
import numpy as np
DUR = 13.6; SPP = 40; SHUTTER = .4; S = {}; CUTS = (0., 10.0, 13.6); BG = "#f7b7c6"; LEAD, UP = 16., 17.; R, L, K = 5.7, 27., 1.05; W = np.array([1000., 0., 0.]); NX, NY = 300, 46
def ring(prof, m, n=144, flute=0., nf=30, name="ring"):
    """closed profile [(r, z)..] turned round z; the outer wall may be fluted"""
    k = len(prof); a = np.linspace(0, 2 * np.pi, n, endpoint=False); p = np.array(prof, float); rm = p[:, 0].max(); w = np.clip((p[:, 0] - rm + .6) / .6, 0, 1); r = p[:, 0][:, None] - flute * w[:, None] * (.5 - .5 * np.cos(nf * a))[None] ** 1.4
    V = np.stack([r * np.cos(a), r * np.sin(a), np.repeat(p[:, 1][:, None], n, 1)], -1).reshape(-1, 3); F = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % k) * n + (j + 1) % n, ((i + 1) % k) * n + j) for i in range(k) for j in range(n)]
    o = fast(V, F, name, m); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return shade(o, 40)
def band(r0, r1, th, zf, m, bev=.12):
    """a wall that follows theta -> (bottom, top): used for the spiral strips and the two half tubes"""
    n = len(th); q = []
    for t, (a, b) in zip(th, zf):
        for r, z in ((r0 + bev, a), (r1 - bev, a), (r1, a + bev), (r1, b - bev), (r1 - bev, b), (r0 + bev, b), (r0, b - bev), (r0, a + bev)): q.append((r * math.cos(t), r * math.sin(t), z))
    F = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(n - 1) for j in range(8)]; e = (n - 1) * 8; F += [(0, 1, 2, 3), (0, 3, 4, 7), (4, 5, 6, 7), (e, e + 1, e + 2, e + 3), (e, e + 3, e + 4, e + 7), (e + 4, e + 5, e + 6, e + 7)]
    o = fast(np.array(q), F, "band", m); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return shade(o, 40)
def ztop(x, y):
    s = L - K * (x + R * .55) - .030 * y * y; h = L - .055 * (x + R) ** 2 - .02 * y * y; k = 2.2; d = np.clip(.5 + .5 * (h - s) / k, 0, 1); return h * (1 - d) + s * d - k * d * (1 - d)      # slanted face running into a round tip
def bullet(m):
    n = 128; a = np.linspace(0, 2 * np.pi, n, endpoint=False); rows = []; e = .55
    for u in np.linspace(0, 1, 40): x, y = R * np.cos(a), R * np.sin(a); rows.append(np.stack([x, y, u * (ztop(x, y) - e)], -1))
    for q in np.linspace(.15, math.pi / 2, 7): r = R - e * (1 - math.cos(q)); x, y = r * np.cos(a), r * np.sin(a); rows.append(np.stack([x, y, ztop(x, y) - e + e * math.sin(q)], -1))
    for r in np.linspace(R - e, .02, 30)[1:]: x, y = r * np.cos(a), r * np.sin(a); rows.append(np.stack([x, y, ztop(x, y)], -1))
    V = np.concatenate(rows); return fast(V, lattice(len(rows), n), "bullet", m)
def wax(name, col):
    m = mat(name, col, .30, 0, Subsurface_Weight=.16, Subsurface_Scale=1.1, Coat_Weight=.35, Coat_Roughness=.22); m.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (1., .25, .18); return grime(m, .55, .05, .06)
def streak(m):
    me = grid(NX, NY, "streak"); o = obj("streak", me, m); u = np.linspace(0, 1, NX); v = np.linspace(-1, 1, NY); rng = np.random.default_rng(5); f = lambda x, s: sum(np.sin(x * k + s * j) / k ** .7 for k, j in ((7., 1.3), (17., 2.1), (41., 3.7), (89., .7)))
    ridg = sum(a * np.sin(v[None] * k + p + .6 * f(u, p)[:, None] * .2) for a, k, p in ((.040, 6., .3), (.028, 17., 1.9), (.026, 43., 4.))); thin = np.clip((np.abs(v)[None] - .74) / .26, 0, 1)
    y = v[None] * (4.7 + .14 * f(u, 1.)[:, None] * np.sign(v)[None] + .10 * f(u, 4.)[:, None]); h = .20 + ridg * 1.5 - .15 * thin ** 2; h[:, 0] = h[:, -1] = -.02; S["sk"] = (u, y, h, me); return o
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; vs.exposure = -.1; world("studio", .62, rot=1.9, tint=(1., .97, .97), bg=hexc(BG)); A = S["A"] = []; B = S["B"] = []
    plum = mat("plum", "#3a0d26", .16, 0, Coat_Weight=1., Coat_Roughness=.05); gold = grime(mat("gold", (.93, .66, .36), .17, 1.), 3., .04); white = mat("white", "#f3f0ee", .38, 0, Subsurface_Weight=.12, Subsurface_Scale=.8); blue = mat("blue", "#1f7fd6", .36, 0, Coat_Weight=.3); yel = mat("yel", "#ffb400", .34, 0, Coat_Weight=.4); red = wax("red", "#b3122f")
    P = lambda o, p=None, L_=A: (setattr(o, "parent", p) if p else None, L_.append(o), o)[2]
    base = S["base"] = link(D.objects.new("base", None)); col = S["col"] = link(D.objects.new("col", None)); turn = S["turn"] = link(D.objects.new("turn", None)); cup = S["cup"] = link(D.objects.new("cup", None)); cup.parent = turn
    bs = [(8.35, 1.6), (8.35, 21.6), (9.3, 21.6), (9.5, 21.4), (9.5, .6), (9.0, .1), (.01, .1), (.01, 1.6)]; P(ring(bs, plum, 240, .34), base); P(ring([(8.7, 20.6), (8.7, 22.1), (9.62, 22.1), (9.75, 21.95), (9.75, 20.75), (9.62, 20.6)], gold, 160), base)
    P(ring([(8.2, 21.), (8.2, 35.7), (8.32, 35.9), (8.55, 35.9), (8.7, 35.7), (8.7, 21.)], gold, 160), col)
    cap = S["cap"] = P(ring([(8.95, 22.3), (8.95, 60.), (.01, 60.), (.01, 62.), (8.9, 62.), (9.5, 61.4), (9.5, 22.5), (9.3, 22.3)], plum, 240, .34))
    # the spiral that stands still: two strips with a gap between them, held by a ring at each end
    g = 1.05; z0, z1 = 5., 33.5; th = np.linspace(-.8, (z1 - z0 + 8) / LEAD * 2 * np.pi, 280)
    for j in range(2):
        zf = []
        for t in th: b = z0 - 6 + LEAD * t / (2 * np.pi) + g; zf.append((min(max(b, z0 - 1.2), z1 + 1.1), max(min(b + LEAD / 2 - 2 * g, z1 + 1.3), z0 - 1.2)))
        q = [(t, z) for t, z in zip(th, zf) if z[1] - z[0] > .26]; P(band(7.25, 8.0, [t + j * np.pi - 1.35 for t, _ in q], [z for _, z in q], white))
    for a, b in ((3.2, 5.2), (33.3, 35.2)): P(ring([(7.25, a), (7.25, b), (7.4, b + .12), (7.95, b + .12), (8.1, b), (8.1, a), (7.95, a - .12), (7.4, a - .12)], white))
    # the tube that turns with the base: two upright slots
    w = 1.0 / 6.8
    for j in range(2): tt = np.linspace(w, np.pi - w, 70) + j * np.pi; P(band(6.42, 7.08, tt, [(2.2, 34.4)] * 70, blue), turn)
    P(ring([(6.42, 1.8), (6.42, 4.), (7.08, 4.), (7.08, 1.8)], blue), turn)
    # the cup with its two pins, and the lipstick in it
    P(ring([(5.72, 1.2), (5.72, 8.6), (5.85, 8.8), (6.1, 8.8), (6.28, 8.6), (6.28, .2), (6.1, 0.), (.01, 0.), (.01, 1.2)], yel), cup)
    for j in range(2):
        pin = obj("pin", lathe([(0, 0), (.80, 0), (.80, 2.05), (.62, 2.25), (0, 2.25)], 40), yel, 40); P(pin, cup); a = j * math.pi; pin.location = (6.1 * math.cos(a), 6.1 * math.sin(a), 3.); pin.rotation_euler = (0, math.pi / 2, a)
    b = P(bullet(red), cup); b.location.z = 1.3; b.rotation_euler.z = 2.4
    back = mat("back", BG, .9, 0, Emission_Color=hexc(BG), Emission_Strength=.62); pf = [(-900, 0), (200, 0)] + [(200 + 300 * math.sin(a), 300 - 300 * math.cos(a)) for a in np.linspace(.08, math.pi / 2, 24)] + [(500, 1500)]
    def sweep(bm):
        X, Y = [[bm.verts.new((x, y, z)) for y, z in pf] for x in (-1500, 1500)]
        for i in range(len(pf) - 1): bm.faces.new((X[i], Y[i], Y[i + 1], X[i + 1]))
    S["back"] = P(shade(obj("back", bm_mesh("back", sweep), back), 60))
    # second set: paper, stroke, the same lipstick upside down
    pap = grime(mat("paper", "#fbe3e8", .82), .9, .06, .22); P(obj("paper", box(900, 900, 2.), pap), None, B).location = tuple(W + (0, 0, -1.)); sk = P(streak(wax("smear", "#b3122f")), None, B); sk.location = tuple(W)
    ho = S["hold"] = link(D.objects.new("hold", None)); q = P(bullet(red), ho, B); q.location.z = -L
    for pr, m, n, f in (([(5.72, -21.), (5.72, -14.), (6.28, -14.), (6.28, -21.)], yel, 144, 0), ([(8.2, -29.), (8.2, -14.6), (8.32, -14.4), (8.55, -14.4), (8.7, -14.6), (8.7, -29.)], gold, 160, 0), ([(8.7, -30.), (8.7, -28.4), (9.62, -28.4), (9.75, -28.55), (9.75, -29.75), (9.62, -30.)], gold, 160, 0), ([(.01, -52.), (.01, -29.), (9.3, -29.), (9.5, -29.2), (9.5, -51.4), (9.0, -52.)], plum, 240, .34)): P(ring(pr, m, n, f), ho, B)
    A += [area((-95, -120, 130), (0, 0, 28), 60, 260000, (1, .97, .94)), area((130, -60, 70), (0, 0, 28), 70, 120000, (.94, .96, 1)), area((20, 110, 110), (0, 0, 40), 60, 170000, (1, .93, .93))]
    B += [area(tuple(W + (60, 70, 90)), tuple(W), 46, 170000, (1, .97, .94)), area(tuple(W + (-90, 30, 60)), tuple(W), 60, 70000, (.95, .97, 1))]; S["cam"] = Cam(30)
def rise(t): return keys(t, (1.55, 0.), (3.15, 1.), (4.75, 1.), (6.0, .0), (6.25, 0.), (8.7, 1.))
def frame(t):
    ti = bpy.context.scene.frame_current / 25. + 1e-6; sh = int(ti >= CUTS[1]); t = min(max(t, CUTS[sh]), CUTS[sh + 1] - 1e-4); c = S["cam"]
    for o in S["A"]: o.hide_render = sh == 1
    for o in S["B"]: o.hide_render = sh != 1
    if sh:
        s = keys(t, (10.75, 0.), (12.45, 1.)); lift = keys(t, (10., 1.), (10.7, 0.), (12.45, 0.), (13.3, 1.)); x = lerp(21., -21., s); H = S["hold"]; al = math.atan(K); th = math.pi - al - .10 + .05 * math.sin(s * 3); p = Vector((-.55, 0, ztop(-.55, 0.) - L)); H.rotation_mode = "XYZ"; H.rotation_euler = (0, th, 0); r = Matrix.Rotation(th, 3, "Y") @ p
        H.location = tuple(W + (x - r.x - 10 * lift * (1 if t < 11.5 else 3.6), 0, -r.z - .02 + 15 * lift)); u, y, h, me = S["sk"]; v = np.linspace(-1, 1, NY)[:, None]; E0 = 24.5 + 0 * v; X = E0 - 49.5 * u[None] ** 1.; lim = (x - 1.5 + 0 * v) if t > 10.7 else 99. + 0 * v; k = X < lim; X = np.where(k, lim, X); co = np.zeros((NY, NX, 3)); co[..., 0] = X; ro = lambda d: np.sqrt(np.clip(1 - (1 - np.clip(d, 0, 1)) ** 2, .0004, 1)); co[..., 1] = y.T * ro((24.5 - X) / 3.8) * (ro((X - (x - 1.5)) / 2.6) if t > 10.7 else 1.); hh = h.T * np.clip((E0 - X) / 2.2, 0, 1) ** .6 * np.clip((X - lim) / .3 + .15, 0, 1); co[..., 2] = np.where(k, -.05, hh)
        if t < 10.72: co[..., 2] = -.3
        setv(me, co.reshape(-1, 3)); e = keys(t, (10., 0.), (13.6, 1.)); c.at(tuple(W + (26 - 4 * e, 52 - 5 * e, 118)), tuple(W + (-3, 1, 2)), 33, focus=tuple(W + (x + 3, 0, 1)), fstop=2.8, upv=(1, .16, 0)); return
    q = rise(t); ph = q * UP / LEAD * 2 * math.pi; S["turn"].rotation_euler.z = ph - 1.35; S["base"].rotation_euler.z = ph; S["cup"].location.z = 4. + UP * q
    # the pins must sit in the gap of the spiral: height 7 + UP q at angle ph - 1.35
    gone = keys(t, (3.45, 0.), (4.55, 1.), (8.95, 1.), (9.9, 0.)); S["base"].location.z = -75 * gone ** 1.5; S["col"].location.z = 78 * gone ** 1.5; cp = keys(t, (.45, 0.), (1.45, 1.)); S["cap"].location = (6 * cp ** 2, 0, 88 * cp ** 1.4); S["cap"].rotation_euler = (0, .10 * cp ** 2, 0); S["cap"].hide_render = cp > .995
    a = keys(t, (0, -.30), (3.2, -.16), (6.0, .10)) + (.90 * ph if t > 6.1 else 0.) + keys(t, (8.7, 0.), (9.9, 2 * math.pi - .26 - .90 * UP / LEAD * 2 * math.pi)); d = keys(t, (0, 205.), (3.3, 188.), (4.7, 118.), (6.3, 74.), (8.5, 82.), (9.8, 170.)); z = keys(t, (0, 33.), (1.5, 31.), (3.3, 29.), (4.7, 22.), (6.3, 13.), (8.6, 24.), (9.8, 30.)); el = keys(t, (0, 20.), (3.3, 34.), (4.7, 26.), (6.3, 13.), (8.6, 20.), (9.8, 34.))
    S["back"].rotation_euler.z = a; c.at((d * math.sin(a), -d * math.cos(a), z + el), (0, 0, z), 29, focus=(0, -8, z), fstop=keys(t, (3.3, 5.), (6.3, 2.6), (8.6, 3.), (9.8, 5.)))
