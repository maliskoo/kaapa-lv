"""How a phone knows it was turned: phone turned, into its motion sensor (a loose silicon plate on springs), the plate slides down, the picture follows. Phone in mm, sensor in tenths of a mm."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw
DUR = 14.0; SPP = 44; SHUTTER = .35; S = {}; CUTS = (0., 2.5, 10.1, 14.); BG = "#1f6bdb"; SW, SH = 67., 145.; OFF = np.array([1000., 0., 0.])
def merge(boxes, name, m, bev=.02):
    """many axis-parallel blocks (x0, x1, y0, y1, z0, z1) as one mesh; returns object and resting points"""
    q = np.array(boxes, float); n = len(q); u = np.array([(0, 0), (1, 0), (1, 1), (0, 1)]); V = []; F = []
    for x0, x1, y0, y1, z0, z1 in q:
        k = len(V); b = min(bev, (x1 - x0) * .3, (y1 - y0) * .3, (z1 - z0) * .3)
        for z, i in ((z0, 0), (z1 - b, 0), (z1, b)): V += [(x0 + i, y0 + i, z), (x1 - i, y0 + i, z), (x1 - i, y1 - i, z), (x0 + i, y1 - i, z)]
        for a in (0, 4): F += [(k + a + j, k + a + (j + 1) % 4, k + a + 4 + (j + 1) % 4, k + a + 4 + j) for j in range(4)]
        F.append((k + 8, k + 9, k + 10, k + 11))
    P = np.array(V); return fast(P + OFF, F, name, m, smooth=False), P
def sheet(rects, z0, z1, name, m, holes=()):
    """one flat etched part: the union of rectangles (x0, x1, y0, y1) minus holes, straight walls; returns object and resting points"""
    q = np.array(rects, float); h = np.array(holes, float).reshape(-1, 4); xs, ys = (np.unique(np.round(np.concatenate([q[:, i:i + 2].ravel(), h[:, i:i + 2].ravel()]), 5)) for i in (0, 2)); cx, cy = (xs[1:] + xs[:-1]) / 2, (ys[1:] + ys[:-1]) / 2; X, Y = np.meshgrid(cx, cy); inn = lambda L: np.any([(X > a) & (X < b) & (Y > c) & (Y < d) for a, b, c, d in L], 0) if len(L) else np.zeros_like(X, bool); on = np.pad(inn(q) & ~inn(h), 1); V, F, ix = [], [], {}
    def v(i, j, z):
        k = (i, j, z)
        if k not in ix: ix[k] = len(V); V.append((xs[i], ys[j], z))
        return ix[k]
    for j in range(len(cy)):
        for i in range(len(cx)):
            if not on[j + 1, i + 1]: continue
            F.append((v(i, j, z1), v(i + 1, j, z1), v(i + 1, j + 1, z1), v(i, j + 1, z1)))
            for (a, b), (dj, di) in ((((i, j), (i + 1, j)), (-1, 0)), (((i + 1, j), (i + 1, j + 1)), (0, 1)), (((i + 1, j + 1), (i, j + 1)), (1, 0)), (((i, j + 1), (i, j)), (0, -1))):
                if not on[j + 1 + dj, i + 1 + di]: F.append((v(*a, z0), v(*b, z0), v(*b, z1), v(*a, z1)))
    P = np.array(V); return fast(P + OFF, F, name, m, smooth=False), P
def edged(name, col, rough, metal, **k):
    """metal whose edges catch the light, with the fine grain of etched silicon"""
    m = mat(name, col, rough, metal, **k); n, l, b = nodes(m); bv = N(n, "Bevel"); bv.samples = 6; bv.inputs[0].default_value = .035; c = N(n, "TexCoord"); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = 2.2; g.inputs["Detail"].default_value = 8; l.new(c.outputs["Object"], g.inputs["Vector"]); bp = N(n, "Bump"); bp.inputs["Strength"].default_value = .10; bp.inputs["Distance"].default_value = .06; l.new(g.outputs[0], bp.inputs["Height"]); l.new(bv.outputs[0], bp.inputs["Normal"]); l.new(bp.outputs[0], b.inputs["Normal"]); return m
def board():
    """solder mask with traces and vias, 40 px to the unit"""
    W = 2400; im = Image.new("L", (W, W), 60); d = ImageDraw.Draw(im); R = random.Random(3)
    for _ in range(150):
        x, y = R.randrange(0, W, 24), R.randrange(0, W, 24); w = R.choice([5, 5, 7, 12]); P = [(x, y)]; a = R.randrange(4)
        for _ in range(R.randint(2, 5)): L = R.randrange(80, 560, 24); dx, dy = [(1, 0), (0, 1), (-1, 0), (0, -1)][a]; x += dx * L; y += dy * L; P.append((x, y)); s = R.choice([-1, 1]); k = R.randrange(24, 120, 24); ex, ey = [(1, 0), (0, 1), (-1, 0), (0, -1)][(a + s) % 4]; x += (dx + ex) * k; y += (dy + ey) * k; P.append((x, y)); a = (a + R.choice([0, s])) % 4
        d.line(P, fill=128, width=w, joint="curve")
        for p in (P[0], P[-1]): d.ellipse([p[0] - 13, p[1] - 13, p[0] + 13, p[1] + 13], fill=235); d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=0)
    im.save("/tmp/tilt-pcb.png")
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .75, rot=2.4, tint=(.97, .99, 1.))
    A, B = [], []; k = len(D.objects)
    # the phone
    alu = mat("alu", (.60, .64, .70), .26, 1.); glass = mat("glass", (.004, .004, .005), .03, 0, Coat_Weight=1., Coat_Roughness=.02); wall = obj("wall", box(1400, 1400, 2), mat("wall", BG, .7)); wall.location.z = -62; A.append(wall)
    root = link(D.objects.new("phone", None)); S["phone"] = root; P = lambda o: (setattr(o, "parent", root), A.append(o), o)[-1]
    P(obj("body", prism(rrect(72.4, 151, 11.5, 14), -3.9, 3.7, "body", 1.5, 5), alu, 40)); P(obj("front", prism(rrect(70.4, 149, 10.6, 14), 3.6, 3.95, "front", .25, 3), glass, 40))
    for y, h in ((34, 9), (14, 17)): o = P(obj("key", box(1.4, h, 2.6, .5, 3), alu, 40)); o.location = (36.3, y, 0)
    scr = mat("scr", (.004, .004, .005), .03, 0, Coat_Weight=1., Coat_Roughness=.015); n, l, b = nodes(scr); c = N(n, "TexCoord"); mp = N(n, "Mapping", vector_type="TEXTURE"); l.new(c.outputs["Object"], mp.inputs[0]); ad = N(n, "VectorMath", operation="ADD"); ad.inputs[1].default_value = (.5, .5, 0); l.new(mp.outputs[0], ad.inputs[0]); ti = N(n, "TexImage"); ti.image = image(os.path.join(HERE, "..", "data", "tilt-photo.jpg"), False); ti.extension = "CLIP"; ti.interpolation = "Cubic"; l.new(ad.outputs[0], ti.inputs[0]); l.new(ti.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.05; S["map"] = mp
    P(obj("screen", prism(rrect(SW, SH, 9., 14), 3.93, 3.975, "screen"), scr)); P(obj("cam", prism([(2. * math.cos(q), 66 + 2. * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)], 3.97, 3.985, "cam"), glass))
    A += [area((-170, 150, 240), (0, 0, 0), 120, 560000, (1, .98, .95)), area((210, -60, 170), (0, 0, 0), 120, 300000, (.92, .96, 1))]
    # the sensor on its board
    board(); O = Vector(OFF); E = lambda o, p=(0, 0, 0): (setattr(o, "location", O + Vector(p)), B.append(o), o)[-1]
    pcb = mat("pcb", "#0b2f6b", .30, 0, Coat_Weight=.6, Coat_Roughness=.12); n, l, b = nodes(pcb); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1 / 120, 1 / 120, 1); mp.inputs["Location"].default_value = (.5, .5, 0); l.new(c.outputs["Object"], mp.inputs[0]); t = N(n, "TexImage"); t.image = image("/tmp/tilt-pcb.png"); t.interpolation = "Cubic"; l.new(mp.outputs[0], t.inputs[0]); r = N(n, "ValToRGB"); e = r.color_ramp.elements; e[0].position = .24; e[0].color = (*hexc("#0a2a63"), 1); e[1].position = .5; e[1].color = (*hexc("#1c55b4"), 1); g = e.new(.8); g.color = (*hexc("#e9b765"), 1); l.new(t.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"]); mr = N(n, "MapRange"); mr.inputs[1].default_value = .7; mr.inputs[2].default_value = .85; l.new(t.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Metallic"]); bp = N(n, "Bump"); bp.inputs["Strength"].default_value = .5; bp.inputs["Distance"].default_value = .25; l.new(t.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"])
    E(obj("pcb", box(120, 120, 6), pcb), (0, 0, -3))
    tin = mat("tin", (.82, .83, .85), .22, 1.); cer = mat("cer", "#b48a5e", .5); blk = grime(mat("blk", (.022, .022, .025), .5), .6, .1, .08); wht = mat("wht", (.75, .76, .78), .6); R = random.Random(12); used = [(-17, 17, -20, 20)]
    for i in range(420):
        kind = R.choice("sssssrrq"); w, h, z = dict(s=(10, 5, 5), r=(6, 3, 3), q=(R.choice([18, 24]), R.choice([18, 24]), 7))[kind]; rot = R.random() < .5; ww, hh = (h, w) if rot else (w, h); x, y = R.uniform(-56, 56), R.uniform(-56, 56)
        if any(x - ww / 2 < b_ + 2 and x + ww / 2 > a_ - 2 and y - hh / 2 < d_ + 2 and y + hh / 2 > c_ - 2 for a_, b_, c_, d_ in used): continue
        used.append((x - ww / 2, x + ww / 2, y - hh / 2, y + hh / 2))
        if kind == "q": E(obj("ic", box(w, h, z, .5, 3), blk, 40), (x, y, z / 2 + .4)); [E(obj("ld", box(.9, 1.6, .5, .1, 1), tin), (x + dx, y + sg * (h / 2 + .5), .3)) for dx in np.arange(-w / 2 + 2, w / 2 - 1, 2.2) for sg in (1, -1)]; continue
        o = E(obj("smd", box(w * .56, h * .96, z, .3, 2), cer if kind == "s" else blk, 40), (x, y, z / 2 + .2)); o.rotation_euler.z = math.pi / 2 if rot else 0
        for sg in (1, -1): q = E(obj("tm", box(w * .24, h, z * 1.04, .45, 3), tin, 40), (x + (0 if rot else sg * w * .38), y + (sg * w * .38 if rot else 0), z / 2 + .2)); q.rotation_euler.z = math.pi / 2 if rot else 0
    cera = mat("cera", (.045, .047, .055), .45); outl, inn = rrect(25, 30, 1.2, 6), rrect(21, 26, .8, 6); E(obj("case", box(25, 30, 2.4, .2, 2), cera, 40), (0, 0, 1.4))
    for w, h, x, y in ((2, 30, -11.5, 0), (2, 30, 11.5, 0), (21, 2, 0, -14), (21, 2, 0, 14)): E(obj("wall", box(w, h, 5.4, .15, 2), cera, 40), (x, y, 5.))
    lid = E(obj("lid", prism(rrect(24.4, 29.4, 1.1, 8), 0, .7, "lid", .22, 3), edged("lid", (.80, .81, .84), .30, 1.), 40), (0, 0, 7.75)); S["lid"] = lid; decal("logo", lambda u, v: (-8.4 + 16.8 * u, -2.13 + 4.26 * v, 0 * u + .715), (.16, .165, .18), .55, .6, parent=lid)
    si = mat("si", (.30, .31, .34), .16, .85); sub = mat("sub", (.10, .09, .14), .12, .4, Coat_Weight=.4); [setattr(sub.node_tree.nodes["Principled BSDF"].inputs[k_], "default_value", v) for k_, v in (("Thin Film Thickness", 330.), ("Thin Film IOR", 1.5))]
    E(obj("die", box(17, 19.6, 1.6, .06, 2), si, 40), (0, 0, 3.4)); Z = 4.2; E(obj("sub", box(15.6, 13.2, .04, .01, 1), sub), (0, 0, Z + .02))
    gold = mat("gold", (1., .74, .34), .2, 1.); pads = []
    for sg in (1, -1):
        for i in range(9): x = -6.4 + i * 1.6; pads.append((x - .42, x + .42, sg * 8.3 - .42, sg * 8.3 + .42, Z, Z + .08)); pads.append((x * 1.25 - .55, x * 1.25 + .55, sg * 11.7 - .6, sg * 11.7 + .6, 2.6, 2.75)); B.append(tube([tuple(OFF + np.array((x + (x * .25) * q, sg * (8.3 + 3.4 * q), Z + .1 + 2.1 * math.sin(math.pi * q ** .62) * (1 - .25 * q) - (Z - 2.7) * q ** 2))) for q in np.linspace(0, 1, 16)], .13, "wire", m=gold, res=5))
    o, _ = merge(pads, "pads", gold); B.append(o)
    # fixed frame and fixed fingers, moving plate with fingers, springs
    z0, z1 = Z + .34, Z + .92; fix = edged("fix", (.72, .75, .80), .24, .95); mov = edged("mov", (1., .27, .075), .34, .55, Coat_Weight=.5, Coat_Roughness=.2); n10 = [-3.6 + .8 * i for i in range(10)]; fx, mv, spg = [], [], []
    for sg in (1, -1):
        fx.append(tuple([-5.2, 5.2] + sorted([sg * 5.25, sg * 5.95])))
        for x in n10: mv.append(tuple([x - .07, x + .07] + sorted([sg * 2.9, sg * 4.85]))); fx += [tuple([x + d - .07, x + d + .07] + sorted([sg * 3.3, sg * 5.3])) for d in (-.27, .27)]
        fx.append(tuple(sorted([sg * 5.85, sg * 6.9]) + [-3.2, 3.2]))
        for up in (1, -1):
            w = .06; yy = lambda a, b_: sorted([up * a, up * b_]); sx = lambda a, b_: sorted([sg * a, sg * b_])
            for a, b_, c_, d_ in ((3.95, 4.42, .5 - w, .5 + w), (4.36, 4.48, .5 - w, 2.9 + w), (4.36, 4.92, 2.9 - w, 2.9 + w), (4.80, 4.92, .5 - w, 2.9 + w), (4.80, 5.36, .5 - w, .5 + w), (5.24, 5.36, .5 - w, 2.9 + w), (5.24, 5.95, 2.9 - w, 2.9 + w)): spg.append(tuple(sx(a, b_) + yy(c_, d_)))
    hx = np.arange(-3.4, 3.5, .85); hy = np.arange(-2.3, 2.4, .92); hr = .17; mv.append((-4., 4., -3., 3.)); hol = [(x - hr, x + hr, y - hr, y + hr) for x in hx for y in hy]
    o, _ = sheet(fx, Z, z1, "fixed", fix); B.append(o); o, _ = sheet(mv, z0, z1, "mass", mov, hol); B.append(o); S["mass"] = o; o, p = sheet(spg, z0 + .02, z1 - .02, "springs", mov); B.append(o); S["spr"] = (o, p)
    B += [area(tuple(OFF + (-60, 50, 70)), tuple(OFF), 40, 62000, (1, .97, .93)), area(tuple(OFF + (70, 30, 50)), tuple(OFF), 34, 36000, (.90, .95, 1)), area(tuple(OFF + (0, -30, 85)), tuple(OFF), 26, 15000, (1, 1, 1))]; S["A"], S["B"] = A, B; S["cam"] = Cam(30)
def frame(t):
    ti = bpy.context.scene.frame_current / 25. + 1e-6; sh = sum(ti >= c for c in CUTS[1:3]); t = min(max(t, CUTS[sh]), CUTS[sh + 1] - 1e-4); c = S["cam"]
    for o in S["A"]: o.hide_render = sh == 1
    for o in S["B"]: o.hide_render = sh != 1
    if sh != 1:
        turn = keys(t, (.55, 0.), (1.45, 1.)) if sh == 0 else keys(t, (12.05, 1.), (12.95, 0.)); pic = 0. if sh == 0 else keys(t, (10.45, 0.), (10.85, 1.)) * keys(t, (13.05, 1.), (13.45, 0.))
        p = S["phone"]; w = math.sin(math.pi * turn) if 0 < turn < 1 else 0.; p.rotation_euler = (math.radians(-13 + 1.2 * math.sin(t * 1.1)), math.radians(15 - 6 * w + 1.4 * math.sin(t * .9 + 1)), -math.pi / 2 * turn + math.radians(1.2 * math.sin(t * .8 + 2)) * (1 - w)); p.location = (.8 * math.sin(t * .7), 1.2 * math.sin(t * .9 + .5), 6 * w)
        k = lerp(1., SH / SW, pic); m = S["map"]; m.inputs["Rotation"].default_value = (0, 0, math.pi / 2 * pic); m.inputs["Scale"].default_value = (k * SW, k * SW * 9 / 16, 1)
        f = keys(t, (.3, 24.5), (1.5, 33.)) if sh == 0 else keys(t, (12.0, 33.), (13.4, 24.5))
        if sh == 0: c.at((keys(t, (1.5, 30.), (2.9, 52.)), -40., keys(t, (1.4, 520.), (2.9, 200.))), (keys(t, (1.5, 0.), (2.9, 40.)), 0, 0), f, upv=(0, 1, 0), focus=(20, 0, 0), fstop=4.)
        else: c.at((30., -40., keys(t, (9.6, 420.), (11.0, 520.))), (0, 0, 0), f, upv=(0, 1, 0), focus=(20, 0, 0), fstop=4.)
        return
    x = keys(t, (6.35, 0.), (7.35, 1.)); dx = -.112 * x * (1 + .10 * math.exp(-max(0, t - 7.35) * 5) * math.sin(max(0, t - 7.35) * 26)); roll = keys(t, (5.75, 0.), (7.25, 1.)); S["mass"].location = (dx, 0, 0); o, p = S["spr"]; q = p.copy(); q[:, 0] += dx * np.clip((5.6 - np.abs(p[:, 0])) / 1.6, 0, 1); o.data.vertices.foreach_set("co", (q + OFF).astype("f4").ravel()); o.data.update()
    u = keys(t, (2.75, 0.), (3.75, 1.)); S["lid"].location = OFF + (30 * u ** 1.6, 10 * u ** 2, 7.75 + 26 * math.sin(u * 1.5)); S["lid"].rotation_euler = (.5 * u, 1.1 * u, .3 * u); S["lid"].hide_render = u > .995
    r = math.pi / 2 * roll; up = (math.sin(-r) * -1., math.cos(r), 0); tv = lambda a: tuple(OFF + np.array(a)); L = keys(t, (2.5, (-26., -52., 74.)), (4.9, (-3., -14., 33.)), (5.75, (-1.0, -5.5, 30.)), (7.35, (-1.0, -3.5, 29.)), (8.7, (-2.6, 2.4, 13.4)), (10.1, (-3.1, 2.9, 12.2))); T = keys(t, (2.5, (0., 0., 3.)), (4.9, (0., 0., 4.6)), (7.35, (0., 0., 4.6)), (8.7, (-1.5, 3.7, 4.8)), (10.1, (-1.6, 3.8, 4.8)))
    c.at(tv(L), tv(T), keys(t, (2.5, 30.), (4.9, 30.), (7.35, 30.), (8.7, 27.)), focus=tv((T[0], T[1], 5.1)), fstop=keys(t, (2.5, 1.2), (5., 3.), (7.4, 3.), (8.7, 5.)), upv=up)
