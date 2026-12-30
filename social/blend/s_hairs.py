"""Still: the rubber hairs of a brand-new tyre, close to the tread. Same tyre as s_tyre. Unit: centimetres, axle = y, the top of the tyre at angle 90."""
from kit import *
import s_tyre as Y
from s_tyre import pt, yof, AL, Pq
import numpy as np
DUR = 1; SPP = 120; SIZE = (1080, 1350); S = {}; TOP = Y.RAD + 31.1 + 1.28
def tread(T, A):
    """the tread of s_tyre with softer edges: this close every sharp step of the grid would show"""
    y = np.interp(A, AL, Pq[:, 0]); u = np.radians(T) * 31.; h = np.full_like(T, 1.28); ay = np.abs(y); sd = np.sign(y); st = lambda x, w: (lambda q: q * q * (3 - 2 * q))(np.clip(x / w + .5, 0, 1)); gr = np.zeros_like(T)
    for c, w in ((2.55, .52), (-2.55, .52), (5.75, .46), (-5.75, .46)): gr = np.maximum(gr, st(w - np.abs(y - c), .14))
    p = 3.1; s1 = (u + ay * .55 + (sd > 0) * p / 2) % p; lat = st(.24 - np.abs(s1 - p / 2), .12) * (ay > 2.4); s2 = (u + y * .8) % p; lat2 = st(.13 - np.abs(s2 - p / 2), .10) * (ay <= 2.4)
    z = u + ay * .55 + .15 * np.sin(y * 2 * np.pi / .62) * (1 - .12 * np.cos(y * 4 * np.pi / .62)); ed = lambda a, b: st(ay - a, .10) * st(b - ay, .10); sp = st(.030 - np.abs((z % .52) - .26), .055) * np.maximum.reduce([st(1.92 - ay, .10), ed(3.2, 5.15), ed(6.35, 8.6)])
    d = np.maximum.reduce([gr, lat * .92, lat2 * .8, sp * .60]); edge = np.clip((np.minimum(A - Y.S["ta"], Y.S["tb"] - A)) / 1.4, 0, 1); return .42 + (h - .42) * (1 - d * .86) * (.35 + .65 * edge ** .7)
def scene():
    world("studio", .55, rot=2.6, tint=(1., .98, .94)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    rub = mat("rubber", (.015, .015, .016), .62, 0, Specular_IOR_Level=.42); n, l, b = nodes(rub); c = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 1.3; a.inputs["Detail"].default_value = 7; l.new(c.outputs["Object"], a.inputs["Vector"]); mr = N(n, "MapRange"); mr.inputs[1].default_value = .32; mr.inputs[2].default_value = .68; mr.inputs[3].default_value = .52; mr.inputs[4].default_value = .74; l.new(a.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"])
    g = N(n, "TexNoise"); g.inputs["Scale"].default_value = 34; g.inputs["Detail"].default_value = 6; g.inputs["Roughness"].default_value = .7; l.new(c.outputs["Object"], g.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .16; B.inputs["Distance"].default_value = .008; l.new(g.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    a0, a1 = yof(-8.9), yof(8.9); Y.S["ta"], Y.S["tb"] = yof(-9.0), yof(9.0); nt, na = 3400, 2100; T, A = np.meshgrid(np.linspace(74, 116, nt), np.linspace(a0, a1, na)); H = tread(T, A); I = np.arange(nt * na).reshape(na, nt); F = np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4); o = fast(pt(T, A, H).reshape(-1, 3), F, "tread", rub); o.data.set_sharp_from_angle(angle=math.radians(38))
    # hairs: one where every air hole of the mould was, in rows along the blocks; none in the grooves
    hr = mat("hair", (.018, .018, .019), .50, 0, Specular_IOR_Level=.45); R = np.random.default_rng(11); k = 0; S["tip"] = None
    for y in (-8.0, -6.95, -4.7, -3.55, -1.5, 0., 1.5, 3.55, 4.7, 6.95, 8.0):
        for th in np.arange(75, 115, 1.15) + R.uniform(0, 1.1):
            yy, tt = y + R.uniform(-.12, .12), th + R.uniform(-.22, .22); aa = float(yof(yy)); h = float(tread(np.array([[tt]]), np.array([[aa]]))[0, 0])
            near = [float(tread(np.array([[tt + d]]), np.array([[aa + e]]))[0, 0]) for d, e in ((.25, 0), (-.25, 0), (0, .12), (0, -.12))]
            if h < 1.2 or min(near) < 1.0 or R.random() < .12: continue
            L = R.uniform(.55, 1.05) if R.random() > .15 else R.uniform(.2, .4); an = R.uniform(0, 2 * math.pi); be = R.uniform(.05, .55) * L; cu = R.uniform(-.25, .25) * L; P = []
            for q in np.linspace(0, 1, 11): x = be * q ** 2.1; z_ = L * (q - .16 * q ** 3 * (be / L)); u, w = math.cos(an) * x - math.sin(an) * cu * math.sin(q * 3) * q, math.sin(an) * x + math.cos(an) * cu * math.sin(q * 3) * q; P.append(tuple(pt(tt + math.degrees(u / 32.4), aa + w, h - .02 + z_).ravel()))
            tube(P, R.uniform(.040, .052), "hair", m=hr, res=5, taper=[1.7, 1.15, 1, .98, .96, .95, .94, .93, .92, .90, .72]); k += 1
    print("hairs", k)
    area((-2, 38, TOP + 17), (0, 0, TOP), 8, 30000, (1, .95, .87)); area((40, -4, TOP + 34), (0, 0, TOP), 9, 14000, (1, .98, .94)); area((10, -40, TOP + 10), (0, 0, TOP), 14, 9000, (.90, .95, 1)); area((-34, -10, TOP + 30), (0, 0, TOP), 16, 6000, (1, 1, 1)); S["cam"] = Cam(30)
def frame(t): S["cam"].at((-19., -8.2, TOP + 7.2), (0, .4, TOP + .75), 24, focus=(-3.2, -1.2, TOP + .3), fstop=.55, roll=math.radians(-3))
def marks(): return where([(0, 0, TOP + .5)])
