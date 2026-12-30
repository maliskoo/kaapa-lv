"""Where escalator steps go: one painted step is followed round the whole loop, up, flat, under the floor, round the wheel, upside down back, and out again. Unit: 10 centimetres. x along the escalator (up to the right), y away from the camera, z up."""
from kit import *
import numpy as np
from s_usbc import clear
DUR = 14.; SPP = 34; S = {}; BG = "#ff9d7a"; W2 = 5.; GR = 24 / (2 * math.pi); AX = np.array([2.0, -1.25]); TR = np.array([.75, -2.75])      # half width, sprocket radius, main axle and trailing wheel in the step's own frame
clip = lambda x, a=0., b=1.: min(b, max(a, x))
def build():
    """closed path of the step axle: positions, direction and the step's own tilt along it"""
    A = math.radians(30); RA = 11.; FL = 13.; pts, tan, lev = [], [], []
    def walk(incl):
        p = np.array([0., 0.]); a = 0.; out = [(p.copy(), 0., 1)]; st = .05
        def line(L, up=1):
            nonlocal p
            for _ in range(round(L / st)): p = p + st * np.array([math.cos(a), math.sin(a)]); out.append((p.copy(), a, up))
        def arc(da, r, up):
            nonlocal p, a
            n = round(abs(da) * r / st)
            for _ in range(n): a += da / n; p = p + abs(da) * r / n * np.array([math.cos(a - da / n / 2), math.sin(a - da / n / 2)]); out.append((p.copy(), a, up))
        line(FL); arc(A, RA, 1); line(incl); arc(-A, RA, 1); line(FL); arc(-math.pi, GR, 0); line(FL, 0); arc(A, RA + 0, 0); line(incl, 0); arc(-A, RA, 0); line(FL, 0); arc(-math.pi, GR, 0); return out
    # the way back is the same shape, only below; the slope is stretched until a whole number of steps fits
    def length(i): o = walk(i); return sum(np.linalg.norm(b[0] - a_[0]) for a_, b in zip(o, o[1:]))
    base = length(30.); N_ = round(base / 4); inc = 30. + (4 * N_ - base) / 2; o = walk(inc); P = np.array([q[0] for q in o]); a = np.array([q[1] for q in o]); u = np.array([q[2] for q in o]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); gap = P[-1] - P[0]; P = P - gap[None] * (s / s[-1])[:, None]; tilt = np.where(u == 1, 0., a); return s, P, a, tilt, N_
SS, PP, AA, TT, NST = build(); LL = SS[-1]
def at(s): s = s % LL; return np.array([np.interp(s, SS, PP[:, 0]), np.interp(s, SS, PP[:, 1])]), float(np.interp(s, SS, AA)), float(np.interp(s, SS, TT))
def rot(v, a): c, s_ = math.cos(a), math.sin(a); return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c])
def org(s): p, a, t = at(s); return p - rot(AX, t), t                       # where the front edge of the tread is
S0 = 5.0; SPEED = LL / DUR
def ex(poly, y0, y1, bev=0., name="ex"):
    """polygon in x-z pulled out along y"""
    me = prism(poly, -y1, -y0, name, bev, 2); me.transform(Matrix.Rotation(math.pi / 2, 4, "X")); return me
def join(L, name, m, sm=35):
    bm = bmesh.new(); [bm.from_mesh(x) for x in L]; me = D.meshes.new(name); bm.to_mesh(me); bm.free(); [D.meshes.remove(x) for x in L]; me.materials.append(m); return me
def pathtube(q, r, m, name="rail"): return tube([tuple(p) for p in q], r, name, m=m, res=5)
def scene():
    sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 16; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .5, rot=2.3, tint=(1., .98, .96), bg=hexc(BG))
    alu = mat("alu", (.62, .65, .70), .34, .6); alud = mat("alud", (.50, .53, .58), .42, .5); red = mat("red", "#c41e3f", .36, 0, Coat_Weight=.3); redd = mat("redd", "#8f1230", .42); yel = mat("yel", "#ffc814", .45); steel = mat("steel", (.60, .63, .68), .28, .75); blk = mat("blk", "#17191d", .45); rub = mat("rub", "#15161a", .55, 0, Coat_Weight=.2); floor = mat("floor", "#efe4d4", .28, 0, Coat_Weight=.5, Coat_Roughness=.08); cut = mat("cut", "#fff3e4", .7); conc = grime(mat("conc", "#d9cbb8", .8), .4, .05); oil = mat("oil", (.24, .26, .30), .3, .7); pan = mat("pan", (.60, .63, .67), .36, .6); S["kpan"] = clear(pan, 1.13)
    # one step: ribbed tread and curved riser, plate under it, two side brackets
    ris = [(4 * (1 - math.cos(a)), -4 * math.sin(a)) for a in np.linspace(0, math.radians(36), 14)]; ribs = []
    for i in range(31): y = -W2 + .1 + i * .327; ribs.append(ex([(3.96, .0), (3.96, -.12), (.10, -.12)] + [(x + .14, z) for x, z in ris[1:]][:0] + [(x + .13, z - .02) for x, z in ris[1:]] + [(x, z) for x, z in ris[::-1]], y, y + .175))
    plate = ex([(3.96, -.12), (3.96, -.34), (.34, -.34)] + [(x + .36, z) for x, z in ris[2:]] + [(x + .13, z) for x, z in ris[::-1]], -W2, W2)
    br = [ex([(3.7, -.34), (3.2, -.55), (2.45, -1.25), (2.3, -1.62), (1.7, -1.62), (1.25, -2.4), (1.1, -3.05), (.45, -3.05), (.42, -2.4), (.42, -.34)], y, y + .3, .03) for y in (-W2 + .35, W2 - .65)]; br.append(ex([(3.4, -.34), (3.4, -.62), (.5, -.62), (.5, -.34)], -.4, .4))
    ME = {k: (join([r.copy() for r in ribs], "ribs" + k, a), join([plate.copy()] + [b.copy() for b in br], "plate" + k, b_)) for k, a, b_ in (("n", alu, alud), ("r", red, redd))}
    ln = join([ex([(.10, .012), (.42, .012), (.42, -.06), (.10, -.06)], -W2 + .08, W2 - .08)] + [ex([(.42, .012), (3.9, .012), (3.9, -.06), (.42, -.06)], a, b) for a, b in ((-W2 + .08, -W2 + .42), (W2 - .42, W2 - .08))], "line", yel)
    wh = []
    for (cx, cz), r in ((AX, .42), (TR, .36)):
        for y in (-W2 - .55, W2 + .2): q = lathe([(0, 0), (r * .5, 0), (r * .55, .05), (r - .04, .05), (r, .09), (r, .30), (r - .04, .35), (0, .35)], 32); q.transform(Matrix.Translation((cx, y + .35, cz)) @ Matrix.Rotation(math.pi / 2, 4, "X")); wh.append(q)
        q = lathe([(0, 0), (.11, 0), (.11, 2 * W2 + 1.1), (0, 2 * W2 + 1.1)], 16); q.transform(Matrix.Translation((cx, W2 + .55, cz)) @ Matrix.Rotation(math.pi / 2, 4, "X")); wh.append(q)
    whm = join(wh, "wheels", blk); S["st"] = []
    for i in range(NST):
        k = "r" if i == 0 else "n"; e = link(D.objects.new("E", None)); S["st"].append(e)
        for me in (*ME[k], whm) + ((ln,) if k == "n" else (ln,)): o = link(D.objects.new("p", me)); o.parent = e; shade(o, 35) if i == 0 else None
    # chain on both sides, two kinds of links
    lk = [join([ex([(-.12 + .16 * math.cos(a), .16 * math.sin(a)) for a in np.linspace(math.pi / 2, 1.5 * math.pi, 10)] + [(1.12 + .16 * math.cos(a), .16 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 10)], y, y + .07) for y in ys] + [(lambda q: (q.transform(Matrix.Translation((0, .22, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")), q)[1])(lathe([(0, 0), (.13, 0), (.13, .34), (0, .34)], 14))], "link", oil) for ys in ((-.16, .10), (-.08, .02))]; S["ch"] = []
    for j in range(round(LL)):
        for y in (-W2 - .95, W2 + .95): o = link(D.objects.new("lk", lk[j % 2])); o.location.y = y; S["ch"].append((o, j))
    # sprockets: real tooth count, pitch 1
    T = 24; prof = []
    for i in range(T):
        for f, r in ((-.30, GR - .20), (-.17, GR + .22), (.17 - .06, GR + .24), (.30, GR - .20)): a = 2 * math.pi * (i + .5 + f) / T; prof.append((r * math.sin(a), r * math.cos(a)))
    S["gear"] = []; ends = [(at(13. + 0)[0], 0)]; up = PP[np.argmax(PP[:, 0])]; lo = PP[np.argmin(PP[:, 0])]; S["cen"] = (np.array([up[0] - GR, up[1]]), np.array([lo[0] + GR, lo[1]]))
    for c in S["cen"]:
        e = link(D.objects.new("g", None)); e.location = (c[0], 0, c[1]); S["gear"].append(e)
        for y in (-W2 - 1.05, W2 + .85):
            o = obj("gear", ex(prof[::-1], y, y + .2, .02), steel); xs = [obj("x", ex([(2.35 * math.cos(b) + .72 * math.cos(a), 2.35 * math.sin(b) + .72 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)], y - 1, y + 1)) for b in np.arange(6) * math.pi / 3]; bpy.context.view_layer.update(); mods(o, *[("BOOLEAN", {"object": x, "operation": "DIFFERENCE", "solver": "EXACT"}) for x in xs]); [D.objects.remove(x) for x in xs]; o.data.materials.clear(); o.data.materials.append(steel); shade(o, 35); o.parent = e
        q = lathe([(0, 0), (.75, 0), (.75, 2 * W2 + 2.1), (0, 2 * W2 + 2.1)], 48); q.transform(Matrix.Translation((0, W2 + 1.05, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")); o = obj("shaft", q, alud, 40); o.parent = e
    # rails under both kinds of wheels
    s = np.linspace(0, LL, 900); mains, trails = [], []
    for v in s: p, a, t = at(v); n = np.array([math.sin(a), -math.cos(a)]); mains.append((p + n * .55, a)); q = p + rot(TR - AX, t); trails.append(q)
    trails = np.array(trails); d = np.gradient(trails, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    seg_ = lambda lo_, hi: (s >= lo_) & (s <= hi); up1 = SS[TT == 0]; e1 = float(SS[np.where((np.diff((AA != TT).astype(int)) != 0) | (np.diff((TT == 0).astype(int)) != 0))[0]].min()) if False else None
    top_end = float(SS[np.argmax(PP[:, 0] > S["cen"][0][0] - .01)]); half = math.pi * GR; bot0 = top_end + half; bot1 = LL - half
    for y in (-W2 - .38, W2 + .38):
        for lo_, hi in ((0, top_end), (bot0, bot1)):
            k = seg_(lo_, hi); pathtube([(m[0][0], y, m[0][1]) for m, z in zip(mains, k) if z], .10, steel); pathtube([(q[0] + dd[1] * .47, y, q[1] - dd[0] * .47) for q, dd, z in zip(trails, d, k) if z], .10, steel)
    # floors with their combs, cut open towards the camera
    zt = float(org(top_end - 4)[0][1]); zb = float(org(4.)[0][1]); xt = S["cen"][0][0] - 5.2; xb = S["cen"][1][0] + 5.2; S["zt"], S["xt"], S["zb"], S["xb"] = zt, xt, zb, xb
    for x0, x1, z, sg in ((xt, xt + 90, zt, 1), (xb - 90, xb, zb, -1)):
        for m, a, b, y0, y1 in ((floor, .02, -.5, -W2 - 1.5, 60), (conc, -.5, -2.0, -W2 - 1.3, 60)): o = obj("slab", ex([(x0 + (3.0 if m is conc and sg > 0 else 0), z + a), (x1 - (3.0 if m is conc and sg < 0 else 0), z + a), (x1 - (3.0 if m is conc and sg < 0 else 0), z + b), (x0 + (3.0 if m is conc and sg > 0 else 0), z + b)][::-1], y0, y1, .03), m)
        e = x0 if sg > 0 else x1; obj("combp", ex([(e - sg * .1, z + .03), (e + sg * 2.4, z + .10), (e + sg * 2.4, z - .1), (e - sg * .1, z - .1)][::-sg], -W2 - .4, W2 + .4, .02), steel); L = []
        for i in range(30): y = -W2 + .1 + i * .327 + .20; L.append(ex([(e + sg * .5, z + .05), (e - sg * .55, z - .055), (e - sg * .55, z - .10), (e + sg * .5, z - .10)][::-sg], y, y + .10))
        o = link(D.objects.new("comb", join(L, "comb", yel)))
    # far balustrade: skirt, glass, handrail
    u = np.linspace(2, top_end - 2, 160); O = np.array([org(v)[0] for v in u]); far = W2 + 1.35
    def band(lo_, hi, y0, y1, m, name): poly = [(p[0], p[1] + lo_) for p in O] + [(p[0], p[1] + hi) for p in O[::-1]]; o = obj(name, ex(poly, y0, y1, .02), m); return shade(o, 40)
    band(-3.6, .9, far, far + .25, alu, "skirt"); gls = mat("gls", (1, 1, 1), .05); clear(gls, 1.4, (.86, .95, .96)).default_value = 1.; band(.9, 8.3, far + .06, far + .20, gls, "glass"); hr = [(p[0], far + .12, p[1] + 8.55) for p in O]; a0 = hr[0]; a1 = hr[-1]; lo2 = [(a0[0] - 3.0 * math.sin(a), a0[1], a0[2] - 3.0 + 3.0 * math.cos(a)) for a in np.linspace(math.pi, 0, 16)]; hi2 = [(a1[0] + 3.0 * math.sin(a), a1[1], a1[2] - 3.0 + 3.0 * math.cos(a)) for a in np.linspace(0, math.pi, 16)]; pathtube(lo2 + hr[1:-1] + hi2, .42, rub, "hand")
    nr = -W2 - 1.5; ee = [(O[0][0] - 14, O[0][1])] + [tuple(p) for p in O] + [(O[-1][0] + 14, O[-1][1])]; o = shade(obj("near", ex([(p[0], p[1] - 13.) for p in ee] + [(p[0], p[1] + .55) for p in ee[::-1]], nr - .2, nr, .02), pan), 40); S["near"] = o
    # the passenger: a paper bag
    bw, bd, bh = 1.6, 2.7, 3.4; pap = mat("paper", "#fffaf2", .72, 0, Subsurface_Weight=.08, Subsurface_Scale=.2); B = S["bag"] = link(D.objects.new("bag", None))
    def side(X, Y): return bmesh
    V = [];
    for z in np.linspace(0, bh, 22): k = z / bh; pin = .30 * math.sin(math.pi * min(1, k * 1.0)) * .9 * k; V.append([(-bd / 2, -bw / 2, z), (0, -bw / 2, z), (bd / 2, -bw / 2, z), (bd / 2 - pin, 0, z), (bd / 2, bw / 2, z), (0, bw / 2, z), (-bd / 2, bw / 2, z), (-bd / 2 + pin, 0, z)])
    o = fast(np.array(V), lattice(22, 8)[:, ::-1], "bagb", pap, False); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .03; o.parent = B; q = obj("bagf", box(bd - .02, bw - .02, .04), pap); q.location = (0, 0, .03); q.parent = B
    lg = text("kaapa", .50, "kaapa-pdf-display.ttf", .015, .002); lg.transform(Matrix.Rotation(math.pi / 2, 4, "X")); lg.transform(Matrix.Scale(.93, 4)); o = obj("logo", lg, mat("ink", "#9e1b32", .6)); o.location = (0, -bw / 2 - .02, 1.5); o.parent = B; S["blogo"] = o
    # the bag stands with its broad side to the camera
    B.rotation_euler = (0, 0, 0)
    for z_ in (1, -1): h = [(-.62, z_ * bw * .5, bh - .25), (-.60, z_ * bw * .5, bh + .4), (-.32, z_ * bw * .44, bh + 1.05), (0, z_ * bw * .42, bh + 1.2), (.32, z_ * bw * .44, bh + 1.05), (.60, z_ * bw * .5, bh + .4), (.62, z_ * bw * .5, bh - .25)]; o = tube(spline(h, 8), .055, "handle", m=redd, res=5); o.parent = B
    S["L"] = [area((-20, -60, 60), (30, 0, 6), 50, 62000, (1, .97, .93)), area((80, -50, 40), (30, 0, 6), 50, 36000, (.95, .97, 1)), area((30, -46, -24), (30, 0, 4), 50, 21000, (1, .97, .95))]; S["L"][2].data.use_shadow = False; S["cam"] = Cam(30)
def frame(t):
    s = S0 + SPEED * t
    for i, e in enumerate(S["st"]): o, a = org(s - i * 4.); e.location = (o[0], 0, o[1]); e.rotation_euler = (0, -a, 0)
    for o, j in S["ch"]: p, a, _ = at(s + j); o.location.x, o.location.z = p; o.rotation_euler = (0, -a, 0)
    for e, c in zip(S["gear"], S["cen"]): e.rotation_euler = (0, s / GR, 0)
    # the bag: drops on, rides, slides on to the upper floor and stays
    o, a = org(s); x = o[0] + 2.0; z = o[1]; stop = S["xt"] + 1.6; B = S["bag"]; f = clip((t + .0) / .28); dz = 3.2 * (1 - f * f) + (.22 * math.sin(math.pi * clip((t - .28) / .16)) if .28 < t < .44 else 0); over = x > stop or o[0] > S["xt"] or t > 7
    if x < stop and t < 7: B.location = (x, -.2, z + dz)
    else: B.location = (stop + .9 * out(clip((t - S.setdefault("tb", t if x >= stop else 0)) / .5)) if False else stop + .8 * (1 - math.exp(-max(0, (s - S0) - (SX - S0)) / 3.)), -.2, S["zt"] + .05)
    B.scale = (1, 1, 1)
    S["kpan"].default_value = io(seg(t, 2.0, 3.2)) if t < 12.8 else 1 - io(seg(t, 12.9, 13.9))
    tg, _, _ = at(s); sm_ = np.mean([at(s + q)[0] for q in np.linspace(-7, 9, 17)], 0); c = S["cam"]
    k = lambda *q: keys(t, *q); off = k((0, (-10., -40., 13.)), (2.6, (-9., -46., 14.)), (4.6, (-2., -47., 5.)), (6.4, (5., -47., -5.)), (9.4, (3., -50., -7.)), (11.6, (-5., -46., -4.)), (12.9, (-8., -44., 5.)), (14., (-10., -40., 13.))); fv = k((0, 34.), (3., 38.), (6., 34.), (9.5, 38.), (14., 34.)); up_ = k((0, 1.2), (4., 1.2), (5.8, 2.6), (7., 3.8), (12., 3.8), (14., 1.2)); c.at((sm_[0] + off[0], off[1], sm_[1] + off[2]), (sm_[0], 0, sm_[1] + up_), fv, focus=(tg[0], -4, tg[1]), fstop=1.6)
def _sx():
    s = S0; xt = None
    while True:
        s += .02
        if org(s)[0][0] + 2.0 >= (PP[:, 0].max() - GR) - 5.2 + 1.6: return s
SX = _sx()
