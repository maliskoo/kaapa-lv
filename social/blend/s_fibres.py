"""Still: four fibres in one scale, as under a microscope. Unit: 10 micrometres. x along the fibre, z towards the camera."""
from kit import *
import numpy as np
DUR = 1; SPP = 80; SIZE = (1080, 1350); S = {}; X0, X1 = -6.6, 26.
rng = np.random.default_rng(3)
def wave(n, seed, amp=1.): r = np.random.default_rng(seed); return lambda x: sum(amp / (k + 1) * np.sin(x * f + p) for k, (f, p) in enumerate(zip((n, n * 2.3, n * 4.1), r.uniform(0, 6, 3))))
def sweep(name, m, y, zc, prof, nu, nv, cy, cz, hole=None, rough=.0):
    """prof(x, a) -> (across, up) of the outline at x and angle a; closed at the left end, with an inner channel if hole is given"""
    x = np.linspace(X0, X1, nu)[:, None]; a = np.linspace(0, 2 * np.pi, nv, endpoint=False)[None]; P, Q = prof(x, a); yy = y + cy(x) - cy(np.array(X0)); zz = zc + cz(x)
    V = np.stack([np.broadcast_to(x, P.shape), yy + P, zz + Q], -1); F = [lattice(nu, nv)[:, ::-1]]; V = [V.reshape(-1, 3)]; n = nu * nv
    p0, q0 = P[0], Q[0]; c0, d0 = yy[0, 0], zz[0, 0]; rings = []; r = np.random.default_rng(9)
    if hole is None: hp, hq = p0 * .001, q0 * .001
    else: hp, hq = hole(a[0])
    for t in np.linspace(0, 1, 26): rings.append(np.stack([np.full(nv, X0 - .035 * math.sin(math.pi * min(1, t * 6) / 2)) + rough * r.normal(size=nv) * (0 < t < 1), c0 + p0 + (hp - p0) * t, d0 + q0 + (hq - q0) * t], -1))
    if hole is not None: rings += [np.stack([np.full(nv, X0 + dx), c0 + hp, d0 + hq], -1) for dx in (.03, .12, .3, .45)]
    k = len(rings); V.append(np.concatenate(rings)); F.append(lattice(k, nv) + n)
    return fast(np.concatenate(V), np.concatenate(F), name, m)
def fibre(name, col, rough, sss, rad, coat=0., trans=0., bump=0., stretch=(1, 1, 1), scale=3.):
    m = mat(name, col, rough, 0, Subsurface_Weight=sss, Subsurface_Radius=rad, Subsurface_Scale=.5, Coat_Weight=coat, Coat_Roughness=.12, Transmission_Weight=trans, IOR=1.5)
    if bump:
        n, l, b = nodes(m); c, mp, t, bp = N(n, "TexCoord"), N(n, "Mapping"), N(n, "TexNoise"), N(n, "Bump"); mp.inputs["Scale"].default_value = stretch; t.inputs["Scale"].default_value = scale; t.inputs["Detail"].default_value = 6; bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .06; l.new(c.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], t.inputs["Vector"]); l.new(t.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"])
    return m
def scene():
    world("studio", .38, rot=1.2, tint=(1., .97, .96)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    # wool: overlapping scales, each a little thicker towards its free edge
    L = .80; ns = int((X1 - X0) / L) + 6; r = np.random.default_rng(5); A = [(r.uniform(0, 6.28, 4), r.uniform(.4, 1., 4)) for _ in range(ns)]; off = r.uniform(-.15, .15, ns)
    def edge(i, a): ph, am = A[i]; return X0 - 2 * L + i * L + off[i] + .20 * am[0] * np.sin(a + ph[0]) + .17 * am[1] * np.sin(2 * a + ph[1]) + .05 * am[2] * np.sin(5 * a + ph[2]) + .018 * am[3] * np.sin(9 * a + ph[3])
    def wool(x, a):
        E = np.stack([edge(i, a[0]) for i in range(ns)]); x_ = np.broadcast_to(x, (x.shape[0], a.shape[1])); R = np.full(x_.shape, 1.); 
        for i in range(ns - 1): f = np.clip((x_ - E[i]) / np.maximum(E[i + 1] - E[i], .12), -1, 1); k = (f >= 0) & (f < 1); f = 1 - f; R[k] = (1.0 + .115 * np.abs(f) ** .8 * (1 - np.clip((f - .96) / .04, 0, 1) ** 2 * .5))[k]
        R = R * 1.06 * (1 + .03 * np.sin(x * .9 + 1)); return R * np.cos(a) * 1.02, R * np.sin(a) * .97
    sweep("wool", fibre("wool", (.86, .66, .42), .42, .16, (.9, .5, .25), coat=.0, bump=.14, stretch=(.35, 2.5, 2.5), scale=3.), 5.3, 1.7, wool, 5200, 420, wave(.21, 1, .42), wave(.17, 2, .3), rough=.0015)
    # cotton: a flat ribbon with rolled edges that twists one way, then the other
    xs = np.linspace(X0, X1, 6000); rate = np.interp(xs, [X0, X0 + 2.4, 0.6, 5.2, 7., 11, 13, 18, 20, X1], [.05, .5, .95, .8, -.1, -.95, -.6, .7, .9, .3]); ph = np.cumsum(rate) * (xs[1] - xs[0]) + .35; wd = wave(.7, 8, .05)
    def bean(a, s=1.): u, v = np.cos(a), np.sin(a); w = 1.02; X = w * np.sign(u) * np.abs(u) ** .86; T = .20 + .15 * np.abs(u) ** 2.2 * (1 - np.abs(u) ** 9 * .3); return X, np.sign(v) * np.abs(v) ** .75 * T * 1.15 + .13 * u ** 2
    def cotton(x, a):
        p, q = bean(a); w = 1 + wd(x); wr = .018 * np.sin(6 * a + x * 3.1) * np.sin(x * 1.7 + 2 * a) + .012 * np.sin(11 * a - x * 5.3); p, q = p * w, q * (1 + wr * 6) + wr; t = np.interp(x, xs, ph); return p * np.cos(t) - q * np.sin(t), p * np.sin(t) + q * np.cos(t)
    def lumen(a): p, q = bean(a); p, q = p * .60, (q - .13 * np.cos(a) ** 2) * .30 + .13 * (np.cos(a) * .6) ** 2; t = ph[0]; return p * math.cos(t) - q * math.sin(t), p * math.sin(t) + q * math.cos(t)
    sweep("cotton", fibre("cotton", (.90, .89, .85), .5, .2, (.8, .7, .6), bump=.45, stretch=(.8, 2, 2), scale=5.), 1.75, 1.6, cotton, 4200, 360, wave(.24, 11, .30), wave(.2, 12, .25), lumen, rough=.008)
    # silk: a rounded triangle, long and even
    def silk(x, a): r_ = .60 * (1 + .155 * np.cos(3 * (a - 1.2 - .05 * x)) + .02 * np.cos(6 * (a - 1.2 - .05 * x))) * (1 + .035 * np.sin(x * .55 + .7)); r_ = r_ + .004 * np.sin(23 * a + .3 * np.sin(x)); return r_ * np.cos(a), r_ * np.sin(a)
    sweep("silk", fibre("silk", (.96, .50, .12), .15, .12, (.9, .6, .3), coat=.7, bump=.10, stretch=(.12, 6, 6), scale=4.), -1.8, 1.3, silk, 2600, 300, wave(.19, 21, .28), wave(.16, 22, .2), rough=.001)
    # polyester: pulled through a round nozzle
    sweep("poly", fibre("poly", (.20, .50, .92), .07, .12, (.4, .6, .9), coat=1., trans=.0), -5.3, 1.3, lambda x, a: (.68 * np.cos(a) + 0 * x, .68 * np.sin(a) + 0 * x), 1600, 220, wave(.15, 31, .22), wave(.14, 32, .2), rough=.0)
    f = obj("floor", box(300, 300, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = -.05; f.is_shadow_catcher = True
    area((6, 26, 20), (0, 0, 1), 11, 8600, (1, .95, .90)); L1 = area((-40, 6, 30), (-4, 0, 1), 30, 3600, (1, .96, .95)); L2 = area((-6, -26, 8), (0, 0, 1.5), 10, 1500, (.80, .88, 1)); L1.data.use_shadow = L2.data.use_shadow = False; S["cam"] = Cam(20)
def frame(t): S["cam"].at((-42, .75, 40.), (-1.6, .75, .8), 20.7, focus=(X0, 0, 2.6), fstop=2.2)
def marks(): return where([(X0, 5.3, 1.7), (X0, 1.75, 1.6), (X0, -1.8, 1.3), (X0, -5.3, 1.3), (X0, -4.3, 1.3), (X0, -6.3, 1.3)])
