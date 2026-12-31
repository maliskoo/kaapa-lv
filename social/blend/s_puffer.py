"""Still: a down jacket cut through: shell, down, lining, the stitched line; one down cluster and one feather beside it. Unit: centimetres. x right, y up, z towards the camera side of the jacket."""
from kit import *
import numpy as np
from s_velcro import tubes
SITE = 'SITE' in __import__('os').environ   # for the website: the jacket alone, filling the picture
DUR = 1; SPP = 72; SIZE = (1080, 1350); S = {}; PT = 5.6; CUT = 3.2; rng = np.random.default_rng(8)
def field(seed, fx, fy, k=5):
    r = np.random.default_rng(seed); W = [(fx * 1.9 ** (i / 2) * r.uniform(.7, 1.3), fy * 1.9 ** (i / 2) * r.uniform(-1.2, 1.2), r.uniform(0, 6.28), 1 / (1 + i * .45)) for i in range(k * 2)]; n = math.sqrt(sum(w[3] ** 2 for w in W) / 2); return lambda x, y: sum(a * np.sin(p * x + q * y + c) for p, q, c, a in W) / n
big, cr1, cr2, sm, cr3 = field(1, .35, .30), field(2, 1.25, .012, 4), field(3, 2.8, .05, 3), field(4, 5.5, 1.6), field(6, .55, .12, 3)
def prof(y, front):
    s = np.abs(np.sin(np.pi * y / PT)); return .07 + 2.55 * s ** .60 if front else -.07 - 1.25 * s ** .66
def surf(x, y, front):
    s = np.abs(np.sin(np.pi * y / PT)); row = np.floor(y / PT) * 2 + (np.sin(2 * np.pi * y / PT) > 0); z = prof(y, front); e = np.exp(-(s * 2.0) ** 1.6) * np.minimum(1, s * 7) * np.clip((1 - s) * 3.5, 0, 1); c = cr1(x + row * 7.3, y * .3) ; k = .50 - np.sqrt(c * c + .012) * .66 + .10 * cr2(x + row * 3.1, y * .4)
    d = 1 if front else -.6; q = z + (1 if front else -.6) * (e * k * 1.05 + (.24 * big(x + np.floor(y / PT) * 3, y) + .05 * cr3(x + np.floor(y / PT) * 5, y)) * np.minimum(1, s * 1.5)); return np.maximum(q, .06) if front else np.minimum(q, -.06)
def shell(front, m, x1, wob=.0):
    nx, ny = 900, 900; x = np.linspace(-17, x1, nx); y = np.linspace(-PT, 16.7, ny); X, Y = np.meshgrid(x, y); Z = surf(X, Y, front); X = X + wob * np.clip((X - x1 + 1.5) / 1.5, 0, 1) * (.05 * np.sin(Y * 2.1) + .025 * np.sin(Y * 5.7 + 1)); o = fast(np.stack([X, Y, Z], -1).reshape(-1, 3), lattice(ny, nx, False), "shell", m); md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = .045; md.offset = 1 if front else -1; return o
def tuft(c, n, L, curl=.42, k=10):
    """soft threads that wander outwards from a point"""
    d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); st = (L * rng.uniform(.5, 1.05, n) / (k - 1))[:, None]; P = np.zeros((n, k, 3)); P[:, 0] = c; b = rng.normal(size=(n, 3)) * .28
    for i in range(1, k): d = d + b * .5 + rng.normal(size=(n, 3)) * curl * .55; d /= np.linalg.norm(d, axis=1, keepdims=True); P[:, i] = P[:, i - 1] + d * st
    return P
def scene():
    world("studio", .60, rot=2.0, tint=(1., .99, .98)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    ny = mat("nylon", "#e8361f", .50, 0, Coat_Weight=0., Sheen_Weight=.35, Sheen_Roughness=.4, Specular_IOR_Level=.42); n, l, b = nodes(ny); c = N(n, "TexCoord"); sp = N(n, "SeparateXYZ"); l.new(c.outputs["Object"], sp.inputs[0]); a_ = None      # fine ripstop squares pressed into the cloth
    def line(i): q = N(n, "Math"); q.operation = "PINGPONG"; q.inputs[1].default_value = .085; l.new(sp.outputs[i], q.inputs[0]); r_ = N(n, "MapRange"); r_.inputs[1].default_value = 0; r_.inputs[2].default_value = .014; r_.inputs[3].default_value = 1; r_.inputs[4].default_value = 0; l.new(q.outputs[0], r_.inputs[0]); return r_.outputs[0]
    mx = N(n, "Math"); mx.operation = "MAXIMUM"; l.new(line(0), mx.inputs[0]); l.new(line(1), mx.inputs[1]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .12; B.inputs["Distance"].default_value = .02; l.new(mx.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    lin = mat("lining", "#23304f", .42, 0, Sheen_Weight=.4); dn = mat("down", (.93, .92, .90), .8, 0, Sheen_Weight=.6, Subsurface_Weight=.0); core = mat("core", (.86, .85, .83), .95, 0, Sheen_Weight=.8); th = mat("thread", "#b3200f", .6); quill = mat("quill", (.86, .80, .70), .4); barb = mat("barb", (.90, .88, .84), .7, 0, Sheen_Weight=.5)
    shell(True, ny, CUT, 1.); shell(False, lin, CUT + .35, 1.)
    # stitches along the lines where both cloths meet
    for r in range(-1, 4):
        y = r * PT + (.06 if r < 0 else 0)
        for i in range(62): x = -16.6 + i * .32; tube([(x, y, .10), (x + .05, y, .155), (x + .19, y, .155), (x + .24, y, .10)], .034, "st", m=th, res=3)
    # filling: many clusters of fine threads just behind the cut, a soft white body further in
    F = []
    for r in range(-1, 3):
        yc = (r + .5) * PT
        for _ in range(190):
            y = yc + rng.uniform(-.44, .44) * PT; zf, zb = float(prof(np.array(y), True)), float(prof(np.array(y), False)); z = rng.uniform(zb * .74, zf * .78); L = min(1.15, .35 + .30 * (zf - zb)); F.append(tuft((CUT + rng.uniform(-1.9, .02), y, z), 130, L * rng.uniform(.75, 1.05)))
        yy = np.linspace(yc - PT * .40, yc + PT * .40, 60); xx = np.linspace(CUT - 6, CUT - 1.7, 6); zf = prof(yy, True) * .62; zb = prof(yy, False) * .62; a = np.concatenate([np.stack([yy, zf], 1), np.stack([yy, zb], 1)[::-1]]); V = [[(x, p[0], p[1]) for p in a] for x in xx] + [[(CUT - 1.65, yc + (p[0] - yc) * .02, p[1] * .02) for p in a]]; fast(np.array(V), lattice(7, 120)[:, ::-1], "core", core)
    P = np.concatenate(F); k = P.shape[0]; zf, zb = surf(P[..., 0], P[..., 1], True) - .20, surf(P[..., 0], P[..., 1], False) + .16; g = np.clip((P[..., 0] - CUT) / .5, 0, 1); P[..., 2] = np.clip(P[..., 2], np.minimum(zb, 0) - .15 * g, np.maximum(zf, 0) + .2 * g); tubes(P, np.linspace(.0075, .0035, P.shape[1])[None] * np.ones((k, 1)), "fill", dn, 3)
    S.setdefault("cl", (5.6, -7.6, 1.5))
    if not SITE:
        # one down cluster and one feather beside the jacket
        c = np.array(S.setdefault("cl", (5.6, -7.6, 1.5))); P = np.concatenate([tuft(c + rng.normal(size=3) * .10, 40, 1.75, .40, 14) for _ in range(60)]); tubes(P, np.linspace(.0062, .0026, 14)[None] * np.ones((len(P), 1)), "clus", dn, 5)
        s = np.linspace(0, 1, 60); R = np.stack([-2.4 + 3.6 * s, -8.9 + 1.0 * s + .75 * np.sin(s * 2.2), 1.6 + 1.1 * np.sin(s * 3.0)], 1); tube(R.tolist(), .055, "quill", m=quill, res=5, taper=(1.15 - s * .95).tolist()); Bq = []; T = np.gradient(R, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
        for i in np.linspace(9, 58.5, 190):
            j = int(i); u = i / 59; p = R[j] + (R[min(59, j + 1)] - R[j]) * (i - j); side = np.cross(T[j], (.15, -.35, 1.)); side /= np.linalg.norm(side); ln = 1.05 * math.sin(math.pi * min(1, (u - .10) / .94) ** .62) ** .8 + .06; soft_ = max(0, .42 - u) / .3
            for sg in (-1, 1):
                t = np.linspace(0, 1, 9)[:, None]; d = side * sg + T[j] * .75; q = p + d * ln * t + np.array([0, 0, 1.]) * (-.28 * ln * t ** 2) + T[j] * .25 * ln * t ** 2 + rng.normal(size=3) * soft_ * .55 * t ** 2 + rng.normal(size=3) * .015 * t; Bq.append(q[None])
        Bq = np.concatenate(Bq); tubes(Bq, np.linspace(.019, .008, 9)[None] * np.ones((len(Bq), 1)), "barbs", barb, 5)
    f = obj("wall", box(300, 300, .1), mat("wall", (.8, .8, .8), .9)); f.location.z = -2.9; f.is_shadow_catcher = True
    area((-24, 22, 24), (-3, 0, 0), 9, 9000, (1, .97, .94)); area((34, 10, 10), (3, -2, 0), 16, 6200, (.93, .97, 1)); L = area((10, -26, 14), (0, 0, 0), 14, 1500, (1, .95, .95)); L.data.use_shadow = False; S["cam"] = Cam(22)
def frame(t):
    if SITE: return S["cam"].at((37, 1.6, 41), (2.0, 3.6, .8), 17.0, focus=(CUT, 3, 1.6), fstop=2.2, upv=(-.30, 1, 0))
    S["cam"].at((37, -3.3, 41), (.9, -2.7, .6), 24., focus=(CUT, 0, 1.6), fstop=2.2, upv=(0, 1, 0))
def marks(): return where([(-2, PT * 1.5, 2.6), (CUT + .3, PT * 1.5, 1.0), (CUT + .35, PT * .5, -1.2), (1.5, 0, .1), S["cl"], (1.6, -7.6, 4.)])
