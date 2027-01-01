"""The view for s_focus: a yellow mug and two mandarins on a table, a small spruce with lights behind them. Unit: metres. python3 run.py focuspic still X 640 960 220 with X = 0 (spruce sharp) .. 1 (mug sharp) .. 1.3 (too near)"""
from kit import *
import numpy as np
DUR = 2; SPP = 220; SIZE = (640, 960); S = {}; NEAR, FAR = .475, 1.75; TAU = 2 * math.pi
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .42, rot=1.2, tint=(1., .97, .93)); rng = np.random.default_rng(4)
    wall = obj("wall", box(8, .05, 5), mat("wall", "#4f7f8c", .85)); wall.location = (0, 2.35, 1.2)
    wd = mat("oak", (.46, .27, .135), .42, 0, Coat_Weight=.25, Coat_Roughness=.25); n, l, b = nodes(wd); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (2.2, 46, 46); l.new(c.outputs["Object"], mp.inputs[0]); x = N(n, "TexNoise"); x.inputs["Scale"].default_value = 1.6; x.inputs["Detail"].default_value = 9; x.inputs["Distortion"].default_value = .5; l.new(mp.outputs[0], x.inputs[0]); r = N(n, "ValToRGB"); e = r.color_ramp.elements; e[0].position = .32; e[0].color = (.25, .125, .055, 1); e[1].position = .68; e[1].color = (.56, .35, .18, 1); l.new(x.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs["Base Color"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .15; B.inputs["Distance"].default_value = .0006; l.new(x.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    t = obj("table", box(2.4, 1.15, .03, .004, 3), wd, 40); t.location = (0, .30, -.015); t2 = obj("low", box(3.2, .6, .03, .004, 3), mat("low", (.78, .76, .72), .5), 40); t2.location = (0, 1.75, -.20)
    cr = mat("glaze", "#ffb400", .16, 0, Coat_Weight=1., Coat_Roughness=.05); R, H = .041, .094; pr = [(0, .002), (.030, .002), (.033, 0), (.0365, .0015), (.0395, .006), (R, .014), (R, H - .002), (R - .0012, H), (R - .003, H - .0012), (R - .0036, H - .004), (R - .0038, .016), (R - .008, .008), (0, .0072)]; mug = obj("mug", lathe(pr, 160), cr, 50); cx, cy = -.012, 0.; mug.location = (cx, cy, 0)
    hd = tube([(R - .002 + .034 * math.sin(q), 0, .048 - .029 * math.cos(q)) for q in np.linspace(.0, math.pi, 30)], .0052, "ear", False, 16, cr); hd.location = (cx, cy, 0); hd.rotation_euler = (0, 0, -.30)
    co = obj("cocoa", lathe([(0, .084), (R - .0037, .084), (R - .0037, .080), (0, .080)], 120), mat("cocoa", (.12, .05, .024), .22)); co.location = (cx, cy, 0)
    w_ = .064; h_ = w_ / 3.94; decal("logo", lambda u, v: (cx + (R + .00018) * np.sin((u - .5) * w_ / R), cy - (R + .00018) * np.cos((u - .5) * w_ / R), .049 + (v - .5) * h_), hexc("#1c2f52"), .25, 0, 160, 40)
    # mandarins: dimpled skin, a green star on top
    pe = mat("peel", (.93, .26, .02), .36, 0, Coat_Weight=.35, Coat_Roughness=.2, Subsurface_Weight=.12, Subsurface_Scale=.004); n, l, b = nodes(pe); c = N(n, "TexCoord"); v = N(n, "TexVoronoi"); v.inputs["Scale"].default_value = 620.; l.new(c.outputs["Object"], v.inputs[0]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .32; B.inputs["Distance"].default_value = .0006; l.new(v.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); gr = mat("leaf", (.05, .16, .03), .4, 0, Coat_Weight=.3)
    for (x, y, s, rx, ry) in ((.061, -.032, .027, .30, .22), (-.072, -.022, .0245, .25, -.30)):
        o = obj("mandarin", lathe([(0, -.80 * s)] + [(s * math.sin(q) * (1 + .02 * math.cos(3 * q)), -s * .82 * math.cos(q) + s * .03 * (math.sin(q) ** 8)) for q in np.linspace(.12, math.pi - .16, 40)] + [(0, .775 * s)], 90), pe); E = link(D.objects.new("e", None)); E.location = (x, y, .82 * s); E.rotation_euler = (rx, ry, x * 30); o.parent = E
        for i in range(5): a = TAU * i / 5; q = obj("star", prism([(.0005, -.0010), (.0042, -.0004), (.0050, 0), (.0042, .0004), (.0005, .0010)], 0, .0006, "star", .0002, 2), gr); q.parent = E; q.location = (0, 0, .79 * s); q.rotation_euler = (0, .15, a)
        q = tube([(0, 0, .78 * s), (.0006, 0, .78 * s + .004)], .0011, "stalk", False, 8, gr); q.parent = E
    # spruce: needles on drooping twigs, warm lights
    tx, ty, tz = .07, 1.72, -.185; V, F = [], []; tips = []
    for i in range(250):
        z = .10 + .47 * (i / 250) ** 1.0; rr = .215 * (1 - (z - .10) / .50) ** .9 + .010; a = i * 2.39996 + rng.normal(0, .15); m_ = max(3, int(rr * 46))
        d = np.array((math.cos(a), math.sin(a), 0)); s_ = np.array((-d[1], d[0], 0))
        for j in range(m_):
            q = (j + 1) / m_; p = np.array((tx, ty, tz + z)) + d * rr * q + np.array((0, 0, -.05 * q * q * rr / .2 + .02 * q))
            for e_ in range(20): u = d * rng.uniform(.2, 1.) + s_ * rng.normal(0, .9) + np.array((0, 0, rng.normal(.1, .6))); u /= np.linalg.norm(u); L = rng.uniform(.018, .030); w = np.cross(u, rng.normal(0, 1, 3)); w = w / np.linalg.norm(w) * .0012; k = len(V); V += [p - w, p + w, p + u * L + w * .3, p + u * L - w * .3]; F.append((k, k + 1, k + 2, k + 3))
        if rng.random() < .34: tips.append(np.array((tx, ty, tz + z)) + d * rr * 1.02 + np.array((0, 0, -.045 * rr / .2 + .02)))
    nd = fast(np.array(V), np.array(F), "needles", mat("needle", (.035, .115, .045), .5)); st = obj("stem", lathe([(0, 0), (.012, 0), (.003, .56), (0, .56)], 20), mat("bark", (.10, .055, .03), .8)); st.location = (tx, ty, tz); po = obj("pot", lathe([(0, 0), (.065, 0), (.082, .09), (.078, .09), (.07, .08), (0, .08)], 80), mat("pot", "#e9e2d6", .5), 40); po.location = (tx, ty, tz)
    lm = mat("bulb", (1, .7, .35), .3, 0, Emission_Color=(1., .62, .25), Emission_Strength=15.); bl = lathe([(0, -.006)] + [(.0052 * math.sin(q), -.0055 * math.cos(q)) for q in np.linspace(.3, 2.8, 10)] + [(0, .0055)], 14)
    bl.materials.append(lm)
    for p in tips: o = obj("bulb", bl, None, 50); o.location = tuple(p + np.array((0, -.006, 0)))
    area((-.55, -.35, .75), (0, 0, .05), .45, 9., (1, .97, .92)); area((.7, -.5, .35), (0, 0, .05), .4, 2.6, (.86, .93, 1)); area((-.5, 1.1, 1.1), (tx, ty, .1), .5, 9., (1, .95, .88)); S["cam"] = Cam(30)
def frame(t): d = 1 / lerp(1 / FAR, 1 / NEAR, t); S["cam"].at((0, -.50, .172), (0, 0, .070), 32, focus=(0, 0, 0), fstop=1.25); S["cam"].c.dof.focus_distance = d
