"""Still: a phone taken apart, layer above layer. Generic phone, no brand. Unit: centimetres, stacked along z, screen up."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
DUR = 1; SPP = 110; SIZE = (1080, 1350); S = {}; FT = os.path.join(HERE, "..", "fonts"); W, H = 7.3, 15.4; F = lambda n, s: ImageFont.truetype(f"{FT}/{n}.ttf", s)
def boxes(L, m, name="bx", bev=.012):
    """many small blocks in one mesh: (x, y, z, w, d, h) with z the underside"""
    q = np.array([(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0), (-.5, -.5, 1), (.5, -.5, 1), (.5, .5, 1), (-.5, .5, 1)]); f = np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); A = np.array(L, float); V = (q[None] * A[:, None, 3:] + A[:, None, :3]).reshape(-1, 3); Fc = (f[None] + 8 * np.arange(len(A))[:, None, None]).reshape(-1, 4); me = D.meshes.new(name); me.from_pydata(V.tolist(), [], Fc.tolist()); me.materials.append(m); o = obj(name, me)
    if bev: mods(o, ("BEVEL", {"width": bev, "segments": 2, "limit_method": "ANGLE", "angle_limit": .9}))
    return o
def plate(w, h, r, z0, z1, m, holes=(), bev=.03, name="plate"):
    o = obj(name, prism(rrect(w, h, r, 20), z0, z1, name, bev, 3), m)
    if holes:
        xs = [obj("x", x) for x in holes]; bpy.context.view_layer.update(); mods(o, *[("BOOLEAN", {"object": x, "operation": "DIFFERENCE", "solver": "EXACT"}) for x in xs]); [D.objects.remove(x) for x in xs]
    return shade(o, 40)
def at(me, x, y): me.transform(Matrix.Translation((x, y, 0))); return me
def img(m, path, emit=0., colour=True):
    n, l, b = nodes(m); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = image(path, False); t.extension = "EXTEND"; l.new(uv.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs["Base Color"])
    if emit: l.new(t.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m
def top(o, w, h, cx=0, cy=0, zmin=-9): return planar_uv(o, lambda c: ((c.x - cx) / w + .5, (c.y - cy) / h + .5))
def scene():
    rng = np.random.default_rng(6); world("studio", .62, rot=2.5, tint=(1., .99, .97)); sc = bpy.context.scene; sc.render.film_transparent = True; sc.cycles.film_transparent_glass = True; sc.cycles.film_transparent_roughness = .1; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    # pictures: lit screen, battery label, chip print
    g = np.linspace(0, 1, 1540)[:, None, None]; w = np.linspace(0, 1, 730)[None, :, None]; a, b_, c_ = np.array([26, 47, 120.]), np.array([240, 106, 74.]), np.array([12, 16, 44.]); d_ = np.hypot(w - .72, (g - .30) * 2.1); k = np.clip(1 - d_ / .95, 0, 1) ** 1.6; k2 = np.clip(1 - np.hypot(w - .15, (g - .85) * 2.1) / 1.1, 0, 1) ** 1.5; im = np.clip(c_ + (b_ - c_) * k + (a - c_) * k2 * .9, 0, 255); im = Image.fromarray(np.broadcast_to(im, (1540, 730, 3)).astype("u1")); d = ImageDraw.Draw(im); d.text((365, 300), "18:00", font=F("kaapa-pdf-display", 170), fill="#ffffff", anchor="mm"); d.text((365, 430), "kaapa.lv", font=F("kaapa-pdf-bold", 52), fill="#ffffff", anchor="mm"); im.save("/tmp/ph-s.png")
    im = Image.new("RGB", (840, 1800), "#17181b"); d = ImageDraw.Draw(im); d.rectangle([50, 60, 790, 1740], outline="#c9ccd2", width=5); d.text((420, 330), "5000", font=F("kaapa-pdf-display", 190), fill="#ffffff", anchor="mm"); d.text((420, 480), "mAh", font=F("kaapa-pdf-display", 100), fill="#ffffff", anchor="mm"); d.text((420, 760), "19,35 Wh", font=F("LiberationSansNarrow-Bold", 130), fill="#dfe3ea", anchor="mm"); d.text((420, 900), "3,87 V", font=F("LiberationSansNarrow-Bold", 130), fill="#dfe3ea", anchor="mm"); d.text((420, 1130), "Li-ion", font=F("LiberationSansNarrow-Regular", 100), fill="#aeb4be", anchor="mm"); [d.text((420, 1330 + i * 72), t, font=F("LiberationSansNarrow-Regular", 56), fill="#8b919b", anchor="mm") for i, t in enumerate(("DO NOT PUNCTURE OR CRUSH", "DO NOT HEAT ABOVE 60 C", "RECYCLE, DO NOT BIN"))]; im.save("/tmp/ph-b.png")
    im = Image.new("RGB", (600, 600), "#1a1c20"); d = ImageDraw.Draw(im); d.text((300, 230), "KP-9", font=F("LiberationSans-Bold", 150), fill="#8f96a1", anchor="mm"); d.text((300, 370), "8 CORE 2652", font=F("LiberationSansNarrow-Regular", 74), fill="#777e89", anchor="mm"); d.ellipse([50, 500, 90, 540], fill="#777e89"); im.save("/tmp/ph-c.png")
    glass = mat("glass", (1, 1, 1), .02); n, l, b = nodes(glass); o_ = [q for q in n if q.type == "OUTPUT_MATERIAL"][0]; tr, gl, fr, mxs = N(n, "BsdfTransparent"), N(n, "BsdfGlossy"), N(n, "Fresnel"), N(n, "MixShader"); tr.inputs[0].default_value = (.93, .96, .97, 1); gl.inputs["Roughness"].default_value = .02; fr.inputs[0].default_value = 1.42; geo, sub = N(n, "NewGeometry"), N(n, "Math"); sub.operation = "SUBTRACT"; sub.use_clamp = True; l.new(fr.outputs[0], sub.inputs[0]); l.new(geo.outputs["Backfacing"], sub.inputs[1]); l.new(sub.outputs[0], mxs.inputs[0]); l.new(tr.outputs[0], mxs.inputs[1]); l.new(gl.outputs[0], mxs.inputs[2]); l.new(mxs.outputs[0], o_.inputs[0])
    rim = mat("black", "#07080a", .25); scr = img(mat("screen", (0, 0, 0), .3, 0, **{"Specular IOR Level": .12}), "/tmp/ph-s.png", 1.15); alu = grime(mat("alu", (.62, .66, .72), .30, 1.), 3., .05); mid = grime(mat("mid", (.42, .45, .50), .42, .9), 3., .05); batt = img(mat("batt", (0, 0, 0), .42), "/tmp/ph-b.png"); foil = grime(mat("foil", (.60, .62, .65), .35, .9), 4., .06)
    pcb = grime(mat("pcb", "#0f3f6e", .35, 0, Coat_Weight=.5), 5., .05); shield = grime(mat("shield", (.74, .75, .77), .30, 1.), 4., .05); chip = img(mat("chip", (0, 0, 0), .45), "/tmp/ph-c.png"); blk = mat("comp", "#15171a", .5); cer = mat("cer", "#b99a72", .55); tin = mat("tin", (.85, .85, .86), .28, 1.); gold = mat("gold", (.95, .70, .30), .22, 1.); cop = grime(mat("copper", (.86, .42, .22), .24, 1.), 3., .05); fer = mat("ferrite", "#26282c", .6); lens = mat("lens", (.01, .015, .04), .03, 0, Coat_Weight=1., Coat_Roughness=.02); flex = mat("flex", "#d08a2c", .4, 0, Coat_Weight=.4); backm = mat("backg", "#ff6a4d", .16, 0, Coat_Weight=1., Coat_Roughness=.03)
    G = 3.05; Z = S["z"] = dict(back=0., coil=1.9, frame=4.0, body=7.3, oled=12.9, glass=15.3)
    def lift(objs, z): [setattr(o, "location", o.location + Vector((0, 0, z))) for o in objs]
    n0 = lambda: set(D.objects)
    # back cover with three camera openings
    k = n0(); cams = [(-2.15, 5.95), (-2.15, 3.75), (-2.15, 1.55)]; hol = [at(lathe([(0, -1), (.92, -1), (.92, 1), (0, 1)], 72), x, y) for x, y in cams] + [at(lathe([(0, -1), (.30, -1), (.30, 1), (0, 1)], 40), .1, 5.95)]; plate(W, H, 1.05, -.10, .0, backm, hol, .035, "back"); [plate(1.0, 1.0, .2, 0, .001, backm) for _ in ()]
    for x, y in cams: o = obj("ring", lathe([(.90, -.24), (1.06, -.22), (1.08, -.08), (1.02, -.02), (.90, -.02)], 72), alu, 40); o.location = (x, y, 0)
    lift(n0() - k, Z["back"])
    # charging coil: flat spiral of copper on a dark ferrite sheet
    k = n0(); plate(6.1, 6.1, .5, 0, .03, fer); P = []
    for i in range(1500): a = i / 1500 * 2 * math.pi * 13; r = 1.15 + 1.55 * i / 1500; P.append((r * math.cos(a), r * math.sin(a), .075))
    tube(P, .048, "coil", m=cop, res=5); tube(spline([P[-1], (2.95, .5, .075), (3.0, 2.4, .075), (2.4, 3.6, .08)]), .048, "coil", m=cop, res=5); tube(spline([P[0], (1.0, .3, .13), (2.0, 1.4, .15), (2.6, 2.6, .12), (2.25, 3.6, .08)]), .048, "coil", m=cop, res=5); o = plate(.9, 1.1, .1, 0, .03, flex); o.location = (2.3, 3.9, .03); lift(n0() - k, Z["coil"]); [setattr(o, "location", o.location + Vector((0, -1.7, 0))) for o in n0() - k]
    # inside: battery, L-shaped board, cameras, lower board with speaker and USB-C
    k = n0(); bw, bh = 4.15, 8.9; o = plate(bw, bh, .22, 0, .46, batt, (), .10, "batt"); top(o, bw, bh); o.location = (1.12, -.95, 0); o = plate(bw - .3, .5, .1, 0, .10, foil); o.location = (1.12, 3.72, .18); o = plate(.55, 1.2, .1, .2, .23, flex); o.location = (-.9, 3.6, 0)
    L = [(-3.35, 7.35), (3.35, 7.35), (3.35, 4.15), (-1.05, 4.15), (-1.05, -5.3), (-3.35, -5.3)]
    def poly(P_): return prism(P_[::-1], 0, .10, "pcb", .01, 1)
    cut = [at(prism(rrect(2.25, 6.6, .3, 8), -1, 1, "c", 0), -2.15, 3.75)]; b0 = obj("pcb", poly(L), pcb); xs = obj("x", cut[0]); bpy.context.view_layer.update(); mods(b0, ("BOOLEAN", {"object": xs, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(xs)
    o = plate(1.75, 1.75, .06, .10, .24, chip, (), .02); top(o, 1.75, 1.75); o.location = (.35, 5.85, 0)
    for x, y, w_, h_ in ((2.45, 6.35, 1.35, 1.5), (2.35, 4.75, 1.55, .85), (-2.2, -1.35, 1.75, 2.0), (-2.2, -3.95, 1.75, 1.7)): o = plate(w_, h_, .08, .10, .25, shield, (), .03); o.location = (x, y, 0)
    ok = lambda x, y: (y > 4.3 and x > -.85 and not (abs(x - .35) < 1.0 and abs(y - 5.85) < 1.0) and not (abs(x - 2.45) < .78 and abs(y - 6.35) < .86) and not (abs(x - 2.35) < .88 and abs(y - 4.75) < .54)) or (x < -1.2 and y < .3 and y > -5.1 and not (abs(x + 2.2) < .98 and abs(y + 1.35) < 1.1) and not (abs(x + 2.2) < .98 and abs(y + 3.95) < .95)); A, B_, C = [], [], []
    taken = []
    for _ in range(9000):
        if len(taken) >= 260: break
        x, y = rng.uniform(-3.25, 3.25), rng.uniform(-5.1, 7.2); hor = rng.random() < .5; s = rng.choice((.10, .14, .20)); w_, d_ = (s * 1.9, s) if hor else (s, s * 1.9)
        if not ok(x, y) or any(abs(x - p) < (w_ + q) / 2 + .035 and abs(y - r) < (d_ + t) / 2 + .035 for p, r, q, t in taken): continue
        taken.append((x, y, w_, d_)); h_ = s * .55; (B_ if rng.random() < .55 else A).append((x, y, .10, w_ * .62 if hor else w_, d_ if hor else d_ * .62, h_)); e = .19
        for sg in (-1, 1): C.append((x + sg * w_ * .405 * hor, y + sg * d_ * .405 * (not hor), .10, w_ * e if hor else w_ * 1.01, d_ * 1.01 if hor else d_ * e, h_ * 1.02))
    boxes(A, blk); boxes(B_, cer); boxes(C, tin); boxes([(x, 7.05, .10, .10, .34, .012) for x in np.arange(-.6, 1.6, .18)], gold, bev=0)
    for x, y in cams:
        o = plate(2.0, 2.0, .28, -.05, .30, blk); o.location = (x, y, 0); o = obj("bar", lathe([(0, .30), (.80, .30), (.82, .34), (.82, .52), (.78, .56), (.62, .56), (.60, .50), (0, .49)], 80), alu, 40); o.location = (x, y, 0); o = obj("lens", lathe([(.60, .505), (.45, .55), (.25, .575), (0, .585)], 80), lens, 60); o.location = (x, y, 0)
        o = obj("iris", lathe([(.30, .58), (.31, .592), (.33, .592), (.34, .575)], 80), rim, 60); o.location = (x, y, 0)
    o = plate(6.7, 1.35, .15, 0, .09, pcb); o.location = (0, -6.65, 0); o = plate(2.6, .95, .12, .09, .42, blk, [at(prism(rrect(.18, .5, .08, 6), .3, 1, "s", 0), -.9 + i * .3, 0) for i in range(7)], .03); o.location = (1.85, -6.6, 0); o = obj("usb", prism(rrect(.92, .34, .165, 12), 0, .8, "usb", .02), tin, 40); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, -6.62, .28); o = obj("usbh", prism(rrect(.74, .20, .095, 12), 0, .02, "usb", 0), rim, 40); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, -7.415, .28); o = plate(1.9, .8, .1, .09, .40, shield); o.location = (-2.1, -6.6, 0)
    lift(n0() - k, Z["body"])
    # aluminium frame with its plate, openings and screws
    k = n0(); plate(W, H, 1.05, -.36, .36, alu, [prism(rrect(W - .34, H - .34, .90, 20), -1, 1, "i", 0)], .10, "frame"); plate(W - .30, H - .30, .9, -.06, .02, mid, [at(prism(rrect(4.4, 9.2, .3, 8), -1, 1, "h", 0), 1.0, -.95), at(prism(rrect(2.2, 6.6, .4, 8), -1, 1, "h", 0), -2.1, 3.75), at(prism(rrect(2.6, 1.1, .2, 8), -1, 1, "h", 0), 1.8, 5.8)], .01, "midp")
    for x, y in ((3.0, 7.0), (-3.0, 7.0), (3.0, -7.0), (-3.0, -7.0), (-3.05, -.5), (3.2, 4.4), (-1.3, -5.6), (-1.3, 4.6)): o = obj("screw", lathe([(0, .05), (.05, .05), (.06, .085), (.15, .08), (.17, .05), (.17, .02)], 32), tin, 40); o.location = (x, y, 0)
    for y, h_ in ((3.6, 1.9), (.9, 1.1)): o = plate(.10, h_, .05, -.09, .09, alu); o.location = (W / 2 + .03, y, 0)
    lift(n0() - k, Z["frame"])
    k = n0(); o = plate(W - .30, H - .30, .92, 0, .05, rim, (), .01); o = plate(W - .44, H - .44, .86, .05, .056, scr, (), 0); top(o, W - .44, H - .44); o = plate(2.2, 1.5, .1, -.02, 0, flex); o.location = (0, -6.7, 0); lift(n0() - k, Z["oled"])
    k = n0(); plate(W, H, 1.05, 0, .075, glass, (), .032, "glass"); lift(n0() - k, Z["glass"])
    f = obj("floor", box(200, 200, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = -1.6; f.is_shadow_catcher = True
    area((-20, -20, 40), (0, 0, 7), 30, 11500, (1, .97, .93)); area((30, -16, 16), (0, 0, 7), 18, 3600, (.90, .95, 1)); area((-6, 34, 22), (0, 0, 7), 16, 2600, (1, 1, 1)); S["cam"] = Cam(30)
def frame(t): S["cam"].at((26, -39, 32.), (.3, 0, 7.2), 31.6, focus=(1, -6, 8), fstop=5.)
def marks(): Z = S["z"]; return where([(-W / 2, 2, Z["glass"]), (-W / 2, 2, Z["oled"]), (W / 2, 0, Z["frame"]), (1.1, -4.9, Z["body"] + .46), (-2.2, -2.4, Z["body"] + .25), (-2.15, 1.55, Z["body"] + .5), (2.0, -3.6, Z["coil"]), (W / 2, -2, Z["back"])])
