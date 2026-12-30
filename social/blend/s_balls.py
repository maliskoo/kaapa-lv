"""Still: twenty balls of yarn, one of them cashmere: what 5 % on a label means. Unit: centimetres, seen from above, x right, y up."""
from kit import *
from s_velcro import tubes
import numpy as np
DUR = 1; SPP = 110; SIZE = (1080, 1350); S = {}; R0 = 2.42; STEP = 5.28; GOLD = (3, 1)                                  # column, row of the cashmere ball
def ball(seed, m, name):
    """a wound ball: bands of parallel three-ply yarn laid one over another in changing directions"""
    R = np.random.default_rng(seed); T, ply = [], []; nb = 17; t = np.linspace(0, 2 * np.pi, 150)
    for k in range(nb):
        n = R.normal(0, 1, 3); n /= np.linalg.norm(n); u = np.cross(n, R.normal(0, 1, 3)); u /= np.linalg.norm(u); v = np.cross(n, u); r = R0 - .42 + .42 * (k / (nb - 1)) ** .8; c0 = R.uniform(-.45, .45); q = int(R.integers(8, 13)); w = .205
        for j in range(q):
            d = c0 + (j - q / 2) * w + R.uniform(-.015, .015) + .05 * np.sin(t * 2 + R.uniform(0, 6)) + (t / (2 * np.pi) - .5) * w; rr = np.sqrt(np.clip(r * r - d * d, .05, None)) + .012 * np.sin(t * 5 + j); C = u[None] * (rr * np.cos(t))[:, None] + v[None] * (rr * np.sin(t))[:, None] + n[None] * d[:, None]
            rad = C / np.linalg.norm(C, axis=1, keepdims=True); tan = np.gradient(C, axis=0); tan /= np.linalg.norm(tan, axis=1, keepdims=True); side = np.cross(tan, rad); tw = t * r / .075 * .5 + j * 1.3
            for h in range(3): a = tw + h * 2.0944; T.append(C + (.052 * np.cos(a))[:, None] * rad + (.052 * np.sin(a))[:, None] * side)
    P = np.array(T); o = tubes(P, .062, name, m, 7)
    # fluff
    n = 2600; w = R.integers(0, len(P), n); k = R.integers(2, 147, n); b = P[w, k]; rad = b / np.linalg.norm(b, axis=1, keepdims=True); dr = R.normal(0, 1, (n, 3)); dr -= (dr * rad).sum(1, keepdims=True) * rad; dr /= np.linalg.norm(dr, axis=1, keepdims=True); L = R.uniform(.12, .42, n); s = np.linspace(0, 1, 7); F = b[:, None] + dr[:, None] * (L[:, None] * s)[..., None] + rad[:, None] * (L[:, None] * (.75 * s - .45 * s ** 2) + .04)[..., None]; f = tubes(F, .0055, name + "f", m, 3); return o, f
def yarn(name, c0, c1, sheen):
    m = mat(name, c0, .92, 0, Sheen_Weight=.6, Sheen_Roughness=.45, Sheen_Tint=sheen, Specular_IOR_Level=.15); n, l, b = nodes(m); g = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 9; a.inputs["Detail"].default_value = 9; a.inputs["Roughness"].default_value = .72; l.new(g.outputs["Object"], a.inputs["Vector"]); mr = N(n, "MapRange"); mr.inputs[1].default_value = .34; mr.inputs[2].default_value = .68; l.new(a.outputs[0], mr.inputs[0]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*hexc(c0), 1); mx.inputs[7].default_value = (*hexc(c1), 1); l.new(mr.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"])
    f = N(n, "TexNoise"); f.inputs["Scale"].default_value = 60; f.inputs["Detail"].default_value = 5; l.new(g.outputs["Object"], f.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .7; B.inputs["Distance"].default_value = .02; l.new(f.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
def scene():
    world("studio", .55, rot=2.2, tint=(1., .985, .96)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    gr = yarn("wool", "#5d6068", "#a3a6ad", (.9, .92, 1.)); go = yarn("cashmere", "#c8873e", "#f0bf7c", (1., .88, .68)); V = []
    for i in range(3): o, f = ball(10 + i, gr, f"b{i}"); V.append((o.data, f.data)); D.objects.remove(o); D.objects.remove(f)
    o, f = ball(31, go, "g"); G = (o.data, f.data); D.objects.remove(o); D.objects.remove(f); R = np.random.default_rng(3)
    for i in range(5):
        for j in range(4):
            me = G if (i, j) == GOLD else V[int(R.integers(0, 3))]; e = Euler(R.uniform(0, 6.28, 3)); x, y = (i - 2) * STEP + R.uniform(-.14, .14), (j - 1.5) * STEP + R.uniform(-.14, .14); s = R.uniform(.96, 1.03)
            for q in me: o = link(D.objects.new("ball", q)); o.location = (x, y, R0 * s * .98); o.rotation_euler = e; o.scale = (s, s, s)
            # the loose end of the yarn
            a = R.uniform(0, 6.28); P = [(x + math.cos(a + .5 * t) * (R0 * .6 + 1.25 * t), y + math.sin(a + .5 * t) * (R0 * .6 + 1.25 * t), .10 + max(0, .9 - 1.3 * t)) for t in np.linspace(0, 1.15, 9)] if (i + j) % 3 == 0 else None
            if P: tube(spline(P, 6), .11, "end", m=go if (i, j) == GOLD else gr, res=5)
    fl = obj("floor", box(200, 200, .1), mat("floor", (.8, .8, .8), .9)); fl.location.z = -.05; fl.is_shadow_catcher = True
    area((-26, 20, 26), (0, 0, 1), 9, 17000, (1, .95, .87)); area((26, -4, 24), (0, 0, 1), 16, 4200, (.90, .95, 1)); area((0, -26, 26), (0, 0, 1), 14, 3000, (1, 1, 1)); S["cam"] = Cam(30)
def frame(t): S["cam"].at((0, -13.5, 63), (0, 3.6, 0), 32.0, focus=(0, 0, 3), fstop=3.)
def marks(): x, y = (GOLD[0] - 2) * STEP, (GOLD[1] - 1.5) * STEP; return where([(x, y, R0 * 1.9), (x + R0, y, R0)])
