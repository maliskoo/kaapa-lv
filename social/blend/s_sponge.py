"""Why a white melamine sponge cleans sneakers without soap: dirty sole, the sponge runs along it and leaves white rubber; very close, the foam is a net of hard fine bars that hook the dirt out of the pores like the finest sandpaper, and break off themselves. Two sets: the shoe (cm, origin) and the close-up (X = 500)."""
from kit import *
import numpy as np
from scipy.ndimage import gaussian_filter as gf
from scipy.spatial import Voronoi
DUR = 13.8; SPP = 38; SHUTTER = .4; S = {}; TAU = 2 * math.pi; CUTS = (0., 4.5, 8.3); OX = 500.; BG = "#9fd8c4"; HS = 3.0; X0, X1 = -17., 17.; W, H = 2720, 240; CV = .0145; SW, SHH, SD = 8.6, 5.4, 3.2
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
# the strokes of the sponge: from, to, x from, x to
STK = ((.75, 1.75, -13.5, 2.5), (1.95, 2.85, 2.5, -13.5), (3.05, 4.1, -13.5, 4.0), (8.7, 9.6, 2.5, 13.5), (9.75, 10.6, 13.5, 2.5), (10.75, 11.7, 2.5, 14.5))
def sponge(t):
    """x of the sponge, how far it is off the shoe"""
    for a, b, p, q in STK:
        if a <= t <= b: return lerp(p, q, float(ss((t - a) / (b - a)) * .7 + .3 * (t - a) / (b - a))), 0.
    if t < STK[0][0]: u = 1 - t / STK[0][0]; return STK[0][2] - 3 * u, 9. * u ** 1.4
    for i in (0, 1, 3, 4):
        if STK[i][1] < t < STK[i + 1][0]: return STK[i][3], 0.
    if t < STK[3][0]: u = (t - STK[2][1]) / (STK[3][0] - STK[2][1]); return lerp(STK[2][3], STK[3][2], u), .0
    u = (t - STK[5][1]) / 1.0; return STK[5][3] + 7 * u, 9. * max(0, u) ** 1.4
def skin(x, z): b = .34 * np.sin(np.clip(z / HS, 0, 1) * math.pi) ** .6; return CV * x * x - b
def dirty(t):
    """what is left of the dirt"""
    c = np.ones(W, "f4"); x = S["xs"]
    for a, b, p, q in STK:
        if t <= a: continue
        e, _ = sponge(min(t, b)); lo, hi = min(p, e), max(p, e); m = ss((x - lo + SW / 2) / .7) * ss((hi + SW / 2 - x) / .7); c = c * (1 - .80 * m)
    left = c[None] * (1 + 0 * S["D"]); return S["D"] * np.clip(left * 1.25 + (S["st"] - .5) * .9 * left * (1 - left) * 4, 0, 1) * ss(left * 9.)
def scene():
    rng = np.random.default_rng(15); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bg = hexc(BG); world("studio", .36, rot=1.2, tint=(1., .99, .97)); A, B = [], []; Q = lambda o: (A.append(o), o)[-1]
    S["xs"] = np.linspace(X0, X1, W).astype("f4"); zz = np.linspace(0, 1, H)[:, None]; n1 = gf(rng.normal(0, 1, (H, W)), (16, 40)); n1 /= n1.std(); n2 = gf(rng.normal(0, 1, (H, W)), (4, 9)); n2 /= n2.std(); n3 = gf(rng.normal(0, 1, (H, W)), (1.3, 1.8)); n3 /= n3.std(); mud = ss((n1 * .55 + n2 * .35 + 1.55 - 1.9 * zz) / 1.1) * (.55 + .25 * n2 * .5 + .2 * ss(n3)); spl = ss((n2 - 1.35) / .35) * .9; scf = np.zeros((H, W), "f4")
    from PIL import Image, ImageDraw
    im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im)
    for _ in range(260): x, y = rng.uniform(0, W), rng.uniform(8, H - 8); ln, an = rng.uniform(40, 330), rng.normal(0, .16); P = [(x + ln * u, H - (y + ln * u * math.tan(an) + 7 * math.sin(u * 3 + x))) for u in np.linspace(0, 1, 9)]; d.line(P, fill=int(rng.uniform(70, 220)), width=int(rng.choice([1, 2, 2, 3, 5])))
    scf = np.asarray(im, "f4")[::-1] / 255; scf = gf(scf, .9) * np.clip(.65 + .5 * n3, 0, 1); S["D"] = np.clip(np.maximum(np.maximum(mud, spl), scf * .95), 0, .96).astype("f4"); S["hue"] = np.clip(.5 + .35 * n1 - scf * 1.1, 0, 1)[..., None].astype("f4"); q = gf(rng.normal(0, 1, (H, W)), (1.4, 60)); q /= q.std(); S["st"] = np.clip(.5 + .28 * q, 0, 1).astype("f4")
    di = S["img"] = D.images.new("dirt", W, H, alpha=True); di.colorspace_settings.name = "Non-Color"; ru = mat("rubber", (.80, .79, .75), .42, 0, Coat_Weight=.12, Subsurface_Weight=.08, Subsurface_Scale=.1); n, l, b = nodes(ru); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; ti = N(n, "TexImage"); ti.image = di; ti.extension = "EXTEND"; ti.interpolation = "Cubic"; l.new(uv.outputs[0], ti.inputs[0]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.80, .79, .75, 1); l.new(ti.outputs[1], mx.inputs[0]); l.new(ti.outputs[0], mx.inputs[7]); l.new(mx.outputs[2], b.inputs["Base Color"]); mr = N(n, "MapRange"); mr.inputs[3].default_value = .40; mr.inputs[4].default_value = .85; l.new(ti.outputs[1], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"]); c = N(n, "TexCoord"); x = N(n, "TexNoise"); x.inputs["Scale"].default_value = 26.; x.inputs["Detail"].default_value = 5; l.new(c.outputs["Object"], x.inputs[0]); B_ = N(n, "Bump"); B_.inputs["Strength"].default_value = .22; B_.inputs["Distance"].default_value = .02; l.new(x.outputs[0], B_.inputs["Height"]); l.new(B_.outputs[0], b.inputs["Normal"])
    nx, nz = 500, 120; u, v = np.meshgrid(np.linspace(X0, X1, nx), np.linspace(0, 1, nz)); u, v = u.ravel(), v.ravel(); rib = .020 * np.sign(np.sin(v * HS * 15.)) * (np.abs(v - .30) < .17); g = grid(nx, nz, "foxing"); setv(g, np.stack([u, skin(u, v * HS) - rib, v * HS + .12], -1)); Q(obj("foxing", g, ru)); cr = mat("stripe", "#e5484d", .4, 0, Coat_Weight=.2)
    Q(tube([(x_, float(skin(x_, HS * .80)) - .015, HS * .80 + .12) for x_ in np.linspace(X0, X1, 160)], .055, "line", False, 8, cr)); so = mat("sole", (.34, .20, .09), .6); nb = 300; u, v = np.meshgrid(np.linspace(X0, X1, nb), np.linspace(0, 1, 12)); u, v = u.ravel(), v.ravel(); g = grid(nb, 12, "bottom"); setv(g, np.stack([u, CV * u * u - .12 + .02 * np.sin(u * 14), v * .16], -1)); Q(obj("bottom", g, so))
    # canvas above, two rows of stitches, a strip of tape over the edge
    ca = mat("canvas", "#27408f", .88, 0, Sheen_Weight=.3); n, l, b = nodes(ca); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; wv = []
    for ax, f in (("X", 330), ("Y", 120)): mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (f, f, 1); l.new(uv.outputs[0], mp.inputs[0]); w_ = N(n, "TexWave", bands_direction=ax); w_.inputs["Scale"].default_value = .314; w_.inputs["Distortion"].default_value = .25; l.new(mp.outputs[0], w_.inputs[0]); wv.append(w_)
    mu = N(n, "Math", operation="MAXIMUM"); l.new(wv[0].outputs[1], mu.inputs[0]); l.new(wv[1].outputs[1], mu.inputs[1]); B_ = N(n, "Bump"); B_.inputs["Strength"].default_value = .8; B_.inputs["Distance"].default_value = .03; l.new(mu.outputs[0], B_.inputs["Height"]); l.new(B_.outputs[0], b.inputs["Normal"]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*(.55 * q for q in hexc("#27408f")), 1); mx.inputs[7].default_value = (*(1.5 * q for q in hexc("#27408f")), 1); l.new(mu.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"]); up = lambda x, v: CV * x * x + .18 + .9 * v + 3.4 * v ** 2.2 + .10 * np.sin(x * .5 + 1) * v + .05 * np.sin(x * 1.3 + v * 5) * v; nx, nz = 400, 200; u, v = np.meshgrid(np.linspace(X0, X1, nx), np.linspace(0, 1, nz)); u, v = u.ravel(), v.ravel(); g = grid(nx, nz, "canvas"); setv(g, np.stack([u, up(u, v), HS - .3 + v * 11.5], -1)); Q(obj("canvas", g, ca)); th = mat("thread", (.86, .84, .78), .6, 0, Sheen_Weight=.3)
    for z_ in (.13, .165):
        for i in range(74): x_ = X0 + .4 + i * .455; P = [(x_ + .34 * q, float(up(x_ + .34 * q, z_)) - .02 - .07 * math.sin(math.pi * q), HS - .3 + z_ * 11.5) for q in np.linspace(0, 1, 7)]; Q(tube(P, .050, "st", False, 7, th))
    fl = obj("floor", box(400, 400, 2), mat("floor", BG, .6, 0, Emission_Color=bg, Emission_Strength=.28)); fl.location = (0, 120, -1.); Q(fl); wl = obj("wall", box(400, 2, 300), mat("wall", (0, 0, 0), 1., 0, Specular_IOR_Level=0., Emission_Color=bg, Emission_Strength=.95)); wl.location = (0, 90, 60); wl.visible_glossy = False; Q(wl)
    # the sponge with the name pressed into it
    G = S["sp"] = link(D.objects.new("sponge", None)); sm = S["sm"] = mat("melamine", (.86, .86, .84), .9, 0, Subsurface_Weight=.25, Subsurface_Scale=.25, Specular_IOR_Level=.2); n, l, b = nodes(sm); c = N(n, "TexCoord"); H_ = None
    for sc_, k_ in ((9., .6), (26., .4)): x = N(n, "TexVoronoi"); x.inputs["Scale"].default_value = sc_; l.new(c.outputs["Object"], x.inputs[0]); m_ = N(n, "Math", operation="MULTIPLY"); m_.inputs[1].default_value = k_; l.new(x.outputs[0], m_.inputs[0]); H_ = m_.outputs[0] if H_ is None else (lambda q: (l.new(H_, q.inputs[0]), l.new(m_.outputs[0], q.inputs[1]), q.outputs[0])[-1])(N(n, "Math", operation="ADD"))
    B_ = N(n, "Bump"); B_.inputs["Strength"].default_value = .55; B_.inputs["Distance"].default_value = .05; l.new(H_, B_.inputs["Height"]); l.new(B_.outputs[0], b.inputs["Normal"]); ng = (70, 44); u, v = np.meshgrid(np.linspace(-1, 1, 200), np.linspace(-1, 1, 130)); me = prism([(x, y) for x, y in rrect(SW, SHH, .45, 10)], 0, SD, "sponge", .28, 4); o = obj("sponge", me, sm, 50); o.data.transform(Matrix.Rotation(-math.pi / 2, 4, "X") @ Matrix.Rotation(0, 4, "Z")); o.data.transform(Matrix.Translation((0, 0, 0))); o.parent = G; Q(o); S["so"] = o; lw = 5.6; lg = decal("logo", lambda u, v: ((u - .5) * lw, 0 * u - SD - .012, (v - .5) * lw / 3.94), (.10, .38, .36), .8, 0, 80, 20, G, 0., "logo.png"); Q(lg)
    cu = mat("crumb", (.80, .79, .76), .9); S["cb"] = []; cm = prism([(.5, 0), (.3, .5), (-.4, .4), (-.5, -.2), (0, -.5)], -.3, .3, "crumb", .1, 2); cm.materials.append(cu)
    for i in range(70): o = obj("crumb", cm, None); Q(o); S["cb"].append((o, rng.uniform(0, 1), rng.normal(0, 1, 4), rng.uniform(.05, .15)))
    A += [area((-34, -34, 30), (0, 0, 3), 14, 9500, (1., .98, .95)), area((36, -28, 16), (0, 0, 3), 14, 3600, (.95, .97, 1.)), area((0, -14, 42), (0, 0, 3), 16, 5200, (1, 1, 1))]
    # --- the close-up: rubber with pores full of dirt, the net of the foam above
    bw = obj("bw", box(400, 2, 400), mat("bw", (0, 0, 0), 1., 0, Specular_IOR_Level=0., Emission_Color=bg, Emission_Strength=.95)); bw.location = (OX, 60, 0); bw.visible_glossy = False; B.append(bw); pits = []
    while len(pits) < 62:
        p = np.array((rng.uniform(-15, 15), rng.uniform(-7, 12), rng.uniform(.55, 1.35)))
        if all(np.hypot(*(p[:2] - q[:2])) > .9 * (p[2] + q[2]) + .25 for q in pits): pits.append(p)
    S["pits"] = pits = np.array(pits); gx, gy = np.meshgrid(np.linspace(-17, 17, 460), np.linspace(-8.5, 13, 300)); zg = .12 * np.sin(gx * .5 + gy * .3) + .05 * gf(rng.normal(0, 1, gx.shape), 2) * 6
    for px, py, r in pits: q = np.hypot(gx - px, gy - py) / r; zg = zg - .85 * r * np.clip(1 - q ** 2.6, 0, 1) ** .8 + .07 * np.exp(-((q - 1.08) / .14) ** 2)
    g = grid(460, 300, "pore"); setv(g, np.stack([gx.ravel(), gy.ravel(), zg.ravel()], -1)); wr = mat("pr", (.78, .77, .73), .42, 0, Coat_Weight=.15, Subsurface_Weight=.15, Subsurface_Scale=.4); o = obj("pore", g, wr); o.location = (OX, 0, 0); B.append(o); zf = zg[0]; P = np.stack([np.repeat(gx[0], 2), np.full(920, -8.5), np.stack([zf, np.full(460, -6.)], 1).ravel()], -1); o = fast(P, np.stack([np.arange(459) * 2, np.arange(459) * 2 + 1, np.arange(459) * 2 + 3, np.arange(459) * 2 + 2], -1), "front", mat("cutr", (.66, .65, .61), .5), smooth=False); o.location = (OX, 0, 0); B.append(o)
    dm = mat("dirtm", (.20, .125, .065), .85); b_ = bmesh.new(); bmesh.ops.create_icosphere(b_, subdivisions=2, radius=1.); dme = D.meshes.new("grain"); b_.to_mesh(dme); b_.free(); [setattr(v_, "co", v_.co * rng.uniform(.75, 1.2)) for v_ in dme.vertices]; dme.materials.append(dm); S["gr"] = []
    for i, (px, py, r) in enumerate(pits):
        for _ in range(int(16 * r ** 1.6)): a, q = rng.uniform(0, TAU), math.sqrt(rng.random()) * .72 * r; z = -.85 * r * (1 - (q / r) ** 2.6) ** .8 + rng.uniform(.1, .75) * r; o = obj("grain", dme, None, 60); s_ = rng.uniform(.16, .34); o.scale = (s_, s_ * .8, s_ * .7); o.rotation_euler = tuple(rng.uniform(0, 6, 3)); B.append(o); S["gr"].append((o, np.array((px + q * math.cos(a), py + q * math.sin(a), z)), rng.uniform(0, 1), rng.normal(0, 1, 3), px))
    pts = np.stack([rng.uniform(-34, 22, 1150), rng.uniform(-9, 14, 1150), rng.uniform(-3, 16, 1150)], 1); vo = Voronoi(pts); E = set()
    for f in vo.ridge_vertices:
        if -1 in f: continue
        for a, b in zip(f, f[1:] + f[:1]): E.add((min(a, b), max(a, b)))
    V = vo.vertices; E = np.array([e for e in E if all(-32 < V[i][0] < 20 and -8 < V[i][1] < 13 and .25 < V[i][2] < 13.5 for i in e)]); a, b = V[E[:, 0]], V[E[:, 1]]; L = np.linalg.norm(b - a, axis=1); k = L > .25; E, a, b = E[k], a[k], b[k]; m_ = 6; sg = 5; u = np.linspace(0, 1, m_)[None, :, None]; P = a[:, None] * (1 - u) + b[:, None] * u; T_ = (b - a) / np.linalg.norm(b - a, axis=1, keepdims=True); U = np.cross(T_, [.31, .88, .35]); U /= np.linalg.norm(U, axis=1, keepdims=True); W_ = np.cross(T_, U); r = .125 + .15 * (2 * np.linspace(0, 1, m_) - 1) ** 4; an = np.arange(sg) * TAU / sg; Vn = P[:, :, None] + r[None, :, None, None] * (np.cos(an)[None, None, :, None] * U[:, None, None] + np.sin(an)[None, None, :, None] * W_[:, None, None]); F = (lattice(m_, sg)[None] + (np.arange(len(E)) * m_ * sg)[:, None, None]).reshape(-1, 4); fm = mat("net", (.90, .92, .93), .22, 0, Subsurface_Weight=.25, Subsurface_Scale=.3, Coat_Weight=.5, Coat_Roughness=.08); o = S["net"] = fast(Vn.reshape(-1, 3), F, "net", fm); B.append(o)
    B += [area((OX - 26, -30, 30), (OX, 0, 2), 16, 17000, (1., .98, .95)), area((OX + 30, -24, 12), (OX, 0, 2), 16, 8000, (.94, .97, 1.)), area((OX + 4, 26, 26), (OX, 0, 4), 16, 9000, (1., .98, .95))]; S["A"], S["B"] = A, B; S["cam"] = Cam(30)
def frame(t):
    k = max(i for i, c in enumerate(CUTS) if t >= c - 1e-6); w = math.sin; cam = S["cam"]
    for o in S["A"]: o.hide_render = k == 1
    for o in S["B"]: o.hide_render = k != 1
    if k != 1:
        a = dirty(t); c = np.array([.16, .095, .045]) * S["hue"] + np.array([.045, .042, .042]) * (1 - S["hue"]); S["img"].pixels.foreach_set(np.concatenate([np.broadcast_to(c, (*a.shape, 3)), a[..., None]], -1).astype("f4").ravel()); S["img"].update(); x, off = sponge(t); zc = HS * .58 + .5; nr = math.atan(2 * CV * x); G = S["sp"]; jg = .05 * w(t * 37) * (off == 0); G.location = (x - off * .1, CV * x * x - .36 - off, zc + .25 + jg + off * .55); G.rotation_euler = (.05 + .03 * w(t * 17) - .05 * off, .03 * w(t * 13), nr); nodes(S["sm"])[2].inputs["Base Color"].default_value = (*(lerp(.86, v, .30 * cl(t / 11.)) for v in (.50, .46, .40)), 1)
        for o, f0, q, s in S["cb"]:
            i = int(f0 * 6) % 6; a_, b_, p, r = STK[i]; t0 = a_ + (b_ - a_) * ((f0 * 6) % 1); u = t - t0; o.hide_render = u < 0
            if u >= 0: xs, _ = sponge(t0); z0 = 1.1 + 1.6 * abs(q[0] % 1); tf = math.sqrt(2 * max(.01, z0 - .05) / 300.); v_ = min(u, tf); o.location = (xs + q[1] * 2.6 + 6 * q[2] * v_, CV * xs * xs - .9 - .7 * abs(q[3]) - 5 * v_, max(.05, z0 - 150 * v_ * v_)); o.scale = (s,) * 3; o.rotation_euler = (q[0] * 3 + 20 * v_, q[1] * 3, q[2] * 3)
        K = ((0., (-8., -35., 13., -3.6, 2.9)), (2.0, (-8., -31., 11.5, -4.4, 2.7)), (4.5, (-6., -28., 10.5, -4.0, 2.6)), (8.3, (2., -29., 11., 5.2, 2.7)), (11.2, (1., -33., 12.5, 4.2, 3.0)), (13.8, (-1., -36., 13.5, 2.2, 3.1))); q = keys(t, *K); cam.at(q[:3], (q[3], 0, q[4]), 30, focus=(q[3], -.6, 2.2), fstop=3.2, roll=math.radians(-54)); return
    u = t - 4.5; xn = -9. + 22. * float(ss(seg(t, 4.9, 7.9)) * .5 + .5 * seg(t, 4.9, 7.9)) + .25 * w(t * 23) * (t > 4.9); S["net"].location = (OX + xn - 6., 0, -.15 + .10 * w(t * 11)); fr = xn + 1.0
    for o, p, f, q, px in S["gr"]:
        # a bar of the net comes over the pore, hooks the grain and takes it along in the foam
        t0 = 4.9 + 3.0 * cl((px + 15. + 6 * f) / 26.); v = float(ss((t - t0) / .45)) if t > t0 else 0.; sx = xn - (-9. + 22. * cl((t0 + .2 - 4.9) / 3.0)); d = max(0., sx) * v; o.location = tuple(np.array((OX, 0, 0)) + p + np.array((d * (.9 + .1 * f), .4 * q[1] * v, v * (2.0 + 3.2 * f)))); o.rotation_euler = (q[0] + 4 * v, q[1] + 3 * v, q[2])
    d = u / 3.8; cam.at((OX - 7. + 6 * d, -31. + 2 * d, 11.5 - 1.5 * d), (OX - .5, 0, 2.3), 30, focus=(OX, -5., 1.), fstop=1.4)
