"""What the fine cuts in a winter tyre do: a tread without them slides over snow, the cut one opens like gills, its edges bite and the tyre stops. Unit 1 mm, the tyre is cut along y = 0, snow top z = 0, driving to +x."""
from kit import *
import numpy as np
from s_lash import sm
DUR = 13.6; SPP = 32; SHUTTER = .45; S = {}; CUTS = (0., 3.7, 7.5, 10.6); BG = "#ff9b52"; R0, HT, A0 = 300., 9.5, 46.; PITCH, BLK, NL = 34., 27., 5; ROWS = ((0., 25.), (31., 58.)); NB = 25; NY, NH = 26, 9; WID = 58.; UB = np.linspace(-440, 440, 520)
def bend(u, h, cx):
    """tread coordinates (along the tyre u, height over the tip h) to the world; flat where it stands on the road"""
    e = np.clip(np.abs(u) - A0, 0, None) / R0; s = np.sign(u); f = np.minimum(np.abs(u), A0); nx, nz = -np.sin(e) * s, np.cos(e); return cx + s * (f + R0 * np.sin(e)) + nx * h, R0 * (1 - np.cos(e)) + nz * h
def motion(t):
    """(centre of the contact, how far it has rolled, braking 0..1)"""
    if t < CUTS[1]: return keys(t, (0., -215.), (1.1, -96.)) + 0 if t < 0 else -230 + 118. * t + 9. * t * t * 0, -230 + 118. * min(t, .75), sm(t, .55, .85)
    if t < CUTS[2]: x = keys(t, (3.2, -190.), (6.05, 14.), (6.35, 17.), (6.8, 13.), (7.5, 13.)); return x, x, sm(t, 4.6, 5.7)
    if t < CUTS[3]: b = .12 + .88 * (.5 - .5 * math.cos((t - 7.5) / 3.1 * 2 * math.pi * 1.5)); return 13., 13., b
    x = 13. + 420 * io(seg(t, 10.6, 14.4)); return x, x, 1 - sm(t, 10.6, 11.1)
def box_grid(nu, ny, nh):
    """closed box made of its six faces, vertices (i, j, k); returns the vertex index lists and faces"""
    idx = -np.ones((nu, ny, nh), int); V = []; 
    for i in range(nu):
        for j in range(ny):
            for k in range(nh):
                if i in (0, nu - 1) or j in (0, ny - 1) or k in (0, nh - 1): idx[i, j, k] = len(V); V.append((i, j, k))
    F = []; q = lambda a, b, c, d: F.append((a, b, c, d))
    for j in range(ny - 1):
        for k in range(nh - 1): q(idx[0, j, k], idx[0, j, k + 1], idx[0, j + 1, k + 1], idx[0, j + 1, k]); q(idx[-1, j, k], idx[-1, j + 1, k], idx[-1, j + 1, k + 1], idx[-1, j, k + 1])
    for i in range(nu - 1):
        for k in range(nh - 1): q(idx[i, 0, k], idx[i + 1, 0, k], idx[i + 1, 0, k + 1], idx[i, 0, k + 1]); q(idx[i, -1, k], idx[i, -1, k + 1], idx[i + 1, -1, k + 1], idx[i + 1, -1, k])
        for j in range(ny - 1): q(idx[i, j, 0], idx[i, j + 1, 0], idx[i + 1, j + 1, 0], idx[i + 1, j, 0]); q(idx[i, j, -1], idx[i + 1, j, -1], idx[i + 1, j + 1, -1], idx[i, j + 1, -1])
    return np.array(V), np.array(F)
def zig(y): p = np.mod(y / 7.2, 1.); return 1.5 * (np.abs(2 * p - 1) * 2 - 1)
def snowtex(m, rough=.6):
    n, l, b = nodes(m); c = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 1.1; a.inputs["Detail"].default_value = 9; a.inputs["Roughness"].default_value = .72; l.new(c.outputs["Object"], a.inputs["Vector"]); v = N(n, "TexVoronoi"); v.inputs["Scale"].default_value = 1.5; l.new(c.outputs["Object"], v.inputs["Vector"]); ad = N(n, "Math"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = -.45; l.new(v.outputs["Distance"], ad.inputs[0]); l.new(a.outputs[0], ad.inputs[2]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .9; B.inputs["Distance"].default_value = .55; l.new(ad.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
def scene():
    rng = np.random.default_rng(9); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .55, rot=2.0, tint=(.98, .98, 1.), bg=hexc(BG))
    rub = mat("rubber", (.030, .031, .035), .50, 0, Specular_IOR_Level=.55, Coat_Weight=.12, Coat_Roughness=.35); n, l, b = nodes(rub); c = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 1.4; a.inputs["Detail"].default_value = 7; l.new(c.outputs["Object"], a.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .22; B.inputs["Distance"].default_value = .2; l.new(a.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    V, F = box_grid(3, NY, NH); S["bx"] = V; nv = len(V); n_ = NB * 2 * NL; lr = rub.copy(); lr.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.060, .064, .072, 1); S["lam"] = fast(np.random.rand(n_ * nv, 3), (F[None] + (np.arange(n_) * nv)[:, None, None]).reshape(-1, 4), "lamellas", lr); shade(S["lam"], 40); n2 = NB * 2; S["slick"] = fast(np.random.rand(n2 * nv, 3), (F[None] + (np.arange(n2) * nv)[:, None, None]).reshape(-1, 4), "blocks", lr); shade(S["slick"], 40)
    # layers of the tyre above the tread
    S["bands"] = []; nu = len(UB)
    for nme, h0, h1, m in (("base", HT - .4, 13.2, rub), ("nylon", 13.2, 14.4, mat("nylon", (.86, .82, .72), .6)), ("belt2", 14.4, 17.2, mat("skim1", (.10, .085, .075), .55)), ("belt1", 17.2, 20.0, mat("skim2", (.13, .10, .085), .55)), ("ply", 20.0, 21.8, mat("ply", (.70, .44, .20), .6)), ("liner", 21.8, 24.6, mat("liner", (.03, .03, .034), .55, 0))): S["bands"].append((fast(np.random.rand(nu * 4, 3), lattice(nu, 4), nme, m), h0, h1)); shade(S["bands"][-1][0], 40)
    st = mat("steel", (.86, .76, .56), .22, 1.); me = lathe([(0, 0), (.72, 0), (.80, .06), (.80, 3.0), (0, 3.0)], 16); S["wire"] = []
    for h, off in ((15.8, 0.), (18.6, 1.4)):
        for i in range(-157, 158): o = obj("wire", me, st); shade(o, 40) if not S["wire"] else None; o.rotation_euler = (-math.pi / 2, 0, 0); S["wire"].append((o, i * 2.8 + off, h))
    # snow: a height field, loose grains
    sn = snowtex(mat("snow", (.93, .955, .99), .55, 0, Subsurface_Weight=.55, Subsurface_Scale=2.2, Subsurface_Radius=(.7, .9, 1.), Sheen_Weight=.05)); nx, ny = 2000, 218; S["gx"], S["gy"] = np.linspace(-210, 330, nx), np.r_[0, np.linspace(.2, 66, 180), np.linspace(68, 110, 22), np.linspace(118, 620, 15)]; S["sg"] = (nx, ny); S["snow"] = fast(np.random.rand(nx * ny, 3), lattice(nx, ny, False)[:, ::-1], "snow", sn); shade(S["snow"], 180); fc = grid(nx, 14, "front"); S["fr"] = fc; o = obj("front", fc, sn)
    k = [rng.normal(0, 1, (240, 60)) for _ in range(2)]; from scipy.ndimage import zoom, gaussian_filter; f = sum(a_ * gaussian_filter(rng.normal(0, 1, (nx, ny)), s_) * s_ * 3.2 for a_, s_ in ((.34, 9), (.20, 3.2), (.10, 1.2))); f *= np.exp(-np.clip(S["gy"] - 75, 0, None) / 30)[None]; S["rough"] = f; S["fn"] = zoom(rng.normal(0, 1, (120, 5)), (nx / 120, 14 / 5), order=3)[:nx, :14]
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1.); IV = np.array([v.co[:] for v in b.verts]); b.verts.ensure_lookup_table(); IF = [[v.index for v in f_.verts] for f_ in b.faces]; b.free(); IF = np.array(IF); ng = S["ng"] = 2600; S["gi"] = IV[None] * (1 + rng.normal(0, .22, (ng, len(IV), 1))) * rng.uniform(.6, 1.3, (ng, 1, 3)); me = D.meshes.new("grains"); F = (IF[None] + (np.arange(ng) * len(IV))[:, None, None]).reshape(-1, 3); me.vertices.add(ng * len(IV)); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype("i4").ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, dtype="i4")); me.update(calc_edges=True); S["gr"] = obj("grains", me, mat("grain", (.95, .97, 1.), .25, 0, Subsurface_Weight=.5, Subsurface_Scale=.6, Subsurface_Radius=(.7, .9, 1.))); S["gp"] = dict(u=rng.random(ng), y=rng.uniform(-.5, 58, ng), s=rng.uniform(.18, .62, ng) * rng.choice([1, 1, 1, 1.5], ng), a=rng.random((ng, 4)), k=rng.integers(0, 6, ng))
    area((-170, -260, 170), (0, 10, 10), 130, 1250000, (1., .97, .94)); area((60, 660, 215), (20, 20, 0), 190, 6200000, (1., .93, .86)); area((330, -160, 120), (0, 0, 10), 110, 420000, (.90, .94, 1.)); S["cam"] = Cam(24)
def tread(cx, roll, br, cut):
    """vertices of all rubber blocks around the contact"""
    V = S["bx"]; ky = V[:, 1] / (NY - 1); kh = (V[:, 2] / (NH - 1)) ** 1.15; ku = V[:, 0] / 2.; k0 = math.floor(-roll / PITCH + .5); out = []; info = []
    for b in range(-(NB // 2), NB // 2 + 1):
        for r, (y0, y1) in enumerate(ROWS):
            uc = (b - k0) * PITCH * 1. - roll + r * PITCH * .38; uc = b * PITCH + (np.mod(-roll + r * PITCH * .38 + PITCH / 2, PITCH) - PITCH / 2); y = y0 + (y1 - y0) * ky; z = zig(y) * (0 if not cut else 1); L = NL if cut else 1; w = BLK / L
            for i in range(L):
                u0, u1 = uc - BLK / 2 + i * w + (.16 if cut and i else 0), uc - BLK / 2 + (i + 1) * w - (.16 if cut and i < L - 1 else 0); wl, wr = (z if i else 0 * z), (z if i < L - 1 else 0 * z); u = (u0 + wl) * (1 - ku) + (u1 + wr) * ku; mid = (u0 + u1) / 2; con = float(sm(A0 + 4 - abs(mid), 0, 16)); h = kh * HT; g = (1 - kh) ** 1.35; sh = br * con * ((2.3 + 1.05 * (L - 1 - i)) if cut else 1.6); tip = br * con * (1.0 if cut else .25) * (ku - .35) * g * 1.5; u = u - sh * g; h = h - tip - con * (.55 + .35 * br) * g + .35 * con * g * 0; bul = con * .35 * np.sin(np.pi * np.clip(kh, 0, 1)); X, Z = bend(u + (ku - .5) * bul * 2, h, cx); out.append(np.stack([X, y, Z], -1)); info.append((mid - sh, con, r, i))
    return np.concatenate(out), info
LGX = 34.; _LG = []
def logo_at(u, v):
    """soft picture of the logo, 0..1, at u along the word and v upwards"""
    from scipy.ndimage import map_coordinates, gaussian_filter
    if not _LG: from PIL import Image as I_; g = np.asarray(I_.open(os.path.join(HERE, "logo.png")).convert("L").resize((961, 244)), float) / 255; _LG.append(gaussian_filter(np.pad(g, 40), 5))
    g = _LG[0]; return map_coordinates(g, [40 + (1 - v) * 243, 40 + u * 960], order=1, mode="constant")
def printed(X, Y, cut):
    """the mark on the ground of a tyre that rolled over it, for ground points"""
    P = np.zeros_like(X)
    for r, (y0, y1) in enumerate(ROWS):
        u = np.mod(X - r * PITCH * .38 + PITCH / 2, PITCH) - PITCH / 2; inn = sm(BLK / 2 + .5 - np.abs(u), 0, 1.4) * sm(Y - y0, -.6, .8) * sm(y1 - Y, -.6, .8); lam = np.mod((u - zig(Y) * (np.abs(u) < BLK / 2 - 3) + BLK / 2) / (BLK / NL), 1.); ridge = np.exp(-((np.minimum(lam, 1 - lam)) / .13) ** 2) * (np.abs(u) < BLK / 2 - 2.) if cut else 0.; P = P + inn * (-2.1 + 1.75 * ridge); P = P + (1 - inn) * .0
    lift = 1.0 * sm(np.abs(np.mod(X + PITCH / 2, PITCH) - PITCH / 2), BLK / 2, PITCH / 2) * (Y < WID)
    if cut:                                                      # one wide pad of the tread carries the name: it comes out raised in the snow
        ed = np.minimum(np.minimum(X - LGX + 12.6, LGX + 12.6 - X), np.minimum(Y - 1.2, 56.8 - Y)); w = sm(ed, -.5, 1.0); P = P * (1 - w) + w * (-2.5 + 2.3 * logo_at((54.4 - Y) / 50.8, (X - LGX + 6.4) / 12.9)); lift = lift * (1 - w)
    return P + lift
def frame(t):
    k = max(i for i in range(4) if t >= CUTS[i] - 1e-6); cut = k > 0; cx, roll, br = motion(t); S["lam"].hide_render, S["slick"].hide_render = not cut, cut; V, info = tread(cx, roll, br, cut); setv((S["lam"] if cut else S["slick"]).data, V.reshape(-1, 3))
    for o, h0, h1 in S["bands"]: X, Z = bend(UB, np.full_like(UB, h0), cx); X1, Z1 = bend(UB, np.full_like(UB, h1), cx); setv(o.data, np.stack([np.stack([X, 0 * X + .05, Z], -1), np.stack([X, 0 * X + WID, Z], -1), np.stack([X1, 0 * X + WID, Z1], -1), np.stack([X1, 0 * X + .05, Z1], -1)], 1).reshape(-1, 3))
    sh = np.mod(-roll, 2.8)
    for o, u, h in S["wire"]: X, Z = bend(np.array(u + sh), np.array(h), cx); o.location = (float(X), -.03, float(Z))
    # snow
    gx, gy = S["gx"], S["gy"]; X, Y = np.meshgrid(gx, gy, indexing="ij"); fl = sm(WID + 5 - Y, 0, 6); passed = sm(cx + A0 - 2 - X, 0, 9.); base = S["rough"] + 1.1
    if cut: H = base * (1 - passed * fl) + (printed(X - 0., Y, True) + S["rough"] * (.16 - .11 * ((np.abs(X - LGX) < 12.6) & (Y > 1.2) & (Y < 56.8)))) * passed * fl
    else: sl = sm(X, -150, -120); H = base * (1 - passed * fl) + (-1.35 + S["rough"] * (.13 - .10 * sl)) * passed * fl; H = H + 3.4 * np.exp(-((X - cx - A0 - 5) / 4.5) ** 2) * fl * br
    if cut: H = H + (1.5 * br + .4) * np.exp(-((X - cx - A0 - 3) / 4.) ** 2) * fl * (k == 1)
    setv(S["snow"].data, np.stack([X, Y, H], -1).reshape(-1, 3)); v = np.linspace(0, 1, 14); top = H[:, 0]; Zf = top[:, None] * (1 - v) + (-60) * v; Zf[:, 1] = top - .8; setv(S["fr"], np.stack([np.broadcast_to(gx[:, None], Zf.shape), .0 - .55 * np.abs(S["fn"]) * np.sin(np.pi * np.clip(v * 1.4, 0, 1)) * (v > 0), Zf], -1).transpose(1, 0, 2).reshape(-1, 3))
    # loose grains: some lie about, some are caught between the cuts, some are pushed along in front
    g = S["gp"]; ng = S["ng"]; a = g["a"]; px = -205 + 530 * g["u"]; py = np.maximum(g["y"], .5); pz = np.interp(px, gx, base[:, 6]) * .6 + .3; s = g["s"].copy(); kd = g["k"]; cn = [q for q in info if q[1] > .5]
    if cut and cn:
        m = np.where(kd < 4)[0]; c = np.array([q[0] for q in cn]); j = (a[m, 0] * len(c)).astype(int); r = np.array([q[2] for q in cn])[j]; i_ = np.array([q[3] for q in cn])[j]; px[m] = cx + c[j] + BLK / NL / 2 * np.where(i_ < NL - 1, 1, 1.4) + (a[m, 1] - .5) * (.5 + 1.2 * br) - .0; py[m] = np.array([q0 for q0, _ in ROWS])[r] + a[m, 2] * 25 + .5; px[m] += zig(py[m]) * (i_ < NL - 1); pz[m] = -.6 + a[m, 3] ** 1.6 * (.8 + 4.2 * br); s[m] *= .35 + .65 * br
    elif not cut: m = np.where(kd < 3)[0]; px[m] = cx + A0 + 4 + 7 * a[m, 0] ** 2 + 2 * a[m, 1]; pz[m] = .2 + (3.6 * br + .3) * a[m, 2] * (1 - a[m, 0]); s[m] *= .3 + .7 * br
    s[(np.abs(px - LGX) < 12) & (py < 57) & (k == 3)] *= .25; under = (np.abs(px - cx) < A0 + 3) & (kd >= 4); s[under] = 1e-4; setv(S["gr"].data, (S["gi"] * s[:, None, None] + np.stack([px, py, pz], -1)[:, None]).reshape(-1, 3)); c = S["cam"]
    if k == 0: z = seg(t, 0, 3.7); c.at((-190 + 34 * z, -165, 96 + 6 * z), (-14 + 66 * z, 20, 22), 26, focus=(min(cx, 60.), 0, 8), fstop=2.)
    elif k == 1: z = io(seg(t, 3.7, 7.3)); c.at((-190 + 60 * z, -165 - 0 * z, 96 - 38 * z), (-14 + 12 * z, 18 - 10 * z, 22 - 8 * z), 26 - 3 * z, focus=(min(cx, 0.) - 10, 0, 6), fstop=1.6)
    elif k == 2: z = seg(t, 7.5, 10.6); c.at((-34 - 8 * z, -98, 15), (-3 - 6 * z, 0, 5.4), 24, focus=(-3 - 6 * z, 0, 3), fstop=.9)
    else: z = io(seg(t, 10.6, 13.6)); c.at((-176 + 16 * z, -96 + 70 * z, 92 + 66 * z), (8 + 12 * z, 14 + 14 * z, 14 - 12 * z), 26, focus=(0, 14, 0), fstop=3.)
