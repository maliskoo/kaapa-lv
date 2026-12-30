"""A ladder runs down a jumper, a crochet hook climbs back up and closes it. Every stitch is real yarn: three twisted strands plus fuzz. Unit: one stitch is 1 wide."""
from kit import *
import numpy as np
DUR = 14.6; SPP = 34; S = {}
C = .78; H = .76; A = .215; ZD = .19; R = .19               # row step, loop height, loop waist, depth, yarn radius
NI = (-13, 14); NJ = (-17, 22); NT = 20                       # stitches across, rows, points per stitch
TOP, LOW = 21, -5                                            # the ladder runs from TOP to LOW
rng = np.random.default_rng(4)
def smooth(x): x = np.clip(x, 0, 1); return x * x * x * (x * (6 * x - 15) + 10)
def drop(t):
    """how far each row is laddered at second t: 0 knitted, 1 a loose rung"""
    j = np.arange(*NJ); T0 = .55; n = TOP - j; start = T0 + np.where(n < 9, n * .10, .9 + (n - 9) * .12); start = np.where(j <= LOW + 2, start + (LOW + 3 - j) * .16, start)
    x = np.clip((t - start) / .16, 0, 1); u = np.where(x < 1, x * x * (3 - 2 * x), 1.) + np.where(t > start + .16, -.10 * np.exp(-(t - start - .16) * 9) * np.sin((t - start - .16) * 34), 0)
    u = np.where(j < LOW, 0., u); hk = hook_rows(t); return np.where(j < LOW, 0., np.clip(u, 0, 1) * (1 - hk))
PACE = [(5.2, LOW), (6.35, LOW + 1), (7.3, LOW + 2), (8.05, LOW + 3), (8.65, LOW + 4)]
def row_at(t):
    """rows closed so far, as a running number"""
    if t < PACE[0][0]: return 0.
    for (a, r), (b, q) in zip(PACE, PACE[1:]):
        if t < b: return r - LOW + (t - a) / (b - a)
    return 4 + (t - PACE[-1][0]) / .36
ROWS_UP = 14
def hook_rows(t): j = np.arange(*NJ); p = row_at(t) - (j - LOW); return smooth((p - .38) / .5)
def centre(t, J=None):
    """yarn centre lines: rows x points x 3"""
    ni = NI[1] - NI[0]; j = np.arange(*NJ); s = np.linspace(NI[0], NI[1], ni * NT + 1); u = drop(t)
    f = s - np.floor(s); f[-1] = 1.; i = np.floor(s); a = f * 2 * np.pi
    X = s + A * np.sin(2 * a); Y = -H * np.cos(a); Zz = -ZD * np.cos(2 * a)
    X = np.repeat(X[None], len(j), 0) + S["jx"]; Y = np.repeat(Y[None], len(j), 0) + S["jy"]; Zz = np.repeat(Zz[None], len(j), 0)
    # the open column: loop -> slack rung
    in0 = (i == 0) & (s < 1.); fc = f[in0]; ph = S["ph"]; pull = np.sin(np.pi * np.clip(1 - u, 0, 1)) * (hook_rows(t) > 0)
    k = u[:, None]; w = np.sin(np.pi * fc) ** 1.0
    rx = fc + .05 * np.sin(4 * np.pi * fc); ry = -H + .16 * w * np.sin(fc * 9 + ph[:, None]) + .14 * w * S["am"][:, None] - .42 * pull[:, None] * w ** 2; rz = -ZD + .22 * w * np.cos(fc * 11 + 2 * ph[:, None]) + .12 * w
    X[:, in0] = X[:, in0] * (1 - k) + rx * k; Y[:, in0] = Y[:, in0] * (1 - k) + ry * k - .30 * (pull[:, None] * (1 - k)) * w ** 2; Zz[:, in0] = Zz[:, in0] * (1 - k) + rz * k + .30 * pull[:, None] * w ** 2
    # neighbours are pulled apart where the ladder is open
    g = np.exp(-.5 * (np.arange(-4, 5) / 1.5) ** 2); g /= g.sum(); op = np.convolve(np.pad(u, 4, "edge"), g, "valid")[:, None] * .56
    xc = X - .5; X = X + np.sign(xc) * np.minimum(1, np.abs(xc) / .5) * op * np.exp(-np.maximum(0, np.abs(xc) - .5) / 4.5); Y = Y + j[:, None] * C
    big = .16 * np.sin(X * .33 + Y * .21 + .6) + .13 * np.sin(Y * .42 - X * .17); Zz = Zz + big - .10 * op * np.exp(-np.abs(xc) / 2)
    return np.stack([X, Y, Zz], 2)
def strands(P):
    """three plies around every centre line, plus the frame for the fuzz"""
    T = np.gradient(P, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; U = np.cross(T, (0, 0, 1.)); U /= np.linalg.norm(U, axis=2, keepdims=True) + 1e-9; V = np.cross(T, U); return T, U, V
def tubes(P, U, V):
    nr, n, _ = P.shape; tw = np.arange(n) / NT * 9.2; out_ = np.empty((3, nr, n, NS, 3), "f4"); al = np.arange(NS) / NS * 2 * np.pi
    for k in range(3):
        a = (tw + k * 2 * np.pi / 3)[None, :, None]; O = U * np.cos(a) + V * np.sin(a); Q = P + O * R * .50; W2 = -U * np.sin(a) + V * np.cos(a); r = R * .60 * S["thick"][:, :, None]
        for q in range(NS): out_[k, :, :, q] = Q + (O * math.cos(al[q]) + W2 * math.sin(al[q])) * r
    return out_.reshape(-1, 3)
NS = 8
def yarnmat(col, dark, name="yarn"):
    m = mat(name, col, .92, 0, Sheen_Weight=.22, Sheen_Roughness=.6, Specular_IOR_Level=.25); n, l, b = nodes(m); b.inputs["Sheen Tint"].default_value = (*hexc(col), 1); at = N(n, "Attribute"); at.attribute_name = "tone"; mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*hexc(dark), 1); mx.inputs[7].default_value = (*hexc(col), 1); l.new(at.outputs[2], mx.inputs[0])
    uv = N(n, "UVMap"); uv.uv_map = "UVMap"; mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (5.5, 21., 1.); mp.inputs["Rotation"].default_value = (0, 0, .10); l.new(uv.outputs[0], mp.inputs[0]); f1 = N(n, "TexNoise"); f1.inputs["Scale"].default_value = 1.; f1.inputs["Detail"].default_value = 5; f1.inputs["Roughness"].default_value = .7; f1.inputs["Distortion"].default_value = .6; l.new(mp.outputs[0], f1.inputs["Vector"])
    mr = N(n, "MapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .72; mr.inputs[3].default_value = .52; mr.inputs[4].default_value = 1.12; l.new(f1.outputs[0], mr.inputs[0]); sc = N(n, "Mix"); sc.data_type = "RGBA"; sc.blend_type = "MULTIPLY"; sc.inputs[0].default_value = 1; l.new(mx.outputs[2], sc.inputs[6]); l.new(mr.outputs[0], sc.inputs[7]); l.new(sc.outputs[2], b.inputs["Base Color"])
    B = N(n, "Bump"); B.inputs["Strength"].default_value = .9; B.inputs["Distance"].default_value = .035; l.new(f1.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
def hookmesh(m):
    """crochet hook, tip at the origin, pointing up"""
    prof = [(0, .0), (.10, -.03), (.17, -.10), (.215, -.22), (.23, -.40), (.225, -.62), (.20, -.85), (.185, -1.1), (.185, -1.5), (.20, -2.1), (.245, -3.0), (.25, -3.4), (.25, -40)]
    o = obj("hook", lathe(prof, 56), m); n = obj("notch", prism([(.03, -.30), (.6, -.12), (.6, -1.35), (.16, -1.02), (.06, -.78), (.0, -.48)], -1, 1, "n", .04, 3)); n.data.transform(Matrix.Rotation(math.pi / 2, 4, "X")); n.data.transform(Matrix.Rotation(-math.pi / 2, 4, "Z")); bpy.context.view_layer.update()
    mods(o, ("BOOLEAN", {"object": n, "operation": "DIFFERENCE", "solver": "EXACT"}), ("BEVEL", {"width": .025, "segments": 3, "limit_method": "ANGLE", "angle_limit": .6})); D.objects.remove(n); o.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X")); shade(o, 50); return o
def scene():
    world("courtyard", .85, rot=1.1, tint=(1., .97, .93), bg=(.02, .02, .02)); nr = NJ[1] - NJ[0]; n = (NI[1] - NI[0]) * NT + 1
    j = np.arange(*NJ); S["ph"] = rng.uniform(0, 6.28, nr); S["am"] = rng.uniform(-1, 1, nr); k = np.ones(9) / 9
    def wob(a, w): x = rng.normal(0, 1, (nr, n + 60)); g = np.exp(-.5 * (np.arange(-30, 31) / w) ** 2); g /= np.sqrt((g ** 2).sum()); return a * np.stack([np.convolve(r, g, "valid") for r in x])[:, :n]
    S["jx"] = wob(.018, 9); S["jy"] = wob(.022, 9); S["thick"] = 1 + wob(.07, 5)
    yarn = yarnmat("#f1e6cf", "#dcc9a3"); V_ = 3 * nr * n * NS; idx = np.arange(V_).reshape(3, nr, n, NS); a = idx[:, :, :-1, :]; b_ = idx[:, :, 1:, :]; a2 = np.roll(a, -1, 3); b2 = np.roll(b_, -1, 3); F = np.stack([a, a2, b2, b_], -1).reshape(-1, 4)
    me = D.meshes.new("yarn"); me.vertices.add(V_); me.loops.add(F.size); me.polygons.add(len(F)); me.loops.foreach_set("vertex_index", F.astype("i4").ravel()); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, "i4")); me.polygons.foreach_set("use_smooth", np.ones(len(F), "?")); me.update(calc_edges=True)
    q = np.tile(np.arange(NS) / NS, 3 * nr * n); sl = np.repeat(np.tile(np.arange(n) / NT, 3 * nr), NS); uvv = np.stack([sl, q], 1); uv = me.uv_layers.new(name="UVMap"); f0 = F.ravel(); w = uvv[f0]; seam = (np.arange(NS)[None] == NS - 1).repeat(len(F) // NS, 0).ravel(); w = w.reshape(-1, 4, 2); w[seam, 1, 1] = 1.; w[seam, 2, 1] = 1.; uv.data.foreach_set("uv", w.astype("f4").ravel())
    tone = np.clip(.62 + wob(.22, 14), 0, 1); at = me.attributes.new("tone", "FLOAT", "POINT"); at.data.foreach_set("value", np.broadcast_to(tone[None, :, :, None], (3, nr, n, NS)).astype("f4").ravel()); me.materials.append(yarn); S["yarn"] = me; obj("yarn", me)
    # fuzz: short fibres that stand off the yarn
    nh = 330000; S["hr"] = np.clip(np.round(rng.normal(1.5 - NJ[0], 8.5, nh)), 0, nr - 1).astype(int); S["hs"] = np.clip((.5 - NI[0] + rng.normal(0, 4.6, nh)) * NT, 0, n - 1.01); S["ha"] = rng.uniform(0, 6.283, nh); S["hl"] = .03 + .085 * rng.random(nh) + .30 * rng.random(nh) ** 18; S["ht"] = rng.uniform(-2.2, 2.2, nh); S["hc"] = rng.normal(0, 1.1, (nh, 2))
    hc = D.hair_curves.new("fuzz"); hc.add_curves([5] * nh); ra = hc.attributes.get("radius") or hc.attributes.new("radius", "FLOAT", "POINT"); ra.data.foreach_set("value", np.tile(np.array([.0032, .003, .0026, .0018, .0008], "f4"), nh)); fz = mat("fuzz", "#efe5d0", .8, 0); hc.materials.append(fz); S["fuzz"] = hc; link(D.objects.new("fuzz", hc))
    alu = grime(mat("alu", "#c9ccd2", .24, 1.), 16, .06); S["hook"] = hookmesh(alu)
    back = obj("back", box(60, 60, .2), mat("back", "#143026", .95, 0, Sheen_Weight=.15)); back.location.z = -1.5
    # woven label
    lm = mat("label", "#f4efe6", .55, 0, Sheen_Weight=.5); nn, l, b = nodes(lm); u_ = N(nn, "UVMap"); u_.uv_map = "UVMap"; tx = N(nn, "TexImage"); tx.image = image("logo.png"); tx.extension = "CLIP"; mp = N(nn, "Mapping"); mp.inputs["Location"].default_value = (-.21, -.42, 0); mp.inputs["Scale"].default_value = (1.42, 1.84, 1); l.new(u_.outputs[0], mp.inputs[0]); l.new(mp.outputs[0], tx.inputs[0]); mx = N(nn, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*hexc("#f4efe6"), 1); mx.inputs[7].default_value = (*hexc("#9e1b32"), 1); l.new(tx.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"])
    wv = N(nn, "TexWave", bands_direction="Y"); wv.inputs["Scale"].default_value = 15; l.new(u_.outputs[0], wv.inputs[0]); w2 = N(nn, "TexWave", bands_direction="X"); w2.inputs["Scale"].default_value = 34; l.new(u_.outputs[0], w2.inputs[0]); ad = N(nn, "Math", operation="ADD"); l.new(wv.outputs[1], ad.inputs[0]); l.new(w2.outputs[1], ad.inputs[1]); B = N(nn, "Bump"); B.inputs["Strength"].default_value = .8; B.inputs["Distance"].default_value = .03; l.new(ad.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    lg = grid(60, 30, "label"); lo = obj("label", lg, lm); so = lo.modifiers.new("s", "SOLIDIFY"); so.thickness = .05; S["label"] = lg
    X, Y = np.meshgrid(np.linspace(-2.2, 2.2, 60), np.linspace(-.94, .94, 30)); X, Y = X.ravel(), Y.ravel(); LX, LY = 3.2, -7.75; big = .16 * np.sin((X + LX) * .33 + (Y + LY) * .21 + .6) + .13 * np.sin((Y + LY) * .42 - (X + LX) * .17); e = np.minimum(2.2 - np.abs(X), .94 - np.abs(Y)); setv(lg, np.stack([X + LX, Y + LY, big + .47 + .13 * np.sin(X * 1.7 + .4) * np.clip(e, 0, 1) + .05 * np.sin(Y * 3 + X) - .17 * np.exp(-e / .16)], 1))
    th = mat("thread", "#f4efe6", .6)
    for sx in (-1, 1):
        for a_ in range(6): y = LY - .72 + a_ * .28; x = LX + sx * 1.98; tube([(x - .10, y, .30), (x - .07, y + .01, .56), (x + .07, y + .03, .56), (x + .10, y + .04, .30)], .032, "st", m=th, res=3)
    S["cam"] = Cam(30); area((-20, 15, 10), (0, 0, 0), 4.5, 15000, (1, .95, .87)); area((18, 4, 9), (0, 0, 0), 9, 900, (.86, .92, 1))
def hookpose(t):
    r = row_at(t); n = math.floor(r); p = r - n
    if t < PACE[0][0]:                                       # comes in from below and finds the lowest live loop
        q = io(seg(t, 4.0, 5.2)); y = lerp(-14.5, (LOW - 1) * C + .35, q); z = lerp(1.9, .55, q); return (.5, y, z), 0.
    if n >= ROWS_UP: q = seg(r, ROWS_UP, ROWS_UP + 2.6); y = (LOW + ROWS_UP - 1) * C + .35; return (.5 + 2.5 * q * q, y - 24 * q * q, .55 + 5 * io(cl(q * 1.4))), 0.
    y0 = (LOW + n - 1) * C + .35; up = 1.12                       # up behind the rung, catch, pull it down through the loop, up again
    y = y0 + up * io(seg(p, 0, .34)) - (up - C - .0 + .34) * io(seg(p, .40, .66)) + .34 * io(seg(p, .70, 1.)); z = .55 - .55 * math.sin(math.pi * seg(p, .02, .5)) + .12 * math.sin(math.pi * seg(p, .5, 1.)); return (.5, y, z), .5 * math.sin(math.pi * seg(p, .25, .6))
def frame(t):
    P = centre(t); _, U, V = strands(P); S["yarn"].vertices.foreach_set("co", tubes(P, U, V).ravel()); S["yarn"].update()
    i0 = S["hs"].astype(int); f = (S["hs"] - i0)[:, None]; rr = S["hr"]; c = P[rr, i0] * (1 - f) + P[rr, i0 + 1] * f; u, v = U[rr, i0], V[rr, i0]; tt = np.cross(u, v); ca, sa = np.cos(S["ha"])[:, None], np.sin(S["ha"])[:, None]; o_ = u * ca + v * sa; w_ = -u * sa + v * ca; pts = np.empty((len(rr), 5, 3), "f4")
    for k in range(5): q = k / 4; L = S["hl"][:, None] * q; pts[:, k] = c + o_ * (R * .84 + L * (.62 - .22 * q)) + tt * S["ht"][:, None] * L * .8 + w_ * (S["hc"][:, :1] * L * q * 1.3) + tt * (S["hc"][:, 1:] * L * np.sin(q * 3.6))
    S["fuzz"].position_data.foreach_set("vector", pts.ravel()); S["fuzz"].update_tag()
    (hx, hy, hz), rot = hookpose(t); h = S["hook"]; h.location = (hx, hy, hz); h.rotation_euler = (Euler((math.radians(-13), 0, .06)).to_matrix() @ Euler((0, .75 + rot, 0)).to_matrix()).to_euler(); h.hide_render = t < 3.9 or hy < -14
    cam = S["cam"]
    if t < 3.9: y = keys(t, (0, 9.), (.5, 8.6), (2.9, -.5), (3.9, -1.6)); c_ = keys(t, (0, 15.5), (3.9, 13.5)); cam.at((-2.6, y - 6.5, c_), (.5, y, 0), 34, focus=(.5, y, .2), fstop=.30)
    elif t < 10.: q = seg(t, 3.9, 10.); y = keys(t, (3.9, -3.9), (5.4, -3.7), (8.6, -.6), (10., 1.8)); cam.at((3.2, y - 6.6, 9.6), (.5, y, .1), 33, focus=(.5, y - .2, .3), fstop=.30)
    else: y = keys(t, (10., 2.5), (12.4, -1.2), (14.6, -1.6)); d = keys(t, (10., 12.), (12.6, 24.), (14.6, 25.)); cam.at((lerp(1., 1.6, seg(t, 10, 14.6)), y - d * .32, d), (lerp(.5, 1.2, seg(t, 10, 12.6)), y, 0), 36, focus=(1, y, .2), fstop=.5)
