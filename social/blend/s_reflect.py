"""Stop-motion clay film: why a reflector shines. A man in black with a black dog waits at the road in the dark; the driver sees them only at the last moment. The man hangs a round reflector on his coat, one on the dog's collar, and two bright dots are seen from far away. Inside are little corners: light hits three walls and goes back exactly where it came from. No words. Unit 10 cm."""
from clay import *
from yarn import knit
import s_coin2 as CN, s_wash as W
FPS = 12.5; DUR = 13.6; SPP = 28; S = {}; CUTS = (0., 3.28, 6.08, 8.32, 11.28); TAU = 2 * math.pi; hide = W.hide; XM = 300.; MX, DX = 2.4, 5.2
E3 = np.array([(math.sqrt(2 / 3) * math.cos(a), math.sqrt(2 / 3) * math.sin(a), 1 / math.sqrt(3)) for a in (-math.pi / 2, math.pi / 6, math.pi * 5 / 6)])
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def corners(L, keep):
    """walls of cube corners that open upwards: every wall a square, three walls meet in the deepest point; keep(x, y) says which corners are wanted"""
    A, U, V = [], [], []; n = 16
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            p = L * (i * E3[0] + j * E3[1] - (i + j) * E3[2])
            if not keep(p[0], p[1]): continue
            for a, b in ((0, 1), (1, 2), (2, 0)): A.append(p); U.append(L * E3[a]); V.append(L * E3[b])
    return np.array(A), np.array(U), np.array(V)
def walls(C, gap=.0, m=None, name="prisms", tf=None):
    """the same walls as one mesh, each a hair smaller than its square, so that the edges show as fine dark lines"""
    A, U, V = C; q = np.stack([A + U * gap + V * gap, A + U * (1 - gap) + V * gap, A + U * (1 - gap) + V * (1 - gap), A + U * gap + V * (1 - gap)], 1).reshape(-1, 3); q = q if tf is None else tf(q); F = np.arange(len(q)).reshape(-1, 4); return fast(q, F, name, m, False)
def trace(C, p, d, far=8):
    """follow one ray from wall to wall"""
    A, U, V = C; L2 = (U[0] ** 2).sum(); P = [np.array(p, float)]; d = np.array(d, float); d /= np.linalg.norm(d); N_ = np.cross(U, V); N_ /= np.linalg.norm(N_, axis=1, keepdims=True)
    for _ in range(far):
        dn = N_ @ d; t = np.einsum("ij,ij->i", A - P[-1], N_) / np.where(np.abs(dn) < 1e-9, 1e-9, dn); h = P[-1] + t[:, None] * d; r = h - A; u = (r * U).sum(1) / L2; v = (r * V).sum(1) / L2; ok = (t > 1e-4) & (u > -1e-6) & (u < 1 + 1e-6) & (v > -1e-6) & (v < 1 + 1e-6)
        if not ok.any(): break
        i = int(np.argmin(np.where(ok, t, 1e9))); P.append(h[i]); d = d - 2 * (d @ N_[i]) * N_[i]
    return P, d
def halo():
    """soft star around a lamp, always turned to the camera; adds light only"""
    m = D.materials.new("halo"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o = n.new("ShaderNodeOutputMaterial"); c = n.new("ShaderNodeTexCoord"); g = n.new("ShaderNodeTexGradient"); g.gradient_type = "SPHERICAL"; p = n.new("ShaderNodeMath"); p.operation = "POWER"; p.inputs[1].default_value = 3.2; k = n.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.name = "gain"; e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*hexc("#e9ff66"), 1); t = n.new("ShaderNodeBsdfTransparent"); a = n.new("ShaderNodeAddShader")
    l.new(c.outputs["Object"], g.inputs[0]); l.new(g.outputs[1], p.inputs[0]); l.new(p.outputs[0], k.inputs[0]); l.new(k.outputs[0], e.inputs[1]); l.new(e.outputs[0], a.inputs[0]); l.new(t.outputs[0], a.inputs[1]); l.new(a.outputs[0], o.inputs[0]); q = grid(2, 2, "halo"); setv(q, np.array([(-1, -1, 0), (1, -1, 0), (-1, 1, 0), (1, 1, 0)], float)); h = obj("halo", q, m); h.visible_shadow = h.visible_diffuse = h.visible_glossy = False; h.rotation_mode = "QUATERNION"; return h
class Tag:
    """round reflector on a cord: clay rim, prisms in front, the name across; hangs from its origin, looks at -y"""
    def __init__(s, r, lim, tint):
        s.r = r; s.tilt = 0.; e = s.root = node(); b = s.b = node(e, (0, 0, -r - .55)); put(kneaded(lathe([(0, -.10), (r * .97, -.10), (r * 1.10, -.05), (r * 1.12, .05), (r * 1.05, .11), (r * .97, .09), (r * .95, .03), (0, .03)], 90), .012, 2.), lim, b, (0, 0, 0), (math.pi / 2, 0, 0)); rg = tube([(.13 * math.cos(a), -.02, r * 1.10 + .10 + .13 * math.sin(a)) for a in np.linspace(0, TAU, 24, endpoint=False)], .035, "ring", True, 6, lim); rg.parent = b
        L = r * .115; C = corners(L, lambda x, y: x * x + y * y < (r * .90) ** 2); w = s.w = walls(C, .035, tint, "prisms", lambda q: np.stack([q[:, 0], -.045 - q[:, 2] * .55, q[:, 1]], 1)); w.parent = b
        s.lg = decal("logo", lambda u, v: (r * (-.70 + 1.40 * u), -.045 - L * .70 + 0 * u, r * (v - .5) * .3556), hexc("#14181c"), .5, 0, 60, 16, b); s.cord = Limb(.030, lim, 3, None, e); s.cord.at((0, 0, .02), (.03, -.02, -.22), (0, -.02, -.42)); s.h = halo()
    def at(s, P, sway=0., turn=0.): s.root.location = P; s.root.rotation_euler = (s.tilt, sway, turn)
    def c(s): bpy.context.view_layer.update(); return s.b.matrix_world.translation.copy()
FOG = [(34 + 4.6 * i, .15) for i in range(17)]
def thru(d, k=1.): return float(np.prod([1 - a * k for q, a in FOG if q < d]))
def lit(v): nodes(S["lim"])[2].inputs["Emission Strength"].default_value = .35 * v; nodes(S["tint"])[2].inputs["Emission Strength"].default_value = v
def scene():
    CN.scene(); S["cam"] = CN.S["cam"]; C = S["car"] = CN.S["car"]; cat = S["cat"] = CN.S["cat"]; keep = {C, *C.children_recursive, cat.root, *cat.root.children_recursive, S["cam"].o}
    for q in (*CN.S["paw"],): keep.add(q.o if isinstance(q, Limb) else q)
    for q in list(D.objects):
        if q not in keep: D.objects.remove(q)
    W.scene(); m = S["m"] = W.S["p"]; dog = S["dog"] = W.S["dog"]; who = set()
    for q in (m.root, dog.root, *[a.o for a in m.arms], *m.mits, *m.cuff, *[l.o for l in m.legs], *m.shoes): who |= {q, *q.children_recursive}
    for q in list(D.objects):
        if q not in keep and q not in who: D.objects.remove(q)
    for q in list(m.h.children):
        if q.type in ("CURVE", "MESH") and q.data.materials and q.data.materials[0].name.startswith("hair") and (q.name.startswith("cap") or (q.type == "CURVE" and max(p.co[2] for sp in q.data.splines for p in sp.points) > .9)): who.discard(q); D.objects.remove(q)
    bpy.context.scene.camera = S["cam"].o; rng = np.random.default_rng(12); bpy.context.scene.render.use_motion_blur = False; world("studio", .030, rot=1.2, tint=(.62, .78, 1.), bg=hexc("#0b1122"))
    def dye(m_, c): [x for x in m_.node_tree.nodes if x.type == "HUE_SAT"][0].inputs["Color"].default_value = (*hexc(c), 1)
    dye(m.co, "#1b1d23"); dye(m.legs[0].o.data.materials[0], "#17181d"); dye(m.shoes[0].data.materials[0], "#1a1614"); [dye(q.data.materials[0], "#15161b") for q in m.cuff[:1]]; [dye(q.data.materials[0], "#2c2e36") for q in m.up.children if q.type == "MESH" and q.data.materials and q.data.materials[0].name.startswith("tee")]
    for q in dog.root.children_recursive:
        for x in getattr(q.data, "materials", None) or []:
            if x and x.name.startswith("dogfur"): dye(x, "#211d1e")
            if x and x.name.startswith("dogear"): dye(x, "#171416")
    tan = claymat("#a8622f", .8, .6, .10, "tan"); who |= {put(ball(.735, .675, .46, 48, "muz", .04, 4.), tan, dog.head, (0, -.875, -.335)), *[put(ball(.17, .09, .11, 24, "dotb", .04), tan, dog.head, (sx * .44, -.93, .62), (-.35, 0, 0)) for sx in (-1, 1)], put(ball(.62, .30, .52, 36, "bib", .05), tan, dog.up, (0, -.76, 1.60), (-.2, 0, 0))}
    S["eye"] = mat("deye", "#0d0b0c", .05, 0, Coat_Weight=1., Emission_Color=hexc("#c8ffb0")); [setattr(e.data.materials, "__x", 0) if False else e.data.materials.__setitem__(0, S["eye"]) for e in dog.eyes]
    # black hat, grey scarf
    bk, gy = claymat("#1d1f26", .76, .25, .03, "wool"), claymat("#34363e", .76, .25, .04, "wool2"); HA = lambda v: float(np.interp(v, (0, .15, .35, .6, .82, 1.), (1.98, 2.0, 1.95, 1.66, 1.10, .40))); hk = knit(lambda v: (0, .22, .52 + 2.05 * v), HA, lambda v: HA(v) * .92, lambda v: (1, 0, 0), lambda v: (0, .98, -.14 * (1 - v)), 60, 27, lambda i, j: 1 if j in (5, 9, 10, 14) else 0, [bk, gy], lambda j: j < 5, dep=.075, p=2.1, close=(False, True)); h = obj("hat", hk, None, 180); h.parent = m.h
    sh = [Limb(.38, claymat("#3a3d46", .8, .55, .04, "shawl"), 6, None, m.neck) for _ in (0, 1)]; [q.at((-1.3, -.30, .02 + k * .30), (-.75, -1.25, -.18 + k * .30), (.75, -1.25, -.22 + k * .30), (1.35, -.25, .0 + k * .30), (.5, .95, .15 + k * .30), (-.7, .95, .15 + k * .30)) for k, q in enumerate(sh)]; who |= {h, *[q.o for q in sh]}; cl_ = claymat("#8e2a24", .5, .3, .04, "collar"); col = tube([(.80 * math.cos(a), .10 + .74 * math.sin(a), .02 + .05 * math.sin(a)) for a in np.linspace(0, TAU, 50, endpoint=False)], .11, "collar", True, 8, cl_); col.parent = dog.neck; who.add(col); S["who"] = [q for q in who if q.type != "EMPTY"]
    lim = S["lim"] = claymat("#d3ee2e", .34, .2, .06, "lim"); nodes(lim)[2].inputs["Emission Color"].default_value = (*hexc("#dcff3c"), 1); ti = S["tint"] = mat("prism", hexc("#d6f23a"), .16, .55, Coat_Weight=.6, Emission_Color=hexc("#e4ff58")); S["t1"], S["t2"] = Tag(.74, lim, ti), Tag(.55, lim, ti); S["tags"] = [S["t1"], S["t2"]]; S["t1"].tilt = -.24
    # --- the road at night: asphalt, snow on both sides, fir trees
    R = S["road"] = []; sn = S["sn"] = claymat("#eef3fb", .72, .35, .25, "snowr"); asp = claymat("#34373f", .62, .5, .0, "asph"); ny = 420
    u, v = np.meshgrid(np.linspace(-8.4, 7.4, 60), np.linspace(-175, 70, ny)); g = grid(60, ny, "asph"); setv(g, np.stack([u, v, .05 * np.sin(u * 1.1 + v * .6) * np.sin(v * .43) - .03 * (np.abs(np.abs(u - 2.) - 2.2) < .9)], -1).reshape(-1, 3)); R.append(put(g, asp, None))
    for s_, x0 in ((1, 6.3), (-1, -7.3)):
        a = np.linspace(0, 1, 70) ** 1.6 * 34; u, v = np.meshgrid(a, np.linspace(-175, 70, ny)); edge = .35 * np.sin(v * .7 + s_) + .22 * np.sin(v * 1.9); z = 1.15 * ss(u / 1.5) * (1 + .22 * np.sin(v * .9 + s_) + .12 * np.sin(v * 2.3)) + .5 * np.sin(u * .35 + v * .12) * ss((u - 2) / 8) + .05 * np.sin(u * 2.1 + v * 1.7) - .12; X = x0 + s_ * (u + edge * (1 - ss(u / 3))); P = np.stack([X, v, z], -1); P = P if s_ > 0 else P[:, ::-1]; g = grid(70, ny, "bank"); setv(g, P.reshape(-1, 3)); R.append(put(g, sn, None))
    ds = kneaded(box(.42, 4.6, .07, .03, 2), .02, 1.3); dm = claymat("#d9dad6", .6, .4, .03, "dash"); ds.materials.append(dm)
    for i in range(20): o = obj("dash", ds, None, 180); o.location = (-2.9, -172 + i * 11.5, .05); o.rotation_euler = (0, 0, .01 * math.sin(i * 5.)); R.append(o)
    gr = claymat("#24503c", .8, .5, .03, "fir"); tk = claymat("#4a3024", .7, .4, .02, "trunk"); vr = []
    for s in range(3):
        L = [(lathe([(0, 0), (.55, 0), (.45, 3), (0, 3)], 20), tk, 0)]
        for i in range(4): r = 2.9 - .62 * i; z = 1.7 + 1.9 * i; L += [(kneaded(lathe([(0, 2.7), (r * .45, 1.3), (r, 0), (r * .8, -.12), (0, .2)], 40), .10, 1.3, i + s), gr, z), (kneaded(lathe([(0, 2.8), (r * .40, 1.55), (r * .60, .95), (r * .5, .95), (0, 2.2)], 34), .10, 2., i + s), sn, z)]
        [me.materials.append(m_) for me, m_, _ in L]; vr.append(L)
    for i in range(44):
        s_ = 1 if i % 2 else -1; y = -170 + i * 5.4 + rng.uniform(-1.5, 1.5); x = (1.5 if s_ > 0 else -1.) + s_ * rng.uniform(10.5, 19.); k = rng.uniform(.9, 1.5)
        for me, m_, z in vr[i % 3]: o = obj("fir", me, None, 180); o.scale = (k,) * 3; o.location = (x, y, .8 + z * k); o.rotation_euler = (0, 0, i * 1.7); R.append(o)
    fm = ball(.085, seg_=10, name="flake", amp=.1); fm.materials.append(mat("flk", (.9, .93, 1.), .6)); S["fl"] = []
    for i in range(210): S["fl"].append((obj("flake", fm, None, 180), rng.uniform(-11, 12), rng.uniform(0, 80), rng.uniform(0, 20), rng.uniform(1.4, 2.6), rng.uniform(0, TAU), rng.uniform(.6, 1.3)))
    def spot(e, deg, col=(1., .90, .70), r=.35, bl=.6): L = D.lights.new("sp", "SPOT"); L.energy = e; L.color = col; L.spot_size = math.radians(deg); L.spot_blend = bl; L.shadow_soft_size = r; o = link(D.objects.new("sp", L)); o.rotation_mode = "QUATERNION"; return o
    S["hl"] = [spot(1., 46, bl=.9) for _ in (0, 1)]; S["moon"] = [area((-30, -10, 40), (0, 0, 0), 20, 1100, (.55, .70, 1.))]
    # --- inside the car: dashboard, wheel with the name, the cat's paws; hangs on the camera (x right, y ahead, z up)
    I = S["in"] = node(S["cam"].o); I.rotation_euler = (-math.pi / 2, 0, 0); dk = claymat("#22242b", .6, .4, 0, "dashb"); wm_ = claymat("#8e2a24", .42, .3, .03, "wheelm"); put(kneaded(box(6.4, 1.9, 1.6, .5, 6), .03, .8), dk, I, (0, 5.0, -2.95)); W_ = S["wh"] = node(I, (-.10, 3.9, -1.62)); W_.rotation_euler = (-.42, 0, 0); rr = tube([(.86 * math.cos(a), 0, .86 * math.sin(a)) for a in np.linspace(0, TAU, 70, endpoint=False)], .085, "rim", True, 10, wm_); rr.parent = W_; [Limb(.075, wm_, 3, None, W_).at((0, -.02, 0), (.42 * sx, -.03, -.05), (.84 * sx, 0, -.10)) for sx in (-1, 1)]; put(kneaded(lathe([(0, -.10), (.33, -.10), (.37, -.04), (.36, .05), (0, .07)], 60), .01, 2.), wm_, W_, (0, 0, 0), (math.pi / 2, 0, 0)); decal("logo", lambda u, v: (-.27 + .54 * u, -.113 + 0 * u, (v - .5) * .137), hexc("#f6ecdc"), .5, 0, 50, 12, W_, .25)
    fur, crm = claymat("#e08a35", .75, .55, .06, "cfur3"), claymat("#f7ead8", .75, .5, .08, "ccr3"); S["pw"] = [(Limb(.17, fur, 3, [1.3, 1.1, .95], I), put(ball(.20, .23, .17, 30, "pw", .05, i), crm, I)) for i in (0, 1)]; [Limb(.010, claymat("#3c241a", .5, .2, 0, "cink3"), 3, None, p_[1]).at((k * .07, -.222, .0), (k * .07, -.212, .05), (k * .065, -.15, .11)) for p_ in S["pw"] for k in (-1, 0, 1)]; gl = D.lights.new("gl", "AREA"); gl.size = .8; gl.energy = 13.; gl.color = (1., .72, .42); g_ = link(D.objects.new("gl", gl)); g_.parent = I; g_.location = (0, 2.4, .9); g_.rotation_euler = (.75, 0, 0); S["gl"] = g_
    # the dark swallows everything beyond the reach of the lamps: thin night-coloured veils that travel with the car
    bpy.context.scene.cycles.transparent_max_bounces = 40; vm = D.materials.new("veil"); vm.use_nodes = True; n, l = vm.node_tree.nodes, vm.node_tree.links; n.clear(); o = n.new("ShaderNodeOutputMaterial"); e = n.new("ShaderNodeEmission"); e.inputs[0].default_value = (*hexc("#0b1122"), 1); tr = n.new("ShaderNodeBsdfTransparent"); x = n.new("ShaderNodeMixShader"); x.inputs[0].default_value = FOG[0][1]; S["vx"] = x.inputs[0]; l.new(tr.outputs[0], x.inputs[1]); l.new(e.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); S["veil"] = []
    for d_, _ in FOG: q = grid(2, 2, "veil"); setv(q, np.array([(-90, 0, -40), (90, 0, -40), (-90, 0, 90), (90, 0, 90)], float)); o = obj("veil", q, vm); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; S["veil"].append((o, d_))
    # --- the little corners, large; a head lamp swings over them, its light always finds the way home
    G = S["mac"] = []; L = 2.3; cc = S["cc"] = corners(L, lambda x, y: abs(x) < 11 and -14 < y < 15); mm = claymat("#dcea3a", .30, .16, .03, "wallsm"); G.append(walls(cc, .018, mm, "big", lambda q: q + (XM, 0, 0))); G.append(put(box(40, 40, .4, 0), claymat("#6b6a12", .7, .3, 0, "under"), None, (XM, 2, -.35))); G.append(put(box(90, .4, 60, 0), claymat("#18203c", .8, .35, .02, "nightw"), None, (XM, 22, 10)))
    H = S["lamp"] = node(None, (XM, 0, 9)); rd = claymat("#d23a2e", .34, .22, .04, "lampred"); chm = grime(mat("chrome2", (.82, .83, .84), .16, 1.), 3., .05); put(kneaded(lathe([(0, 1.9), (.8, 1.75), (1.45, 1.1), (1.72, .2), (1.66, -.05), (0, -.05)], 90), .02, 1.2), rd, H); rg = tube([(1.56 * math.cos(a), 1.56 * math.sin(a), -.06) for a in np.linspace(0, TAU, 80, endpoint=False)], .15, "ringc", True, 8, chm); rg.parent = H; S["lens"] = mat("lensm", "#fff0c4", .15, 0, Coat_Weight=1., Emission_Color=hexc("#ffe7a8"), Emission_Strength=1.6); put(lathe([(0, -.34), (.7, -.27), (1.2, -.12), (1.46, .02), (0, .02)], 80), S["lens"], H); Limb(.34, rd, 3, None, H).at((0, 0, 1.7), (0, .5, 2.8), (0, 1.4, 4.2)); G += [q for q in H.children_recursive if q.type != "EMPTY"]
    ray = mat("ray", (1., .93, .62), .4, 0, Emission_Color=hexc("#ffe98a"), Emission_Strength=1.5); n, l, b = nodes(ray); o = [x for x in n if x.type == "OUTPUT_MATERIAL"][0]; tr = N(n, "BsdfTransparent"); x = N(n, "MixShader"); x.inputs[0].default_value = .55; l.new(tr.outputs[0], x.inputs[1]); l.new(b.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); ph = claymat("#fff6dc", .35, .25, .12, "photon"); b = nodes(ph)[2]; b.inputs["Emission Color"].default_value = (*hexc("#fff0c0"), 1); b.inputs["Emission Strength"].default_value = 1.6; pm = ball(.17, seg_=24, name="pho", amp=.06); pm.materials.append(ph); S["ray"] = []
    OF = ((-.55, -.10), (.60, .35))
    for i, (a, b_) in enumerate(OF): c = D.curves.new("ray", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .045; c.bevel_resolution = 4; c.materials.append(ray); sp = c.splines.new("POLY"); sp.points.add(5); o = link(D.objects.new("ray", c)); o.visible_shadow = False; G.append(o); B_ = [obj("pho", pm, None, 180) for _ in range(11)]; G += B_; S["ray"].append((c, a, b_, B_, i * .31))
    S["ml"] = [area((XM - 11, -15, 13), (XM, 0, 1), 8, 3600, (1., .95, .88)), area((XM + 13, -12, 6), (XM, 0, 0), 9, 1900, (.70, .84, 1.)), area((XM + 1, 12, 12), (XM, 0, 0), 9, 1500, (.9, .96, 1.))]
    S["key"] = [area((-14, -18, 18), (0, 0, 4), 9, 2600, (.78, .86, 1.)), area((13, -15, 9), (0, 0, 5), 8, 2400, (1., .86, .66)), area((3, 16, 20), (0, 2, 6), 9, 2600, (.62, .76, 1.))]
def frame(t):
    t = math.floor(t * FPS + 1e-4) / FPS; A = lambda *q: keys(t, *q); w = math.sin; rn = np.random.default_rng(int(round(t * FPS)) + 9); jit = lambda a=.008: float(rn.uniform(-a, a)); k = max(i for i, c in enumerate(CUTS) if t >= c - 1e-4); m, dog, cat, cam, T1, T2 = S["m"], S["dog"], S["cat"], S["cam"], S["t1"], S["t2"]; blink = lambda *q: max([0.] + [1. - abs(t - x) / .10 for x in q if abs(t - x) < .10]); mac = k == 3; pov = k in (0, 2)
    [setattr(q, "hide_render", mac) for q in S["who"] + S["road"]]; [setattr(q, "hide_render", not mac) for q in S["mac"] + S["ml"]]; hide(S["car"], k != 4); hide(cat.root, k != 4); hide(cat.wear, True); hide(dog.wear, True); hide(S["in"], not pov); S["gl"].hide_render = not pov; [hide(q.root, mac or k == 0) for q in S["tags"]]; [setattr(q.h, "hide_render", True) for q in S["tags"]]; [setattr(q, "hide_render", k != 4) for q in S["key"]]; S["moon"][0].hide_render = mac; [setattr(q, "hide_render", mac) for q in S["hl"]]; hide(CN.S["paw"][0].o, k != 4); hide(CN.S["paw"][1], k != 4); eye = nodes(S["eye"])[2].inputs["Emission Strength"]; eye.default_value = 0.
    [setattr(o, "hide_render", not pov) for o, _ in S["veil"]]
    world_ = [x for x in bpy.context.scene.world.node_tree.nodes if x.type == "BACKGROUND"][0]; world_.inputs[1].default_value = .40 if mac else .030
    if mac:
        u = t - CUTS[3]; a = A((8.32, -.24), (9.4, -.24), (10.3, .24), (11.28, .02)); H = S["lamp"]; R = 9.0; c0 = np.array((0., 0., .4)); dr = np.array((math.sin(a), 0., math.cos(a))); pos = c0 + R * dr; H.location = (XM + pos[0], pos[1], pos[2]); H.rotation_euler = (0, a, 0); ex = np.array((math.cos(a), 0, -math.sin(a))); ey = np.array((0, 1., 0)); grow = A((8.5, 0), (9.05, 1.))
        for c, ox, oy, B_, p0 in S["ray"]:
            s0 = pos - .30 * dr + ox * ex + oy * ey; P, d = trace(S["cc"], s0, -dr); back = (pos - P[-1]) @ dr - .30; P.append(P[-1] + d * max(.5, back / max(.2, float(d @ dr)))); Q = np.array(P); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); at = lambda v: np.array([np.interp(v, s, Q[:, i]) for i in range(3)]); e = grow * s[-1]
            for i, q in enumerate(c.splines[0].points): q.co = (*(at(min(e, s[min(i, len(s) - 1)])) + (XM, 0, 0)), 1)
            c.update_tag()
            for i, o in enumerate(B_): v = ((u * 6.5 + p0 * 2 + i * s[-1] / len(B_)) % s[-1]); o.hide_render = bool(v > e or v < .25); o.location = at(v) + (XM, 0, 0)
        d = seg(t, 8.32, 11.28); cam.at((XM + 1.4 - 2.2 * d, -18.6 + .6 * d, 26.5), (XM + .1, 0, 4.2), 28, focus=(XM, -.5, 3.), fstop=2.4); [setattr(f[0], "hide_render", True) for f in S["fl"]]; return
    # --- who stands where
    x, y, z = (MX, 0., 2.95) if k != 4 else (-3.1, -2.7, 2.95); m.root.location = (x, y, z); dog.root.location = (DX, -.9, .25) if k != 4 else (1.55, -3.6, 0); dog.root.rotation_euler = (0, 0, 0 if k != 4 else .10); lid = joy = False; h0 = Vector((x - 2.25, y - .7, 4.9)); h1 = Vector((x + 2.15, y - .8, 4.7)); hang = None; cy = 0.
    if pov:
        u = t - CUTS[k]; tt = np.linspace(0, u, 120)
        if k == 0: vel = np.interp(tt, (0, 2.2, 2.28, 2.95), (47., 47., 44., 0.)); dist = 145. - float(np.trapezoid(vel, tt)) if u > 0 else 145.; br = A((2.24, 0), (2.45, 1.), (2.9, .9), (3.12, -.25), (3.28, 0))
        else: vel = np.interp(tt, (0, .5, 2.2), (40., 36., 14.)); dist = 139. - float(np.trapezoid(vel, tt)) if u > 0 else 139.; br = A((6.5, 0), (6.9, .22), (8.3, .12))
        cy = -dist; cx = 1.0; zc = 6.3 + .05 * w(t * 19) + .03 * w(t * 31) - .25 * br; fov = 50.
        if k == 0: tg = Vector((cx + A((2.2, 0), (2.9, .85)) + .1, cy + 20, zc - 1.1 - 2.3 * br))
        else:
            T1.at((x + .95, -1.62, 6.3), .30 * w(t * 5.2) * (1 - .8 * A((7.2, 0), (8.0, 1.)))); c_ = T1.c(); zo = A((7.28, 0), (8.28, 1.)); tg = Vector((cx, cy + 60, zc - 2.2)).lerp(c_, A((6.6, 0), (7.3, 1.))); fov = math.degrees(2 * math.atan(math.tan(math.radians(25)) * math.exp(math.log((.98 / max(20, -cy - 1.5)) / math.tan(math.radians(25))) * zo)))
        cam.at((cx, cy, zc), tuple(tg), fov, focus=(cx, -1.6 if k == 2 and t > 7.2 else cy + 40, 5), fstop=11.); st = .05 * w(t * 5.) + .03 * w(t * 13) + (.10 * w((t - 2.3) * 30) * math.exp(-(t - 2.3) * 3) if k == 0 and t > 2.3 else 0); S["wh"].rotation_euler = (-.42, st, 0); W_ = S["wh"].location
        for i, (L, p_) in enumerate(S["pw"]): a = (2.55, .59)[i] + st * -1; c = Vector(W_) + Vector((.86 * math.cos(a), -.10 + .30 * math.sin(a), .80 * math.sin(a))); p_.location = c; L.at(tuple(c + Vector(((-.55, .55)[i], -1.1, -1.0))), tuple(c + Vector(((-.30, .30)[i], -.45, -.42))), tuple(c + Vector((0, -.04, -.03))))
        m.pose(.02, 0, 0, .05 + jit(), .05 + jit(), jit(.006), 0.); m.face(-.2, .4, 0., (-.1, 0), 0., .42); dog.pose(-.10 + jit(), .02 + jit(), .04 * w(t * 2), .4 * w(t * 9), 0., 0., .3); far = max(14., dist); eye.default_value = 1.1 * float(ss((95 - far) / 40)) * (k == 0)
        if k == 0 and t > 2.35: m.pose(-.12, 0, 0, -.10 + jit(), -.05 + jit(), jit(.006), 0.); m.face(-.9, 1.3, .8, (-.2, 0), 0., .30); h0, h1 = h0 + Vector((-.5, -.8, 2.6)), h1 + Vector((.5, -.8, 2.4))
        [setattr(o, "location", (0, cy + d_, 0)) for o, d_ in S["veil"]]; vk = 1. if k == 0 else 1 - A((7.15, 0), (7.95, 1.)); S["vx"].default_value = FOG[0][1] * vk; e = 4.6e4 * min(1., (far / 34) ** 1.5) * (1. if k == 0 else 1.2); q0 = (cx - 2.3, cy + 8, 2.9), (cx + 2.3, cy + 8, 2.9); aim = min(46., far - 8)
        for o, p in zip(S["hl"], q0): o.location = p; o.data.energy = e; o.rotation_quaternion = (Vector((p[0] * .9 + .3, cy + 8 + aim, lerp(5.6, 2.3, seg(aim, 12, 34)))) - Vector(p)).to_track_quat("-Z", "Y")
        if k == 2:
            th = max(.05, thru(-cy, vk)); v = lerp(12. / th, .22, A((7.35, 0), (8.0, 1.))); lit(v)
            bpy.context.view_layer.update(); hp = dog.neck.matrix_world @ Vector((0, -1.0, -.05)); T2.at(tuple(hp), .28 * w(t * 6.3 + 1)); g = 1 - A((7.45, 0), (7.95, 1.))
            for q, r_ in ((T1, .030), (T2, .024)): c_ = q.c(); q.h.hide_render = g < .02; q.h.location = c_ + Vector((0, -1.2, 0)); q.h.rotation_quaternion = cam.o.rotation_quaternion; s_ = r_ * (-cy) + .9; q.h.scale = (s_,) * 3; q.h.data.materials[0].node_tree.nodes["gain"].inputs[1].default_value = 2.6 / th * g * (.85 + .15 * w(t * 23))
    elif k == 1:
        # blinded in front of the bonnet; then the idea
        u = t - CUTS[1]; near = A((3.28, 0), (6.08, 1.)); cam.at((3.55, -26.0 + 1.2 * near, 7.2), (3.55, 0, 5.75), 31, focus=(3.2, -1.4, 6.2), fstop=2.2); look = A((4.15, 0), (4.45, 1.)); pull = A((4.72, 0), (5.30, 1.)); fl = A((3.28, 1.), (3.9, .8), (4.2, 0)); m.pose(-.12 * fl, 0, 0, .05 + .62 * look * (1 - pull * .75) + jit(), -.05 + .30 * look * (1 - pull * .7) + jit(), jit(.006), .004 * w(t * 2)); m.face(lerp(-.9, .9, pull), lerp(1.3, .5, look), .8 * (1 - look), (.5 * look * (1 - pull) + .35 * pull, -.5 * look + .2 * pull), blink(3.6, 4.55), .36); dog.pose(lerp(0., -.55, look * (1 - .5 * pull)) + jit(), lerp(.0, -.22, look) + jit(), .18 * pull * w(t * 4) + jit(), .8 * w(t * 14) * pull, blink(3.72, 4.6), pull, 1. - .5 * look); h0, h1 = h0 + Vector((-.5, -.8, 2.6)) * fl, (h1 + Vector((.4, -.8, 2.4)) * fl); pk = Vector((x + 1.55, y - 1.35, 4.6)); up = Vector((x + 1.25, -3.05, 7.35)); h1 = h1.lerp(pk, A((4.3, 0), (4.7, 1.))).lerp(up, pull)
        for o, p in zip(S["hl"], ((1.2, -21, 3.2), (6., -21, 3.2))): o.location = p; o.data.energy = 2.3e4 * (1 + .6 * math.exp(-u * 6)); o.rotation_quaternion = (Vector((p[0] * .6 + 1.5, 0, 4.9)) - Vector(p)).to_track_quat("-Z", "Y")
        hide(T1.root, pull < .25); hide(T2.root, True); T1.at(tuple(h1 + Vector((0, -.25, -.30))), .30 * w((t - 4.9) * 7) * math.exp(-max(0, t - 5.2) * 1.2), 0); lit(.1 + .55 * float(ss((pull - .55) / .3)) * (.8 + .2 * w(t * 11))); T1.h.hide_render = pull < .6; c_ = T1.c(); T1.h.location = c_ + Vector((0, .35, 0)); T1.h.rotation_quaternion = cam.o.rotation_quaternion; T1.h.scale = (3.4,) * 3; T1.h.data.materials[0].node_tree.nodes["gain"].inputs[1].default_value = .8 * float(ss((pull - .55) / .4))
    else:
        u = t - CUTS[4]; roll = 9.5 * (1 - float(ss(u / 1.35)) ** .8); wv = w((t - 12.2) * 10) * seg(t, 12.15, 12.3); S["car"].location = (-1.3 + roll, 2.3, .02); CN.S["whl"].rotation_euler = (0, roll / 1.75, 0); cat.root.location = (3.55 - 1.3 + roll, 2.45 + 2.3, 2.77); cat.pose(-.25 + jit(.005), .06 + jit(.005), .05 * wv + jit(.004), .30, 0., .05, 1. if 12.9 < t < 13.2 else 0., .5, .2, 0.); d = seg(t, 11.28, 13.6); cam.at((-.4, -35.0 + 1.1 * d, 8.3), (-.6, 0, 5.3), 31, focus=(.3, -3., 6.), fstop=1.8); m.pose(.02, 0, 0, .50 + jit(), .02 + jit(), .05 + jit(.006), .004 * w(t * 2)); m.face(1.2, .5, 0, (.5, .1), blink(12.6), .5); joy = lid = t > 12.95; h1 = Vector((x + 2.0, y - .9, 7.2 + .15 * abs(wv))) + Vector((.45 * wv, 0, 0)); dog.pose(.35 + jit(), -.10 + jit(), .12 * w(t * 3) + jit(), .9 * w(t * 14), blink(12.3), 1., .5)
        c = Vector((1.75 - 1.3 + roll, .2 + 2.3 - .5, 6.9)) + Vector((.35 * wv, -.2, .12 * abs(wv))); CN.S["paw"][1].location = c; CN.S["paw"][0].at(tuple(Vector((2.75 - 1.3 + roll, 3.9, 5.2))), tuple(Vector((2.1 - 1.3 + roll, 2.9, 5.7))), tuple(c)); nodes(CN.S["yl"])[2].inputs["Emission Strength"].default_value = 7.
        for o, p in zip(S["hl"], ((-5.6 + roll, 3.35, 3.1), (-5.6 + roll, 8.8, 3.1))): o.location = p; o.data.energy = 2.6e4; o.rotation_quaternion = (Vector((p[0] - 20, p[1] - 3., .2)) - Vector(p)).to_track_quat("-Z", "Y")
        bpy.context.view_layer.update(); T1.at((x + .95, y - 1.62, 6.3), .10 * w(t * 3.6)); T2.at(tuple(dog.neck.matrix_world @ Vector((0, -1.0, -.05))), .22 * w(t * 7.)); lit(.40)
    # --- arms, legs, closed eyes
    for i, h_ in enumerate((h0, h1)): m.arm(i, h_, .8); m.mits[i].location = h_; m.mits[i].rotation_euler = (.35, (.25, -.25)[i], (.25, -.25)[i])
    for i, sx in enumerate((-1, 1)): m.legs[i].at((x + sx * .85, y, z + .4), (x + sx * .95, y - .1, 2.2), (x + sx * .98, y - .1, 1.2), (x + sx * .98, y, .35)); m.shoes[i].location = (x + sx * 1.0, y - .42, .42); m.shoes[i].rotation_euler = (0, 0, sx * .12)
    for (e, sx, y_), ld, a in zip(m.eyes, m.lids, m.arc):
        sh = lid or e.scale.z < .62; hide(e, sh); hide(ld, True); hide(a.o, not sh); up_ = .13 if joy else -.03; r_ = m.r; f = lambda x_, z_: (x_, -math.sqrt(max(.01, 1 - (x_ / r_) ** 2 - (z_ / r_ / 1.04) ** 2)) * r_ * .93 - .035, z_); a.at(f(sx * .62 - .24, .27), f(sx * .62 - .09, .27 + up_), f(sx * .62 + .09, .27 + up_), f(sx * .62 + .24, .27))
    bpy.context.view_layer.update()
    for i in (0, 1): q = m.arms[i].s.points; a, b = Vector(q[-7].co[:3]), Vector(q[-2].co[:3]); m.cuff[i].location = a.lerp(b, .55); m.cuff[i].rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    yc = cy if pov else (-24. if k == 1 else -22.)
    for f, fx, fy, z0, v, p_, s_ in S["fl"]: o = f; o.hide_render = False; o.location = (fx + .5 * w(t * .8 + p_), yc + 6 + (fy - yc) % 80 if pov else yc + 4 + fy * .5, (z0 - t * v) % 20 - .2); o.scale = (s_,) * 3
