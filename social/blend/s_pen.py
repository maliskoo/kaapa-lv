"""What clicks in a ballpoint pen: the button pushes a yellow cam down its slots until it slips off the end and turns; coming back up it lands on a step (tip out) or in a slot (tip in). Then the ball writes. Unit: millimetres, the pen stands on its tip."""
from kit import *
import numpy as np, s_key as K
from s_key import halves
DUR = 13.6; SPP = 36; SHUTTER = .4; S = {}; BG = "#f7785a"; Z0 = 118.; SL = .055; UP = 8.2; NOSE = 6.
C0 = 2.2; SLOTW = 11.6; WALL = 56.
def guide(a):
    """lower edge of the fixed crown at angle a (degrees): a deep slot, a slope up to a step, a slope into the next slot"""
    a = (a + SLOTW) % 90 - SLOTW; return 9. if abs(a) < SLOTW else SL * (a - SLOTW) if a < WALL else SL * (a - WALL) if a < 90 - SLOTW else 9.
def tooth(a): return SL * ((a + 15.) % 45.)
A_ = np.linspace(-10, 10, 21)
def land(c): return min(guide(c + a) - SL * a for a in A_)                 # how high the rib's middle can be at angle c, from below
def push(c): return min(tooth(c + a) - SL * a for a in A_[1:-1])
SLOWP = [(3.95, 5.15, 5.55, 6.35), (6.95, 8.15, 8.55, 9.30)]; FAST = [.42, 1.36, 9.95, 10.42, 10.89]
def cmd(t):
    """how far the finger has the button down: height of the plunger's teeth, 99 = let go"""
    lo = -1.75
    for a, b, c, d in SLOWP:
        if a <= t < d + .1: return keys(t, (a, 7.6), (b, lo)) if t < b else lo if t < c else keys(t, (c, lo), (d + .1, 9.))
    for f in FAST:
        if f <= t < f + .26: return keys(t, (f, 7.6), (f + .10, lo)) if t < f + .14 else keys(t, (f + .14, lo), (f + .26, 9.))
    return 99.
def simulate():
    """the cam follows the spring, the teeth and the crown; nothing is animated by hand"""
    dt = 1 / 400; c, z, out_ = 0., UP, []
    for i in range(int(DUR / dt) + 2):
        t = i * dt; slow = 3.6 < t < 9.6; w, v = (95., 26.) if slow else (900., 420.); P = cmd(t); al = min(P + push(c), land(c), UP); z = al if al < z else min(al, z + v * dt)
        c2 = c + w * dt; a2 = min(P + push(c2), land(c2), UP)
        if a2 >= z - 1e-6 and (P < 90 or z < UP - .5) and z >= min(al, a2) - .10 and not (z > 2.6): c = c2
        elif z > 2.6: c += (round(c / 90) * 90 - c) * min(1, 18 * dt)
        out_.append((c, z, min(P, z - push(c))))
    return np.array(out_)
def state(t): Q = S["sim"]; x = max(0, min(len(Q) - 1.001, t * 400)); i = int(x); return Q[i] + (Q[i + 1] - Q[i]) * (x - i)
def crown(edge, r0, r1, top, m, name, jumps, sm=32):
    """a ring whose lower edge follows edge(angle)"""
    e = .02; a = sorted(set(list(np.linspace(0, 360, 361)[:-1]) + [(j + s) % 360 for j in jumps for s in (-e, e)])); n = len(a); V = []
    for r, z in ((r0, None), (r1, None), (r1, top), (r0, top)): V += [(r * math.cos(math.radians(q)), r * math.sin(math.radians(q)), edge(q) if z is None else z) for q in a]
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) % 4 * n + (i + 1) % n, (k + 1) % 4 * n + i) for k in range(4) for i in range(n)]; me = D.meshes.new(name); me.from_pydata(V, [], F); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); o = obj(name, me, m); bv = o.modifiers.new("b", "BEVEL"); bv.width = .09; bv.segments = 3; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(50); shade(o, sm); return o
def ghost(m, k):
    """partly see-through, keeps its shine"""
    n, l, b = nodes(m); o = [x for x in n if x.type == "OUTPUT_MATERIAL"][0]; t = N(n, "BsdfTransparent"); x = N(n, "MixShader"); fr = N(n, "Fresnel"); fr.inputs[0].default_value = 1.35; mr = N(n, "MapRange"); mr.inputs[3].default_value = k; mr.inputs[4].default_value = 1.; mr.inputs[1].default_value = .02; mr.inputs[2].default_value = .5; l.new(fr.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], x.inputs[0]); l.new(t.outputs[0], x.inputs[1]); l.new(b.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); return m
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .55, rot=2.2, tint=(1., .98, .95), bg=hexc(BG)); S["sim"] = simulate(); rng = np.random.default_rng(3)
    navy = mat("navy", "#16286b", .13, 0, Coat_Weight=.8, Coat_Roughness=.04); ncut = mat("ncut", "#5870c9", .45); steel = grime(mat("steel", (.80, .81, .84), .17, 1.), 1.4, .05); scut = mat("scut", (.86, .87, .90), .38, .9); brass = grime(mat("brass", (.90, .70, .38), .22, 1.), 1.6, .05); bcut = mat("bcut", (.95, .78, .48), .42, .8); yel = mat("yel", "#ffc400", .24, 0, Coat_Weight=.5, Coat_Roughness=.08, Subsurface_Weight=.08, Subsurface_Scale=.4); teal = mat("teal", "#1fa79b", .24, 0, Coat_Weight=.5, Coat_Roughness=.08); wht = ghost(mat("crown", "#ffffff", .16, 0, Coat_Weight=.6, Coat_Roughness=.05), .34); inkc = mat("inkc", "#1b2fae", .1, 0, Coat_Weight=1.)
    PEN = S["PEN"] = link(D.objects.new("PEN", None)); P = S["parts"] = []
    def part(prof, m, cm, n=160, sm=40):
        """profile (r, z) turned round; whole, back half, front half"""
        o = obj("p", lathe(prof, n), m, sm); h = halves(o, cm); [shade(q, sm) for q in h]
        for q in (o, *h): q.parent = PEN
        P.append((o, *h)); return P[-1]
    q = lambda r, z, rr, a, b, k=8: [(r + rr * math.cos(x), z + rr * math.sin(x)) for x in np.linspace(math.radians(a), math.radians(b), k)]
    # barrel with a ledge for the spring, nose, top ring
    part([(4.45, 32), (5.35, 32), (5.42, 32.2), (5.42, 131.4)] + q(5.02, 131.5, .4, 0, 90) + [(3.0, 131.9), (3.0, 131.1), (4.45, 131.1), (4.45, 88.6), (1.9, 88.0), (1.9, 86.6), (4.45, 86.0), (4.45, 32)], navy, ncut)
    part([(1.42, NOSE), (1.75, NOSE), (2.05, NOSE + .5), (3.5, 14.5), (4.7, 23.5), (5.30, 30.2), (5.35, 31.9), (4.0, 31.9), (3.9, 25), (2.6, 15), (1.42, 9.5), (1.42, NOSE)], steel, scut)
    S["logo"] = decal("logo", lambda u, v: (5.45 * np.cos(-math.pi / 2 + (.5 - v) * 1.42), 5.45 * np.sin(-math.pi / 2 + (.5 - v) * 1.42), 73. + 30.5 * u), (.95, .95, .93), .28, parent=PEN)
    clip = obj("clip", prism(rrect(3.0, 44, 1.4, 10), -.45, .45, "clip", .22, 4), steel, 40); clip.data.transform(Matrix.Rotation(math.pi / 2, 4, "X")); clip.location = (0, 0, 0); clip.data.transform(Matrix.Translation((0, 7.5, 105))); warp(clip.data, lambda c: np.stack([c[:, 0], c[:, 1] - 1.6 * np.clip((92 - c[:, 2]) / 9, 0, 1) ** 2 + .0 * c[:, 2], c[:, 2]], 1)); clip.parent = PEN; br = obj("cb", prism(rrect(3.0, 4.6, .6, 6), 0, 3.4, "cb", .2, 3), steel, 40); br.data.transform(Matrix.Translation((0, 6.1, 124.2))); br.parent = PEN; S["clip"] = (clip, br)
    # fixed crown
    g = crown(lambda a: guide(a), 2.92, 4.38, 13., wht, "guide", [k * 90 + j for k in range(4) for j in (-SLOTW, SLOTW, WALL)]); g.location.z = Z0; g.parent = PEN; S["guide"] = g
    # button with its teeth
    B = S["but"] = link(D.objects.new("but", None)); B.parent = PEN; t_ = crown(lambda a: tooth(a), 1.62, 2.78, 13., teal, "teeth", [k * 45 - 15 for k in range(8)]); t_.parent = B; kb = obj("knob", lathe([(0, 12.9), (2.78, 12.9), (2.78, 23.2)] + q(2.18, 23.3, .6, 0, 80) + [(0, 24.05)], 120), teal, 40); kb.parent = B
    # yellow cam: four slanted ribs, a pin into the button, a flange on the spring
    C = S["cam_"] = link(D.objects.new("camb", None)); C.parent = PEN; bd = obj("cb", lathe([(0, 4.4), (1.1, 4.4), (1.5, 4.0), (1.5, -.3), (2.05, -.6), (2.05, -8.2), (3.7, -8.3), (3.9, -8.5), (3.9, -9.4), (3.7, -9.6), (0, -9.6)], 120), yel, 40); bd.parent = C
    for k in range(4):
        V = []; aa = np.linspace(-10, 10, 9)
        for r in (1.9, 4.18):
            for z in (None, -7.2): V += [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), SL * a if z is None else z + (.8 * abs(a / 10) ** 3)) for a in aa]
        n = 9; F = []
        for i in range(n - 1): F += [(i, i + 1, 2 * n + i + 1, 2 * n + i), (n + i, 3 * n + i, 3 * n + i + 1, n + i + 1), (2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i), (i, n + i, n + i + 1, i + 1)]
        F += [(0, 2 * n, 3 * n, n), (n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1)]; me = D.meshes.new("rib"); me.from_pydata(V, [], F); b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); o = obj("rib", me, yel); bv = o.modifiers.new("b", "BEVEL"); bv.width = .13; bv.segments = 3; bv.limit_method = "ANGLE"; bv.angle_limit = math.radians(50); shade(o, 40); o.rotation_euler.z = math.radians(k * 90); o.parent = C
    # refill: brass tube, steel point, the ball
    R = S["ref"] = link(D.objects.new("ref", None)); R.parent = PEN; tip = NOSE + 1.9; top = Z0 + UP - 9.7
    for pr, m in (([(0, tip + 11.2), (1.18, tip + 11.2), (1.18, top), (0, top)], brass), ([(.40, tip + .24), (.60, tip + .30), (.66, tip + .5), (1.02, tip + 3.4), (1.02, tip + 6.2), (1.32, tip + 6.6), (1.32, tip + 11.0), (1.18, tip + 11.2), (0, tip + 11.2)], steel)): o = obj("rf", lathe(pr, 96), m, 40); o.parent = R
    bl = S["ball"] = obj("ball", lathe([(.52 * math.sin(a), -.52 * math.cos(a)) for a in np.linspace(0, math.pi, 40)], 64), mat("tball", "#2238c4", .06, .35, Coat_Weight=1.), 180); bl.location.z = tip + .46; bl.parent = R; n, l, b = nodes(bl.data.materials[0]); cc = N(n, "TexCoord"); vo = N(n, "TexNoise"); vo.inputs["Scale"].default_value = 2.6; l.new(cc.outputs["Object"], vo.inputs["Vector"]); rp = N(n, "ValToRGB"); rp.color_ramp.elements[0].position = .47; rp.color_ramp.elements[0].color = (*hexc("#1a2cae"), 1); rp.color_ramp.elements[1].position = .56; rp.color_ramp.elements[1].color = (.62, .64, .72, 1); l.new(vo.outputs[0], rp.inputs[0]); l.new(rp.outputs[0], b.inputs["Base Color"])
    K.spring(3.0, .30, 8.5, 0, 1, steel).parent = PEN
    # paper and the line that is being written
    pp = S["paper"] = obj("paper", box(420, 420, .4), mat("paper", "#fffaf1", .85, 0)); pp.location = (600, 0, -.2); n, l, b = nodes(pp.data.materials[0]); cc = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 1.5; a.inputs["Detail"].default_value = 11; a.inputs["Roughness"].default_value = .72; l.new(cc.outputs["Object"], a.inputs["Vector"]); Bp = N(n, "Bump"); Bp.inputs["Strength"].default_value = .55; Bp.inputs["Distance"].default_value = .10; l.new(a.outputs[0], Bp.inputs["Height"]); l.new(Bp.outputs[0], b.inputs["Normal"])
    s = np.linspace(0, 1, 900); th = s * 2 * math.pi * 4.6; X = -9.5 + 17. * s - 1.55 * np.sin(th); Y = .2 - 1.75 * np.cos(th) * np.clip(s * 14, 0, 1) - 1.75 * (1 - np.clip(s * 14, 0, 1)); q_ = np.stack([X, Y], 1); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q_, axis=0), axis=1))]); S["path"] = (q_, d)
    c = D.curves.new("line", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .34; c.bevel_resolution = 5; c.use_fill_caps = True; sp = c.splines.new("POLY"); sp.points.add(899); [setattr(sp.points[i], "co", (*q_[i], 0, 1)) for i in range(900)]
    for i in range(900): sp.points[i].radius = 1 + .10 * math.sin(i * .35) + .06 * math.sin(i * 1.3)
    c.bevel_factor_mapping_end = "SPLINE"; ln = S["line"] = link(D.objects.new("line", c)); c.materials.append(mat("wink", "#1626a4", .22, 0, Coat_Weight=.6, Coat_Roughness=.15)); ln.location = (600, 0, .004); ln.scale = (1, 1, .07)
    back = mat("back", BG, .9, 0, Emission_Color=hexc(BG), Emission_Strength=.40); w_ = S["back"] = obj("back", box(3000, 2, 3000), back); w_.location = (0, 260, 0); S["cam"] = Cam(30)
    S["la"] = [area((-130, -150, 210), (0, 0, 100), 70, 520000, (1, .97, .93)), area((150, -70, 120), (0, 0, 100), 50, 260000, (.92, .97, 1), 160), area((-70, 150, 170), (0, 0, 100), 70, 420000, (1, .95, .88))]; S["lb"] = [area((600 - 34, 26, 40), (600, 0, 0), 18, 17000, (1, .96, .9)), area((600 + 40, -30, 34), (600, 0, 4), 24, 9000, (.94, .97, 1))]
OPEN = [(2.35, 0.), (3.45, 1.)]
def frame(t):
    if t >= 11.6: t -= 11.6   # the end is the beginning again: the whole pen, out and in (the written line looked ragged, 1 Jan)
    wr = False; PEN = S["PEN"]; c, z, p = state(t if not wr else 11.55); op = 0. if wr else keys(t, *OPEN); cut = op > .001; far = op > .985; cam = S["cam"]
    for o, bk, fr in S["parts"]: o.hide_render = cut; bk.hide_render = not cut; fr.hide_render = not cut or far; fr.location = (0, -46 * op ** 1.6, 0)
    S["logo"].hide_render = far or wr; S["logo"].location = (0, -46 * op ** 1.6, 0); S["guide"].hide_render = wr; S["cam_"].location.z = Z0 + z; S["cam_"].rotation_euler.z = math.radians(c - 90 + 0.); S["guide"].rotation_euler.z = math.radians(-90 - 0.); S["but"].rotation_euler.z = math.radians(-90); S["but"].location.z = Z0 + p; S["ref"].location.z = z - UP; K.setspring(88.3, Z0 + z - 9.7)
    for q in (S["paper"], S["line"], *S["lb"]): q.hide_render = not wr
    for q in S["la"]: q.hide_render = wr
    if not wr:
        PEN.location = (0, 0, 0); PEN.rotation_euler = (0, 0, 0); S["back"].hide_render = False; S["ball"].rotation_euler = (0, 0, 0)
        dst = keys(t, (0, 300.), (1.9, 292.), (3.7, 74.), (6.3, 66.), (9.4, 66.), (11.6, 78.)); zc = keys(t, (0, 74.), (1.9, 74.), (3.7, 118.), (6.3, 117.), (9.4, 118.), (11.6, 119.)); a = keys(t, (0, -.34), (2.2, -.22), (4.2, .05), (7., .16), (9.4, -.02), (11.6, -.16)); el = keys(t, (0, 30.), (2.2, 26.), (3.8, 3.), (11.6, 5.)); ro = keys(t, (0, .30), (2.1, .26), (3.6, 0.))
        cam.at((dst * math.sin(a), -dst * math.cos(a), zc + el), (0, 0, zc), 30, focus=(0, -4, zc), fstop=keys(t, (2., 9.), (3.8, 4.5)), roll=ro)
    else:
        S["back"].hide_render = True; Q, dd = S["path"]; f = keys(t, (11.6, .035), (11.9, .06), (14.1, .97), (14.4, .985)); d = f * dd[-1]; i = int(np.searchsorted(dd, d)); x, y = (np.interp(d, dd, Q[:, k]) for k in (0, 1)); S["line"].data.bevel_factor_end = max(.001, i / 899 - .001)
        th = math.radians(34); az = math.radians(-38); ax = Vector((math.sin(th) * math.cos(az), math.sin(th) * math.sin(az), math.cos(th))); PEN.rotation_mode = "QUATERNION"; PEN.rotation_quaternion = ax.to_track_quat("Z", "Y"); b0 = Vector((0, 0, NOSE + 1.9 + .46 + z - UP)); PEN.location = Vector((600 + x, y, .50)) - PEN.rotation_quaternion @ b0
        # the ball rolls: turn about the axis across the way, summed along the path
        if "roll" not in S:
            q = Quaternion(); r = [q.copy()]
            for k in range(899): v = Vector((*(Q[k + 1] - Q[k]), 0)); q = Quaternion(Vector((0, 0, 1)).cross(v.normalized()), v.length / .52) @ q; r.append(q.copy())
            S["roll"] = r
        S["ball"].rotation_mode = "QUATERNION"; S["ball"].rotation_quaternion = PEN.rotation_quaternion.inverted() @ S["roll"][min(i, 899)]
        cx = 600 + lerp(-5.4, 3.6, seg(t, 11.6, 14.4)); cam.at((cx - 6, -26, 13.5), (cx + .9, .4, 1.7), 25, focus=(600 + x, y - .3, .5), fstop=2.0)
    if not wr: PEN.rotation_mode = "XYZ"
