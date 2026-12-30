"""How a key opens a lock: a wrong key and the right one, the cylinder cut open. Unit: millimetres. x = axis of the lock (the key comes from +x), z up, the cut faces the camera (-y)."""
from kit import *
import numpy as np
DUR = 15.; SPP = 34; S = {}; R = 6.5; LEN = 27.; NP = 5; XP = [4.6 + 4.5 * i for i in range(NP)]; TIP = 1.2; ROOT = -4.2; PEAK = 3.9; REST = -.5; UP = 5.2; TOP = 19.4; GREEN = "#12503f"
RIGHT, WRONG = (1.5, 3.1, .5, 2.4, 1.1), (3.0, .8, 2.6, .6, 3.2)
clip = lambda x, a=0., b=1.: min(b, max(a, x))
def cuts(h):
    """upper edge of a key blade, s from the tip: (s, z) points"""
    P = [(0, -1.6), (2.0, .6)]; w = .55
    for x, z in zip(XP, h):
        s = x - TIP; d = (PEAK - z); P += [(s - w - d * .72, PEAK), (s - w, z), (s + w, z), (s + w + d * .72, PEAK)]
    out_ = [P[0], P[1]]                           # neighbouring slopes meet below the full height
    for a in range(2, len(P)):
        p, q = out_[-1], P[a]
        if q[0] <= p[0]:
            m = (p[0] + q[0]) / 2; dz = (p[0] - m) / .72; out_[-1] = (m, PEAK - dz); continue
        out_.append(q)
    return out_ + [(27.4, PEAK)]
PROF = {k: np.array(cuts(h)) for k, h in (("r", RIGHT), ("w", WRONG))}
_u = np.linspace(-1.25, 1.25, 41); _cone = np.maximum(0, np.abs(_u) - .45) * .85
def lift(k, off):
    """height of every lower pin's tip when key k stands off millimetres short of the end"""
    r = []
    for x in XP: s = x + _u - TIP - off; z = np.where(s < 0, -99, np.interp(s, PROF[k][:, 0], PROF[k][:, 1], left=-99)); r.append(max(REST, float((z - _cone).max())))
    return r
def state(t):
    """key, its distance, turn of the plug in degrees"""
    if t < 6.75: off = keys(t, (.2, 40.), (1.55, 22.), (1.75, 21.5), (3.75, 0.), (5.35, 0.), (6.45, 50.)); w = 0 if not 4.0 < t < 5.3 else 5.2 * math.sin((t - 4.0) / 1.3 * math.pi * 5) * math.sin((t - 4.0) / 1.3 * math.pi); return "w", off, w
    return "r", keys(t, (6.75, 44.), (9.15, 0.)), keys(t, (9.75, 0.), (11.05, 92.), (11.62, 92.), (11.63, 34.), (11.70, 34.), (12.45, 90.))
def spring_(m): c = D.curves.new("sp", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .17; c.bevel_resolution = 5; s = c.splines.new("POLY"); s.points.add(300); s.use_smooth = True; o = link(D.objects.new("sp", c)); c.materials.append(m); return o
def setsp(o, z0, z1): n = 301; q = np.linspace(0, 1, n); a = q * 8.5 * 2 * np.pi; w = np.interp(q, [0, .13, .87, 1], [0, .03, .97, 1]); co = np.ones((n, 4), "f4"); co[:, 0] = 1.0 * np.cos(a); co[:, 1] = 1.0 * np.sin(a); co[:, 2] = z0 + .17 + (z1 - z0 - .34) * w; o.data.splines[0].points.foreach_set("co", co.ravel()); o.data.update_tag()
def glassy(name, tint, ior): m = mat(name, (1, 1, 1), .05); n, l, b = nodes(m); o = [q for q in n if q.type == "OUTPUT_MATERIAL"][0]; tr, gl, fr, a, g, s = N(n, "BsdfTransparent"), N(n, "BsdfGlossy"), N(n, "Fresnel"), N(n, "MixShader"), N(n, "NewGeometry"), N(n, "Math"); s.operation = "SUBTRACT"; s.use_clamp = True; tr.inputs[0].default_value = (*tint, 1); gl.inputs["Roughness"].default_value = .05; fr.inputs[0].default_value = ior; l.new(fr.outputs[0], s.inputs[0]); l.new(g.outputs["Backfacing"], s.inputs[1]); l.new(s.outputs[0], a.inputs[0]); l.new(tr.outputs[0], a.inputs[1]); l.new(gl.outputs[0], a.inputs[2]); l.new(a.outputs[0], o.inputs[0]); return m
def diff(o, xs, op="DIFFERENCE"):
    bpy.context.view_layer.update(); mods(o, *[("BOOLEAN", {"object": x, "operation": op, "solver": "EXACT"}) for x in xs]); [D.objects.remove(x) for x in xs]; return o
def alongx(me): me.transform(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); return me     # a prism (a, b) along z becomes (y=a, z=b) along x
def scene():
    bpy.context.scene.cycles.transparent_max_bounces = 24; vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .60, rot=2.2, tint=(1., .99, .96), bg=hexc(GREEN))
    brass = grime(mat("brass", (.96, .70, .33), .28, .62), .9, .015); cut = mat("cut", "#f3e6cf", .55); steel = mat("steel", (.80, .81, .84), .24, .7); lowm = mat("low", "#ff4a2b", .30, .15, Coat_Weight=.3); upm = mat("up", "#3f86ff", .30, .15, Coat_Weight=.3); keyw = mat("keyw", (.70, .72, .76), .30, .7); keyr = mat("keyr", (.96, .74, .36), .25, .7); capw = mat("capw", "#8d97a6", .5); capr = mat("capr", "#ff4a2b", .42, 0, Coat_Weight=.25)
    ins, out_ = S["ins"], S["out"] = [], []
    # housing: back half only, painted where it was sawn
    a0 = math.asin(4.2 / 8.8); pr = [(8.8 * math.sin(a), -8.8 * math.cos(a)) for a in np.linspace(0, math.pi - a0, 60)] + [(4.2, 19.6)] + [(4.2 - 2.4 + 2.4 * math.cos(a), 19.6 + 2.4 * math.sin(a)) for a in np.linspace(.1, math.pi / 2, 10)] + [(0, 22.)] + [((R + .06) * math.sin(a), (R + .06) * math.cos(a)) for a in np.linspace(0, math.pi, 70)]
    h = obj("house", alongx(prism(pr, 0, LEN - 1.2, "house", 0)), brass); xs = []
    for x in XP: c = lathe([(0, 3), (1.55, 3), (1.55, TOP + .15), (0, TOP + .15)], 48); c.transform(Matrix.Translation((x, 0, 0))); xs.append(obj("x", c))
    diff(h, xs); h.data.materials.clear(); h.data.materials.append(brass); h.data.materials.append(cut)
    for p in h.data.polygons: p.material_index = 1 if p.normal.y < -.999 and abs(p.center.y) < .01 else 0
    shade(h, 35); ins.append(h)
    # what turns: clear plug, brass face with the key's opening
    T = S["T"] = link(D.objects.new("T", None)); pl = obj("plug", alongx(prism([(R * math.sin(a), R * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 128, endpoint=False)], -1.5, LEN - 1.2, "plug", .18, 3)), glassy("glass", (.88, .97, .93), 1.55), 40); pl.parent = T; ins.append(pl)
    fc = obj("face", alongx(prism([(7.7 * math.sin(a), 7.7 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 128, endpoint=False)], LEN - 1.2, LEN + .6, "face", .25, 3)), brass, 40); kw = alongx(prism([(-1.25, -4.5), (1.25, -4.5), (1.25, -2.2), (.55, -1.7), (.55, -.6), (1.25, -.1), (1.25, 4.2), (-1.25, 4.2), (-1.25, 1.6), (-.55, 1.1), (-.55, .2), (-1.25, -.3)], LEN - 3, LEN + 3, "kw", 0)); diff(fc, [obj("x", kw)]); shade(fc, 40); fc.parent = T; S["face"] = fc
    # pins and springs
    S["low"], S["up"], S["spr"] = [], [], []
    for i, x in enumerate(XP):
        L = R - lift("r", 0.)[i]; lo = obj("low", lathe([(0, 0), (.42, 0), (.60, .10), (1.42, 1.0), (1.42, L - .22), (1.28, L - .02), (0, L)], 48), lowm, 40); lo.parent = T; lo.location.x = x; S["low"].append((lo, L))
        up = obj("up", lathe([(0, 0), (1.28, .02), (1.42, .22), (1.42, UP - .5), (1.1, UP - .15), (.75, UP), (0, UP)], 48), upm, 40); up.location.x = x; S["up"].append(up); sp = spring_(steel); sp.location.x = x; S["spr"].append(sp); ins += [lo, up, sp]
    # two keys
    for k, m, cm in (("w", keyw, capw), ("r", keyr, capr)):
        K = link(D.objects.new("K" + k, None)); K.parent = T; P = [tuple(p) for p in PROF[k]] + [(27.4, 5.2), (33, 5.2), (33, -6.4), (27.4, -6.4), (27.4, ROOT), (1.8, ROOT)]; b = prism(P[::-1], -1.02, 1.02, "blade", .10, 2); b.transform(Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); bo = obj("blade" + k, b, m)
        gr = []
        for sg, z, w in ((1, -1.15, 1.0), (-1, .65, .8)): g = prism(rrect(60, w, .2, 4), -.55, .55, "g", 0); g.transform(Matrix.Translation((2, sg * 1.02, z)) @ Matrix.Rotation(math.pi / 2, 4, "X")); gr.append(obj("x", g))
        diff(bo, gr); bm = bmesh.new(); bm.from_mesh(bo.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(bo.data); bm.free(); shade(bo, 30); bo.parent = K
        hd = prism(rrect(25, 26, 9.5, 24), -2.3, 2.3, "head", .9, 5); hd.transform(Matrix.Translation((43.5, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")); ho = obj("head" + k, hd, cm); hl = prism(rrect(5, 12, 2.4, 14), -9, 9, "hl", 0); hl.transform(Matrix.Translation((50.2, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "X")); diff(ho, [obj("x", hl)]); shade(ho, 40); ho.parent = K; S["K" + k] = (K, [bo, ho])
        for q in (bo, ho): q.data.materials.clear(); q.data.materials.append(m if q is bo else cm)
    # the door from outside
    DR = S["door"] = link(D.objects.new("door", None)); DR.location = (LEN - 8, 560, 0); paint = mat("paint", "#1c6a54", .48, 0, Coat_Weight=.15, Coat_Roughness=.45); n, l, b = nodes(paint); c = N(n, "TexCoord"); nz = N(n, "TexNoise"); nz.inputs["Scale"].default_value = .12; nz.inputs["Detail"].default_value = 4; mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1, 6, .4); l.new(c.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], nz.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .22; B.inputs["Distance"].default_value = .5; l.new(nz.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    def dbox(y0, y1, z0, z1, x0, x1, m, bev=1.2, name="db"): me = prism(rrect(y1 - y0, z1 - z0, 1., 4), x0, x1, name, bev, 3); me.transform(Matrix.Translation(((y0 + y1) / 2, (z0 + z1) / 2, 0))); return obj(name, alongx(me), m, 40)
    d = dbox(-46, 560, -700, 700, -20, LEN - 4.0, paint, 1.6); hb = obj("x", alongx(prism([(9.2 * math.sin(a), 9.2 * math.cos(a)) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)], -30, 60, "x", 0))); diff(d, [hb]); shade(d, 40); parts = [d]
    for z0, z1 in ((60, 560), (-560, -70)):                    # raised panels
        parts.append(dbox(34, 440, z0, z1, LEN - 6, LEN - 1.5, paint, 1.8)); parts.append(dbox(56, 418, z0 + 22, z1 - 22, LEN - 6, LEN + 1.5, paint, 2.4))
    ro = obj("rosette", alongx(lathe([(8.0, 0), (24.5, 0), (25.5, .8), (25.0, 2.0), (22, 3.0), (11, 3.6), (8.6, 3.4), (8.0, 2.6)], 128)), brass, 40); ro.location.x = LEN - 3.7; parts.append(ro)
    for q in parts: M = q.matrix_world.copy(); q.parent = DR; q.matrix_parent_inverse = Matrix.Translation(-DR.location); out_.append(q)
    jm = dbox(-260, -49, -800, 800, -40, LEN - 2, mat("jamb", "#e9e2d3", .6), 2.2); out_.append(jm); gw = mat("glow", (1, .74, .40), .9, 0, Emission_Color=(1., .66, .30), Emission_Strength=1.35); g = obj("glow", box(2, 1600, 1800), gw); g.location = (-420, 0, 0); out_.append(g); S["warm"] = area((-120, 60, 40), (30, -40, 0), 120, 0, (1, .72, .42)); S["warm"].visible_camera = False
    S["L"] = [area((60, -90, 70), (12, 0, 4), 46, 62000, (1, .96, .90)), area((-70, -50, 50), (10, 0, 6), 40, 26000, (.92, .97, 1)), area((40, 40, 90), (12, 0, 6), 40, 26000, (1, 1, 1))]; S["L"][0].visible_glossy = True; S["L"][2].visible_glossy = False; S["cam"] = Cam(30)
def frame(t):
    k, off, ph = state(t); inside = 1.62 <= t < 11.62; h = lift(k, off) if inside else [REST] * NP; rot = math.radians(ph); S["T"].rotation_euler = (rot, 0, 0)
    for j in "wr": K, os_ = S["K" + j]; K.location.x = TIP + off; [setattr(o, "hide_render", j != (k if inside else ("w" if t < 3 else "r"))) for o in os_]
    turned = abs(ph) > .4 and k == "r"
    for i in range(NP):
        lo, L = S["low"][i]; lo.location.z = h[i]; z = R if turned else max(h[i] + L, h[i] + L); z = max(z, REST + L); S["up"][i].location.z = z; setsp(S["spr"][i], z + UP - .15, TOP)
    for o in S["ins"]: o.hide_render = not inside
    for o in S["out"]: o.hide_render = inside
    op = io(clip((t - 12.7) / 2.2)); a = -math.radians(17) * op; S["door"].rotation_euler = (0, 0, a)
    for o in (S["T"],):                          # the face and the key swing with the door
        o.matrix_world = (Matrix.Translation(S["door"].location) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation(-S["door"].location) @ Matrix.Rotation(rot, 4, "X")) if not inside else Matrix.Rotation(rot, 4, "X")
    S["warm"].data.energy = 6e5 * op
    c = S["cam"]
    if t < 1.62: u = seg(t, 0, 1.62); c.at((lerp(150, 138, u), lerp(-72, -64, u), lerp(46, 40, u)), (30, 2, 2), 34, focus=(LEN, 0, 0), fstop=2.2)
    elif t >= 11.62: u = io(seg(t, 11.62, 14.8)); c.at((lerp(138, 176, u), lerp(-60, -44, u), lerp(36, 30, u)), (30, lerp(2, -34, u), 2), lerp(34, 44, u), focus=(LEN, 0, 0), fstop=2.6)
    else: u = io(seg(t, 1.62, 3.6)); v = io(seg(t, 9.2, 10.6)); c.at((lerp(lerp(74, 52, u), 60, v), lerp(lerp(-86, -92, u), -86, v), lerp(lerp(34, 26, u), 32, v)), (lerp(lerp(21, 17.5, u), 19, v), 0, 4.6), lerp(33, 32, u), focus=(12, 0, 6), fstop=3.)
