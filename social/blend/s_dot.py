"""Still: the date code on a tyre's side, ringed with a tyre marker. Unit: centimetres."""
from kit import *
import numpy as np
DUR = 1; SPP = 96; SIZE = (1080, 1350); S = {}; R0 = 26.8
def prof(v):
    z = 1.5 * (1 - (v / 6.4) ** 2) - 1.5; z = z + .10 * np.exp(-((v - 2.55) / .10) ** 4) + .10 * np.exp(-((v + 2.35) / .13) ** 4) + .16 / (1 + np.exp(-(v - 3.9) / .05)) - .12 / (1 + np.exp((v + 3.6) / .06)); return z
def put(co):
    u, v, h = co[:, 0], co[:, 1], co[:, 2]; a = u / R0; r = R0 + v; return np.stack([r * np.sin(a), r * np.cos(a) - R0, prof(v) + h], 1)
def add(me, m, u=0., v=0., h=0.):
    co = lambda c: put(c + np.array((u, v, h))); warp(me, co); me.materials.append(m); return shade(obj("t", me), 40)
SITE = os.environ.get("SITE")
def scene():
    world("studio", .9, rot=2.2, tint=(1., .97, .90)); bpy.context.scene.render.film_transparent = True; rng = np.random.default_rng(8)
    rb = mat("rubber", (.022, .022, .023), .52, 0, Specular_IOR_Level=.5); n, l, b = nodes(rb); g = N(n, "NewGeometry"); c = N(n, "TexCoord")
    ns = N(n, "TexNoise"); ns.inputs["Scale"].default_value = 26; ns.inputs["Detail"].default_value = 9; ns.inputs["Roughness"].default_value = .7; l.new(c.outputs["Object"], ns.inputs["Vector"]); big = N(n, "TexNoise"); big.inputs["Scale"].default_value = .55; big.inputs["Detail"].default_value = 6; l.new(c.outputs["Object"], big.inputs["Vector"])
    mr = N(n, "MapRange"); mr.inputs[1].default_value = .35; mr.inputs[2].default_value = .68; mr.inputs[3].default_value = .40; mr.inputs[4].default_value = .70; l.new(big.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"])
    ao = N(n, "AmbientOcclusion"); ao.inputs["Distance"].default_value = .35; ao.samples = 8; iv = N(n, "MapRange"); iv.inputs[1].default_value = .95; iv.inputs[2].default_value = .55; iv.inputs[3].default_value = 0.; iv.inputs[4].default_value = 1.; l.new(ao.outputs[1], iv.inputs[0]); mu = N(n, "Math", operation="MULTIPLY"); l.new(iv.outputs[0], mu.inputs[0]); l.new(big.outputs[0], mu.inputs[1]); m2 = N(n, "Math", operation="MULTIPLY"); m2.inputs[1].default_value = .42; l.new(mu.outputs[0], m2.inputs[0])
    mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.022, .022, .023, 1); mx.inputs[7].default_value = (.20, .185, .165, 1); l.new(m2.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"])      # dust sits where a cloth does not reach
    B = N(n, "Bump"); B.inputs["Strength"].default_value = .32; B.inputs["Distance"].default_value = .012; l.new(ns.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    nx, ny = 700, 900; me = grid(nx, ny, "side"); U, V = np.meshgrid(np.linspace(-15, 15, nx), np.linspace(-5.6, 5.6, ny)); U, V = U.ravel(), V.ravel(); fine = .0035 * np.sin(V * 2 * np.pi / .055) * (np.abs(V) < 2.3)
    hat = .035 * np.clip(np.sin((U + V * .55) * 2 * np.pi / .16) * 2, -1, 1) * ((V > 2.75) & (V < 3.75)); lug = -.0 * U; setv(me, put(np.stack([U, V, fine + hat + lug], 1))); obj("side", me, rb)
    T = lambda s, size, u, v, d=.055, tr=1.06, f="LiberationSansNarrow-Bold.ttf", al="CENTER": add(text(s, size, f, d, .010, tr, align=al), rb, u, v)
    if SITE:
        wl = mat("wl", "#e9e5dc", .62, 0, Specular_IOR_Level=.35); grime(wl, 7., .10, .10); u0 = lambda st, u: add(text(st, 1.16, "LiberationSans-Bold.ttf", .085, .010, 1.0), wl, u, .30)
        u0("205/55 R16", -.72); u0("91H", 4.20)
    else: T("DOT  9A2L", .70, -1.42, .35); T("205/55 R16 91H", 1.02, 7.0, -1.35 - 1.9, .06)
    T("TREADWEAR 340  TRACTION A  TEMPERATURE A", .27, 1.0, -1.05, .035, 1.12); T("STANDARD LOAD   MAX PERMISSIBLE INFLATION 350 kPa (51 PSI)", .25, 2.4, -1.72, .035, 1.12); T("TUBELESS", .34, 6.5, 1.85, .04, 1.2); T("RADIAL", .34, -2.2, 1.85, .04, 1.2); T("OUTSIDE", .62, 6.2, 4.55, .05, 1.3)
    # raised oval round the date
    el = lambda a, b_, w: [((a + s * w) * math.copysign(abs(math.cos(t)) ** .8, math.cos(t)), (b_ + s * w) * math.copysign(abs(math.sin(t)) ** .8, math.sin(t))) for s in (0,) for t in np.linspace(0, 2 * math.pi, 120, endpoint=False)]
    def ringmesh(a, b_, w, h, bev=.012):
        def f(bm):
            o, i = el(a + w, b_ + w, 0), el(a, b_, 0); rows = [[bm.verts.new((x, y, z)) for x, y in P] for P, z in ((o, -.02), (o, h - bev), (el(a + w - bev, b_ + w - bev, 0), h), (el(a + bev, b_ + bev, 0), h), (i, h - bev), (i, -.02))]
            for A, B_ in zip(rows, rows[1:]):
                for k in range(len(A)): bm.faces.new((A[k], A[(k + 1) % len(A)], B_[(k + 1) % len(A)], B_[k]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return bm_mesh("oval", f)
    if not SITE: add(ringmesh(1.42, .66, .055, .05), rb, 2.05, .35)
    # hair-thin rubber left by the mould's air holes
    for u, v, L in ((-1.6, -.72, .5), (5.1, .1, .42), (-7.4, -1.0, .6), (.35, 2.1, .34), (4.3, -2.0, .5)):
        a = rng.uniform(0, 6.28); P = [(u + math.cos(a) * L * .55 * q ** 2, v + math.sin(a) * L * .55 * q ** 2, L * (q - .28 * q * q)) for q in np.linspace(0, 1, 9)]; tube([tuple(p) for p in put(np.array(P))], .032, "hair", m=rb, res=4, taper=[1.25, 1, .95, .95, .95, .95, .95, .9, .7])
    # the date rubbed over with a yellow marker, the way tyre shops do it: colour on the raised faces only, thin at the edges
    ch = mat("marker", "#ffc814", .5); n, l, b = nodes(ch); gg = N(n, "TexCoord"); w = N(n, "TexNoise"); w.inputs["Scale"].default_value = 16.; w.inputs["Detail"].default_value = 8; w.inputs["Roughness"].default_value = .72; mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (.45, 1.6, 1.); mp.inputs["Rotation"].default_value = (0, 0, .25); l.new(gg.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], w.inputs["Vector"])
    nm = N(n, "NewGeometry"); sp = N(n, "SeparateXYZ"); l.new(nm.outputs["Normal"], sp.inputs[0]); up = N(n, "MapRange"); up.inputs[1].default_value = .55; up.inputs[2].default_value = .92; l.new(sp.outputs[2], up.inputs[0]); wr = N(n, "MapRange"); wr.inputs[1].default_value = .30; wr.inputs[2].default_value = .40; l.new(w.outputs[0], wr.inputs[0]); mu = N(n, "Math", operation="MULTIPLY"); l.new(up.outputs[0], mu.inputs[0]); l.new(wr.outputs[0], mu.inputs[1]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.022, .022, .023, 1); mx.inputs[7].default_value = (*hexc("#ffab00"), 1); l.new(mu.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"])
    if not SITE: d = obj("date", warp(text("3524", .84, "LiberationSansNarrow-Bold.ttf", .065, .010, 1.12), lambda c: put(c + np.array((2.05, .35, 0)))), ch, 40)
    area((-22, 9, 6.5), (1, 0, 0), 5, 15000, (1, .95, .88)); area((4, 17, 20), (2, 0, 0), 7, 2100, (1, .93, .78)); area((20, 3, 8), (2, 0, 0), 8, 2600, (.85, .92, 1)); area((3, -16, 10), (2, 0, 0), 9, 700, (1, .97, .93)); S["cam"] = Cam(30)
def frame(t):
    if SITE: return S["cam"].at((1.0, -11.8, 19.0), (.95, .95, -.2), 34.5, focus=(1., .3, 0), fstop=1.4, roll=math.radians(-3))
    S["cam"].at((.7, -10.2, 15.0), (.70, 1.72, -.2), 29.5, focus=(2.0, .3, 0), fstop=.7, roll=math.radians(-4))
def marks(): return where([tuple(p) for p in put(np.array([[1.55, .35, .1], [2.65, .35, .1], [2.05, 1.4, .1], [1.2, -.3, .1], [2.9, -.3, .1]]))])
