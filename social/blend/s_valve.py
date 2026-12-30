"""What a pump does to a tyre valve: cap off, valve cut open, the pump's pin pushes the core down, air runs in, the spring shuts it. Unit: millimetres, z up = towards the hub, wheel axis = y."""
from kit import *
import numpy as np, s_key as K
from s_key import halves, solid, cyl
DUR = 14.4; SPP = 34; S = {}; YEL = "#ffc814"; TR = 1.9; NB = 460
def lathe_y(prof, n=360, a0=0., a1=2 * math.pi):
    """profile [(y, r)..] turned round the wheel's axle; the lowest point sits at z = 197 - r"""
    full = abs(a1 - a0) > 6.28; k = n if full else n + 1
    def f(b):
        R = [[b.verts.new((r * math.sin(a0 + (a1 - a0) * i / n), y, 197 - r * math.cos(a0 + (a1 - a0) * i / n))) for i in range(k)] for y, r in prof]
        for A, B in zip(R, R[1:] + R[:1]):
            for i in range(n): b.faces.new((A[i], A[(i + 1) % k], B[(i + 1) % k], B[i]))
        if not full: b.faces.new([r[0] for r in R]); b.faces.new([r[-1] for r in R][::-1])
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return bm_mesh("ring", f)
def thread(r, z0, z1, pitch=.85, dep=.28): n = int((z1 - z0) / pitch * 8); return [(r - dep * (.5 - .5 * math.cos(2 * math.pi * i / 8)) * cl(min(i, n - i) / 4), z0 + (z1 - z0) * i / n) for i in range(n + 1)]
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; vs.exposure = -.25      # keeps the section's yellow yellow
    world("studio", .50, rot=2.2, tint=(1., .98, .94), bg=hexc("#ffc814")); rng = np.random.default_rng(3)
    brass = grime(mat("brass", (.88, .62, .26), .22, 1.), 4., .04); bcut = mat("bcut", (.90, .62, .24), .5, .55); steel = grime(mat("steel", (.72, .73, .76), .22, 1.), 3., .03); scut = mat("scut", (.52, .55, .60), .5, .5); rub = grime(mat("rub", (.016, .016, .017), .50), 4., .05, .10); rcut = mat("rcut", (.045, .045, .05), .8); alu = grime(mat("alu", (.40, .42, .45), .34, .9, Coat_Weight=.6, Coat_Roughness=.12), 3., .03); acut = mat("acut", (.60, .63, .68), .5, .5); red = mat("seal", "#c8321f", .45, 0, Subsurface_Weight=.1); redc = mat("sealc", "#e0563f", .6); tyc = mat("tyc", (.055, .055, .058), .85)
    back = mat("back", "#ffc814", .85, 0, Emission_Color=hexc("#ffc814"), Emission_Strength=.72); pf = [(-900, -330), (260, -330)] + [(260 + 420 * math.sin(a), 90 - 420 * math.cos(a)) for a in np.linspace(.08, math.pi / 2, 24)] + [(680, 1500)]
    def sweep(b):
        A, B_ = [[b.verts.new((x, y, z)) for y, z in pf] for x in (-2200, 2200)]
        for i in range(len(pf) - 1): b.faces.new((A[i], B_[i], B_[i + 1], A[i + 1]))
    shade(obj("back", bm_mesh("back", sweep), back), 60)
    # wheel: rim barrel with a lip, tyre round it. Both are also there as a sawn-through back half
    rim = [(-88, 178), (-90, 176), (-86, 173.5), (-81, 175), (-78, 181), (-74, 192), (-66, 196), (-20, 197), (20, 197), (66, 196), (78, 185), (82, 185), (72, 200), (20, 201), (-20, 201), (-66, 200), (-79, 197), (-84, 187)]
    tyo = [(-80, 199), (-90, 196), (-97, 206), (-106, 226), (-108, 250), (-103, 276), (-92, 294), (-86, 299), (-60, 302), (60, 302), (86, 299), (92, 294), (103, 276), (108, 250), (106, 226), (97, 206), (90, 196), (80, 199), (78, 203), (92, 212), (99, 232), (100, 252), (95, 272), (84, 288), (60, 292), (-60, 292), (-84, 288), (-95, 272), (-100, 252), (-99, 232), (-92, 212), (-78, 203)]
    lx = .62; S["wheel"] = []
    for pr, m, cm in ((rim, alu, acut), (tyo, rub, tyc)):
        o = obj("wheel", lathe_y(pr, 220, -lx, lx), m); hole = obj("x", cyl(5.75, -30, 60)); bpy.context.view_layer.update()
        if pr is rim: mods(o, ("BOOLEAN", {"object": hole, "operation": "DIFFERENCE", "solver": "EXACT"}))
        D.objects.remove(hole); h = halves(o, cm); [shade(q, 35) for q in (o, *h)]; S["wheel"].append((o, *h))
    for r_ in range(3): ring = obj("rib", lathe_y([(-104.5 - .2 * r_, 262 + r_ * 5), (-107.5, 263 + r_ * 5), (-104.5 - .2 * r_, 264 + r_ * 5), (-100, 263 + r_ * 5)], 220, -lx, lx), rub, 60); S["wheel"].append((ring, None, None))
    # the valve: rubber, brass tube with thread, core that stays, pin that moves
    V = S["parts"] = []
    outer = lathe([(3.55, -8.5), (9.4, -8.5), (9.8, -7.6), (9.2, -5.2), (5.95, -4.5), (5.75, -.2), (7.6, .5), (7.7, 1.6), (6.6, 4.2), (5.9, 9), (5.5, 18), (5.35, 23.6), (4.9, 24.4), (3.55, 24.4)], 120)
    def closed(prof, m, n=120):
        def f(b):
            R = [[b.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)] for r, z in prof]
            for A, B in zip(R, R[1:] + R[:1]):
                for i in range(n): b.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
            bmesh.ops.recalc_face_normals(b, faces=b.faces)
        return obj("v", bm_mesh("v", f), m)
    rb = closed([(3.55, -8.5), (9.4, -8.5), (9.8, -7.6), (9.2, -5.2), (5.95, -4.5), (5.75, -.2), (7.6, .5), (7.7, 1.6), (6.6, 4.2), (5.9, 9), (5.5, 18), (5.35, 23.6), (4.9, 24.4), (3.55, 24.4)], rub)
    tb = closed([(2.3, -10.5), (3.5, -10.5), (3.55, -9), (3.55, 24.4), (3.9, 24.6)] + thread(3.9, 25.0, 34.6) + [(3.55, 35.2), (2.75, 35.2), (2.62, 34.6), (2.62, 24.4), (1.95, 21.8), (1.95, 20.2), (2.3, 18.8)], brass)
    co = closed([(1.5, 33.6), (1.5, 26.6), (.98, 26.0), (.98, 19.9), (1.62, 19.9), (1.70, 21.4), (1.72, 22.2), (2.0, 23.2)] + [(2.12, 24.6)] + thread(2.60, 25.2, 32.6, .7, .22) + [(2.35, 33.2), (2.2, 33.6)], brass); sl = closed([(1.74, 22.0), (2.02, 22.1), (2.30, 23.6), (2.36, 24.5), (2.14, 24.55), (2.0, 23.2)], red)
    pin = closed([(.001, 15.9), (.42, 15.9), (.55, 16.2), (.55, 31.2), (1.2, 31.3), (1.2, 32.0), (.6, 32.2), (.6, 34.5), (.42, 34.85), (.001, 34.9)], steel); cup = closed([(.56, 16.6), (1.35, 16.6), (1.72, 17.0), (1.74, 19.0), (1.55, 19.0), (1.5, 17.7), (.56, 17.6)], brass); pad = closed([(.56, 17.6), (1.5, 17.7), (1.55, 19.0), (1.50, 19.9), (.56, 19.9)], red)
    for o, cm, mv in ((rb, rcut, 0), (tb, bcut, 0), (co, bcut, 0), (sl, redc, 0), (pin, scut, 1), (cup, bcut, 1), (pad, redc, 1)):
        h = halves(o, cm); [shade(q, 40) for q in (o, *h)]; V.append((o, *h, mv))
    K.spring(1.27, .11, 7.5, 0, 1, steel)
    # cap with knurls, pump head
    cap = solid(lathe([(0, 25.2), (5.0, 25.2), (5.15, 25.6), (5.15, 35.6), (4.7, 36.5), (0, 36.7)], 120), rub, cyl(4.1, 20, 34.9)); S["cap"] = cap; shade(cap, 40)
    for i in range(28): a = 2 * math.pi * i / 28; q = obj("kn", box(.42, .5, 8.6, .14, 2), rub, 60); q.parent = cap; q.location = (5.12 * math.cos(a), 5.12 * math.sin(a), 30.4); q.rotation_euler = (0, 0, a)
    P = S["pump"] = link(D.objects.new("pump", None)); S["pumph"] = []
    body = closed([(4.4, 0), (8.4, 0), (9.2, .8), (9.2, 9.), (8.2, 10.2), (8.2, 22), (6.5, 24.5), (6.5, 70), (2.6, 70), (2.6, 13.4), (6.2, 13.2), (6.2, 2.4), (4.4, 2.4)], steel); gas = closed([(3.95, 2.6), (6.1, 2.6), (6.1, 9.6), (3.95, 9.6), (3.55, 8.8), (3.65, 6.), (3.55, 3.4)], rub); pn = closed([(.001, 8.35), (.8, 8.35), (1.0, 8.6), (1.0, 13.3), (1.15, 13.4), (1.15, 40), (.001, 40)], brass)
    for o, cm in ((body, scut), (gas, rcut), (pn, bcut)):
        h = halves(o, cm); D.objects.remove(o); [shade(q, 40) for q in h]; S["pumph"].append(h)
        for q in h: q.parent = P
    # the air, as fine beads that keep behind the cut
    air = mat("air", "#d8ecff", .15, 0, Emission_Color=hexc("#a9d4ff"), Emission_Strength=1.1); bead = K.__dict__.get("bead") or lathe([(0, -.21), (.15, -.15), (.21, 0), (.15, .15), (0, .21)], 10); bead.materials.append(air); S["air"] = [(obj("air", bead), rng.uniform(0, 1), rng.uniform(.06, math.pi - .06), rng.uniform(-1, 1), rng.uniform(.75, 1.25)) for _ in range(NB)]
    S["cam"] = Cam(30); area((-170, -120, 190), (0, 0, 15), 90, 620000, (1, .96, .9)); area((190, -90, 90), (0, 0, 10), 110, 170000, (.9, .95, 1)); area((0, -230, 20), (0, 0, 5), 90, 100000, (1, .98, .95)); area((30, 160, 160), (0, 0, 20), 100, 300000, (1, .9, .65))
PATH = np.array([(0., 62., 1.9), (.18, 44.5, 1.9), (.24, 38., 1.9), (.30, 35.4, 1.05), (.34, 33.4, 1.32), (.42, 27., 1.40), (.45, 25.6, .77), (.56, 20.2, .77), (.60, 18.9, 1.25), (.64, 17.8, 1.88), (.68, 15.6, 1.95), (.84, -8., 1.75), (.90, -14., 3.0), (1., -34., 15.)])
def pose(open_, press, cap=None, pump=None, flow=None, t=0., rest=None):
    """open_: distance of the front half; press 0..1; cap: (height, turn) or None; pump: height above its seat or None; flow: seconds of air so far"""
    cut = open_ > 0; far = open_ > 160; dz = -TR * press
    for w in S["wheel"]:
        o, bk, fr = w; o.hide_render = cut
        if bk: bk.hide_render = not cut; fr.hide_render = not cut or far; fr.location = (0, -open_ * 1.6, -open_ * .5)
    for i, (o, bk, fr, mv) in enumerate(S["parts"]): z = dz if mv else 0.; o.hide_render = cut; bk.hide_render = not cut; fr.hide_render = not cut or far; o.location.z = z; bk.location.z = z; bk.location.y = .0; fr.location = (0, -open_, z)
    K.setspring(26.75, 31.2 + dz); c = S["cap"]; c.hide_render = cap is None
    for q in c.children: q.hide_render = cap is None
    if cap: c.location = (cap[2] if len(cap) > 2 else 0, 0, cap[0]); c.rotation_euler = (0, 0, cap[1])
    for bk, fr in S["pumph"]: bk.hide_render = pump is None; fr.hide_render = True
    if pump is not None: S["pump"].location = (0, .02, 24.6 + pump)
    for b, s0, a, r, v in S["air"]:
        if rest is not None:                              # air that is in stays in, pressing up against the seal
            z = -9 + 25.2 * s0 ** .8 + .35 * math.sin(t * (2.2 + v) + a * 4); q = 1.72 * math.sqrt(abs(r)) * (1 if z < 15.4 else .9); b.location = (q * math.cos(a), max(.25, q * math.sin(a)), z); b.hide_render = False; continue
        if flow is None or flow <= 0: b.hide_render = True; continue
        s = s0 * .0 + (flow * .80 * v - s0 * 1.0); n = math.floor(s) if s >= 0 else 0; s = s - n if s >= 0 else -1; b.hide_render = s < 0 or s > .995
        if b.hide_render: continue
        z, rr = np.interp(s, PATH[:, 0], PATH[:, 1]), np.interp(s, PATH[:, 0], PATH[:, 2]); k = 1 + .10 * r; sp = cl((s - .88) / .12); x = rr * k * math.cos(a); b.location = (x + sp * r * 9, max(.25, rr * k * math.sin(a)) + sp * 6 * abs(r), z + sp * 4 * math.sin(a * 5 + t * 3))
def frame(t):
    c = S["cam"]
    if t < 2.7:
        q = seg(t, .35, 1.75); tw = io(q) * 5.2 * math.pi; up = io(q) * 5.2 * .85; off = keys(t, (1.7, 0.), (2.6, 1.)); pose(0, 0, (up + off * 42, tw + off * 1.2, off * 30)); u = t / 2.7; c.at((lerp(-92, -74, io(u)), lerp(-196, -178, u), lerp(128, 112, u)), (lerp(4, 0, u), lerp(-8, 0, u), lerp(8, 14, u)), 30, focus=(0, -4, 26), fstop=1.6, up="Y")
    elif t < 5.0: u = t - 2.7; o = keys(u, (.05, .001), (1.7, 170.)); a = io(cl(u / 2.1)); pose(o, 0); c.at((lerp(-74, 6, a), lerp(-178, -128, a), lerp(112, 40, a)), (0, 0, lerp(14, 20, a)), lerp(30, 27, a), focus=(0, 0, 24), fstop=lerp(1.6, 2.4, a))
    elif t < 9.7:
        u = t - 5.0; p = keys(u, (0., 46.), (1.35, 3.0), (1.75, 0.)); pr = keys(u, (1.32, 0.), (1.75, 1.)); a = io(seg(u, .9, 2.6)); fl = max(0, u - 1.62); pose(200, pr, None, p, fl, t); c.at((lerp(6, 3, a), lerp(-128, -92, a), lerp(40, 34, a)), (0, 0, lerp(20, 21.5, a) - 5 * io(seg(u, 3.2, 4.7))), 27, focus=(0, 0, 24), fstop=2.2)
    elif t < 11.7:
        u = t - 9.7; pr = 1 - keys(u, (.45, 0.), (.62, 1.)); p = keys(u, (.35, 0.), (.75, 2.6), (1.7, 40.)); pose(200, pr, None, p, None, t, rest=1); c.at((-6 + u, -58, 27), (0, 0, 21.5), 25, focus=(0, 0, 20), fstop=2.2)
    else: u = t - 11.7; o = keys(u, (0., 120.), (1.0, 0.)); q = seg(u, 1.0, 2.1); pose(max(0, o) if o > .05 else 0, 0, (keys(u, (.5, 46.), (1.05, 4.4)) if u < 1.05 else 4.4 * (1 - io(q)), -io(q) * 5.2 * math.pi)) ; c.at((lerp(-60, -74, u / 2.7), -178, 112), (0, 0, 14), 30, focus=(0, -4, 26), fstop=1.6)
