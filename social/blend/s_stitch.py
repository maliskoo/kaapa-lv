"""How a sewing machine ties a stitch: runs, slows down, is cut open: needle, loop, hook, round the bobbin, pulled tight. Unit: about a millimetre, drawn thicker than life. x = seam (cloth goes to -x), y away from the camera, z up."""
from kit import *
import numpy as np
from s_key import halves
DUR = 14.8; SPP = 34; S = {}; P_ = 5.0; TH = 1.4; ZL = -TH; ZB = -2 * TH; ZC, YC, RC = -18.9, 2.6, 9.4; BB = 3.7; RT = .34; BG = "#b9d2ea"
clip = lambda x: min(1., max(0., x))
def ncyc(t):                                 # how many stitches have been made by second t; the speed changes smoothly
    return keys_int(t)
SPEED = [(0, 4.6), (1.7, 4.6), (2.75, .13), (9.6, .13), (11.2, .9), (12.9, 4.6), (14.8, 4.6)]
def _table():
    T = np.linspace(0, DUR + 1, 6000); v = np.array([keys(t, *SPEED) for t in T]); return T, np.concatenate([[0], np.cumsum((v[1:] + v[:-1]) / 2 * np.diff(T))])
_T, _N = _table(); _off = float(np.interp(2.75, _T, _N)); _N = _N - _off + math.ceil(_off) + .17     # the slow stitch begins just after the cloth has moved
def keys_int(t): return float(np.interp(t, _T, _N))
def eye(u): return 2.5 + 14.3 * math.cos(2 * math.pi * (u - .06))
def alpha(u):                                # how far round the bobbin the loop is, degrees
    if u < .60: return 0.
    if u < .875: return 720 * (u - .60)
    return 198 + 160 * out(clip((u - .875) / .085))
def tight(u): return io(clip((u - .925) / .075))
def feed(u): return io(clip(u / .25))
def loop(a, n=90):
    """a loop of thread lying over the bobbin case: starts and ends at its top, apex at angle a"""
    b = math.radians(a) / 2; psi = np.linspace(0, 2 * np.pi, n); r = math.sin(b); d = np.array([math.cos(b), -math.sin(b)]); q = r * (1 - np.cos(psi)); x = q * d[0]; z = 1 + q * d[1]; y = -r * np.sin(psi); return np.stack([x * RC, YC + y * BB, ZC + z * RC], 1), psi
def resample(P, k):
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); t = np.linspace(0, s[-1], k); return np.stack([np.interp(t, s, P[:, i]) for i in range(3)], 1), t
def soft(P, k, w=5, it=2):
    Q, _ = resample(np.asarray(P, float), k)
    for _ in range(it): p = np.pad(Q, ((w, w), (0, 0)), "edge"); c = np.cumsum(np.concatenate([np.zeros((1, 3)), p]), 0); m = (c[2 * w + 1:] - c[:-2 * w - 1]) / (2 * w + 1); f = np.minimum(1, np.minimum(np.arange(k), np.arange(k)[::-1]) / w)[:, None]; Q = Q + (m - Q) * f
    return Q
def rope(name, m, k, ns=14): return obj(name, D.meshes.new(name)) if 0 else fast(np.zeros((k * ns, 3)), lattice(k, ns), name, m)
def lay(o, Q, r=RT, ns=14, s0=0., tw=3.4):
    """three-ply thread along points Q"""
    k = len(Q); T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; U = np.zeros_like(Q); u = np.cross(T[0], (0, 1., .13)); u /= np.linalg.norm(u)
    for i in range(k): u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u) + 1e-9; U[i] = u
    V = np.cross(T, U); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]) + s0; a = np.arange(ns) / ns * 2 * np.pi; R = r * (1 + .13 * np.cos(3 * (a[None] - (s * tw / 3)[:, None]))); setv(o.data, (Q[:, None] + (U[:, None] * np.cos(a)[None, :, None] + V[:, None] * np.sin(a)[None, :, None]) * R[..., None]).reshape(-1, 3))
TOPZ, BOTZ = RT * .75, ZB - RT * .75
def redlock(x): return [(x - 1.0, -.30, TOPZ), (x - .52, -.45, TOPZ - .12), (x - .40, -.60, -.55), (x - .24, -.62, ZL - .30), (x, -.32, ZL - .62), (x + .24, .0, ZL - .30), (x + .40, -.18, -.55), (x + .52, -.30, TOPZ - .12), (x + 1.0, -.30, TOPZ)]
def bluelock(x): return [(x - 1.0, -.30, BOTZ), (x - .55, -.20, BOTZ + .12), (x - .42, -.0, ZB + .5), (x - .24, .02, ZL + .02), (x, -.32, ZL + .32), (x + .24, -.62, ZL + .02), (x + .42, -.60, ZB + .5), (x + .55, -.45, BOTZ + .12), (x + 1.0, -.30, BOTZ)]
X0 = (-1.4, .75, ZC + 8.05)
def red(u):
    """the live upper thread: last tie -> hole -> loop -> eye of the needle -> up and away"""
    f = feed(u); xl = -P_ * f; e = eye(u); P = [np.array(redlock(xl)[4:])]; E = np.array([0, .1, e]); a = alpha(u); tau = tight(u)
    if u < .60:
        if e > .45: mid = [(-.02, .25, e)] if e < 1.2 else []; P.append(np.array([(xl + 1.0 + (0 - xl - 1.0) * q, -.3 + .4 * q, TOPZ + (e - TOPZ) * q) for q in np.linspace(.15, 1, 8)]) if xl < -1.2 else np.array([(0, .1, e)]))
        else:
            g = clip((u - .52) / .08) * clip((-e) / 6); H = [(-1.1, -.3, TOPZ), (-.72, .1, TOPZ - .1), (-.55, .45, -.6), (-.45, .7, ZB)]; L = [(lerp(-.45, -.05, q) + .55 * g * math.sin(math.pi * q), lerp(.7, .25, q) + 1.9 * g * math.sin(math.pi * q), lerp(ZB, e, q)) for q in np.linspace(.1, .97, 14) if e < ZB - .5]; P.append(np.array([h for h in H if h[2] > e + .1] + L)) if [h for h in H if h[2] > e + .1] + L else None
        P.append(E[None])
    else:
        C, psi = loop(max(a, 3)); H1 = np.array([-.45, .1, ZB - .1]); below = clip((-e + ZB) / 2.); H2 = lerp(np.array([.45, .1, ZB - .1]), np.array([.05, .3, max(-14., e + .3)]), below); w1 = np.array([io(clip(p / 1.15)) for p in psi])[:, None]; w2 = np.array([io(clip((2 * np.pi - p) / 1.15)) for p in psi])[:, None]; C = H1 + (C - H1) * w1 if 0 else C * (w1 * w2) + H1 * (1 - w1) + H2 * (1 - w2)
        if tau > 0: k = np.linspace(0, 1, len(C))[:, None]; U = np.array(soft(redlock(0)[2:7], len(C), 6)); C = C + (U - C) * tau
        S["q"] = C[len(C) // 2].copy()
        P += [np.array([(-1.1, -.3, TOPZ), (-.62, -.1, TOPZ - .1), (-.45, .0, -.7)]), C]
        if e > ZB: P += [np.array([h for h in ((.42, .0, -.7), (.5, -.1, TOPZ)) if h[2] < e - .2] or [(.1, .1, e)])]
        P.append(E[None])
    n_ = 26.; P.append(np.array([(0, -.45, e + .2), (0, -.84, e + 1.3), (0, -.86, e + 6), (0, -.86, e + n_), (.4, -1.2, e + n_ + 3), (.4, -1.2, 60.)])); return soft(np.concatenate(P), 520, 4, 2)
def blue(u):
    f = feed(u); xl = -P_ * f; tau = tight(u); A = bluelock(xl)[4:]; b = np.array(A[-1]); X = np.array(X0); w = io(clip((alpha(u) - 335) / 23)); M = b + (X - b) * .93; M = M + (S["q"] + np.array([0, -.1, .12]) - M) * w if w > 0 else M; L = np.array([b + (M - b) * q + np.array([0, 0, -.9 * math.sin(math.pi * q) * (1 - tau)]) for q in np.linspace(.08, 1, 17)] + [M + (X - M) * q for q in np.linspace(.14, 1, 7)]); K = np.array(soft(bluelock(0)[:8] + [(.5, -.2, BOTZ - .8), tuple(X * .5 + np.array((.4, .2, BOTZ)) * .5), tuple(X)], 24, 2)); L = L + (K - L) * tau ** 3; return soft(np.concatenate([np.array(A), L, np.array([X + (-.5, .5, -.6)])]), 200, 3, 2)
def weave(m, sc, c2, k=.35):
    """canvas: threads over and under"""
    n, l, b = nodes(m); c = N(n, "TexCoord"); sp = N(n, "SeparateXYZ"); l.new(c.outputs["Object"], sp.inputs[0]); ck = N(n, "TexChecker"); ck.inputs["Scale"].default_value = sc; l.new(c.outputs["Object"], ck.inputs["Vector"])
    def wv(i): q = N(n, "Math"); q.operation = "MULTIPLY"; q.inputs[1].default_value = sc * math.pi; l.new(sp.outputs[i], q.inputs[0]); s = N(n, "Math"); s.operation = "SINE"; l.new(q.outputs[0], s.inputs[0]); a = N(n, "Math"); a.operation = "ABSOLUTE"; l.new(s.outputs[0], a.inputs[0]); return a.outputs[0]
    mx = N(n, "Mix"); mx.data_type = "FLOAT"; l.new(ck.outputs["Factor"], mx.inputs[0]); l.new(wv(0), mx.inputs[2]); l.new(wv(1), mx.inputs[3]); nz = N(n, "TexNoise"); nz.inputs["Scale"].default_value = 9; nz.inputs["Detail"].default_value = 5; l.new(c.outputs["Object"], nz.inputs["Vector"]); ad = N(n, "Math"); ad.operation = "MULTIPLY_ADD"; ad.inputs[1].default_value = .5; l.new(nz.outputs[0], ad.inputs[0]); l.new(mx.outputs[0], ad.inputs[2])
    B = N(n, "Bump"); B.inputs["Strength"].default_value = .8; B.inputs["Distance"].default_value = .10; l.new(ad.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); cm = N(n, "Mix"); cm.data_type = "RGBA"; cm.inputs[6].default_value = (*hexc(c2), 1); cm.inputs[7].default_value = b.inputs["Base Color"].default_value; mr = N(n, "MapRange"); mr.inputs[1].default_value = .15; mr.inputs[2].default_value = .85; l.new(ad.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], cm.inputs[0]); l.new(cm.outputs[2], b.inputs["Base Color"]); return m
def rx(me, a=math.pi / 2): me.transform(Matrix.Rotation(a, 4, "X")); return me
def scene():
    bpy.context.scene.cycles.transparent_max_bounces = 16; vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .62, rot=2.3, tint=(1., .99, .97), bg=hexc(BG))
    steel = mat("steel", (.80, .81, .84), .24, .68); satin = mat("satin", (.66, .69, .74), .36, .55); brass = mat("brass", (1., .72, .30), .28, .45); cutm = mat("cutm", (.50, .54, .62), .5, .35); dark = mat("dark", (.22, .25, .31), .42, .5)
    top = weave(mat("cloth1", "#fbf0d8", .9, 0, Sheen_Weight=.35), 2.4, "#dfc99c"); bot = weave(mat("cloth2", "#f7a3b0", .9, 0, Sheen_Weight=.35), 2.4, "#dc7786"); rd = mat("red", "#c3122d", .55, 0, Sheen_Weight=.4, Subsurface_Weight=.12, Subsurface_Scale=.2); bl = mat("blue", "#16307e", .55, 0, Sheen_Weight=.4, Subsurface_Weight=.12, Subsurface_Scale=.2)
    S["cutonly"], S["wholeonly"] = [], []
    # cloth: two layers, back and front half
    for z0, m in ((-TH, top), (ZB, bot)):
        for sg in (1, -1): o = obj("cloth", box(150, 34, TH - .05) if 0 else prism(rrect(150, 34, .5, 4), 0, TH - .06, "cloth", .14, 3), m, 60); o.location = (0, sg * 17, z0 + .03); (S["wholeonly"] if sg < 0 else S.setdefault("cloth", [])).append(o); S.setdefault("allcloth", []).append(o)
    # finished seam
    n0 = 13; R, B = [], []
    for k in range(n0, 0, -1): R += redlock(-P_ * k); B += bluelock(-P_ * k)
    R += redlock(0)[:5]; B += bluelock(0)[:5]; S["rs"], S["bs"] = rope("rs", rd, 1500), rope("bs", bl, 1500); lay(S["rs"], soft(R, 1500, 3)); lay(S["bs"], soft(B, 1500, 3)); S["rl"], S["bl"] = rope("rl", rd, 520), rope("bl", bl, 200)
    # needle with a real eye, clamp and bar
    r = .92; prof = [(0, -2.6), (.10, -2.45), (.30, -1.7), (.64, -.9), (r, .2), (r, 15), (1.25, 16.2), (1.25, 24), (0, 24)]; nd = obj("needle", lathe(prof, 64), steel, 40); ex = obj("x", prism(rrect(.70, 1.5, .34, 10), -3, 3, "e", 0)); ex.data.transform(Matrix.Rotation(math.pi / 2, 4, "X")); gr = obj("x", prism(rrect(.62, 15.5, .30, 8), -.45, .45, "g", 0)); gr.data.transform(Matrix.Translation((0, -r, 8.4)) @ Matrix.Rotation(math.pi / 2, 4, "X")); bpy.context.view_layer.update(); mods(nd, *[("BOOLEAN", {"object": x, "operation": "DIFFERENCE", "solver": "EXACT"}) for x in (ex, gr)]); [D.objects.remove(x) for x in (ex, gr)]; shade(nd, 40); S["needle"] = [nd]
    cl_ = obj("clamp", lathe([(1.2, 20.5), (2.7, 20.5), (2.9, 20.8), (2.9, 25.6), (2.6, 26), (2.2, 26.2), (2.2, 60), (0, 60)], 64), satin, 40); sw = obj("screw", rx(lathe([(0, 0), (1.5, 0), (1.6, .2), (1.6, 1.7), (1.35, 1.9), (0, 1.9)], 40), math.pi / 2), steel, 40); sw.data.transform(Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Translation((0, -2.6, 23.2))); S["needle"] += [cl_, sw]
    # presser foot: sole with a slot, toes turned up on the side the cloth comes from
    sole = prism(rrect(15, 12.5, 1.6, 8), 0, 1.25, "sole", .18, 3); sole.transform(Matrix.Translation((2.9, 0, 0))); fo = obj("foot", sole, steel); sl = obj("x", prism(rrect(6.6, 3.4, 1.5, 12), -1, 3, "x", 0)); sl.location = (1.2, 0, 0); s2 = obj("x", prism(rrect(12, 2.2, .3, 8), -1, 3, "x", 0)); s2.location = (10., 0, 0); bpy.context.view_layer.update(); mods(fo, *[("BOOLEAN", {"object": x, "operation": "DIFFERENCE", "solver": "EXACT"}) for x in (sl, s2)]); [D.objects.remove(x) for x in (sl, s2)]
    me = fo.data; bm = bmesh.new(); bm.from_mesh(me)
    for g in np.linspace(5.2, 10.2, 11): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(g, 0, 0), plane_no=(1, 0, 0))
    for v in bm.verts: q = max(0, v.co.x - 5.0); v.co.z += .075 * q * q
    bm.to_mesh(me); bm.free(); fo.location.z = .32; shade(fo, 35); hs = halves(fo, cutm) if 0 else None
    fb = fo.copy(); fb.data = fo.data.copy(); link(fb); bm = bmesh.new(); bm.from_mesh(fb.data); g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, .9, 0), plane_no=(0, -1, 0), clear_outer=True); bmesh.ops.holes_fill(bm, edges=[e for e in g["geom_cut"] if isinstance(e, bmesh.types.BMEdge)], sides=0); bm.to_mesh(fb.data); bm.free(); S["cutonly"].append(fb); S["wholeonly"].append(fo)
    ank = obj("ankle", prism(rrect(3.8, 3.6, .8, 8), 0, 5.0, "ank", .3, 3), satin, 40); ank.location = (-2.2, 4.3, 1.4); bar = obj("pbar", lathe([(0, 0), (1.45, 0), (1.45, 60), (0, 60)], 48), satin, 40); bar.location = (-2.2, 4.3, 6.2); S["foot"] = [ank, bar]
    # needle plate, whole and cut
    for whole in (0, 1):
        pl = obj("plate", prism(rrect(150, 34 if not whole else 68, .5, 4), -1.7, 0, "pl", .10, 2), satin if whole else satin, 40); pl.location = (0, 17 if not whole else 0, ZB - .12); h = obj("x", prism(rrect(4.6, 3., 1.45, 14), -5, 5, "x", 0)); h.location = (0, 0, ZB); bpy.context.view_layer.update(); mods(pl, ("BOOLEAN", {"object": h, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(h); (S["wholeonly"] if whole else S["cutonly"]).append(pl)
    # bobbin case with the lower thread wound inside, and the hook that turns round it
    low = S["low"] = []; cs = obj("case", rx(lathe([(6.7, 1.85), (7.0, 1.95), (7.75, 1.75), (8.0, 1.3), (8.0, -1.6), (7.6, -1.9), (0, -1.9), (0, -1.6), (6.7, -1.6)], 128)), satin, 40); cs.location = (0, YC, ZC); low.append(cs); W = []
    for j in range(5):
        for i in range(120): a = i / 120 * 2 * math.pi; W.append(((3.35 + (j + i / 120) * .66) * math.cos(a), -1.35 - .05 * math.sin(3 * j + i * .05), (3.35 + (j + i / 120) * .66) * math.sin(a)))
    sp = tube(W, .345, "wound", m=bl, res=6); cr = obj("core", rx(lathe([(0, 1.75), (.9, 1.75), (.95, 1.5), (2.7, 1.5), (3.05, 1.62), (3.1, 1.3), (3.1, -1.5), (0, -1.5)], 96)), steel, 40); bk = obj("wback", rx(lathe([(3., 1.), (6.65, 1.), (6.65, -1.5), (3., -1.5)], 96)), bl, 40); S["bob"] = [sp, cr, bk]
    for o in S["bob"]: o.location = (0, YC, ZC); low.append(o)
    for a in range(5): h = obj("hole", rx(lathe([(0, 1.53), (.36, 1.53), (.36, 1.0), (0, 1.0)], 24)), dark, 40); h.data.transform(Matrix.Rotation(a * 2 * math.pi / 5, 4, "Y") @ Matrix.Translation((1.95, 0, 0))); h.location = (0, YC, ZC); S["bob"].append(h); low.append(h)
    # hook: a crescent with a sharp point; angle 0 = top, turning clockwise seen from the camera
    def pt(r, a): return (r * math.sin(a), r * math.cos(a))
    A = np.radians(np.linspace(0, -248, 90)); outr = [pt(lerp(9.0, 10.05, io(clip(-math.degrees(a) / 42))), a) for a in A]; inr = [pt(lerp(8.95, 8.35, io(clip(-math.degrees(a) / 20))), a) for a in A]; pol = outr + inr[::-1]
    hk = obj("hook", prism(pol, -.78, .78, "hook", .10, 2), brass, 35); hk.data.transform(Matrix.Rotation(math.pi / 2, 4, "X")); hk.location = (0, YC, ZC); S["hook"] = hk; low.append(hk)
    bs = obj("hbase", rx(lathe([(0, -2.3), (7.2, -2.3), (7.6, -2.6), (7.6, -3.6), (0, -3.6)], 96)), dark, 40); bs.location = (0, YC, ZC); sh = obj("shaft", rx(lathe([(0, -3.6), (2.6, -3.6), (2.6, -40), (0, -40)], 64)), satin, 40); sh.location = (0, YC, ZC); low += [bs, sh]
    S["L"] = [area((-34, -46, 34), (0, 0, -6), 24, 21000, (1, .97, .93)), area((40, -40, -4), (0, 0, -12), 30, 9000, (.92, .96, 1)), area((6, 50, 44), (0, 0, 0), 30, 15000, (1, 1, 1))]; S["cam"] = Cam(30)
def frame(t):
    n = keys_int(t); u = n % 1.; e = eye(u); f = feed(u)
    for o in S["needle"]: o.location.z = e
    S["rs"].location.x = S["bs"].location.x = -P_ * f
    for o in S["allcloth"]: o.location.x = -((n // 1) % 4 + f) * P_        # texture slides with the cloth
    lay(S["rl"], red(u)); lay(S["bl"], blue(u)); S["hook"].rotation_euler = (0, math.radians(720 * (u - .60) + 3), 0)
    for o in S["bob"]: o.rotation_euler = (0, -math.radians(48) * (n // 1 + tight(u) * .4 + f * .6 - (0 if u > .5 else 0)), 0)
    cut = 2.95 <= t < 12.3
    for o in S["cutonly"] + S["low"] + [S["bl"], S["bs"]]: o.hide_render = not cut
    for o in S["wholeonly"]: o.hide_render = cut
    for o in S["foot"]: o.hide_render = False
    c = S["cam"]
    if not cut: c.at((lerp(-17, -14, seg(t, 0, 3)) if t < 6 else lerp(-14, -17, seg(t, 12.3, 14.8)), -30, 23), (-3.6, .6, 3.2), 35, focus=(0, -1, 0), fstop=1.8)
    else:
        q = io(seg(t, 2.95, 4.6)) - .0; k = io(seg(t, 5.8, 7.4)); g = io(seg(t, 9.2, 10.6)); c.at((lerp(lerp(9, 5, k), -7, g), -62, lerp(lerp(8, -4, k), 6, g)), (lerp(0, -.6, g), 0, lerp(lerp(-4.5, -11.5, k), -3.6, g)), lerp(lerp(33, 31, k), 24, g), focus=(0, 0, lerp(lerp(-3, -14, k), -2, g)), fstop=2.6)
