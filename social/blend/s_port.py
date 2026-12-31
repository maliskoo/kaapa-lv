"""A phone that will not charge: the plug stops short, pocket fluff is packed at the bottom of the socket, a wooden toothpick hooks it out, the plug goes home. Phone, plug and socket come from s_usbc. Unit: millimetres, y = plug axis, +y into the phone."""
from kit import *
import numpy as np
import s_usbc as U
from s_velvet import hairs, move
from s_pills import yarnmat
DUR = 13.0; SPP = 38; SHUTTER = .4; S = {}; CUTS = (0., 3.7, 9.6); TAU = 2 * math.pi; BG = "#e6a08c"; SHORT = U.IN - 2.35
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def plug(t):
    if t < CUTS[1]: return keys(t, (.35, U.OUT_), (.95, SHORT), (1.25, SHORT), (1.6, SHORT - 3.2), (1.75, SHORT - 3.2), (2.1, SHORT), (2.5, SHORT), (2.95, U.OUT_)) + .22 * math.exp(-((t - 1.02) / .07) ** 2) * 0
    return keys(t, (9.9, U.OUT_ - 4.), (10.65, U.IN))
def scene():
    U.scene(); W = U.S; rng = np.random.default_rng(8); bg = hexc(BG); world("studio", .55, rot=2.6, tint=(1., .985, .97), bg=bg)
    fm = W["floor"].data.materials[0]; b = fm.node_tree.nodes.get("Principled BSDF")
    for n_ in fm.node_tree.nodes:
        for i in n_.inputs:
            if i.type == "RGBA" and not i.is_linked and i.name in ("Base Color", "Emission Color", "Color"): i.default_value = (*bg, 1)
    for o in [o for o in D.objects if o.name.startswith("mark")]: D.objects.remove(o)
    lg = decal("logo", lambda u, v: ((u - .5) * 7.8, -14.6 + (v - .5) * 7.8 / 3.94, 2.612 + 0 * u), (.86, .13, .07), .4, 0, 40, 12, W["R"]); S["lg"] = lg
    # pocket fluff: short threads of many colours, felted into the bottom of the socket, above and below the tongue
    cols = [(.17, .23, .34), (.40, .40, .41), (.13, .13, .15), (.58, .54, .48)]; S["cl"] = []
    for c_ in range(2):
        up = 1 - 2 * c_; n = 3000; k = 12; s = np.linspace(-.5, .5, k)[None]; cx, cy, cz = rng.uniform(-3.75, 3.75, n), 7.75 - 4.3 * rng.random(n) ** 1.5, up * rng.uniform(.42, 1.22, n); an = rng.uniform(0, TAU, n); L = rng.uniform(.7, 2.6, n); w = rng.uniform(2.5, 9., (n, 3)); ph = rng.uniform(0, TAU, (n, 3)); cu = rng.normal(0, 1, (n, 3)); X = cx[:, None] + L[:, None] * s * np.cos(an)[:, None] + .16 * np.sin(w[:, 0:1] * s + ph[:, 0:1]); Y = cy[:, None] + L[:, None] * s * np.sin(an)[:, None] * .7 + .16 * np.sin(w[:, 1:2] * s + ph[:, 1:2]); Z = cz[:, None] + .12 * np.sin(w[:, 2:3] * s + ph[:, 2:3]); X = np.clip(X, -4.02, 4.02); Y = np.clip(Y, None, 7.95); P = np.stack([X, Y, Z], -1); g = rng.random(n); lag = rng.random(n)
        for q, col in enumerate(cols): i = np.where((g * 4).astype(int) == q)[0]; o = hairs(f"lint{c_}{q}", P[i], .020, .014, yarnmat(f"lint{q}", col, .25)); S["cl"].append((o, P[i], lag[i], cx[i], c_))
    # the toothpick
    wd = mat("birch", (.80, .60, .37), .62); nn, l, b = nodes(wd); c = N(nn, "TexCoord"); mp = N(nn, "Mapping"); mp.inputs["Scale"].default_value = (5., 5., .35); l.new(c.outputs["Object"], mp.inputs[0]); q = N(nn, "TexNoise"); q.inputs["Scale"].default_value = 1.4; q.inputs["Detail"].default_value = 7; l.new(mp.outputs[0], q.inputs["Vector"]); r = N(nn, "MapRange"); r.inputs[1].default_value = .35; r.inputs[2].default_value = .65; r.inputs[3].default_value = .76; r.inputs[4].default_value = 1.18; l.new(q.outputs[0], r.inputs[0]); hs = N(nn, "HueSaturation"); hs.inputs["Color"].default_value = (.80, .60, .37, 1); l.new(r.outputs[0], hs.inputs["Value"]); l.new(hs.outputs[0], b.inputs["Base Color"]); B = N(nn, "Bump"); B.inputs["Strength"].default_value = .3; B.inputs["Distance"].default_value = .05; l.new(q.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    S["pick"] = obj("pick", lathe([(0, 0), (.10, .02), (.17, .12), (.24, 1.2), (.36, 5.), (.62, 10.), (.92, 15.), (1.05, 19.), (1.05, 68.), (0, 68.)], 60), wd, 40); S["cam"] = W["cam"]
def tip(t):
    """point of the pick for its two visits: above the tongue, then below"""
    a = keys(t, (3.9, (-6.5, -16., 5.5)), (4.55, (-3.3, -2.5, 1.2)), (5.0, (-3.3, 7.1, .86)), (5.65, (1.6, 7.2, .86)), (6.35, (1.2, -8., 2.4)), (6.75, (5.5, -20., 6.)))
    if t < 6.76: return np.array(a), 0
    return np.array(keys(t, (6.85, (7., -18., -3.)), (7.35, (3.4, -2.5, -1.1)), (7.7, (3.4, 7.1, -.86)), (8.3, (-1.6, 7.2, -.86)), (8.95, (-1.4, -8., -1.6)), (9.35, (-6., -22., 1.))),), 1
GRAB, OUTB = (5.0, 7.7), (5.70, 8.35)
def frame(t):
    W = U.S; k = 0 if t < CUTS[1] else 1 if t < CUTS[2] else 2; d = plug(t); W["T"].location = (0, d, 0); W["R"].rotation_euler = (0, 0, 0); e = io(seg(d - 1.75, 1.0, 1.75))
    if k == 0:
        for b in (.97, 2.12): W["T"].location.y += -.16 * math.exp(-max(0, t - b) * 13) * math.sin(max(0, t - b) * 60) * (b < t < b + .5)
    if k == 2: W["T"].location.y += -.12 * math.exp(-max(0, t - 10.65) * 14) * math.sin(max(0, t - 10.65) * 60) * (10.65 < t < 11.2)
    for o, ix in W["st"]: setv(o.data, U.strips(e, ix).reshape(-1, 3))
    x = 1. if k == 1 else 0.; W["kshell"].default_value = 0.; W["kport"].default_value = .97 * x; W["kalu"].default_value = x; W["kgl"].default_value = x
    for w in W["w"]: U.tint(w, 0.); w["k"].default_value = 0.
    for o in W["ui"]: o.hide_render = k == 1
    W["scr"].hide_render = k == 1; W["floor"].hide_render = k == 1
    for o in W["T"].children_recursive: o.hide_render = k == 1
    p = seg(t, 10.75, 10.9) if k == 2 else 0.; W["wh"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .05 + 1.3 * p; W["on"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.25 * p
    o, w, h, by, z = W["fill"]; q = keys(t, (10.9, .07), (12.9, .30)); y0 = by - h / 2; ys = np.concatenate([1.6 * (1 - np.cos(np.linspace(0, np.pi / 2, 12))), h * q - 1.6 * (1 - np.sin(np.linspace(0, np.pi / 2, 14)))]); ins = 1.6 - np.sqrt(np.clip(1.6 ** 2 - np.clip(np.maximum(1.6 - ys, ys - h * q + 1.6), 0, 1.6) ** 2, 0, None)); setv(o.data, np.array([(sg * (w / 2 - i_), y0 + y_, z) for y_, i_ in zip(ys, ins) for sg in (-1, 1)]))
    # the pick and what sticks to it
    P, vis = tip(t); K = S["pick"]; K.hide_render = k != 1; dr = Vector((.10 - .06 * P[0] * .2, -1., .17 if vis == 0 else .02)).normalized(); K.location = P; K.rotation_euler = dr.to_track_quat("Z", "Y").to_euler()
    for o, V, lag, cx, c_ in S["cl"]:
        o.hide_render = k == 2 or (k == 1 and t > (6.72, 9.33)[c_]); a, b = GRAB[c_], OUTB[c_]
        if k != 1 or t < a: move(o, V); continue
        T, _ = tip(min(t, (6.75, 9.35)[c_])); T0 = tip(b)[0]; sw = np.array(tip(min(t, b))[0]); s0 = np.array(tip(a)[0]); front = sw[0]; dirx = 1 if tip(b)[0][0] > s0[0] else -1
        # swept together in front of the pick while it goes across
        reach = (front + dirx * 1.1); dx = np.where((cx - reach) * dirx < 0, (reach - cx) * .80 * ss((t - a) / .2), 0.); Q = V.copy(); Q[..., 0] += dx[:, None]; Q[..., 1] += (lag[:, None] - .5) * .5 * np.minimum(1, np.abs(dx[:, None]) / 3)
        if t > b:
            off = T - T0; g = ss((t - b) / .12); out_ = float(ss((-T[1] + 1.) / 6.)); cen = np.array([T0[0] + dirx * .6, 6.4, T0[2]]); R = Q - cen; sc = 1 + .75 * out_; rr = np.hypot(R[..., 0] / 2.6, R[..., 1] / 2.6); R = R * (1 - (.42 * g * out_ * np.clip(rr, 0, 1.4) / 1.4))[..., None]; Q = cen + R * [1 - .10 * g, 1 - .12 * g * out_, 1 + 2.6 * out_] + off * g; Q[..., 1] -= (lag[:, None] - .3) * 1.6 * g * (1 - .4 * out_)
        move(o, Q)
    c = S["cam"]
    if k == 0: z_ = io(cl(t / 3.7)); c.at((-13 + 4 * z_, -60 + 5 * z_, 70 - 3 * z_), (0, 11.5 + .5 * z_, 0), 42, focus=(0, -3, 1), fstop=3.4)
    elif k == 2: z_ = io(cl((t - 9.6) / 3.2)); c.at((-6 - 6 * z_, -52 - 6 * z_, 66 + 4 * z_), (0, 13 - 1. * z_, 0), 42, focus=(0, 1, 1), fstop=3.4)
    else: u = cl((t - 3.7) / 5.9); c.at((-7. + 4. * u, -17.5 + 1. * u, 18.5 + 1.5 * u), (.2, 1.4, 0), 47, focus=(-.5, 3.4, .5), fstop=3.6)
