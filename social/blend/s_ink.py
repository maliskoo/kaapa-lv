"""How an inkjet printer makes a picture: drops land on paper, the head cut open (a tiny heater boils a bubble, the bubble throws a drop out), then back until the dots turn into a dog.
Paper: 1 unit = 1 dot, x right, y up, row 0 on top. Head: its own scale, moved to x = 5000."""
from kit import *
import numpy as np
from PIL import Image
DUR = 13.6; SPP = 36; SHUTTER = .3; S = {}; CUTS = (0., 2.64, 7.36); NX, NY = 384, 683; EX, ER = 176., 250.; HX = 5000.; CMYK = ("c", "m", "y", "k")
INK = dict(c=(.0, .40, .82), m=(.80, .010, .26), y=(1., .72, .0), k=(.012, .012, .016)); OFF = dict(c=(0., 0.), m=(.5, .5), y=(.5, 0.), k=(0., .5))
# every pass of the head: from second, to second, first row, last row, direction, x from, x to
PS = [(.10 + (0, .64, 1.28, 1.95)[i], .10 + (.60, 1.24, 1.88, 2.54)[i], 234 + 5 * i, 239 + 5 * i, 1 - 2 * (i % 2), EX - (1 - 2 * (i % 2)) * 32, EX + (1 - 2 * (i % 2)) * 32) for i in range(4)] + [(7.40, 7.72, 254, 262, 1, EX - 32, EX + 32), (7.75, 8.07, 262, 270, -1, EX + 32, EX - 32)]; NM = len(PS); _t, _r, _d = 8.10, 270, 1
while _r < NY: _n = min(NY, _r + round(lerp(16, 46, cl((_r - 270) / 130)))); _w = 200 + 60 * cl((_r - 270) / 60); PS.append((_t, _t + .315, _r, _n, _d, EX - _d * _w * 1.0, EX + _d * _w * 1.0)); _t += .35; _r = _n; _d = -_d
TEND = PS[-1][1]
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
def dots():
    """picture -> four grids of dot sizes (0, .55, .8, 1 of the largest), error spread to the neighbours"""
    p = "/tmp/print-dots.png"; q = "/tmp/print-k.png"; im = Image.open(os.path.join(HERE, "..", "data", "print-photo.jpg")).convert("RGB").resize((NX, NY), Image.LANCZOS); a = np.asarray(im, float) / 255; lu = a.mean(2, keepdims=True); a = np.clip(lu + (a - lu) * 1.55, 0, 1) ** 1.75; a = np.clip((a - .02) / .93, 0, 1); cmy = 1 - a; k = np.clip((cmy.min(2) - .45) / .55, 0, 1) ** 1.3; cmy = np.clip((cmy - k[..., None] * .8) / (1 - k[..., None] * .8 + 1e-6), 0, 1); ch = np.concatenate([cmy, k[..., None]], 2); lev = np.array((0, .55, .80, 1.)); cov = lev ** 2; out = np.zeros_like(ch)
    for c in range(4):
        e = ch[..., c].copy()
        for y in range(NY):
            r = range(NX) if y % 2 == 0 else range(NX - 1, -1, -1); s = 1 if y % 2 == 0 else -1
            for x in r:
                v = e[y, x]; i = int(np.argmin(np.abs(cov - v))); d = v - cov[i]; out[y, x, c] = lev[i]
                if 0 <= x + s < NX: e[y, x + s] += d * 7 / 16
                if y + 1 < NY:
                    e[y + 1, x] += d * 5 / 16
                    if 0 <= x - s < NX: e[y + 1, x - s] += d * 3 / 16
                    if 0 <= x + s < NX: e[y + 1, x + s] += d / 16
    Image.fromarray((out[..., :3] * 255).round().astype("u1")).save(p); Image.fromarray((np.repeat(out[..., 3:], 3, 2) * 255).round().astype("u1")).save(q); S["dots"] = out; return p, q
def papermat():
    p, q = dots(); m = mat("paper", (.93, .925, .91), .62, 0); n, l, b = nodes(m); L = lambda a, i: l.new(a, i); M = lambda op, a, c=None, d=None: (lambda z: ([L(v, z.inputs[i]) if hasattr(v, "links") else setattr(z.inputs[i], "default_value", v) for i, v in enumerate((a, c, d)) if v is not None], z.outputs[0])[1])(N(n, "Math", operation=op)); V = lambda name, v: (lambda z: (setattr(z.outputs[0], "default_value", v), S.__setitem__(name, z.outputs[0]), z.outputs[0])[2])(N(n, "Value"))
    g = N(n, "NewGeometry"); sp = N(n, "SeparateXYZ"); L(g.outputs["Position"], sp.inputs[0]); X, Y = sp.outputs[0], sp.outputs[1]; w = N(n, "TexNoise"); w.inputs["Scale"].default_value = 1.9; w.inputs["Detail"].default_value = 3; L(g.outputs["Position"], w.inputs["Vector"]); wob = M("MULTIPLY", M("SUBTRACT", w.outputs[0], .5), .22); xh, r0, r1, dr, soft = V("xh", 0.), V("r0", 0.), V("r1", 0.), V("dr", 1.), V("soft", 2.2); col = None; wet = None
    for c in CMYK:
        ox, oy = OFF[c]; ix = M("FLOOR", M("SUBTRACT", X, ox)); row = M("FLOOR", M("SUBTRACT", M("MULTIPLY", Y, -1.), oy)); cx = M("ADD", ix, .5); cy = M("ADD", row, .5); uv = N(n, "CombineXYZ"); L(M("DIVIDE", cx, NX), uv.inputs[0]); L(M("SUBTRACT", 1., M("DIVIDE", cy, NY)), uv.inputs[1]); t = N(n, "TexImage"); t.image = image(q if c == "k" else p); t.interpolation = "Closest"; t.extension = "CLIP"; L(uv.outputs[0], t.inputs[0]); sc = N(n, "SeparateColor"); L(t.outputs[0], sc.inputs[0]); a = sc.outputs[{"c": 0, "m": 1, "y": 2, "k": 0}[c]]
        dx = M("SUBTRACT", X, M("ADD", cx, ox)); dy = M("SUBTRACT", M("MULTIPLY", Y, -1.), M("ADD", cy, oy)); d = M("SQRT", M("ADD", M("MULTIPLY", dx, dx), M("MULTIPLY", dy, dy))); d = M("ADD", d, wob)
        done = M("LESS_THAN", row, r0); inb = M("MULTIPLY", M("GREATER_THAN", row, M("SUBTRACT", r0, .5)), M("LESS_THAN", row, r1)); age = M("DIVIDE", M("MULTIPLY", M("SUBTRACT", xh, cx), dr), soft); cl_ = N(n, "Clamp"); L(age, cl_.inputs[0]); on = M("ADD", done, M("MULTIPLY", inb, M("POWER", cl_.outputs[0], .5))); rad = M("MULTIPLY", M("MULTIPLY", a, .53), on); mr = N(n, "MapRange"); L(d, mr.inputs[0]); L(M("SUBTRACT", rad, .045), mr.inputs[1]); L(M("ADD", rad, .03), mr.inputs[2]); mr.inputs[3].default_value = 1.; mr.inputs[4].default_value = 0.; k = M("MULTIPLY", mr.outputs[0], M("GREATER_THAN", rad, .02))
        mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; L(M("MULTIPLY", k, .95), mx.inputs[0]); mx.inputs[7].default_value = (*INK[c], 1)
        if col is None: mx.inputs[6].default_value = (.93, .925, .91, 1)
        else: L(col, mx.inputs[6])
        col = mx.outputs[2]; wet = k if wet is None else M("MAXIMUM", wet, k)
    L(col, b.inputs["Base Color"]); L(M("MULTIPLY", wet, .55), b.inputs["Coat Weight"]); b.inputs["Coat Roughness"].default_value = .10; f = N(n, "TexNoise"); f.inputs["Scale"].default_value = .55; f.inputs["Detail"].default_value = 9; f.inputs["Roughness"].default_value = .66; mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1., .45, 1.); mp.inputs["Rotation"].default_value = (0, 0, .5); L(g.outputs["Position"], mp.inputs[0]); L(mp.outputs[0], f.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .55; B.inputs["Distance"].default_value = .45; L(f.outputs[0], B.inputs["Height"]); L(B.outputs[0], b.inputs["Normal"]); return m
def inkmat(c, name="ink"): m = mat(name + c, tuple(max(.004, v * .92) for v in INK[c]), .06, 0, Coat_Weight=1., Coat_Roughness=.02, Subsurface_Weight=.15 if c != "k" else 0., Subsurface_Scale=.2); return m
def half(prof, n=64, a0=0., a1=math.pi):
    """solid of revolution, only the half behind the cut (y > 0), closed by its flat cut face; prof [(r, z)] from top to bottom"""
    A = np.linspace(a0, a1, n); P = np.array(prof, float); k = len(P); V = np.stack([P[:, 0][:, None] * np.cos(A), P[:, 0][:, None] * np.sin(A), np.repeat(P[:, 1][:, None], n, 1)], -1).reshape(-1, 3); G = np.arange(k * n).reshape(k, n); F = [np.stack([G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]], -1).reshape(-1, 4), np.stack([G[:-1, 0], G[:-1, -1], G[1:, -1], G[1:, 0]], -1)]; return V, np.concatenate(F)
NOZ = (-4.8, -1.6, 1.6, 4.8); PRF = 90
def scene():
    sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 16; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .70, rot=2.1, tint=(1., .985, .97), bg=hexc("#f1ece2")); S["A"], S["B"] = [], []; A, B = S["A"], S["B"]
    # paper
    o = obj("sheet", box(NX + 26, NY + 26, 1.2, .3, 2), papermat(), 30); o.location = (NX / 2, -NY / 2, -.6); A.append(o); q = decal("logo", lambda u, v: (NX - 31 + 28 * u, -NY - 10.2 + 7.1 * v, 0 * u + .03), (.10, .10, .11), .6); A.append(q); tb = obj("table", box(4000, 4000, 2), mat("table", "#e9562f", .55)); tb.location = (NX / 2, -NY / 2, -3.2); A.append(tb)
    # flying drops, a pool for every ink
    sp = bm_mesh("dr", lambda b: bmesh.ops.create_uvsphere(b, u_segments=20, v_segments=12, radius=1.)); S["pool"] = {}
    for c in CMYK:
        me = sp.copy(); me.materials.append(inkmat(c)); S["pool"][c] = [obj("d" + c, me, None, 180) for _ in range(260)]; A += S["pool"][c]
    ev = {c: [] for c in CMYK}; D_ = S["dots"]
    for t0, t1, r0, r1, d, x0, x1 in PS[:NM]:
        for r in range(r0, r1):
            for x in range(int(EX - 30), int(EX + 30)):
                for i, c in enumerate(CMYK):
                    if D_[r, x, i] > 0: ox, oy = OFF[c]; ev[c].append((t0 + (x + .5 - x0) / (x1 - x0) * (t1 - t0), x + .5 + ox, -(r + .5 + oy), D_[r, x, i]))
    S["ev"] = {c: sorted(v) for c, v in ev.items()}
    # the head from outside: black carriage with four cartridges
    E = S["head"] = link(D.objects.new("head", None)); blk = grime(mat("blk", (.030, .031, .034), .42, 0, Coat_Weight=.25, Coat_Roughness=.2), .08, .08, .02); gold = mat("gold", (.93, .66, .28), .22, 1.); q = obj("body", prism(rrect(96, 66, 9, 10), 9, 70, "body", 3., 4), blk, 40); q.parent = E; A.append(q); q = decal("logo", lambda u, v: (30 - 5.6 + 11.2 * (1 - v), -22 + 44 * u, 0 * u + 86.05), (.93, .93, .91), .4, parent=E); A.append(q); q = obj("plate", prism(rrect(74, 52, 4, 8), 6.4, 9.2, "plate", .7, 3), mat("steelp", (.62, .63, .66), .24, 1.), 40); q.parent = E; A.append(q)
    for i, c in enumerate(CMYK): q = obj("cart", prism(rrect(17, 56, 3, 8), 60, 86, "cart", 1.6, 3), mat("lab" + c, tuple(v * .8 + .02 for v in INK[c]), .35, 0, Coat_Weight=.4), 40); q.parent = E; q.location = (-30 + i * 20, 0, 0); A.append(q); s_ = obj("slot", box(3.2, 44, .5, .15, 2), gold, 40); s_.parent = E; s_.location = (-24 + i * 16, 0, 6.35); A.append(s_)
    # the head cut open
    sil = grime(mat("silicon", (.30, .33, .40), .30, .55), 1.4, .06, .02); pol = mat("polymer", (.045, .05, .06), .35, 0, Coat_Weight=.5); hot = S["hot"] = []; bk = box(30, 6, 20.0, .0, 1); o = obj("block", bk, sil, None); o.location = (HX, 3.0, 10.9); pl = obj("nplate", box(30, 6, .9, 0, 1), pol, None); pl.location = (HX, 3.0, .45)
    for x in NOZ:
        cut = obj("cut", lathe([(0, 23), (1.18, 23), (1.18, 1.35), (.95, .9), (.40, .9), (.36, -.4), (0, -.4)], 96)); cut.location = (HX + x, 0, 0)
        bpy.context.view_layer.update(); [mods(k, ("BOOLEAN", dict(object=cut, operation="DIFFERENCE", solver="EXACT"))) for k in (o, pl)]; D.objects.remove(cut)
    for k in (o, pl): shade(k, 35); B.append(k)
    S["ink"] = []; S["bub"] = []; S["fly"] = []; bm_ = mat("bubble", (.96, .98, 1.), .03, 0, Coat_Weight=1.); bm_.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = .65
    for i, (x, c) in enumerate(zip(NOZ, CMYK)):
        im = inkmat(c, "body"); V, F = half([(1, k / (PRF - 1)) for k in range(PRF)]); o = fast(V, F, "inkbody", im); shade(o, 40); o.location = (HX + x, .004, 0); S["ink"].append(o); B.append(o)
        V, F = half([(1, k / 59) for k in range(60)], 72, 0, 2 * math.pi); o = fast(V, F, "column", im); shade(o, 180); o.location = (HX + x, 0, 0); S.setdefault("col", []).append(o); B.append(o); o = obj("fly", bm_mesh("fly", lambda b: bmesh.ops.create_uvsphere(b, u_segments=48, v_segments=28, radius=1.)), im, 180); S["fly"].append(o); B.append(o)
        o = obj("post", lathe([(0, 20.8), (.60, 20.8), (.60, 3.02), (.56, 2.96), (0, 2.96)], 64), sil, 40); o.location = (HX + x, 0, 0); B.append(o); h = mat("hot" + c, (.93, .60, .22), .25, 1.); h.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1., .20, .02, 1); hot.append(h.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]); o = obj("heater", lathe([(0, 2.97), (.50, 2.97), (.50, 2.86), (0, 2.86)], 64), h, 40); o.location = (HX + x, 0, 0); B.append(o)
        o = obj("bub", bm_mesh("bub", lambda b: bmesh.ops.create_uvsphere(b, u_segments=64, v_segments=40, radius=1.)), bm_, 180); S["bub"].append(o); B.append(o)
    S["LA"] = [area((EX - 260, -120, 260), (EX, -ER, 0), 170, 3700000, (1., .97, .93)), area((EX + 300, -560, 190), (EX, -ER, 0), 150, 1150000, (.92, .96, 1.))]; S["LB"] = [area((HX - 14, -18, 14), (HX, 0, 2), 10, 5200, (1., .97, .92)), area((HX + 15, -14, 3), (HX, 0, 1), 8, 2400, (.90, .95, 1.)), area((HX, -9, -11), (HX, 0, 0), 9, 1300, (1., .96, .92))]; S["cam"] = Cam(28)
FIRE = {0: (3.15, 4.95, 6.55), 1: (3.45, 5.60), 2: (3.75, 5.10, 6.70), 3: (4.05, 5.30, 6.85)}
def shoot(t, i):
    """what one nozzle does at second t: bubble size, length of the ink that sticks out, drop"""
    best = None
    for f in FIRE[i]:
        if t >= f - .30: best = f
    if best is None: return 0., 0., 0., None, 0.
    u = (t - best) / (1. if (i, best) != (1, 5.60) else 1.55)
    heat = math.exp(-((u + .02) / .10) ** 2) if u < .02 else math.exp(-max(0, u) / .09); b = (1 - math.exp(-max(0, u) / .10)) * (1 - float(np.clip((u - .34) / .26, 0, 1)) ** 1.4) if u > 0 else 0.
    out_ = 1.75 * (1 - math.exp(-max(0, u) / .16)) if u > 0 else 0.; back = float(np.clip((u - .40) / .10, 0, 1)); suck = .34 * math.exp(-((u - .60) / .14) ** 2); drop = None
    if u > .40: v = u - .40; drop = (-(1.62 + 3.6 * v + 7.0 * v * v), .43, 1 + .55 * math.exp(-v / .07) + .10 * math.exp(-v * 5) * math.sin(v * 40))
    return b, out_ * (1 - back), suck * (u > .4), drop, heat
def frame(t):
    k = 0 if t < CUTS[1] - 1e-6 else (1 if t < CUTS[2] - 1e-6 else 2); [setattr(o, "hide_render", k == 1) for o in (*S["A"], *S["LA"])]; [setattr(o, "hide_render", k != 1) for o in (*S["B"], *S["LB"])]; c = S["cam"]
    if k == 1:
        for i, x in enumerate(NOZ):
            b, L, suck, dr, heat = shoot(t, i); S["hot"][i].default_value = 14. * heat; o = S["bub"][i]; o.hide_render = b < .03; o.scale = (.80 * b ** .5 + .01, .55 * b ** .5 + .01, .86 * b + .01); o.location = (HX + x, .0, 2.90 - .52 * b)
            # ink in the chamber down to the mouth of the nozzle
            z = np.concatenate([np.linspace(20.7, 2., 20), np.linspace(1.9, .02 + suck, PRF - 20)]); R = np.interp(z, (-.4, .9, .901, 1.35, 1.351, 25), (.345, .385, .94, 1.165, 1.165, 1.165)); P = np.stack([R, z], -1); V, _ = half(P); setv(S["ink"][i].data, V)
            o = S["col"][i]; o.hide_render = L < .03
            if L >= .03:
                s = np.linspace(0, 1, 60); z = .06 - s * (L + .06); hr = .43 * min(1, L / .7) ** .6; zc = -(L - hr); neck = .33 * (1 - .82 * float(np.clip((L - .7) / 1.0, 0, 1))); base = np.where(z > -.05, .345, neck + (.345 - neck) * np.exp((z + .05) / .22)); hd = np.sqrt(np.clip(hr ** 2 - np.clip(z - zc, -hr, hr) ** 2, 0, None)); hd = np.where(z > zc + hr, 0, hd); r = np.where(z < zc, hd, np.maximum(base, hd)); r[-1] = 1e-4; V, _ = half(np.stack([np.maximum(r, 1e-4), z], -1), 72, 0, 2 * math.pi); setv(o.data, V)
            f = S["fly"][i]; f.hide_render = dr is None or dr[0] < -14
            if dr: f.location = (HX + x, 0, dr[0]); q = dr[2]; f.scale = (dr[1] / math.sqrt(q), dr[1] / math.sqrt(q), dr[1] * q)
        K = ((2.64, (HX + 2.4, -50., 5.2), (HX + .1, 0, 1.9), 27., 4.), (4.2, (HX + .4, -42., 3.4), (HX - .3, 0, 1.4), 26., 3.6), (5.4, (HX - 1.9, -14.0, 1.8), (HX - 1.6, 0, 1.15), 25., 2.4), (6.4, (HX - 1.4, -14.4, .6), (HX - 1.6, 0, .1), 26., 2.4), (7.36, (HX - 1.0, -17., -1.6), (HX - 1.6, 0, -2.6), 27., 2.6))
    else:
        p = max([q for q in PS if q[0] <= t] or [PS[0]], key=lambda q: q[0]); u = cl((t - p[0]) / (p[1] - p[0])); xh = lerp(p[5], p[6], u); S["xh"].default_value = xh if t >= p[0] else p[5]; S["r0"].default_value = p[2]; S["r1"].default_value = p[3]; S["dr"].default_value = p[4]; macro = t < PS[NM - 1][1] + .01; S["soft"].default_value = 2.4 if macro else 6.
        for q in CMYK:
            pool = S["pool"][q]; j = 0; [setattr(o, "hide_render", True) for o in pool]
            if macro:
                for ei, (te, x, y, a) in enumerate(S["ev"][q]):      # every drop keeps its own object, so that its blur is its own way
                    w = te - t
                    if w < -.02 or w > .115: continue
                    o = pool[ei % len(pool)]; o.hide_render = False; z = .25 + max(0, w) * 150.; r = .30 * (.6 + .4 * a); o.location = (x + (0 if w > 0 else 0), y, z); f = 1.7 if w > .012 else .5; o.scale = (r / math.sqrt(f), r / math.sqrt(f), r * f)
        yh = -(p[2] + p[3]) / 2; nx = next((q for q in PS if q[0] > t), None)
        if u >= 1 and nx is not None: v = io(cl((t - p[1]) / max(.01, nx[0] - p[1]))); xh = lerp(p[6], nx[5], v); yh = lerp(yh, -(nx[2] + nx[3]) / 2, v)
        if nx is None and u >= 1: xh = p[6] + (1 if p[4] > 0 else -1) * 900 * (t - p[1]) ** 1.5
        S["head"].location = (xh, yh, 0.); hs = [o for o in S["head"].children]; [setattr(o, "hide_render", macro) for o in hs]
        cy = -ER - 1
        K = ((0., (EX - 6., cy - 52., 33.), (EX - .5, cy + 3., 0.), 27., .16), (2.64, (EX + 5., cy - 47., 36.), (EX + 1., cy + 2., 0.), 27., .16)) if k == 0 else ((7.36, (EX - 3., cy - 46., 38.), (EX, cy + 1., 0.), 27., .16), (8.10, (EX - 1., cy - 50., 50.), (EX, cy + 1., 0.), 27., .2), (9.7, (EX + 6., -ER - 150., 430.), (NX / 2, -ER - 46., 0.), 27., .5), (11.3, (NX / 2 + 30., -NY / 2 - 330., 1230.), (NX / 2, -NY / 2 - 4., 0.), 32., 1.5), (13.6, (NX / 2 + 8., -NY / 2 - 190., 1300.), (NX / 2, -NY / 2, 0.), 31., 1.5))
    g = lambda i: smooth(t, [q[0] for q in K], [q[i] for q in K]); T_ = g(2); c.at(tuple(g(1)), tuple(T_), float(g(3)[0]), focus=tuple(T_), fstop=float(g(4)[0]), upv=(0, 1, 0) if k != 1 else None)
