"""Still: the sole of a running shoe taken apart, layer above layer. Unit: centimetres. y runs from heel to toe, x across, z up."""
from kit import *
import numpy as np
DUR = 1; SPP = 100; SIZE = (1080, 1350); S = {}; LN = 28.6
# half widths of a right sole, inner and outer side, from heel to toe
_y = np.array([0, .6, 1.6, 3.4, 6, 9, 12, 15, 18, 20.6, 22.8, 24.8, 26.4, 27.6, 28.3, 28.6]); _in = np.array([0, 1.85, 2.72, 3.2, 3.2, 2.75, 2.35, 2.75, 3.7, 4.35, 4.45, 4.15, 3.4, 2.4, 1.35, 0]); _out = np.array([0, 1.9, 2.82, 3.35, 3.5, 3.6, 3.75, 4.3, 4.95, 5.05, 4.65, 3.95, 3.0, 2.0, 1.1, 0])
def sm(a, y): from scipy.interpolate import PchipInterpolator as P; return np.sqrt(np.maximum(P(_y, a ** 2)(y), 0))      # squares, so that heel and toe end round
def rock(y): return 1.9 * np.clip((y - 18.5) / 10.1, 0, 1) ** 2.1 + .55 * np.clip((4.5 - y) / 4.5, 0, 1) ** 2      # toe and heel lift
def slab(name, m, inset, bot, top, e=4.2, ny=420, na=220, shape=None):
    """closed body between bot(y, u) and top(y, u); u: -1 inner edge .. 1 outer edge"""
    t = (1 - np.cos(np.linspace(0, np.pi, ny))) / 2; y = inset + (LN - 2 * inset) * t; ys = _y[0] + (y - inset) / (LN - 2 * inset) * LN; wi, wo = np.maximum(sm(_in, ys) - inset * np.minimum(1, sm(_in, ys) / 1.5), .002), np.maximum(sm(_out, ys) - inset * np.minimum(1, sm(_out, ys) / 1.5), .002)
    a = np.linspace(0, 2 * np.pi, na, endpoint=False); c, s = np.cos(a), np.sin(a); cu, cv = np.sign(c) * np.abs(c) ** (2 / e), np.sign(s) * np.abs(s) ** (2 / e); Y = np.repeat(y[:, None], na, 1); U = np.repeat(cu[None], ny, 0); X = np.where(U > 0, U * wo[:, None], U * wi[:, None]); b, tp = bot(Y, U), top(Y, U); mid = (b + tp) / 2; Z = mid + (tp - b) / 2 * cv[None]
    if shape is not None: X, Y, Z = shape(X, Y, Z, U, cv[None])
    X = X * (1 + 0); return fast(np.stack([X, Y - LN / 2, Z], -1).reshape(-1, 3), lattice(ny, na), name, m)
def cloth(m, sc, k, c2=None, dist=.03):
    n, l, b = nodes(m); c = N(n, "TexCoord"); sp = N(n, "SeparateXYZ"); l.new(c.outputs["Object"], sp.inputs[0]); o = []
    for i in (0, 1): q = N(n, "Math"); q.operation = "MULTIPLY"; q.inputs[1].default_value = sc * math.pi; l.new(sp.outputs[i], q.inputs[0]); s = N(n, "Math"); s.operation = "SINE"; l.new(q.outputs[0], s.inputs[0]); o.append(s.outputs[0])
    p = N(n, "Math"); p.operation = "MULTIPLY"; l.new(o[0], p.inputs[0]); l.new(o[1], p.inputs[1]); B = N(n, "Bump"); B.inputs["Strength"].default_value = k; B.inputs["Distance"].default_value = dist; l.new(p.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
def scene():
    world("studio", .62, rot=2.2, tint=(1., .99, .97)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; rng = np.random.default_rng(3)
    rub = grime(mat("rubber", "#1b1d22", .62), .6, .06); red = mat("lug", "#ff4f2e", .55, 0, Subsurface_Weight=.05); foam = mat("foam", "#f4efe2", .62, 0, Subsurface_Weight=.12, Subsurface_Radius=(1., .8, .6), Subsurface_Scale=.3); n, l, b = nodes(foam); c = N(n, "TexCoord"); v = N(n, "TexVoronoi"); v.inputs["Scale"].default_value = 5.5; l.new(c.outputs["Object"], v.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .20; B.inputs["Distance"].default_value = .05; l.new(v.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    carbon = mat("plate", "#1f4fd8", .22, 0, Coat_Weight=.9, Coat_Roughness=.04); n, l, b = nodes(carbon); c = N(n, "TexCoord"); w = N(n, "TexWave"); w.inputs["Scale"].default_value = 3.2; w.bands_direction = "DIAGONAL"; l.new(c.outputs["Object"], w.inputs["Vector"]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*hexc("#163a9e"), 1); mx.inputs[7].default_value = (*hexc("#2f66ff"), 1); l.new(w.outputs[1], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"])
    strob = cloth(mat("strobel", "#cfd3da", .9, 0, Sheen_Weight=.4), 9, .7); ins = cloth(mat("insole", "#ff6a4d", .88, 0, Sheen_Weight=.35), 11, .55); und = mat("inspu", "#ffd9c9", .8)
    G = S["z"] = dict(out=0., foam=3.7, plate=8.6, strob=11.6, ins=14.6)
    # outsole: thin rubber with a grid of lugs, some of them in colour
    slab("outsole", rub, .0, lambda y, u: G["out"] + rock(y), lambda y, u: G["out"] + rock(y) + .34 + .14 * np.abs(u) ** 6, 5.); L1, L2 = [], []
    for j in range(23):
        for i in range(-4, 5):
            y = 1.1 + j * 1.2; x = i * 1.12 + (.56 if j % 2 else 0); wi, wo = float(sm(_in, np.array([y]))[0]), float(sm(_out, np.array([y]))[0])
            if not (-wi + .32 < x < wo - .32) or 11.2 < y < 14.4 and -1.4 < x < 2.2: continue
            (L2 if (y < 4 or y > 21.5) else L1).append((x, y - LN / 2, G["out"] + float(rock(y)) - .42))
    for L, m in ((L1, rub), (L2, red)):
        q = [obj("lug", prism([(.50 * math.cos(a) * (1.0 if k % 2 else .86), .50 * math.sin(a) * (1.0 if k % 2 else .86)) for k, a in enumerate(np.linspace(0, 2 * math.pi, 12, endpoint=False))], 0, .50, "lug", .04, 2), m) for _ in L[:1]]; base = q[0]
        for x, y, z in L: o = base.copy(); link(o); o.location = (x, y, z)
        base.location = L[0]
    # midsole: thick foam, waisted sides with grooves, a bed cut into the top
    def body(X, Y, Z, U, V):
        w_ = (Z - G["foam"] - rock(Y) * .86) / (2.75 - 1.15 * np.clip((Y - 6) / 17, 0, 1)); g = .55 * np.clip(np.cos((w_ * 4.2 + .55 * np.sin(Y * .42)) * 2 * np.pi), .2, 1) * (np.abs(U) > .8) * np.clip(4 * w_ * (1 - w_) * 1.6 - .4, 0, 1); f = 1 + (.085 * V * V - .035) * (np.abs(U) > .55) * np.abs(U) ** 6 - g * .20; return X * f, Y, Z
    slab("midsole", foam, -.12, lambda y, u: G["foam"] + rock(y), lambda y, u: G["foam"] + rock(y) * .72 + 2.75 - 1.15 * np.clip((y - 6) / 17, 0, 1) - .30 * (np.abs(u) < .84) * 1. + .14 * np.abs(u) ** 8, 6.5, ny=640, na=360, shape=body)
    slab("plate", carbon, 1.05, lambda y, u: G["plate"] + rock(y) * 1.05 - .55 * np.exp(-((y - 20.5) / 5.) ** 2), lambda y, u: G["plate"] + rock(y) * 1.05 - .55 * np.exp(-((y - 20.5) / 5.) ** 2) + .17, 8.)
    slab("strobel", strob, .42, lambda y, u: G["strob"] + rock(y) * .7, lambda y, u: G["strob"] + rock(y) * .7 + .15, 7.); P = []
    for k in range(260): t = k / 260; q = t * 2 if t < .5 else 2 - t * 2; y = .9 + 26.8 * (1 - math.cos(q * math.pi)) / 2; w = float(sm(_out if t < .5 else _in, np.array([y]))[0]) - .72; P.append((w if t < .5 else -w, y - LN / 2, G["strob"] + float(rock(y)) * .7 + .20 + .05 * math.sin(k * 1.9)))
    tube(P, .055, "stitch", True, 4, mat("thread", "#ff4f2e", .6))
    # insole: cupped heel, raised arch, cloth on top
    cup = lambda y, u: .95 * np.exp(-(y / 6.) ** 2) * np.abs(u) ** 3 + 1.25 * np.exp(-((y - 10.) / 4.2) ** 2) * np.clip(-u, 0, 1) ** 2.2 + .22 * np.abs(u) ** 5
    slab("insole", und, .36, lambda y, u: G["ins"] + rock(y) * .7 + cup(y, u) * .93, lambda y, u: G["ins"] + rock(y) * .7 + cup(y, u) + .42, 7.); slab("instop", ins, .40, lambda y, u: G["ins"] + rock(y) * .7 + cup(y, u) + .36, lambda y, u: G["ins"] + rock(y) * .7 + cup(y, u) + .47, 7.)
    lg = obj("logo", text("kaapa", 1.25, "kaapa-pdf-display.ttf", .03, .004), mat("ink", "#fff3ea", .8)); lg.rotation_euler = (0, 0, math.pi / 2); lg.location = (.15, -8.6, G["ins"] + .48)
    f = obj("floor", box(300, 300, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = -1.9; f.is_shadow_catcher = True
    area((-34, -30, 44), (0, 0, 6), 24, 16500, (1, .97, .92)); area((40, -14, 26), (0, 0, 6), 26, 6500, (.92, .96, 1)); L = area((10, 40, 30), (0, 0, 8), 24, 5200, (1, 1, 1)); S["cam"] = Cam(28)
def frame(t): S["cam"].at((44, -40, 40.), (1.9, 1.5, 7.9), 35., focus=(3, -3, 9), fstop=4.5)
def marks(): z = S["z"]; return where([(4, 5, z["ins"] + .6), (4.2, 5, z["strob"] + .1), (3.4, 4, z["plate"] + .1), (5, 2, z["foam"] + 1.2), (4, -6, z["out"]), (0, 0, 0)])
