"""Our own film: three parcels from three shops, one in red, one in yellow, one in green, each with its pile of coins on top. The scanner looks inside: three times the very same shoes. At the end the one with the smallest pile is pushed out to us. Unit cm, the belt is z = 0 and runs towards +x."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
DUR = 13.8; SPP = 38; SHUTTER = .4; S = {}; TAU = 2 * math.pi; BG = "#f2d9bd"; BX, BY, BZ = 33., 21., 12.; HX = 36.; CUTS = (0., 8.9); COINS = (26, 17, 7); COL = ("#e0483e", "#f5b324", "#2f9e6e")
TP = ((-95., .0, 1.0), (0., 0., 0.)); ST = (0.15, 2.65, 5.15)                                  # when each parcel comes into the picture
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def px(i, t):
    """x of parcel i on the belt: runs in, slows down in the scanner, runs out"""
    u = t - ST[i]; return -92. + keys(u, (0., 0.), (1.35, 74.), (2.55, 116.), (3.7, 230.)) if u > 0 else -92. + 60. * u
def shoe(W=900, H=560):
    """a pair of trainers in their box as a luggage scanner sees them"""
    im = np.zeros((H, W), "f4"); met = np.zeros((H, W), "f4")
    def add(pts, v, blur=1.5, m=False, flip=False, dy=0): q = Image.new("L", (W, H), 0); P = [((W - x if flip else x), (H - y + dy if flip else y)) for x, y in pts]; ImageDraw.Draw(q).polygon(P, fill=255); a = np.asarray(q.filter(ImageFilter.GaussianBlur(blur)), "f4") / 255 * v; (met if m else im).__iadd__(a)
    sp = lambda P, n=16: [(p[0], p[1]) for p in spline([(x, y, 0) for x, y in P] + [(*P[0], 0)], n)]
    S_ = 1.16; X_ = lambda P: [((x - 433) * S_ + 450, (y - 206) * S_ + 292) for x, y in P]; add0 = add; add = lambda P, v, blur=1.5, m=False, flip=False, dy=0: add0(X_(P), v, blur, m, flip, dy)
    for fl, dy in ((False, 0),):
        up = sp([(150, 205), (158, 120), (205, 92), (262, 104), (318, 142), (400, 166), (500, 180), (600, 184), (680, 194), (726, 224), (728, 264), (420, 262), (160, 262)]); sole = sp([(128, 262), (150, 252), (420, 258), (700, 258), (738, 250), (730, 282), (690, 304), (560, 312), (420, 306), (300, 312), (170, 308), (132, 292)]); add(up, .34, 2, flip=fl); add(sole, .42, 1.5, flip=fl); add(sp([(168, 250), (172, 196), (210, 186), (230, 214), (232, 250)]), .20, 3, flip=fl); add(sp([(610, 250), (640, 204), (700, 212), (718, 254)]), .18, 3, flip=fl); add(sp([(205, 98), (262, 106), (330, 146), (430, 172), (430, 180), (330, 158), (240, 128), (205, 112)]), .20, 2, flip=fl)
        for k in range(24): x = 160 + k * 22.5; add([(x, 272), (x + 13, 270), (x + 11, 296), (x + 2, 297)], -.14, 2, flip=fl)
        for k in range(6): x, y = 292 + k * 31, 133 + k * 7.5; add([(x + 7 * math.cos(a), y + 7 * math.sin(a)) for a in np.linspace(0, TAU, 14)], .9, .8, True, fl); add([(x - 3, y - 5), (x + 20, y - 24), (x + 25, y - 20), (x + 3, y + 2)], .25, 1.2, flip=fl)
        add(sp([(330, 268), (470, 266), (474, 274), (330, 277)]), .75, 1, True, fl)
    add = add0; add([(40, 40), (860, 40), (860, 520), (40, 520)], .07, 1); [add(P, .22, 1) for P in ([(40, 40), (860, 40), (860, 50), (40, 50)], [(40, 510), (860, 510), (860, 520), (40, 520)], [(40, 40), (50, 40), (50, 520), (40, 520)], [(850, 40), (860, 40), (860, 520), (850, 520)])]
    o = np.clip(im, 0, 1.2)[..., None]; m = np.clip(met, 0, 1)[..., None]; c = np.ones((H, W, 3)) * np.array([.97, .98, 1.]); org = np.array([.98, .58, .10]); c = c * np.exp(-o * (1 - org) * 3.0) * np.exp(-o * .25); c = c * (1 - m) + np.array([.08, .22, .62]) * m * .95 + c * m * .05; return Image.fromarray((np.clip(c, 0, 1) * 255).astype("u1"))
def monitor(t):
    W, H = 1040, 760; im = Image.new("RGB", (W, H), (238, 243, 250)); d = ImageDraw.Draw(im); f = S["xr"]; n = 0
    for i in range(3):
        x = px(i, t); q = cl((x + 20.) / 34.)
        if 0 < q and (i == 2 or px(i + 1, t) < -20): w_ = int(900 * q); im.paste(f.crop((900 - w_, 0, 900, 560)), (70 + 900 - w_, 24)); d.line([(70 + 900 - w_, 24), (70 + 900 - w_, 584)], fill=(20, 200, 150), width=6) if q < 1 else None
        if x > 16: n = i + 1
    th = S["xs"]
    for i in range(3):
        x0 = 120 + i * 290; d.rounded_rectangle([x0 - 6, 606, x0 + 226, 746], 14, fill=(255, 255, 255) if i < n else (222, 229, 240), outline=COL[i], width=7)
        if i < n: im.paste(th, (x0 + 8, 614))
        if i < n - 1 or (n == 3 and i < 2): [d.rounded_rectangle([x0 + 243, y, x0 + 279, y + 9], 4, fill=(20, 160, 120)) for y in (664, 682)]
    return np.asarray(im)
def put_image(img, a): img.pixels.foreach_set(np.concatenate([a[::-1].astype("f4") / 255., np.ones((*a.shape[:2], 1), "f4")], -1).ravel()); img.update()
def scene():
    rng = np.random.default_rng(5); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bg = hexc(BG); world("studio", .55, rot=1.1, tint=(1., .985, .96)); S["xr"] = shoe(); S["xs"] = S["xr"].resize((204, 126), Image.LANCZOS)
    fl = obj("floor", box(3000, 3000, 4), mat("floor", BG, .6, 0, Emission_Color=bg, Emission_Strength=.22)); fl.location = (0, 0, -78.); wl = obj("wall", box(3000, 4, 1600), mat("wall", (0, 0, 0), 1., 0, Specular_IOR_Level=0., Emission_Color=bg, Emission_Strength=.93)); wl.location = (0, 420, 400); wl.visible_glossy = False
    # belt with its frame and rollers
    be = mat("belt", (.030, .031, .034), .62); n, l, b = nodes(be); c = N(n, "TexCoord"); mp = S["bm"] = N(n, "Mapping"); mp.inputs["Scale"].default_value = (.55, .55, 1); l.new(c.outputs["Object"], mp.inputs[0]); ch = N(n, "TexWave", bands_direction="DIAGONAL"); ch.inputs["Scale"].default_value = 1.1; l.new(mp.outputs[0], ch.inputs[0]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .45; B.inputs["Distance"].default_value = .12; l.new(ch.outputs[1], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); o = obj("belt", box(620, 50, 1.0, .1, 2), be); o.location = (110, 0, -.5); alu = mat("alu", (.66, .68, .71), .28, 1.); cr = mat("cream", (.84, .82, .76), .32, 0, Coat_Weight=.4, Coat_Roughness=.1)
    for s in (-1, 1): o = obj("rail", box(620, 3.2, 9, .5, 4), alu, 40); o.location = (110, s * 27.2, -3.); S.setdefault("rail", []).append(o)
    for x in (-150, -60, 60, 150, 260):
        for s in (-1, 1): o = obj("leg", box(5, 4, 72, .6, 3), cr, 40); o.location = (x, s * 24, -42)
    # the scanner: a rounded tunnel, name and lamp on its side, rubber curtains
    tl = mat("teal", "#137f78", .22, 0, Coat_Weight=.8, Coat_Roughness=.06); hs = obj("house", prism(rrect(80, 62, 7, 12), -9, 50, "house", 1.6, 5), tl, 40); ho = obj("h", box(200, 49, 42, .5, 3)); ho.location = (0, 0, 20.6); mods(hs, ("BOOLEAN", {"object": ho, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(ho); inn = obj("inner", box(HX * 2 - 2, .6, 41), mat("dark", (.02, .022, .025), .7)); inn.location = (0, 24.6, 20); inn2 = obj("inner", box(HX * 2 - 2, .6, 41), D.materials["dark"]); inn2.location = (0, -24.6, 20); tp = obj("top", box(HX * 2 - 2, 49, .6), D.materials["dark"]); tp.location = (0, 0, 41.3); pn = obj("panel", prism(rrect(68, 42, 3.5, 10), 0, .8, "panel", .25, 3), cr, 40); pn.rotation_euler = (math.pi / 2, 0, 0); pn.location = (0, -30.9, 23.5); decal("logo", lambda u, v: ((u - .5) * 46, 0 * u - 31.78, 27.5 + (v - .5) * 46 / 3.94), hexc("#16302e"), .3, 0, 80, 20); S["lamps"] = []
    for i, c_ in enumerate(COL): m = mat(f"lamp{i}", tuple(.25 * q for q in hexc(c_)), .15, 0, Coat_Weight=1., Emission_Color=hexc(c_), Emission_Strength=0.); o = obj("lamp", lathe([(0, 0), (2.5, 0), (2.5, .5), (2.1, 1.2), (1.2, 1.6), (0, 1.75)], 50), m, 60); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (-12 + 12 * i, -31.7, 11.); r_ = obj("lr", lathe([(2.5, 0), (3.2, 0), (3.2, .6), (2.5, .6)], 60), alu, 40); r_.rotation_euler = (math.pi / 2, 0, 0); r_.location = o.location; S["lamps"].append(m)
    rb = mat("rubberc", (.05, .052, .058), .55); S["cur"] = []
    for s in (-1, 1):
        for j in range(10):
            g = grid(4, 24, "strip"); o = obj("strip", g, rb); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .35; S["cur"].append((o, s * (HX + 2.6), -22.2 + j * 4.94, rng.uniform(-.05, .05), rng.uniform(0, 6)))
    S["beam"] = obj("beam", box(.35, 48, 40), mat("beamm", (0, 0, 0), 1., 0, Specular_IOR_Level=0., Emission_Color=(.1, 1., .7), Emission_Strength=1.2, Alpha=.25)); S["beam"].location = (16.5, 0, 20.5)
    # the monitor on its arm
    M = link(D.objects.new("mon", None)); M.location = (0, 4, 92); M.rotation_euler = (math.radians(-6), 0, math.radians(-34)); E = lambda o: (setattr(o, "parent", M), o)[-1]; o = E(obj("mcase", prism(rrect(82, 61, 4, 12), 0, 5, "mcase", 1., 4), cr, 40)); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 2.5, 0); im = S["img"] = D.images.new("mon", 1040, 760); sm = mat("mscr", (.01, .01, .012), .12, 0, Coat_Weight=.6, Coat_Roughness=.05); n, l, b = nodes(sm); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; ti = N(n, "TexImage"); ti.image = im; l.new(uv.outputs[0], ti.inputs[0]); l.new(ti.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .95; g = grid(2, 2, "scr"); setv(g, np.array([(-37.4, -2.58, -27.3), (37.4, -2.58, -27.3), (-37.4, -2.58, 27.3), (37.4, -2.58, 27.3)])); E(obj("scr", g, sm)); obj("post", lathe([(0, 48), (3.2, 48), (3.2, 50), (2.2, 51), (2.2, 66), (0, 66)], 50), alu, 40)
    # parcels: cardboard in the colour of its shop, lid, tape, coins on top
    S["par"] = []; gold = mat("gold", (.90, .58, .17), .32, .55, Coat_Weight=.3); rim = mat("silver", (.70, .71, .73), .30, .55, Coat_Weight=.3); cb = lathe([(0, 0), (2.5, 0), (2.5, .74), (0, .74)], 60); cb.materials.append(gold); cr_ = lathe([(2.45, .0), (3.5, .0), (3.6, .08), (3.6, .72), (3.5, .80), (2.45, .80)], 72); cr_.materials.append(rim)
    for i in range(3):
        G = link(D.objects.new("parcel", None)); m = mat(f"card{i}", COL[i], .62, 0, Sheen_Weight=.15); P = lambda o: (setattr(o, "parent", G), o)[-1]; o = P(obj("bx", box(BX, BY, BZ - 3.4, .35, 3), m, 40)); o.location = (0, 0, (BZ - 3.4) / 2); o = P(obj("lid", box(BX + .9, BY + .9, 3.9, .45, 4), m, 40)); o.location = (0, 0, BZ - 1.95); lb = P(obj("label", box(9.5, .1, 4.8, .02, 1), mat("lab", (.86, .85, .80), .6))); lb.location = (-8, -BY / 2 - .06, 4.2); [(lambda q: setattr(q, "location", (-11.6 + .62 * j, -BY / 2 - .13, 4.2)))(P(obj("bar", box(.18 + .16 * (j * 7 % 3), .05, 3.2), D.materials["dark"]))) for j in range(13)]; R_ = np.random.default_rng(i)
        for j in range(COINS[i]): z = BZ + .03 + j * .81; dx, dy = R_.normal(0, .10, 2); [(lambda q: (setattr(q, "location", (5. + dx, 1. + dy, z)), setattr(q, "rotation_euler", (0, 0, R_.uniform(0, 6)))))(P(obj("coin", me_, None, 40))) for me_ in (cb, cr_)]
        S["par"].append(G)
    # the pusher behind the belt further on, and a short slide to us
    pu = S["push"] = link(D.objects.new("push", None)); o = obj("plate", box(30, 2.4, 11, .5, 4), tl, 40); o.parent = pu; o.location = (0, 0, 6.2); o = obj("rod", lathe([(0, 0), (1.5, 0), (1.5, 46), (0, 46)], 40), alu, 40); o.rotation_euler = (-math.pi / 2, 0, 0); o.location = (0, 1, 6.); o.parent = pu; cy = obj("cyl", lathe([(0, 0), (4.4, 0), (4.6, .4), (4.6, 29), (4.2, 29.5), (0, 29.5)], 60), cr, 40); cy.rotation_euler = (-math.pi / 2, 0, 0); cy.location = (160, 39, 6.); base = obj("base", box(16, 22, 9, .8, 4), cr, 40); base.location = (160, 54, -2)
    sd = obj("slide", prism([(0, 0), (-26, -11), (-54, -12), (-54, -13.5), (-26, -12.6), (0, -1.6)], -21, 21, "slide", .2, 2), alu, 40); sd.data.transform(Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))); sd.data.flip_normals(); sd.location = (160, -25.6, .4); S["cam"] = Cam(32)
    area((-150, -190, 210), (0, 0, 20), 110, 520000, (1., .98, .95)); area((210, -170, 110), (60, 0, 20), 90, 260000, (.95, .97, 1.)); area((60, 160, 220), (60, 0, 20), 110, 200000, (1., .97, .93))
def frame(t):
    w = math.sin; k = 0 if t < CUTS[1] else 1; put_image(S["img"], monitor(t)); S["bm"].inputs["Location"].default_value = (-.55 * 44. * t * (1 if k == 0 else 0), 0, 0)
    for i, G in enumerate(S["par"]):
        if k == 0: G.location = (px(i, t), 0, .02 + .05 * w(t * 31 + i)); G.rotation_euler = (0, 0, .02 * w(i * 2.2))
        else:
            # in front of the pusher: two pass, the third one stops and is pushed out
            u = t - 8.9; x = (184., 142., 98.)[i] + (keys(u, (0., 0.), (1.15, 62.)) if i == 2 else 54. * u); G.location = (x if i < 2 else x, 0, .02)
            if i == 2: p = float(ss((u - 1.4) / .75)) * 34 + 0.; q = max(0., u - 1.97); y = -p - min(33., 62 * q - 15 * q * q if q < 2.07 else 64) * (q > 0); fall = float(np.interp(-y - 25.6, [-12, 0, 26, 54], [0, 0, 11, 12])); tl = math.radians(23) * float(ss((-y - 20) / 12)) * (1 - float(ss((-y - 46) / 12))); G.location = (x, y, .02 - max(0, fall - .0)); G.rotation_euler = (tl, 0, .05 * float(ss((u - 2.) / .8)))
    S["push"].location = (160, 24.5 - 23.6 * float(ss((t - 8.9 - 1.4) / .75)) * (1 - float(ss((t - 8.9 - 2.5) / .8))) - 11.6, 0)
    X = [px(i, t) for i in range(3)]; S["beam"].hide_render = not any(-1 < x + BX / 2 - 0. and x - BX / 2 < 33 for x in X)
    for i, m in enumerate(S["lamps"]): nodes(m)[2].inputs["Emission Strength"].default_value = 4. * float(ss((X[i] + 20) / 12)) * (1 if X[i] < 60 else .45) if k == 0 else 1.
    for o, xo, y, r, ph in S["cur"]:
        a = 0.
        for i, x in enumerate(X if k == 0 else []):
            f = x + BX / 2 - xo; d = f - BX                                               # front and back edge of the parcel against the curtain
            if f > 0: a = max(a, 1.02 * float(ss(f / 9.))) if d < 0 else a + 1.02 * math.exp(-d / 13.) * math.cos(d / 5.2 + ph * .12)
        v = np.linspace(0, 1, 24); L = 38.; an = a * (1 - .35 * v) + .05 * r; xs, zs = np.cumsum(np.sin(an)) * L / 23, -np.cumsum(np.cos(an)) * L / 23; u = np.linspace(-2.2, 2.2, 4); setv(o.data, np.stack([np.repeat(xo + xs, 4), np.tile(y + u, 24), np.repeat(40.5 + zs, 4)], -1))
    if k == 0: u = t / 8.9; S["cam"].at((-228 + 26 * u, -232 + 4 * u, 150 - 10 * u), (-10 + 4 * u, 0, 43), 37, focus=(-36, -20, 30), fstop=8.)
    else: u = io(seg(t, 8.9, 13.0)); S["cam"].at((96 + 26 * u, -250 + 34 * u, 132 - 22 * u), (158 + 3 * u, -16 - 36 * u, 8 - 9 * u), 33, focus=(160, -40, 5), fstop=8.)
