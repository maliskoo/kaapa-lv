"""What a key press does: a five-key pad types k-a-a-p-a, one switch is opened up: stem, spring, contact leaf, light. Units: millimetres, z up."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont
DUR = 14.4; SPP = 34; S = {}
PITCH = 19.05; LET = "kaapa"; TRAVEL = 3.8; ROLL = math.radians(60)
def legend(ch):
    p = f"/tmp/leg-{ch}.png"; im = Image.new("L", (1024, 1024), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(os.path.join(HERE, "..", "fonts", "kaapa-pdf-display.ttf"), 560); b = d.textbbox((0, 0), ch, font=f); d.text((512 - (b[0] + b[2]) / 2, 512 - (d.textbbox((0, 0), "a", font=f)[1] + d.textbbox((0, 0), "a", font=f)[3]) / 2 + (30 if ch == "k" else -30 if ch == "p" else 0)), ch, font=f, fill=255); im.save(p); return p
def sq(a, w, h, n=5.):                       # rounded square section
    c, s_ = math.cos(a), math.sin(a); return (w * math.copysign(abs(c) ** (2 / n), c), h * math.copysign(abs(s_) ** (2 / n), s_))
def keycap(m):
    n = 128; rows = []
    prof = [(9.05, 0.0), (9.05, .5), (8.9, 2.), (8.45, 4.2), (7.85, 6.4), (7.35, 7.9), (7.05, 8.65), (6.75, 9.02), (6.4, 9.2)] + [(6.4 * q, 9.2) for q in (.92, .8, .66, .5, .34, .18, .06)]
    def f(b):
        def ring(r, z, dish=False, sy=1.):
            v = []
            for i in range(n):
                x, y = sq(2 * math.pi * i / n, r, r * 1.04, 6.); zz = z - (.95 * max(0, 1 - (x / 6.9) ** 2) if dish else .95 * max(0, 1 - (x / 6.9) ** 2) * cl((z - 7.4) / 1.8)); v.append(b.verts.new((x, y + .35 * cl(z / 9), zz)))
            return v
        R = [ring(8.0, .02)] + [ring(r, z) for r, z in prof]
        for A, B in zip(R, R[1:]):
            for i in range(n): b.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
        b.faces.new(R[-1]); I = [R[0]] + [ring(r, z) for r, z in ((7.6, 3.), (6.6, 6.2), (6., 7.2))]
        for A, B in zip(I, I[1:]):
            for i in range(n): b.faces.new((B[i], B[(i + 1) % n], A[(i + 1) % n], A[i]))
        b.faces.new(I[-1][::-1]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bm_mesh("cap", f); me.materials.append(m); return me
def capmat(ch, col, ink):
    m = mat("cap" + ch, col, .52, 0, Specular_IOR_Level=.42); grime(m, 5.5, .07, .10); n, l, b = nodes(m); u = N(n, "UVMap"); u.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = image(legend(ch)); t.extension = "CLIP"; l.new(u.outputs[0], t.inputs[0]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = b.inputs["Base Color"].default_value; mx.inputs[7].default_value = (*hexc(ink), 1); l.new(t.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"])
    ex = N(n, "Mix"); ex.data_type = "RGBA"; ex.inputs[6].default_value = (0, 0, 0, 1); ex.inputs[7].default_value = (*hexc("#e4f0ff" if ch == "k" else "#4f9dff"), 1); l.new(t.outputs[0], ex.inputs[0]); l.new(ex.outputs[2], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.; return m
def loft(secs, n=80, k=7., close=True):
    """closed solid through rounded-rectangle sections (half width, half depth, z)"""
    def f(b):
        R = [[b.verts.new((*sq(2 * math.pi * i / n, w, d, k), z)) for i in range(n)] for w, d, z in secs]
        for A, B in zip(R, R[1:]):
            for i in range(n): b.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
        b.faces.new(R[0][::-1]); b.faces.new(R[-1]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return bm_mesh("loft", f)
def halves(o, m):
    """saw a solid through at y = 0: returns (back half, front half) with satin cut faces"""
    r = []
    for sgn in (1, -1):
        c = o.data.copy(); b = bmesh.new(); b.from_mesh(c); g = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, 0), plane_no=(0, -sgn, 0), clear_outer=True); es = [e for e in g["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]; b.faces.ensure_lookup_table()
        try: tri = bmesh.ops.triangle_fill(b, use_beauty=True, use_dissolve=False, edges=es)["geom"]; fs = [x for x in tri if isinstance(x, bmesh.types.BMFace)]
        except Exception: fs = bmesh.ops.holes_fill(b, edges=es, sides=0)["faces"]
        c.materials.append(m)
        for x in fs: x.material_index = len(c.materials) - 1; x.smooth = False
        bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(c); b.free(); q = obj(o.name + str(sgn), c); r.append(q)
    return r
def solid(base, m, *cuts, add=()):
    o = obj("s", base, m); xs = [obj("x", c) for c in cuts]; ad = [obj("x", c) for c in add]; bpy.context.view_layer.update(); mods(o, *[("BOOLEAN", {"object": x, "operation": "UNION", "solver": "EXACT"}) for x in ad], *[("BOOLEAN", {"object": x, "operation": "DIFFERENCE", "solver": "EXACT"}) for x in xs])
    for x in xs + ad: D.objects.remove(x)
    o.data.materials.clear(); o.data.materials.append(m); return o
def cyl(r, z0, z1, n=48, x=0, y=0): me = lathe([(0, z0), (r, z0), (r, z1), (0, z1)], n); me.transform(Matrix.Translation((x, y, 0))); return me
def tb(sx, sy, z0, z1, x=0, y=0, bev=0.): me = prism(rrect(sx, sy, min(sx, sy) * .12, 5), z0, z1, "b", bev); me.transform(Matrix.Translation((x, y, 0))); return me
def spring(r, wire, turns, z0, z1, m):
    c = D.curves.new("spring", "CURVE"); c.dimensions = "3D"; c.bevel_depth = wire; c.bevel_resolution = 5; s = c.splines.new("POLY"); n = int(turns * 40); s.points.add(n); s.use_smooth = True; o = link(D.objects.new("spring", c)); c.materials.append(m); S["spring"] = (o, r, turns, n); return o
def setspring(z0, z1):
    o, r, turns, n = S["spring"]; co = np.ones((n + 1, 4), "f4"); q = np.linspace(0, 1, n + 1); a = q * turns * 2 * math.pi; e = np.clip(q * turns / 1.2, 0, 1) * .5 + .0; w = np.interp(q, [0, 1.3 / turns, 1 - 1.3 / turns, 1], [0, .035, .965, 1]); co[:, 0] = r * np.cos(a); co[:, 1] = r * np.sin(a); co[:, 2] = z0 + (z1 - z0) * w; o.data.splines[0].points.foreach_set("co", co.ravel()); o.data.update_tag()
def leaf(m, name):
    me = grid(9, 40, name); o = obj(name, me, m); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .16; so.offset = 0; bv = o.modifiers.new("b", "BEVEL"); bv.width = .04; bv.segments = 2; return me
def setleaf(me, xs, zs, w, y0=.0):
    ny = 40; t = np.linspace(0, 1, ny); X = np.interp(t, np.linspace(0, 1, len(xs)), xs); Zz = np.interp(t, np.linspace(0, 1, len(zs)), zs); k = np.ones(5) / 5; X = np.convolve(np.pad(X, 2, "edge"), k, "valid"); y = np.linspace(-w / 2, w / 2, 9); co = np.stack([np.repeat(X, 9), np.tile(y, ny) + y0, np.repeat(Zz, 9)], 1); setv(me, co)
def scene():
    world("studio", .75, rot=2.4, tint=(.90, .95, 1.), bg=hexc("#1c2740")); lit = "#1F6BDB"
    alu = grime(mat("alu", "#b9c4d8", .30, 1.), 26, .04); alucut = mat("alucut", "#dfe6f2", .38, 1.); dark = grime(mat("dark", "#26334e", .5), 14, .05); cutd = mat("cutd", "#3b4c6e", .5); top = mat("tophouse", "#3a4a68", .30, 0, Coat_Weight=.4); cutt = mat("cutt", "#7f93b8", .45); stem = mat("stem", lit, .33, 0, Coat_Weight=.3, Subsurface_Weight=.12, Subsurface_Radius=(.4, .8, 1.6)); cuts = mat("cuts", "#6fa6ff", .42)
    steel = mat("steel", (.86, .87, .90), .16, 1.); gold = grime(mat("gold", (.95, .66, .28), .2, 1.), 9, .04); pcb = grime(mat("pcb", "#0c2a4d", .34, 0, Coat_Weight=.5), 25, .06); desk = mat("desk", "#22304c", .95, 0, Sheen_Weight=.5, Sheen_Roughness=.5)
    n, l, b = nodes(desk); c = N(n, "TexCoord"); w1 = N(n, "TexNoise"); w1.inputs["Scale"].default_value = 1.1; w1.inputs["Detail"].default_value = 6; l.new(c.outputs["Object"], w1.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .55; B.inputs["Distance"].default_value = .35; l.new(w1.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); pf = [(-500, 0), (120, 0)] + [(120 + 160 * math.sin(a), 160 - 160 * math.cos(a)) for a in np.linspace(.08, math.pi / 2, 24)] + [(280, 700)]
    def sweep(b):
        A, B_ = [[b.verts.new((x, y, z)) for y, z in pf] for x in (-900, 900)]
        for i in range(len(pf) - 1): b.faces.new((A[i], B_[i], B_[i + 1], A[i + 1]))
    dk = obj("desk", bm_mesh("desk", sweep)); dk.data.materials.append(desk); shade(dk, 60); dk.location.z = -12.4
    # case with five wells, circuit board
    W = PITCH * 5; case = solid(prism(rrect(W + 9, PITCH + 9, 5.5, 12), -12.4, 3.2, "case", .9, 4), alu, tb(W + 1.2, PITCH + 1.2, -5.0, 9., bev=0), cyl(2.28, -9.18, 0, 48, -2 * PITCH)); shade(case, 40); pc = solid(tb(W + .8, PITCH + .8, -6.6, -5.0), pcb, cyl(2.28, -9., 0, 48, -2 * PITCH)); S["bodyhalf"] = []
    for o, m in ((case, alucut), (pc, mat("pcbcut", "#2f6b9e", .5))):
        h = halves(o, m); [shade(q, 40) for q in h]; S["bodyhalf"].append((o, *h, .06 if o is case else .03))
    S["caps"] = []; S["led"] = []; S["ledmat"] = []; S["capm"] = []
    for i, ch in enumerate(LET):
        x = (i - 2) * PITCH; cm = capmat(ch, "#e8e6df" if i != 0 else lit, "#16213a" if i != 0 else "#ffffff"); me = keycap(cm); S["capm"].append(cm); o = obj("cap" + str(i), me, None, 60); planar_uv(o, lambda c: (c.x / 13.2 + .5, (c.y - .35) / 13.2 + .5) if c.z > 7.2 else (-3, -3)); o.location = (x, 0, 0); S["caps"].append(o)
        em = mat("led" + str(i), (1, 1, 1), .4, 0, Emission_Color=hexc("#8fc0ff"), Emission_Strength=0.); S["ledmat"].append(em); q = obj("led", tb(2.2, 1.4, -4.9, -3.5, 0 if i else -4.7, 5.2 if i else 1.4), em); q.location.x = x; S["led"].append(q)
        if i:                                   # closed switches under the other caps
            p = obj("sw", loft([(7., 7., -5.), (7., 7., 0.), (7.7, 7.7, .02), (7.7, 7.7, .9), (6.9, 6.9, 1.), (5.7, 5.4, 6.2), (5.4, 5.1, 6.4)]), top, 40); p.location.x = x
    # the switch that is opened, at x = X0
    X0 = -2 * PITCH; G = S["sw"] = link(D.objects.new("sw", None)); G.location.x = X0
    low = solid(loft([(6.9, 6.9, -5.), (6.95, 6.95, 0.), (7.75, 7.75, .02), (7.75, 7.75, .95)]), dark, tb(12., 12., -3.9, 5.), add=(cyl(2.55, -4.5, -.6), cyl(2.3, -9.2, -4.6))); low = solid(low.data, dark, cyl(1.72, -7.9, 3.))
    hi = solid(loft([(7.7, 7.7, .98), (7.4, 7.4, 1.3), (5.9, 5.6, 6.2), (5.6, 5.3, 6.5)]), top, loft([(6.9, 6.9, .5), (6.5, 6.5, 1.4), (5.0, 4.7, 5.4)]), tb(7.6, 6.2, 5., 8.))
    cam_ = prism([(2.75, 2.2), (2.75, .02), (3.35, .1), (3.72, .5), (3.72, 1.5), (3.2, 2.05), (3.08, 2.2)], -2.2, 2.2); cam_.transform(Matrix.Rotation(math.pi / 2, 4, "X"))
    st = solid(tb(6.2, 5.4, 1.2, 5.6, bev=.15), stem, cyl(2.62, 1.0, 4.6)); st = solid(st.data, stem, add=(cyl(1.5, -3.6, 4.9), tb(4.1, 1.35, 5.4, 9.2), tb(1.2, 4.1, 5.4, 9.2), cam_))
    keep = [q for g in S["bodyhalf"] for q in g[:3]]
    for o in list(D.objects):
        if (o.name.startswith("s.") or o.name == "s") and o.visible_get() and o not in keep + [low, hi, st]: D.objects.remove(o)
    S["half"] = []
    for o, m in ((low, cutd), (hi, cutt), (st, cuts)):
        bk, fr = halves(o, m); D.objects.remove(o)
        for h in (bk, fr): shade(h, 32); h.parent = G
        S["half"].append((bk, fr))
    sp = spring(2.13, .17, 10.5, 0, 1, steel); sp.parent = G
    S["leafA"] = leaf(gold, "mov"); S["leafB"] = leaf(gold, "fix")
    for o in D.objects:
        if o.name in ("mov", "fix"): o.parent = G; o.modifiers["s"].thickness = .24
    dot = lathe([(0, 0), (.42, 0), (.40, .13), (.27, .24), (0, .28)], 32); dot.materials.append(gold); S["dots"] = []
    for sg in (-1, 1): d = obj("dot", dot, None, 60); d.parent = G; d.rotation_euler = (0, sg * math.pi / 2, 0); S["dots"].append(d)
    for x, y in ((5.2, 1.2), (-3.8, 2.4)): q = obj("pin", cyl(.5, -8.4, -3.8, 24, x, y), gold, 40); q.parent = G
    S["glow"] = area((X0 - 4.6, 3.0, -3.2), (X0 + 1, 0, 3), 2.2, 0., hexc("#9cc6ff")); S["fill"] = area((X0 + 10, -70, 14), (X0, 0, 0), 26, 0., (1, .97, .93)); S["cam"] = Cam(30); S["lamps"] = []
    for q in (area((-90, 60, 130), (0, 0, 0), 90, 330000, (1, .96, .9)), area((110, -40, 70), (0, 0, 0), 60, 100000, (.75, .86, 1)), area((0, 120, 40), (0, 0, 5), 100, 130000, (.8, .9, 1), size_y=20)): S["lamps"].append((q, q.data.energy))
def press(t, t0, down=.055, hold=.05, up=.09):   # 0..1, quick with a hard stop
    if t < t0: return 0.
    if t < t0 + down: return out((t - t0) / down)
    if t < t0 + down + hold: return 1.
    return 1 - io(cl((t - t0 - down - hold) / up))
def pose(p, lift=0., open_=0., light=None, glow=None, dim=1.):
    """p: five press depths 0..1, lift: height of the first cap, open_: front halves pulled away"""
    for i, o in enumerate(S["caps"]):
        o.location.z = 5.0 - TRAVEL * p[i] + (lift if i == 0 else 0); o.hide_render = i == 0 and lift > 70; on = glow[i] > .5 if glow else p[i] > .5 if light is None or i else light; S["ledmat"][i].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 26. if on else .0; S["capm"][i].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = glow[i] * 3.6 if glow else 4. * io(cl((p[i] - .3) / .4))
    a = p[0]; dz = -TRAVEL * a
    for L, e in S["lamps"]: L.data.energy = e * dim
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = .75 * dim
    for k, (bk, fr) in enumerate(S["half"]): z = dz if k == 2 else 0; bk.location = (0, 0, z); fr.location = (0, -open_, z); fr.hide_render = open_ > 85
    setspring(-3.75, 1.15 + 3.35 + dz); rel = io(cl((a * TRAVEL - .55) / .75)); q = 1 - rel        # q = 1: the cam holds the leaf away
    tip = 4.62 + .78 * q; setleaf(S["leafA"], [5.2, 5.2, 4.9 + .1 * q, 3.42 + .47 * q, 4.3 + .5 * q, tip - .05, tip, tip], [-3.8, -2.9, -.9, .85, 1.95, 2.9, 3.9, 4.8], 1.9, 1.15); setleaf(S["leafB"], [3.98, 3.98, 3.98], [2.9, 4.2, 6.0], 1.7, 1.15); S["dots"][0].location = (tip - .1, 1.15, 4.0); S["dots"][1].location = (4.08, 1.15, 4.0)
    cutv = open_ > 0
    for full, bk, fr, back in S["bodyhalf"]: full.hide_render = cutv; bk.location.y = back; bk.hide_render = fr.hide_render = not cutv; fr.location = (0, -open_, -open_ * .15); fr.hide_render = not cutv or open_ > 85
    S["fill"].data.energy = 15000. * cl(open_ / 40)
    S["glow"].data.energy = 260. if (p[0] > .5 if light is None else light) else 0.
def frame(t):
    c = S["cam"]; X0 = -2 * PITCH; Z5 = [0.] * 5
    if t < 2.7:
        p = [press(t, .45 + .28 * i) for i in range(5)]; pose(p); u = t / 2.7; c.at((lerp(-96, -84, io(u)), lerp(-72, -66, u), lerp(64, 58, u)), (lerp(-20, -25, io(u)), lerp(3, 1, u), 4), 33, focus=(-30, -4, 13), fstop=1.0)
    elif t < 5.2:
        u = t - 2.7; L = keys(u, (.12, 0.), (1.15, 95.)); O = keys(u, (1.0, 0.), (2.35, 95.)); pose(Z5, L, O); a = io(cl(u / 2.4)); c.at((X0 + lerp(-26, 6, a), lerp(-64, -62, a), lerp(48, 16, a)), (X0 + .4, 0, lerp(8, .2, a)), lerp(30, 26, a), focus=(X0, 0, lerp(8, 1, a)), fstop=lerp(1.2, 2., a))
    elif t < 9.2:
        u = t - 5.2; a = keys(u, (.25, 0.), (1.55, 1.), (1.85, 1.), (2.6, 0.)) if u < 2.7 else press(u, 2.95, .09, .25, .16); pose([a, 0, 0, 0, 0], 99, 99); c.at((X0 + lerp(6, 10, u / 4), lerp(-62, -56, u / 4), lerp(16, 13, u / 4)), (X0 + lerp(.4, .8, u / 4), 0, .2), 26, focus=(X0, 0, 1), fstop=2.)
    elif t < 11.6:
        u = t - 9.2; a = keys(u, (.2, .1), (1.3, .75), (2.1, .95)); pose([a, 0, 0, 0, 0], 99, 99); c.at((X0 + lerp(8.5, 6.6, u / 2.4), -21., lerp(5.6, 6.4, u / 2.4)), (X0 + 3.9, 1., 2.1), 27, focus=(X0 + 4.3, .8, 3.4), fstop=1.0)
    else:
        u = t - 11.6; p = [press(u, .45 + .17 * i, .045, .04, .08) for i in range(5)]; pose(p, glow=[cl((u - .47 - .17 * i) / .05) for i in range(5)], dim=lerp(1, .13, io(seg(u, .1, 1.35)))); c.at((0, lerp(-46, -36, io(cl(u / 2.4))), lerp(184, 176, u / 2.6)), (0, 0, 8), 36, focus=(0, 0, 13), fstop=1.6, roll=ROLL)
