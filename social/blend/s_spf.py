"""Still: two sheets spread with sun cream, a hundred yellow beads thrown on each. SPF 30 lets 3 through, SPF 50 lets 2 through. Unit: centimetres, z up."""
from kit import *
import numpy as np
from s_perfume import clear
DUR = 1; SPP = 120; SIZE = (1080, 1350); S = {}; BG = "#4fb7e6"; G = 1.02; R = .40; HI = 3.3; Y = (0., 19.6)            # front: SPF 50, back: SPF 30
MISS = ([(2, 3), (7, 6)], [(1, 6), (5, 2), (8, 7)])
def scene():
    rng = np.random.default_rng(8); sc = bpy.context.scene; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .55, rot=2.0, tint=(1., .98, .95), bg=hexc(BG))
    cr = mat("cream", "#fffaf0", .24, 0, Subsurface_Weight=.35, Subsurface_Radius=(1., .85, .6), Subsurface_Scale=.25, Coat_Weight=.35, Coat_Roughness=.12); ac = clear("acryl", (.93, .985, 1.), .0, 1.49, (.93, .97, 1.)); bd = mat("bead", "#ffc21a", .10, 0, Coat_Weight=1., Coat_Roughness=.03, Subsurface_Weight=.10, Subsurface_Scale=.1)
    bm_ = lathe([(R * math.sin(a), -R * math.cos(a)) for a in np.linspace(0, math.pi, 26)], 44); bm_.materials.append(bd)
    def bead(p): o = obj("bead", bm_, None, 180); o.location = p; o.rotation_euler = tuple(rng.uniform(0, 3, 3)); return o
    for y0, miss in zip(Y, MISS):
        at = lambda i, j: ((i - 4.5) * G, y0 + (j - 4.5) * G); W = 10 * G + .9; n = 260; u, v = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); u, v = u.ravel(), v.ravel(); ph = rng.uniform(0, 6)
        # soft square with a wavy, hand-spread rim
        x, y = u * W / 2 * (1 - .10 * v ** 6), v * W / 2 * (1 - .10 * u ** 6); a = np.arctan2(y, x); m = np.maximum(np.abs(u), np.abs(v)); k = 1 + m ** 3 * (.035 * np.sin(5 * a + ph) + .022 * np.sin(11 * a + ph * 2)); x, y = x * k, y * k; edge = np.clip((1 - m) / .085, 0, 1); z = .56 * np.sqrt(1 - (1 - edge) ** 2)
        z += edge * (.050 * np.sin(x * 1.1 + 1.6 * np.sin(y * .55 + ph) + ph) + .022 * np.sin(x * 4.1 + 2.2 * np.sin(y * .8 + ph)))        # strokes of the spatula
        for i in range(10):
            for j in range(10):
                bx, by = at(i, j); d2 = (x - bx) ** 2 + (y + y0 - by) ** 2; z -= .17 * np.exp(-d2 / .10) - .035 * np.exp(-(np.sqrt(d2) - .47) ** 2 / .012)
        V = np.concatenate([np.stack([x, y + y0, z + HI], 1), np.stack([x, y + y0, np.full_like(x, HI + .004)], 1)]); I = np.arange(n * n).reshape(n, n); q = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 4); rim = np.concatenate([I[0], I[1:, -1], I[-1, ::-1][1:], I[::-1, 0][1:-1]]); r2 = np.roll(rim, -1); F = np.concatenate([q, q[:, ::-1] + n * n, np.stack([rim, rim + n * n, r2 + n * n, r2], 1)]); sl = fast(V, F, "slab", cr); shade(sl, 180)
        sh = obj("sheet", prism([(px, py + y0) for px, py in rrect(W + 1.5, W + 1.5, 1.0, 12)], HI - .32, HI - .02, "sheet", .05, 3), ac, 40)
        for i, j in miss:
            bx, by = at(i, j); c = obj("x", lathe([(0, HI - 1), (R + .07, HI - 1), (R + .07, HI + 1.2), (0, HI + 1.2)], 64)); c.location = (bx, by, 0); bpy.context.view_layer.update(); mods(sl, ("BOOLEAN", {"object": c, "operation": "DIFFERENCE", "solver": "EXACT"})); mods(sh, ("BOOLEAN", {"object": c, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(c)
        shade(sl, 60); shade(sh, 40)
        for sx in (-1, 1):
            for sy in (-1, 1): q = obj("leg", lathe([(0, 0), (.26, 0), (.30, .04), (.30, HI - .33), (0, HI - .33)], 40), ac, 40); q.location = (sx * (W / 2 + .15), y0 + sy * (W / 2 + .15), 0)
        for i in range(10):
            for j in range(10):
                if (i, j) in miss: continue
                bx, by = at(i, j); bead((bx + rng.normal(0, .02), by + rng.normal(0, .02), HI + .56 - .12 + R * .92))
    # the ones that got through lie on the floor in front of their sheet
    for p in ((-1.35, -9.2), (.75, -9.75)): bead((p[0], p[1], R))
    for p in ((-1.9, 10.5), (.1, 9.95), (1.75, 10.75)): bead((p[0], p[1], R))
    back = mat("back", BG, .85, 0, Emission_Color=hexc(BG), Emission_Strength=.30); f = obj("floor", box(600, 600, .2), back); f.location.z = -.1
    area((-22, -8, 30), (0, 8, 2), 9, 9500, (1, .97, .92)); area((26, -14, 18), (0, 6, 2), 12, 2600, (.93, .97, 1)); area((4, 44, 22), (0, 8, 2), 14, 5200, (1, .97, .93)); S["cam"] = Cam(24)
def frame(t): S["cam"].at((.0, -34, 62.), (.0, 10.7, 0), 31., focus=(0, 6., 3.), fstop=5.6)
def marks(): return where([(.75, -9.75, R), (1.75, 10.75, R), (0, Y[0], HI), (0, Y[1], HI), (6, Y[0], HI), (6, Y[1], HI)])
