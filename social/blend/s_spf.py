"""Still: two sun-yellow bars spread with sun cream. The cream covers 97 % of the upper one (SPF 30) and 98 % of the lower one (SPF 50): what stays yellow gets through. Unit: centimetres, z up, seen from above."""
from kit import *
import numpy as np
DUR = 1; SPP = 150; SIZE = (1080, 1350); S = {}; BG = "#58bdea"; L, H = 16., 4.5; ROW = (3.1, -5.5); SHARE = (.97, .98)
def noise(n, step, rng, amp=1.):
    """smooth random line: n samples, a new value every `step` samples"""
    k = int(n / step) + 4; p = rng.normal(0, 1, k); x = np.arange(n) / step; i = x.astype(int); f = x - i; f = f * f * (3 - 2 * f); return amp * (p[i] * (1 - f) + p[i + 1] * f)
def stroke(share, seed):
    """cream drawn along the bar with a notched spatula: ridges that wander together, a lip where the tool was lifted"""
    rng = np.random.default_rng(seed); nx, ny = 1500, 460; xe = -L / 2 + L * share; u = np.linspace(0, 1, nx); w = np.linspace(-1, 1, ny); yb = H / 2 + .05
    X0 = -L / 2 - .05; endw = noise(ny, 34, rng, .055) + noise(ny, 9, rng, .016); endw -= endw.mean(); top = yb + noise(nx, 90, rng, .035); bot = yb + noise(nx, 110, rng, .035)
    U, W = np.meshgrid(u, w); XE = (xe + endw)[:, None]; X = X0 + (XE - X0) * U; Y = np.where(W > 0, W * top[None, :], W * bot[None, :])
    path = (.62 + .10 * np.sin(X * .21 + seed)) * np.sin(X * 1.18 + .35 * np.sin(X * .4 + seed) + seed) + .12 * np.sin(X * 2.6 + 2.1 * seed); V = Y - path * (1 - .75 * np.abs(W) ** 6); m = 2600; v0 = np.linspace(-4, 4, m)
    # one cross-section of the notched tool, blended into a second one along the way
    def comb():
        c = np.zeros(m)
        for f, a in ((.52, .20), (.98, .13), (1.9, .050), (4.2, .010)): c += a * (2 * np.abs(np.sin(np.pi * f * v0 + rng.uniform(0, 6) + .5 * np.sin(v0 * 1.7 + rng.uniform(0, 6)))) ** 1.15 - 1)
        return c + noise(m, 90, rng, .008)
    c1, c2, c3 = comb(), comb(), comb(); q = np.interp(V, v0, c1); q2 = np.interp(V, v0, c2); q3 = np.interp(V, v0, c3); s = .5 + .5 * np.sin(X * .33 + seed * 1.3); r = np.clip((X + 3) / 9, 0, 1); Z = .55 + (q * (1 - s) + q2 * s) * (1 - .35 * r) + q3 * .35 * r
    Z += .055 * np.sin(X * .9 + 1.7 * np.sin(Y * .8 + seed)) + .006 * np.sin(X * 9 + 3 * np.sin(Y * 2.2)) * (.5 + .5 * np.sin(X * 1.1 + seed)) ** 3                      # the hand is not a machine
    d = XE - X; lip = .7 + .3 * noise(ny, 60, rng, .6)[:, None]; Z += lip * (.30 * np.exp(-((d - .42) / .20) ** 2) - .13 * np.exp(-((d - 1.05) / .30) ** 2)); Z += .20 * np.exp(-((X - X0 - .75) / .5) ** 2) * (.7 + .3 * np.sin(Y * 2.4 + seed))
    e = np.minimum.reduce([(top[None, :] - Y) / .52, (bot[None, :] + Y) / .52, (X - X0) / .52, d / .34]); e = np.clip(e, 0, 1); Z = .012 + np.maximum(Z, .10) * np.sqrt(1 - (1 - e) ** 2)
    P = np.stack([X, Y, Z], -1).reshape(-1, 3); I = np.arange(nx * ny).reshape(ny, nx); F = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); return P, F
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .50, rot=2.4, tint=(1., .98, .95), bg=hexc(BG))
    cr = mat("cream", "#fff9ee", .23, 0, Subsurface_Weight=.45, Subsurface_Radius=(1., .88, .70), Subsurface_Scale=.22, Coat_Weight=.45, Coat_Roughness=.09); n, l, b = nodes(cr); c = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 3.2; a.inputs["Detail"].default_value = 9; l.new(c.outputs["Object"], a.inputs["Vector"]); bp = N(n, "Bump"); bp.inputs["Strength"].default_value = .04; bp.inputs["Distance"].default_value = .03; l.new(a.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"])
    ye = mat("yellow", "#ffbb00", .38, 0, Coat_Weight=.25, Coat_Roughness=.2, Subsurface_Weight=.08, Subsurface_Scale=.1)
    for i, (y, sh) in enumerate(zip(ROW, SHARE)):
        o = obj("bar", prism(rrect(L, H, .22, 10), -.55, 0, "bar", .07, 4), ye, 40); o.location = (0, y, .55); P, F = stroke(sh, 3 + 4 * i); q = fast(P, F, "cream", cr); q.location = (0, y, .55); shade(q, 180)
    f = obj("floor", box(400, 400, .2), mat("floor", BG, .62, 0, Emission_Color=hexc(BG), Emission_Strength=.10)); f.location.z = -.1
    area((-18, 15, 14), (0, 0, .5), 4.5, 6000, (1, .97, .92)); area((14, 16, 24), (0, -1, 0), 14, 2300, (.96, .98, 1)); area((2, -26, 28), (0, -2, 0), 18, 1500, (1, .98, .96)); area((0, 4, 46), (0, 0, 0), 16, 1500, (1, 1, 1)); S["cam"] = Cam(22)
def frame(t): S["cam"].at((0, -13.5, 54.5), (0, .9, 0), 23.2, focus=(0, 0, .9), fstop=8., upv=(0, 1, 0))
def marks(): return where([(-L / 2, ROW[0] + H / 2, .6), (L / 2, ROW[0] - H / 2, .6), (-L / 2, ROW[1] + H / 2, .6), (L / 2, ROW[1] - H / 2, .6)])
