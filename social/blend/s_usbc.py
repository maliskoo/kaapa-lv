"""Why USB-C fits either way up: in, out, turned over, in again; then the shell goes clear and the contacts show it. Unit: millimetres. y = plug axis, +y into the phone."""
from kit import *
import numpy as np
DUR = 15.2; SPP = 36; S = {}; TEAL = "#0f9a96"; IN = 6.2; OUT_ = -5.5; TIP = -1.95; PITCH = .5
POW, GND = (3, 8), (0, 11)
def clear(m, ior=1.45, tint=(.96, .985, 1.)):
    """gives a material a second, see-through state; returns the socket that blends: 0 solid, 1 clear"""
    n, l, b = nodes(m); o = [q for q in n if q.type == "OUTPUT_MATERIAL"][0]; tr, gl, fr, a, g, s, k = N(n, "BsdfTransparent"), N(n, "BsdfGlossy"), N(n, "Fresnel"), N(n, "MixShader"), N(n, "NewGeometry"), N(n, "Math"), N(n, "MixShader"); s.operation = "SUBTRACT"; s.use_clamp = True
    tr.inputs[0].default_value = (*tint, 1); gl.inputs["Roughness"].default_value = .06; fr.inputs[0].default_value = ior; l.new(fr.outputs[0], s.inputs[0]); l.new(g.outputs["Backfacing"], s.inputs[1]); l.new(s.outputs[0], a.inputs[0]); l.new(tr.outputs[0], a.inputs[1]); l.new(gl.outputs[0], a.inputs[2]); l.new(b.outputs[0], k.inputs[1]); l.new(a.outputs[0], k.inputs[2]); l.new(k.outputs[0], o.inputs[0]); k.inputs[0].default_value = 0; return k.inputs[0]
def along(me): me.transform(Matrix.Rotation(-math.pi / 2, 4, "X")); return me                   # a prism built along z now runs along y
def tubeform(w, h, r, w2, h2, r2, y0, y1, yb, lip=.12, n=20):
    """hollow rounded sleeve, open at y1, closed at yb inside"""
    def ring(b, w, h, r, y): return [b.verts.new((p[0], y, p[1])) for p in rrect(w, h, r, n)]
    def f(b):
        R = [ring(b, w, h, r, y0), ring(b, w, h, r, y1 - lip * 1.6), ring(b, w - lip * .6, h - lip * .6, r - lip * .3, y1 - lip * .5), ring(b, w - lip * 1.7, h - lip * 1.7, r - lip * .85, y1), ring(b, w2 + lip * .9, h2 + lip * .9, r2 + lip * .45, y1), ring(b, w2, h2, r2, y1 - lip * .7), ring(b, w2, h2, r2, yb)]; k = len(R[0])
        for A, B in zip(R, R[1:]):
            for i in range(k): b.faces.new((A[i], A[(i + 1) % k], B[(i + 1) % k], B[i]))
        b.faces.new(R[0][::-1]); b.faces.new(R[-1]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return bm_mesh("sleeve", f)
def blk(w, d, h, x=0, y=0, z=0, bev=.03, m=None, name="blk", par=None):
    me = box(w, d, h) if False else prism(rrect(w, d, min(w, d) * .08, 4), -h / 2, h / 2, name, bev, 2); o = obj(name, me, m, 40); o.location = (x, y, z)
    if par: o.parent = par
    return o
# contact spring: centre line (y, z) of the upper row; e = 1 when the tongue pushes it up
def line(e): 
    zc = lerp(.27, .455, e); P = np.array([(-6.2, .98), (-5.4, .97), (-4.6, .93), (-3.6, .93 + (zc - .93) * .36), (-2.8, .93 + (zc - .93) * .74), (-2.25, zc + .03), (TIP, zc), (-1.65, zc + .05), (-1.35, zc + .20), (-1.18, zc + .36)]); t = np.linspace(0, 1, 44); s = np.linspace(0, 1, len(P)); from numpy import interp
    q = np.stack([interp(t, s, P[:, k]) for k in (0, 1)], 1); k = np.array([1, 2, 3, 2, 1.]) / 9; pad = np.pad(q, ((2, 2), (0, 0)), "edge"); q[1:-1] = np.stack([np.convolve(pad[:, j], k, "valid") for j in (0, 1)], 1)[1:-1]; return q
def strips(e, idx, sides=(1, -1), w=.27, th=.12):
    q = line(e); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nrm = np.stack([-d[:, 1], d[:, 0]], 1); V = []
    for s in sides:
        for i in idx:
            x = (i - 5.5) * PITCH
            for dx, dn in ((-.5, -.5), (-.34, -.5), (.34, -.5), (.5, -.5), (.5, .5), (-.5, .5)):
                p = q + nrm * (dn * th + (.02 if abs(dx) == .5 and dn < 0 else 0)); V.append(np.stack([np.full(len(q), x + dx * w), p[:, 0], s * p[:, 1]], 1))
    A = np.array(V).reshape(len(sides) * len(idx), 6, len(q), 3).transpose(0, 2, 1, 3); return A
def stripmesh(name, m, idx):
    A = strips(0, idx); k, n, c, _ = A.shape; F = np.concatenate([lattice(n, c) + i * n * c for i in range(k)]); caps = np.array([[i * n * c + b * c + j for j in js] for i in range(k) for b in (0, n - 1) for js in ((0, 1, 2, 5), (2, 3, 4, 5))]); o = fast(A.reshape(-1, 3), np.concatenate([F, caps]), name, m, False); return o
def wire(m, colr):
    """gold that can take a tint, and light that runs along +y"""
    n, l, b = nodes(m); c = N(n, "NewGeometry"); sp = N(n, "SeparateXYZ"); l.new(c.outputs["Position"], sp.inputs[0]); a = N(n, "Math"); a.operation = "SUBTRACT"; l.new(sp.outputs[1], a.inputs[0]); md = N(n, "Math"); md.operation = "PINGPONG"; md.inputs[1].default_value = 1.15; l.new(a.outputs[0], md.inputs[0]); mr = N(n, "MapRange"); mr.interpolation_type = "SMOOTHSTEP"; mr.inputs[1].default_value = .55; mr.inputs[2].default_value = 1.1; l.new(md.outputs[0], mr.inputs[0]); g = N(n, "Math"); g.operation = "MULTIPLY"; l.new(mr.outputs[0], g.inputs[0]); g.inputs[1].default_value = 0
    b.inputs["Emission Color"].default_value = (*hexc(colr), 1); l.new(g.outputs[0], b.inputs["Emission Strength"]); return dict(b=b, t=a.inputs[1], k=g.inputs[1], base=tuple(b.inputs["Base Color"].default_value)[:3], c=hexc(colr))
def tint(w, k, met=.66): w["b"].inputs["Base Color"].default_value = (*(lerp(p, q, k) for p, q in zip(w["base"], w["c"])), 1); w["b"].inputs["Metallic"].default_value = lerp(met, .0, k); w["b"].inputs["Roughness"].default_value = lerp(.27, .32, k)
def scene():
    bpy.context.scene.cycles.transparent_max_bounces = 40; vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .62, rot=2.6, tint=(1., .99, .97), bg=hexc(TEAL))
    steel = grime(mat("steel", (.78, .79, .81), .30, .62), 6., .05); alu = grime(mat("alu", (.70, .72, .76), .32, 1.), .25, .04); white = mat("white", (.86, .86, .84), .42, 0, Subsurface_Weight=.12, Subsurface_Radius=(1, .9, .8), Subsurface_Scale=.6); blackp = mat("blackp", "#141519", .48); cable = mat("cable", (.84, .84, .82), .5, 0, Subsurface_Weight=.1, Subsurface_Scale=.5); coral = mat("coral", "#ff4a2b", .4); gl = mat("screen", "#05070b", .06, 0, Coat_Weight=1., Coat_Roughness=.02); hole = mat("hole", "#050506", .8); tong = mat("tong", "#1b1d22", .42); shellp = grime(mat("portshell", (.62, .63, .66), .28, 1.), 6., .05)
    G = (1., .66, .24); gold, gp, gg = (mat(n_, G, .27, .66) for n_ in ("gold", "goldp", "goldg")); S["w"] = [wire(gp, "#ff3b1f"), wire(gg, "#2f6bff")]; S["kshell"] = clear(steel, 1.9); S["kalu"] = clear(alu, 1.25); S["kgl"] = clear(gl, 1.2); S["kport"] = clear(shellp, 1.6)
    T = S["T"] = link(D.objects.new("T", None)); R = S["R"] = link(D.objects.new("R", None)); R.parent = T
    # plug
    o = obj("shell", tubeform(8.25, 2.40, 1.18, 7.62, 1.80, .88, -6.8, 0, -6.3), steel, 40); o.parent = R
    hs = obj("housing", along(prism(rrect(11.0, 5.2, 2.3, 20), 0, 19.5, "hs", .55, 6)), white, 50); hs.location.y = -26.2; hs.parent = R; blk(7.4, .5, 1.72, 0, -6.05, 0, .05, blackp, "root", R)
    mk = obj("mark", lathe([(0, .04), (.95, .04), (1.05, .0), (1.05, -.2), (0, -.2)], 64), coral, 40); mk.location = (0, -12.2, 2.6); mk.parent = R
    rel = obj("relief", lathe([(0, 0), (2.35, 0), (2.35, .5), (2.15, 1.0), (2.05, 6.5), (1.95, 7.2), (1.6, 7.4)], 64), white, 40); rel.rotation_euler = (math.pi / 2, 0, 0); rel.location.y = -26.; rel.parent = T
    c = tube(spline([(0, -28, 0), (0, -34, -.1), (.2, -42, -1.0), (1.2, -54, -2.2), (4.5, -72, -2.4), (9, -96, -2.4), (12, -130, -2.4)], 20), 1.62, "cable", m=cable, res=12); c.parent = T
    rest = [i for i in range(12) if i not in POW + GND]; S["st"] = [(stripmesh("c" + n_, m, ix), ix) for n_, m, ix in (("a", gold, rest), ("p", gp, POW), ("g", gg, GND))]
    for o, _ in S["st"]: o.parent = R
    # phone: frame, screen, port with its tongue
    P = S["phone"] = []; W, H, Th = 73., 152., 8.4
    body = prism(rrect(W, H, 11, 28), -Th / 2, Th / 2, "body", 2.2, 8); body.transform(Matrix.Translation((0, H / 2, 0))); fr = obj("frame", body, alu, 50); cuts = [along(prism(rrect(8.95, 3.15, 1.55, 16), -5, 8.2, "x", 0))]
    for sx in (-1, 1):
        for i in range(5): q = lathe([(0, -5), (.75, -5), (.75, 3), (0, 3)], 32); q.transform(Matrix.Translation((sx * (12 + i * 2.6), 0, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "X")); cuts.append(q)
    xs = [obj("x", c_) for c_ in cuts]; bpy.context.view_layer.update(); mods(fr, *[("BOOLEAN", {"object": x, "operation": "DIFFERENCE", "solver": "EXACT"}) for x in xs]); [D.objects.remove(x) for x in xs]; shade(fr, 40); fr.data.materials.clear(); fr.data.materials.append(alu); P.append(fr)
    sc = prism(rrect(W - 3.6, H - 3.6, 9.4, 28), 0, .25, "scr", .12, 3); sc.transform(Matrix.Translation((0, H / 2, Th / 2 - .06))); P.append(obj("scr", sc, gl, 50)); S["scr"] = P[-1]
    ps = obj("portshell", tubeform(8.9, 3.1, 1.5, 8.36, 2.58, 1.24, 8.2, .25, 8.0), shellp, 40); ps.data.transform(Matrix.Identity(4)); P.append(ps)
    tg = obj("tongue", along(prism(rrect(6.7, .68, .16, 6), .95, 8.1, "t", .10, 3)), tong, 40); P.append(tg); S["pads"] = []
    for n_, m, ix in (("a", gold, rest), ("p", gp, POW), ("g", gg, GND)):
        V, F = [], []
        for s in (1, -1):
            for i in ix:
                x = (i - 5.5) * PITCH; k = len(V) * 8; z0, z1 = .33 * s, .385 * s; V.append([(x + a * .14, y, z) for z in (z0, z1) for a, y in ((-1, 1.75), (1, 1.75), (1, 8.4), (-1, 8.4))]); F += [[k + q for q in f] for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
        P.append(fast(np.array(V), F, "pad" + n_, m, False)); bpy.context.view_layer.objects.active = P[-1]; bm = bmesh.new(); bm.from_mesh(P[-1].data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(P[-1].data); bm.free()
    # what is on the screen: a battery that fills
    on = S["on"] = mat("on", (0, 0, 0), .4, 0, Emission_Color=hexc("#38e07b"), Emission_Strength=0.); wh = S["wh"] = mat("wh", (0, 0, 0), .4, 0, Emission_Color=(1, 1, 1), Emission_Strength=0.); z = Th / 2 + .20; bw, bh, by = 19., 34., 41.
    ring = obj("ring", prism(rrect(bw, bh, 4.6, 16), 0, .02, "ring", 0), wh); inn = obj("x", prism(rrect(bw - 2.2, bh - 2.2, 3.6, 16), -1, 1, "x", 0)); bpy.context.view_layer.update(); mods(ring, ("BOOLEAN", {"object": inn, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(inn); ring.location = (0, by, z); cap = obj("cap", prism(rrect(7.4, 2.0, .8, 8), 0, .02, "cap", 0), wh); cap.location = (0, by + bh / 2 + 1.7, z); S["fill"] = (obj("fill", grid(2, 26, "fill"), on), bw - 4.4, bh - 4.4, by, z)
    bolt = [(1.3, 7.2), (-4.4, -1.2), (-.5, -1.2), (-1.3, -7.2), (4.4, 1.2), (.5, 1.2)]; bo = obj("bolt", prism(bolt, 0, .02, "bolt", 0), wh); bo.location = (0, by, z + .05); P += [ring, cap, S["fill"][0], bo]; S["ui"] = [ring, cap, S["fill"][0], bo]
    fl = mat("floor", TEAL, .75); f = S["floor"] = obj("floor", box(900, 900, 1), fl); f.location.z = -Th / 2 - .55
    S["L"] = [area((-46, 10, 62), (0, 0, 0), 34, 62000, (1, .97, .93)), area((60, -30, 40), (0, 0, 0), 40, 26000, (.90, .96, 1)), area((10, 90, 46), (0, 10, 0), 30, 24000, (1, 1, 1))]; S["L"][2].visible_glossy = False
    S["cam"] = Cam(30)
# plug position and turn over time
def pos(t): return keys(t, (.45, OUT_), (1.0, IN), (2.15, IN), (2.55, OUT_), (3.05, OUT_), (3.55, IN), (4.3, IN), (4.301, 0.), (7.4, 0.), (7.401, -4.2), (7.75, -4.2), (8.75, IN), (9.75, IN), (10.35, -4.2), (10.95, -4.2), (11.75, IN), (14.35, IN), (14.8, OUT_))
def turn(t): return math.pi * (keys(t, (2.5, 0.), (3.1, 1.)) if t < 4.3 else keys(t, (5.95, 0.), (6.95, 1.)) if t < 7.4 else keys(t, (10.3, 0.), (11.0, 1.)) if t < 12.9 else keys(t, (14.75, 0.), (14.751, 0.)))
def level(t): return keys(t, (1.1, .22), (2.2, .34), (3.6, .34), (4.3, .42), (12.8, .82), (14.2, 1.))
def power(t): return max(seg(t, 1.06, 1.16) * (1 - seg(t, 2.16, 2.3)), seg(t, 3.6, 3.7) * (1 - seg(t, 4.3, 4.301)), seg(t, 12.89, 12.9) * (1 - seg(t, 14.38, 14.55)))
def shot(t): return 0 if t < 4.3 else 1 if t < 7.4 else 2 if t < 12.9 else 3
def frame(t):
    sh = shot(t); d = pos(t); S["T"].location = (0, d, 0); S["R"].rotation_euler = (0, turn(t), 0); e = io(seg(d - 1.75, 1.0, 1.75)) if sh != 1 else 0.
    if sh == 0 or sh == 3:                       # a small give when it seats
        S["T"].location.y += -.12 * math.exp(-max(0, t - 1.0) * 14) * math.sin(max(0, t - 1.0) * 60) * (1.0 < t < 1.6)
    for o, ix in S["st"]: setv(o.data, strips(e, ix).reshape(-1, 3))
    k = io(seg(t, 4.75, 5.35)) if sh == 1 else 1. if sh == 2 else 0.; S["kshell"].default_value = k * .97; S["kport"].default_value = k * .97; S["kalu"].default_value = k; S["kgl"].default_value = k
    tn = io(seg(t, 5.35, 5.8)) if sh == 1 else 1. if sh == 2 else 0.
    fl = max(seg(t, 8.8, 8.95) * (1 - seg(t, 9.72, 9.8)), seg(t, 11.8, 11.95)) if sh == 2 else 0.
    for w in S["w"]: tint(w, tn); w["t"].default_value = 7. * t; w["k"].default_value = fl * 3.2 + (.25 * tn)
    S["w"][1]["t"].default_value = -7. * t        # the way back
    for o in S["phone"]: o.hide_render = sh == 1
    for o in S["ui"]: o.hide_render = sh in (1, 2)
    S["scr"].hide_render = sh in (1, 2); S["floor"].hide_render = sh in (1, 2)
    p = power(t); S["wh"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .05 + 1.3 * p; S["on"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.25 * p
    o, w, h, by, z = S["fill"]; q = level(t); y0 = by - h / 2; ys = np.concatenate([1.6 * (1 - np.cos(np.linspace(0, np.pi / 2, 12))), h * q - 1.6 * (1 - np.sin(np.linspace(0, np.pi / 2, 14)))]); ins = 1.6 - np.sqrt(np.clip(1.6 ** 2 - np.clip(np.maximum(1.6 - ys, ys - h * q + 1.6), 0, 1.6) ** 2, 0, None)); setv(o.data, np.array([(sg * (w / 2 - i_), y0 + y_, z) for y_, i_ in zip(ys, ins) for sg in (-1, 1)]))
    c = S["cam"]
    if sh == 0: u = io(seg(t, 0, 4.3)); c.at((lerp(-13, -8, u), lerp(-58, -53, u), lerp(70, 67, u)), (0, lerp(12, 12.5, u), 0), 42, focus=(0, -3, 1), fstop=3.4)
    elif sh == 3: u = io(seg(t, 12.9, 15.2)); c.at((lerp(-4, -13, u), lerp(-49, -58, u), lerp(64, 70, u)), (0, lerp(14, 12, u), 0), 42, focus=(0, lerp(4, -3, u), 1), fstop=3.4)
    elif sh == 1: u = io(seg(t, 4.3, 5.9)); c.at((lerp(-17, -3.6, u), lerp(27, 25., u), lerp(17, 7.4, u)), (0, lerp(-6, -2.4, u), -.4), 37, focus=(0, lerp(-3, -1.4, u), 0), fstop=2.8, up="Y")
    else: u = seg(t, 7.4, 12.9); c.at((lerp(-6.5, -3.5, u), lerp(-16., -14., u), lerp(20.5, 22, u)), (.35, lerp(1.2, 2., u), 0), 48, focus=(-1.6, 1.5, .4), fstop=4.)
