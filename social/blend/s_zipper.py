"""How a zip closes: outside, then into the slider, teeth hooking in, the wedge parting them again. 1 unit = one tooth step."""
from kit import *
import numpy as np
DUR = 15.0; SPP = 34
P = 1.0; S0 = {}
def g(v):                                   # how far each side has moved outwards, v = steps above the slider's throat
    k = .30; w = .47 * k * math.log(1 + math.exp(min(60, (v - .30) / k))); return 6.2 * (1 - math.exp(-w / 6.2))
def dg(v): return (g(v + .02) - g(v - .02)) / .04
gv = np.vectorize(g)
def tooth(m):
    b = obj("body", box(1.5, .60, 1.55, .12, 3)); b.location.x = -1.45
    def part(me, x, y=0, z=0):
        o = obj("p", me); o.location = (x, y, z); return o
    neck = part(box(1.1, .40, 1.05, .1, 3), -.55); head = part(box(.98, .465, 1.25, .15, 4), .03)
    nib = part(lathe([(0, .30)] + [(.30 * math.sin(a), .30 * math.cos(a)) for a in [i * math.pi / 24 for i in range(1, 24)]] + [(0, -.30)], 24), 0.0, .235, 0); nib.scale = (.72, .75, 1.25)
    hol = part(lathe([(0, .30)] + [(.30 * math.sin(a), .30 * math.cos(a)) for a in [i * math.pi / 24 for i in range(1, 24)]] + [(0, -.30)], 24), 0.0, -.27, 0); hol.scale = (.86, .85, 1.4)
    slot = part(box(.9, 1.2, .42, .0), -2.0)
    bpy.context.view_layer.update()
    mods(b, *[("BOOLEAN", {"object": o, "operation": "UNION", "solver": "EXACT"}) for o in (neck, head, nib)], ("BOOLEAN", {"object": hol, "operation": "DIFFERENCE", "solver": "EXACT"}), ("BOOLEAN", {"object": slot, "operation": "DIFFERENCE", "solver": "EXACT"}), ("REMESH", {"mode": "VOXEL", "voxel_size": .026}), ("SMOOTH", {"factor": .5, "iterations": 7}))
    for o in (neck, head, nib, hol, slot): D.objects.remove(o)
    me = b.data; me.transform(Matrix.Translation((-1.45, 0, 0))); D.objects.remove(b); me.materials.clear(); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return me
def cut(me, m, z=0.):
    """the same part sawn through, the sawn face in a satin finish"""
    c = me.copy(); b = bmesh.new(); b.from_mesh(c); r = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, 0, z), plane_no=(0, 0, 1), clear_outer=True); es = [e for e in r["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]; f = bmesh.ops.holes_fill(b, edges=es, sides=0)["faces"]
    c.materials.append(m)
    for x in f: x.material_index = len(c.materials) - 1; x.smooth = False
    bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(c); b.free(); return c
def cloth(name, col, sheen=.25):
    """nylon shell: fine weave you only see close up"""
    m = mat(name, col, .46, 0, Sheen_Weight=sheen, Sheen_Roughness=.4, Specular_IOR_Level=.45); n, l, b = nodes(m); u = N(n, "UVMap"); u.uv_map = "UVMap"; mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1, 1, 1); l.new(u.outputs[0], mp.inputs[0])
    a = N(n, "TexWave", wave_type="BANDS", bands_direction="X"); a.inputs["Scale"].default_value = 3.2; c = N(n, "TexWave", wave_type="BANDS", bands_direction="Y"); c.inputs["Scale"].default_value = 3.2; l.new(mp.outputs[0], a.inputs[0]); l.new(mp.outputs[0], c.inputs[0]); mx = N(n, "Math", operation="MAXIMUM"); l.new(a.outputs[1], mx.inputs[0]); l.new(c.outputs[1], mx.inputs[1])
    B = N(n, "Bump"); B.inputs["Strength"].default_value = .16; B.inputs["Distance"].default_value = .04; l.new(mx.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
def tapemat():
    m = mat("tape", "#6d1020", .82, 0, Sheen_Weight=.4); n, l, b = nodes(m); u = N(n, "UVMap"); u.uv_map = "UVMap"; w = N(n, "TexWave", wave_type="BANDS", bands_direction="DIAGONAL"); w.inputs["Scale"].default_value = 3.1; w.inputs["Distortion"].default_value = .6; l.new(u.outputs[0], w.inputs[0])
    r = N(n, "ValToRGB"); r.color_ramp.elements[0].color = (*hexc("#4d0913"), 1); r.color_ramp.elements[1].color = (*hexc("#9a1b30"), 1); l.new(w.outputs[1], r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .7; B.inputs["Distance"].default_value = .06; l.new(w.outputs[1], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
def scene():
    world("studio", .55, rot=1.2, tint=(1, .97, .93)); brass = grime(mat("brass", (.83, .56, .23), .23, 1.0), 16, .03); S0["brass"] = brass
    steel = grime(mat("slider", (.86, .60, .27), .18, 1.0), 13, .02)
    me = tooth(brass); R = 34; S0["teeth"] = []; cutm = mat("cut", (.93, .72, .40), .42, 1.0); S0["mesh"] = (me, cut(me, cutm))
    for side in (-1, 1):
        for i in range(-R, R):
            o = obj("t", me); o.rotation_mode = "QUATERNION"; S0["teeth"].append((o, side, i + (0 if side < 0 else .5)))
    # tapes and quilted panels, one mesh each, reposed every frame
    S0["strips"] = []; tm = tapemat(); cm = cloth("shell", "#8e0f24", .12)
    for side in (-1, 1):
        pf = np.load(os.path.join(HERE, "..", "data", "puffer.npz")); pco = pf["co"].astype("f8")
        for kind, nx, ny, x0, x1 in (("tape", 26, 260, 1.55, 5.6), ("panel", int(pf["nx"]), int(pf["ny"]), 4.2, 26.)):
            m = grid(nx, ny, kind); o = obj(kind, m, tm if kind == "tape" else cm); X = np.linspace(0, 1, nx)[None, :].repeat(ny, 0).ravel(); Y = np.linspace(-34, 34, ny)[:, None].repeat(nx, 1).ravel(); X = x0 + (x1 - x0) * X
            uv = m.uv_layers["UVMap"].data; idx = np.empty(len(m.loops), "i4"); m.loops.foreach_get("vertex_index", idx); co = np.stack([X[idx], Y[idx]], 1).astype("f4"); uv.foreach_set("uv", co.ravel())
            if kind == "tape": Z = .16 * np.exp(-((X - 1.65) / .22) ** 2) * 1.0
            else:
                fl = pco if side > 0 else pco.reshape(ny, nx, 3)[::-1].reshape(-1, 3) * (1, -1, 1); x_ = fl[:, 0] / 21.8 * 21.8; X, Y, Z = x0 + x_, fl[:, 1] + (0 if side > 0 else -2.9), np.maximum(fl[:, 2], .0) * 1.0 + .32 - .5 * np.exp(-np.tile(np.arange(nx) * 21.8 / (nx - 1), ny) / .25)
                Xf = X.reshape(ny, nx)
            if kind == "panel": sb = o.modifiers.new("sub", "SUBSURF"); sb.levels = sb.render_levels = 1
            if kind == "tape": so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .22; so.offset = 0
            S0["strips"].append((m, side, X, Y, Z))
    li = grid(120, 200, "lining"); lo_ = obj("lining", li, cloth("lin", "#3a0710", .3)); u, v = np.meshgrid(np.linspace(-1, 1, 120), np.linspace(-1, 1, 200)); u, v = u.ravel() * 17, v.ravel() * 40; S0["lining"] = (li, u, v, -4.2 + .5 * np.sin(u * .8 + 1.5 * np.sin(v * .23)) + .35 * np.sin(v * .5 + u * .3)); setv(li, np.stack([u, v, S0["lining"][3]], 1)); uvl = li.uv_layers["UVMap"].data
    for p_ in uvl: p_.uv = (p_.uv[0] * 34, p_.uv[1] * 80)
    # slider: two plates, side walls, wedge
    half = [(1.15, -3.0), (2.15, -2.7), (2.45, -1.9), (2.52, -.6), (2.72, .6), (3.35, 2.0), (3.75, 3.0), (3.7, 3.45), (3.2, 3.7), (2.1, 3.62), (.9, 3.75)]
    def smooth(p, n=3):
        for _ in range(n): p = [q for a, b in zip(p, p[1:] + p[:1]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
        return p
    outl = smooth(half + [(-x, y) for x, y in half[::-1]], 2); E = S0["slider"] = link(D.objects.new("slider", None)); T = S0["top"] = link(D.objects.new("top", None)); T.parent = E
    lo = obj("low", prism(outl, -1.62, -1.02, "low", .16, 4), steel, 40, E); hi = obj("top", prism(outl, 1.02, 1.62, "hi", .20, 5), steel, 40, T)
    for sd in (-1, 1):                      # walls follow the outline, open in the middle for the tape
        w = [(x, y) for x, y in half[2:8]]; inner = [(x - .42, y) for x, y in w[::-1]]; pts = smooth([(sd * x, y) for x, y in w + inner], 2)
        obj("wl", prism(pts, -1.3, -.30, "wl", .08, 3), steel, 40, E); obj("wh", prism(pts, .30, 1.3, "wh", .08, 3), steel, 40, T)
    ys = [y / 10 for y in range(8, 36)]; W = [(g(y) - .52 * math.cos(math.atan(dg(y))) - .30 * math.sin(math.atan(dg(y))) - .08, y) for y in ys]; W = [(x, y) for x, y in W if x > .02]; tip = W[0][1] - .12
    wedge = [(0, tip)] + W[::2] + [(W[-1][0] - .06, 3.62), (W[-1][0] - .3, 3.72)]; wedge = wedge + [(-x, y) for x, y in wedge[:0:-1]]; S0["wedge"] = obj("wedge", prism(wedge, -1.2, 1.2, "wedge", .06, 3), steel, 40, E); S0["wm"] = (S0["wedge"].data, cut(S0["wedge"].data, cutm))
    # bail and pull tab with the word mark pressed in
    tube([(0, 2.3, 1.55), (0, 2.2, 2.25), (0, 1.4, 2.7), (0, -.2, 2.75), (0, -1.5, 2.6), (0, -2.0, 2.1), (0, -2.05, 1.55)], .30, "bail", m=steel, res=6).parent = T
    H = S0["hinge"] = link(D.objects.new("hinge", None)); H.parent = T; H.location = (0, 1.6, 2.35); tabm = grime(mat("tab", (.86, .60, .27), .20, 1.0), 13, .02)
    tab = obj("tab", prism(rrect(3.5, 11.5, 1.15, 14), -.28, .28, "tab", .13, 4)); hole = obj("hole", prism(rrect(1.7, 1.9, .55, 10), -1, 1, "hole")); hole.location = (0, 4.55, 0); bpy.context.view_layer.update(); mods(tab, ("BOOLEAN", {"object": hole, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(hole)
    tab.data.transform(Matrix.Translation((0, -4.55, 0))); L = 7.6; planar_uv(tab, lambda c: (1 - (-c.y - 1.75) / L, .5 - c.x / (L / 3.94) * (1 if c.z > 0 else -1)) if abs(c.z) > .2 else (-5, -5))
    tab.data.materials.clear(); tab.data.materials.append(engrave(tabm, depth=1., dist=.10, dark=.30)); shade(tab, 40); tab.parent = H
    S0["cam"] = Cam(30); area((-6, -4, 44), (0, 2, 0), 26, 5200, (1, .97, .93)); area((-16, 14, 26), (0, 0, 0), 14, 9000, (1, .95, .88)); area((20, -6, 18), (0, 0, 0), 9, 3600, (.86, .92, 1)); area((0, 30, 9), (0, 4, 0), 10, 4200, (1, .97, .94))
def pose(S, lift=0., tabang=-2.4, hy=1.6, tilt=0., section=0):
    S0["wedge"].data = S0["wm"][section]
    for o, side, i in S0["teeth"]:
        v = i - S; o.data = S0["mesh"][section]; o.location = (side * g(v), i, 0); q = Quaternion((0, 0, 1), -side * .86 * math.atan(dg(v)))
        o.rotation_quaternion = q; o.scale = (-side, 1, 1)
    for m, side, X, Y, Z in S0["strips"]: G = gv(Y - S); setv(m, np.stack([side * (X + G), Y, Z], 1))
    S0["slider"].location = (0, S, 0); S0["top"].location = (0, lift * .25, lift); S0["top"].rotation_euler = (tilt, 0, 0); S0["hinge"].location = (0, hy, 2.35); S0["hinge"].rotation_euler = (tabang, 0, 0)
def frame(t):
    c = S0["cam"]
    if t < 2.8:                             # outside: the slider comes up through the picture
        S = keys(t, (-.3, -17.), (2.8, 8.)); pose(S, 0, -2.45 + .05 * math.sin(t * 9)); y = keys(t, (0, -5.), (2.8, 3.)); c.at((-9 + t, y - 17, 27), (0, y + .5, 0), 34, focus=(0, S, 1.5), fstop=.55)
    elif t < 6.6:                           # the lid comes off, teeth run in from both sides
        u = t - 2.8; S = keys(u, (0, 8.), (1.0, 8.), (3.8, 12.6)); L = keys(u, (.15, 0.), (1.35, 30.)); pose(S, L, -2.45, 1.6, -L * .035); z = keys(u, (0, 27.), (3.8, 19.)); c.at((keys(u, (0, -3.), (3.8, 1.5)), S - keys(u, (0, 9.), (3.8, 5.)), z), (0, S + .4, 0), 30, focus=(0, S + .5, .3), fstop=.8)
    elif t < 9.8:                           # close: head drops into hollow
        u = t - 6.6; S = keys(u, (0, 12.), (3.2, 15.2)); pose(S, 60, section=1); a = keys(u, (0, 0.), (3.2, 1.)); c.at((lerp(-1.6, 1.0, a), S - lerp(3.4, 2.2, a), lerp(12.5, 10.2, a)), (0, S + .35, 0), 27, focus=(0, S + .2, 0), fstop=.8)
    elif t < 11.9:                          # back down: the wedge parts them
        u = t - 9.8; S = keys(u, (0, 15.), (.25, 15.), (2.1, 3.)); pose(S, 60); y = keys(u, (0, 14.5), (2.1, 5.)); c.at((5, y + 13, 20), (0, y + 1.5, 0), 32, focus=(0, S + 2, 0), fstop=.8)
    else:                                   # outside again, sideways: shut, and the tab falls over
        u = t - 11.9; S = keys(u, (0, -14.), (1.15, 4.)); x = cl((u - 1.12) / 1.5); sw = 1 - math.exp(-5.2 * x) * math.cos(9.5 * x) if x > 0 else 0; A = lerp(-2.62, .125, min(1.06, sw) if x < .5 else sw) ; A = min(A, .125 - .0 if x > .12 else A); pose(S, 0, A, lerp(1.6, -1.55, io(cl(x * 3)))); c.at((lerp(13, 9, cl(u / 3)), -2.4 + .5 * u, 37), (.2, -2.2 + .5 * u, 0), 44, focus=(0, 0, 2), fstop=1.1, roll=-math.pi / 2)
