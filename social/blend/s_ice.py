"""A studded winter tyre on clear ice: rolling up, seen from under the ice, one stud cut open, rolling off. Unit: centimetres, ice = z 0, rolls along +x, axle = y."""
from kit import *
from s_key import halves
from s_velcro import tubes
import s_tyre as Y
from s_tyre import AL, Pq, NRM, yof
import numpy as np
DUR = 13.6; SPP = 40; SHUTTER = .16; S = {}; RT = 32.38; NP = 63; P = 2 * math.pi * RT / NP; DE = .80; H = RT - DE; AN = 2 * math.pi / 21     # tread radius, pitches round the tyre, how far the tyre sinks, one third of a pitch group
SITES = [(0, -7.35), (0, 4.15), (1, 6.95), (1, -4.35), (2, -6.75), (2, 7.75)]                                                    # studs in each group of three pitches
def su(k, y): return (-abs(y) * .55 - (y > 0) * P / 2 + k * P) % (3 * P)
CUTS = (0., 2.9, 7.7, 11.7, 13.6)
st = lambda x, w: (lambda q: q * q * (3 - 2 * q))(np.clip(x / w + .5, 0, 1))
def relief(u, y, e=1.):
    """height of the tread over the belts at u (along the running direction) and y; e: width of the soft edges"""
    ay = np.abs(y); sd = np.sign(y); gr = np.zeros_like(u + y)
    for c, w in ((2.55, .50), (-2.55, .50), (5.75, .44), (-5.75, .44)): gr = np.maximum(gr, st(w - np.abs(y - c), .14 * e))
    s1 = (u + ay * .55 + (sd > 0) * P / 2) % P; lat = st(.26 - np.abs(s1 - P / 2), .13 * e) * (ay > 2.4); s2 = (u + y * .8) % P; lat2 = st(.14 - np.abs(s2 - P / 2), .10 * e) * (ay <= 2.4); q = P / 6
    z = u + ay * .55 + .13 * np.sin(y * 2 * np.pi / .62); ed = lambda a, b: st(ay - a, .10) * st(b - ay, .10); sp = st(.034 - np.abs((z % q) - q / 2), .05 * e + .01) * np.maximum.reduce([st(1.92 - ay, .10), ed(3.2, 5.15), ed(6.35, 8.6)])
    for k, ys in SITES: du = (u - su(k, ys) + 1.5 * P) % (3 * P) - 1.5 * P; sp = sp * st(np.hypot(du, y - ys) - .52, .08)
    d = np.maximum.reduce([gr, lat * .92, lat2 * .8, sp * .62]); return 1.28 - .86 * d * .86
def press(ph, y, r, ro, X):
    """a point of the tyre (angle ph on the tyre, y, radius r under tread radius ro) when the axle is at X: flat where the ice holds it"""
    th = ph - X / RT; s = H - ro * np.cos(th); zs = (s + np.sqrt(s * s + .006)) / 2; c = np.clip((.22 - s) / .44, 0, 1); c = c * c * (3 - 2 * c); return X + r * np.sin(th) + c * (RT * th - ro * np.sin(th)), y, zs + (ro - r) * np.cos(th)
def outer(a, h): return np.interp(a, AL, Pq[:, 0]) + np.interp(a, AL, NRM[:, 0]) * h, np.interp(a, AL, Pq[:, 1]) + np.interp(a, AL, NRM[:, 1]) * h
def quads(na, nu): I = np.arange(na * nu).reshape(na, nu); return np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
def place(o, u, y, X):
    """stands a stud on the tread: local z = out of the rubber"""
    ph = u / RT; ro = float(outer(yof(y), 1.28)[1]); a = [np.array(press(np.float64(ph + d), y, ro, ro, X)) for d in (-.004, .004)]; t = a[1] - a[0]; t /= np.linalg.norm(t); n = np.cross((0, 1., 0), t); n = -n if n @ (np.array([X, y, H]) - a[0]) > 0 else n; b = np.cross(n, t); o.matrix_world = Matrix((( *t, 0), (*b, 0), (*n, 0), (0, 0, 0, 1))).transposed(); o.location = (a[0] + a[1]) / 2; return o
def star(R, r):
    """crushed ice round the hole of a stud: white splinters in a flat star"""
    V, F = [], []; n = R.randint(9, 13)
    for i in range(n):
        q = 2 * math.pi * (i + R.uniform(-.3, .3)) / n; L = r * R.choice([.35, .5, .6, .8, 1., 1.25]); w = R.uniform(.10, .2) * r * .55; j = q + R.uniform(-.25, .25); k = len(V); V += [(math.cos(q + 1.6) * w, math.sin(q + 1.6) * w, 0), (math.cos(q - 1.6) * w, math.sin(q - 1.6) * w, 0), (math.cos(j) * L * .55 + math.cos(q - 1.6) * w * .5, math.sin(j) * L * .55 + math.sin(q - 1.6) * w * .5, 0), (math.cos(q) * L, math.sin(q) * L, 0), (math.cos(j) * L * .55 + math.cos(q + 1.6) * w * .5, math.sin(j) * L * .55 + math.sin(q + 1.6) * w * .5, 0)]; F += [(k, k + 1, k + 2, k + 4), (k + 4, k + 2, k + 3)]
    k = len(V); m = 14; V += [(math.cos(2 * math.pi * i / m) * r * R.uniform(.20, .34), math.sin(2 * math.pi * i / m) * r * R.uniform(.20, .34), -.004) for i in range(m)]; F.append(tuple(range(k, k + m))); me = D.meshes.new("star"); me.from_pydata(V, [], F); return me
def scene():
    world("studio", .62, rot=2.0, tint=(.96, .99, 1.), bg=hexc("#b9def0")); sc = bpy.context.scene; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    n, l = sc.world.node_tree.nodes, sc.world.node_tree.links; lp = [x for x in n if x.type == "LIGHT_PATH"][0]; mx = [x for x in n if x.type == "MIX_SHADER"][0]; g = N(n, "Math", operation="MULTIPLY"); g.inputs[1].default_value = .8; S["gf"] = g.inputs[1]; l.new(lp.outputs["Is Glossy Ray"], g.inputs[0]); a = N(n, "Math", operation="MAXIMUM"); l.new(lp.outputs["Is Camera Ray"], a.inputs[0]); l.new(lp.outputs["Is Transmission Ray"], a.inputs[1]); c = N(n, "Math", operation="MAXIMUM"); l.new(a.outputs[0], c.inputs[0]); l.new(g.outputs[0], c.inputs[1]); l.new(c.outputs[0], mx.inputs[0])
    rub = mat("rubber", (.017, .017, .018), .58, 0, Specular_IOR_Level=.45); n, l, b = nodes(rub); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = 9.; g.inputs["Detail"].default_value = 6; c = N(n, "TexCoord"); l.new(c.outputs["Object"], g.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .10; B.inputs["Distance"].default_value = .02; l.new(g.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    rcut = mat("rcut", (.030, .030, .032), .62); n, l, b = nodes(rcut); c = N(n, "TexCoord"); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = 7.; g.inputs["Detail"].default_value = 9; g.inputs["Roughness"].default_value = .7; mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (.35, 1, 1.6); l.new(c.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], g.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .22; B.inputs["Distance"].default_value = .03; l.new(g.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); mr = N(n, "MapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = .42; mr.inputs[4].default_value = .8; l.new(g.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"])
    def sawn(name, col, rough, metal):
        m = mat(name, col, rough, metal); n, l, b = nodes(m); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (2., 2., 60.); mp.inputs["Rotation"].default_value = (0, .5, 0); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = 1.6; g.inputs["Detail"].default_value = 5; l.new(c.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], g.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .30; B.inputs["Distance"].default_value = .006; l.new(g.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
    alu = grime(mat("alu", (.84, .85, .87), .28, 1.), 6., .08); acut = sawn("acut", (.80, .82, .85), .38, .7); tung = mat("tung", (.36, .37, .40), .24, 1.); tcut = sawn("tcut", "#f04a24", .34, .25); brass = mat("brass", (.90, .66, .34), .34, 1.); tex = mat("tex", "#e8edf4", .6); nyl = mat("nyl", "#ffc814", .55)
    white = mat("white", (.93, .97, 1.), .8, 0, Emission_Color=(.8, .93, 1.), Emission_Strength=.18)
    # whole tyre: 21 equal pieces of tread; the four pieces next to the ice are pressed flat in every frame
    ta, tb = yof(-9.), yof(9.); nu, na = 250, 440; uu, aa = np.linspace(0, 3 * P, nu), np.linspace(ta, tb, na); U, A = np.meshgrid(uu, aa); y0 = np.interp(A, AL, Pq[:, 0]); ed = np.clip(np.minimum(A - ta, tb - A) / 1.4, 0, 1); h = relief(U, y0); h = .42 + (h - .42) * (.35 + .65 * ed ** .7); yy, rr = outer(A, h); _, ro = outer(A, np.full_like(A, 1.28)); S["def"] = (U / RT, yy, rr, ro); F = quads(na, nu)
    q = U / RT; base = np.stack([rr * np.sin(q), yy, -rr * np.cos(q)], -1).reshape(-1, 3); r0 = fast(base, F, "tread", rub); r0.data.set_sharp_from_angle(angle=math.radians(40)); S["rig"] = [r0]
    for i in range(1, 21): o = link(D.objects.new("tread", r0.data)); S["rig"].append(o)
    S["dfm"] = []
    for i in range(4): o = link(D.objects.new("treadd", r0.data.copy())); S["dfm"].append(o)
    S["body"] = []; k = AL <= ta + .35
    for sg in (1, -1):
        pr = np.stack([Pq[:, 1] + NRM[:, 1] * .62, Pq[:, 0] + NRM[:, 0] * .62], 1)[k] if sg > 0 else np.stack([Pq[:, 1] + NRM[:, 1] * .62, Pq[:, 0] + NRM[:, 0] * .62], 1)[AL >= tb - .35]
        o = obj("side", lathe([(float(r) + 0., float(z) + sg * (.05 * math.exp(-((float(r) - 23.4) / .12) ** 2) + .07 * math.exp(-((float(r) - 27.6) / .10) ** 2) + .05 * math.exp(-((float(r) - 28.6) / .07) ** 2))) for r, z in pr], 260), rub, 50); o.rotation_euler = (math.pi / 2, 0, 0); o.scale = (1, 1, -1); S["body"].append(o)
    o = obj("drum", lathe([(21., -8.), (30.6, -8.), (30.6, 8.), (21., 8.)], 160), rub, 40); o.rotation_euler = (math.pi / 2, 0, 0); S["body"].append(o)
    ry = obj("disc", lathe([(0, -4.), (21., -7.4), (21., 7.4), (0, 4.)], 160), mat("disc", (.10, .105, .12), .4, .9), 40); ry.rotation_euler = (math.pi / 2, 0, 0); S["body"].append(ry)
    # studs: aluminium body, hard metal pin
    bo = lathe([(0, -.35), (.31, -.35), (.31, .0), (.285, .035), (.13, .045), (0, .045)], 40); bo.materials.append(alu); pi = lathe([(0, .0), (.122, .0), (.122, .135), (.10, .165), (0, .172)], 28); pi.materials.append(tung); [m.set_sharp_from_angle(angle=math.radians(30)) for m in (bo, pi)]; S["stud"] = []
    for g_ in range(21):
        for k_, y in SITES: S["stud"].append((link(D.objects.new("sb", bo)), link(D.objects.new("sp", pi)), g_ * 3 * P + su(k_, y), y))
    # marks the studs leave
    R = random.Random(8); stars = [star(R, .62) for _ in range(7)]; [m.materials.append(white) for m in stars]; S["mark"] = []; L = 2 * math.pi * RT
    for (_, _, u, y) in S["stud"]:
        for tr in (-1, 0, 1):
            x = u + tr * L
            if -110 < x < 110: o = link(D.objects.new("mk", R.choice(stars))); o.rotation_euler = (0, 0, R.uniform(0, 6.28)); S["mark"].append((o, x, y, R.uniform(.7, 1.15)))
    # ice seen from above: a frozen lake
    top = mat("icetop", "#5fb0d6", .07, 0, IOR=1.31, Coat_Weight=.6, Coat_Roughness=.03); n, l, b = nodes(top); c = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = .028; a.inputs["Detail"].default_value = 5; l.new(c.outputs["Object"], a.inputs["Vector"]); rp = N(n, "ValToRGB"); e = rp.color_ramp.elements; e[0].position = .30; e[0].color = (*hexc("#2f86b8"), 1); e[1].position = .72; e[1].color = (*hexc("#a5dbee"), 1); l.new(a.outputs[0], rp.inputs[0])
    w = N(n, "TexNoise"); w.inputs["Scale"].default_value = .05; w.inputs["Detail"].default_value = 3; l.new(c.outputs["Object"], w.inputs["Vector"]); va = N(n, "Mix"); va.data_type = "VECTOR"; va.inputs[0].default_value = .16; l.new(c.outputs["Object"], va.inputs[4]); sc_ = N(n, "VectorMath", operation="SCALE"); sc_.inputs[3].default_value = 40.; l.new(w.outputs[1], sc_.inputs[0]); l.new(sc_.outputs[0], va.inputs[5])
    vo = N(n, "TexVoronoi", feature="DISTANCE_TO_EDGE"); vo.inputs["Scale"].default_value = .026; l.new(va.outputs[1], vo.inputs["Vector"]); mr = N(n, "MapRange"); mr.inputs[1].default_value = .0; mr.inputs[2].default_value = .007; mr.inputs[3].default_value = .85; mr.inputs[4].default_value = 0.; l.new(vo.outputs[0], mr.inputs[0]); mc = N(n, "Mix"); mc.data_type = "RGBA"; mc.inputs[7].default_value = (.86, .95, 1, 1); l.new(rp.outputs[0], mc.inputs[6]); l.new(mr.outputs[0], mc.inputs[0])
    sn = N(n, "TexNoise"); sn.inputs["Scale"].default_value = .07; sn.inputs["Detail"].default_value = 10; sn.inputs["Roughness"].default_value = .72; l.new(c.outputs["Object"], sn.inputs["Vector"]); ms = N(n, "MapRange"); ms.inputs[1].default_value = .56; ms.inputs[2].default_value = .70; l.new(sn.outputs[0], ms.inputs[0]); m2 = N(n, "Mix"); m2.data_type = "RGBA"; m2.inputs[7].default_value = (.90, .95, .99, 1); l.new(mc.outputs[2], m2.inputs[6]); l.new(ms.outputs[0], m2.inputs[0]); l.new(m2.outputs[2], b.inputs["Base Color"]); mq = N(n, "MapRange"); mq.inputs[3].default_value = .06; mq.inputs[4].default_value = .75; l.new(ms.outputs[0], mq.inputs[0]); l.new(mq.outputs[0], b.inputs["Roughness"]); mk = N(n, "MapRange"); mk.inputs[3].default_value = .6; mk.inputs[4].default_value = 0.; l.new(ms.outputs[0], mk.inputs[0]); l.new(mk.outputs[0], b.inputs["Coat Weight"])
    lake = obj("lake", box(1600, 900, .1), top); lake.location.z = -.05; S["lake"] = lake
    # clear ice: light may pass it, shadows of lamps too
    def clear(name, tint, rough, inside=False):
        m = mat(name, tint, rough, 0, Transmission_Weight=1., IOR=1.31); n, l, b = nodes(m); o = [x for x in n if x.type == "OUTPUT_MATERIAL"][0]; t = N(n, "BsdfTransparent"); t.inputs[0].default_value = (.92, .97, 1, 1); p = N(n, "LightPath"); x = N(n, "MixShader"); s = N(n, "Math", operation="MAXIMUM"); l.new(p.outputs["Is Shadow Ray"], s.inputs[0]); l.new(p.outputs["Is Diffuse Ray"], s.inputs[1]); l.new(s.outputs[0], x.inputs[0]); l.new(b.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); c = N(n, "TexCoord"); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = .35; g.inputs["Detail"].default_value = 4; l.new(c.outputs["Object"], g.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .10; B.inputs["Distance"].default_value = .10; l.new(g.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
    gl = clear("ice", (.90, .97, 1.), .0); me = D.meshes.new("sheet"); me.from_pydata([(-160, -120, 0), (160, -120, 0), (160, 120, 0), (-160, 120, 0)], [], [(0, 1, 2, 3)]); S["sheet"] = obj("sheet", me, gl)
    haze = mat("haze", (.93, .98, 1.), .9); n, l, b = nodes(haze); c = N(n, "TexCoord"); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = 3.2; g.inputs["Detail"].default_value = 9; g.inputs["Roughness"].default_value = .7; l.new(c.outputs["Object"], g.inputs["Vector"]); mr = N(n, "MapRange"); mr.inputs[1].default_value = .50; mr.inputs[2].default_value = .78; mr.inputs[4].default_value = .55; l.new(g.outputs[0], mr.inputs[0]); gr = N(n, "TexGradient", gradient_type="SPHERICAL"); l.new(c.outputs["Object"], gr.inputs["Vector"]); ml = N(n, "Math", operation="MULTIPLY"); l.new(mr.outputs[0], ml.inputs[0]); l.new(gr.outputs[0], ml.inputs[1]); l.new(ml.outputs[0], b.inputs["Alpha"])
    bub = mat("bub", (.97, .99, 1.), .12, 0, Transmission_Weight=.55, IOR=1.18); sp = lathe([(0, -1), *[(math.cos(q), math.sin(q)) for q in np.linspace(-1.45, 1.45, 14)], (0, 1)], 24); sp.materials.append(bub); sp.shade_smooth(); S["under"] = [S["sheet"]]
    for i in range(46):
        x, y = R.uniform(-24, 24), R.uniform(-14, 14); z = -R.uniform(1., 16.); o = link(D.objects.new("bub", sp)); s = R.choice([.05, .07, .1, .14, .2]); o.scale = (s, s, s * R.uniform(.5, 1.6)); o.location = (x, y, z); S["under"].append(o)
    pl = grid(60, 60, "crk");
    for (x, y, z, s, a_, b_) in ((-17, 9, -5, 13, .5, .3), (15, -10, -7, 12, -.6, .5), (12, 11, -10, 11, .3, -.7), (-15, -11, -9, 10, -.5, -.4)): o = link(D.objects.new("crk", pl)); o.scale = (s, s * .7, s); o.location = (x, y, z); o.rotation_euler = (a_, b_, x); S["under"].append(o)
    pl.materials.append(haze)
    fr = mat("frost", (.90, .97, 1.), .9, 0, Emission_Color=(.75, .9, 1.), Emission_Strength=.10); n, l, b = nodes(fr); c = N(n, "TexCoord"); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = .075; g.inputs["Detail"].default_value = 11; g.inputs["Roughness"].default_value = .68; g.inputs["Distortion"].default_value = .7; l.new(c.outputs["Object"], g.inputs["Vector"]); mr = N(n, "MapRange"); mr.inputs[1].default_value = .50; mr.inputs[2].default_value = .80; mr.inputs[3].default_value = .02; mr.inputs[4].default_value = .42; l.new(g.outputs[0], mr.inputs[0])
    wv = N(n, "TexNoise"); wv.inputs["Scale"].default_value = .05; wv.inputs["Detail"].default_value = 3; l.new(c.outputs["Object"], wv.inputs["Vector"]); va = N(n, "Mix"); va.data_type = "VECTOR"; va.inputs[0].default_value = .2; l.new(c.outputs["Object"], va.inputs[4]); sv = N(n, "VectorMath", operation="SCALE"); sv.inputs[3].default_value = 30.; l.new(wv.outputs[1], sv.inputs[0]); l.new(sv.outputs[0], va.inputs[5]); vo = N(n, "TexVoronoi", feature="DISTANCE_TO_EDGE"); vo.inputs["Scale"].default_value = .05; l.new(va.outputs[1], vo.inputs["Vector"]); mv = N(n, "MapRange"); mv.inputs[2].default_value = .0055; mv.inputs[3].default_value = .62; mv.inputs[4].default_value = 0.; l.new(vo.outputs[0], mv.inputs[0]); mm = N(n, "Math", operation="MAXIMUM"); l.new(mr.outputs[0], mm.inputs[0]); l.new(mv.outputs[0], mm.inputs[1]); l.new(mm.outputs[0], b.inputs["Alpha"]); me = D.meshes.new("frost"); me.from_pydata([(-160, -120, 0), (160, -120, 0), (160, 120, 0), (-160, 120, 0)], [], [(0, 1, 2, 3)]); o = obj("frost", me, fr); o.location.z = -.012; o.visible_shadow = False; S["under"].append(o)
    # the cut: a slice of tread with its cords, one stud, the ice sawn at the same place
    yc = SITES[1][1]; uc = su(*SITES[1]); S["yc"], S["uc"] = yc, uc; nu, na = 1500, 240; uu = uc + np.linspace(-9.5, 9.5, nu); aa = np.linspace(yof(yc), yof(8.8), na); U, A = np.meshgrid(uu, aa); y0 = np.interp(A, AL, Pq[:, 0]); h = relief(U, y0, .45); yy, rr = outer(A, h); _, ro = outer(A, np.full_like(A, 1.28)); S["cdef"] = (U / RT, yy, rr, ro); S["ctr"] = fast(np.stack([U, yy, rr], -1).reshape(-1, 3), quads(na, nu), "ctread", rub); S["ctr"].data.set_sharp_from_angle(angle=math.radians(40))
    hs = np.concatenate([[0.], np.linspace(.0, 1., 9)[1:]]); face = h[0][None] * hs[:, None] + (-.42) * (1 - hs[:, None]); a0 = np.full_like(face, yof(yc)); _, rf = outer(a0, face); S["fdef"] = (np.broadcast_to(uu, face.shape) / RT, np.full_like(face, yc), rf, np.full_like(face, ro[0, 0])); S["cfa"] = fast(np.zeros((face.size, 3)), quads(len(hs), nu), "cface", rcut)
    li = mat("liner", (.055, .058, .064), .40, 0, Specular_IOR_Level=.5); n, l, b = nodes(li); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = 1.6; g.inputs["Detail"].default_value = 6; c = N(n, "TexCoord"); l.new(c.outputs["Object"], g.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .18; B.inputs["Distance"].default_value = .06; l.new(g.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    ul = uc + np.linspace(-26, 26, 300); U2, A2 = np.meshgrid(ul, np.linspace(yof(yc) - .0, AL[-1] - .3, 160)); y2, r2 = outer(A2, np.full_like(A2, -.42)); _, ro2 = outer(A2, np.full_like(A2, 1.28)); S["ldef"] = (U2 / RT, y2, r2, ro2); S["lin"] = fast(np.zeros((U2.size, 3)), quads(160, 300), "liner", li)
    dk = [];                                                                                                                      # cord ends in the cut: (u, height, half length, half height, material)
    for v in np.arange(-9.3, 9.3, .235): dk.append((uc + v, .235, .105, .046, 0)); dk.append((uc + v + .1, .085, .105, .046, 0))
    for v in np.arange(-9.3, 9.3, .105): dk.append((uc + v, -.12, .044, .044, 1))
    S["cord"] = []; m_ = 18; cs = np.stack([np.cos(np.linspace(0, 2 * np.pi, m_, endpoint=False)), np.sin(np.linspace(0, 2 * np.pi, m_, endpoint=False))], 1)
    for w_, mt in ((0, brass), (1, tex)):
        q = np.array([d[:4] for d in dk if d[4] == w_]); u = q[:, 0:1] + cs[None, :, 0] * q[:, 2:3]; hh = q[:, 1:2] + cs[None, :, 1] * q[:, 3:4]; _, rk = outer(np.full_like(hh, yof(yc)), hh); me = D.meshes.new("cord"); me.from_pydata([(0, 0, 0)] * u.size, [], [tuple(range(i * m_, i * m_ + m_)) for i in range(len(u))]); me.materials.append(mt); S["cord"].append((obj("cord", me), u / RT, rk))
    uu2 = np.linspace(uc - 9.4, uc + 9.4, 500); nh = np.array([[.345], [.395]]); _, rn = outer(np.full((2, 500), yof(yc)), np.broadcast_to(nh, (2, 500))); S["nyl"] = (fast(np.zeros((1000, 3)), quads(2, 500), "nylon", nyl), np.broadcast_to(uu2, (2, 500)) / RT, rn)
    B1 = obj("b1", lathe([(0, -1.02), (.40, -1.02), (.43, -.97), (.43, -.86), (.38, -.80), (.22, -.74), (.22, -.40), (.31, -.30), (.31, .0), (.285, .035), (.13, .045), (.13, -.52), (0, -.52)], 96), alu, 32); B2 = obj("b2", lathe([(0, -.515), (.122, -.515), (.122, .19), (.095, .245), (0, .255)], 96), tung, 32); S["cst"] = [halves(B1, acut)[0], halves(B2, tcut)[0]]; [setattr(o, "hide_render", True) for o in (B1, B2)]; [D.objects.remove(o) for o in list(D.objects) if o.name.startswith(("b1-1", "b2-1"))]
    blk = box(46, 26, 15, .05, 2); g2 = clear("iceb", (.93, .98, 1.), .0); va_ = N(g2.node_tree.nodes, "VolumeAbsorption"); va_.inputs[0].default_value = (*hexc("#6cc3e6"), 1); va_.inputs[1].default_value = .055; g2.node_tree.links.new(va_.outputs[0], [x for x in g2.node_tree.nodes if x.type == "OUTPUT_MATERIAL"][0].inputs[1]); S["blk"] = obj("block", blk, g2, 40); S["blk"].location = (0, yc + 13., -7.5)
    bk = mat("bk", (0, 0, 0), 1.); n, l, b = nodes(bk); c = N(n, "TexCoord"); sx = N(n, "SeparateXYZ"); l.new(c.outputs["Object"], sx.inputs[0]); mr = N(n, "MapRange"); mr.inputs[1].default_value = -9.; mr.inputs[2].default_value = 0.; l.new(sx.outputs[2], mr.inputs[0]); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = .22; g.inputs["Detail"].default_value = 9; g.inputs["Roughness"].default_value = .62; g.inputs["Distortion"].default_value = .8; l.new(c.outputs["Object"], g.inputs["Vector"]); ad = N(n, "Math", operation="MULTIPLY_ADD"); ad.inputs[1].default_value = .9; ad.inputs[2].default_value = -.45; l.new(g.outputs[0], ad.inputs[0]); a2 = N(n, "Math", operation="ADD"); l.new(ad.outputs[0], a2.inputs[0]); l.new(mr.outputs[0], a2.inputs[1]); rp = N(n, "ValToRGB"); e = rp.color_ramp.elements; e[0].position = 0.; e[0].color = (*hexc("#0f5f93"), 1); e[1].position = 1.; e[1].color = (*hexc("#bfe8f7"), 1); m_ = e.new(.55); m_.color = (*hexc("#4fa9d3"), 1); l.new(a2.outputs[0], rp.inputs[0]); l.new(rp.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .95
    me = D.meshes.new("bk"); me.from_pydata([(-22, 0, -14.8), (22, 0, -14.8), (22, 0, -.05), (-22, 0, -.05)], [], [(0, 1, 2, 3)]); S["back"] = obj("back", me, bk); S["back"].location = (0, yc + 9, 0); S["veil"] = []
    for (x, y, z, s, a_, b_) in ((-2.6, 3, -3.4, 3.6, 1.2, .4), (2.9, 5, -5.2, 4.2, 1.7, -.6), (-1.2, 6, -7.2, 4., 1.4, 1.), (3.2, 2.4, -2.2, 2.2, .9, .9)): o = link(D.objects.new("veil", pl)); o.scale = (s, s * .8, s); o.location = (x, yc + y, z); o.rotation_euler = (a_, b_, x); S["veil"].append(o)
    S["cbub"] = []
    for i in range(60): x, y, z = R.uniform(-6, 6), yc + R.uniform(.6, 12), -R.uniform(.8, 9); o = link(D.objects.new("bub", sp)); s = R.choice([.02, .03, .045, .06, .09]); o.scale = (s, s, s * R.uniform(.7, 2.2)); o.location = (x, y, z); S["cbub"].append(o)
    # cracks under the pin: thin sheets in a fan, and crushed ice round it
    ck = mat("ck", (.95, .985, 1.), .7, 0, Emission_Color=(.85, .95, 1.), Emission_Strength=.12); n, l, b = nodes(ck); c = N(n, "TexCoord"); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = 5.; g.inputs["Detail"].default_value = 8; l.new(c.outputs["Object"], g.inputs["Vector"]); mr = N(n, "MapRange"); mr.inputs[1].default_value = .38; mr.inputs[2].default_value = .62; mr.inputs[3].default_value = .12; mr.inputs[4].default_value = .85; l.new(g.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Alpha"]); S["crack"] = []
    for i, (an, Lc, dp) in enumerate(((.12, .95, .62), (.75, .7, .9), (1.45, .55, .7), (2.2, .8, 1.05), (2.95, 1.05, .55), (1.05, .5, .45))):
        V = [(0, 0, 0)]; m = 22
        for j in range(m + 1): q = math.pi * j / m; w = R.uniform(.78, 1.08); V.append((-math.cos(q) * .5 * w + .5 * (1 if False else 0), .06 * math.sin(q * 3 + i), -math.sin(q) * w))
        me = D.meshes.new("ck"); me.from_pydata(V, [], [(0, j, j + 1) for j in range(1, m + 1)]); me.materials.append(ck); o = obj("ck", me); o.rotation_euler = (0, 0, an); o.location = (0, yc + .02, -.16); S["crack"].append((o, Lc, dp))
    cr = mat("crush", (.95, .98, 1.), .85, 0, Emission_Color=(.85, .95, 1.), Emission_Strength=.10); V = []; m = 60
    def crush(b_):
        rs = [[b_.verts.new((r * (1 + R.uniform(-.16, .16)) * math.cos(2 * math.pi * i / m), r * (1 + R.uniform(-.16, .16)) * math.sin(2 * math.pi * i / m), z + R.uniform(-.02, .02))) for i in range(m)] for r, z in ((.40, .006), (.33, -.05), (.27, -.13), (.21, -.22), (.15, -.31), (.08, -.37), (.01, -.385))]
        for a_, c_ in zip(rs, rs[1:]):
            for i in range(m): b_.faces.new((a_[i], c_[i], c_[(i + 1) % m], a_[(i + 1) % m]))
    o = obj("crush", bm_mesh("crush", crush), cr); S["crush"] = halves(o, cr)[0]; o.hide_render = True; S["crush"].location = (0, yc - .014, 0); [D.objects.remove(o) for o in list(D.objects) if o.name.startswith("crush-1")]
    chip = mat("chip", (.95, .985, 1.), .08, 0, Transmission_Weight=.7, IOR=1.31); S["chip"] = []
    for i in range(32):
        me = bm_mesh("chip", lambda b_: bmesh.ops.convex_hull(b_, input=[b_.verts.new((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.45, .45))) for _ in range(9)])); me.materials.append(chip); o = obj("chip", me); s = R.choice([.014, .02, .03, .04]); o.scale = (s, s, s); an = R.uniform(-1.25, 1.25); v = R.uniform(1.2, 4.2); S["chip"].append((o, (math.sin(an) * v, -abs(math.cos(an)) * R.uniform(.3, 1.) * v, R.uniform(.9, 3.6)), (R.uniform(-3, 3), R.uniform(-3, 3)), R.uniform(0, .12)))
    # light for each shot
    S["lg"] = {"A": [area((-60, -120, 110), (0, 0, 20), 70, 170000, (1, .97, .93)), area((120, 90, 60), (0, 0, 20), 60, 150000, (.92, .97, 1)), area((90, -40, 26), (0, 0, 20), 40, 70000, (1, 1, 1))],
               "B": [area((-85, -26, -34), (0, 0, 2), 34, 90000, (1, .98, .95)), area((85, 30, -34), (0, 0, 2), 34, 70000, (.93, .97, 1)), area((0, -80, -40), (0, 0, 2), 30, 52000, (1, 1, 1))],
               "C": [area((-22, -34, 22), (0, yc, 0), 16, 12500, (1, .97, .92)), area((26, -30, 8), (0, yc, 0), 18, 7000, (.93, .97, 1)), area((0, yc + 40, -6), (0, yc, -4), 40, 21000, (.85, .95, 1)), area((0, -40, -16), (0, yc, 0), 16, 4200, (1, 1, 1))]}; [setattr(o, "visible_glossy", False) for o in S["lg"]["C"][2:]]; col = D.collections.new("tyre"); [col.objects.link(o) for o in (*S["rig"], *S["dfm"], *S["body"], *[q for a in S["stud"] for q in a[:2]])]                    # lamps that shine in the rubber are not mirrored in the lake
    for o in list(S["lg"]["A"]): c = o.copy(); c.data = o.data; link(c); c.visible_glossy = False; col2 = D.collections.new("lake"); [col2.objects.link(q) for q in (S["lake"], *[m[0] for m in S["mark"]])]; c.light_linking.receiver_collection = col2; o.light_linking.receiver_collection = col; S["lg"]["A"].append(c)
    S["lg"]["D"] = [S["lg"]["A"][1], *S["lg"]["A"][3:], area((-140, 30, 110), (40, 0, 20), 60, 210000, (1, .98, .95))]; S["lg"]["D"][-1].light_linking.receiver_collection = col
    S["cam"] = Cam(30)
def moving(t):
    """where the axle is"""
    if t < CUTS[1]: return keys(t, (-.6, -84.), (3.6, -8.))
    if t < CUTS[2]: q = (t - CUTS[1]) / (CUTS[2] - CUTS[1]); return -46. + 90. * q
    if t < CUTS[3]: q = (t - CUTS[2]) / (CUTS[3] - CUTS[2]); return -12.2 + 24.6 * (q + .035 * math.sin(2 * math.pi * q) * 1.2)
    return keys(t, (CUTS[3] - .8, 8.), (CUTS[4] + 1.2, 86.))
def frame(t):
    ti = bpy.context.scene.frame_current / 25. + 1e-6; sh = sum(ti >= c for c in CUTS[1:4]); lo, hi = CUTS[sh] - (0 if sh else 1), CUTS[sh + 1] - 1e-4; t = min(max(t, CUTS[sh] if sh else -1), hi); X = moving(t); X0 = moving(min(max(ti, lo), hi)); cut = sh == 2; k0 = math.floor(X0 / RT / AN); near = {(k0 + j) % 21: k0 + j for j in (-2, -1, 0, 1)}
    for g in "ABCD": [setattr(o, "hide_render", o not in S["lg"]["ABCD"[sh]]) for o in S["lg"][g]]
    S["gf"].default_value = (1., .8, .15, 1.)[sh]
    S["lake"].hide_render = sh in (1, 2); [setattr(o, "hide_render", sh != 1) for o in S["under"]]; [setattr(o, "hide_render", not cut) for o in (S["blk"], S["back"], *S["veil"], S["ctr"], S["lin"], S["cfa"], S["nyl"][0], *[c[0] for c in S["cord"]], *S["cst"], *S["cbub"])]
    for i, o in enumerate(S["rig"]): o.hide_render = cut or i in near; o.location = (X, 0, H); o.rotation_euler = (0, -(i * AN - X / RT), 0)
    for j, o in enumerate(S["dfm"]):
        o.hide_render = cut
        if not cut: ph, y, r, ro = S["def"]; x, y, z = press(ph + (k0 - 2 + j) * AN, y, r, ro, X); o.data.vertices.foreach_set("co", np.stack([x, y, z], -1).astype("f4").ravel()); o.data.update()
    for o in S["body"]: o.hide_render = cut; o.location = (X, 0, H)
    w = 2 * math.pi * RT
    for b, p, u, y in S["stud"]:
        b.hide_render = p.hide_render = cut; v = u + w * round((X0 - u) / w)
        if not cut: place(b, v, y, X); p.matrix_world = b.matrix_world
    for o, x, y, s in S["mark"]:
        q = cl((x0 := x - X) / -1. + 7.3); o.hide_render = cut or q <= 0
        if not o.hide_render: s_ = s * out(q) * (1. if sh == 1 else 1.35); o.scale = (s_, s_, 1); o.location = (x, y, -.03 if sh == 1 else .012)
    if cut:
        yc, uc = S["yc"], S["uc"]; Q = X + uc; sh_ = lambda a: np.stack([a[0] - uc, np.broadcast_to(a[1], a[0].shape), a[2]], -1).astype("f4").ravel()
        for o, d, dy in ((S["ctr"], S["cdef"], 0), (S["cfa"], S["fdef"], 0), (S["lin"], S["ldef"], 0)): o.data.vertices.foreach_set("co", sh_(press(*d, Q))); o.data.update()
        ro = float(S["fdef"][3][0, 0])
        for o, ph, r in (*S["cord"], S["nyl"]): o.data.vertices.foreach_set("co", sh_(press(ph, yc - .006, r, ro, Q))); o.data.update()
        ph = uc / RT; a = [np.array(press(np.float64(ph + d), yc, ro, ro, Q)) for d in (-.004, .004)]; tn = math.atan2(a[1][2] - a[0][2], a[1][0] - a[0][0]); mid = (a[0] + a[1]) / 2
        for o in S["cst"]: o.location = (mid[0] - uc, yc - .024, mid[2]); o.rotation_euler = (0, math.pi - tn, 0)
    hit = 7.55; q = cl((X + hit) / 1.3) if cut else 0; e = out(q)
    for o, a, d in S["crack"]: o.hide_render = not cut or q <= 0; o.scale = (a * e + .001, 1, d * e + .001)
    S["crush"].hide_render = not cut or q <= 0; S["crush"].scale = (e + .001,) * 3
    if cut: q0 = next(i for i in range(4000) if moving(CUTS[2] + i * .001) > -hit) * .001 + CUTS[2]
    for o, v, w_, d in S["chip"]:
        s = t - q0 - d if cut else -1; o.hide_render = s <= 0 or not cut
        if s > 0: z = v[2] * s - 2.6 * s * s; o.location = (v[0] * s, S["yc"] - .02 + v[1] * s, max(z, -.0 if v[1] * s > -.05 else -9)); o.rotation_euler = (w_[0] * s * 2, w_[1] * s * 2, 0)
    c = S["cam"]
    if sh == 0: c.at((keys(t, (0, 62.), (2.9, 47.)), -11., keys(t, (0, 6.5), (2.9, 4.6))), (X * .55 - 2, 0., keys(t, (0, 17.), (2.9, 15.))), 40, focus=(X + 20, 0, 8), fstop=2.2)
    elif sh == 1: q = (t - CUTS[1]) / (CUTS[2] - CUTS[1]); c.at((lerp(9, -7, q), lerp(-7, -3, q), -50.), (lerp(1.5, -1.5, q), 0, 0), 44, focus=(0, 0, 0), fstop=2.8, upv=(1, 0, 0))
    elif sh == 2: q = (t - CUTS[2]) / (CUTS[3] - CUTS[2]); yc = S["yc"]; c.at((lerp(-9.5, 6.5, q), yc - keys(q, (0, 19.), (.36, 14.), (.7, 14.), (1, 17.5)), lerp(6.4, 4.6, q)), (0, yc + .6, keys(q, (0, .5), (.35, -.1), (.75, -.1), (1, .4))), 33., focus=(0, yc, 0), fstop=2.8)
    else: c.at((keys(t, (11.7, -58.), (13.6, -52.)), -15., keys(t, (11.7, 21.), (13.6, 25.))), (X * .42 - 2, 0, keys(t, (11.7, 5.), (13.6, 10.))), 42, focus=(X * .5 - 10, 0, 0), fstop=2.8)
