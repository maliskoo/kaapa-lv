"""Why worn tyres float: two tyres roll over a wet glass road, seen from below. In the deep grooves of the new one the water runs off and the rubber stays on the road, black and dry; on the worn one it has nowhere to go, creeps in from the front until the whole tyre swims, and the wheel stops turning. Unit cm, the road is z = 0, the tyres run towards +y, the camera rides along under the glass."""
from kit import *
import numpy as np, s_belt as T
from s_epaper import cloud, setp
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
DUR = 13.8; SPP = 34; SHUTTER = .4; S = {}; TAU = 2 * math.pi; XT = 11.6; PPC = 46; WX, WY = 23.2, 60.; W, H = int(WX * PPC), int(WY * PPC); RR = 32.; LP = 18.2; HA = 7.3; V0 = 30.; DEPTH = (.80, .13)
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def groove(s, x, d, aa=.035):
    """how deep the tread is cut at (s along, x across): 0 rubber on the road, 1 bottom of a groove; d = 0 new, 1 worn"""
    ed = lambda q, w: np.clip((w - np.abs(q)) / aa + .5, 0, 1); g = np.maximum(ed(np.abs(x) - 4.75, .50), .0); g = np.maximum(g, ed(np.abs(x) - 7.35, .17) * (1 - d)); p = 2.6; f = lambda sl, ph, pp=p: ((s + sl * np.abs(x) + ph) / pp + .5) % 1 * pp - pp / 2
    sh = (np.abs(x) > 5.0); g = np.maximum(g, np.where(sh, ed(f(.28, 0.), .20), 0)); g = np.maximum(g, np.where(sh & (np.abs(x) < 9.), ed(f(.28, 1.3), .045), 0) * (1 - d)); ce = (np.abs(x) < 4.5); nm = np.abs(((s / LP) % 1) - .5) * LP; out_ = nm > 2.0                                    # room for the name
    g = np.maximum(g, np.where(ce & out_ & (np.abs(x) > 1.3), ed(f(-.42, .6), .15), 0)); g = np.maximum(g, np.where(ce & out_ & (np.abs(x) <= 2.6), ed(f(.42, 1.7, 2.6), .045), 0) * (1 - d)); return g
def name(s, x):
    L = S["logo"]; h, w = L.shape; wd = 7.5; ht = wd / 3.94; u = (x + wd / 2) / wd; v = ((s / LP) % 1 - .5) * LP / ht + .5; ok = (u > 0) & (u < 1) & (v > 0) & (v < 1); o = np.zeros_like(x); o[ok] = L[((1 - v[ok]) * (h - 1)).astype(int), ((u[ok]) * (w - 1)).astype(int)]; return o
def spin(t): return V0 * t
def spin2(t):
    """the worn one turns slower and slower once it swims"""
    a = 7.4; q = max(0., t - a); return V0 * t - V0 * .82 * (q - 1.1 * (1 - math.exp(-q / 1.1)))
LIFT = lambda t: float(ss((t - 6.3) / 2.6))
def rest(x, y):
    """the gap between a smooth tyre and the road"""
    a = HA - 2.1 * np.clip(np.abs(x) / 9.2, 0, 1) ** 3; return np.where(np.abs(y) > a, np.sqrt(RR * RR - a * a) - np.sqrt(np.clip(RR * RR - y * y, .5, None)), 0.) + .55 * np.clip(np.abs(x) - 8.5, 0, None) ** 2, a
def scene():
    rng = np.random.default_rng(6); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .55, rot=.6, tint=(.95, .98, 1.), bg=hexc("#bcd6e4")); S["logo"] = np.asarray(Image.open(os.path.join(HERE, "logo.png")).convert("L").resize((960, 244), Image.LANCZOS), "f4") / 255; S["logo"] = S["logo"][:, :]
    rub = grime(mat("rubber", (.022, .022, .024), .50, 0, Specular_IOR_Level=.45), .55, .08, .10); S["rub"] = rub; S["ty"] = []
    nu, nv = 900, 300; s = np.linspace(-31.6, 31.6, nu); x = np.linspace(-9.9, 9.9, nv); S["s"], S["x"] = np.meshgrid(s, x, indexing="ij")
    for i in range(2):
        xc = (-1, 1)[i] * XT; tr = fast(np.random.rand(nu * nv, 3), lattice(nu, nv, False), "tread", rub); tr.location = (xc, 0, 0); shade(tr, 60)
        prof = [(-9.9, 30.3), (-10.8, 27.5), (-10.9, 25.2), (-10.0, 22.4), (-9.0, 20.9), (-9.0, 19.), (9.0, 19.), (9.0, 20.9), (10.0, 22.4), (10.9, 25.2), (10.8, 27.5), (9.9, 30.3), (8.8, 31.1), (0, 31.3), (-8.8, 31.1)]; o = obj("carcass", lathe([(r, z) for z, r in prof] + [(prof[0][1], prof[0][0])], 260), rub, 60); o.rotation_euler = (0, math.pi / 2, 0); o.location = (xc, 0, RR - .2); al = obj("rim", lathe([(0, -5), (17, -7), (19.5, -8.6), (19.5, 8.6), (17, 7), (0, 5)], 120), mat("rim", (.7, .71, .74), .3, 1.), 40); al.rotation_euler = (0, math.pi / 2, 0); al.location = (xc, 0, RR - .2); im = D.images.new(f"wet{i}", W, H, alpha=True); im.colorspace_settings.name = "Non-Color"; m = mat(f"water{i}", (.1, .5, .8), .16, 0, Coat_Weight=.35, Coat_Roughness=.05, Specular_IOR_Level=.4); n, l, b = nodes(m); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; ti = N(n, "TexImage"); ti.image = im; ti.extension = "EXTEND"; ti.interpolation = "Cubic"; l.new(uv.outputs[0], ti.inputs[0]); l.new(ti.outputs[0], b.inputs["Base Color"]); l.new(ti.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .34; l.new(ti.outputs[1], b.inputs["Alpha"]); g = grid(2, 2, "wet"); setv(g, np.array([(xc - WX / 2, -WY / 2, .004), (xc + WX / 2, -WY / 2, .004), (xc - WX / 2, WY / 2, .004), (xc + WX / 2, WY / 2, .004)])); wo = obj("wet", g, m); wo.visible_shadow = False; S["ty"].append((tr, im, xc))
    nz = lambda a, b, sd: (lambda q: (q - q.mean()) / q.std())(gf(np.random.default_rng(sd).normal(0, 1, (H, W)).astype("f4"), (a, b), mode="wrap")); S["n1"], S["n2"], S["n3"], S["n4"] = nz(46, 3.2, 1), nz(12, 12, 2), nz(4, 3.5, 3), nz(30, 26, 4)
    gy, gx = np.meshgrid(np.linspace(-WY / 2, WY / 2, H), np.linspace(-WX / 2, WX / 2, W), indexing="ij"); S["gx"], S["gy"] = gx.astype("f4"), gy.astype("f4")
    # air bubbles that run with the water
    nb = 2600; S["nb"] = nb; S["b"] = dict(l=rng.choice([-4.75, 4.75], nb) + rng.uniform(-.36, .36, nb), y=rng.uniform(0, 1, nb), v=rng.uniform(1.25, 1.75, nb), r=rng.uniform(.028, .10, nb) * rng.choice([1, 1, 1, 1.6], nb), fx=rng.uniform(-11.5, 11.5, nb), k=rng.random(nb)); bm = mat("bubble", (.90, .97, 1.), .06, 0, Coat_Weight=1., Emission_Color=(.8, .95, 1.), Emission_Strength=.22); S["bub"] = [cloud(f"bub{i}", nb, S["b"]["r"], bm) for i in range(2)]; [setattr(o, "location", (c, 0, 0)) for o, c in zip(S["bub"], (-XT, XT))]
    area((-50, 20, -70), (0, 0, 0), 50, 130000, (1., .98, .95)); area((60, -20, -60), (0, 0, 0), 40, 70000, (.93, .97, 1.)); area((0, 60, 50), (0, 20, 0), 60, 60000, (1, 1, 1)); S["cam"] = Cam(30)
def wet(i, t):
    """colour and cover of the water under tyre i"""
    x, y = S["gx"], S["gy"]; trav = spin(t) if i == 0 else spin2(t); s = y + trav; g0, a = rest(x, y); g = groove(s, -x, i).astype("f4"); nm = name(s, -x) * (1 - i); lf = LIFT(t) if i else 0.; roll = lambda q, v: np.roll(q, -int(round(v * t * PPC)) % H, 0)
    # the edge up to which the water has crept under the worn tyre
    n4 = np.roll(S["n4"], -int(round(.25 * V0 * t * PPC)) % H, 0); ed = lerp(HA + .2, -HA - 4., lf) + .55 * n4 * (.3 + lf) + .035 * x * x * (1 - lf) * 0 + .9 * np.cos(x / 9. * math.pi / 2) * lf * (1 - lf) * 4 * -1; crept = ss((y - ed) / .8) if i else 0 * x
    ins = ss((a - np.abs(y)) / .55 + .5) * ss((9.05 - np.abs(x)) / .25 + .5); cut = np.maximum(g, nm); n1, n2, n3 = roll(S["n1"], V0 * 1.55), roll(S["n2"], V0), roll(S["n3"], V0); sw = S["n1b"] if False else np.roll(S["n1"], (-int(round(V0 * .9 * t * PPC)) % H, 311), (0, 1)); beh = (1 - ins) * (y < 0) * ss((9.05 - np.abs(x)) / .25 + .5)
    film = np.clip(.10 + .11 * sw, 0, .5); lane = np.exp(-((np.abs(x) - 4.75) / .62) ** 2) * (1 if i == 0 else .9); trail = np.clip(np.maximum(lane * (.80 + .22 * n1), film) if i == 0 else np.maximum(lane * .9, .22 + .16 * sw), 0, 1); trail = np.maximum(trail, crept * .62); q = ss((-a - y) / 2.2)
    under = np.maximum(cut * (1 if i == 0 else .85), crept * (.60 + .05 * n1)); back = under * (1 - q) + trail * q; open_ = .62 + .30 * np.exp(-np.clip(np.abs(y) - a, 0, None) / 4.); open_ = np.where(np.abs(x) < 9.6, open_, .62); al = open_ * (1 - ins - beh) + under * ins * .97 + back * beh
    ahead = np.exp(-((y - a - 1.0 - .25 * n2) / (.80 + .30 * i)) ** 2) * ss((9.6 - np.abs(x)) / .6); foam = .95 * ahead * (1 + .30 * n3 + .25 * n2); strk = np.clip((n1 - .75) * .9, 0, 1) * np.maximum(cut * (1 - crept), crept * .50); foam = np.maximum(foam, np.where(y < a, 0, np.clip((n2 - 1.35) * .6, 0, 1))); foam = np.clip(foam * (1 - ins * .7) + strk * ins + beh * np.clip((n1 - .5) * .7, 0, 1) * trail, 0, 1)
    dp = np.clip((.60 + .16 * n1 * cut + .10 * n2) * ins + (.44 + .12 * n2) * (1 - ins) + .22 * crept * np.maximum(ins, beh), 0, 1)[..., None]; c = np.array([.16, .62, .86]) * (1 - dp) + np.array([.012, .23, .56]) * dp; c = c * (1 - foam[..., None]) + np.array([.86, .95, 1.]) * foam[..., None]; al = np.clip(np.maximum(al, foam * .92), 0, 1); return np.concatenate([c, al[..., None]], -1).astype("f4")
def frame(t):
    s, x = S["s"], S["x"]; w = math.sin; side = [1, 1]
    for i, (tr, im, xc) in enumerate(S["ty"]):
        trav = spin(t) if i == 0 else spin2(t); lf = LIFT(t) if i else 0.; d = DEPTH[i]; g0, a = rest(x, s); g = np.maximum(groove(s + trav, -x, i, .07), name(s + trav, -x) * (1 - i) * .6); up = .30 * lf * ss((s + HA + 5 - 2 * HA * (1 - lf)) / 6.); z = g0 * (1 + .0) + g * d + up + .012; setv(tr.data, np.stack([x, s, z], -1)); im.pixels.foreach_set(wet(i, t).ravel()); im.update()
        b = S["b"]; yy = (b["y"] * WY - V0 * b["v"] * t) % WY - WY / 2; yo = (b["y"] * WY - V0 * t) % WY - WY / 2; _, aa = rest(b["l"], yy); ing = (b["k"] < .55); px = np.where(ing, b["l"], b["fx"]); py = np.where(ing, yy, yo); ins = (np.abs(py) < HA + .3) & (np.abs(px) < 9.1); hide = np.where(ing, (py > HA + .6) | (py < -HA - 7), ins & ((lf * 1.25 * (2 * HA + 5)) < (HA + .4 - py)) | ((py < -HA) & (np.abs(px) < 9.) & (b["k"] < .9) & (lf < .5))); P = np.stack([px, py, np.where(hide, 500., .0) + b["r"] * .4], -1); setp(S["bub"][i], P); S["bub"][i].data.attributes["radius"].data.foreach_set("value", np.where(hide, 1e-4, b["r"]).astype("f4"))
    # both, close to the new one, over to the worn one, both again
    K = ((0., (0., 9., -84., 0., 1.5)), (1.5, (0., 7., -80., 0., 1.)), (3.0, (-XT, 5., -40., -XT, .6)), (5.6, (-XT + .6, -3., -37., -XT + .3, -.4)), (6.8, (XT, 4., -43., XT, .8)), (10.4, (XT - .6, -3., -41., XT - .2, 0.)), (11.9, (0., 5., -82., 0., .5)), (13.8, (0., 8., -80., 0., .5))); q = keys(t, *K); S["cam"].at((q[0], q[1], q[2]), (q[3], q[4], 0), 36, focus=(q[3], q[4], 0), fstop=8., upv=(0, 1, 0))
