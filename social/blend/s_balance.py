"""Why there are little weights on a wheel: a wheel on a balancing machine shakes, and so does the coffee on the machine; stopped, its heavy side swings down, a small weight is clipped on at the top; now it runs smoothly and the coffee stands still. Units: cm, axle = y, the wheel looks at -y."""
from kit import *
import numpy as np
from scipy.special import jv, jnp_zeros
import s_wheel as WH
from s_tyre import RAD
DUR = 13.0; SPP = 40; SHUTTER = .5; S = {}; CUTS = (0., 4.6, 7.1); BG = "#a4cfc1"; TAU = 2 * math.pi; RPS = 2.1
CUP = (1.5, 25., 72.6); RC, LEVEL = 3.72, 8.25; NR, NA = 90, 144
CL = [((0., 0.), (0., .0))]
def scene():
    rng = np.random.default_rng(8); WH.scene(); sc = bpy.context.scene; sc.render.film_transparent = False; bg = hexc(BG); sc.world = D.worlds.new("w2"); world("studio", .55, rot=2.2, tint=(1., .99, .97), bg=bg); R = S["R"] = link(D.objects.new("wheel", None)); R.location = (0, 0, RAD)
    for o in list(D.objects):
        if o.type in ("LIGHT", "CAMERA") or o.name.startswith(("caliper", "well", "rotor", "hat", "cap", "nut")): D.objects.remove(o)
        elif o is not R and o.type == "MESH": o.parent = R; o.location = (0, 0, -RAD)
    for m in D.materials:                                             # rings and rust follow the turning wheel
        if not m.use_nodes: continue
        nn, l, *_ = m.node_tree.nodes, m.node_tree.links
        for x in [x for x in nn if x.type == "NEW_GEOMETRY"]:
            to = [k_.to_socket for k_ in x.outputs["Position"].links]
            if to: tc = N(nn, "TexCoord"); [l.new(tc.outputs["Object"], q) for q in to]
    for x in D.materials["face"].node_tree.nodes:
        if x.type == "BUMP": x.inputs["Strength"].default_value = .025
    M = S["M"] = link(D.objects.new("machine", None))
    red = grime(mat("paint", (.52, .050, .030), .32, 0, Coat_Weight=.6, Coat_Roughness=.10), .8, .05); blk = grime(mat("black", (.016, .016, .017), .42), 1.5, .08); st = grime(mat("steel", (.56, .57, .59), .24, 1.), 1.5, .02); zn = grime(mat("zinc", (.50, .52, .55), .36, 1.), 2.5, .05)
    # cabinet with a tray on top
    o = obj("cab", box(66, 40, 130, 2.6, 6), red, 40, M); o.location = (3, 34, 7)
    for x, y, a, b in ((3, 14.9, 65, 1.4), (3, 53.1, 65, 1.4), (-28.9, 34, 1.4, 38), (34.9, 34, 1.4, 38)): q = obj("lipc", box(a, b, 3.2, .5, 4), red, 40, M); q.location = (x, y, 73.2)
    q = obj("mat", box(61.5, 36.2, .5, .1, 2), blk, 40, M); q.location = (3, 34, 72.25)
    for x in (-19.5, -9.): q = obj("div", box(.7, 36.2, 2.6, .2, 3), red, 40, M); q.location = (x, 34, 73.4)
    # shaft, flange and the quick nut in front of the wheel; the edge of the rim, which the tyre hid until now
    cy = lambda prof, m, n=120, p=M: obj("turn", WH.lathe_y(prof, n), m, 35, p); S["shaft"] = [cy([(0, 15), (4.6, 15), (4.6, 9), (11.5, 8.6), (11.8, 8.2), (11.8, 6.6), (11.4, 6.2), (2.0, 6.0), (2.0, -16.5), (1.7, -16.9), (0, -16.9)], WH.turned(mat("flangeplate", (.50, .51, .53), .3, 1.), .22, .36, .03), 160, R)]
    nt = [cy([(0, -14.6), (3.3, -14.6), (3.7, -14.2), (4.1, -11.), (6.2, -8.4), (6.8, -7.4), (6.8, -4.8), (0, -4.8)], blk, 160, R)]
    for s_ in (-1, 1): o = obj("wing", box(9.6, 2.3, 2.7, .9, 6), blk, 50, R); o.location = (s_ * 6.6, -12.7, 0); nt.append(o)
    for o in S["shaft"] + nt[:1]: o.location = (0, 0, -RAD)
    fl = cy([(19.95, -7.7), (20.15, -8.6), (20.5, -9.5), (20.95, -10.08), (21.45, -10.34), (21.9, -10.30), (22.10, -10.05), (22.08, -9.6), (21.6, -9.0), (20.6, -8.0), (19.95, -7.7)], mat("flange", (.74, .75, .77), .22, 1., Coat_Weight=.4), 360, R); fl.location = (0, 0, -RAD)
    # loose weights in the tray
    def weight(name, gr, half):
        """an arc of zinc with a spring clip, made for the edge of the rim; lies in the wheel's plane, middle at the top"""
        g = link(D.objects.new(name, None)); f = lambda r, d: (r * math.sin(math.radians(d)), r * math.cos(math.radians(d)))
        ot = [f(21.80, d) for d in np.linspace(-half, half, 30)] + [f(20.70, d) for d in np.linspace(half - .5, -half + .5, 30)]; me = prism(ot, -11.10, -10.25, "wt", .22, 4); me.transform(Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); me.flip_normals(); a = obj("wt", me, zn, 40, g)
        ot = [f(22.32, d) for d in np.linspace(-1.9, 1.9, 12)] + [f(21.15, d) for d in np.linspace(1.9, -1.9, 12)]; me = prism(ot, -11.19, -9.7, "clip", .10, 3); me.transform(Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); me.flip_normals(); b = obj("clip", me, st, 40, g)
        t = obj("num", text(gr, .52, depth=.10, bevel=.012), zn, 40, g); t.rotation_euler = (math.pi / 2, 0, 0); q = math.radians(half * .60); t.location = (21.25 * math.sin(q), -11.12, 21.25 * math.cos(q)); t.rotation_euler = (math.pi / 2, q, 0); return g
    S["wt"] = weight("w30", "30", 6.2); S["wt"].parent = R
    for i in range(30):
        g = weight(f"l{i}", rng.choice(["10", "15", "20", "30", "5"]), rng.uniform(3.2, 6.5)); k = i % 2; g.parent = M; e = Euler((-math.pi / 2 + rng.normal(0, .14), rng.normal(0, .14), rng.uniform(0, TAU)), "XYZ"); g.rotation_euler = e; c0 = e.to_matrix() @ Vector((0, -10.7, 21.3)); g.location = Vector((-24.2 + 10.0 * k + rng.uniform(-2.2, 2.2), 20 + 28 * rng.random(), 73.1 + .55 * rng.random())) - c0
    # the mug
    G = S["mug"] = link(D.objects.new("mug", None)); G.parent = M; cer = mat("glaze", (.86, .84, .79), .16, 0, Coat_Weight=.5, Coat_Roughness=.05); o = obj("mugbody", lathe([(0, .35), (3.0, .35), (3.1, .02), (3.35, 0), (3.7, .25), (4.05, .9), (4.15, 2.), (4.15, 9.0), (4.10, 9.22), (3.95, 9.32), (3.80, 9.22), (3.74, 9.0), (3.72, 1.6), (3.2, .9), (0, .8)], 200), cer, 45, G)
    h = spline([(3.9, 0, 7.6), (5.2, 0, 8.0), (6.6, 0, 7.4), (7.1, 0, 5.4), (6.5, 0, 3.4), (5.2, 0, 2.4), (3.9, 0, 2.3)], 14); hd = tube(h, .52, "handle", m=cer, res=10); hd.parent = G; hd.scale = (1, 1.35, 1)
    decal("logo", lambda u, v: (4.165 * np.sin((u - .5) * 1.62 ), -4.165 * np.cos((u - .5) * 1.62), 4.7 + (v - .5) * 1.71), (.025, .024, .024), .35, 0, 120, 30, G); G.rotation_euler = (0, 0, -.42)
    cof = mat("coffee", (.030, .0105, .0035), .035, 0, Specular_IOR_Level=.5, Coat_Weight=.3, Coat_Roughness=.02); S["cof"] = o = fast(np.random.rand(NR * NA, 3), lattice(NR, NA), "coffee", cof); shade(o, 180); o.parent = G; r = np.linspace(0, 1, NR) ** .9 * (RC - .005); a = np.arange(NA) * TAU / NA; S["r"], S["a"] = np.meshgrid(r, a, indexing="ij")
    # a rim of light foam where the coffee meets the glaze
    b_ = bmesh.new(); bmesh.ops.create_icosphere(b_, subdivisions=2, radius=1.); me = D.meshes.new("bub"); b_.to_mesh(me); b_.free(); me.materials.append(mat("foam", (.38, .19, .075), .12, 0, Coat_Weight=.5, Transmission_Weight=.35)); [setattr(p_, "use_smooth", True) for p_ in me.polygons]; S["bub"] = []
    for i in range(210): q = rng.random(); rr = RC - .06 - abs(rng.normal(0, .10)) if i < 175 else RC - .3 - .5 * q; an = rng.uniform(0, TAU) if i % 3 else rng.normal(2.2, .5); s_ = rng.uniform(.018, .062); o = link(D.objects.new("bub", me)); o.parent = G; o.scale = (s_, s_, s_ * .7); S["bub"].append((o, rr - s_, an))
    area((-120, -90, 170), (0, 10, 50), 70, 330000, (1, .97, .93)); area((130, -80, 90), (0, 0, 45), 70, 120000, (.92, .96, 1)); area((-30, -240, 60), (0, 0, 40), 110, 200000, (1, .98, .95)); area((-75, 105, 150), (0, 20, 70), 60, 190000, (1, .98, .95)); area((105, -225, 5), (0, 0, RAD), 130, 88000, (1, .98, .96)); S["LB"] = [area((26, -85, 34), (0, -9, RAD + 18), 34, 2100, (1, .98, .96)), area((-22, -70, RAD + 92), (0, -9, RAD + 21), 44, 9000, (1, .97, .92))]
    # a window that mirrors in the coffee: broken by the ripples, whole when it is still
    C0 = Vector((CUP[0], CUP[1], CUP[2] + LEVEL)); v = Vector((17.5, 31., 27.2)).normalized(); mid = C0 + v * 130; rt = Vector((0, 0, 1)).cross(v).normalized(); upv = v.cross(rt)
    for i in (-1, 1):
        for j in (-1, 1): q = area(mid + rt * i * 4.6 + upv * (j * 5.6 + 1.5), C0, 8.2, 5000, (1, .985, .96), 10.2); q.rotation_mode = "QUATERNION"; q.rotation_quaternion = Matrix((rt, upv, v)).transposed().to_quaternion()
    S["cam"] = Cam(26)
K4 = [(m, n, jnp_zeros(m, n)[-1] / RC) for m, n in ((0, 3), (0, 4), (2, 3), (3, 2), (1, 1))]
def shake(t, k):
    """displacement of the machine: once a turn, with a rattle on top"""
    w = TAU * RPS * t; return k * np.array([.42 * math.cos(w) + .07 * math.sin(5 * w + 1.) + .05 * math.sin(7 * w), .05 * math.sin(3 * w), .30 * math.sin(w) + .06 * math.sin(4 * w + .6) + .05 * math.cos(6 * w)])
def frame(t):
    k = max(i for i in range(3) if t >= CUTS[i] - 1e-6); u = t - CUTS[k]; c = S["cam"]; on = t >= 5.75
    if k == 0: ph = TAU * RPS * t; amp = 1.
    elif k == 1: ph = -.30 * math.exp(-.75 * u) * math.cos(TAU * .50 * u + .5); amp = 0.
    else: q = cl(u / 2.0); ph = TAU * RPS * 2.0 * (q ** 3 - q ** 4 / 2) + (TAU * RPS * (u - 2.0) if u > 2.0 else 0.); amp = 0.
    d = shake(t, amp); S["M"].location = d; S["M"].rotation_euler = (0, .006 * amp * math.cos(TAU * RPS * t + .5), 0); S["R"].rotation_euler = (0, ph, 0); e = 1.55 * amp; S["R"].location = (d[0] + e * math.cos(ph), 0, RAD + d[2] + e * math.sin(ph)); W = S["wt"]
    for o in S["LB"]: o.hide_render = k != 1
    for o in (W, *W.children): o.hide_render = t < CUTS[1]
    if k == 1:
        a = io(cl((u + .15) / 1.22)); k_ = 1 - cl((u - 1.10) / .06); W.rotation_euler = (0, .12 * (1 - a) - ph * (1 - a), 0); W.location = Matrix.Rotation(-ph, 3, "Y") @ Vector(((1 - a) * 6.2, -(1 - a) * 7.5 - .55 * k_, (1 - a) * 8.2 + .16 * k_))
    else: W.location = (0, 0, 0); W.rotation_euler = (0, 0, 0)
    G = S["mug"]; w = TAU * RPS * t; G.location = (CUP[0] + amp * .10 * math.sin(3 * w), CUP[1] + amp * .08 * math.cos(2 * w), CUP[2] - .05 + amp * .10 * max(0, math.sin(4 * w))); G.rotation_euler = (amp * .012 * math.sin(4 * w), amp * .016 * math.sin(3 * w + .4), -.42)
    r, a = S["r"], S["a"]; f = TAU * 7.6 * t; z = 0 * r
    if amp:
        wt = ((0, .046, f, 0.), (1, .024, f * 1.31, .7), (2, .034, f * 1.12, .3), (3, .030, f * .93, 1.9), (4, .26, w, 0.))
        for i, h, om, p in wt: m, n, kk = K4[i]; z = z + amp * h * jv(m, kk * r) * np.cos(m * a + p + (w * .35 if m > 1 else 0.)) * math.cos(om + p)
    men = .07 * np.exp(-(RC - r) / .09); setv(S["cof"].data, np.stack([r * np.cos(a), r * np.sin(a), LEVEL + z + men], -1).reshape(-1, 3))
    for o, rr, an in S["bub"]: i, j = min(NR - 1, int(np.searchsorted(r[:, 0], rr))), int(an % TAU / TAU * NA) % NA; o.location = (rr * math.cos(an), rr * math.sin(an), LEVEL + z[i, j] + men[i, j] + .01)
    if k == 1: x = math.sin(-.02); c.at((-15 + 5 * cl(u / 2.5), -44, RAD + 27.5 - 1.5 * cl(u / 2.5)), (.3, -8, RAD + 20.3), 25, focus=(0, -9.8, RAD + 21), fstop=5.); return
    near, far = np.array([(CUP[0] - 17.5, CUP[1] - 31., 108.), (CUP[0] + 1.1, CUP[1] + .3, 78.1)]), np.array([(-98., -212., 88.), (4., 8., 39.5)]); z_ = io(cl((t - 1.15) / 2.35)) if k == 0 else 1 - io(cl((u - 1.7) / 2.6)); z_ = z_ ** 1.25 if k == 0 else z_ ** 1.25; A = near + (far - near) * z_; A[1] = near[1] + (far[1] - near[1]) * z_ ** .55; dr = .5 * noise1(t * .5, 1.) * (1 - z_) * 0 + (0 if k == 0 else -.9 * cl((u - 4.2) / 1.8) * 0); fo = np.array([CUP[0] - 1.5, CUP[1] - 3.5, 80.5]) * (1 - z_) + np.array([0, -9., 45.]) * z_; c.at(tuple(A[0]), tuple(A[1]), 25 + 4. * z_, focus=tuple(fo), fstop=4. + 4 * z_)
