"""Why a thin heel carries a person: plastic alone snaps, a steel tube inside holds. A pump cut along y = 0 in a testing press. Unit 1 cm; back of the heel x = 0, toe x = 25, floor z = 0, the half y >= 0 stays."""
from kit import *
import numpy as np
from s_pleat import smooth
DUR = 13.6; SPP = 36; SHUTTER = .4; S = {}; CUTS = (0., 3.7); BG = "#f4c955"; SNAP = 2.05
SOLE = np.array(spline([(-.05, 0, 9.75), (.6, 0, 9.95), (2.2, 0, 9.80), (4.6, 0, 9.0), (7.4, 0, 7.05), (10.2, 0, 4.55), (12.8, 0, 2.35), (15.2, 0, .85), (17.2, 0, .24), (19., 0, .16), (21.4, 0, .34), (23.6, 0, .80), (25.2, 0, 1.36)], 12))[:, (0, 2)]
AL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(SOLE, axis=0), axis=1))]; NS = 170; st = np.linspace(0, 1, NS); sa = AL[-1] * (.5 - .5 * np.cos(np.pi * st) if False else st); sa = AL[-1] * np.where(st < .5, .5 * (2 * st) ** 1.5, 1 - .5 * (2 - 2 * st) ** 1.5); XT = 14.6; sa = np.unique(np.round(np.r_[sa, np.interp(XT - 1.6 * np.linspace(0, 1, 26) ** 2, SOLE[:, 0], AL)], 5)); NS = len(sa)
_g = np.linspace(0, AL[-1], 1200); _k = np.hanning(141); _k /= _k.sum(); _sm = lambda v: np.convolve(np.pad(np.interp(_g, AL, np.gradient(v, AL)), 70, "edge"), _k, "valid")
PX, PZ = np.interp(sa, AL, SOLE[:, 0]), np.interp(sa, AL, SOLE[:, 1]); TX_, TZ_ = np.interp(sa, _g, _sm(SOLE[:, 0])), np.interp(sa, _g, _sm(SOLE[:, 1])); q_ = np.hypot(TX_, TZ_); NX_, NZ_ = -TZ_ / q_, TX_ / q_; m_ = np.clip((8.5 - PX) / 6.5, 0, 1); m_ = m_ * m_ * (3 - 2 * m_); NX_, NZ_ = NX_ * (1 - m_) + .015 * m_, NZ_ * (1 - m_) + m_; q_ = np.hypot(NX_, NZ_); NX_, NZ_ = NX_ / q_, NZ_ / q_
I = lambda x, P: np.interp(x, [p[0] for p in P], [p[1] for p in P])
def soft(P, k=9):
    """smooth curve through (x, value), as a function of x"""
    C = np.array(spline([(a, 0, b) for a, b in P], 24)); return lambda x: np.interp(x, C[:, 0], C[:, 2])
_w = soft([(1.2, 1.98), (2.4, 2.42), (4.6, 2.50), (7.5, 2.22), (10.5, 2.25), (13.5, 2.95), (16.5, 3.62), (18.6, 3.62), (20.8, 3.0), (22.8, 2.02), (24.3, 1.18)])
def wid(x): b = np.clip((x + .05) / 1.35, 0, 1); f = np.clip((25.2 - x) / 1.3, 0, 1); return _w(np.clip(x, 1.2, 24.3)) * np.sqrt(1 - (1 - b) ** 2.2) * np.sqrt(1 - (1 - f) ** 2.0)
HH = soft([(-1, 6.5), (3, 6.4), (7, 5.9), (10, 5.3), (13, 4.5), (15.5, 3.75), (18, 3.05), (20.5, 2.35), (23, 1.68), (24.4, 1.16), (25.0, .66), (25.3, .2)]); EX = soft([(-1, 5.), (4, 4.4), (9, 3.2), (13, 2.35), (16, 2.05), (26, 2.0)])
CC = soft([(0, 0), (.45, .25), (.9, .48), (1.3, .66), (1.8, .81), (2.4, .905), (3.0, .925), (3.5, .90), (4.0, .84)])
SEAT = lambda x: np.interp(x, SOLE[:, 0], SOLE[:, 1])
def solid4(name, rows, m, ang=40, parent=None, close=False):
    """a bar with a ring of points per station (stations, ring, 3), ends closed"""
    n, k = rows.shape[:2]; F = [lattice(n, k)]; V = rows.reshape(-1, 3); c0, c1 = len(V), len(V) + 1; V = np.concatenate([V, rows[0].mean(0)[None], rows[-1].mean(0)[None]]); j = np.arange(k); jj = (j + 1) % k; o = fast(V, np.concatenate([F[0], np.stack([np.full(k, c0), jj, j, j], -1)[:0]]), name, m); b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table()
    for base in (0, (n - 1) * k):
        try: b.faces.new([b.verts[base + i] for i in range(k)])
        except Exception: pass
    bmesh.ops.delete(b, geom=[b.verts[c0], b.verts[c1]], context="VERTS"); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); shade(o, ang)
    if parent: o.parent = parent
    return o
def layer(name, d0, d1, k, m, x0=-9., x1=99., w=None):
    i = (PX >= x0) & (PX <= x1); a = (wid(PX[i]) * k if w is None else np.minimum(w, wid(PX[i]) * k)) + .001; r = []; f = np.linspace(0, 1, 7)
    for d, q in [(d1, v) for v in f] + [(d0, v) for v in f[::-1]]: r.append(np.stack([PX[i] + NX_[i] * d, a * q, PZ[i] + NZ_[i] * d], -1))
    return np.stack(r, 1), name, m
def upper(off, base=.20):
    """the skin of the shoe: stations x wall points"""
    dx = off * (1 - 2 * (PX + .05) / 25.25)
    a = np.maximum(wid(PX) - off, 1e-3); H = HH(PX) - off * .9; n = EX(PX); c = np.where(PX < XT, CC(np.sqrt(np.clip(XT - PX, 0, None))), 0.); po = np.arccos(np.clip(c, 0, 1) ** (n / 2)); u = np.linspace(0, 1, 44); ps = po[:, None] * u[None] ** .9; y = a[:, None] * np.cos(ps) ** (2 / n[:, None]); h = H[:, None] * np.sin(ps) ** (2 / n[:, None]); y = np.where((PX[:, None] >= XT) & (u[None] > .999), 0., y); y = y - .045 * np.clip(h / 5, 0, 1) ** 2 * y; h = h + base; return np.stack([PX[:, None] + dx[:, None] + NX_[:, None] * h + .055 * np.clip(3.2 - PX[:, None], 0, 3.2) * np.clip(h / 5.5, 0, 1.2) ** 1.6 * 2.2, y, PZ[:, None] + NZ_[:, None] * h], -1)
XB, XF, LY = soft([(-1, 1.52), (0, 1.52), (2, 1.46), (4, 1.26), (6, .90), (8, .40), (9.6, .06), (11, .0)]), soft([(-1, 2.44), (0, 2.44), (2, 2.46), (4, 2.58), (6, 2.98), (7.4, 3.65), (8.6, 4.7), (9.6, 5.7), (11, 6.4)]), soft([(-1, .45), (0, .45), (2, .46), (4, .57), (6, .92), (7.5, 1.45), (8.6, 1.88), (9.6, 2.2), (11, 2.4)])
TC = lambda z: 1.98 + .045 * (z - 1)                                # middle of the steel tube at height z
def heel(name, lo, hi, mo, mi, chan=False, caps=(False, False), nz=70):
    """half a heel between two surfaces lo(x, y), hi(x, y): outside skin, cut face, rough ends"""
    ph = np.linspace(0, math.pi, 41); v = np.linspace(0, 1, nz)[:, None]; z = np.repeat(v * 9.6, 41, 1)
    for _ in range(12): xb, xf, ly = XB(z), XF(z), LY(z); x = (xb + xf) / 2 - (xf - xb) / 2 * np.cos(ph); y = ly * np.sin(ph) ** .92; z = lo(x, y) + (hi(x, y) - lo(x, y)) * v
    o = [fast(np.stack([x, y, z], -1).reshape(-1, 3), lattice(nz, 41, False), name, mo)]; shade(o[0], 180); md = o[0].modifiers.new("s", "SOLIDIFY"); md.thickness = .075; md.offset = -1.
    r = .205; xl, xr = x[:, 0], x[:, -1]; cx = TC(np.linspace(0, 9, nz)); w = np.linspace(0, 1, 12); a = np.linspace(math.pi, 0, 15); rows = []
    for i in range(nz):
        zc = lo(cx[i], 0) + (hi(cx[i], 0) - lo(cx[i], 0)) * v[i, 0]; c = TC(zc)
        if chan: X = np.r_[xl[i] + .07 + (c - r - xl[i] - .07) * w, c + r * np.cos(a), c + r + (xr[i] - .07 - c - r) * w]; Y = np.r_[0 * w, r * np.sin(a), 0 * w]
        else: X = np.r_[xl[i] + .07 + (c - r - xl[i] - .07) * w, c + r * np.cos(a), c + r + (xr[i] - .07 - c - r) * w]; Y = 0 * X
        rows.append(np.stack([X, Y - .002, lo(X, 0 * X) + (hi(X, 0 * X) - lo(X, 0 * X)) * v[i, 0]], -1))
    o.append(fast(np.array(rows).reshape(-1, 3), lattice(nz, len(rows[0]), False), name + "cut", mi)); shade(o[1], 50)
    for on, i, f in ((caps[0], 0, lo), (caps[1], -1, hi)):
        if on: t = np.linspace(1, 0, 16)[:, None]; cx_, X, Y = (x[i, 0] + x[i, -1]) / 2, None, None; X = cx_ + (x[i] - cx_) * t; Y = y[i] * t; q = fast(np.stack([X, Y, f(X, Y)], -1).reshape(-1, 3), lattice(16, 41, False), name + "cap", mi); shade(q, 40); o.append(q)
    return o
def jag(x, y): return 4.35 + .42 * (x - 2.) + .16 * np.sin(9 * x + 5 * y) + .10 * np.sin(23 * x - 14 * y + 1.) + .06 * np.sin(41 * x + 37 * y)
def whole(objs, name):
    """both halves joined without a seam"""
    out = []
    for o in objs:
        me = o.data.copy(); b = bmesh.new(); b.from_mesh(me); g = bmesh.ops.duplicate(b, geom=b.verts[:] + b.edges[:] + b.faces[:]); vs = [v for v in g["geom"] if isinstance(v, bmesh.types.BMVert)]; [setattr(v.co, "y", -v.co.y) for v in vs]; bmesh.ops.reverse_faces(b, faces=[f for f in g["geom"] if isinstance(f, bmesh.types.BMFace)]); bmesh.ops.remove_doubles(b, verts=[v for v in b.verts if abs(v.co.y) < .02], dist=.012); dead = [f for f in b.faces if all(abs(v.co.y) < .02 for v in f.verts)]; bmesh.ops.delete(b, geom=dead, context="FACES"); b.to_mesh(me); b.free(); q = obj(name, me, None); [q.modifiers.new(m.name, m.type) for m in ()]
        if any(m.type == "SOLIDIFY" for m in o.modifiers): pass
        shade(q, 60 if "skin" not in o.name and "wrap" not in o.name else 180); out.append(q)
    return out
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bg = hexc(BG); world("studio", .55, rot=2.3, tint=(1., .98, .95), bg=bg)
    pat = mat("patent", (.115, .012, .085), .26, 0, Coat_Weight=1., Coat_Roughness=.04, Specular_IOR_Level=.5); lin = grime(mat("lining", (.66, .47, .33), .62, 0, Sheen_Weight=.15), 1.6, .08, .12); sole = grime(mat("sole", (.30, .165, .085), .50, 0), 1.2, .1, .1); brd = grime(mat("board", (.50, .47, .43), .8), 3., .08, .25); steel = mat("steel", (.72, .74, .77), .22, 1.); pla = mat("plastic", (.70, .675, .63), .42, 0, Subsurface_Weight=.25, Subsurface_Scale=.3, Subsurface_Radius=(1, .9, .8)); rub = mat("rub", (.022, .022, .025), .5)
    R = S["R"] = link(D.objects.new("shoe", None)); far = S["far"] = link(D.objects.new("far", None)); far.parent = R; far.scale = (1, -1, 1)
    U, L_ = upper(0.), upper(.13); n, k = U.shape[:2]; ring = np.concatenate([U, L_[:, ::-1]], 1)
    skin = solid4("skin", ring, pat, 50);
    # the inside of the skin is leather
    me = skin.data; me.materials.append(lin); c_ = np.empty(len(me.polygons) * 3); me.polygons.foreach_get("center", c_); ix = np.zeros(len(me.polygons), "i4"); f = lattice(n, 2 * k); inner = (f[:, 0] % (2 * k) >= k) & (f[:, 0] % (2 * k) < 2 * k - 1); ix[:len(f)] = inner; me.polygons.foreach_set("material_index", ix)
    lay = [solid4(nm, r, m, 40) for r, nm, m in (layer("outsole", .0, .26, .93, sole), layer("board", .262, .50, .93, brd), layer("sock", .502, .585, .955, lin))]; sk = layer("shank", .33, .455, 1., steel, 2.6, 14.2, .75); s_ = sk[0].copy(); s_[:, :, 1] -= .012; lay.append(solid4("shank", s_, steel, 40)); S["body"] = [skin, *lay]
    top = lambda x, y: SEAT(x) + .02; LIFT = .55; low = lambda x, y: 0 * x + LIFT
    S["h0"] = heel("wrap", low, top, pat, pla); S["h0"] and None
    S["hu"] = heel("wrapu", jag, top, pat, pla, caps=(True, False)); S["hl"] = heel("wrapl", low, jag, pat, pla, caps=(False, True), nz=40); S["h1"] = heel("wrapc", low, top, pat, pla, chan=True)
    tp = obj("tap", prism([(1.98 + .475 * math.cos(a), max(0., .465 * math.sin(a)) if True else 0) for a in np.linspace(0, math.pi, 28)], 0, LIFT - .01, "tap", .035, 2), rub, 40); S["tap"] = tp
    tb = S["tube"] = obj("tube", lathe([(.0, .0), (.105, .0), (.105, .02), (.115, .03), (.17, .03), (.19, .05), (.19, 7.95), (.17, 7.98), (0, 7.98)], 40), steel, 40); pin = S["pin"] = obj("nail", lathe([(0, 0), (.10, .0), (.10, 1.2), (0, 1.35)], 20), steel, 40); S["low"] = link(D.objects.new("stick", None))
    for o in S["hl"]: o.parent = S["low"]
    for o in (*S["body"], *S["h0"], *S["hu"], *S["h1"], tp, tb, pin): o.parent = R
    # the other half: the same meshes mirrored
    S["half2"] = []
    for o in (*S["body"], *S["h1"], tp): q = link(o.copy()); q.parent = far; S["half2"].append(q)
    # whole shoes for the end
    W = whole([*S["body"][:1], *S["body"][1:4], S["h1"][0], tp], "whole"); S["W"] = []; S["rw"] = []
    for i in range(2):
        e = link(D.objects.new("pair", None)); S["rw"].append(e)
        for o in W: q = o if i == 0 else link(o.copy()); q.parent = e; S["W"].append(q)
    # press
    en = grime(mat("enamel", (.80, .79, .74), .30, 0, Coat_Weight=.6, Coat_Roughness=.12), .9, .06); ch = mat("chrome", (.80, .81, .83), .10, 1.); P = S["P"] = link(D.objects.new("press", None)); hz = [(0, 0), (1.35, 0), (1.45, .1), (1.45, .7), (2.9, .7), (3.15, .85), (3.25, 1.1), (3.25, 34), (0, 34)]; S["house"] = obj("house", lathe(hz, 128), en, 35); S["house"].rotation_euler = (0, 0, -.42); g = obj("ringb", lathe([(3.24, 0), (3.36, .06), (3.36, .5), (3.24, .56)], 128), steel, 35, S["house"]); g.location = (0, 0, 2.0)
    q = decal("logo", lambda u, v: (3.262 * np.sin((u - .5) * 1.72), -3.262 * np.cos((u - .5) * 1.72), 4.6 + (v - .5) * 5.6 / 3.94 + .7), (.115, .012, .085), .35, 0, 160, 30, S["house"]); S["rod"] = obj("rod", lathe([(0, 0), (.95, 0), (.95, 40), (0, 40)], 72), ch, 35, P); ft = S["foot"] = link(D.objects.new("foot", None)); ft.parent = P; o = obj("ball", lathe([(0, 1.35), (.45, 1.30), (.80, 1.1), (.95, .8), (.95, .5), (1.65, .48), (1.72, .42), (1.72, .16), (1.66, .10), (0, .10)], 72), steel, 35, ft); o = obj("pad", lathe([(1.62, .10), (1.62, -.18), (1.50, -.30), (0, -.34)], 72), rub, 60, ft)
    fm = mat("floor", tuple(.13 * q for q in bg), .7, 0, Specular_IOR_Level=.12); fb = fm.node_tree.nodes["Principled BSDF"]; fb.inputs["Emission Color"].default_value = (*bg, 1); fb.inputs["Emission Strength"].default_value = .95; fl = obj("floor", box(9000, 9000, 2), fm); fl.location = (0, 0, -1.0)
    rng = np.random.default_rng(6); S["bits"] = []
    for i in range(16): b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1.); [setattr(v, "co", Vector((v.co.x * rng.uniform(.5, 1.2), v.co.y * rng.uniform(.4, 1.), v.co.z * rng.uniform(.4, 1.)))) for v in b.verts]; me = D.meshes.new("bit"); b.to_mesh(me); b.free(); o = obj("bit", me, pla if i % 3 else pat); s = rng.uniform(.03, .10); o.scale = (s, s, s); S["bits"].append((o, rng.uniform((-1, -1, .2), (1, .2, 1)), rng.uniform(0, 9, 3), s))
    S["LA"] = [area((-34, -42, 44), (8, 0, 6), 30, 40000, (1., .98, .95)), area((52, -30, 26), (12, 0, 5), 20, 13000, (.95, .97, 1.)), area((6, 44, 40), (8, 0, 6), 34, 30000, (1., .97, .93)), area((4, -50, 5), (6, 0, 5), 18, 2600, (1., .98, .96))]; S["cam"] = Cam(26)
def tilt(o, ang, dy=0., px=18.4, dz=0., dx=0.):
    """turn the shoe round the ball of the foot; positive = heel up"""
    pz = .16; c, s = math.cos(ang), math.sin(ang); o.rotation_euler = (0, ang, 0); o.location = (px - (px * c + pz * s) + dx, dy, pz - (-px * s + pz * c) + dz)
def bend(objs, b, key):
    """thin part bows backwards under the load"""
    if key not in S: S[key] = []; [S[key].append(where_(o)) for o in objs]
    for o, P in zip(objs, S[key]): Q = P.copy(); z = np.clip((P[:, 2] - .3) / 7.2, 0, 1); Q[:, 0] -= b * np.sin(math.pi * z) ** 1.5; setv(o.data, Q)
def where_(o): a = np.empty(len(o.data.vertices) * 3, "f4"); o.data.vertices.foreach_get("co", a); return a.reshape(-1, 3).astype("f8")
def show(objs, on): [setattr(o, "hide_render", not on) for o in objs]
def frame(t):
    c = S["cam"]; A = t < CUTS[1]; brk = t >= SNAP; end = t >= 10.05; show(S["h0"], A and not brk); show(S["hu"], A and brk); show(S["hl"], A and brk); show([o for o, *_ in S["bits"]], A and brk); show(S["h1"], not A and not end); show([S["tube"]], not A and not end); show([S["pin"]], not A and not end); show([S["tap"]], not end); show(S["body"], not end); show(S["half2"], not end and t > 8.4); show(S["W"], end)
    # shoe, before and after the snap
    d = 0.
    if A:
        load = io(cl((t - 1.15) / .85)) if not brk else 0.
        if not brk: bend(S["h0"], .50 * load ** 2.2, "b0")
        if brk: u = t - SNAP; fall = min(1., (u / .13) ** 2); bo = .10 * math.exp(-u * 9) * abs(math.sin(u * 24)) if u > .13 else 0.; d = -.226 * (fall - bo)
        tilt(S["R"], d); S["tap"].parent = S["R"] if not brk else S["low"]
        if brk:
            u = t - SNAP; g = 981. * .16; vx, vz, w0 = -7., 14., 5.2; T1 = (vz + math.sqrt(vz * vz + 2 * g * 1.6)) / g; o = S["low"]; tt = min(u, T1); a = -(w0 * tt); a1 = -(w0 * T1); z = 2.2 + vz * tt - g * tt * tt / 2; x = 1.95 + vx * tt
            if u > T1: v = u - T1; a = a1 + (-math.pi / 2 - a1) * out(cl(v / .30)) if abs(a1 + math.pi / 2) < 1.4 else a1; x = 1.95 + vx * T1 - 2.6 * (1 - math.exp(-v * 3.5)); z = .56 + .35 * abs(math.sin(min(v, .5) * math.pi / .25)) * math.exp(-v * 7)
            o.rotation_euler = (0, a, 0); ca, sa_ = math.cos(a), math.sin(a); px, pz = 1.95, 2.2; o.location = (x - (px * ca + pz * sa_), -.35 * min(1, u * 3), max(.0, z) - (-px * sa_ + pz * ca))
            for o, v, r, s in S["bits"]: z = 4.2 + v[2] * 26 * u - g * u * u / 2; T_ = (v[2] * 26 + math.sqrt((v[2] * 26) ** 2 + 2 * g * 4.1)) / g; uu = min(u, T_); o.location = (1.9 + v[0] * 22 * uu, v[1] * 20 * uu, max(s * .6, z)); o.rotation_euler = tuple(r + r * uu * 3)
    elif not end: tilt(S["R"], 0.); S["tap"].parent = S["R"]
    # new heel: the tube slides in, then the tip with its nail
    if not A:
        lift = keys(t, (3.7, 10.2), (6.55, 10.2), (7.15, 0.)) if t < 9 else 0.; S["R"].location.z += lift; z = keys(t, (3.95, -9.4), (5.35, .62)); z = .62 + (z - .62); S["tube"].location = (TC(z + 4) - .18, 0, z); S["tube"].rotation_euler = (0, .045, 0); zt = keys(t, (5.05, -17.), (6.05, 0.)); S["tap"].location = (0, 0, zt); S["pin"].location = (1.98, .0, zt + .25)
    else: S["tap"].location = (0, 0, 0)
    # press: comes down, pushes, goes on after the snap; second time it is stopped
    px, sl = 2.35, .16; seat = float(SEAT(px)) + .585 + .34 / math.cos(sl)
    if A: zf = seat + keys(t, (0., 6.5), (1.10, 0.)) - (.10 * io(cl((t - 1.15) / .85)) if not brk else 4.15 * min(1., ((t - SNAP) / .16) ** 1.5)); hz = zf + 9.5 + keys(t, (0, 1.5), (1.1, 0.))
    else: zf = seat + keys(t, (7.0, 15.), (7.75, 0.)) - .05 * io(cl((t - 7.75) / .3)) * (1 - io(cl((t - 8.75) / .2))) + 24 * io(cl((t - 8.85) / .9)); hz = zf + 9.5; zf += .02 * math.sin(t * 60) * cl((t - 7.8) / .2) * cl((8.7 - t) / .3)
    S["foot"].location = (px, 0, zf); S["foot"].rotation_euler = (0, sl + (d if A else 0.), 0); S["rod"].location = (px, 0, zf + 1.0); S["house"].location = (px, 0, hz); show([S["foot"], S["rod"], S["house"], *S["house"].children, *S["foot"].children], A or 6.9 < t < 9.8)
    # second half comes and closes the shoe
    S["far"].location = (0, keys(t, (8.7, -34.), (9.95, 0.)), 0)
    if end:
        for i, (e, y) in enumerate(zip(S["rw"], (0., -8.6))):
            u = t - 10.05; go = 0.
            hit = (11.05, 12.22) if i == 0 else (11.63, 12.82); a = 0.
            for h in hit: a = max(a, .34 * math.sin(math.pi * cl((t - h + .46) / .46) ** 1.35) if h - .46 < t < h else 0.)
            come = 0. if i == 0 else 1 - io(cl((t - 10.05) / 1.0)); tilt(e, a, y - 64 * come)
            e.scale = (1, 1, 1)
    if A: K = ((0., (-52., -104., 30.), (10.2, 0, 11.6), 9.), (1.2, (-42., -92., 24.), (9.2, 0, 9.8), 9.), (2.05, (-30., -80., 17.), (7.0, 0, 7.6), 8.), (3.7, (-34., -80., 15.), (6.6, 0, 6.6), 8.))
    else: K = ((3.7, (-14., -46., 13.), (2.6, 0, 11.2), 6.), (5.2, (-10., -40., 12.), (2.5, 0, 10.2), 5.), (6.5, (-10., -44., 11.), (2.9, 0, 8.6), 5.), (7.8, (-16., -58., 14.), (5.0, 0, 7.4), 6.), (9.0, (-26., -98., 28.), (10., 0, 6.6), 9.), (10.6, (22., -122., 42.), (12., -3., 5.6), 11.), (13.6, (62., -112., 44.), (12.5, -4.3, 5.2), 11.))
    g = lambda i: smooth(t, [q[0] for q in K], [q[i] for q in K]); T_ = g(2); c.at(tuple(g(1)), tuple(T_), 26, focus=(min(T_[0], 4.) if t < 9 else T_[0], 0 if t < 9 else -5., T_[2]), fstop=float(g(3)[0]))
