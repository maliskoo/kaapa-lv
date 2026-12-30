"""What clicks in a snap button: closed, sawn open, the ring spring climbs over the stud and falls in under it. Unit: millimetres, z up, cut at y = 0, camera from -y."""
from kit import *
import numpy as np
from s_key import halves
DUR = 12.4; SPP = 36; S = {}; BG = "#f6c7cd"; FAB = "#12694f"; W0, RW = 1.58, .33               # height of the spring in the closed button, thickness of its wire
STUD = [(1.18, 0.), (4.6, 0.), (4.72, .22), (4.35, .42), (2.35, .52), (1.97, .95), (1.95, 1.85), (2.18, 2.45), (2.34, 2.95), (2.18, 3.4), (1.5, 3.66), (.35, 3.70), (.35, 3.40), (1.18, 3.32)]
SK = np.array([(z, r) for r, z in STUD[4:11]])                              # outline of the stud from the flange up to its crown
def ring(L):
    """radius of the spring when the upper half hangs L above closed"""
    zw = W0 + L; z = np.linspace(.52, 3.66, 400); r = np.interp(z, SK[:, 0], SK[:, 1]); d = RW ** 2 - (z - zw) ** 2; k = d > 0; return max(2.27, float((r[k] + np.sqrt(d[k])).max()) if k.any() else 2.27)
def shape(x):
    """the flap: 1 at the button, 0 where it is sewn on"""
    q = np.clip((x + 46) / 36, 0, 1); return q * q * (3 - 2 * q)
def soft(prof, r=.16):
    """the outline with small round corners, so the pressed metal has no knife edges"""
    out = []; n = len(prof)
    for i in range(n):
        a, b, c = (np.array(prof[j % n], float) for j in (i - 1, i, i + 1)); u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); w = math.acos(max(-1, min(1, u @ v / lu / lv))); q = max(r, (math.pi - w < .55) * 9.) if w > .3 else r; q = min(q, lu * .47, lv * .47)
        if b[0] < .01: out.append(tuple(b)); continue
        A, B = b + u / lu * q, b + v / lv * q; k = 6; out += [tuple((1 - t) ** 2 * A + 2 * t * (1 - t) * b + t * t * B) for t in np.linspace(0, 1, k)]
    return out
def closed(prof, m, n=132):
    prof = soft(prof)
    def f(b):
        R = [[b.verts.new((r * math.cos(2 * math.pi * (i + .5) / n), r * math.sin(2 * math.pi * (i + .5) / n), z)) for i in range(n)] for r, z in prof]
        for A, B in zip(R, R[1:] + R[:1]):
            for i in range(n): b.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return obj("v", bm_mesh("v", f), m)
def weave(name, col, light):
    m = mat(name, col, .78, 0, Sheen_Weight=.35, Sheen_Roughness=.4, Specular_IOR_Level=.3); n, l, b = nodes(m); g = N(n, "TexCoord"); wx, wy = N(n, "TexWave", bands_direction="X"), N(n, "TexWave", bands_direction="Y"); h = N(n, "Math", operation="MAXIMUM")
    for w in (wx, wy): w.inputs["Scale"].default_value = .50; w.inputs["Distortion"].default_value = .25; w.inputs["Detail"].default_value = 2; l.new(g.outputs["Object"], w.inputs["Vector"])
    ck = N(n, "TexChecker"); ck.inputs["Scale"].default_value = 1.61; l.new(g.outputs["Object"], ck.inputs["Vector"]); mx = N(n, "Mix"); l.new(ck.outputs[1], mx.inputs[0]); l.new(wx.outputs[1], mx.inputs[2]); l.new(wy.outputs[1], mx.inputs[3]); c = N(n, "Mix"); c.data_type = "RGBA"; c.inputs[6].default_value = (*(v * .55 for v in hexc(col)), 1); c.inputs[7].default_value = (*hexc(light), 1); l.new(mx.outputs[0], c.inputs[0]); l.new(c.outputs[2], b.inputs["Base Color"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .8; B.inputs["Distance"].default_value = .16; l.new(mx.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
def slab(x0, x1, z0, z1, m, y0, y1, hole=1.28, step=.55):
    """cloth between two x and two y with a round hole; returns the object and its resting points"""
    xs = np.unique(np.concatenate([np.arange(x0, x1, step), [x1]])); ys = np.unique(np.concatenate([np.arange(y0, y1, step), [y1]])); bv = .28
    X, Y = np.meshgrid(xs, ys); nx, ny = len(xs), len(ys); R = np.hypot(X, Y); k = np.where(R < hole * 1.9, np.maximum(R, hole) / np.maximum(R, 1e-6), 1.); X2, Y2 = X * k, np.where(np.abs(Y) < 1e-9, Y, Y * k)
    e = np.minimum.reduce([X2 - x0, x1 - X2]); rd = bv * (1 - np.sqrt(np.clip(1 - (1 - np.clip(e / bv, 0, 1)) ** 2, 0, 1))); top = np.stack([X2, Y2, z1 - rd * 1.6], -1).reshape(-1, 3); bot = np.stack([X2, Y2, z0 + rd * 1.6], -1).reshape(-1, 3); I = np.arange(nx * ny).reshape(ny, nx); keep = (R < hole)[:-1, :-1] & (R < hole)[1:, 1:] & (R < hole)[1:, :-1] & (R < hole)[:-1, 1:]; q = np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]], -1)[~keep]; F = [q, q[:, ::-1] + nx * ny]
    E = np.concatenate([q[:, [i, (i + 1) % 4]] for i in range(4)]); key = np.sort(E, 1); _, inv, cnt = np.unique(key[:, 0].astype(np.int64) * nx * ny + key[:, 1], return_inverse=True, return_counts=True); e1 = E[cnt[inv] == 1]; F.append(np.stack([e1[:, 1], e1[:, 0], e1[:, 0] + nx * ny, e1[:, 1] + nx * ny], -1))
    P = np.concatenate([top, bot]); o = fast(P, np.concatenate(F), "cloth", m); o.data.set_sharp_from_angle(angle=math.radians(50)); return o, P
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .55, rot=2.2, tint=(1., .985, .96), bg=hexc(BG))
    steel = grime(mat("steel", (.80, .80, .81), .16, 1.), 1.2, .05); scut = mat("scut", (.60, .62, .67), .48, .55); gold = grime(mat("gold", (.90, .66, .30), .20, 1.), 1.2, .05); gcut = mat("gcut", (.92, .64, .26), .5, .55); wire = mat("wire", "#ff5a36", .28, 0, Coat_Weight=.5); fab = weave("fab", FAB, "#2a9c78"); fab2 = weave("fab2", "#0f5a45", "#1f8265"); yl, yd = mat("ya", "#58c7a2", .8), mat("yb", "#1d7a5d", .8)
    S["low"], S["up"] = [], []                                              # (whole, back half, front half)
    def part(prof, m, cm, grp): o = closed(prof, m); h = halves(o, cm); [shade(q, 38) for q in (o, *h)]; S[grp].append((o, *h)); return o
    part(STUD, gold, gcut, "low"); part([(.001, -2.05), (4.3, -2.05), (4.75, -1.85), (4.75, -1.6), (4.4, -1.38), (1.16, -1.30), (1.12, 2.75), (1.62, 3.12), (1.45, 3.28), (.86, 2.95), (.78, -1.55), (.001, -1.62)], gold, gcut, "low")
    part([(2.66, .80), (4.7, .80), (5.2, 1.08), (5.27, 1.95), (4.95, 2.32), (4.2, 2.45), (3.58, 2.92), (3.34, 4.2), (3.02, 4.74), (1.36, 4.86), (1.36, 4.50), (2.76, 4.36), (2.98, 3.9), (3.14, 2.66), (3.58, 2.16), (4.55, 2.02), (4.86, 1.80), (4.82, 1.32), (4.5, 1.14), (2.66, 1.14)], steel, scut, "up")
    part([(.001, 8.02), (2.7, 7.92), (4.95, 7.46), (6.15, 6.78), (6.36, 6.30), (6.16, 6.10), (5.92, 6.18), (5.84, 6.46), (4.75, 7.10), (2.6, 7.56), (.001, 7.66)], steel, scut, "up"); part([(.76, 6.38), (5.55, 6.34), (5.60, 6.16), (1.26, 6.14), (1.24, 4.42), (1.95, 4.18), (1.82, 4.0), (1.0, 4.12), (.76, 4.4)], steel, scut, "up")
    S["cl"] = []
    for (x0, x1, z0, z1, m, up) in ((-60, 60, -1.25, -.02, fab2, 0), (-60, 11.5, 4.90, 6.10, fab, 1)):
        for y0, y1, wh in ((-60, 60, 0), (0, 60, 1), (-60, 0, 2)): o, P = slab(x0, x1, z0, z1, m, y0, y1, step=.75 if wh == 0 else .55); S["cl"].append((o, P, up, wh))
    # cut ends of the threads, two layers in each cloth
    disc = lathe([(0, -.06), (.27, -.06), (.30, -.03), (.30, .05), (0, .05)], 20); disc.transform(Matrix.Rotation(math.pi / 2, 4, "X")); d1, d2 = disc.copy(), disc.copy(); d1.materials.append(yl); d2.materials.append(yd); S["yarn"] = []; R = random.Random(4)
    for x0, x1, zm, up in ((-44, 44, -.635, 0), (-44, 11.1, 5.50, 1)):
        for row in (-1, 1):
            for x in np.arange(x0 + (.33 if row > 0 else 0), x1, .66):
                if abs(x) < 1.62: continue
                o = link(D.objects.new("y", d1 if row > 0 else d2)); o.scale = (R.uniform(.92, 1.08), 1, R.uniform(.92, 1.05)); S["yarn"].append((o, x, zm + row * .29, up))
    # topstitching along the edge of the flap
    th = mat("thread", "#f3e7d3", .6, 0, Sheen_Weight=.4); S["st"] = []
    for i in range(-14, 15):
        c = D.curves.new("s", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .26; c.bevel_resolution = 4; c.materials.append(th); sp = c.splines.new("POLY"); sp.points.add(8); sp.use_smooth = True
        for k in range(9): q = k / 8; sp.points[k].co = (0, (q - .5) * 2.9, .30 * math.sin(math.pi * q) ** .6 - .16, 1)
        o = link(D.objects.new("s", c)); S["st"].append((o, 9.2, i * 3.5 + 1.75))
    c = D.curves.new("ring", "CURVE"); c.dimensions = "3D"; c.bevel_depth = RW; c.bevel_resolution = 8; c.use_fill_caps = True; c.materials.append(wire); S["ring"] = link(D.objects.new("ring", c))
    for _ in range(2): sp = c.splines.new("POLY"); sp.points.add(40); sp.use_smooth = True
    area((-70, -60, 95), (0, 0, 3), 42, 90000, (1, .96, .9)); area((80, -60, 40), (0, 0, 3), 50, 26000, (.9, .95, 1)); area((0, -110, 14), (0, 0, 3), 40, 17000, (1, .98, .95)); area((10, 90, 80), (0, 0, 4), 50, 60000, (1, .93, .88)); S["cam"] = Cam(30)
def pose(L, op):
    """L: how far the flap's button is lifted; op: distance of the front half (0 = whole)"""
    cut = op > 0; far = op > 95; tl = -max(0., L - 1.) * .0105; S["tilt"] = tl
    for grp, up in (("low", 0), ("up", 1)):
        for o, bk, fr in S[grp]:
            o.hide_render = cut; bk.hide_render = not cut; fr.hide_render = not cut or far
            for q, dy in ((o, 0), (bk, 0), (fr, -op)): q.location = (0, dy, L if up else 0); q.rotation_euler = (0, tl if up else 0, 0)
    for o, P, up, wh in S["cl"]:
        o.hide_render = (wh == 0) == cut or (wh == 2 and far); o.location = (0, -op if wh == 2 else 0, 0)
        if up and not o.hide_render: V = P.copy(); s = shape(P[:, 0]); V[:, 2] += L * s - np.clip(P[:, 0] + 10, 0, None) * tl * 1.; o.data.vertices.foreach_set("co", V.astype("f4").ravel()); o.data.update()
    for o, x, z, up in S["yarn"]: o.hide_render = not cut; o.location = (x, -.005, z + (L * float(shape(x)) - max(0, x + 10) * tl if up else 0))
    for o, x, y in S["st"]: o.hide_render = cut and (y > -1.6 and y < 1.6 or (y < 0 and far)); o.location = (x, y - (op if cut and y < 0 else 0), 6.10 + L * float(shape(x)) - (x + 10) * tl)
    r = ring(L); g = math.radians(8) + (r - 2.27) * .5; m0 = 2.25; S["ring"].hide_render = not cut
    for sp, (a, b) in zip(S["ring"].data.splines, ((0., m0 - g), (m0 + g, math.pi))):
        for k in range(41): q = a + (b - a) * k / 40; sp.points[k].co = (r * math.cos(q), r * math.sin(q) + .004, W0, 1)
    S["ring"].location = (0, 0, L); S["ring"].rotation_euler = (0, tl, 0)
def lift(t):
    """the button's height over time: pressed shut, prised open slowly until it jumps, pressed again, twice quickly, opened"""
    return keys(t, (.2, 15.), (.95, 3.0), (1.12, 0.), (3.35, 0.), (5.05, 1.22), (5.14, 3.4), (5.6, 5.3), (6.0, 5.3), (6.75, 2.45), (7.75, 1.32), (7.83, 0.), (8.55, 0.), (8.72, 1.2), (8.80, 3.6), (8.98, 3.9), (9.16, 1.4), (9.22, 0.), (11.35, 0.), (11.62, 1.2), (11.72, 4.), (12.35, 15.))
def frame(t):
    op = keys(t, (1.45, 0.), (1.5, .01), (2.65, 110.), (9.75, 110.), (9.8, 90.), (10.75, .01), (10.8, 0.)); pose(lift(t), op if op > .005 else 0); c = S["cam"]
    A = ((58., -66., 27.), (.5, 0., 5.5), 30.); B = ((7., -52., 13.), (.2, 0., 3.4), 24.); C = ((-4., -40., 9.), (0., 0., 3.0), 22.); G = lambda i: keys(t, (0., A[i]), (1.3, A[i]), (3.0, B[i]), (4.6, C[i]), (8.0, C[i]), (9.6, B[i]), (11.1, A[i]), (12.4, A[i]))
    c.at(G(0), G(1), G(2), focus=keys(t, (1.3, (0., -4., 7.)), (3., (0., 0., 3.)), (9.6, (0., 0., 3.)), (11.1, (0., -4., 7.))), fstop=1.4)
