"""Two-colour sequins: a steel ball rolls up over them and they change colour, close to one of them flipping on its thread, the ball rolls back. Unit: millimetres, cloth = xy, z towards the eye."""
from kit import *
import numpy as np
DUR = 12.6; SPP = 40; S = {}; R0 = 4.1; BR = 15.; CUTS = (0., 4.4, 8.6, 12.6); DX, DY = 5.7, 3.9
def drape(x, y):
    """the cloth lies in soft folds"""
    return 3.4 * np.sin(x * .052 + y * .021 + .6) + 2.3 * np.sin(y * .034 - x * .017 + 1.9) + 1.1 * np.sin(x * .11 + y * .06)
def normal(x, y): e = .5; gx, gy = (drape(x + e, y) - drape(x - e, y)) / (2 * e), (drape(x, y + e) - drape(x, y - e)) / (2 * e); n = np.stack([-gx, -gy, np.ones_like(gx)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)
def path(y): return 17. * np.sin(np.asarray(y) * .030 + .35) + 2.
def turn(d, w):
    """0 = hanging down, 1 = turned up; d: how far the ball has passed the thread, w: where its front takes hold"""
    q = np.clip((d - w + 17.) / 11.5, 0, 1); return q * q * (3 - 2 * q) * .93 + .07 * np.clip((d - w - .5) / 6, 0, 1)
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", 1.0, rot=.9, tint=(1., .97, .95), bg=(.80, .66, .62)); sc = bpy.context.scene; n, l = sc.world.node_tree.nodes, sc.world.node_tree.links; lp = [x for x in n if x.type == "LIGHT_PATH"][0]; mx = [x for x in n if x.type == "MIX_SHADER"][0]; g = N(n, "Math", operation="MULTIPLY"); g.inputs[1].default_value = .24; l.new(lp.outputs["Is Glossy Ray"], g.inputs[0]); a = N(n, "Math", operation="MAXIMUM"); l.new(lp.outputs["Is Camera Ray"], a.inputs[0]); l.new(g.outputs[0], a.inputs[1]); l.new(a.outputs[0], mx.inputs[0])
    def foil(name, col, rough): m = mat(name, col, rough, 1., Coat_Weight=.35, Coat_Roughness=.04); n, l, b = nodes(m); c = N(n, "TexCoord"); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = .55; g.inputs["Detail"].default_value = 2; l.new(c.outputs["Object"], g.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .12; B.inputs["Distance"].default_value = .25; l.new(g.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
    red, gold = foil("red", (.55, .014, .045), .17), foil("gold", (1., .70, .33), .15)
    rng = np.random.default_rng(5); xs, ys = [], []
    for j, y in enumerate(np.arange(-150, 150, DY)):
        x = np.arange(-92, 92, DX) + (DX / 2 if j % 2 else 0); xs.append(x); ys.append(np.full(len(x), y))
    x = np.concatenate(xs); y = np.concatenate(ys); n = len(x); x = x + rng.normal(0, .16, n); y = y + rng.normal(0, .14, n); S["x"], S["y"] = x, y; S["n"] = normal(x, y); S["z"] = drape(x, y); S["jit"] = rng.normal(0, 1, (n, 4)); S["edge"] = rng.uniform(8.2, 11.4, n); S["w"] = rng.normal(0, .8, n)
    # one sequin: round, a little cupped, its hole close to the rim; local origin = the hole
    m, k = 30, 5; q = np.linspace(0, 2 * np.pi, m, endpoint=False); hole = np.stack([.42 * np.cos(q), .42 * np.sin(q)], 1); rim = np.stack([R0 * np.cos(q), R0 * np.sin(q) - (R0 - .95)], 1); s = np.linspace(0, 1, k)[:, None, None]; P2 = hole[None] * (1 - s) + rim[None] * s; r2 = P2[..., 0] ** 2 + (P2[..., 1] + (R0 - .95)) ** 2; cup = -.016 * (r2 - .3); P2 = P2.reshape(-1, 2); cup = cup.ravel(); nv = m * k
    loc = np.concatenate([np.column_stack([P2, cup + .045]), np.column_stack([P2, cup - .045])]); I = np.arange(nv).reshape(k, m); a, b = I[:-1], I[1:]; top = np.stack([a, b, np.roll(b, -1, 1), np.roll(a, -1, 1)], -1).reshape(-1, 4); bot = top[:, ::-1] + nv; eo = np.stack([I[-1], I[-1] + nv, np.roll(I[-1], -1) + nv, np.roll(I[-1], -1)], -1); ei = np.stack([I[0], np.roll(I[0], -1), np.roll(I[0], -1) + nv, I[0] + nv], -1); f = np.concatenate([top, bot, eo, ei]); mi = np.concatenate([np.zeros(len(top)), np.ones(len(bot)), np.zeros(len(eo)), np.zeros(len(ei))]).astype("i4"); S["loc"] = loc
    F = (f[None] + (np.arange(n) * 2 * nv)[:, None, None]).reshape(-1, 4); o = fast(np.zeros((n * 2 * nv, 3)), F, "sequins", red); o.data.materials.append(gold); o.data.polygons.foreach_set("material_index", np.tile(mi, n)); S["sq"] = o; S["nv"] = 2 * nv
    # cloth and the thread through every hole
    cl_ = mat("cloth", (.030, .006, .010), .9, 0, Sheen_Weight=.3); gx, gy = np.meshgrid(np.linspace(-100, 100, 300), np.linspace(-165, 165, 460)); I = np.arange(gx.size).reshape(gx.shape); fast(np.stack([gx, gy, drape(gx, gy) - .55], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4), "cloth", cl_)
    th = mat("thread", (.62, .10, .14), .55, 0, Sheen_Weight=.5); from s_velcro import tubes; t = np.linspace(0, 1, 9); arc = np.stack([0 * t, -.12 + 1.55 * t, .62 * np.sin(np.pi * np.clip(t * 1.02, 0, 1)) ** .7 - .5 * (1 - np.sin(np.pi * t))], 1); T = np.stack([x, y, S["z"]], 1)[:, None] + arc[None]; tubes(T, .115, "thr", th, 7)
    st = mat("ball", (.80, .81, .83), .045, 1.); c = lathe([(0, -BR)] + [((BR - (.22 if abs(q_) < .012 else 0)) * math.cos(q_), (BR - (.22 if abs(q_) < .012 else 0)) * math.sin(q_)) for q_ in [*np.linspace(-1.5, -.04, 60), -.016, -.011, 0, .011, .016, *np.linspace(.04, 1.5, 60)]] + [(0, BR)], 180); S["ball"] = obj("ball", c, st, 30)
    area((-90, 60, 170), (0, 0, 0), 60, 330000, (1, .95, .9)); area((110, -70, 120), (0, 0, 0), 44, 170000, (.92, .96, 1)); area((0, 190, 60), (0, 0, 0), 70, 150000, (1, .9, .8)); [area((4, y_, 232), (4, y_, 0), 140, 1.7 * math.pi * 140 * h_, (1, .95, .86), h_) for y_, h_ in ((-62, 44), (6, 56), (78, 52))]; S["cam"] = Cam(30)
def ball_y(t):
    if t < CUTS[1]: return keys(t, (-.7, -150.), (5.2, 150.)) if t < 0 else -128. + 256. * (t / CUTS[1]) ** 1.0
    if t < CUTS[2]: q = (t - CUTS[1]) / (CUTS[2] - CUTS[1]); return -24. + 46. * q
    return 128. - 262. * (t - CUTS[2]) / (CUTS[3] - CUTS[2])
def state(by, up):
    """how far every sequin is turned, for the ball at by on its way up (or back down)"""
    dx = np.abs(S["x"] - path(S["y"])); on = dx < S["edge"]; late = np.clip(dx / 10., 0, 1) ** 2 * 3.5; d = (by - S["y"]) if up else (S["y"] - by); u = turn(d - late, S["w"]); return np.where(on, u if up else 1 - u, 0.)
def frame(t):
    ti = bpy.context.scene.frame_current / 25. + 1e-6; sh = sum(ti >= c for c in CUTS[1:3]); t = min(max(t, CUTS[sh]), CUTS[sh + 1] - 1e-4); by = ball_y(t); u = state(by, sh < 2); j = S["jit"]; n = S["n"]
    a = np.radians(13. + 3.2 * j[:, 0]) + u * np.radians(154. + 4. * j[:, 1] - 6.4 * j[:, 0]); rx = np.radians(4.2 * j[:, 2]) * (1 - 2 * u) ; yaw = np.radians(5. * j[:, 3])                    # up from the cloth round the thread, a little crooked
    X = np.stack([np.cos(yaw), np.sin(yaw), np.zeros_like(yaw)], -1); X = X - n * (X * n).sum(-1, keepdims=True); X /= np.linalg.norm(X, axis=-1, keepdims=True); Yc = np.cross(n, X); ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]; Yl = Yc * ca - n * sa; Zl = np.cross(X, Yl); cr, sr = np.cos(rx)[:, None], np.sin(rx)[:, None]; X2 = X * cr + Zl * sr; Z2 = Zl * cr - X * sr
    L = S["loc"]; O = np.stack([S["x"], S["y"], S["z"]], -1) + n * .28; V = O[:, None] + X2[:, None] * L[None, :, 0:1] + Yl[:, None] * L[None, :, 1:2] + Z2[:, None] * L[None, :, 2:3]; me = S["sq"].data; me.vertices.foreach_set("co", V.astype("f4").ravel()); me.update()
    bx = float(path(by)); nb = normal(np.array([bx]), np.array([by]))[0]; b = S["ball"]; b.location = (bx, by, float(drape(bx, by)) + BR + .85); b.rotation_mode = "XYZ"; b.rotation_euler = (-by / BR, .5, .25)
    c = S["cam"]
    if sh == 0: q = t / CUTS[1]; c.at((lerp(-34, -16, q), lerp(-130, -84, q), lerp(140, 162, q)), (lerp(2, 3, q), lerp(-26, 2, q), 0), 41, focus=(bx, by, 6), fstop=5.)
    elif sh == 1: q = (t - CUTS[1]) / (CUTS[2] - CUTS[1]); x0 = float(path(0.)); bz = float(b.location.z); c.at((bx + lerp(60, 46, q), by + lerp(18, 38, q), bz + lerp(30, 34, q)), (bx + 3., by + lerp(3., 6.5, q), bz - lerp(10., 12.5, q)), lerp(39, 33, q), focus=(bx + 7., by + 9., bz - 13), fstop=3.4)
    else: q = (t - CUTS[2]) / (CUTS[3] - CUTS[2]); c.at((lerp(30, -30, q), lerp(-76, -128, q), lerp(162, 142, q)), (lerp(3, 2, q), lerp(4, -24, q), 0), 41, focus=(bx, by, 6), fstop=5.)
