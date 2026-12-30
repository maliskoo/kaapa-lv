"""How a hook-and-loop strap holds: hooks sink into the loops, catch, are peeled off one row after another. Unit: millimetres."""
from kit import *
import numpy as np
DUR = 13.6; SPP = 34; S = {}; rng = np.random.default_rng(11)
HX, HY = 17, 9; PX, PY = 1.32, 1.36                       # hooks across and in depth, pitch
def tubes(P, r, name, m, ns=7):
    """many short tubes in one mesh. P: strands x points x 3; r: radius or strands x points"""
    n, k, _ = P.shape; idx = np.arange(n * k * ns).reshape(n, k, ns); a, b = idx[:, :-1], idx[:, 1:]; F = np.stack([a, np.roll(a, -1, 2), np.roll(b, -1, 2), b], -1).reshape(-1, 4); caps = np.concatenate([idx[:, 0][:, ::-1], idx[:, -1]])
    me = D.meshes.new(name); nf, nc = len(F), len(caps); me.vertices.add(n * k * ns); me.loops.add(nf * 4 + nc * ns); me.polygons.add(nf + nc); me.loops.foreach_set("vertex_index", np.concatenate([F.ravel(), caps.ravel()]).astype("i4")); me.polygons.foreach_set("loop_start", np.concatenate([np.arange(nf) * 4, nf * 4 + np.arange(nc) * ns]).astype("i4")); me.polygons.foreach_set("use_smooth", np.ones(nf + nc, "?")); me.update(calc_edges=True); me.materials.append(m); o = obj(name, me); o["ns"] = ns; o["r"] = 1; S[name + "r"] = r; put(o, P); return o
def put(o, P):
    n, k, _ = P.shape; ns = o["ns"]; r = S[o.name.split(".")[0] + "r"]; r = np.broadcast_to(np.asarray(r, float), (n, k)); T = np.gradient(P, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; ref = np.where(np.abs(T[..., 1:2]) > .9, (1., 0, 0), (0, 1., 0)); U = np.cross(T, ref); U /= np.linalg.norm(U, axis=2, keepdims=True) + 1e-9; V = np.cross(T, U); al = np.arange(ns) / ns * 2 * np.pi
    co = P[:, :, None] + (U[:, :, None] * np.cos(al)[None, None, :, None] + V[:, :, None] * np.sin(al)[None, None, :, None]) * r[:, :, None, None]; o.data.vertices.foreach_set("co", co.astype("f4").ravel()); o.data.update()
# hook in its own plane: up the stem, over the top, down to the tip. h: 0 at the root
HK = np.array([(0, 0), (0, .55), (.0, 1.0), (.04, 1.38), (.18, 1.70), (.42, 1.86), (.68, 1.80), (.84, 1.60), (.86, 1.36), (.78, 1.18)]); HR = np.array([.155, .135, .125, .120, .118, .116, .112, .105, .095, .070])
def dense(P, n): t = np.linspace(0, len(P) - 1, n); q = spline([(p[0], 0, p[1]) for p in P], 8); q = np.array([(a[0], a[2]) for a in q]); s = np.linspace(0, len(q) - 1, n); return np.stack([np.interp(s, np.arange(len(q)), q[:, i]) for i in (0, 1)], 1)
NHP, NLP = 26, 30
def scene():
    world("studio", .55, rot=2.0, tint=(1., .98, .96), bg=hexc("#d9d2ea")); bpy.context.scene.view_settings.view_transform = "Khronos PBR Neutral"; bpy.context.scene.view_settings.look = "None"
    nyl = mat("hooks", "#ff5a36", .30, 0, Subsurface_Weight=.35, Subsurface_Radius=(1., .35, .2), Subsurface_Scale=.25, Coat_Weight=.25); tape = mat("tape", "#e04a2a", .55, 0, Subsurface_Weight=.2, Subsurface_Scale=.2); lo = mat("loops", "#2a3a8c", .42, 0, Sheen_Weight=.3, Subsurface_Weight=.15, Subsurface_Radius=(.2, .3, 1.), Subsurface_Scale=.15); lob = mat("back", "#1c2866", .8, 0, Sheen_Weight=.4)
    for m in (tape, lob):                                    # both tapes are woven
        n, l, b = nodes(m); c = N(n, "UVMap"); c.uv_map = "UVMap"; w1, w2 = N(n, "TexWave", bands_direction="X"), N(n, "TexWave", bands_direction="Y"); w1.inputs["Scale"].default_value = 44; w2.inputs["Scale"].default_value = 23; [l.new(c.outputs[0], q.inputs[0]) for q in (w1, w2)]; mx = N(n, "Math", operation="MAXIMUM"); l.new(w1.outputs[1], mx.inputs[0]); l.new(w2.outputs[1], mx.inputs[1]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .8; B.inputs["Distance"].default_value = .05; l.new(mx.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    pf = [(-60, 0), (18, 0)] + [(18 + 22 * math.sin(a), 22 - 22 * math.cos(a)) for a in np.linspace(.08, math.pi / 2, 24)] + [(40, 120)]
    def sweep(b):
        A, B_ = [[b.verts.new((x, y, z)) for y, z in pf] for x in (-160, 160)]
        for i in range(len(pf) - 1): b.faces.new((A[i], B_[i], B_[i + 1], A[i + 1]))
    fl = obj("floor", bm_mesh("floor", sweep), mat("floor", "#8d86a3", .9, 0, Emission_Color=hexc("#d9d2ea"), Emission_Strength=.60)); shade(fl, 60); fl.location.z = -.53
    # hooks: lower tape, rows shifted, every second row looks the other way
    i, j = [q.ravel() for q in np.meshgrid(np.arange(HX), np.arange(HY))]; S["hx"] = (i - HX / 2 + .5 + .5 * (j % 2)) * PX + rng.normal(0, .05, len(i)); S["hy"] = (j - 2.) * PY + rng.normal(0, .05, len(i)); S["hd"] = np.where(j % 2, 1., -1.); S["ht"] = rng.normal(0, .16, len(i)); S["hs"] = 1 + rng.normal(0, .035, len(i)); S["prof"] = dense(HK, NHP); S["hr"] = np.interp(np.linspace(0, 9, NHP), np.arange(10), HR); S["hooks"] = tubes(np.zeros((len(i), NHP, 3)) + rng.random((1, NHP, 1)), S["hr"][None], "hk", nyl, 10)
    g = grid(260, 60, "tape"); X, Y = np.meshgrid(np.linspace(-15, 15, 260), np.linspace(-3.6, 12, 60)); setv(g, np.stack([X.ravel(), Y.ravel(), -.02 + 0 * X.ravel()], 1)); to = obj("tape", g, tape); q = to.modifiers.new("s", "SOLIDIFY"); q.thickness = .5; q.offset = -1
    # loops: upper tape, thousands of fine threads, each an arch with its own lean
    n = 2300; S["lx"] = rng.uniform(-14.5, 14.5, n); S["ly"] = rng.uniform(-3.4, 11.5, n) if False else np.where(rng.random(n) < .62, rng.uniform(-3.0, 3.5, n), rng.uniform(3.5, 11.5, n)); S["la"] = rng.uniform(0, np.pi, n); S["lh"] = rng.uniform(.62, 1.30, n); S["lw"] = rng.uniform(.30, .75, n); S["lb"] = rng.normal(0, .5, (n, 2)); S["lc"] = rng.normal(0, 1, (n, 4)); S["loops"] = tubes(np.zeros((n, NLP, 3)) + rng.random((1, NLP, 1)), .034, "lp", lo, 6)
    g = S["bk"] = grid(300, 60, "bk"); bo = obj("bk", g, lob); q = bo.modifiers.new("s", "SOLIDIFY"); q.thickness = .55; q.offset = 1
    S["bx"], S["by"] = [q.ravel() for q in np.meshgrid(np.linspace(-15, 15, 300), np.linspace(-3.6, 12, 60))]
    # which hook holds which thread: the nearest suitable loops for each hook
    S["own"] = -np.ones(n, int); tipx = S["hx"] + S["hd"] * np.cos(S["ht"]) * .45 * 1; tipy = S["hy"] + np.sin(S["ht"]) * .45
    for h in np.argsort(rng.random(len(tipx))): d = np.hypot(S["lx"] - tipx[h], S["ly"] - tipy[h]) + (S["own"] >= 0) * 9; k = np.argsort(d)[:5]; S["own"][k[d[k] < .8]] = h
    S["tip"] = np.stack([tipx, tipy], 1); area((-22, -20, 22), (0, 0, 1), 9, 17000, (1, .97, .93)); area((24, -14, 12), (0, 0, 1), 12, 6500, (.88, .93, 1)); area((0, 26, 14), (0, 2, 1), 14, 9000, (1, .95, 1.)); S["cam"] = Cam(30)
def lift(x, t):
    """height of the upper tape over x, and its slope"""
    gap = keys(t, (0., 5.6), (.35, 5.4), (2.2, 2.42), (2.55, 2.22)); z = np.full_like(x, gap)
    if t > 6.6:                                              # peeled from the right: a rolling front, tape bends up behind it
        f = np.interp(t, [6.6, 7.4, 10.6, 11.6], [15.5, 11.5, -9.5, -16.]); u = np.maximum(0, x - f); z = gap + .115 * u ** 2 / (1 + .045 * u)
    return z
def frame(t):
    # upper tape: points move along it as it bends, so its length stays the same
    def tp(x, y, h):
        """point of the upper tape at (x, y), h below its face"""
        z = lift(x, t); e = .02; sl = (lift(x + e, t) - lift(x - e, t)) / (2 * e); q = np.sqrt(1 + sl ** 2); f = 0. if t <= 6.6 else np.interp(t, [6.6, 7.4, 10.6, 11.6], [15.5, 11.5, -9.5, -16.]); xx = x - .33 * np.maximum(0, x - f) * (1 - 1 / q) if t > 6.6 else x; return np.stack([xx + h * sl / q, y, z - h / q], -1)
    setv(S["bk"], tp(S["bx"], S["by"], 0 * S["bx"])); c = S["cam"]
    # free shape of every thread
    u = np.linspace(0, 1, NLP)[None]; a = S["la"][:, None]; h = S["lh"][:, None]; arch = np.sin(np.pi * u) ** .75; side = (u - .5) * 2 * S["lw"][:, None] * (1 + .5 * np.sin(np.pi * u)); wob = S["lc"]; wx = .10 * np.sin(u * 7 + wob[:, :1] * 3) * arch + S["lb"][:, :1] * arch ** 2 * .8; wy = .10 * np.sin(u * 8 + wob[:, 1:2] * 3) * arch + S["lb"][:, 1:] * arch ** 2 * .8
    x = S["lx"][:, None] + side * np.cos(a) + wx; y = S["ly"][:, None] + side * np.sin(a) + wy; z0 = lift(S["lx"], t)[:, None]; hh = np.minimum(h, np.maximum(.25, z0 - .12 - .5 * np.abs(wob[:, 2:3]) * .4)) * arch; P = tp(x, y, hh)
    # held threads: the crown sits under the hook's bend until the pull is too strong
    own = S["own"]; k = own >= 0; H = own[k]; hx, hy, hd, ht = S["hx"][H], S["hy"][H], S["hd"][H], S["ht"][H]; root = tp(S["lx"][k], S["ly"][k], 0 * S["lx"][k]); eng = float(np.clip((t - 2.0) / .5, 0, 1)); bend = np.stack([hx + hd * np.cos(ht) * .42, hy + np.sin(ht) * .42, np.full(len(hx), 1.62)], 1) + np.stack([wob[k, 0] * .07, wob[k, 1] * .07, wob[k, 3] * .035], 1); ln = np.linalg.norm(root - bend, axis=1); mx = 1.1 * S["lh"][k] + 1.75 + .45 * wob[k, 2]; hold = np.clip((mx - ln) / .22, 0, 1) if t > 6.6 else np.ones(len(ln)); S["hold"] = hold; w = (eng * hold)[:, None, None]
    Q = P[k].copy(); s = np.abs(u - .5) * 2; crown = np.exp(-(s / .16) ** 2)[..., None]; leg = (1 - s)[..., None]; foot0, foot1 = P[k][:, :1], P[k][:, -1:]; foot = np.where((u < .5)[..., None], foot0, foot1); mid = bend[:, None]; dirx = np.stack([-np.sin(ht) * 0 + np.sin(a[k][:, 0]) * .0, np.cos(ht), 0 * ht], 1)[:, None]; over = mid + dirx * ((u - .5) * 2 * .55)[..., None] * (1 - leg * .0); line = foot + (over - foot) * np.minimum(1, leg * 1.18) ** .9; Q = Q * (1 - w) + line * w; back = (1 - hold)[:, None, None] * eng; Q = Q + back * np.stack([0 * u + 0 * hx[:, None], 0 * u + 0 * hx[:, None], .16 * np.sin(t * 60 + wob[k, :1] * 5) * arch * np.clip(1 - (ln - mx)[:, None] * .5, 0, 1)], -1); P[k] = Q; put(S["loops"], P)
    # hooks bend towards the pull
    pr = S["prof"]; n = len(S["hx"]); pull = np.zeros(n); d3 = np.zeros((n, 3)); np.add.at(d3, H, (root - bend) / np.maximum(ln, .01)[:, None] * (hold * eng * np.clip(ln - 1.3, 0, 1.6))[:, None]); cnt = np.maximum(1, np.bincount(H[hold > .5], minlength=n)); d3 = d3 / cnt[:, None] * .34; q = (pr[:, 1] / 1.86)[None, :, None] ** 1.8
    hz = pr[None, :, 1] * S["hs"][:, None]; ho = pr[None, :, 0]; press = float(np.clip((2.9 - 0) * 0, 0, 1)); G = np.stack([S["hx"][:, None] + S["hd"][:, None] * ho * np.cos(S["ht"])[:, None], S["hy"][:, None] + ho * np.sin(S["ht"])[:, None], hz], -1) + d3[:, None] * q * np.array([1, 1, .35]); put(S["hooks"], G)
    if t < 2.7: v = t / 2.7; c.at((lerp(-4., -3., v), lerp(-25, -22, io(v)), lerp(10., 8., io(v))), (0, 0, lerp(2.3, 1.5, io(v))), 29, focus=(0, -2.2, 1.7), fstop=.6)
    elif t < 6.6: v = io(seg(t, 2.7, 5.2)); c.at((lerp(-3., .2, v), lerp(-22, -11.5, v), lerp(8., 1.9, v)), (lerp(0, .35, v), 0, lerp(1.5, 1.32, v)), lerp(29, 25, v), focus=(.3, -2.6, 1.5), fstop=lerp(.6, .22, v))
    else:
        f = float(np.interp(t, [6.6, 7.4, 10.6, 11.6], [15.5, 11.5, -9.5, -16.])); x = max(min(f + 4.6, 7.), -5.); q = io(seg(t, 6.6, 7.7)); w_ = io(seg(t, 11.0, 12.6)); x = lerp(lerp(.35, x, q), 0, w_); c.at((x + lerp(0, -1.5, q), lerp(lerp(-11.5, -17., q), -23, w_), lerp(lerp(1.9, 4.2, q), 9., w_)), (x, 0, lerp(lerp(1.32, 2.5, q), 1., w_)), lerp(25, 29, q), focus=(x, -2.2, 1.7), fstop=lerp(.22, .45, q))
