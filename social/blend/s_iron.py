"""Why steam takes creases out of a shirt: a steam iron runs over a crumpled striped shirt; close up, steam loosens the bent threads and the hot plate presses them straight; the last stroke, the iron is stood up. Units: cm; the close-up at x = 1000 in mm-like units."""
from kit import *
import numpy as np
from s_velvet import hairs, move
TRIM = ((0, .55), (4.5, 5.35), (8.3, 8.7), (12.6, 13.4))
DUR = 13.4; SPP = 40; SHUTTER = .45; S = {}; CUTS = (0., 4.5, 8.7); OX, TAU = 1000., 2 * math.pi; PW, YC = 13., -1.6
PINK, GREEN = (.70, .115, .165), (.010, .115, .085)
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
W0 = 5.7
def half(y):
    """half width of the plate, y from the heel (0) to the tip (24)"""
    y = np.asarray(y, float); return np.where(y > 7, W0 * np.sqrt(np.clip(1 - np.clip((y - 7) / 17, 0, 1) ** 2.1, 0, 1)), W0 - .35 * np.clip((7 - y) / 7, 0, 1) ** 2)
def reach(d):
    """how far forward the plate goes at a distance d from its middle line"""
    return 7 + 17 * np.clip(1 - np.clip(np.abs(d) / W0, 0, 1) ** 2, 0, 1) ** (1 / 2.1)
X, Y = 40., 84.; NX, NY = 640, 1240; PLX = -6.4
UPS = 9.0                                                         # the iron stands up at the end
# strokes: line x, heel from, heel to, start, end
ST = ((2.6, -58., 34., .15, 2.15), (10.6, 34., -58., 2.55, 4.55), (-14.0, -58., 34., 8.75, 10.35))
def outline(k=1., n=120, sy=None):
    from shapely.geometry import Polygon
    y = np.r_[np.linspace(0, 7, 20), 7 + 17 * np.sin(np.linspace(0, math.pi / 2, 90))]; h = half(y); P = [(a, b) for a, b in zip(h, y)] + [(-a, b) for a, b in zip(h[::-1][1:], y[::-1][1:])]; q = Polygon(P).buffer(-1.3, quad_segs=12).buffer(1.3, quad_segs=12).exterior; L = np.array([q.interpolate(i / n, normalized=True).coords[0] for i in range(n)]); c = np.array([0, 9.5]); return (L - c) * [k, sy or k] + c
def loft(layers, name, m, parent, n=160, slope=.0, cap=True):
    """layers: (z, scale, scale along) of the plate's outline"""
    V = []
    for z, k, sy in layers: L = outline(k, n, sy); V.append(np.c_[L, z * (1 - slope * ss(np.clip(L[:, 1] / 24, 0, 1)))])
    V = np.concatenate(V); F = lattice(len(layers), n)[:, ::-1]; me = D.meshes.new(name); fc = [tuple(int(i) for i in f) for f in F]; k0 = len(V) - n
    if cap: fc += [tuple(range(k0, len(V))), tuple(range(n - 1, -1, -1))]
    me.from_pydata([tuple(map(float, v)) for v in V], [], fc); return obj(name, me, m, 40, parent)
def rgrid(w, d, pts, r, name, m, parent, res=28, power=2.6):
    """a thick bent bar: superellipse section w x d along a path"""
    P = np.array(spline(pts, 16)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); A = np.array([1., 0, 0]); B = np.cross(T, A); a = np.linspace(0, TAU, res, endpoint=False); cx = np.sign(np.cos(a)) * np.abs(np.cos(a)) ** (2 / power); cy = np.sign(np.sin(a)) * np.abs(np.sin(a)) ** (2 / power); s = np.linspace(0, 1, len(P)); wv = np.interp(s, *w)[:, None] / 2; dv = np.interp(s, *d)[:, None] / 2; V = P[:, None] + (wv * cx)[..., None] * A + (dv * cy)[..., None] * B[:, None]; o = fast(V.reshape(-1, 3), lattice(len(P), res), name, m); shade(o, 60); o.parent = parent; return o
def scene():
    rng = np.random.default_rng(12); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bg = hexc("#dc9d9c"); world("studio", .55, rot=.6, tint=(1., .985, .97), bg=bg)
    # ---- the shirt: threads carry their colour with them, so a crease bends the stripes
    x, y = np.linspace(-X / 2, X / 2, NX), np.linspace(-Y * .44, Y * .56, NY); GX, GY = np.meshgrid(x, y, indexing="ij"); h = 0 * GX; lx, ly = 0 * GX, 0 * GX
    for i in range(46):
        a = rng.normal(.0, .95) if i % 3 else rng.uniform(0, math.pi); k = rng.uniform(.45, 1.5); cx, cy = rng.uniform(-22, 22), rng.uniform(-40, 50); r1, r2 = rng.uniform(5, 15), rng.uniform(4, 10); p = rng.uniform(0, TAU); dx, dy = GX - cx, GY - cy; u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a); u = u + .5 * np.sin(.35 * v + p); g = np.exp(-(u / r2) ** 2 - (v / r1) ** 2); f = 1 - np.abs(np.sin(k * u / 2 + p)); f = f ** 1.6; am = rng.uniform(.45, 1.25) / k ** .5 * (1 if i % 2 else -.6); h += am * g * f; sh = .42 * am * g * np.sin(k * u + 2 * p); lx += sh * math.cos(a); ly += sh * math.sin(a)
    for i in range(7): a = rng.uniform(0, math.pi); k = rng.uniform(.10, .26); p = rng.uniform(0, TAU, 3); w = GX * math.cos(a) + GY * math.sin(a); h += .22 * np.sin(k * w + p[0]); lx += .30 * np.sin(k * w * 1.1 + p[1]); ly += .30 * np.sin(k * w * .9 + p[2])
    pl = ss((1.75 - np.abs(GX - PLX)) / .16); S.update(gx=GX, gy=GY, h=h - h.min() * .55, lx=lx, ly=ly, pl=pl, stiff=1 - .55 * ss((2.6 - np.abs(GX - PLX)) / 1.6))
    lin = mat("linen", (.86, .84, .80), .82, 0, Sheen_Weight=.35, Sheen_Roughness=.4, Specular_IOR_Level=.2); n, l, b = nodes(lin); at = N(n, "Attribute"); at.attribute_name = "cloth"; sx = N(n, "SeparateXYZ"); l.new(at.outputs["Vector"], sx.inputs[0])
    def math_(op, a, b_=None, c_=None):
        q = N(n, "Math"); q.operation = op
        for i, v in enumerate((a, b_, c_)):
            if v is None: continue
            if hasattr(v, "links"): l.new(v, q.inputs[i])
            else: q.inputs[i].default_value = v
        return q.outputs[0]
    pp = math_("PINGPONG", math_("ADD", sx.outputs[0], 400.), .80); wide = math_("SMOOTH_MIN", math_("MULTIPLY", math_("SUBTRACT", .32, pp), 24.), 1., .1); wide = math_("MAXIMUM", wide, 0.)
    th = N(n, "TexNoise"); th.noise_dimensions = "2D"; th.inputs["Scale"].default_value = 1.; th.inputs["Detail"].default_value = 3; mp = N(n, "VectorMath"); mp.operation = "MULTIPLY"; mp.inputs[1].default_value = (14., .7, 0); l.new(at.outputs["Vector"], mp.inputs[0]); l.new(mp.outputs[0], th.inputs["Vector"]); t2 = N(n, "TexNoise"); t2.noise_dimensions = "2D"; t2.inputs["Scale"].default_value = 1.; t2.inputs["Detail"].default_value = 3; m2 = N(n, "VectorMath"); m2.operation = "MULTIPLY"; m2.inputs[1].default_value = (.7, 14., 0); l.new(at.outputs["Vector"], m2.inputs[0]); l.new(m2.outputs[0], t2.inputs["Vector"]); slub = math_("ADD", math_("MULTIPLY", th.outputs[0], .5), math_("MULTIPLY", t2.outputs[0], .5)); val = N(n, "MapRange"); val.inputs[1].default_value = .36; val.inputs[2].default_value = .64; val.inputs[3].default_value = .84; val.inputs[4].default_value = 1.10; l.new(slub, val.inputs[0])
    mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.86, .83, .78, 1); mx.inputs[7].default_value = (*PINK, 1); l.new(wide, mx.inputs[0]); hs = N(n, "HueSaturation"); l.new(mx.outputs[2], hs.inputs["Color"]); l.new(val.outputs[0], hs.inputs["Value"]); l.new(hs.outputs[0], b.inputs["Base Color"]); wa = math_("SINE", math_("MULTIPLY", sx.outputs[0], TAU * 11)); wb = math_("SINE", math_("MULTIPLY", sx.outputs[1], TAU * 11)); hh = math_("ADD", math_("MULTIPLY", math_("MULTIPLY", wa, wb), .5), math_("MULTIPLY", slub, 1.6)); B = N(n, "Bump"); B.inputs["Strength"].default_value = .35; B.inputs["Distance"].default_value = .03; l.new(hh, B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    o = S["cloth"] = fast(np.stack([GX, GY, h], -1).reshape(-1, 3), lattice(NX, NY, False), "cloth", lin); shade(o, 180); q = o.data.attributes.new("cloth", "FLOAT_VECTOR", "POINT"); q.data.foreach_set("vector", np.stack([GX, GY, 0 * GX], -1).astype("f4").ravel()); A = [o]
    # stitches along the button strip
    sy = np.arange(-36, 46, .27); P = [(PLX + s_ * 1.42, yy) for s_ in (-1, 1) for yy in sy]; S["sq"] = np.array(P); S["sti"] = hairs("stitch", np.zeros((len(P), 4, 3)), .030, .030, mat("sthread", (.80, .77, .72), .5)); A.append(S["sti"])
    # buttons of shell
    pr = mat("shell", (.80, .76, .72), .16, 0, Coat_Weight=1., Coat_Roughness=.05, Thin_Film_Thickness=420., Thin_Film_IOR=1.5); S["but"] = []
    bm = lathe([(0, .10), (.30, .10), (.42, .16), (.52, .20), (.60, .16), (.62, .08), (.56, .0), (0, 0)], 80)
    for yb in (-24., -13., -2., 9., 20., 31.):
        g = link(D.objects.new("button", None)); o = obj("disc", bm.copy(), pr, 50, g); hl = mat("hole", (.05, .04, .04), .8); tr = mat("bthread", (.82, .79, .74), .5)
        for i in range(4): a_ = math.pi / 4 + i * math.pi / 2; q = obj("hole", lathe([(0, .108), (.062, .108), (.062, .09), (0, .09)], 24), hl, 40, g); q.location = (.14 * math.cos(a_), .14 * math.sin(a_), 0); A.append(q)
        for s_ in (-1, 1): q = tube([(s_ * .10, -.10, .10), (s_ * .10, -.06, .150), (s_ * .10, .06, .150), (s_ * .10, .10, .10)], .030, "bt", m=tr); q.parent = g; A.append(q)
        S["but"].append((g, yb)); A.append(o); g.rotation_euler = (0, 0, rng.uniform(-.5, .5))
    # ---- the iron: polished plate, dark skirt, green enamel, cream handle, brass dial
    I = S["iron"] = link(D.objects.new("iron", None)); plate = mat("plate", (.72, .73, .75), .16, 1.); skirt = mat("skirt", (.02, .021, .022), .4); en = mat("enamel", GREEN, .18, 0, Coat_Weight=1., Coat_Roughness=.04); cr = mat("cream", (.80, .70, .54), .30, 0, Coat_Weight=.5, Coat_Roughness=.08); br = grime(mat("brass", (.80, .53, .20), .25, 1.), 1.5, .05)
    A += [loft([(0, .955, .97), (.04, .985, .99), (.14, 1., 1.), (.34, 1., 1.), (.42, .985, .99)], "plate", plate, I), loft([(.42, .955, .97), (1.15, .955, .97)], "skirt", skirt, I), loft([(1.15, .93, .955), (1.22, .965, .975), (1.45, .985, .985), (2.6, .975, .975), (3.9, .925, .945), (5.0, .83, .885), (5.9, .69, .79), (6.45, .50, .65), (6.7, .28, .42)], "body", en, I, slope=.30)]
    A += [rgrid(([0, .12, .3, .7, .88, 1], [3.6, 2.9, 2.6, 2.6, 3.0, 4.0]), ([0, .12, .3, .7, .88, 1], [2.8, 2.3, 2.1, 2.1, 2.3, 2.6]), [(0, 2.6, 4.7), (0, 1.5, 7.6), (0, 2.0, 10.0), (0, 4.6, 11.4), (0, 9.0, 11.7), (0, 13.4, 11.1), (0, 16.6, 9.0), (0, 17.6, 6.6), (0, 17.4, 4.0)], 0, "handle", cr, I)]
    dl = obj("dial", lathe([(0, 0), (2.15, 0), (2.15, .55), (2.0, .75), (0, .80)], 90), br, 40, I); dl.location = (0, 9.6, 6.02); dl.rotation_euler = (-.10, 0, 0); A.append(dl)
    for i in range(30): a_ = TAU * i / 30; q = obj("rib", box(.10, .14, .5, .03, 2), br, 40, dl); q.location = (2.15 * math.cos(a_), 2.15 * math.sin(a_), .30); q.rotation_euler = (0, 0, a_); A.append(q)
    q = obj("btn", lathe([(0, 0), (.62, 0), (.62, .5), (.5, .62), (0, .66)], 48), br, 40, I); q.location = (0, 11.2, 12.55); q.rotation_euler = (-.12, 0, 0); A.append(q)
    def heel(u, v): xx = (u - .5) * 6.3; zz = 2.95 + (v - .5) * 6.3 / 3.94; return xx, 0 * u - 0., zz
    # the name on the sides and on the heel lies on the enamel
    from mathutils.bvhtree import BVHTree
    bo = next(o for o in A if o.name.startswith("body")); T_ = BVHTree.FromPolygons([v.co[:] for v in bo.data.vertices], [tuple(p.vertices) for p in bo.data.polygons])
    def lay(org, dr):
        def f(u, v):
            O = org(u, v); out_ = np.zeros((*u.shape, 3))
            for i in np.ndindex(u.shape): p = T_.ray_cast(Vector([float(c[i]) for c in O]), Vector(dr))[0]; out_[i] = p - Vector(dr) * .02 if p else (0, 0, 3)
            return out_[..., 0], out_[..., 1], out_[..., 2]
        return f
    A.append(decal("logo", lay(lambda u, v: ((u - .5) * 6.2, 0 * u - 20., 2.75 + (v - .5) * 1.574), (0, 1, 0)), (.82, .72, .55), .35, 0, 90, 24, I)); LW = 8.4
    for s_ in (-1, 1): A.append(decal("logo", lay(lambda u, v, s_=s_: (0 * u + s_ * 30., 8.2 + s_ * (u - .5) * LW, 2.70 + (v - .5) * LW / 3.94), (-s_, 0, 0)), (.82, .72, .55), .35, 0, 90, 24, I))
    S["cord"] = hairs("cord", np.zeros((1, 40, 3)), .33, .33, mat("cordm", (.62, .50, .36), .7, 0, Sheen_Weight=.3)); A.append(S["cord"]); bs = obj("boot", lathe([(0, 0), (.75, 0), (.70, .4), (.48, 2.2), (.42, 2.6), (0, 2.6)], 40), skirt, 40, I); bs.location = (1.3, 1.6, 8.6); bs.rotation_euler = (math.pi / 2 - .35, 0, .10); A.append(bs)
    S["st"] = Steam(90, rng); A.append(S["st"].o); S["A"] = A
    # ---- close-up: real threads over and under, a crease that stands up
    n1, n2, k = 52, 40, 420; S["n1"], S["n2"], S["k"] = n1, n2, k; wh, pk = mat("yw", (.90, .865, .80), .62, 0, Sheen_Weight=.4), mat("yp", PINK, .62, 0, Sheen_Weight=.4); C = S["B"] = []
    col = [((i + 4) // 9) % 2 for i in range(n1)]; S["w0"] = [i for i in range(n1) if not col[i]]; S["w1"] = [i for i in range(n1) if col[i]]
    for nm, idx, m_ in (("wa", S["w0"], wh), ("wb", S["w1"], pk)): S[nm] = hairs(nm, np.zeros((len(idx), k, 3)), .150, .150, m_); C.append(S[nm]); tp = np.ones(k); e_ = 13; tp[:e_] = np.sqrt(np.clip(np.linspace(.06, 1, e_), 0, 1)); S[nm].data.attributes["radius"].data.foreach_set("value", np.tile(.150 * tp, len(idx)).astype("f4"))
    S["we"] = hairs("we", np.zeros((n2, k, 3)), .150, .150, wh); C.append(S["we"]); nf = 4200; S["fz"] = dict(u=rng.uniform(-9.5, 9.5, nf), v=rng.uniform(-6.2, 9.4, nf), a=rng.uniform(0, TAU, nf), L=rng.gamma(2.2, .15, nf), c=rng.normal(0, 1, (nf, 4))); S["fw"] = hairs("fz", np.zeros((nf, 9, 3)), .0075, .0045, mat("fzm", (.86, .80, .76), .6)); C.append(S["fw"])
    # the ply of a thread: lines round it
    for m_ in (wh, pk): n, l, b = nodes(m_); hi = N(n, "HairInfo"); g = N(n, "NewGeometry"); wv = N(n, "TexNoise"); wv.inputs["Scale"].default_value = 5.5; wv.inputs["Detail"].default_value = 4; l.new(g.outputs["Position"], wv.inputs["Vector"]); r_ = N(n, "MapRange"); r_.inputs[1].default_value = .3; r_.inputs[2].default_value = .7; r_.inputs[3].default_value = .80; r_.inputs[4].default_value = 1.12; l.new(wv.outputs[0], r_.inputs[0]); hs = N(n, "HueSaturation"); hs.inputs["Color"].default_value = b.inputs["Base Color"].default_value; l.new(r_.outputs[0], hs.inputs["Value"]); l.new(hs.outputs[0], b.inputs["Base Color"])
    P_ = S["pl2"] = link(D.objects.new("plate2", None)); w_ = PW / 2; cutm = mat("cutsteel", (.60, .61, .63), .34, 1.); n, l, b = nodes(cutm); g = N(n, "TexCoord"); mpg = N(n, "Mapping"); mpg.inputs["Scale"].default_value = (.6, 1, 40.); l.new(g.outputs["Object"], mpg.inputs[0]); nz = N(n, "TexNoise"); nz.inputs["Scale"].default_value = 1.; l.new(mpg.outputs[0], nz.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .10; B.inputs["Distance"].default_value = .02; l.new(nz.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    def front(pts, y0, y1, m, name, bev=0., parent=P_):                # outline in x-z, pulled away from the camera
        me = prism(pts, y0, y1, name, bev, 4); me.transform(Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); me.flip_normals(); o = obj(name, me, m, 40, parent); C.append(o); return o
    def rr(x0, x1, z0, z1, a, b_):                                     # a box outline with round corners: a below, b above
        q = []
        for cx, cz, rd, st in ((x1 - b_, z1 - b_, b_, 0), (x0 + b_, z1 - b_, b_, 90), (x0 + a, z0 + a, a, 180), (x1 - a, z0 + a, a, 270)): q += [(cx + rd * math.cos(math.radians(st + 90 * i / 10)), cz + rd * math.sin(math.radians(st + 90 * i / 10))) for i in range(11)]
        return q
    so = front(rr(-w_, w_, 0, 1.75, .85, .12), YC, 9, cutm, "sole", .03); HX = S["hx"] = np.array([-4.6, -2.3, 0., 2.3, 4.6])
    for x_ in HX: c = obj("c", lathe([(0, -1), (.36, -1), (.36, 3), (0, 3)], 40)); c.location = (x_, YC, 0); c.parent = P_; bpy.context.view_layer.update(); mods(so, ("BOOLEAN", {"object": c, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(c)
    shade(so, 40); dk2 = mat("chamber", (.10, .075, .06), .6, .4); front(rr(-w_ + .55, w_ - .55, 1.75, 3.55, .1, .1), YC + 1.2, 9, dk2, "back2"); front(rr(-w_ + .05, w_ - .05, 3.35, 3.9, .1, .12), YC, 9, cutm, "lid", .03)
    for x0 in (-w_ + .05, w_ - .65): front(rr(x0, x0 + .6, 1.70, 3.4, .05, .05), YC, 9, cutm, "wall", .02)
    front(rr(-w_ - .10, w_ + .10, 3.9, 4.7, .1, .1), YC, 9, skirt, "skirt2", .03); sh = front(rr(-w_ + .1, w_ - .1, 4.7, 11.5, .3, 2.6), YC, 9, en, "shell2", .05); c = obj("c", prism(rr(-w_ + .62, w_ - .62, 5.2, 10.98, .3, 2.2), -9, 3.4, "c")); c.data.transform(Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); c.data.flip_normals(); c.parent = P_; bpy.context.view_layer.update(); mods(sh, ("BOOLEAN", {"object": c, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(c); shade(sh, 40)
    front(rr(-w_ + .60, w_ - .60, 5.18, 11.0, .3, 2.2), 3.36, 3.5, mat("tank", (.78, .74, .66), .5, 0, Emission_Color=(.80, .78, .70), Emission_Strength=.55), "tankback"); front(rr(-w_ + .63, w_ - .63, 5.21, 8.6, .3, .06), YC + .06, 3.34, mat("water", (.45, .76, .90), .02, 0, Transmission_Weight=1., IOR=1.12, Emission_Color=(.35, .65, .80), Emission_Strength=.10), "water")
    S["st2"] = Steam(120, rng, name="steam2"); C.append(S["st2"].o)
    S["LA"] = [area((-60, 30, 62), (0, 4, 0), 26, 82000, (1., .97, .92)), area((50, -30, 60), (0, 0, 0), 40, 26000, (.94, .97, 1.)), area((10, 90, 50), (0, 10, 0), 50, 42000, (1., .97, .94))]; S["LB"] = [area((OX - 34, 12, 17), (OX, 0, 0), 13, 13500, (1., .97, .92)), area((OX + 16, -30, 24), (OX, 0, 0), 20, 14500, (.94, .97, 1.)), area((OX + 6, 34, 20), (OX, 0, 0), 20, 9000, (1., .97, .94))]; S["cam"] = Cam(28)
def ironat(t):
    """place of the iron's heel, how high it is, how far it is tipped up"""
    if t < ST[1][3]:
        a = io(cl((t - ST[0][3]) / (ST[0][4] - ST[0][3]))); y = ST[0][1] + (30. - ST[0][1]) * (.15 * cl((t - ST[0][3]) / 2.) + .85 * a); x = ST[0][0]; q = io(cl((t - ST[0][4] + .25) / .6)); return x + (ST[1][0] - x) * q, y, 0., 0.
    if t < 8: a = io(cl((t - ST[1][3]) / (ST[1][4] - ST[1][3]))); return ST[1][0], 30. + (-58. - 30.) * a * .92, 0., 0.
    a = io(cl((t - ST[2][3] + .35) / (ST[2][4] - ST[2][3] + .35))); y = -52. + 80. * a; q = io(cl((t - 10.35) / 1.25)); up = io(cl((t - 10.75) / .95)); return ST[2][0] + (5.2 - ST[2][0]) * q, y + (-1.0 - y) * q, 7.5 * math.sin(math.pi * cl((t - 10.35) / 1.35)) ** .8 if t < 11.7 else 0., up
def frame(t):
    k = 0 if t < CUTS[1] else 1 if t < CUTS[2] else 2; c = S["cam"]
    for o in (*S["A"], *S["LA"]): o.hide_render = k == 1
    for o in (*S["B"], *S["LB"]): o.hide_render = k != 1
    if k != 1:
        GX, GY = S["gx"], S["gy"]; ix, iy, iz, up = ironat(t); m = 0 * GX; tt = t
        for i, (sx_, y0, y1, t0, t1) in enumerate(ST):
            if t < t0 - .4: continue
            d = GX - sx_; side = ss((W0 + .10 - np.abs(d)) / .7)
            if i == 1: py = iy if t < 8 else -60.; f = ss((GY - py + .2) / 1.6)
            else: py = iy if (t < ST[1][3] and i == 0) or (i == 2 and t < 10.35) else 60.; f = ss((py + reach(d) - GY + .3) / 1.6)
            m = np.maximum(m, side * f)
        m = np.maximum(m, S["pl"] * 0); calm = 1 - .965 * m; near = (ss((4.4 - np.abs(GX - PLX)) / 1.6) * .90 * (ss((t - 9.2) / 1.2) if k else 0.) + ss((4.0 - np.abs(GX - PLX)) / 1.6) * .40 * ss((t - .9) / 1.2)); calm = calm * (1 - np.clip(near, 0, .95)); H = S["h"] * calm * S["stiff"] + .10 * S["pl"]; xx = GX + S["lx"] * calm; yy = GY + S["ly"] * calm; setv(S["cloth"].data, np.stack([xx, yy, H], -1).reshape(-1, 3))
        def at(x, y): i = np.clip(((np.asarray(x) + X / 2) / X * (NX - 1)).astype(int), 0, NX - 1); j = np.clip(((np.asarray(y) + Y * .44) / Y * (NY - 1)).astype(int), 0, NY - 1); return np.stack([xx[i, j], yy[i, j], H[i, j]], -1)
        Q = S["sq"]; s = np.linspace(-.095, .095, 4); a = at(np.repeat(Q[:, 0], 4), (Q[:, 1:2] + s[None]).ravel()).reshape(len(Q), 4, 3); a[..., 2] += np.array([-.02, .022, .022, -.02]); move(S["sti"], a)
        for g, yb in S["but"]: p = at(np.array([PLX]), np.array([yb]))[0]; pu, pv = at(np.array([PLX + .5]), np.array([yb]))[0], at(np.array([PLX]), np.array([yb + .5]))[0]; g.location = p + [0, 0, .06]; nz = Vector(pu - p).cross(Vector(pv - p)).normalized(); g.rotation_euler = nz.to_track_quat("Z", "Y").to_euler()
        I = S["iron"]; e = up * (math.pi / 2 - .0); yaw = .62 * io(cl((t - 10.35) / 1.3)) if t > 8 else 0.; I.rotation_euler = Matrix.Rotation(yaw, 3, "Z") .__matmul__(Matrix.Rotation(e, 3, "X")).to_euler(); I.location = (ix, iy, .02 + iz + up * .15); bpy.context.view_layer.update(); M = I.matrix_world; a0 = np.array(M @ Vector((1.4, -.8, 9.3))); a1 = np.array(M @ Vector((1.8, -7., 11.5))); en_ = np.array([ix + 34., iy - 26., 6.]); u = np.linspace(0, 1, 40)[:, None]; C_ = (1 - u) ** 3 * a0 + 3 * (1 - u) ** 2 * u * a1 + 3 * (1 - u) * u * u * (en_ + [-14, 2, 10 - 8 * up]) + u ** 3 * en_; C_[:, 2] = np.maximum(C_[:, 2], .36); move(S["cord"], C_[None])
        z_ = cl(t / 4.6) if k == 0 else 1 - io(cl((t - 8.7) / 4.4)); c.at((-13 + 3 * z_, -58 + 2 * z_, 70 - 2 * z_), (.4, 1.5, 1.), 28, focus=(0, 0, 1), fstop=5.6)
        # steam from under the edge and off the warm cloth behind the iron
        q = S["st"]; T = 1.5; u = t / T + q.ph; p = u - np.floor(u); born = t - p * T; bx, by, on = np.zeros(q.n), np.zeros(q.n), np.zeros(q.n)
        for i in range(q.n): b_ = ironat(max(0., born[i])) if (k == 0 or born[i] >= CUTS[2]) else ironat(CUTS[2]); yy_ = q.u[i, 0] * 23.; w_ = float(half(yy_)); sd = 1 if q.u[i, 1] > .5 else -1; bx[i] = b_[0] + sd * w_ * .96; by[i] = b_[1] + yy_; on[i] = (b_[3] < .02 and b_[2] < .3) * (abs(ironat(max(0., born[i]) + .02)[1] - ironat(max(0., born[i]))[1]) > .12)
        P = np.stack([bx + q.r[:, 0] * .5 * p + np.sign(bx - np.where(on > 0, 0, 0)) * 0, by + 1.2 * p + q.r[:, 1] * .8 * p, .4 + 7.5 * p ** .8], -1); al = .46 * on * np.clip(p / .10, 0, 1) * (1 - p) ** 1.1
        if t > 11.7: w2 = q.u[:, 2] < .30; bt = 11.85 + .5 * q.u[:, 0]; pp = np.clip((t - bt) / 1.3, 0, 1); tip = np.array(M @ Vector((0, 9., -.4))); P = np.where(w2[:, None], tip + np.stack([-4.5 * pp + q.r[:, 0] * pp, -3. * pp + q.r[:, 1] * (.8 + pp), 2. + q.r[:, 2] * 3.5 + 5. * pp], -1), P); al = np.where(w2, .30 * np.clip(pp / .12, 0, 1) * (1 - pp) ** 1.2 * (t > bt), al); p = np.where(w2, pp, p)
        q.put(P, (2.2 + 7.5 * p ** .7) * q.s, al, .5 * p, c.o); return
    # ---- close-up
    u = t - CUTS[1]; px = keys(u, (.75, -16.), (3.7, 17.)); amp0 = 1 - .22 * io(cl((u - .25) / 1.0)); w_ = PW / 2
    def shape(x, y):
        """height of the cloth: a sharp fold that slants through the picture; where the plate has been it lies flat"""
        s_ = (x + .22 * y); f = np.exp(-np.abs(s_ - .7) / 1.15) * 2.5 + .50 * np.exp(-((s_ + 5.2) / 1.6) ** 2) - .35 * np.exp(-((s_ - 4.4) / 1.6) ** 2) + .55 * np.exp(-((s_ - 7.6) / 1.0) ** 2); f = f * (1 + .16 * np.sin(.4 * y)); left = 1 - ss((px + w_ + 1.4 - x) / 2.0); return f * left * amp0
    def thread(X_, Y_, up_): z = shape(X_, Y_); return np.stack([OX + X_ - .30 * z, Y_, z + up_], -1)
    flat = .115; a = np.linspace(-6.4, 9.6, S["k"]); p1 = np.arange(S["n1"]) * .37 - 9.4; p2 = np.arange(S["n2"]) * .40 - 6.2; b_ = np.linspace(-9.6, 9.8, S["k"]); X_, A_ = np.meshgrid(p1, a, indexing="ij"); A_ = A_ + .13 * np.sin(p1 * 57.)[:, None]; i_ = np.arange(S["n1"])[:, None]; W = thread(X_, A_, flat * np.cos(math.pi * (A_ + 6.2) / .40 + math.pi * i_)); move(S["wa"], W[S["w0"]]); move(S["wb"], W[S["w1"]]); Y_, B_ = np.meshgrid(p2, b_, indexing="ij"); j_ = np.arange(S["n2"])[:, None]; move(S["we"], thread(B_, Y_, -flat * np.cos(math.pi * (B_ + 9.4) / .37 + math.pi * j_)))
    F = S["fz"]; s = np.linspace(0, 1, 9)[None]; pr_ = np.where(F["u"] < px + w_, .30, 1.)[:, None]; L = F["L"][:, None]; cu = .09 * s * (1 - .3 * s); fx = F["u"][:, None] + L * s * np.cos(F["a"])[:, None] + cu * F["c"][:, 0:1] * np.sin(5 * s + F["c"][:, 1:2]); fy = F["v"][:, None] + L * s * np.sin(F["a"])[:, None] + cu * F["c"][:, 2:3] * np.sin(6 * s + F["c"][:, 3:4]); base = shape(F["u"], F["v"])[:, None]; move(S["fw"], np.stack([OX + fx - .30 * base, fy, base + .2 + pr_ * L * (.85 * s - .55 * s * s) * (.5 + .5 * np.abs(F["c"][:, 3:4]))], -1))
    S["pl2"].location = (OX + px, 0, .29); z_ = io(cl(u / 4.2)); c.at((OX - 4.5 + 6 * z_, -24.5 + 1. * z_, 10.6 - 1.4 * z_), (OX + .3, .2, 1.7), 27, focus=(OX + .2, -2.4, 1.2), fstop=3.6)
    # steam: out of the holes, through the threads, up in front of the cut
    q = S["st2"]; T = 1.25; v = t / T + q.ph; p = v - np.floor(v); born = u - p * T; pb = np.array([keys(float(x), (.75, -16.), (3.7, 17.)) for x in born]); hx = S["hx"][(q.u[:, 0] * 5).astype(int)]; on = np.clip((born + .6) / .3, 0, 1) * np.clip((4.0 - born) / .4, 0, 1); f1 = q.u[:, 1] < .62; x0 = pb + hx; P1 = np.stack([OX + x0 + q.r[:, 0] * (.10 + .8 * p) + .5 * p, np.full(q.n, YC - .05) - 1.4 * p, np.where(p < .22, 1.9 - 1.7 * p / .22, .25 + 5.2 * np.clip((p - .22) / .78, 0, 1) ** .9)], -1); P2 = np.stack([OX + pb + w_ + .6 + 1.6 * p + q.r[:, 0] * .9, -3. + 8. * q.u[:, 2], .5 + 4.8 * p ** .85], -1); P = np.where(f1[:, None], P1, P2); al = np.where(f1, .66, .46) * on * np.clip(p / .08, 0, 1) * (1 - p) ** 1.1; sz = np.where(f1, .55 + 3.4 * np.clip(p - .15, 0, 1) ** .8, 1.4 + 4.2 * p ** .7) * q.s; q.put(P, sz, al, .5 * p, c.o)
