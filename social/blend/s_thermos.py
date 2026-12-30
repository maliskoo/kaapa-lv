"""Still: a vacuum flask with a wedge sawn out: two steel walls, nothing between them, tea inside. Unit: centimetres, z up."""
from kit import *
import numpy as np
DUR = 1; SPP = 90; SIZE = (1080, 1350); S = {}; A0, A1 = math.radians(-22), math.radians(-22 + 248)        # the part that is left; the opening looks at the camera
def wedge(prof, m, cut, name="w", n=150, a0=A0, a1=A1, bev=0.):
    """closed profile (r, z) turned from a0 to a1, the sawn faces in their own colour"""
    def f(b):
        R = [[b.verts.new((r * math.cos(a), r * math.sin(a), z)) for r, z in prof] for a in np.linspace(a0, a1, n + 1)]; k = len(prof)
        for A, B in zip(R, R[1:]):
            for i in range(k):
                j = (i + 1) % k
                if prof[i][0] < 1e-6 and prof[j][0] < 1e-6: continue
                vs = [A[i], A[j], B[j], B[i]]; vs = [v for q, v in enumerate(vs) if v not in vs[:q]]
                try: b.faces.new(vs)
                except ValueError: pass
        c1 = b.faces.new(R[0]); c2 = b.faces.new(R[-1][::-1]); c1.material_index = c2.material_index = 1; bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.triangulate(b, faces=[x for x in b.faces if len(x.verts) > 4]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bm_mesh(name, f); me.materials.append(m); me.materials.append(cut); o = obj(name, me); shade(o, 40)
    for p in o.data.polygons:
        if p.material_index == 1: p.use_smooth = False
    return o
def off(P, d):                               # a wall of thickness d along an open profile
    P = [np.array(p, float) for p in P]; N_ = []
    for i in range(len(P)): t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t); N_.append(np.array([t[1], -t[0]]))
    return [tuple(p) for p in P] + [tuple(p - n * d) for p, n in list(zip(P, N_))[::-1]]
def scene():
    world("studio", .62, rot=1.9, tint=(1., .99, .97)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    paint = mat("paint", "#0e6b57", .46, 0, Coat_Weight=.25, Coat_Roughness=.2); n, l, b = nodes(paint); c = N(n, "TexCoord"); v = N(n, "TexNoise"); v.inputs["Scale"].default_value = 28; l.new(c.outputs["Object"], v.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .10; B.inputs["Distance"].default_value = .02; l.new(v.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    st = mat("steel", (.70, .72, .75), .26, .8); stc = mat("steelcut", (.86, .88, .91), .4, .3); cop = mat("copper", (1., .52, .27), .24, .6, Emission_Color=(1., .42, .18), Emission_Strength=.22); copc = mat("copc", (1., .50, .24), .4, .1); blk = mat("plastic", "#1c1f24", .45); blkc = mat("plasticc", "#3b414b", .6); foam = mat("foam", "#f5eee0", .9); n, l, b = nodes(foam); c = N(n, "TexCoord"); v = N(n, "TexVoronoi"); v.inputs["Scale"].default_value = 5; l.new(c.outputs["Object"], v.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .5; B.inputs["Distance"].default_value = .08; l.new(v.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    sil = mat("sil", "#ff5a36", .5, 0, Subsurface_Weight=.2); tea = mat("tea", "#9a3b0a", .06, 0, Coat_Weight=1., Coat_Roughness=.01, Subsurface_Weight=.45, Subsurface_Radius=(1., .35, .1), Subsurface_Scale=1.2); tc = mat("teac", "#ad4610", .10, 0, Coat_Weight=.9, Coat_Roughness=.02, Subsurface_Weight=.6, Subsurface_Radius=(1., .4, .12), Subsurface_Scale=1.5)
    def rnd(cx, cz, r, a, b_, k=8): return [(cx + r * math.cos(q), cz + r * math.sin(q)) for q in np.linspace(math.radians(a), math.radians(b_), k)]
    # outer wall (painted), from the middle of the bottom up to the mouth
    outer = [(0, .55), (2.4, .55), (2.9, .2)] + rnd(4.15, .75, .75, -90, 0) + [(4.9, 3), (4.9, 10), (4.9, 17.2)] + rnd(3.1, 17.2, 1.8, 0, 66) + [(3.22, 19.3), (2.95, 19.9), (2.92, 21.4), (2.80, 21.62)]
    inner = [(0, 1.75), (2.2, 1.75)] + rnd(2.55, 2.75, 1.0, -80, 0) + [(3.55, 8), (3.55, 14), (3.55, 16.9)] + rnd(2.45, 16.9, 1.1, 0, 58) + [(2.62, 18.6), (2.52, 19.4), (2.52, 21.4), (2.80, 21.62)]
    wedge(off(outer, .05), paint, stc, "outer"); wedge(off([(max(0, r - .05) if r > .01 else 0, z + (.05 if z < .7 else 0)) for r, z in outer], .13), st, stc, "outer2"); wedge(off(inner, .15), st, stc, "inner"); cp = [(r + (.02 if r > .01 else 0), z - .015) for r, z in inner[:-3]]; wedge(off(cp, -.10), cop, copc, "foil")
    # bright metal ring at the foot and the mouth
    wedge([(4.92, .72), (5.0, .76), (5.0, 1.6), (4.92, 1.64)], st, stc, "ringb")
    # tea up to the shoulder
    lv = 14.6; T = [(0, 1.92), (2.2, 1.92)] + [(r - .16, z + .06) for r, z in rnd(2.55, 2.75, 1.0, -80, 0)] + [(3.39, 8), (3.39, lv - .10), (3.33, lv - .04), (3.2, lv - .06), (0, lv - .06)]; wedge(T, tea, tc, "tea")
    # stopper with foam inside, sealing ring, cup on top
    Z = 19.1; stop = [(0, Z), (2.05, Z), (2.2, Z + .12), (2.25, Z + 2.3), (2.72, Z + 2.62), (2.76, Z + 3.3), (2.55, Z + 3.5), (0, Z + 3.5)]; wedge(stop, blk, blkc, "stopper"); hollow = [(0, Z + .35), (1.75, Z + .35), (1.85, Z + .45), (1.88, Z + 2.5), (2.2, Z + 2.8), (2.2, Z + 3.1), (0, Z + 3.1)]
    e = .012
    for a, s in ((A0, -1), (A1, 1)): me = prism(hollow, 0, .004, "ff", 0); me.transform(Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "X")); o = obj("ff", me, foam); n_ = Vector((-math.sin(a), math.cos(a), 0)) * (e * s); o.location = n_
    for z in (Z + .75, Z + 1.35): P = [(2.36 + .16 * math.cos(q), z + .16 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 16, endpoint=False)]; wedge(P, sil, sil, "seal")
    C = 20.1; cup = [(3.1, C), (3.6, C + .02), (4.1, C + .5), (4.16, C + 1.2), (4.08, C + 5.6)] + rnd(3.38, C + 5.6, .7, 0, 85) + [(0, C + 6.35)]; wedge(off(cup, .16), paint, stc, "cup"); cin = [(r - .34 if r > .3 else 0, z - (.32 if i > 4 else 0) + (.0)) for i, (r, z) in enumerate(cup[1:])]; wedge(off(cin, .10), st, stc, "cupin")
    f = obj("floor", box(300, 300, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = -.05; f.is_shadow_catcher = True
    area((-26, -20, 34), (0, 0, 13), 16, 7600, (1, .97, .93)); area((20, -40, 20), (0, 0, 12), 18, 5200, (.95, .97, 1)); area((6, 30, 30), (0, 0, 14), 16, 3600, (1, 1, 1)); S["cam"] = Cam(26)
def frame(t): S["cam"].at((4.5, -62, 24), (0, 0, 14.4), 31.5, focus=(0, -3, 13), fstop=4.)
def marks(): return where([(4.5, 0, 10), (4.0, 0, 9), (3.55, 0, 9), (0, 0, 8), (2.4, 0, 19.9), (0, 0, 21)])
