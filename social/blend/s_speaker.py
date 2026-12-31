"""How a loudspeaker makes sound: sugar pearls jump on the cone with every drum beat; cut open, current runs to and fro in the copper coil between the magnets and the coil pushes the cone up and down; the pearls dance again. Units: cm, the axis is z, the cone looks up. python3 s_speaker.py makes data/speaker.npz (the pearls), so that every machine shows the same dance."""
import sys, os, math
import numpy as np
DUR = 13.4; SPP = 40; SHUTTER = .5; S = {}; CUTS = (0., 4.2, 9.3); OY, TAU = 1000., 2 * math.pi
BEATS = (.45, 1.05, 1.35, 1.95, 2.55, 2.85, 3.45, 3.75, 9.55, 10.15, 10.45, 11.05, 11.65, 11.95, 12.25); AMP = (1., .75, .9, 1., .75, .9, 1., .8, 1., .75, .9, 1., .75, .9, 1.1)
SLOW = (4.55, 5.85, 7.15, 8.45)
NB, RB, HZ = 620, .235, 50; HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, "..", "data", "speaker.npz")
def push(t):
    """how far the cone is out of its rest"""
    if CUTS[1] <= t < CUTS[2]:
        x = 0.
        for b in SLOW:
            u = t - b
            if u > 0: x += .62 * math.exp(-1.15 * u) * math.sin(TAU * 2.3 * u) * min(1., u / .05)
        return x
    x = 0.
    for b, a in zip(BEATS, AMP):
        u = t - b
        if 0 < u < .8: x += .52 * a * math.exp(-8.5 * u) * math.sin(TAU * 12.5 * u)
    return x
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def cone(r):
    """height of the visible skin at a radius: dust cap, gutter, cone, roll of the surround, rim"""
    r = np.asarray(r, float); cap = -2.62 + 1.05 * np.sqrt(np.clip(1 - (r / 2.75) ** 2, 0, 1)); q = np.clip((r - 2.4) / (7.1 - 2.4), 0, 1); co = -3.0 + 2.85 * q ** .86; roll = -.15 + .72 * np.sqrt(np.clip(1 - ((r - 7.75) / .66) ** 2, 0, 1)); z = np.where(r < 2.62, np.maximum(cap, -3.), np.where(r < 7.09, co, np.where(r < 8.41, roll, .05))); return z
def simulate():
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(6); n = NB; r = np.sqrt(rng.uniform(2.9 ** 2, 6.8 ** 2, n)); a = rng.uniform(0, TAU, n); P = np.stack([r * np.cos(a), r * np.sin(a), cone(r) + RB + rng.uniform(0, 1.8, n)], -1); V = np.zeros((n, 3)); dt = 1 / 500; g = 620.; out = []; t = -1.6
    while t < DUR + .1:
        x0, x1 = push(max(t, 0) if not CUTS[1] <= t < CUTS[2] else 0.), push(max(t + dt, 0) if not CUTS[1] <= t + dt < CUTS[2] else 0.); vc = (x1 - x0) / dt; V[:, 2] -= g * dt; P += V * dt; r = np.hypot(P[:, 0], P[:, 1]) + 1e-9; w = np.clip((8.41 - r) / 1.3, 0, 1); w = np.where(r < 7.1, 1., w); h = cone(r) + x1 * w; e = .04; sl = (cone(r + e) - cone(r - e)) / (2 * e); nr = np.sqrt(1 + sl ** 2); nx = np.stack([-sl * P[:, 0] / r / nr, -sl * P[:, 1] / r / nr, 1 / nr], -1); d = (P[:, 2] - h) / nr - RB; hit = d < 0; P[hit] -= nx[hit] * d[hit, None]; vr = V[hit] - np.stack([0 * w[hit], 0 * w[hit], vc * w[hit]], -1); vn = (vr * nx[hit]).sum(1); vt = vr - vn[:, None] * nx[hit]; vn2 = np.where(vn < 0, -.42 * vn, vn); V[hit] = vt * (1 - 7 * dt) + vn2[:, None] * nx[hit] + np.stack([0 * w[hit], 0 * w[hit], vc * w[hit]], -1)
        far = r > 8.6; P[far, :2] *= (8.6 / r[far])[:, None]; V[far, :2] *= -.3
        for pr in (cKDTree(P).query_pairs(2 * RB, output_type="ndarray"),):
            if len(pr): i, j = pr.T; dl = P[i] - P[j]; L = np.linalg.norm(dl, axis=1) + 1e-9; m = dl / L[:, None]; pen = (2 * RB - L) * .5; np.add.at(P, i, m * pen[:, None]); np.add.at(P, j, -m * pen[:, None]); rv = ((V[i] - V[j]) * m).sum(1); k = np.where(rv < 0, -.62 * rv, 0.); np.add.at(V, i, m * k[:, None]); np.add.at(V, j, -m * k[:, None])
        t += dt
        if t >= -1e-9 and round(t * 500) % (500 // HZ) == 0: out.append(P.astype("f4").copy())
    A = np.array(out); print(A.shape, "highest", A[..., 2].max()); np.savez_compressed(FILE, p=A.astype("f2"))
if __name__ == "__main__": simulate(); sys.exit()
from kit import *
def closed(o, i): return [*o, *i[::-1]]
def scene():
    rng = np.random.default_rng(6); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bg = hexc("#e8b13c"); world("studio", .55, rot=.8, tint=(1., .985, .97), bg=bg); S["mv"] = []; A, B = S["A"], S["B"] = [], []
    pap = grime(mat("paper", (.030, .030, .033), .74, 0, Sheen_Weight=.25), 3., .06, .22); rub = mat("rubber", (.016, .016, .017), .42, 0, Coat_Weight=.15, Coat_Roughness=.3); cap = mat("cap", (.020, .020, .022), .34, 0, Coat_Weight=.4, Coat_Roughness=.12); ali = grime(mat("cast", (.42, .43, .45), .34, 1.), 3., .06); fer = grime(mat("ferrite", (.050, .050, .055), .62), 4., .06, .1); iro = grime(mat("iron", (.40, .41, .44), .42, 1.), 2., .04); cu = mat("copper", (.93, .40, .17), .22, 1.); kap = mat("former", (.80, .56, .22), .35, 0, Coat_Weight=.4); spi = mat("spider", (.85, .60, .16), .75, 0, Sheen_Weight=.3); lac = mat("lacquer", tuple(bg), .62, 0, Specular_IOR_Level=.3); cutm = {}
    def add(name, prof, m, wt=None, half=False, n=200, whole=False):
        """a turned part; prof = closed outline [(r, z)]; half: only the far side, with cut faces; wt(r, z) = how much it follows the coil"""
        P = np.array(prof, float); k = len(P)
        if not half or whole: th = np.arange(n) * TAU / n; F = [(i * k + j, ((i + 1) % n) * k + j, ((i + 1) % n) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n) for j in range(k)]
        else: n = n // 2 + 1; th = np.linspace(0, math.pi, n); F = [(i * k + j, (i + 1) * k + j, (i + 1) * k + (j + 1) % k, i * k + (j + 1) % k) for i in range(n - 1) for j in range(k)] + [tuple(range(k)), tuple(range((n - 1) * k + k - 1, (n - 1) * k - 1, -1))]
        V = np.stack([P[None, :, 0] * np.cos(th)[:, None], P[None, :, 0] * np.sin(th)[:, None], np.repeat(P[None, :, 1], n, 0)], -1).reshape(-1, 3); me = D.meshes.new(name); me.from_pydata(V.tolist(), [], F); b_ = bmesh.new(); b_.from_mesh(me); bmesh.ops.recalc_face_normals(b_, faces=b_.faces); b_.to_mesh(me); b_.free(); o = obj(name, me, m, 38)
        if half: o.location.y = OY; B.append(o)
        else: A.append(o)
        if wt is not None: S["mv"].append((o, V, np.array([wt(*p) for p in P]) if not callable(getattr(wt, "arr", None)) else 0, n))
        return o
    one = lambda r, z: 1.
    for hf in (False, True):
        r = np.linspace(2.30, 7.12, 46); add("cone", closed([(a, float(cone(a)) if a > 2.62 else -3.0 + 2.85 * max(0., (a - 2.4) / 4.7) ** .86) for a in r], [(a, (-3.0 + 2.85 * max(0., (a - 2.4) / 4.7) ** .86) - (.10 if not hf else .16)) for a in r]), pap, one, hf)
        r = np.linspace(0.001, 2.70, 30); z = [-2.62 + 1.05 * math.sqrt(max(0, 1 - (a / 2.75) ** 2)) for a in r]; z[-1] = -2.98; add("dome", closed(list(zip(r, z)), [(a, q - (.08 if not hf else .13)) for a, q in zip(r, z)]), cap, one, hf)
        r = np.r_[7.00, 7.08, 7.75 - .66 * np.cos(np.linspace(0, math.pi, 26)), 8.45, 8.95]; z = np.r_[-.13, -.13, -.13 + .72 * np.sin(np.linspace(0, math.pi, 26)), -.02, -.02]; add("roll", closed(list(zip(r, z)), [(a, q - .13) for a, q in zip(r, z)]), rub, lambda r_, z_: float(np.clip((8.41 - r_) / 1.32, 0, 1)), hf)
        r = np.linspace(2.05, 5.6, 60); z = -3.95 + .17 * np.sin((r - 2.05) * 9.); add("spider", closed(list(zip(r, z)), [(a, q - .09) for a, q in zip(r, z)]), spi, lambda r_, z_: float(np.clip((5.5 - r_) / 3.4, 0, 1)), hf)
        add("former", [(1.93, -2.9), (2.02, -2.9), (2.02, -7.0), (1.93, -7.0)], kap, one, hf, whole=True)
        for i in range(17): zc = -5.05 - .112 * i; a = np.linspace(0, TAU, 12, endpoint=False); add("wind", [(2.082 + .054 * math.cos(q), zc + .054 * math.sin(q)) for q in a], cu, one, hf, whole=True); add("wind", [(2.178 + .054 * math.cos(q), zc - .056 + .054 * math.sin(q)) for q in a], cu, one, hf, whole=True)
        add("frame", [(8.45, -.20), (8.60, .02), (8.75, .10), (9.55, .10), (9.70, .02), (9.72, -.25), (9.1, -.40), (8.7, -.9), (6.2, -4.1), (5.6, -4.35), (4.6, -4.4), (4.6, -4.7), (5.7, -4.7), (6.5, -4.35), (8.45, -1.55)][::1] if False else [(8.42, -.20), (8.60, .03), (8.75, .10), (9.55, .10), (9.70, .02), (9.72, -.28), (9.15, -.42), (8.85, -.95), (6.45, -4.25), (5.85, -4.75), (4.0, -4.85), (4.0, -4.55), (5.6, -4.45), (6.05, -4.05), (8.42, -.75)], ali, None, hf)
        add("topplate", [(2.36, -4.95), (5.6, -4.95), (5.7, -5.03), (5.7, -5.88), (5.6, -5.95), (2.36, -5.95)], iro, None, hf); add("ring", [(3.1, -5.98), (6.05, -5.98), (6.15, -6.08), (6.15, -8.55), (6.05, -8.65), (3.1, -8.65)], fer, None, hf); add("pole", [(.55, -4.85), (1.74, -4.85), (1.82, -4.95), (1.82, -8.68), (5.7, -8.68), (5.8, -8.78), (5.8, -9.6), (5.7, -9.7), (.55, -9.7)], iro, None, hf)
        if not hf: add("board", [(9.4, -.30), (9.45, -.05), (9.75, -.02), (40, -.02), (40, -1.5), (9.4, -1.5)], lac, None, False, 260)
    for i in range(6): a = TAU * i / 6 + .3; o = obj("screw", lathe([(0, .10), (.30, .10), (.34, .14), (.30, .24), (.16, .30), (0, .31)], 40), iro, 40); o.location = (9.13 * math.cos(a), 9.13 * math.sin(a), 0); A.append(o); q = obj("hex", lathe([(0, .318), (.13, .318), (.13, .30), (0, .30)], 6), mat("hexd", (.01, .01, .01), .8)); q.location = o.location; A.append(q)
    for hf in (False,):
        def f(u, v): x, y = (u - .5) * 3.5, (v - .5) * 3.5 / 3.94; return x, y, -2.62 + 1.05 * np.sqrt(np.clip(1 - (x * x + y * y) / 2.75 ** 2, 0, 1)) + .012
        L_ = S["logo"] = decal("logo", f, (.88, .86, .80), .45, 0, 100, 26); L_.rotation_euler = (0, 0, -.30); A.append(L_)
    # pearls
    S["dance"] = np.load(FILE)["p"].astype("f4"); cols = [(.90, .88, .83), (.86, .16, .20), (.03, .42, .44), (.93, .42, .52), (.95, .93, .90), (.10, .22, .60)]; b_ = bmesh.new(); bmesh.ops.create_icosphere(b_, subdivisions=4, radius=RB); ms = []
    for i, c in enumerate(cols): me = D.meshes.new("pearl"); b_.to_mesh(me); [setattr(p_, "use_smooth", True) for p_ in me.polygons]; me.materials.append(mat(f"sugar{i}", c, .22, 0, Coat_Weight=.6, Coat_Roughness=.08)); ms.append(me)
    b_.free(); S["pearl"] = [link(D.objects.new("pearl", ms[int(rng.integers(0, 6))])) for _ in range(NB)]; A += S["pearl"]
    # wires and what runs in them
    w = S["wire"] = np.array(spline([(-9.6, .4, -3.3), (-8.0, .1, -3.2), (-6.2, -.1, -3.55), (-4.6, -.1, -3.35), (-3.2, .0, -3.1), (-2.42, .10, -3.25), (-2.24, .02, -4.4), (-2.235, .0, -5.0)], 30)); th = np.linspace(math.pi + TAU, math.pi, 120); T_ = []
    for i in range(17): T_.append(np.stack([2.235 * np.cos(th), 2.235 * np.sin(th), np.linspace(-5.05 - .112 * i, -5.05 - .112 * (i + 1), 120)], -1))
    S["run"] = np.concatenate([w, *T_]); S["wo"] = tube([(0, 0, 0)] * len(w), .085, "lead", m=cu); S["wo"].location.y = OY; B.append(S["wo"]); em = mat("spark", (1., .80, .25), .3, 0, Emission_Color=(1., .62, .08), Emission_Strength=5.); b_ = bmesh.new(); bmesh.ops.create_icosphere(b_, subdivisions=3, radius=.060); me = D.meshes.new("spark"); b_.to_mesh(me); b_.free(); me.materials.append(em); S["sp"] = []
    for i in range(260): o = link(D.objects.new("spark", me)); S["sp"].append((o, (i + .75 * rng.random()) / 260)); B.append(o)
    # poles of the magnet are marked by arrows of light in the gap: thin arcs from the plate to the pole
    S["LA"] = [area((-30, 14, 34), (0, 0, 0), 14, 24000, (1., .97, .92)), area((30, -20, 26), (0, 0, 0), 18, 12500, (.94, .97, 1.)), area((4, 40, 22), (0, 0, 0), 22, 17000, (1., .97, .94)), area((-6, -36, 26), (0, 0, 0), 16, 6000, (1., .98, .96))]; S["LB"] = [area((-20, OY - 20, 14), (0, OY, -4), 12, 5200, (1., .97, .92)), area((22, OY - 16, 6), (0, OY, -4), 12, 3000, (.94, .97, 1.)), area((0, OY + 12, 18), (0, OY, -2), 14, 5200, (1., .97, .94)), area((2, OY - 26, -14), (0, OY, -5), 14, 3000, (1., .98, .96))]; S["cam"] = Cam(32)
def frame(t):
    k = 0 if t < CUTS[1] else 1 if t < CUTS[2] else 2; c = S["cam"]; x = push(t)
    for o in (*S["A"], *S["LA"]): o.hide_render = k == 1
    for o in (*S["B"], *S["LB"]): o.hide_render = k != 1
    for o, V, w, n in S["mv"]:
        if (o.location.y > 1) != (k == 1): continue
        W = V.copy(); W[:, 2] += x * np.tile(w, n); setv(o.data, W)
    if k != 1:
        S["logo"].location = (0, 0, x); f = t * HZ; i = int(f); P = S["dance"]; i = min(i, len(P) - 2); q = P[i] + (P[i + 1] - P[i]) * (f - i)
        for o, p in zip(S["pearl"], q): o.location = p
        if k == 0: z_ = io(cl(t / 4.4)); c.at((-11 + 3 * z_, -27 + 2.5 * z_, 27 - 5 * z_), (0, .2, -.7), 34, focus=(0, -3., -1.5), fstop=4.)
        else: u = t - CUTS[2]; z_ = io(cl(u / 4.)); c.at((-3 - 4 * z_, -21 - 9 * z_, 19 + 11 * z_), (0, .1, -.9), 33 + 2 * z_, focus=(0, -2.5, -1.6), fstop=4.)
        return
    w = S["wire"].copy(); s = np.linspace(0, 1, len(w)); w[:, 2] += x * np.clip((s - .15) / .5, 0, 1)
    for i, p in enumerate(S["wo"].data.splines[0].points): p.co = (*w[i], 1)
    R = S["run"].copy(); nw = len(w); R[:nw] = w; R[nw:, 2] += x; ph = 0.                                # the charges go forth and back with the current: their way is the integral of it
    for b in SLOW:
        u = t - b
        if u > 0: ph += .030 * (1 - math.exp(-1.15 * u) * math.cos(TAU * 2.3 * u)) * min(1., u / .05)
    glow = min(1., sum(math.exp(-1.0 * (t - b)) for b in SLOW if t > b) + .12); D.materials["spark"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.0 + 3.6 * glow; m = len(R) - 1
    for o, a in S["sp"]: g = ((a + ph) % 1.) * m; i = int(g); p = R[i] + (R[min(i + 1, m)] - R[i]) * (g - i); o.location = (p[0], p[1] + OY - .02, p[2])
    u = t - CUTS[1]; z_ = io(cl(u / 5.)); c.at((-7.5 + 6 * z_, OY - 25 + 7 * z_, 5.5 - 4.5 * z_), (-1.3 + .5 * z_, OY, -4.0 - .9 * z_), 32, focus=(-1.6, OY + .2, -4.8), fstop=5.)
