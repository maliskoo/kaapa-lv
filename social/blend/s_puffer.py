"""Still: a down jacket cut through: shell, down, lining, the stitched line; one down cluster and one feather beside it. Unit: centimetres. x right, y up, z towards the camera side of the jacket."""
from kit import *
import numpy as np
from s_velcro import tubes
DUR = 1; SPP = 110; SIZE = (1080, 1350); S = {}; PT = 5.6; CUT = 3.2; rng = np.random.default_rng(8)
def field(seed, fx, fy, k=5):
    r = np.random.default_rng(seed); W = [(fx * 1.9 ** (i / 2) * r.uniform(.7, 1.3), fy * 1.9 ** (i / 2) * r.uniform(-1.2, 1.2), r.uniform(0, 6.28), 1 / (1 + i * .45)) for i in range(k * 2)]; n = math.sqrt(sum(w[3] ** 2 for w in W) / 2); return lambda x, y: sum(a * np.sin(p * x + q * y + c) for p, q, c, a in W) / n
big, cr1, cr2, sm = field(1, .35, .30), field(2, 1.5, .25), field(3, 3.3, .5), field(4, 5.5, 1.6)
def prof(y, front):
    s = np.abs(np.sin(np.pi * y / PT)); return .07 + 2.55 * s ** .60 if front else -.07 - 1.25 * s ** .66
def surf(x, y, front):
    s = np.abs(np.sin(np.pi * y / PT)); row = np.floor(y / PT); z = prof(y, front); e = np.exp(-s * 2.1) * np.minimum(1, s * 7); c = cr1(x + row * 7.3, y * .4) ; k = -np.abs(c) ** .7 * .55 + .22 * np.abs(cr2(x + row * 3.1, y * .5)) ** .8
    return z + (1 if front else -.6) * (e * k * .95 + (.13 * big(x, y + row * 9) - .05 * np.abs(cr1(x * .8 + row * 5, y * 1.5)) + .012 * sm(x, y)) * np.minimum(1, s * 1.6))
def shell(front, m, x1, wob=.0):
    nx, ny = 640, 800; x = np.linspace(-17, x1, nx); y = np.linspace(-13.9, 13.9, ny); X, Y = np.meshgrid(x, y); Z = surf(X, Y, front); X = X + wob * np.clip((X - x1 + 1.5) / 1.5, 0, 1) * (.10 * np.sin(Y * 3.1) + .07 * np.sin(Y * 7.7 + 1)); o = fast(np.stack([X, Y, Z], -1).reshape(-1, 3), lattice(ny, nx, False), "shell", m); md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = .045; md.offset = 1 if front else -1; return o
def tuft(c, n, L, spread=(1, 1, 1), curl=.5):
    d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); d *= np.array(spread); l = L * rng.uniform(.55, 1.1, n)[:, None]; b = rng.normal(size=(n, 3)) * curl; t = np.linspace(0, 1, 9)[None, :, None]; w = rng.normal(size=(n, 3)) * curl * .35; return np.asarray(c)[None, None] + (d * l)[:, None] * t + (b * l)[:, None] * t ** 2 * .55 + (w * l)[:, None] * np.sin(t * 7.) * .5
def scene():
    world("studio", .60, rot=2.0, tint=(1., .99, .98)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    ny = mat("nylon", "#e5341f", .27, 0, Coat_Weight=.35, Coat_Roughness=.18, Sheen_Weight=.2); n, l, b = nodes(ny); c = N(n, "TexCoord"); sp = N(n, "SeparateXYZ"); l.new(c.outputs["Object"], sp.inputs[0]); a_ = None      # fine ripstop squares pressed into the cloth
    def line(i): q = N(n, "Math"); q.operation = "PINGPONG"; q.inputs[1].default_value = .14; l.new(sp.outputs[i], q.inputs[0]); r_ = N(n, "MapRange"); r_.inputs[1].default_value = 0; r_.inputs[2].default_value = .022; r_.inputs[3].default_value = 1; r_.inputs[4].default_value = 0; l.new(q.outputs[0], r_.inputs[0]); return r_.outputs[0]
    mx = N(n, "Math"); mx.operation = "MAXIMUM"; l.new(line(0), mx.inputs[0]); l.new(line(1), mx.inputs[1]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .22; B.inputs["Distance"].default_value = .02; l.new(mx.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    lin = mat("lining", "#23304f", .42, 0, Sheen_Weight=.4); dn = mat("down", (.93, .92, .90), .8, 0, Sheen_Weight=.6, Subsurface_Weight=.0); core = mat("core", (.86, .85, .83), .95, 0, Sheen_Weight=.8); th = mat("thread", "#b3200f", .6); quill = mat("quill", (.86, .80, .70), .4); barb = mat("barb", (.90, .88, .84), .7, 0, Sheen_Weight=.5)
    shell(True, ny, CUT, 1.); shell(False, lin, CUT + .35, 1.)
    # stitches along the lines where both cloths meet
    for r in range(-2, 3):
        y = r * PT
        for i in range(62): x = -16.6 + i * .32; tube([(x, y, .10), (x + .05, y, .155), (x + .19, y, .155), (x + .24, y, .10)], .034, "st", m=th, res=3)
    # filling: many clusters of fine threads just behind the cut, a soft white body further in
    F = []
    for r in range(-3, 3):
        yc = (r + .5) * PT
        for _ in range(120):
            y = yc + rng.uniform(-.44, .44) * PT; zf, zb = float(prof(np.array(y), True)), float(prof(np.array(y), False)); z = rng.uniform(zb * .80, zf * .84); L = min(1.0, .35 + .28 * (zf - zb)); F.append(tuft((CUT + rng.uniform(-1.3, .10), y, z), 80, L * rng.uniform(.75, 1.05), (1., 1, 1), .75))
        yy = np.linspace(yc - PT * .47, yc + PT * .47, 60); xx = np.linspace(CUT - 5, CUT - .55, 6); zf = prof(yy, True) * .90; zb = prof(yy, False) * .90; a = np.concatenate([np.stack([yy, zf], 1), np.stack([yy, zb], 1)[::-1]]); V = [[(x, p[0], p[1]) for p in a] for x in xx] + [[(CUT - .5, yc + (p[0] - yc) * .02, p[1] * .02) for p in a]]; fast(np.array(V), lattice(7, 120)[:, ::-1], "core", core)
    P = np.concatenate(F); k = P.shape[0]; tubes(P, np.linspace(.0135, .0045, 9)[None] * np.ones((k, 1)), "fill", dn, 4)
    # one down cluster and one feather beside the jacket
    c = np.array(S.setdefault("cl", (6.3, -3.6, 3.4))); P = tuft(c, 420, 1.55, (1, 1, 1), .55); tubes(P, np.linspace(.015, .0045, 9)[None] * np.ones((420, 1)), "clus", dn, 5)
    Q = []                                   # its finest side hairs
    for j in range(0, 420):
        for s in range(3, 9): p = P[j, s]; d = rng.normal(size=(3, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); t = np.linspace(0, 1, 5)[None, :, None]; Q.append(p[None, None] + d[:, None] * t * .17 + rng.normal(size=(3, 1, 3)) * .05 * t ** 2)
    Q = np.concatenate(Q); tubes(Q, np.full(Q.shape[:2], .0035), "hair", dn, 3)
    s = np.linspace(0, 1, 60); R = np.stack([5.1 + 3.0 * s, -8.9 + 2.0 * s + .75 * np.sin(s * 2.2), 3.3 + 1.1 * np.sin(s * 3.0)], 1); tube(R.tolist(), .055, "quill", m=quill, res=5, taper=(1.15 - s * .95).tolist()); Bq = []; T = np.gradient(R, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    for i in np.linspace(9, 58.5, 190):
        j = int(i); u = i / 59; p = R[j] + (R[min(59, j + 1)] - R[j]) * (i - j); side = np.cross(T[j], (.15, -.35, 1.)); side /= np.linalg.norm(side); ln = 1.05 * math.sin(math.pi * min(1, (u - .10) / .94) ** .62) ** .8 + .06; soft_ = max(0, .42 - u) / .3
        for sg in (-1, 1):
            t = np.linspace(0, 1, 9)[:, None]; d = side * sg + T[j] * .75; q = p + d * ln * t + np.array([0, 0, 1.]) * (-.28 * ln * t ** 2) + T[j] * .25 * ln * t ** 2 + rng.normal(size=3) * soft_ * .55 * t ** 2 + rng.normal(size=3) * .015 * t; Bq.append(q[None])
    Bq = np.concatenate(Bq); tubes(Bq, np.linspace(.019, .008, 9)[None] * np.ones((len(Bq), 1)), "barbs", barb, 5)
    f = obj("wall", box(300, 300, .1), mat("wall", (.8, .8, .8), .9)); f.location.z = -2.9; f.is_shadow_catcher = True
    area((-24, 22, 24), (-3, 0, 0), 9, 9000, (1, .97, .94)); area((26, 6, 22), (3, -2, 0), 16, 4200, (.93, .97, 1)); L = area((10, -26, 14), (0, 0, 0), 14, 1500, (1, .95, .95)); L.data.use_shadow = False; S["cam"] = Cam(22)
def frame(t): S["cam"].at((26, -3.0, 52), (.6, -1.4, .6), 24., focus=(CUT, 0, 1.6), fstop=2.2)
def marks(): return where([(-6, PT * .5, 2.6), (CUT, PT * .5, 1.0), (CUT + .3, -PT * .5, -1.2), (-3, 0, .1), S["cl"], (6.6, -7.6, 4.2)])
