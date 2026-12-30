"""Still: a makeup palette whose pans carry shades that shops here really sell (data/palette.json, lightest row first), a brush lying across it. Unit: centimetres."""
from kit import *
import numpy as np, json
DUR = 1; SPP = 96; SIZE = (1080, 1350); S = {}; NX, NY = 7, 9; PI_ = 2.62; PR = 1.08
def scene():
    world("studio", .62, rot=2.0, tint=(1., .985, .97)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; rng = np.random.default_rng(4)
    cols = json.load(open(os.path.join(HERE, "..", "data", "palette.json"))); tray = grime(mat("tray", "#1c1015", .34, 0, Coat_Weight=.5, Coat_Roughness=.16), 1.4, .05); alu = grime(mat("alu", (.80, .79, .78), .26, 1.), 5., .05)
    W, H = NX * PI_ + 1.0, NY * PI_ + 1.0; T = link(D.objects.new("T", None)); o = obj("tray", prism(rrect(W, H, 1.5, 14), -1.0, 0, "tray", .12, 4), tray); cut = []
    for i in range(NX * NY): me = lathe([(0, -.55), (PR + .05, -.55), (PR + .05, .2), (0, .2)], 72); q = obj("x", me); q.location = ((i % NX - (NX - 1) / 2) * PI_, ((NY - 1) / 2 - i // NX) * PI_, 0); cut.append(q)
    bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q in cut]; bpy.context.view_layer.objects.active = cut[0]; bpy.ops.object.join(); c = bpy.context.view_layer.objects.active; bpy.context.view_layer.update(); mods(o, ("BOOLEAN", {"object": c, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(c); shade(o, 30); o.parent = T
    ring = lathe([(PR + .045, -.50), (PR + .045, -.05), (PR + .02, -.035), (PR - .03, -.035), (PR - .05, -.06), (PR - .05, -.50)], 96)
    for p in ring.polygons: p.use_smooth = True
    ring.materials.append(alu); n, k = 46, 120; a = np.linspace(0, 2 * np.pi, k, endpoint=False); r = np.linspace(.004, PR - .06, n)
    X = (r[:, None] * np.cos(a)).ravel(); Y = (r[:, None] * np.sin(a)).ravel(); q = np.hypot(X, Y) / PR; F = lattice(n, k)
    for i in range(NX * NY):
        x, y = (i % NX - (NX - 1) / 2) * PI_, ((NY - 1) / 2 - i // NX) * PI_; g = obj("ring", ring); g.location = (x, y, 0); g.parent = T; h = cols[i % len(cols)]; ph = rng.uniform(0, 6.28); worn = i in S.get("used", (23, 38))
        Z = -.115 + .045 * (1 - q ** 2) - .05 * np.clip((q - .86) / .1, 0, 1) ** 2; w = np.abs(np.sin((X * math.cos(ph) + Y * math.sin(ph)) * 0 + 9 * q)) * 0
        Z = Z + .012 * np.cos(np.clip(q, 0, .8) * 26) * (q < .82) if i % 3 != 1 else Z + .010 * np.cos((X + Y) * 9.) * np.clip((.86 - q) / .1, 0, 1)
        if worn: d = np.hypot(X - .25 * math.cos(ph), Y - .25 * math.sin(ph)); Z -= .17 * np.exp(-(d / .55) ** 4) + .012 * np.sin(np.arctan2(Y, X) * 3 + d * 16) * np.exp(-(d / .7) ** 4)
        m = mat("p%d" % i, h, .86, 0, Sheen_Weight=.35, Sheen_Roughness=.5) if i % 5 != 2 else mat("p%d" % i, h, .42, .35, Sheen_Weight=.2); ns, l, b = nodes(m); c = N(ns, "TexCoord"); v = N(ns, "TexNoise"); v.inputs["Scale"].default_value = 26; v.inputs["Detail"].default_value = 9; l.new(c.outputs["Object"], v.inputs["Vector"]); B = N(ns, "Bump"); B.inputs["Strength"].default_value = .34; B.inputs["Distance"].default_value = .03; l.new(v.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
        s = fast(np.stack([X, Y, Z], -1), F, "powder", m); s.location = (x, y, 0); s.parent = T
        if worn:                                                          # loose powder beside the pan
            for j in range(26): e = obj("crumb", crumb if (crumb := S.get("cr%d" % i)) else S.setdefault("cr%d" % i, lathe([(0, -.02), (.02, 0), (.012, .02), (0, .024)], 6)), m); t = rng.uniform(0, 6.28); rr = PR + abs(rng.normal(.12, .16)); e.location = (x + rr * math.cos(t), y + rr * math.sin(t), .012); e.scale = (rng.uniform(.5, 1.5),) * 3; e.parent = T
    # the brush: lacquered handle, gold ferrule, soft hair with powder on its tips
    G = link(D.objects.new("brush", None)); hd = obj("handle", lathe([(0, 0), (.28, .05), (.40, .5), (.46, 2.), (.44, 5.), (.36, 9.), (.30, 12.)], 64), mat("handle", "#8f1230", .10, 0, Coat_Weight=1., Coat_Roughness=.03), 60); fr = obj("fer", lathe([(.29, 11.9), (.33, 11.95), (.33, 12.1), (.31, 12.15), (.31, 12.5), (.33, 12.55), (.36, 13.4), (.46, 14.6), (.47, 14.7), (.45, 14.72), (.40, 14.4)], 64), grime(mat("gold", (.94, .68, .36), .16, 1.), 6., .04), 40)
    nh = 5200; u = np.sqrt(rng.uniform(0, 1, nh)); th = rng.uniform(0, 2 * np.pi, nh); L = 2.75 * (1 - .20 * u ** 2.5) + rng.normal(0, .05, nh); sg = np.linspace(0, 1, 7); V = []; FF = []; UV = []
    for j, sj in enumerate(sg): rr = u * (.40 + .52 * math.sin(min(1, sj * 1.18) * math.pi * .56) * (1 - .10 * sj ** 4)); V.append(np.stack([rr * np.cos(th + .05 * sj), rr * np.sin(th + .05 * sj), 14.3 + L * sj], -1))
    V = np.stack(V, 1); wd = .0105 * (1 - sg ** 3 * .75); per = np.stack([-np.sin(th), np.cos(th), 0 * th], -1); rad = np.stack([np.cos(th), np.sin(th), 0 * th], -1); P = np.stack([V + wd[None, :, None] * per[:, None], V + wd[None, :, None] * (-.5 * per + .87 * rad)[:, None], V + wd[None, :, None] * (-.5 * per - .87 * rad)[:, None]], 2); base = (np.arange(nh) * 21)[:, None, None]; J = np.arange(6)[None, :, None] * 3; K_ = np.arange(3)[None, None, :]; F2 = np.stack([base + J + K_, base + J + (K_ + 1) % 3, base + J + 3 + (K_ + 1) % 3, base + J + 3 + K_], -1).reshape(-1, 4)
    hair = mat("hair", "#efe3d6", .55, 0, Sheen_Weight=.4); ns, l, b = nodes(hair); c = N(ns, "TexCoord"); sp = N(ns, "SeparateXYZ"); l.new(c.outputs["Object"], sp.inputs[0]); mr = N(ns, "MapRange"); mr.inputs[1].default_value = 15.6; mr.inputs[2].default_value = 16.9; l.new(sp.outputs[2], mr.inputs[0]); mx = N(ns, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*hexc("#efe3d6"), 1); mx.inputs[7].default_value = (*hexc(cols[23 % len(cols)]), 1); l.new(mr.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"]); hr = fast(P.reshape(-1, 3), F2, "hair", hair)
    for q in (hd, fr, hr): q.parent = G
    G.rotation_mode = "XYZ"; G.rotation_euler = (math.radians(-90), 0, math.radians(38)); G.location = (9.6, -9.6, .62)
    f = obj("floor", box(500, 500, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = -1.07; f.is_shadow_catcher = True
    area((-22, 16, 26), (0, 0, 0), 16, 9800, (1, .97, .93)); area((22, 8, 14), (0, 0, 0), 14, 2600, (.93, .97, 1)); area((-4, -30, 26), (0, 0, 0), 20, 3600, (1, .98, .96)); S["cam"] = Cam(26)
def frame(t): S["cam"].at((3.2, -26.6, 47.), (.6, 2.5, 0), 28.5, focus=(0, -1.5, 0), fstop=4.5, upv=(.10, 1, 0))
