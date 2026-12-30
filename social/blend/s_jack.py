"""Still: the three black rings on a headphone plug and the four metal parts between them. Unit: millimetres, plug along +y, tip at y = 0 pointing up in the picture."""
from kit import *
import numpy as np
DUR = 1; SPP = 110; SIZE = (1080, 1350); S = {}; BG = "#ffb52e"
INS = [(4.05, 4.65), (6.55, 7.15), (9.05, 9.65)]                # black insulating rings, from the tip
def turned(prof, m, name, a=50, bev=0.):
    o = obj(name, lathe(prof, 160, name), m, a); o.rotation_euler = (-math.pi / 2, 0, 0)       # z of the profile becomes -y of the scene
    if bev: mods(o, ("BEVEL", {"width": bev, "segments": 3, "limit_method": "ANGLE", "angle_limit": .5}))
    return o
def scene():
    world("studio", .80, rot=1.9, tint=(1., .98, .95)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    gold = grime(mat("gold", (.95, .66, .27), .17, 1.), 3., .07); n, l, b = nodes(gold); c = N(n, "TexCoord"); w = N(n, "TexWave", bands_direction="Z"); w.inputs["Scale"].default_value = 11; w.inputs["Distortion"].default_value = .4; l.new(c.outputs["Object"], w.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .05; B.inputs["Distance"].default_value = .02; l.new(w.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])      # marks of the lathe
    blk = mat("ins", "#0c0d10", .34, 0, Specular_IOR_Level=.5); rub = mat("rubber", "#16181d", .55, 0, Specular_IOR_Level=.45); n, l, b = nodes(rub); c = N(n, "TexCoord"); q = N(n, "TexNoise"); q.inputs["Scale"].default_value = 26; q.inputs["Detail"].default_value = 4; l.new(c.outputs["Object"], q.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .10; B.inputs["Distance"].default_value = .03; l.new(q.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    R = 1.75; T = [(.0, .0), (.22, .02), (.46, .12), (.66, .30), (1.30, 1.12), (1.50, 1.42), (1.62, 1.72), (1.64, 1.96), (1.58, 2.20), (1.30, 2.62), (1.17, 2.92), (1.15, 3.14), (1.22, 3.34), (1.66, 3.80), (1.73, 3.90), (R, 4.02), (R, INS[0][0]), (.0, INS[0][0])]
    turned([(r, -z) for r, z in T], gold, "tip", 38, .03)
    for i, (a, b_) in enumerate(INS): turned([(0, -a), (R - .035, -a), (R - .035, -b_), (0, -b_)], blk, "ins", 40, .02)
    ends = [(INS[0][1], INS[1][0]), (INS[1][1], INS[2][0]), (INS[2][1], 14.2)]
    for a, b_ in ends: turned([(0, -a), (R - .02, -a), (R, -a - .03), (R, -b_ + .03), (R - .02, -b_), (0, -b_)], gold, "ring", 40, .0)
    turned([(0, -14.0), (2.75, -14.0), (2.95, -14.12), (2.95, -14.75), (2.8, -14.9), (0, -14.9)], gold, "flange", 40, .04)
    body = [(0, -14.9), (3.35, -14.9), (3.72, -15.08), (3.86, -15.5), (3.86, -16.6), (3.70, -16.8), (3.70, -17.3), (3.86, -17.5), (3.86, -18.2), (3.70, -18.4), (3.70, -18.9), (3.86, -19.1), (3.86, -19.8), (3.70, -20.0), (3.70, -20.5), (3.86, -20.7), (3.86, -26.5), (3.4, -28.0), (2.2, -28.6), (0, -28.6)]
    turned(body, rub, "body", 42, .10); cb = mat("cable", "#16181d", .5); tube(spline([(0, -28.2, 0), (0, -31, 0), (.4, -36, -.6), (3, -44, -1.8)]), 1.3, "cable", m=cb, res=12)
    f = obj("floor", box(400, 400, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = -3.9; f.is_shadow_catcher = True
    area((-26, 14, 22), (0, -8, 0), 9, 21000, (1, .965, .91)); area((20, -2, 26), (0, -8, 0), 22, 9000, (.86, .93, 1)); area((-6, 30, 12), (0, -4, 0), 10, 5200, (1, 1, 1)); S["cam"] = Cam(85)
def frame(t): S["cam"].at((.35, -8.1, 78), (.35, -7.5, 0), 17.8, focus=(0, -7, 1.6), fstop=3.2, roll=math.radians(-9))
def marks(): return where([(0, -1.9, R_) if False else (0, -1.6, 1.6)] + [(0, -(a + b) / 2, 1.75) for a, b in ((4.65, 6.55), (7.15, 9.05), (9.65, 13.6))] + [(0, -(a + b) / 2, 1.72) for a, b in INS])
