"""What a mascara tube does when the brush is pulled out: a soft ring inside wipes it, the bristles fold and spring back; then the brush goes through a row of lashes. Unit 1 mm, the tube stands along z, its rim at z = 12; the lashes are at x = 300."""
from kit import *
import numpy as np
from mathutils.geometry import tessellate_polygon
DUR = 13.4; SPP = 30; SHUTTER = .5; S = {}; CUTS = (0., 2.6, 8.8); BG = "#ffbfa6"; LX = 300.; RB, LB = .36, 26.; LIP, ZC, RLIP = -6., 2.2, 1.62; NT, NB, NS = 40, 30, 6
def sm(x, a, b): x = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def rest(s): return 3.95 * np.clip(.42 + .58 * sm(s, 0, 5.5), 0, 1) * (1 - .30 * sm(s, 19, 26))      # how long the bristles are along the brush, tip = 0
def rw(z):
    """inside of the soft ring at height z"""
    z = np.asarray(z, float); return np.where(z < LIP, 9., np.where(z < ZC, RLIP + (3.85 - RLIP) * np.clip((z - LIP) / (ZC - LIP), 0, 1) ** 1.25, np.where(z < 12.3, 3.85, 9.)))
def pull(t):
    """height of the brush's tip"""
    return keys(t, (2.6, -47.), (3.3, -46.), (5.1, -24.), (6.9, -2.), (7.75, 13.5), (8.8, 27.)) if t >= CUTS[1] else keys(t, (0., -47.), (.75, -47.), (2.6, 9.))
def shell(prof, a0=0., a1=math.pi, n=72):
    """closed outline [(r, z)] turned round z between two angles, with its cut faces"""
    P = np.array(prof, float); k = len(P); A = np.linspace(a0, a1, n); V = np.stack([P[:, 0][:, None] * np.cos(A), P[:, 0][:, None] * np.sin(A), np.repeat(P[:, 1][:, None], n, 1)], -1).reshape(-1, 3); G = np.arange(k * n).reshape(k, n); N2 = np.roll(G, -1, 0); F = np.stack([G[:, :-1], G[:, 1:], N2[:, 1:], N2[:, :-1]], -1).reshape(-1, 4); return V, F, G
def turned(name, prof, m, half=True, smooth=35):
    V, F, G = shell(prof, 0, math.pi if half else 2 * math.pi, 72 if half else 129); o = fast(V, F, name, m); b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table()
    if half:
        for c in (0, -1):
            f = [b.verts[int(i)] for i in G[:, c]]; [b.faces.new([f[i] for i in q]) for q in tessellate_polygon([[v.co for v in f]])]
    bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); shade(o, smooth); return o
def tubes(n, k, s):
    """faces of n little tubes, k rings of s points"""
    G = np.arange(n * k * s).reshape(n, k, s); R = np.roll(G, -1, 2); return np.stack([G[:, :-1], R[:, :-1], R[:, 1:], G[:, 1:]], -1).reshape(-1, 4)
def settubes(me, C, r):
    """C (n, k, 3) middle lines, r (n, k) thickness"""
    T = np.gradient(C, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; U = np.cross(T, np.array((.21, .37, .9))); U /= np.linalg.norm(U, axis=2, keepdims=True) + 1e-9; W = np.cross(U, T); a = np.linspace(0, 2 * np.pi, 5, endpoint=False); V = C[:, :, None] + r[:, :, None, None] * (U[:, :, None] * np.cos(a)[None, None, :, None] + W[:, :, None] * np.sin(a)[None, None, :, None]); setv(me, V.reshape(-1, 3))
def scene():
    rng = np.random.default_rng(8); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .62, rot=2.3, tint=(1., .97, .95), bg=hexc(BG)); bpy.context.scene.cycles.transparent_max_bounces = 16
    cob = mat("cobalt", (.012, .055, .42), .16, 0, Coat_Weight=1., Coat_Roughness=.03); cobin = mat("cobin", (.02, .07, .34), .35, 0); gold = mat("gold", (.95, .66, .30), .16, 1.); rub = mat("rubber", (.80, .80, .82), .42, 0, Subsurface_Weight=.25, Subsurface_Scale=.6, Subsurface_Radius=(1, 1, 1)); neck = mat("neck", (.88, .88, .87), .30, 0, Coat_Weight=.3)
    ink = S["ink"] = mat("ink", (.0045, .0042, .006), .13, 0, Coat_Weight=1., Coat_Roughness=.05); n, l, b = nodes(ink); c = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = .55; a.inputs["Detail"].default_value = 5; l.new(c.outputs["Object"], a.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .5; B.inputs["Distance"].default_value = .5; l.new(a.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); wire = mat("wire", (.62, .63, .66), .22, 1.); bri = mat("bristle", (.030, .028, .034), .30, 0, Coat_Weight=.8, Coat_Roughness=.10); rod = mat("rod", (.03, .03, .034), .22, 0, Coat_Weight=.8)
    body = [(6.6, 0.), (6.6, -64.), (0.001, -64.), (0.001, -62.4), (5.4, -62.4), (5.4, -1.4), (4.6, -.6), (4.6, 0.)]; th = [(5.05 + .26 * math.sin(q * 2 * math.pi * 3.2) * (.06 < q < .94), 11.8 * q) for q in np.linspace(0, 1, 90)]; nk = [(4.6, 0.), *th, (4.6, 11.8)]
    wp = [(4.6, 12.), (4.9, 12.), (4.9, 12.7), (4.2, 12.9), (3.85, 12.5), (3.85, ZC), *[(float(rw(z)), z) for z in np.linspace(ZC - .1, LIP + .02, 24)], (RLIP + .10, LIP - .12), (RLIP + .52, LIP + .05), *[(float(rw(z)) + .62, z) for z in np.linspace(LIP + 1., ZC, 16)], (4.55, ZC + .7)]
    S["half"] = [turned("body", body, cob), turned("neck", nk, neck), turned("wiper", wp, rub, True, 50)]; S["full"] = [turned("bodyF", body, cob, False), turned("ringF", [(6.75, -.2), (6.75, -4.6), (6.55, -4.8), (6.55, 0.)], gold, False), turned("neckF", nk, neck, False), turned("wiperF", wp, rub, False, 50)]; S["half"].append(turned("ringH", [(6.75, -.2), (6.75, -4.6), (6.55, -4.8), (6.55, 0.)], gold))
    # black paste in the lower half of the tube, and the ring that gathers under the wiper
    z = np.linspace(-62.3, -21., 60); pr = [(0.001, -62.3), *[(5.38, q) for q in z], *[(r, -21. - .9 * math.cos(r / 5.38 * 2.6) + .25 * math.sin(r * 5)) for r in np.linspace(5.3, .01, 30)]]; S["pool"] = turned("pool", pr, ink, True, 180); S["half"].append(S["pool"]); g = S["gath"] = fast(np.zeros((40 * 72, 3)), np.stack([(lambda G, K, N_: np.stack([G, K, np.roll(K, -1, 0), np.roll(G, -1, 0)], -1))(np.arange(40 * 72).reshape(40, 72), np.roll(np.arange(40 * 72).reshape(40, 72), -1, 1), 0)]).reshape(-1, 4), "gather", ink); shade(g, 180)
    # wand: cap, rod, twisted wire, bristles, the paste between them
    W = S["wand"] = link(D.objects.new("wand", None)); q = obj("cap", lathe([(0, 88), (5.6, 88), (6.5, 87.2), (6.6, 86), (6.6, 41.4), (6.3, 41.), (5.4, 41.)], 128), cob, 35); q.parent = W; q = obj("capring", lathe([(6.55, 45.8), (6.75, 45.6), (6.75, 41.2), (6.55, 41.)], 128), gold, 35); q.parent = W; q = obj("rod", lathe([(1.45, 42), (1.45, 28.4), (1.2, 27.4), (.5, 26.6)], 64), rod, 35); q.parent = W
    decal("logo", lambda u, v: (6.63 * np.cos(-math.pi / 2 - 2.6 - .02 + (.5 - v) * .86), 6.63 * np.sin(-math.pi / 2 - 2.6 - .02 + (.5 - v) * .86), 47.6 + 22.4 * u), (.97, .74, .38), .30, 1., parent=W)
    for k in (0, math.pi): s = np.linspace(-.6, 27.4, 420); o = tube([(.20 * math.cos(q * 2.05 + k), .20 * math.sin(q * 2.05 + k), q) for q in s], .24, "wire", m=wire, res=4); o.parent = W
    n_ = 1500; s = np.sort(rng.uniform(.3, LB - .3, n_)); ph = s * 2.05 * 1. + np.where(rng.random(n_) < .5, 0, np.pi) + rng.normal(0, .12, n_) + rng.uniform(-1.5, 1.5, n_) * (rng.random(n_) < .10); S["bs"], S["bp"], S["bl"] = s, ph, rest(s) * rng.uniform(.95, 1.04, n_); o = S["br"] = fast(np.zeros((n_ * NS * 5, 3)), tubes(n_, NS, 5), "bristles", bri); shade(o, 180)
    S["L1"], S["L2"] = 150, 96; o = S["load"] = fast(np.zeros((150 * 96, 3)), tubes(1, 150, 96), "load", ink); shade(o, 180); S["ns"] = [rng.uniform(0, 6.28, 8) for _ in range(3)]
    # lashes on a clear band, no eye
    nl = S["nl"] = 118; S["lx"] = np.linspace(-13., 13., nl) + rng.normal(0, .06, nl); S["lr"] = rng.normal(0, 1, (nl, 4)); lm = mat("lash", (.012, .010, .010), .30, 0, Coat_Weight=.5); n, l, b = nodes(lm); at = N(n, "Attribute"); at.attribute_name = "wet"; mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.17, .085, .045, 1); mx.inputs[7].default_value = (.0045, .004, .006, 1); l.new(at.outputs["Fac"], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"]); o = S["lash"] = fast(np.zeros((nl * 16 * 5, 3)), tubes(nl, 16, 5), "lashes", lm); o.data.attributes.new("wet", "FLOAT", "POINT"); shade(o, 180)
    # the lid the lashes grow from: a soft fold of skin that melts into the background
    skin = mat("skin", (.93, .60, .46), .62, 0, Subsurface_Weight=.35, Subsurface_Scale=1.2, Subsurface_Radius=(1, .42, .25), Specular_IOR_Level=.32); n, l, b_ = nodes(skin); c = N(n, "TexCoord"); q = N(n, "TexNoise"); q.inputs["Scale"].default_value = 4.2; q.inputs["Detail"].default_value = 7; l.new(c.outputs["Object"], q.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .55; B.inputs["Distance"].default_value = .16; l.new(q.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b_.inputs["Normal"])
    nx_, nv = 160, 90; X = np.linspace(-34, 34, nx_); v = np.linspace(0, 1, nv); prof_y = np.interp(v, [0, .06, .12, .20, .45, .62, .68, .74, 1.], [7., 2.0, .55, .10, 1.0, 2.6, 3.5, 3.0, 9.]); prof_z = np.interp(v, [0, .06, .12, .20, .45, .62, .68, .74, 1.], [-1.9, -1.9, -1.55, -.35, 5.4, 9.6, 10.6, 11.6, 24.]); ker = np.hanning(9); ker /= ker.sum(); prof_y = np.convolve(np.pad(prof_y, 4, "edge"), ker, "valid"); prof_z = np.convolve(np.pad(prof_z, 4, "edge"), ker, "valid"); YY = 1.0 + prof_y[None] - .030 * X[:, None] ** 2 * 1. + 0 * v[None]; YY = 1.0 + prof_y[None] + .012 * X[:, None] ** 2 * 0 - .030 * X[:, None] ** 2; ZZ = -.0 + prof_z[None] - .012 * X[:, None] ** 2 * (1 - .6 * v[None]); V = np.stack([LX + np.repeat(X[:, None], nv, 1), YY, ZZ], -1).reshape(-1, 3); G = np.arange(nx_ * nv).reshape(nx_, nv); F = np.stack([G[:-1, :-1], G[1:, :-1], G[1:, 1:], G[:-1, 1:]], -1).reshape(-1, 4); q = fast(V, F, "lid", skin); shade(q, 180); S["band"] = [q]
    S["LA"] = [area((-50, -70, 50), (0, 0, 0), 40, 52000, (1., .97, .93)), area((60, -50, 10), (0, 0, 0), 30, 21000, (.92, .95, 1.)), area((20, 50, 60), (0, 0, 0), 40, 26000, (1., .95, .92)), area((0, -70, -50), (0, 0, -10), 34, 11000, (1., .93, .90))]; S["LB"] = [area((LX - 40, -46, 46), (LX, 0, 4), 32, 34000, (1., .97, .94)), area((LX + 46, -38, 12), (LX, 0, 4), 24, 14000, (.92, .95, 1.)), area((LX, 40, 44), (LX, 0, 4), 34, 20000, (1., .95, .92))]; S["cam"] = Cam(28)
def brush(zb, moving=1., M=None, wiped=None):
    """bristles and paste for a brush whose tip is at height zb in the tube; M moves the finished points elsewhere"""
    s, ph, L = S["bs"], S["bp"], S["bl"]; z0 = zb + s; k = np.linspace(0, 1, NS)[None]; lag = np.zeros_like(s); rho = L.copy()
    if M is None:
        inside = (z0 > LIP - 2.2) & (z0 < 13.2); lim = np.minimum(rw(np.clip(z0, LIP + .001, 12.2)), 9.); near = np.clip((z0 - (LIP - 2.2)) / 2.2, 0, 1); lim = np.where(z0 < LIP, L * (1 - near) + RLIP * near, lim); rho = np.where(inside, np.minimum(L, lim - .06), np.minimum(L, np.where(z0 < 0, 5.25, 99.))); rho = rho * (1 - .26 * np.clip((LIP - 1.2 - z0) / 1.2, 0, 1)); d = np.sqrt(np.clip(L ** 2 - rho ** 2, 0, None)) * np.clip((z0 - LIP + 2.4) / 1.2, 0, 1); up = z0 - 12.4; spring = np.where(up > 0, np.exp(-up / 1.6) * np.cos(up * 2.4) * .55 * L * moving, 0); lag = -d * .93 + spring * .5; rho = np.where(up > 0, np.sqrt(np.clip(L ** 2 - (spring * .5) ** 2, .1, None)), rho)
    rad = RB + (rho[:, None] - RB) * (k ** .92); z = z0[:, None] + lag[:, None] * k ** 1.7; C = np.stack([rad * np.cos(ph)[:, None], rad * np.sin(ph)[:, None], z], -1); th = .075 * (1 - .45 * k) * np.ones((len(s), 1))
    # paste: thick and lumpy before the ring, a thin even coat after it
    n1, n2 = S["L1"], S["L2"]; u = np.linspace(-.5, LB + .6, n1); a = np.linspace(0, 2 * np.pi, n2, endpoint=False); A_, U = np.meshgrid(a, u); f = S["ns"]; lump = .5 * np.sin(U * 1.1 + 2 * A_ + f[0][0]) * np.sin(U * .53 + A_ + f[0][1]) + .35 * np.sin(U * 2.3 - 3 * A_ + f[0][2]) + .22 * np.sin(U * 4.1 + 4 * A_ + f[0][3]); R = rest(np.clip(U, 0, LB)); thick = R * (1.02 + .20 * lump); spir = .5 + .5 * np.cos(A_ - U * 2.05); spir2 = np.maximum(spir, .5 + .5 * np.cos(A_ - U * 2.05 - np.pi)); thin = R * (.22 + .17 * spir2 ** 3 + .04 * np.sin(U * 6 + A_ * 3)); zz = zb + U
    if M is None: w = sm(zz, LIP - .9, LIP + .15); lim = np.where(zz < LIP, np.where(zz < 0, 5.1, 9.), rw(np.clip(zz, LIP, 12.2)) - .10); r = np.minimum(thick * (1 - w) + np.minimum(thin, RLIP - .05 + 2.2 * sm(zz, LIP + 2, 9.)) * w, lim); r = np.where(zz > LIP, np.minimum(r, thin + .02), r)
    else: r = thin
    e = np.clip(np.minimum(U + .5, LB + .6 - U) / .9, 0, 1); r = np.maximum(r * np.sqrt(1 - (1 - e) ** 2), .02); V = np.stack([r * np.cos(A_), r * np.sin(A_), zz], -1)
    if M is not None: R3, T3 = M; C = C @ R3.T + T3; V = V @ R3.T + T3
    settubes(S["br"].data, C, th); setv(S["load"].data, V.reshape(-1, 3))
def lashes(prog, lift):
    """prog: how far up the hairs the brush has come (0..1.2), lift: how much they are curled so far"""
    x, r = S["lx"], S["lr"]; nl = S["nl"]; v = np.linspace(0, 1, 16)[None]; L = (8.6 + 1.7 * np.cos(x / 13 * 1.25) + .55 * r[:, 0])[:, None]; wet = sm(prog - v, -.02, .12); cur = np.clip(lift + .08 * r[:, 1], 0, 1.1)[:, None]; a0 = math.radians(18) + .06 * r[:, 2][:, None]; bend = (.55 + 1.15 * cur) ; ang = a0 + bend * v ** 1.15; ds = L / 15; fan = (x / 13.)[:, None] * .42 + .05 * r[:, 3][:, None]; y = -np.cumsum(np.cos(ang) * ds, 1); z = np.cumsum(np.sin(ang) * ds, 1); y0, z0 = 1.0 - .030 * x * x, -.35 - .012 * x * x; X = x[:, None] + np.sin(fan) * (-y) * 1.0 + .0 ; clump = (1 - cur) * .35 * np.sin(v * 3.1) * r[:, 1][:, None]; C = np.stack([LX + X + clump, y0[:, None] + y, z0[:, None] + z], -1); th = (.055 + .052 * wet) * (1 + .22 * r[:, 1][:, None]).clip(.6, 1.5) * np.clip(1.06 - v, .06, 1) ** .7; settubes(S["lash"].data, C, th * np.ones((nl, 1))); S["lash"].data.attributes["wet"].data.foreach_set("value", np.repeat(wet * np.ones((nl, 1)), 5, 1).ravel().astype("f4")); S["lash"].data.update(); return C
def frame(t):
    k = 0 if t < CUTS[1] - 1e-6 else (1 if t < CUTS[2] - 1e-6 else 2); [setattr(o, "hide_render", k != 1) for o in S["half"]]; [setattr(o, "hide_render", k != 0) for o in S["full"]]; [setattr(o, "hide_render", k == 2) for o in S["LA"]]; [setattr(o, "hide_render", k != 2) for o in (*S["LB"], *S["band"], S["lash"])]; W = S["wand"]; S["gath"].hide_render = k != 1; c = S["cam"]
    if k < 2:
        zb = pull(t); tw = keys(t, (.0, 0.), (.85, 2.6)) if k == 0 else 0; W.location = (0, 0, zb); W.rotation_euler = (0, 0, tw); vel = (pull(t + .02) - pull(t - .02)) / .04; brush(zb, cl(vel / 6)); 
        if k == 1:
            # what the ring holds back: grows while the brush passes, sinks and drops back
            g = keys(t, (3.6, .0), (4.4, .25), (5.6, .85), (6.9, 1.), (8.8, .92)); n1, n2 = 40, 72; q = np.linspace(0, 2 * np.pi, n1, endpoint=False)[:, None]; a = np.linspace(0, 2 * np.pi, n2, endpoint=False)[None]; wob = 1 + .16 * np.sin(3 * a + 1.) + .10 * np.sin(5 * a + t * .8); rr = 1.25 * g * wob + .02; hh = (1.5 + .9 * np.sin(2 * a + .5) + .6 * np.sin(3 * a)) * g + .03; R = RLIP + .55 + rr * .9 + rr * np.cos(q); Z = LIP - .15 - hh * .9 + hh * np.sin(q); setv(S["gath"].data, np.stack([R * np.cos(a), R * np.sin(a), Z * np.ones_like(a)], -1).reshape(-1, 3))
        K = ((0., (16., -88., 34.), (0, 0, 10.), 31., 60.), (2.6, (9., -84., 30.), (0, 0, 17.), 31., 60.)) if k == 0 else ((2.6, (12., -96., -6.), (0, 0, -20.), 30., 60.), (4.0, (7., -78., -8.), (0, 0, -14.), 27., 45.), (5.2, (-6., -47., -4.), (0, 0, -5.4), 25., 26.), (7.0, (-10., -46., 4.), (0, 0, -1.6), 26., 26.), (8.8, (-4., -60., 24.), (0, 0, 13.), 28., 40.)); fo = (0, -2.4, None)
    else:
        W.location = (0, 0, -900); u = t - CUTS[2]; p1 = io(cl((u - .45) / 1.35)); p2 = io(cl((u - 2.15) / 1.25)); two = u > 1.98; pr = p2 if two else p1; back = io(cl((u - 1.75) / .5)) if u < 2.25 else 0; prog = (1.25 * p1) if not two else 1.25; lift = .10 + .45 * p1 + .50 * p2; C = lashes(prog, lift)
        # the brush lies along the lashes, starts at the roots and follows their curve to the tips
        v = np.clip(pr * 1.12, 0, 1.); j = v * 15; i = int(min(14, j)); f = j - i; mid = C[S["nl"] // 2 - 12:S["nl"] // 2 + 12].mean(0); q = mid[i] * (1 - f) + mid[i + 1] * f; T = mid[min(15, i + 1)] - mid[i]; T /= np.linalg.norm(T); nn = np.array((0, -T[2], T[1])); nn = nn if nn[2] < 0 or True else -nn; under = np.array((0, T[2], -T[1])); under = under if under[2] < 0 else -under; q = q + under * 1.55; over = cl(pr * 1.12 - 1.0) / .12; q = q + np.array((0, -1., 1.1)) * 5.5 * over; 
        if u < .45: q = q + np.array((0, -9., -7.)) * (1 - io(cl(u / .45)))
        if u > 3.45: q = q + np.array((2., -14., 9.)) * io(cl((u - 3.45) / .8))
        if back: q = q * (1 - back) + (np.array(C[S["nl"] // 2 - 12:S["nl"] // 2 + 12].mean(0)[0]) + np.array((0, -1.2, -3.4))) * back + np.array((0, -7., -2.)) * math.sin(math.pi * back)
        wig = .55 * math.sin(u * 15.) * (pr > .02) * (pr < .9); roll = 1.6 * pr + 2.0 * two; ca, sa = math.cos(roll), math.sin(roll); R3 = np.array(((0, 0, 1.), (1., 0, 0), (0, 1., 0))) @ np.array(((ca, -sa, 0), (sa, ca, 0), (0, 0, 1.))); brush(0., 0., (R3, np.array((LX - LB / 2 + wig, q[1], q[2])))); S["bT"] = (LX - LB / 2 + wig, q[1], q[2])
        W.location = S["bT"]; W.rotation_mode = "QUATERNION"; W.rotation_quaternion = Matrix(R3.tolist()).to_quaternion()
        K = ((8.8, (LX - 9., -44., 17.), (LX, -3.6, 3.0), 30., 24.), (11.0, (LX + 3., -42., 14.), (LX, -3.8, 3.8), 29., 24.), (13.4, (LX + 13., -37., 9.), (LX + .4, -3.6, 4.4), 28., 20.)); fo = (None, -4.6, None)
    if k < 2: W.rotation_mode = "XYZ"
    g = lambda i: smooth(t, [q[0] for q in K], [q[i] for q in K]); T_ = g(2); F_ = tuple(T_[i] if fo[i] is None else fo[i] for i in range(3)); c.at(tuple(g(1)), tuple(T_), float(g(3)[0]), focus=F_, fstop=float(g(4)[0]) / 10.)
def smooth(t, X, Y):
    """one flowing camera path through all points (no stop at each one)"""
    Y = [np.atleast_1d(np.array(y, float)) for y in Y]
    if t <= X[0]: return Y[0]
    if t >= X[-1]: return Y[-1]
    i = max(j for j in range(len(X) - 1) if X[j] <= t); h = X[i + 1] - X[i]; u = (t - X[i]) / h
    def m(j):
        if j in (0, len(X) - 1): return 0 * Y[0]
        a, b = (Y[j] - Y[j - 1]) / (X[j] - X[j - 1]), (Y[j + 1] - Y[j]) / (X[j + 1] - X[j]); return np.where(a * b <= 0, 0, 2 * a * b / np.where(a + b == 0, 1, a + b))
    return (2 * u ** 3 - 3 * u * u + 1) * Y[i] + (u ** 3 - 2 * u * u + u) * h * m(i) + (3 * u * u - 2 * u ** 3) * Y[i + 1] + (u ** 3 - u * u) * h * m(i + 1)
