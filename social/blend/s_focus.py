"""How a phone's camera gets a sharp picture: on the screen the tree is sharp and the mug is not. Inside the camera, cut in half, a ring of copper wire between four magnets lifts the lenses a hair; the rays of two points meet on the sensor instead of behind it. Then the mug is sharp, and the picture is taken. Phone in mm; the camera module (10 : 1, unit .1 mm x 10 = 1) stands at OFF with its axis upright, light from above."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw
DUR = 13.8; SPP = 36; SHUTTER = .35; S = {}; CUTS = (0., 2.9, 10.2, 13.8); BG = "#8f9df0"; SW, SH = 67., 145.; OFF = np.array([2000., 0., 0.]); TAU = 2 * math.pi
DIR = os.path.join(HERE, "..", "data"); XS = (0, .125, .25, .375, .5, .625, .75, .82, .9, .96, 1.0, 1.1, 1.25); _pic = {}
def photo(x):
    """the view at focus x, mixed from the two nearest pictures"""
    for q in XS:
        if q not in _pic: _pic[q] = np.asarray(Image.open(f"{DIR}/focus-{q}.jpg").convert("RGB"), "f4")
    x = cl(x, 0, XS[-1]); i = max(k for k, q in enumerate(XS) if q <= x + 1e-9); i = min(i, len(XS) - 2); f = (x - XS[i]) / (XS[i + 1] - XS[i]); return _pic[XS[i]] * (1 - f) + _pic[XS[i + 1]] * f
# what the focus does over the whole film: first the tree, a try, too far, back, sharp
FOC = lambda t: keys(t, (.9, 0.), (1.25, .30), (1.6, .30), (2.0, .04), (4.55, .04), (4.95, .42), (5.45, .42), (5.95, 1.25), (6.5, 1.25), (7.15, 1.0))
def screen(t):
    W, H = 670, 1450; im = Image.new("RGB", (W, H), (0, 0, 0)); ph = Image.fromarray(photo(FOC(t)).clip(0, 255).astype("u1")); ph = ph.resize((W, 1005), Image.LANCZOS); y0 = 150; fl = math.exp(-((t - 12.02) / .05) ** 2) if t < 12.02 else math.exp(-(t - 12.02) * 9)
    if t > 10 and fl > .01: ph = Image.blend(ph, Image.new("RGB", ph.size, (0, 0, 0)), min(1, fl))
    im.paste(ph, (0, y0)); k = 3; ov = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); w = (255, 255, 255, 255)
    # the focus square on the mug: breathes while it looks, turns yellow when it is found
    ok = seg(t, 11.0, 11.2); cx, cy = 304, y0 + 592; a = 165 + (10 * math.sin(t * 9) if ok == 0 else 0) - 12 * ok; col = tuple(int(lerp(p, q, ok)) for p, q in zip((255, 255, 255), (255, 205, 40))) + (255,); L = 46; th = 6; on = seg(t, .62, .74); a += 70 * (1 - out(seg(t, .62, .95))); col = (*col[:3], int(255 * on)); rp = seg(t, .55, 1.0)
    if 0 < rp < 1: R_ = (30 + 60 * out(rp)) * k; d.ellipse([cx * k - R_, cy * k - R_, cx * k + R_, cy * k + R_], fill=(255, 255, 255, int(150 * (1 - rp))))
    for sx in (-1, 1):
        for sy in (-1, 1): x, y = cx + sx * a, cy + sy * a; d.line([(x * k - sx * L * k, y * k), (x * k, y * k), (x * k, y * k - sy * L * k)], fill=col, width=th * k, joint="curve")
    yb = 1295; pr = 1 - .13 * math.exp(-((t - 11.98) / .09) ** 2); d.ellipse([(335 - 62) * k, (yb - 62) * k, (335 + 62) * k, (yb + 62) * k], outline=w, width=8 * k); r = 49 * pr; d.ellipse([(335 - r) * k, (yb - r) * k, (335 + r) * k, (yb + r) * k], fill=w)
    d.rounded_rectangle([95 * k, (yb - 42) * k, 179 * k, (yb + 42) * k], 16 * k, outline=(255, 255, 255, 120), width=3 * k); d.ellipse([(545 - 36) * k, (yb - 36) * k, (545 + 36) * k, (yb + 36) * k], outline=(255, 255, 255, 150), width=5 * k); [d.arc([(545 - 17) * k, (yb - 17) * k, (545 + 17) * k, (yb + 17) * k], q, q + 125, fill=(255, 255, 255, 210), width=4 * k) for q in (20, 200)]; [d.polygon([((545 + 17 * math.cos(q) + a_ * math.cos(q) + b_ * -math.sin(q)) * k, (yb + 17 * math.sin(q) + a_ * math.sin(q) + b_ * math.cos(q)) * k) for a_, b_ in ((-8, 0), (8, 0), (0, 11))], fill=(255, 255, 255, 210)) for q in (math.radians(145), math.radians(325))]
    im.paste(ov.resize((W, H), Image.LANCZOS).convert("RGB"), (0, 0), ov.resize((W, H), Image.LANCZOS).getchannel("A"))
    u = io(seg(t, 12.12, 12.6))
    if t > 12.1:                                                  # the new picture flies into its corner
        wd = int(lerp(W, 84, u)); hh = int(lerp(1005, 84, u)); src = Image.fromarray(photo(1.).clip(0, 255).astype("u1")); c_ = int(lerp(0, 160, u)); src = src.crop((0, c_, 640, 960 - c_)).resize((wd, hh), Image.LANCZOS); m = Image.new("L", (wd, hh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, wd - 1, hh - 1], int(lerp(2, 16, u)), fill=255); im.paste(src, (int(lerp(0, 95, u)), int(lerp(y0, yb - 42, u))), m)
        if u < 1: pass
    return im
def put_image(img, a): img.pixels.foreach_set(np.concatenate([a[::-1].astype("f4") / 255., np.ones((*a.shape[:2], 1), "f4")], -1).ravel()); img.update()
def half(P, name, m, cut=None, n=96, a0=0., a1=math.pi, smooth=35):
    """closed outline P [(r, z)..] turned half round behind the cut (y >= 0), with flat cut faces"""
    P = np.array(P, float); k = len(P); th = np.linspace(a0, a1, n + 1); V = np.stack([P[None, :, 0] * np.cos(th)[:, None], P[None, :, 0] * np.sin(th)[:, None], np.repeat(P[None, :, 1], n + 1, 0)], -1).reshape(-1, 3); F = [(i * k + j, i * k + (j + 1) % k, (i + 1) * k + (j + 1) % k, (i + 1) * k + j) for i in range(n) for j in range(k)] + [tuple(range(k)), tuple(range(n * k, n * k + k))]; me = D.meshes.new(name); me.from_pydata(V.tolist(), [], F); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = obj(name, me, m, smooth)
    me.materials.append(cut or m); me.polygons[len(F) - 1].material_index = me.polygons[len(F) - 2].material_index = 1; me.polygons[len(F) - 1].use_smooth = me.polygons[len(F) - 2].use_smooth = False; return o
# the six lenses: middle height, thickness, radius, bend of the upper and the lower face (x^2, x^4)
LENS = [(5.55, .95, 1.55, -.20, 0, -.03, 0), (4.72, .34, 1.62, .02, 0, .13, 0), (3.98, .46, 1.85, -.05, 0, -.06, 0), (3.20, .40, 2.25, .07, -.004, .03, 0), (2.36, .62, 2.70, -.07, .004, -.11, .006), (1.42, .36, 3.20, .05, -.0105, .085, -.0125)]
def face(r, a, b): return a * r * r + b * r ** 4
RAY = ((26., None), (6.02, 1.), (5.05, .86), (4.72, .84), (3.98, .92), (3.2, 1.05), (2.36, 1.30), (1.42, 1.42))
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .75, rot=2.4, tint=(.98, .98, 1.)); A, B = [], []
    # --- the phone, seen by the person who holds it
    alu = mat("alu", (.60, .62, .68), .26, 1.); glass = mat("glass", (.004, .004, .005), .03, 0, Coat_Weight=1., Coat_Roughness=.02); wall = obj("wall", box(3000, 3000, 2), mat("wall", BG, .7)); wall.location = (0, 0, -160); A.append(wall); root = S["phone"] = link(D.objects.new("phone", None)); P = lambda o: (setattr(o, "parent", root), A.append(o), o)[-1]
    P(obj("body", prism(rrect(72.4, 151, 11.5, 14), -3.9, 3.7, "body", 1.5, 5), alu, 40)); P(obj("front", prism(rrect(70.4, 149, 10.6, 14), 3.6, 3.95, "front", .25, 3), glass, 40))
    for y, h in ((34, 9), (14, 17)): o = P(obj("key", box(1.4, h, 2.6, .5, 3), alu, 40)); o.location = (36.3, y, 0)
    im = S["img"] = D.images.new("scr", 670, 1450); scr = mat("scr", (.004, .004, .005), .03, 0, Coat_Weight=1., Coat_Roughness=.015); n, l, b = nodes(scr); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1 / SW, 1 / SH, 1); mp.inputs["Location"].default_value = (.5, .5, 0); l.new(c.outputs["Object"], mp.inputs[0]); ti = N(n, "TexImage"); ti.image = im; ti.extension = "CLIP"; ti.interpolation = "Cubic"; l.new(mp.outputs[0], ti.inputs[0]); l.new(ti.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.0
    P(obj("screen", prism(rrect(SW, SH, 9., 14), 3.93, 3.975, "screen"), scr)); P(obj("cam", prism([(2. * math.cos(q), 68 + 2. * math.sin(q)) for q in np.linspace(0, TAU, 40, endpoint=False)], 3.97, 3.985, "cam"), glass))
    A += [area((-170, 150, 240), (0, 0, 0), 120, 560000, (1, .98, .95)), area((210, -60, 170), (0, 0, 0), 120, 300000, (.92, .96, 1))]
    # --- the camera, cut in half
    O = S["mod"] = link(D.objects.new("mod", None)); O.location = tuple(OFF); M = S["move"] = link(D.objects.new("move", None)); M.parent = O; E = lambda o, p=O: (setattr(o, "parent", p), B.append(o), o)[-1]
    bw = obj("bwall", box(600, 2, 600), mat("bwall", (0, 0, 0), 1., 0, Specular_IOR_Level=0., Emission_Color=hexc("#7284de"), Emission_Strength=1.)); bw.location = tuple(OFF + (0, 90, 0)); B.append(bw)
    gl = mat("lens", (.86, .95, 1.), .02, 0, Transmission_Weight=1., IOR=1.38); gc = mat("lenscut", (.20, .50, .78), .18, 0, Transmission_Weight=.30, Coat_Weight=.8, Emission_Color=hexc("#7fc4ff"), Emission_Strength=.06); blk = mat("barrel", (.016, .016, .019), .42, 0, Coat_Weight=.2); blc = mat("barrelcut", (.060, .061, .070), .5); hol = mat("holder", (.030, .031, .036), .45); hoc = mat("holdercut", (.105, .108, .122), .5)
    for zc, th, R, a, b_, c_, d_ in LENS:
        r = np.linspace(0, R, 26); top = [(q, zc + th / 2 + face(q, a, b_)) for q in r]; bot = [(q, zc - th / 2 + face(q, c_, d_)) for q in r[::-1]]; ze = (top[-1][1] + bot[0][1]) / 2; fl = [(R + .28, ze + .09), (R + .28, ze - .09)]; E(half(top + fl + bot, "lens", gl, gc, smooth=50), M)
        if R < 3: E(half([(R * .90, ze - .30), (R + .2, ze - .30), (R + .2, ze - .24), (R * .90, ze - .24)], "ring", blk), M)
    # barrel in steps round the lenses, the holder with its coil
    E(half([(1.30, 6.55), (1.9, 6.95), (3.0, 6.95), (3.0, 4.2), (3.62, 4.0), (3.62, .75), (3.50, .75), (3.50, 1.75), (3.0, 1.95), (3.0, 2.95), (2.56, 3.15), (2.56, 3.70), (2.16, 3.9), (2.16, 4.4), (1.92, 4.5), (1.92, 5.2), (1.86, 5.25), (1.86, 5.85), (1.72, 6.0)], "barrel", blk, blc), M)
    E(half([(3.64, 5.3), (4.10, 5.3), (4.10, 4.95), (4.35, 4.95), (4.35, 4.75), (4.0, 4.75), (4.0, 1.75), (4.95, 1.75), (4.95, 1.45), (4.3, 1.35), (4.3, .95), (3.64, .95)], "holder", hol, hoc), M)
    cu = mat("coil", (.62, .22, .075), .26, 1., Emission_Color=hexc("#ff9a2e"), Emission_Strength=0.); S["cu"] = cu; cuc = mat("coilcut", (.50, .19, .07), .38, .85, Emission_Color=hexc("#ffae4a"), Emission_Strength=0.); S["cuc"] = cuc
    for i in range(5):
        for j in range(17): rr = 4.10 + i * .165; z = 1.88 + (j + .5 * (i % 2)) * .164; E(half([(rr + .078 * math.cos(q), z + .078 * math.sin(q)) for q in np.linspace(0, TAU, 9)[:-1]], "wire", cu, cuc, 72, smooth=60), M)
    # fixed parts: magnets, can, springs, base, filter, sensor, board
    mg = mat("magnet", (.74, .75, .78), .17, 1.); mgc = mat("magnetcut", (.42, .44, .49), .36, .8); can = mat("can", (.70, .71, .74), .24, 1.); canc = mat("cancut", (.80, .81, .84), .35, .6)
    def cutbox(x0, x1, y1, z0, z1, m, mc, bv=.05): o = E(obj("blk", box(x1 - x0, y1, z1 - z0, bv, 3), m, 40)); o.location = ((x0 + x1) / 2, y1 / 2, (z0 + z1) / 2); q = E(obj("blkf", box(x1 - x0 - .06, .01, z1 - z0 - .06, 0), mc)); q.location = ((x0 + x1) / 2, -.004, (z0 + z1) / 2); return o
    for s in (-1, 1): a, b_ = sorted((s * 5.18, s * 6.35)); cutbox(a, b_, 4.4, 1.75, 4.95, mg, mgc); a, b_ = sorted((s * 6.40, s * 6.62)); cutbox(a, b_, 6.6, -.2, 7.1, can, canc, .02); a, b_ = sorted((s * 3.35, s * 6.62)); cutbox(a, b_, .2, 7.1, 7.32, can, canc, .02)
    o = E(obj("magb", box(8.4, 1.17, 3.2, .05, 3), mg, 40)); o.location = (0, 5.76, 3.35); o = E(obj("canb", box(13.24, .22, 7.3, .02, 2), can, 40)); o.location = (0, 6.5, 3.45)
    top_ = obj("top", box(13.24, 6.7, .22, .02, 2), can, 40); ho = obj("h", lathe([(0, 6), (3.35, 6), (3.35, 9), (0, 9)], 120)); top_.location = (0, 3.35, 7.21); mods(top_, ("BOOLEAN", {"object": ho, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(ho); E(top_)
    brz = mat("spring", (1., .72, .36), .2, 1.); S["spr"] = []
    for z, r0, r1 in ((5.42, 4.1, 6.3), (1.10, 4.3, 6.3)):        # thin flat springs: three arcs on each side that hang between holder and can
        for s in (-1, 1):
            for k in range(3): o = E(obj("spring", grid(60, 2, "spring"), brz)); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .07; S["spr"].append((o, z, r0, r1, s, k))
    bs = mat("base", (.035, .037, .044), .4); bsc = mat("basecut", (.12, .125, .14), .5)
    for s in (-1, 1): a, b_ = sorted((s * 4.05, s * 6.62)); cutbox(a, b_, 6.6, -.95, .35, bs, bsc, .05)
    o = E(obj("baseb", box(8.1, 1.6, 1.3, .05, 3), bs, 40)); o.location = (0, 5.8, -.3); ir = mat("ir", (.72, .93, .97), .02, 0, Transmission_Weight=1., IOR=1.25, Coat_Weight=1.); o = E(obj("ir", box(8.3, 5.1, .16, .02, 2), ir)); o.location = (0, 2.55, .02)
    pcb = mat("pcb", "#123a86", .32, 0, Coat_Weight=.6, Coat_Roughness=.12); pcc = mat("pcbcut", "#c9a86a", .6); cutbox(-7.6, 7.6, 7.2, -2.85, -2.25, pcb, pcc, .03); [setattr(E(obj("lay", box(15.1, .012, .05), cu)), "location", (0, -.006, z)) for z in (-2.40, -2.55, -2.70)]
    sil = mat("si", (.16, .17, .20), .2, .8); cutbox(-3.9, 3.9, 5.0, -2.25, -1.90, sil, sil, .03)
    # the sensor: fine coloured dots, and on it the picture that the lenses throw there, upside down
    si = S["simg"] = D.images.new("sens", 640, 640); sm = mat("sens", (.03, .03, .035), .22, .2, Coat_Weight=.5); n, l, b = nodes(sm); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1 / 7.2, 1 / 7.2, 1); mp.inputs["Location"].default_value = (.5, .5, 0); l.new(c.outputs["Object"], mp.inputs[0]); ti = N(n, "TexImage"); ti.image = si; ti.extension = "EXTEND"; ti.interpolation = "Cubic"; l.new(mp.outputs[0], ti.inputs[0]); l.new(ti.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .75; o = E(obj("sens", box(7.2, 4.6, .05, .0), sm)); o.location = (0, 2.32, -1.875); S["sensor"] = o
    gold = mat("gold", (1., .74, .34), .2, 1.)
    for s in (-1, 1):
        for i in range(9): y = .35 + i * .5; E(tube([(s * (3.75 + .95 * q), y, -1.86 + .42 * math.sin(math.pi * q ** .7) - .36 * q * q) for q in np.linspace(0, 1, 14)], .035, "bond", m=gold, res=5))
    # rays of two points, as thin threads of light
    S["rays"] = []
    for nm, co, s in (("coral", "#ff3d6e", -1), ("blue", "#1e63ff", 1)):
        m = mat("ray" + nm, (0, 0, 0), 1., 0, Specular_IOR_Level=0., Emission_Color=hexc(co), Emission_Strength=1.15)
        for h in np.linspace(-1, 1, 7): cv = D.curves.new("ray", "CURVE"); cv.dimensions = "3D"; cv.bevel_depth = .034; cv.bevel_resolution = 3; sp = cv.splines.new("POLY"); sp.points.add(len(RAY) + 1); o = E(obj("ray", cv, m)); o.visible_shadow = False; S["rays"].append((o, s, h))
    for a, t_, sz, pw, co in (((-16, -26, 22), (0, 1, 3), 14, 11500, (1, .97, .93)), ((20, -22, 8), (0, 1, 3), 12, 5600, (.90, .95, 1)), ((0, 3, 26), (0, 2, 3), 7, 3600, (1, 1, 1)), ((0, -30, -6), (0, 2, 2), 14, 2600, (1, .98, .96))): B.append(area(tuple(OFF + a), tuple(OFF + t_), sz, pw, co))
    S["A"], S["B"] = A, B; S["cam"] = Cam(30)
def frame(t):
    ti = bpy.context.scene.frame_current / 25. + 1e-6; sh = sum(ti >= c for c in CUTS[1:3]); t = min(max(t, CUTS[sh]), CUTS[sh + 1] - 1e-4); c = S["cam"]
    for o in S["A"]: o.hide_render = sh == 1
    for o in S["B"]: o.hide_render = sh != 1
    if sh != 1:
        tq = round(t * 25) / 25; put_image(S["img"], np.asarray(screen(tq))); p = S["phone"]; p.rotation_euler = (math.radians(-11 + 1.3 * math.sin(t * 1.1)), math.radians((13 if sh == 0 else 9) + 1.5 * math.sin(t * .9 + 1)), math.radians(-2 + 1.2 * math.sin(t * .8 + 2))); p.location = (.8 * math.sin(t * .7), 1.2 * math.sin(t * .9 + .5), 0)
        if sh == 0: u = io(seg(t, 1.9, 2.9)); c.at((lerp(6, 10, u), lerp(-20, 30, u), lerp(360, 150, u)), (lerp(0, 2, u), lerp(-4, 42, u), 0), 29, upv=(0, 1, 0))
        else: u = io(seg(t, 10.2, 11.5)); c.at((lerp(-14, -4, u), lerp(-10, -18, u), lerp(205, 352, u)), (lerp(-2, 0, u), lerp(2, -4, u), 0), 29, upv=(0, 1, 0))
        return
    # inside: how far the lenses are lifted follows the focus
    f = FOC(t); lift = .95 * f; M = S["move"]; M.location = (0, 0, lift - .35); v = (FOC(t + .03) - FOC(t - .03)) / .06; cur = min(1., abs(f - 0) * .9 + abs(v) * .25) * (.85 + .15 * math.sin(t * 40)) * seg(t, 4.45, 4.6); S["cu"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 1.6 * cur; S["cuc"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 2.2 * cur
    u_ = np.linspace(0, 1, 60)
    for o, z, r0, r1, s, k in S["spr"]:
        a0 = s * .0 + k * .95 + .12; an = (a0 + u_ * .80) if s > 0 else math.pi - (a0 + u_ * .80); r = r0 + (r1 - r0) * (.5 - .5 * np.cos(u_ * math.pi)); zz = z + (lift - .35) * (1 - (.5 - .5 * np.cos(u_ * math.pi))); V = np.stack([np.stack([(r + d) * np.cos(an), np.abs((r + d) * np.sin(an)), zz], -1) for d in (-.11, .11)], 0); setv(o.data, V.reshape(-1, 3))
    zs = -1.85; zi = zs - 2.1 * (1.0 - f)                           # where the rays would meet; 1 = on the sensor
    for o, s, h in S["rays"]:
        q = []; g = seg(t, 2.9, 3.0)
        for z, w in RAY: q.append((1.22 * h * (w if w is not None else 1.02) + s * .30 * (z - 5.), -.02, z + lift - .35))
        x0, _, z0 = q[-1]; z0 -= .2; x0 -= s * .06; xi = -2.05 * s; x1 = x0 + (xi - x0) * (zs - z0) / (zi - z0); pts = q + [(x0, -.02, z0), (x1, -.02, zs)]; a = np.ones((len(pts), 4), "f4"); a[:, :3] = pts; o.data.splines[0].points.foreach_set("co", a.ravel()); o.data.update_tag()
    im = photo(f)[160:800][:, :]; put_image(S["simg"], im[::-1, ::-1]); d = io(seg(t, 2.9, 4.4)); e = io(seg(t, 7.1, 8.6)); cam = np.array((lerp(3., 0., d) - .6 * e, lerp(-44., -40., d) + 9 * e, lerp(26., 12.5, d) + 2.2 * e)); tg = np.array((0, .5, lerp(4.0, 3.0, d) - 1.5 * e)); c.at(tuple(OFF + cam), tuple(OFF + tg), lerp(24, 23.5, d), focus=tuple(OFF + np.array((0, 0, 2 - 2.5 * e))), fstop=.6)
