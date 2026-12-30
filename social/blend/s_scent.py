"""Still: three equal flacons, the amber layer at the bottom is the share of fragrance oils: eau de cologne, eau de toilette, eau de parfum. Unit: centimetres, z up."""
from kit import *
import numpy as np
from s_perfume import clear
DUR = 1; SPP = 220; SIZE = (1080, 1350); S = {}; BG = "#cbb8f2"; X = (-4.35, 0., 4.35); PART = (.035, .10, .175); H0, H1 = .62, 5.25
def sq(prof, m, name="b", n=192, closed=True):
    """a profile (r, z) turned round z, but the wide part has a soft square plan"""
    p = np.array(prof, float); k = len(p); a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = []
    for r, z in p:
        e = np.interp(r, (.95, 1.45), (1., .30)); c, s = np.cos(a), np.sin(a); V.append(np.stack([r * np.sign(c) * np.abs(c) ** e * np.interp(r, (.9, 1.5), (1, .96)), r * np.sign(s) * np.abs(s) ** e * np.interp(r, (.9, 1.5), (1, .72)), np.full(n, z)], -1))
    V = np.concatenate(V); q = k if closed else k - 1; F = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % k) * n + (j + 1) % n, ((i + 1) % k) * n + j) for i in range(q) for j in range(n)]
    o = fast(V, F, name, m); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); shade(o, 50); return o
def arc(r, z, rr, a, b, k=8): return [(r + rr * math.cos(x), z + rr * math.sin(x)) for x in np.linspace(math.radians(a), math.radians(b), k)]
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bpy.context.scene.cycles.transmission_bounces = 16; bpy.context.scene.cycles.max_bounces = 18; world("studio", .55, rot=2.3, tint=(1., .98, .99), bg=hexc(BG))
    gl = clear("glass", (.985, .985, 1.), .0, 1.48, (.95, .94, .98)); al = clear("alcohol", (.985, .97, 1.), .0, 1.35, (.97, .95, .98)); oil = clear("oil", (1., .46, .08), .0, 1.45, (1., .74, .45)); b = oil.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*hexc("#ff8414"), 1); b.inputs["Emission Strength"].default_value = .30; b.inputs["Transmission Weight"].default_value = .86
    gold = grime(mat("gold", (.95, .72, .42), .15, 1.), 5., .03); cap = mat("cap", "#3b1c63", .09, 0, Coat_Weight=1., Coat_Roughness=.03); tube_ = clear("tube", (1, 1, 1), .02, 1.42, (.97, .97, .97))
    for x, p in zip(X, PART):
        P = []
        P.append(sq([(.001, 0)] + arc(1.62, .22, .22, -90, 0) + arc(1.62, 5.55, .22, 0, 80) + [(1.0, 5.98), (.72, 6.02), (.70, 6.62), (.52, 6.62), (.52, 5.86), (.95, 5.72)] + arc(1.42, 5.36, .16, 80, 0) + arc(1.42, H0 + .16, .16, 0, -90) + [(.001, H0)], gl, "glass"))
        zt = H0 + (H1 - H0) * p; e = .012; rr = 1.58 - e
        P.append(sq([(.001, H0 + e)] + arc(1.42, H0 + .16, .16 - e, -90, 0)[:: 1 if zt > H0 + .18 else 1] + [(rr, max(zt, H0 + .17)), (.001, max(zt, H0 + .17))], oil, "oil") if zt > H0 + .17 else sq([(.001, H0 + e), (1.42, H0 + e), (1.50, H0 + .05), (1.55, zt), (.001, zt)], oil, "oil"))
        P.append(sq([(.001, zt + .004), (rr if zt > H0 + .17 else 1.55, zt + .004), (rr, max(zt + .02, H0 + .2)), (rr, H1), (1.52, H1 + .02), (.001, H1)], al, "alcohol"))
        t = lathe([(.075, H0 + .06), (.10, H0 + .06), (.10, 6.2), (.075, 6.2)], 32); o = obj("tube", t, tube_, 60); P.append(o)
        P.append(obj("ring", lathe([(.74, 6.03), (.98, 6.03), (1.02, 6.07), (1.02, 6.42), (.98, 6.46), (.74, 6.46)], 96), gold, 40)); P.append(obj("cap", lathe([(0, 6.47)] + [(.98, 6.47), (1.03, 6.52)] + arc(.93, 8.35, .10, 0, 90) + [(0, 8.45)], 128), cap, 40))
        for q in P: q.location = (x, 0, 0); q.rotation_mode = "XYZ"
    back = mat("back", BG, .85, 0, Emission_Color=hexc(BG), Emission_Strength=.36); pf = [(-90, 0), (12, 0)] + [(12 + 30 * math.sin(a), 30 - 30 * math.cos(a)) for a in np.linspace(.08, math.pi / 2, 24)] + [(42, 150)]
    def sweep(bm):
        A, B = [[bm.verts.new((x, y, z)) for y, z in pf] for x in (-150, 150)]
        for i in range(len(pf) - 1): bm.faces.new((A[i], B[i], B[i + 1], A[i + 1]))
    shade(obj("back", bm_mesh("back", sweep), back), 60); area((-13, -10, 15), (0, 0, 3.5), 7, 2600, (1, .97, .94)); area((17, 3, 7), (0, 0, 3.5), 4, 1900, (.94, .97, 1), 12); area((-4, 13, 13), (0, 0, 4), 9, 3400, (1, .96, .92)); area((8, 12, 5), (1, 0, 2), 7, 1500, (1, .98, .96)); S["cam"] = Cam(24)
def frame(t): S["cam"].at((1.6, -40, 9.2), (.0, 0, 4.9), 24, focus=(0, -.9, 3.5), fstop=5.6)
def marks(): return where([(x, -1.1, H0 + (H1 - H0) * p * .5) for x, p in zip(X, PART)] + [(x, 0, 8.45) for x in X])
