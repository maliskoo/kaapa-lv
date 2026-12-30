"""Still for riepas.html: a whole wheel seen straight from the side. The size on the sidewall is drawn by the page, so the ring where it goes stays empty. Unit: centimetres, axle = y, front = -y."""
from kit import *
from s_tyre import slab, tread, yof, LEN, RAD, S as TS
import numpy as np
DUR = 1; SPP = 40; SIZE = (1300, 1300); S = {}
C = Matrix.Translation((0, 0, RAD))
def lathe_y(prof, n=360):                                         # [(r, y)..] turned round the axle
    me = lathe([(r, y) for r, y in prof], n); me.transform(C @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); me.flip_normals(); return me
def fan(pts, y0, y1, rot=0., bevel=0., name="cut"):               # outline in the wheel's plane [(x, up)..], pulled along the axle
    me = prism(pts, y0, y1, name, bevel, 4); me.transform(C @ Matrix.Rotation(rot, 4, "Y") @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); me.flip_normals(); return me
def rnd(P, r):                                                    # rounded corners
    from shapely.geometry import Polygon
    q = Polygon(P).buffer(0).buffer(-r, quad_segs=10).buffer(r, quad_segs=10); return [(float(x), float(y)) for x, y in list(q.exterior.coords)[:-1]]
def turned(m, lo=.15, hi=.26, bump=.12):                          # fine rings left by the lathe
    n, l, b = nodes(m); c = N(n, "NewGeometry"); v = N(n, "VectorMath", operation="SUBTRACT"); v.inputs[1].default_value = (0, 0, RAD); l.new(c.outputs["Position"], v.inputs[0]); f = N(n, "VectorMath", operation="MULTIPLY"); f.inputs[1].default_value = (1, 0, 1); l.new(v.outputs[0], f.inputs[0]); L = N(n, "VectorMath", operation="LENGTH"); l.new(f.outputs[0], L.inputs[0]); w = N(n, "TexNoise"); w.noise_dimensions = "1D"; w.inputs["Scale"].default_value = 9.; w.inputs["Detail"].default_value = 5.; l.new(L.outputs["Value"], w.inputs["W"])
    r = N(n, "MapRange"); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = lo; r.inputs[4].default_value = hi; l.new(w.outputs[0], r.inputs[0]); l.new(r.outputs[0], b.inputs["Roughness"])
    if bump: B = N(n, "Bump"); B.inputs["Strength"].default_value = bump; B.inputs["Distance"].default_value = .01; l.new(w.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    return m
def scene():
    world("studio", .55, rot=2.6, tint=(1., .99, .97)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    rub = grime(mat("rubber", (.020, .020, .021), .54), .9, .08, .12)
    TS["ta"], TS["tb"] = yof(-9.0), yof(9.0)
    slab(0, 360, TS["ta"], TS["tb"], .34, 1.28, rub, 3400, 260, "tread", tread)
    e = lambda A: np.minimum(A, LEN - A)
    side = lambda T, A: .62 + .06 * np.exp(-((e(A) - 2.7) / .09) ** 2) + .05 * np.exp(-((e(A) - 7.3) / .09) ** 2) + .035 * (np.sin(np.radians(T) * 420) > 0) * (np.abs(e(A) - 8.0) < .42)
    slab(0, 360, .0, TS["ta"] + .3, .12, .62, rub, 5200, 200, "side", side)
    # rim: turned lip and barrel, a face with five pairs of spokes. Faces that look at you are bare metal, everything cut into it is painted dark
    face = mat("face", (.78, .79, .81), .24, 1.); n, l, b = nodes(face); g = N(n, "NewGeometry"); sx = N(n, "SeparateXYZ"); l.new(g.outputs["Normal"], sx.inputs[0]); k = N(n, "MapRange"); k.inputs[1].default_value = -.52; k.inputs[2].default_value = -.70; l.new(sx.outputs[1], k.inputs[0])
    mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.018, .019, .021, 1); mx.inputs[7].default_value = (.80, .81, .83, 1); l.new(k.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"]); l.new(k.outputs[0], b.inputs["Metallic"])
    turned(face); b.inputs["Coat Weight"].default_value = .5; b.inputs["Coat Roughness"].default_value = .06
    dark = grime(mat("dark", (.020, .021, .023), .34, .3, Coat_Weight=.4), 2., .05)
    obj("lip", lathe_y([(20.2, -8.0), (20.75, -8.75), (21.35, -9.05), (21.75, -8.9), (21.8, -8.2), (21.1, -7.6), (20.6, -5.2), (19.6, -3.5), (19.3, 7.4), (18.9, 7.4), (19.0, -3.6), (19.7, -5.6), (20.0, -7.6), (20.2, -8.0)]), face, 40)
    disc = obj("spokes", lathe_y([(0, -4.6), (3.6, -4.6), (6.0, -4.9), (10, -5.9), (15, -7.1), (18.4, -7.75), (19.9, -7.9), (19.9, -5.6), (16, -4.9), (10, -3.4), (5, -2.0), (0, -1.8)], 360), face)
    pol = lambda r, d: (r * math.sin(math.radians(d)), r * math.cos(math.radians(d)))
    for i in range(5):
        for P, r_ in ((rnd([pol(7.0, -13)] + [pol(18.8, q) for q in np.linspace(-26, 26, 41)] + [pol(7.0, 13)], .9), 0.), (rnd([pol(8.6, -2.2)] + [pol(18.8, q) for q in np.linspace(-4.8, 4.8, 13)] + [pol(8.6, 2.2)], .26), 36.)):
            c = obj("c", fan(P, -14, 6, math.radians(72 * i + r_))); mods(disc, ("BOOLEAN", {"object": c, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(c)
        x, z = pol(5.1, 72 * i); c = obj("c", fan([(x + 1.0 * math.cos(q), z + 1.0 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 40, endpoint=False)], -14, -3.4)); mods(disc, ("BOOLEAN", {"object": c, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(c)
        obj("nut", fan([(x + .72 * math.cos(q), z + .72 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 6, endpoint=False)], -4.5, -3.2, 0, .10), mat("nut", (.62, .63, .65), .3, 1.), 40)
    for q in disc.data.polygons: q.use_smooth = False
    bv = N(n, "Bevel"); bv.samples = 8; bv.inputs["Radius"].default_value = .16; bm_ = next(x for x in n if x.type == "BUMP"); l.new(bv.outputs[0], bm_.inputs["Normal"])        # soft edges by light only
    obj("cap", lathe_y([(0, -5.35), (1.9, -5.3), (2.55, -5.1), (2.7, -4.7), (2.7, -4.2), (0, -4.2)], 120), mat("cap", "#ffb400", .28, 0, Coat_Weight=.8), 40)
    # brake disc and a yellow caliper behind the spokes
    obj("rotor", lathe_y([(6.5, -.6), (15.0, -.6), (15.0, 1.2), (6.5, 1.2), (6.5, -.6)], 260), turned(mat("rotor", (.42, .43, .45), .34, 1.), .28, .46, .5), 40); obj("hat", lathe_y([(0, -1.6), (6.9, -1.6), (7.1, -.5), (0, -.5)], 160), dark, 40)
    cal = [pol(r, d) for r, d in [(16.6, q) for q in np.linspace(-124, -72, 18)] + [(10.2, q) for q in np.linspace(-72, -124, 18)]]; o = obj("caliper", fan(cal, -3.0, 2.0, 0, .5), mat("cal", "#ffb400", .34, 0, Coat_Weight=.7), 40)
    obj("well", lathe_y([(0, 7.0), (19.2, 7.0), (19.2, 7.6), (0, 7.6)], 120), mat("well", (.006, .006, .007), .9))
    area((-55, -95, 95), (0, 0, RAD), 60, 62000, (1, .97, .93)); area((85, -85, 30), (0, 0, RAD), 55, 17000, (.90, .95, 1)); area((0, -70, 150), (0, 0, RAD), 40, 26000, (1, 1, 1)); area((-70, -240, RAD + 90), (0, 0, RAD), 150, 90000, (1, .99, .97)); area((-30, -200, RAD - 150), (0, 0, RAD), 130, 62000, (1, .96, .90)); S["cam"] = Cam(20)
def frame(t):
    d = 260.; S["cam"].at((0, -d, RAD), (0, 0, RAD), math.degrees(2 * math.atan(32.9 / (d - 5))), up="Y", upv=(0, 0, 1))
def marks():                                                      # where the tyre's edge and the rim's edge land in the picture
    return where([(32.4, 0, RAD), (0, 0, RAD), (21.8, -8.9, RAD), (28.0, -9.9, RAD)])
