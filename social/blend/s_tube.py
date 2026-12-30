"""Stop-motion clay film: a tube of face cream that seems to be empty. Squeezed, shaken, nearly thrown away, then cut open: a good spoonful is still inside. No words. Unit 10 cm."""
from clay import *
FPS = 12.5; DUR = 13.2; SPP = 48; S = {}; CAP = .62; LEN = 2.75; CUT = .50; BIN = 2.55; K = .74      # tube: cap, then LEN of soft plastic up to the flat end
NZ, NA = 56, 72
def shape(s, a, full=0., squeeze=0., open_=0., seed=0., wob=0.):
    """the wall of a nearly empty tube at height s (0 shoulder .. 1 flat end) and angle a; open_: the cut edge pushed round"""
    s = np.asarray(s, float); q = np.clip(s, 0, 1); w = .56 + .36 * q ** 1.25; h = .56 * (1 - q) ** .85 + .035; h = h * (1 - (1 - full) * .46 * np.sin(np.pi * np.clip(q * 1.05, 0, 1)) ** .8); g = np.exp(-((q - .46) / .20) ** 2)
    h = h * (1 - .62 * squeeze * g); w = w * (1 + .10 * squeeze * g); o = open_ * np.clip(q / CUT, 0, 1) ** 1.5; h = h * (1 - o) + .43 * o; w = w * (1 - o) + .70 * o
    x, y = w * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .92, h * np.sin(a); d = (1 - full) * (1 - .6 * o) * (.040 * np.sin(q * 11 + 2.2 * np.cos(a) + seed) + .028 * np.sin(q * 23 + 3 * np.sin(a) * 1.5 + seed * 2 + wob)) * np.sin(np.pi * q) ; y = y + d * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .5; return x, y
class Tube:
    def __init__(s, lo, hi, body, band, parent, inner):
        s.lo, s.hi = lo, hi; n = s.n = max(8, int(NZ * (hi - lo))); s.o = node(parent); me = D.meshes.new("tube"); f = [(j * NA + i, j * NA + (i + 1) % NA, (j + 1) * NA + (i + 1) % NA, (j + 1) * NA + i) for j in range(n - 1) for i in range(NA)]; me.from_pydata([(0, 0, 0)] * (n * NA), [], f); me.materials.append(body); me.materials.append(band); me.materials.append(inner); s.me = me; s.q = np.linspace(lo, hi, n); u = obj("tube", me, None, 180); u.parent = s.o; so = u.modifiers.new("s", "SOLIDIFY"); so.thickness = .035; so.offset = -1.; so.material_offset = 2; so.material_offset_rim = 2; su = u.modifiers.new("u", "SUBSURF"); su.render_levels = 1; s.u = u
        for p in me.polygons: z = (p.index // NA + .5) / (n - 1) * (hi - lo) + lo; p.material_index = 1 if .20 < z < .40 else 0
    def set(s, **k):
        a = np.linspace(0, 2 * np.pi, NA, endpoint=False); Q, A = np.meshgrid(s.q, a, indexing="ij"); x, y = shape(Q, A, **k); setv(s.me, np.stack([x, y, CAP + .16 + Q * LEN + .02 * np.sin(3 * A) * 0], -1).reshape(-1, 3)); s.u.update_tag()
def cream(name="cream"): return mat(name, "#fff0d2", .20, 0, Subsurface_Weight=.35, Subsurface_Radius=(1., .8, .55), Subsurface_Scale=.10, Coat_Weight=.5, Coat_Roughness=.10)
def dab(r=.3, swirl=1.6, peak=.7):
    """a soft peak of cream, flat side at the origin, tip up"""
    n, m = 40, 72; V = []
    for j in range(n):
        u = j / (n - 1)
        for i in range(m): a = 2 * math.pi * i / m; k = 1 + .10 * math.sin(3 * a + u * 9 * swirl) * math.sin(math.pi * min(1, u * 1.1)); rr = r * k * (math.sin(math.pi * min(1., .5 + u * .5)) ** .8 if u < .35 else (1 - (u - .35) / .65) ** 1.15 * .99 + .02 * (1 - u)); V.append((rr * math.cos(a) + r * .20 * u ** 3, rr * math.sin(a), r * (peak * 2.0 * u ** 1.5)))
    F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(n - 1) for i in range(m)]; F += [tuple(range(m - 1, -1, -1)), tuple((n - 1) * m + i for i in range(m))]; me = D.meshes.new("dab"); me.from_pydata(V, [], F); [setattr(p, "use_smooth", True) for p in me.polygons]; return me
def scissors(metal, grip):
    """pivot at the origin, blades to -x, plane x-y; two halves"""
    R = []
    for k in (1, -1):
        e = node(); bl = [(0.30, k * -.20), (.30, k * .10), (-.2, k * .16), (-1.2, k * .125), (-2.2, k * .045), (-2.42, k * .0), (-2.2, k * -.02), (-1.0, k * -.035)]; bl = bl if k > 0 else bl[::-1]; put(prism(bl, .0, .05, "blade", .012, 2), metal, e, (0, 0, -.052 if k > 0 else .002)); sh = Limb(.115, metal, 3, [1, 1, 1], e); sh.at((.2, k * -.04, 0), (.65, k * -.26, 0), (1.05, k * -.40, 0))
        put(kneaded(bm_mesh("grip", lambda b: ring3(b, .47, .60, .155)), .03, 2., k), grip, e, (1.55, k * -.52, 0)); R.append(e)
    put(lathe([(0, .10), (.09, .095), (.115, .06), (.115, -.09), (0, -.10)], 32), metal, R[0]); return R
def ring3(b, rx, ry, r, n=64, m=20):
    V = [[b.verts.new(((ry + r * math.cos(t)) * math.cos(a), (rx + r * math.cos(t)) * math.sin(a), r * 1.15 * math.sin(t))) for t in [2 * math.pi * j / m for j in range(m)]] for a in [2 * math.pi * i / n for i in range(n)]]
    for i in range(n):
        for j in range(m): b.faces.new((V[i][j], V[(i + 1) % n][j], V[(i + 1) % n][(j + 1) % m], V[i][(j + 1) % m]))
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
def scene():
    rng = np.random.default_rng(5); bpy.context.scene.render.use_motion_blur = False; world("studio", .50, rot=1.1, tint=(1., .97, .93), bg=hexc("#1f6b66"))
    # bathroom: glazed tiles, a round mirror without a reflection of anything odd, a shelf with bottles
    tl = [claymat(c, .26, .22, .02, "tile") for c in ("#2c8a82", "#2f938a", "#287f78", "#318f80")]; gr = claymat("#d9e4dc", .8, .3, 0, "grout"); put(box(40, .3, 30, 0), gr, None, (0, 7.42, 6))
    tm = [kneaded(box(1.88, .34, 1.88, .10, 3), .035, 1.1, i * 1.7) for i in range(4)]; [me.materials.append(tl[i]) for i, me in enumerate(tm)]
    for i in range(-5, 6):
        for j in range(-3, 7): q = obj("t", tm[(i * 3 + j * 5) % 4], None, 180); q.location = (i * 2.02 + .3, 7.25 + .03 * math.sin(i * 7 + j * 3), j * 2.02 + .6); q.rotation_euler = (.012 * math.sin(i * 5 + j), .02 * math.sin(i + j * 4), .012 * math.cos(i * 3 + j * 2))
    wd = claymat("#c98d57", .55, .3, 0, "wood"); put(kneaded(box(7.5, 1.7, .32, .10, 3), .03, .9, 2.), wd, None, (4.6, 6.2, 5.1)); put(kneaded(box(5., 1.7, .32, .10, 3), .03, .9, 3.), wd, None, (-5.3, 6.2, 6.9))
    for x, z, h, r, c, c2 in ((2.35, 5.28, 1.9, .55, "#f2c14e", "#f7efe2"), (3.75, 5.28, 1.25, .62, "#f7efe2", "#ef7f6d"), (5.0, 5.28, 2.3, .45, "#ef9fb2", "#7a2c3e"), (-3.6, 7.08, 1.5, .60, "#ef7f6d", "#f7efe2"), (-4.9, 7.08, 2.1, .50, "#f7efe2", "#2b3a55")):
        put(kneaded(lathe([(0, 0), (r * .9, 0), (r, .10), (r, h * .72), (r * .92, h * .80), (r * .42, h * .86), (r * .42, h * .92), (0, h * .92)], 56), .03, 2., x), claymat(c, .30, .25, .06, "bottle"), None, (x, 6.0, z)); put(kneaded(lathe([(0, h * .88), (r * .52, h * .88), (r * .52, h * 1.12), (r * .46, h * 1.16), (0, h * 1.16)], 40), .02, 2.), claymat(c2, .4, .3, 0, "cap"), None, (x, 6.0, z))
    gl = claymat("#4f9a4c", .5, .4, .1, "leaf"); put(kneaded(lathe([(0, 0), (.62, 0), (.78, 1.0), (.84, 1.02), (.84, 1.2), (.7, 1.2), (.62, .9), (0, .9)], 48), .03, 2.), claymat("#e8ddcb", .6, .4, 0, "pot"), None, (-6.4, 6.0, 7.08))
    for i in range(11): a = i * 2.4; lf = Limb(.20, gl, 4, [.6, 1.1, 1., .35]); r = 1.3 + .3 * math.sin(i * 3.); lf.at((-6.4, 6., 8.), (-6.4 + math.cos(a) * r * .45, 6. + math.sin(a) * r * .3, 9.0 + .2 * (i % 3)), (-6.4 + math.cos(a) * r * .95, 6. + math.sin(a) * r * .6, 9.1 + .25 * (i % 4)), (-6.4 + math.cos(a) * r * 1.35, 6. + math.sin(a) * r * .8, 8.5 + .3 * (i % 3)))
    # the table
    put(kneaded(box(17, 6.2, .56, .16, 4), .03, .35, 1.), claymat("#f6e3cf", .46, .28, .05, "table"), None, (0, -2.65, -.28)); put(box(16, 4.6, 6, .1), claymat("#e7b7a8", .6, .3, 0, "front"), None, (0, -2.3, -3.5))
    # her: a towel round the hair, a dressing gown
    p = S["p"] = Person(-.35, -2.72, SKIN["elza"], "#f08d83", scale=1., seed=3.1, hips=2.05, tall=5.6); p.root.location.y = 2.4; p.head(1.66, eye=.185, nose=(.25, .33, .25)); sk = p.sk; p.arc = [Limb(.052, p.browm, 4, [.6, 1.1, 1.1, .6], p.h) for _ in (0, 1)]; tw = claymat("#f6d36b", .85, .6, .05, "towel"); R = p.r
    ck = claymat("#e8766b", .6, .3, .1, "cheek"); neck = put(ball(.98, .72, 1.25, 40, "chest", .02), sk, p.up, (0, -1.02, p.tall - .62)); neck.rotation_euler = (.10, 0, 0)
    lp = claymat("#fbe3da", .8, .55, .05, "lapel")
    for sx in (-1, 1): Limb(.36, lp, 5, [.9, 1.05, 1.1, 1.05, 1.], p.up).at((sx * 1.02, .35, p.tall + .22), (sx * 1.10, -.75, p.tall - .15), (sx * .72, -1.62, p.tall - 1.05), (sx * .10, -1.86, p.tall - 1.95), (-sx * .75, -1.80, p.tall - 3.7))
    t = lathe([(0, 1.35), (.7, 1.28), (1.3, .95), (1.72, .35), (1.86, -.35), (1.80, -.72), (1.62, -.80)], 72); put(kneaded(t, .06, 1.3, 1.), tw, p.h, (0, .42, 1.70), (.30, 0, 0))
    for i in range(6): f = i / 5; z0 = lerp(1.52, 2.14, f); w = lerp(1.50, .98, f); yb = lerp(-1.00, -.70, f); Limb(lerp(.29, .27, f), tw, 5, [.8, 1.05, 1.1, 1.05, .8], p.h).at((-w, .15, z0 + .05 + .25 * f), (-w * .72, yb * .82, z0 + .18), (.05, yb * 1.14 - .1, z0 + .42 + .12 * math.sin(i * 2)), (w * .74, yb * .80, z0 + .55), (w * .98, .25, z0 + .50))
    for i in range(5): a = i / 5 * 2 * math.pi; Limb(.36, tw, 5, [1., 1.1, 1., .85, .55], p.h).at((math.cos(a) * .55, .05 + math.sin(a) * .45, 2.0), (math.cos(a + .8) * .62, .05 + math.sin(a + .8) * .52, 2.55), (math.cos(a + 1.6) * .50, .10 + math.sin(a + 1.6) * .42, 3.05), (.10 + math.cos(a + 2.4) * .30, .2 + math.sin(a + 2.4) * .28, 3.45), (.25, .32, 3.72))
    p.mits = [p.mitten(0, sk, .54), p.mitten(1, sk, .54)]; p.fing = [put(ball(.185, .18, .46, 28, "finger", .03, i), sk, m_, (0, 0, .66)) for i, m_ in enumerate(p.mits)]; p.cuff = [put(kneaded(lathe([(.44, -.22), (.60, -.25), (.67, 0), (.61, .24), (.44, .22)], 40), .04, 2., i), lp) for i in (0, 1)]
    # the tube, whole and in two halves, its cap
    body, band = claymat("#fdf4e8", .34, .22, .10, "plastic"), claymat("#ef6f5e", .36, .22, .06, "band"); inner = mat("inner", "#fbf6ee", .35); capm = claymat("#ef6f5e", .32, .2, .05, "capm"); cr = S["cream"] = cream()
    T = S["T"] = node(); T.scale = (K,) * 3; S["whole"] = Tube(0, 1, body, band, T, inner); S["low"] = Tube(0, CUT, body, band, T, inner); U = S["U"] = node(); U.scale = (K,) * 3; S["top"] = Tube(CUT, 1, body, band, U, inner); sh = put(lathe([(.565, CAP + .19), (.545, CAP + .06), (.24, CAP - .06), (.22, CAP - .38), (.12, CAP - .38), (.12, CAP - .1), (0, CAP - .1)], 64), body, T)
    n = 34; prof = lambda k: [((r + .022 * math.cos(k * a)) * math.cos(a), (r + .022 * math.cos(k * a)) * math.sin(a), z) for r, z in ((.50, 0), (.56, .05), (.56, CAP - .05), (.50, CAP)) for a in np.linspace(0, 2 * math.pi, n * 6, endpoint=False)]
    V = prof(n); m = n * 6; F = [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(3) for i in range(m)] + [tuple(range(m - 1, -1, -1)), tuple(3 * m + i for i in range(m))]; me = D.meshes.new("cap"); me.from_pydata(V, [], F); S["cap"] = put(me, capm); S["cap"].data.shade_smooth() if hasattr(S["cap"].data, "shade_smooth") else None; shade(S["cap"], 40)
    # cream left inside: a thick coat that rises at the walls
    r_, a_ = np.meshgrid(np.linspace(0, 1, 40), np.linspace(0, 2 * np.pi, 96, endpoint=False), indexing="ij"); S["ra"] = (r_, a_); f = [(j * 96 + i, j * 96 + (i + 1) % 96, (j + 1) * 96 + (i + 1) % 96, (j + 1) * 96 + i) for j in range(39) for i in range(96)]; me = D.meshes.new("in"); me.from_pydata([(0, 0, 0)] * (40 * 96), [], f); [setattr(q, "use_smooth", True) for q in me.polygons]; S["in"] = put(me, cr, T)
    S["dol"] = put(dab(.36, 1.3, 1.05), cr); put(ball(.33, .31, .30, 40, "blob", .10, 3.), cr, S["dol"], (0, 0, -.02)); S["dabs"] = [put(dab(r, 1.5, .55), cr, p.h) for r in (.36, .36, .20)]
    S["sc"] = scissors(mat("steel", (.80, .81, .83), .20, 1.), claymat("#2f5fb3", .4, .3, .02, "grips"))
    # a little bin with used tissues
    b = S["bin"] = node(None, (BIN, -1.2, 0)); put(kneaded(lathe([(0, .02), (.98, .02), (1.02, .08), (1.24, 2.0), (1.32, 2.06), (1.32, 2.16), (1.22, 2.18), (1.14, 2.02), (.94, .16), (0, .16)], 72), .025, 1.6, 2.), claymat("#c9d7d4", .34, .3, .02, "bin"), b); wt = claymat("#fbfaf6", .85, .7, .2, "tissue")
    for x, y, z, r, s_ in ((-.35, -.2, 1.75, .55, 1), (.45, .15, 1.70, .52, 2), (.0, .5, 1.62, .5, 3), (.15, -.55, 1.55, .45, 4)):
        q = ball(r, r * .95, r * .85, 64, "tissue", 0.); co = lambda c, s_=s_: c * (1 + .20 * np.abs(np.sin(c[:, 0] * 6 + s_) * np.sin(c[:, 1] * 7 + s_ * 2)) + .16 * np.abs(np.sin(c[:, 2] * 9 + c[:, 0] * 5 + s_)))[:, None] - 0; put(warp(q, co), wt, b, (x, y, z), (s_, s_ * 2, 0))
    area((-9, -13, 13), (0, 0, 2.5), 7, 2300, (1., .93, .84)); area((11, -10, 8), (0, 0, 2), 9, 950, (.86, .95, 1.)); area((3, 5.5, 13), (0, 1, 4), 5, 900, (1., .95, .88)); area((0, -7, 14), (0, 5.5, 5), 9, 900, (1, .97, .92)); S["cam"] = Cam(28)
def frame(t):
    t = math.floor(t * FPS + 1e-4) / FPS; p = S["p"]; A = lambda *k: keys(t, *k); rn = np.random.default_rng(int(round(t * FPS)) + 40); jit = lambda a=.010: float(rn.uniform(-a, a)); T, U = S["T"], S["U"]; hide = lambda o, h: [setattr(q, "hide_render", h) for q in [o, *o.children_recursive]]
    two, four, five = t >= 3.44, t >= 6.0, t >= 10.0                       # she shakes it | over the bin | scissors, close | her face
    # --- squeeze: three times, each harder
    sq = max(A((.40, 0), (.62, 1), (.95, 1), (1.15, 0)), A((1.15, 0), (1.34, 1), (1.70, 1), (1.88, 0)), 1.12 * A((1.88, 0), (2.06, 1), (2.38, 1), (2.52, 0))) if t < 2.6 else 0.
    sk = math.sin((t - 2.56) * 2 * math.pi * 3.4) * seg(t, 2.52, 2.6) * (1 - seg(t, 2.95, 3.05)) if t < 3.1 else 0.
    cam = S["cam"]; hide(S["low"].u, not four); hide(S["top"].u, not four); hide(S["whole"].u, four); hide(S["bin"], not two or four); hide(S["sc"][0], not (6.0 <= t < 8.4)); hide(S["sc"][1], not (6.0 <= t < 8.4)); hide(S["in"], t < 7.36); [hide(d, not five) for d in S["dabs"]]
    if not four:
        if not two: pos = Vector((-.35, -2.9 + .05 * sq, .42 + .30 * sk + .08 * sq)); rot = (0.0, .06 * jit(1) * sq, 0)
        else:
            go = A((3.44, .25), (4.05, 1.), (4.75, 1.), (5.15, .92), (6.0, .90)); pos = Vector((-.2, -2.75, .9)).lerp(Vector((BIN - .10, -1.5, 2.55)), go); up = A((4.45, 0), (5.1, 1.)); rot = (-.10, .10 * go + .05 * math.sin(t * 5) * (1 - up), .25 * up); pos += Vector((.05, -.35, .55)) * up
        pos += Vector((jit(), 0, jit())); T.location = pos; T.rotation_euler = rot; S["whole"].set(squeeze=sq, wob=t * 9 * (sk != 0))
        c = S["cap"]; c.parent = None if not two else T; c.matrix_parent_inverse = Matrix.Identity(4); c.location = (1.45, -3.6, 0) if not two else (0, 0, 0); c.scale = (K,) * 3 if not two else (1, 1, 1); c.rotation_euler = (0, 0, .4)
        hide(S["dol"], True)
    [hide(f, t < 8.4 or (i == 0 and t < 10.)) for i, f in enumerate(p.fing)]
    # --- faces
    if not two:
        p.pose(.05 + .12 * sq + jit(.006), .02 * sq, 0, -.04 + jit(), .20 - .06 * sq - A((3.02, 0), (3.2, .20)) + jit(), .03 * sq + jit(.008)); st = min(1., sq); p.face(lerp(A((0, .5), (.4, .3), (2.5, -.1), (3.2, -.55)), -.5, st), lerp(.15, -.55, st), 0., (0, A((0, -.5), (3.0, -.5), (3.2, 0.))), max(.80 * st, 1. - abs(t - 3.32) / .07 if abs(t - 3.32) < .07 else 0), lerp(.40, .52, st), -.74, 0.); 
        for i, sx in enumerate((-1, 1)): h = T.location + Vector((sx * lerp(.80, .66, st), -.05, K * (CAP + .16 + .46 * LEN))); p.arm(i, h, .9); p.mits[i].location = h; p.mits[i].rotation_euler = (.2, sx * -.5, sx * .3)
    elif not four:
        idea = A((4.5, 0), (4.72, 1.)); lk = A((3.44, .3), (3.8, 1.), (4.75, 1.), (5.1, .75)); p.pose(.04 + jit(.006), .05 * go, -.10 * go, .42 * lk + jit(), .16 * lk - .05 * idea + jit(), -.03); p.face(lerp(-.45, .85, idea), lerp(-.25, .30, idea), .55 * idea, (.55 * lk, lerp(-.35, -.1, idea)), max([0.] + [1. - abs(t - q) / .10 for q in (3.7, 4.5, 5.6) if abs(t - q) < .10]) if idea < .2 or t > 5 else 0., lerp(.36, .50, idea))
        bpy.context.view_layer.update(); h = T.matrix_world @ Vector((.0, -.05, CAP + .16 + LEN * 1.02)); h = h + Vector((0, 0, .20)); p.arm(1, h, .5); p.mits[1].location = h; p.mits[1].rotation_euler = (math.pi, .2, .5); g = Vector((-1.25, -2.0, .55)); p.arm(0, g, .6); p.mits[0].location = g; p.mits[0].rotation_euler = (1.3, 0, .5)
    elif not five:
        # close: the tube stands on its cap, she cuts it across and lifts the lid off
        T.location = (0, -2.9, 0); T.rotation_euler = (0, 0, .10); op = A((7.5, 0), (7.95, 1.)); S["low"].set(open_=op); S["top"].set(open_=.25 * op); c = S["cap"]; c.parent = T; c.location = (0, 0, 0); r_, a_ = S["ra"]; dip = A((8.9, 0), (9.2, 1.)); x, y = shape(np.full_like(a_, CUT * .93), a_, open_=op); z = CAP + .16 + LEN * (CUT * .93) - .10 * (1 - r_ ** 3) + .085 * np.sin(3 * a_ + 8 * r_) * r_ * (1 - r_ ** 5) + .06 * np.sin(13 * r_ + a_) * (1 - r_ ** 4) - .40 * dip * np.exp(-((r_ * np.cos(a_) - .15) ** 2 + (r_ * np.sin(a_)) ** 2) / .16); setv(S["in"].data, np.stack([x * r_ * .955, y * r_ * .955, z], -1).reshape(-1, 3))
        fall = A((7.46, 0), (7.95, 1.)); e_ = Euler((.0, 1.50 * fall, .10 + .35 * fall)); c0 = Vector((0, 0, K * (CAP + .16 + LEN * .72))); U.rotation_euler = e_; U.location = Vector((0, -2.9, 0)) + c0.lerp(Vector((1.18, .35, .24)), fall) + Vector((0, 0, .45 * math.sin(math.pi * fall))) - e_.to_matrix() @ c0
        # scissors: open, two bites, away
        near = A((6.0, 1.7), (6.5, .30), (6.62, .30), (6.9, .30), (7.0, -.35), (7.4, -.55), (7.55, -.2), (8.3, 5.5)); th = A((6.0, .40), (6.55, .40), (6.86, .04), (7.02, .36), (7.10, .36), (7.40, .015), (7.6, .10), (8.3, .3)); zc = K * (CAP + .16 + LEN * CUT) + .01
        for k, e in zip((1, -1), S["sc"]): e.location = (near + 1.05, -2.95, zc + .5 * A((7.55, 0), (8.3, 1.))); e.rotation_euler = (.0, 0, k * -th)
        hl = Vector((-.64, -3.12, .86)); p.arm(0, hl, 1.); p.mits[0].location = hl; p.mits[0].rotation_euler = (.2, .5, -.4); hr = Vector((near + 1.05 + 1.62, -2.95, zc - .02 + .5 * A((7.55, 0), (8.3, 1.))))
        if t >= 8.4: k = A((8.4, 0), (9.0, 1.), (9.22, 1.), (9.75, 2.)); q0, q1, q2 = Vector((2.4, -2.6, 3.6)), Vector((.03, -2.88, zc + .70)), Vector((.40, -3.15, zc + 1.95)); hr = q0.lerp(q1, k) + Vector((0, 0, .75 * math.sin(math.pi * k ** .7))) if k <= 1 else q1.lerp(q2, k - 1)
        p.arm(1, hr, .9); m = p.mits[1]; m.location = hr; m.rotation_euler = (0, math.pi, .4) if t >= 8.4 else (.2, 1.2, 0); d = S["dol"]; hide(d, t < 9.28); d.location = hr + Vector((0, -.03, -.94)); d.rotation_euler = (math.pi * .97, .06, 0); g = seg(t, 9.20, 9.50); d.scale = (g, g, g * 1.05); p.pose(.10, 0, 0, .1, .3)
    else:
        hide(S["dol"], True); ru = t >= 11.4; w = (t - 11.4) * 2 * math.pi * 1.25; done = A((11.4, 0), (12.5, 1.)); happy = A((10.0, .3), (10.9, .8), (11.4, 1.), (13.2, 1.)); p.pose(.02 + jit(.006), .02 * math.sin(t * 2.2), 0, .05 * math.sin(t * 1.7) + jit(), -.03 + jit(), .05 * math.sin(t * 2.5) + jit(.008))
        p.face(lerp(.6, 1.25, happy), lerp(.1, .30, happy), .35, (A((10.0, -.3), (10.35, -.3), (10.7, .3), (11.1, 0.)), 0.), max(A((11.4, 0), (11.62, 1.), (12.62, 1.), (12.8, 0)), 0), lerp(.44, .62, happy), -.74)
        r = p.r
        for d, (x, z_, t0) in zip(S["dabs"], ((-.88, -.42, 10.36), (.88, -.42, 10.84), (0., -.02, 11.2))):
            g = seg(t, t0 - .02, t0 + .12); d.hide_render = g <= 0; y = -math.sqrt(max(.01, 1 - (x / r) ** 2 - (z_ / r / 1.04) ** 2)) * r * .93 - (.26 if x == 0 else .10); n_ = Vector((x, y * 1.1, z_ * .7)).normalized(); d.location = (x, y + (.04 if x else -.05), z_); d.rotation_euler = n_.to_track_quat("Z", "Y").to_euler(); s_ = max(.02, g) * 1.; f = done if x else 0.; d.scale = (s_ * (1 + .35 * f) * (1 - f ** 3), s_ * (1 + .25 * f) * (1 - f ** 3), s_ * (1 - .85 * f)); d.hide_render = d.hide_render or f > .93
        bpy.context.view_layer.update()
        for i, sx in enumerate((-1, 1)):
            ck = p.world((sx * .92, -r * .98, -.44), p.h); rest = Vector((-.35 + sx * 1.55, -2.7, 1.3)); t0 = (10.36, 10.84)[i]; k = A((t0 - .36, 0), (t0, 1.), (t0 + .10, 1.), (t0 + .4, .35)) if not ru else A((11.4, .35), (11.6, 1.), (12.55, 1.), (12.95, .25)); h = rest.lerp(ck + Vector((sx * .52, -.86, -.38)), k)
            if ru: h += Vector((math.cos(w) * .20 * sx, -.02, math.sin(w) * .20)) * k
            p.arm(i, h, .9); p.mits[i].location = h; p.mits[i].rotation_euler = (ck - h).to_track_quat("Z", "Y").to_euler() if k > .3 else (-.3, sx * -.4, 0)
        # the cut tube keeps what is left: the top half sits on it as a lid
        T.location = (1.0, -3.45, 0); T.rotation_euler = (0, 0, .25); S["low"].set(open_=.35); S["top"].set(open_=.72); U.location = (1.0, -3.45, -.30); U.rotation_euler = (0, 0, .25); S["cap"].parent = T; S["cap"].location = (0, 0, 0); S["in"].hide_render = True; hide(S["top"].u, False)
    # shut eyes are drawn: a bow upwards when she is pleased, a strained line when she squeezes
    for (e, sx, y), ld, a in zip(p.eyes, p.lids, p.arc):
        sh = e.scale.z < .62; hide(e, sh); hide(ld, True); hide(a.o, not sh); up = .13 if five else -.02; tl = 0. if five else .09 * sx; f = lambda x_, z_: (x_, -math.sqrt(max(.01, 1 - (x_ / p.r) ** 2 - (z_ / p.r / 1.04) ** 2)) * p.r * .93 - .035, z_); a.at(f(sx * .62 - .24, .27 - tl), f(sx * .62 - .09, .27 + up - tl * .4), f(sx * .62 + .09, .27 + up + tl * .4), f(sx * .62 + .24, .27 + tl))
    # --- sleeves end in a cuff just behind each hand
    bpy.context.view_layer.update()
    for i in (0, 1):
        q = p.arms[i].s.points; a, b = Vector(q[-7].co[:3]), Vector(q[-2].co[:3]); p.cuff[i].location = a.lerp(b, .55); p.cuff[i].rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()
    # --- camera
    if not two: d = seg(t, 0, 3.44); cam.at((.5, -20.4 + .5 * d, 5.4), (-.22, 0, 3.25), 27, focus=(-.35, -1.6, 3.6), fstop=.9)
    elif not four: cam.at((1.5, -21.2, 5.9), (.80, 0, 3.3), 27, focus=(.8, -1.4, 3.6), fstop=1.0)
    elif not five: d = A((6.0, 0), (7.4, .2), (8.2, 1.), (10., 1.)); cam.at((lerp(.5, .35, d), lerp(-13.2, -11.2, d), lerp(7.6, 9.4, d)), (lerp(.34, .20, d), -2.8, lerp(1.30, 1.55, d)), lerp(22, 20, d), focus=(0, -3.2, 1.6), fstop=.9)
    else: d = seg(t, 10., 13.2); cam.at((.35, -17.6 + .8 * d, 5.3), (-.10, 0, 3.75), 27, focus=(-.3, -.2, 4.4), fstop=.8)
