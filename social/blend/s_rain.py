"""Why a rain jacket keeps water out and lets vapour through: drops on the cloth, the cloth cut open, the white web inside; a drop is far too big for its holes, vapour is not. Cloth in mm, web in its own scale (moved to x = 400)."""
from kit import *
import numpy as np
DUR = 13.6; SPP = 36; SHUTTER = .5; S = {}; CUTS = (0., 3.3, 5.95, 10.4); BG = "#cfe0e6"; OX = 400.; PIT = .92; SL = math.radians(24)
def sm(x, a, b): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def shot(t): return max(i for i, c in enumerate(CUTS) if t >= c - 1e-6)
def hill(x, y): return .55 * np.sin(x * .16 + .6) + .40 * np.sin(y * .13 + x * .05) + .9 * np.exp(-((y - 16 + .25 * x) / 5.) ** 2)
def yarns(lo, hi, L0, L1, along, step, m, name, rad=(.47, .30), ph=0, seg=18):
    """one set of threads: along 0 = run in x, 1 = run in y; they go over and under the other set"""
    c = np.arange(math.ceil(lo / PIT), math.floor(hi / PIT) + 1); n = int((L1 - L0) / step) + 1; s = np.linspace(L0, L1, n); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); V = np.zeros((len(c), n, seg, 3)); 
    for i, k in enumerate(c):
        u = k * PIT; w = .27 * np.cos(np.pi * s / PIT + np.pi * (k + ph)); x, y = (s, np.full(n, u)) if along == 0 else (np.full(n, u), s); z = hill(x, y) + w; q = .03 * np.sin(k * 7.7 + s * .31); d = rad[0] * np.cos(a)[None] * (1 + .10 * np.cos(2 * np.pi * s / PIT))[:, None] + q[:, None]; h = rad[1] * np.sin(a)[None] * np.ones((n, 1))
        if along == 0: V[i, ..., 0], V[i, ..., 1] = x[:, None], y[:, None] + d
        else: V[i, ..., 0], V[i, ..., 1] = x[:, None] + d, y[:, None]
        V[i, ..., 2] = z[:, None] + h
    G = np.arange(len(c) * n * seg).reshape(len(c), n, seg); K = np.roll(G, -1, 2); F = np.stack([G[:, :-1], K[:, :-1], K[:, 1:], G[:, 1:]], -1).reshape(-1, 4); caps = [G[:, 0][:, ::-1], G[:, -1]]; me = fast(V, F, name, m).data
    b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table()
    for cp in caps:
        for r in cp: b.faces.new([b.verts[int(i)] for i in r])
    bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); return D.objects[name] if name in D.objects else None
def thread(name, col, rough=.50, **k):
    """spun from many fine filaments: lines along the thread"""
    m = mat(name, col, rough, 0, Sheen_Weight=.35, Sheen_Roughness=.4, Coat_Weight=.12, Coat_Roughness=.3, **k); n, l, b = nodes(m); c = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 5.; a.inputs["Detail"].default_value = 6; mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1., 1., 1.); l.new(c.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], a.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .45; B.inputs["Distance"].default_value = .05; l.new(a.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m, mp
def water(name, tint=(.80, .93, 1.), body=0.):
    m = mat(name, tint, .0, 0, Transmission_Weight=1., IOR=1.33); n, l, b = nodes(m); o = next(x for x in n if x.type == "OUTPUT_MATERIAL"); lp = N(n, "LightPath"); tr = N(n, "BsdfTransparent"); tr.inputs[0].default_value = (.82, .93, .98, 1); mx = N(n, "MixShader"); l.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); src = b.outputs[0]
    if body: d = N(n, "BsdfDiffuse"); d.inputs[0].default_value = (.10, .42, .72, 1); m2 = N(n, "MixShader"); m2.inputs[0].default_value = body; l.new(src, m2.inputs[1]); l.new(d.outputs[0], m2.inputs[2]); src = m2.outputs[0]
    l.new(src, mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0]); return m
def beadmesh(n=96, k=64):
    """a drop that sits on cloth it cannot wet: round, a little flat, small foot"""
    P = []
    for j in range(k + 1): a = math.pi * j / k; r, z = math.sin(a), -math.cos(a); P.append((r, z))
    P = [(r, z if z > -.72 else -.72 - .10 * (-.72 - z)) for r, z in P]; return lathe(P, n, "bead")
def scene():
    sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 24; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .85, rot=2.6, tint=(.94, .98, 1.), bg=hexc(BG)); wn = bpy.context.scene.world.node_tree; lp = next(x for x in wn.nodes if x.type == 'LIGHT_PATH'); mx_ = next(x for x in wn.nodes if x.type == 'MIX_SHADER'); mm = N(wn.nodes, 'Math', operation='MAXIMUM'); wn.links.new(lp.outputs['Is Camera Ray'], mm.inputs[0]); wn.links.new(lp.outputs['Is Transmission Ray'], mm.inputs[1]); wn.links.new(mm.outputs[0], mx_.inputs[0]); rng = np.random.default_rng(11); R = random.Random(5); S["A"], S["C"] = [], []
    (m1, p1), (m2, p2) = thread("warp", "#c2185b"), thread("weft", "#a81350"); p1.inputs["Scale"].default_value = (7., .7, 7.); p2.inputs["Scale"].default_value = (.7, 7., 7.)
    k0 = set(D.objects); yarns(-17, 17, 0., 46, 1, .115, m1, "warps", ph=0); yarns(0.2, 46, -17, 17, 0, .115, m2, "wefts", ph=1); 
    # under it the white web as a thin sheet, and a soft knitted lining; the front edge is cut
    wm = mat("web", (.93, .94, .95), .55, 0, Subsurface_Weight=.3); n, l, b = nodes(wm); c = N(n, "TexCoord"); v = N(n, "TexNoise"); v.inputs["Scale"].default_value = 9.; v.inputs["Detail"].default_value = 10; v.inputs["Roughness"].default_value = .75; l.new(c.outputs["Object"], v.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .9; B.inputs["Distance"].default_value = .10; l.new(v.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); cr = N(n, "ValToRGB"); cr.color_ramp.elements[0].position = .36; cr.color_ramp.elements[0].color = (.42, .47, .52, 1); cr.color_ramp.elements[1].position = .50; cr.color_ramp.elements[1].color = (.93, .94, .95, 1); l.new(v.outputs[0], cr.inputs[0]); l.new(cr.outputs[0], b.inputs["Base Color"])
    def sheet(z0, z1, m, name):
        nx, ny = 240, 260; X, Y = np.meshgrid(np.linspace(-17, 17, nx), np.linspace(.02, 46, ny)); V = [np.stack([X, Y, hill(X, Y) + z], -1).reshape(-1, 3) for z in (z0, z1)]; G = np.arange(nx * ny).reshape(ny, nx); M = nx * ny; q = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], -1).reshape(-1, 4); F = [q(G)[:, ::-1], q(G) + M, np.stack([G[0, :-1], G[0, 1:], G[0, 1:] + M, G[0, :-1] + M], -1)]; return fast(np.concatenate(V), np.concatenate(F), name, m)
    sheet(-1.45, -.66, wm, "membrane"); (m3, p3) = thread("lining", "#f0a7b8", .7); p3.inputs["Scale"].default_value = (4, 4, 4)
    V, F, k = [], [], 0; a = np.linspace(0, 2 * np.pi, 9, endpoint=False)
    for j in range(24):
        for lay in (0, 1):
            s = np.linspace(-17, 17, 700); y = .35 + j * 1.55 + lay * .1; w = 2 * np.pi * s / 1.9 + lay * np.pi; P = np.stack([s + .42 * np.sin(2 * w), y + .55 * np.cos(w), hill(s, y) - 2.35 + .34 * np.sin(w * 1. + 1.2) * (1 if lay else -1)], -1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.cross(T, (0, 0, 1.)); U /= np.linalg.norm(U, axis=1, keepdims=True); W_ = np.cross(U, T); V.append((P[:, None] + .30 * (U[:, None] * np.cos(a)[None, :, None] + W_[:, None] * np.sin(a)[None, :, None])).reshape(-1, 3)); G = np.arange(700 * 9).reshape(700, 9) + k; K = np.roll(G, -1, 1); F.append(np.stack([G[:-1], K[:-1], K[1:], G[1:]], -1).reshape(-1, 4)); k += 700 * 9
    fast(np.concatenate(V), np.concatenate(F), "lining", m3)
    # drops: some lie there, some fall, bounce and run down towards us
    wt = water("water"); bm_ = beadmesh(); bm_.materials.append(wt); S["still"] = []; S["fall"] = []; used = []
    for r, x, y in ((2.35, -2.2, 6.2), (1.15, 4.6, 3.6), (.62, -5.3, .9), (.8, -6.6, 2.6), (1.6, 6.9, 11.5), (.55, -1.6, 10.6), (1.0, -6.4, 12.6), (.42, -5.7, 6.6), (1.9, .6, 19.5), (1.2, -8.5, 20.), (.7, 9.6, 6.0), (.35, -4.6, 9.9), (.5, -1.2, 13.2), (.9, 7.6, 21.), (.3, 5.6, 6.6), (.38, 7.4, 1.6)): o = obj("drop", bm_, None, 180); S["still"].append((o, r, x, y)); used.append((x, y, r))
    for i, (t0, x, y, r) in enumerate(((.18, 1.75, 8.8, 1.05), (.66, -5.7, 8.6, .95), (1.10, 4.3, 8.0, .90), (1.52, 1.65, 10.4, 1.15), (2.00, -7.2, 5.3, .80), (2.44, .9, 14.8, 1.0), (10.80, 1.8, 8.4, 1.05), (11.55, 4.6, 9.4, 1.0), (12.35, -2.2, 9.6, 1.15), (12.85, 1.5, 7.6, .9))): o = obj("fall", bm_, None, 180); S["fall"].append((o, t0, x, y, r, i))
    S["A"] = [o for o in D.objects if o not in k0]
    # the web from close: knots and thin fibres in between, only holes for the rest
    k0 = set(D.objects); wb = mat("fibre", (.93, .935, .94), .42, 0, Subsurface_Weight=.25, Subsurface_Radius=(1, 1, 1.1), Subsurface_Scale=.12, Coat_Weight=.15); LX, LY, LZ = 13., 9., 3.1; P = []
    while len(P) < 330:
        q = np.array((rng.uniform(-LX, LX), rng.uniform(-3.5, LY), rng.uniform(-LZ, LZ)))
        if all(np.linalg.norm((q - p) * (1, 1, 1.25)) > 1.25 for p in P): P.append(q)
    P = np.array(P); V, F, k = [], [], 0; a = np.linspace(0, 2 * np.pi, 7, endpoint=False); seen = set()
    for i, p in enumerate(P):
        d = np.linalg.norm((P - p) * (1, 1, 1.1), axis=1); near = np.argsort(d)[1:11]
        for j in near:
            if (min(i, j), max(i, j)) in seen or d[j] > 4.2: continue
            seen.add((min(i, j), max(i, j)))
            for _ in range(1 + int(rng.random() < .45)):
                q0, q1 = p + rng.normal(0, .16, 3), P[j] + rng.normal(0, .16, 3); s = np.linspace(0, 1, 14)[:, None]; sag = rng.normal(0, .16, 3); C = q0 * (1 - s) + q1 * s + sag * np.sin(np.pi * s); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.cross(T, (.3, .2, 1.)); U /= np.linalg.norm(U, axis=1, keepdims=True) + 1e-9; W_ = np.cross(U, T); r = (rng.uniform(.040, .085) * (1 + 1.9 * np.abs(2 * s - 1) ** 5)); V.append((C[:, None] + r[:, None] * (U[:, None] * np.cos(a)[None, :, None] + W_[:, None] * np.sin(a)[None, :, None])).reshape(-1, 3)); G = np.arange(14 * 7).reshape(14, 7) + k; K = np.roll(G, -1, 1); F.append(np.stack([G[:-1], K[:-1], K[1:], G[1:]], -1).reshape(-1, 4)); k += 98
    fast(np.concatenate(V) + (OX, 0, 0), np.concatenate(F), "fibres", wb); bl = bm_mesh("knot", lambda b: bmesh.ops.create_uvsphere(b, u_segments=28, v_segments=16, radius=1.)); warp(bl, lambda c: c * (1 + .12 * np.sin(c[:, :1] * 5 + 1) * np.sin(c[:, 1:2] * 4))); bl.materials.append(wb); S["P"] = P
    for p in P: o = obj("knot", bl, None, 180); o.location = (p[0] + OX, p[1], p[2]); o.scale = (rng.uniform(.20, .42), rng.uniform(.20, .42), rng.uniform(.26, .60)); o.rotation_euler = tuple(rng.uniform(0, 3, 3))
    big = water("big", (.72, .92, 1.), .05); o = S["big"] = obj("bigdrop", bm_mesh("bigdrop", lambda b: bmesh.ops.create_uvsphere(b, u_segments=256, v_segments=160, radius=1.)), big, 180); vp = mat("vap", (.03, .36, .85), .08, 0, Transmission_Weight=.35, IOR=1.33, Coat_Weight=1.); vp.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.05, .42, .95, 1); vp.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .22; sp = bm_mesh("vap", lambda b: bmesh.ops.create_uvsphere(b, u_segments=20, v_segments=12, radius=1.)); sp.materials.append(vp); S["vap"] = []
    for i in range(330): o = obj("v", sp, None, 180); S["vap"].append((o, rng.uniform(-12.5, 12.5), rng.uniform(-3.4, 7.5), rng.uniform(0, 1), rng.uniform(.8, 1.25), rng.uniform(0, 6.28, 3), rng.uniform(.15, .20)))
    S["C"] = [o for o in D.objects if o not in k0]
    # the name in the sky: it only shows as a reflection on the drops
    R_ = lambda u, v: (-40 + 92 * u, 34 + 18 * v, 62 - 14.6 * v); q = decal("logo", R_, (1., 1., 1.), .5, emit=26.); q.visible_camera = q.visible_diffuse = q.visible_transmission = False; S["A"].append(q)
    S["LA"] = [area((-20, 30, 34), (0, 8, 0), 22, 26000, (1., .98, .95)), area((26, -8, 18), (0, 8, 0), 14, 8000, (.88, .95, 1.)), area((0, -24, 5), (0, 0, -1), 10, 4200, (1., .97, .94))]; S["LC"] = [area((OX - 16, -12, 22), (OX, 0, 0), 14, 9000, (.95, .98, 1.)), area((OX + 18, 6, 16), (OX, 0, 0), 12, 5200, (.90, .96, 1.)), area((OX, -4, -20), (OX, 0, 0), 16, 7600, (1., .72, .55))]; S["cam"] = Cam(30)
def place(o, r, x, y, sq=1., up=0., yaw=0.):
    """drop of radius r resting on the cloth; sq < 1 pressed flat"""
    z = float(hill(x, y)) + .36; h = r * .90 * sq; w = r * (1.04 / math.sqrt(max(sq, .1)) if sq < 1 else 1.02 / math.sqrt(sq)); o.scale = (w, w, h); o.location = (x, y, z + h * .735 + up)
def vapour(t):
    P = S["P"]
    for o, x, y, ph, sp, w, r in S["vap"]:
        u = (ph + t * .13 * sp) % 1.; z = lerp(-11., 12., u); x_ = x + .55 * math.sin(z * .55 + w[0]) + .25 * math.sin(z * 1.3 + w[1]); y_ = y + .5 * math.sin(z * .6 + w[2]); q = np.array((x_, y_, z)); d = q - P; L = np.linalg.norm(d, axis=1); k = np.exp(-(L / .62) ** 2)[:, None]; q = q + (d / (L[:, None] + 1e-6) * k * .62).sum(0); c, R_ = S["bigc"], S["bigr"]; e = q - np.array((c[0] - OX, c[1], c[2])); D_ = np.linalg.norm(e / R_); 
        if z > 0 and D_ < 1.035: q = np.array((c[0] - OX, c[1], c[2])) + e / D_ * 1.035
        o.location = (q[0] + OX, q[1], q[2]); f = float(sm(u, 0, .05) * (1 - sm(u, .93, 1.))); o.scale = (r * max(f, .01),) * 3
def frame(t):
    k = shot(t); inC = k == 2; [setattr(o, "hide_render", inC) for o in (*S["A"], *S["LA"])]; [setattr(o, "hide_render", not inC) for o in (*S["C"], *S["LC"])]; c = S["cam"]
    if not inC:
        for o, r, x, y in S["still"]:
            run = 0.
            if k == 3 and r > .45: t1 = 10.55 + y * .10; u = max(0, t - t1); run = 3.2 * u * u + .4 * u
            w = 1 + .012 * math.sin(t * 9 + x * 3) ; y_ = y - run; place(o, r, x + .10 * math.sin(run), y_, w); o.hide_render = y_ < .4 or (k == 1 and False)
        for o, t0, x, y, r, i in S["fall"]:
            u = t - t0; on = (i < 6 and k == 0) or (i >= 6 and k == 3); o.hide_render = not on or u < -.16
            if o.hide_render: continue
            if u < 0: o.scale = (r * .93, r * .93, r * 1.08); o.location = (x, y + u * 6, float(hill(x, y)) + .36 + r - u * 95.)
            else:
                # flattens, jumps back into shape, hops once, then runs down the slope
                sq = 1 - .62 * math.exp(-((u - .045) / .045) ** 2) + .30 * math.exp(-((u - .19) / .07) ** 2) + .10 * math.exp(-u * 5) * math.sin(u * 34); hop = 1.1 * math.sin(math.pi * cl((u - .14) / .30)) if .14 < u < .44 else 0; v = max(0, u - .30); run = (2.6 * v * v + .8 * v) * (i in (0, 3, 6, 7, 8, 9)); y_ = y - run; place(o, r, x + .15 * math.sin(run * .7), y_, max(.3, sq), hop); o.hide_render = y_ < .4
        K = {0: ((0., (-6., -13.0, 14.5), (-.6, 7.6, 1.2), 32., 1.1), (3.3, (-3.4, -13.0, 10.5), (-.8, 6.0, 1.0), 31., 1.1)), 1: ((3.3, (-3.4, -15.0, 5.6), (-1.5, 3.2, 1.0), 30., 1.6), (4.9, (-1.4, -14.0, 1.2), (-1.4, .6, -.4), 24., 1.2), (5.95, (-.9, -9.5, -.6), (-1.0, 0., -1.02), 13., 1.0)), 3: ((10.4, (4.6, -13., 9.5), (.4, 6.0, 1.0), 31., 1.1), (13.6, (2.0, -14., 13.0), (0., 8.0, 1.0), 32., 1.1))}[k]
    else:
        b = .16 * math.sin((t - 5.95) * 2.3) + .30 * keys(t, (6.4, 0.), (7.2, 1.), (7.8, .35), (8.6, 1.), (9.4, .5)); S["bigr"] = np.array((17., 17., 16.)); S["bigc"] = (OX - 9.0, 3.5, 16. + 3.0 - b); S["big"].scale = tuple(S["bigr"]); S["big"].location = S["bigc"]; vapour(t)
        K = ((5.95, (OX - 1., -30., 1.5), (OX - .6, 0, 1.2), 30., .9), (7.6, (OX + .5, -27., 4.0), (OX + .2, 0, 1.9), 30., .9), (10.4, (OX + 3.2, -27., 6.0), (OX + 1.9, 0, 2.9), 31., .9))
    g = lambda i: smooth(t, [q[0] for q in K], [q[i] for q in K]); T_ = g(2); fo = (T_[0], -2.2, T_[2]) if inC else (T_[0], T_[1] if k != 1 else keys(t, (3.3, 2.4), (4.7, .1)), T_[2]); c.at(tuple(g(1)), tuple(T_), float(g(3)[0]), focus=fo, fstop=float(g(4)[0]))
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
