"""Why a game character walks by itself: a worn joystick. Nobody touches the stick, the ball on the screen rolls into the pit; inside, a little copper brush runs over a black track and wears it through; the newer kind has a magnet and a sensor that never touch. Places: desk with controller and screen (unit 1 cm), the old module at x = 300 and the magnet module at x = 600 (unit 1 mm)."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw
DUR = 13.4; GAP = (8.4, .6); SPP = 40; SHUTTER = .4; S = {}; CUTS = (0., 3.4, 9.0, 11.7); TAU = 2 * math.pi; BG = "#8ea2f4"; OB, OC = 300., 600.; STICKS = ((-4.55, 1.55), (2.35, -1.05)); K = 1.02
R0, R1, TY, TZ = 4.3, 7.4, -11.0, 9.0                               # track: inner and outer radius, its plane, height of its middle
FING = (5.15, 5.85, 6.55)                                            # the three fingers of the brush
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def put_image(img, a): img.pixels.foreach_set(np.concatenate([a[::-1].astype("f4"), np.ones((*a.shape[:2], 1), "f4")], 2).ravel()); img.update()
def lin(c): return np.array(hexc(c))
def tilt(t):
    """how far the stick leans, left is minus"""
    if t < 3.4: return 0.
    if t < 9.0:
        if t < 6.72: return .42 * math.sin((t - 3.55) * TAU * (.95 + .10 * (t - 3.55))) * float(ss((t - 3.55) / .25)) * (1 - float(ss((t - 6.50) / .22)))
        return .05 * math.exp(-(t - 6.72) * 7) * math.sin((t - 6.72) * 40)
    if t < 11.7: u = t - 9.15; return .42 * math.sin(max(0, u) * TAU * 1.0) * float(ss(u / .25)) * (1 - float(ss((t - 10.85) / .3)))
    return keys(t, (12.25, 0.), (12.45, .40), (13.05, .40), (13.2, 0.))
def worn(t): return float(ss((t - 3.9) / 2.5))
def reading(t):
    """what the electronics believe, -1..1"""
    if 3.4 <= t < 9.0: w = worn(t); n = math.sin(t * 31.) * math.sin(t * 17.3) * .5 + .5 * math.sin(t * 47.1 + 1.); d = float(ss((t - 6.75) / .5)); return tilt(t) / .42 * (1 - d) + d * (-.52 + .24 * n) + w * .10 * n * (1 - d)
    return tilt(t) / .42
# ---------- the game: a ball with eyes, platforms, a pit, a coin, three hearts
def ball_at(t):
    """x, y, turn of the ball on the screen (0..1 wide, y up from the ground)"""
    if t < 3.4:
        u = max(0., t - .20); x = .64 - .078 * u - .030 * u * u - .010 * math.sin(u * 9) * min(1, u); e = .335
        if x > e: return x, 0., (.64 - x) / .062
        # over the edge: falls
        te = S["te"]; v = t - te; return e - .17 * v, -2.1 * v * v, (.64 - e) / .062 + 5 * v
    x = keys(t, (12.28, .42), (13.16, .80)); return x, 0., (.42 - x) / .062
def game(t, W=560, H=470):
    q = 2; w, h = W * q, H * q; im = Image.new("RGB", (w, h)); d = ImageDraw.Draw(im); 
    for y in range(0, h, 2): a = y / h; d.rectangle((0, y, w, y + 2), fill=tuple(int(lerp(p, r, a)) for p, r in zip((255, 205, 160), (255, 158, 140))))
    d.ellipse((w * .60, h * .13, w * .60 + h * .30, h * .43), fill=(255, 236, 196))
    hill = lambda c, y0, am, k, f: d.polygon([(0, h)] + [(x, h * (y0 - am * math.sin(x / w * k + f) - .35 * am * math.sin(x / w * k * 2.3 + f * 2))) for x in range(0, w + 8, 8)] + [(w, h)], fill=c)
    hill((116, 176, 170), .62, .07, 7., .6); hill((62, 138, 140), .72, .06, 9., 2.2); G = h * .76
    def plat(x0, x1): d.rectangle((w * x0, G, w * x1, h), fill=(122, 70, 52)); [d.rounded_rectangle((w * x0 + i * 46 * q + (j % 2) * 20 * q, G + 30 * q + j * 24 * q, w * x0 + i * 46 * q + 26 * q + (j % 2) * 20 * q, G + 38 * q + j * 24 * q), 4 * q, fill=(104, 58, 44)) for i in range(int((x1 - x0) * w / 46 / q) + 1) for j in range(4) if w * x0 + i * 46 * q + 46 * q < w * x1]; d.rounded_rectangle((w * x0 - 5 * q, G - 2 * q, w * x1 + 5 * q, G + 17 * q), 8 * q, fill=(92, 178, 92)); d.rounded_rectangle((w * x0 - 2 * q, G - 1 * q, w * x1 + 2 * q, G + 6 * q), 3 * q, fill=(146, 214, 118))
    plat(-.1, .13); plat(.345, 1.1)
    for i in range(3): px = w * (.155 + i * .063); d.polygon([(px, h), (px + w * .030, h * .90), (px + w * .060, h)], fill=(74, 66, 92))
    late = t > 3.4; got = t > 13.06; cx, cy = w * .80, G - 44 * q; 
    if late and not got: s_ = abs(math.cos(t * 3.2)); r = 17 * q; d.ellipse((cx - r * max(.16, s_), cy - r, cx + r * max(.16, s_), cy + r), fill=(255, 196, 40)); d.ellipse((cx - r * max(.10, s_) * .62, cy - r * .62, cx + r * max(.10, s_) * .62, cy + r * .62), fill=(255, 226, 120))
    if got:
        v = (t - 13.06) / .5
        if v < 1: [d.line((cx + math.cos(a) * (18 + 26 * v) * q, cy + math.sin(a) * (18 + 26 * v) * q, cx + math.cos(a) * (18 + 26 * v + 14 * (1 - v)) * q, cy + math.sin(a) * (18 + 26 * v + 14 * (1 - v)) * q), fill=(255, 250, 220), width=5 * q) for a in np.linspace(0, TAU, 9)[:-1]]
    x, y, ang = ball_at(t); R = 29 * q; bx, by = w * x, G - 2 * q - R - y * h * 1.0; ang = -ang * .0
    d.ellipse((bx - R, by - R, bx + R, by + R), fill=(88, 62, 214)); d.ellipse((bx - R * .78, by - R * .86, bx + R * .30, by + R * .10), fill=(112, 88, 234)); lo = -1 if t < 3.4 else (1 if t > 12.25 else 0); wide = 1.25 if t < 3.4 and t > 1.0 else 1.
    for sx in (-1, 1): ex, ey = bx + sx * R * .34 + lo * R * .16, by - R * .10; r = R * .25 * wide; d.ellipse((ex - r, ey - r * 1.15, ex + r, ey + r * 1.15), fill=(255, 255, 255)); r2 = R * .125; px = ex + lo * r * .40; py = ey + (r * .35 if t < 3.4 and t > 1.6 else 0); d.ellipse((px - r2, py - r2, px + r2, py + r2), fill=(24, 20, 48))
    my = by + R * .42
    if t < 3.4 and t > 1.0: d.ellipse((bx + lo * R * .16 - R * .13, my - R * .10, bx + lo * R * .16 + R * .13, my + R * .17), fill=(38, 22, 92))
    else: d.arc((bx + lo * R * .16 - R * .24, my - R * .24, bx + lo * R * .16 + R * .24, my + R * .14), 20, 160, fill=(38, 22, 92), width=int(4 * q))
    lost = t < 3.4 and y < -.30
    for i in range(3):
        hx, hy, r = w * .075 + i * 44 * q, h * .085, 15 * q; c = (232, 62, 74) if not (lost and i == 2) else (196, 128, 124); P = [(hx + r * 1.05 * (16 * math.sin(a) ** 3) / 16, hy - r * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 15) for a in np.linspace(0, TAU, 60)]; d.polygon(P, fill=c)
    a = np.asarray(im.resize((W, H), Image.LANCZOS), "f4") / 255; return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def module(ox, magnet, M):
    """a joystick module, its front open: track and brush or magnet and sensor"""
    G = []; add = lambda o, loc=(0, 0, 0), par=None: (setattr(o, "location", (ox + loc[0], loc[1], loc[2]) if par is None else loc), par and setattr(o, "parent", par), G.append(o), o)[-1]
    # circuit board with pads, tracks and nine lamps
    add(obj("pcb", prism(rrect(58, 46, 3, 8), -1.6, 0, "pcb", .15, 2), M["pcb"], 40), (0, -3, 0)); rng = np.random.default_rng(5)
    for i in range(26):
        sx = (-1, 1)[i % 2]; x0, y0 = sx * rng.uniform(13, 27), rng.uniform(-18, 16); P = [(x0, y0), (x0 + sx * rng.uniform(-5, 0), y0 + rng.uniform(-4, 4))]; P.append((P[1][0], max(-23, min(17, P[1][1] + rng.uniform(-9, 9))))); add(tube([(a, b, .03) for a, b in P], .22, "trace", False, 4, M["trace"])); add(obj("pad", lathe([(0, .0), (.62, .0), (.58, .12), (0, .14)], 24), M["tin"], 60), (*P[0], 0))
    for i in range(12): sx = (-1, 1)[i % 2]; q = (sx * (16.5 + 4.2 * (i // 2 % 3)), -4 + 7.0 * (i // 6) + 1.2 * (i % 3), 0); add(obj("smd", box(2.0, 1.15, .9, .08, 2), M["smd"] if i % 3 else M["chip"], 40), (q[0], q[1], .45)); [add(obj("end", box(.42, 1.2, .95, .08, 2), M["tin"], 40), (q[0] + e * .95, q[1], .47)) for e in (-1, 1)]
    leds = []
    for i in range(9): m = mat("led", (.9, .87, .8), .35, 0, Emission_Color=(1., .20, .008), Emission_Strength=0.); add(obj("led", box(2.3, 2.0, 1.3, .25, 3), m, 40), ((i - 4) * 3.7, -20.0, .65)); [add(obj("end", box(.4, 2.05, .9, .1, 2), M["tin"], 40), ((i - 4) * 3.7 + e * 1.18, -20.0, .45)) for e in (-1, 1)]; leds.append(m)
    add(obj("zero", prism([(0, -1.3), (1.15, .7), (-1.15, .7)], 0, .06, "zero"), M["white"]), (0, -17.3, 0))          # the middle is marked on the board
    # stamped steel body
    add(obj("body", box(17, 17, 12, .7, 4), M["steel"], 40), (0, 0, 7.4)); add(obj("lip", lathe([(6.2, 0), (7.4, 0), (7.3, .9), (6.6, 1.3), (6.2, .9)], 90), M["steel"], 60), (0, 0, 13.3)); add(obj("pit", lathe([(0, 0), (6.3, 0), (6.3, .1), (0, .1)], 60), M["black"], 40), (0, 0, 13.45)); [add(obj("tab", box(2.0, .5, 5, .1, 2), M["steel"], 40), (sx * 5.6, sy * 8.6, .9)) for sx in (-1, 1) for sy in (1,)]
    # the stick
    E = link(D.objects.new("stick", None)); E.location = (ox, 0, 9.0); add(obj("boot", lathe([(0, 4.0), (5.0, 4.2), (4.2, 6.0), (2.9, 7.2), (2.5, 8.)], 80), M["black"], 60), (0, 0, 0), E); add(obj("post", lathe([(0, 3), (2.3, 3), (2.3, 13.5), (0, 13.5)], 60), M["black"], 40), (0, 0, 0), E); cap = lathe([(0, 13.3), (4.5, 13.3), (8.6, 14.4), (9.5, 15.6), (9.55, 16.6), (9.0, 17.3), (8.2, 17.4), (7.4, 16.9), (5.0, 16.3), (0, 16.1)], 140); add(obj("cap", cap, M["rub"], 50), (0, 0, 0), E); [add(obj("grip", box(.42, 1.1, 2.0, .12, 2), M["rub"], 40), (9.45 * math.cos(a), 9.45 * math.sin(a), 15.9), E).__setattr__("rotation_euler", (0, 0, a + math.pi / 2)) for a in np.linspace(0, TAU, 49)[:-1]]
    # the open housing on the front
    hs = prism(rrect(19, 17.4, 2.4, 8), 0, 4.2, "hs", .3, 3); o = add(obj("hous", hs, M["house"], 40), (0, -8.2, TZ)); o.rotation_euler = (math.pi / 2, 0, 0); o2 = obj("cut", lathe([(0, 0), (8.3, 0), (8.3, 4), (0, 4)], 100)); o2.rotation_euler = (math.pi / 2, 0, 0); o2.location = (ox, TY + .12, TZ); bpy.context.view_layer.update(); mods(o, ("BOOLEAN", {"object": o2, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(o2); shade(o, 40)
    X = link(D.objects.new("axle", None)); X.location = (ox, TY, TZ); S["ax" + ("m" if magnet else "b")] = X; S["st" + ("m" if magnet else "b")] = E
    if not magnet:
        # black horseshoe of carbon on silver, as a picture that is worn away
        na, nr = 181, 13; a = np.linspace(-math.radians(138), math.radians(138), na); r = np.linspace(R0, R1, nr); A, R = np.meshgrid(a, r); g = grid(na, nr, "track"); setv(g, np.stack([R * np.sin(A), 0 * A - .02, R * np.cos(A)], -1).reshape(-1, 3)); im = S["tim"] = D.images.new("track", 1104, 96, float_buffer=True); im.colorspace_settings.name = "Linear Rec.709"; rm = S["rim"] = D.images.new("trackr", 1104, 96, float_buffer=True); rm.colorspace_settings.name = "Non-Color"; m = mat("carbon", (.02, .02, .02), .4); n, l, b = nodes(m); uv = N(n, "UVMap"); uv.uv_map = "UVMap"
        for I, s in ((im, "Base Color"), (rm, None)):
            x = N(n, "TexImage"); x.image = I; x.interpolation = "Cubic"; l.new(uv.outputs[0], x.inputs[0])
            if s: l.new(x.outputs[0], b.inputs[s])
            else: sp = N(n, "SeparateColor"); l.new(x.outputs[0], sp.inputs[0]); l.new(sp.outputs[0], b.inputs["Roughness"]); l.new(sp.outputs[1], b.inputs["Metallic"])
        o = add(obj("track", g, m), (0, TY + .1, TZ)); o.visible_shadow = False
        for sx in (-1, 1): q = math.radians(128) * sx; add(obj("rivet", lathe([(0, 0), (1.15, 0), (1.05, .35), (.5, .5), (0, .5)], 40), M["tin"], 60), (5.85 * math.sin(q), TY + .05, TZ + 5.85 * math.cos(q))).rotation_euler = (math.pi / 2, 0, 0)
        add(obj("hub", lathe([(0, 0), (2.9, 0), (2.9, .9), (2.6, 1.15), (0, 1.15)], 70), M["white"], 50), (0, 0, 0), X).rotation_euler = (math.pi / 2, 0, 0); add(obj("slot", box(1.1, .5, 3.2, .1, 2), M["black"], 40), (0, -1.05, 0), X); add(obj("arm", prism([(-1.9, 1.6), (1.9, 1.6), (1.65, 4.5), (-1.65, 4.5)], 0, .22, "arm", .05, 2), M["cop"], 40), (0, -.95, 0), X).rotation_euler = (math.pi / 2, 0, 0)
        for i, r in enumerate(FING): add(tube(spline([(-1.3 + .0 * i, -1.06, 3.9 if i == 0 else 4.3), (-1.0, -1.10, r - .25), (-.3, -.85, r), (.35, -.10, r), (.9, -.50, r)], 8), .24, "fing", False, 6, M["cop"]), (0, 0, 0), X)
    else:
        # a round magnet, north red and south blue, and the sensor under it behind a gap
        for s, m in ((-1, M["red"]), (1, M["blue"])): a = np.linspace(-math.pi / 2, math.pi / 2, 50); P = [(4.3 * math.sin(v) * 1., 4.3 * math.cos(v)) for v in a]; q = prism(P[::-1], 0, 2.6, "mag", .22, 3); o = add(obj("mag", q, m, 40), (0, .1, 0), X); o.rotation_euler = (math.pi / 2, 0 if s < 0 else math.pi, 0); o.location = (0, .1, .0) if s < 0 else (0, .1, 0)
        add(obj("pin", lathe([(0, 0), (1.25, 0), (1.25, 3.2), (1.0, 3.45), (0, 3.45)], 50), M["steel"], 50), (0, .1, 0), X).rotation_euler = (math.pi / 2, 0, 0); add(obj("sens", box(4.6, 2.4, 1.3, .18, 3), M["chip"], 40), (0, TY - 1.0, TZ - 7.15)); [add(obj("leg", box(.55, .5, 1.6, .08, 2), M["tin"], 40), (k * 1.4, TY - 1.9, TZ - 7.7)) for k in (-1, 0, 1)]; S["fl"] = []
        for i, c in enumerate((1.0, 1.55, 2.25, 3.05)):
            for sx in (-1, 1): a = np.linspace(-.5 * math.pi, .5 * math.pi, 41); P = [(sx * (.35 + .25 * i + 3.0 * c * .82 * math.cos(v) ** 1. ), -1.2, (4.25 + .55 * c) * math.sin(v) * (1. + .0 * c)) for v in a]; o = add(tube(P, .11, "field", False, 6, M["glow"][i]), (0, 0, 0), X); o.visible_shadow = False; S["fl"].append(o)
    return G, leds
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bg = hexc(BG); world("studio", .55, rot=1.1, tint=(1., .98, .96), bg=bg); rng = np.random.default_rng(2)
    S["te"] = next(t for t in np.arange(.5, 3.4, .004) if .64 - .078 * (t - .20) - .030 * (t - .20) ** 2 - .010 * math.sin((t - .20) * 9) * min(1, t - .20) <= .335)
    wh = grime(mat("shell", (.86, .84, .80), .36, 0, Coat_Weight=.25, Coat_Roughness=.25), 3., .03); dk = mat("rubber", (.022, .022, .026), .62, 0, Sheen_Weight=.2); og = mat("orange", hexc("#ff6a1f"), .34, 0, Coat_Weight=.4); gy = mat("grey", (.20, .21, .25), .45)
    # desk
    fl = obj("floor", box(900, 900, 2), mat("floor", bg, .62, 0)); fl.location = (0, 0, -3.1 * K - 1.); S["A"] = [fl]; A = S["A"]; z = np.load(os.path.join(HERE, "..", "data", "pad.npz")); P = S["pad"] = link(D.objects.new("pad", None)); P.location = (0, -2.2, 0); P.scale = (K,) * 3; P.rotation_euler = (.10, 0, 0)
    me = D.meshes.new("pad"); V, F = z["V"].astype("f4"), z["F"]; me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 3, "i4")); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.update(calc_edges=True); b_ = bmesh.new(); b_.from_mesh(me); bmesh.ops.recalc_face_normals(b_, faces=b_.faces); [bmesh.ops.smooth_vert(b_, verts=b_.verts, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True) for _ in range(3)]; b_.to_mesh(me); b_.free(); me.materials.append(wh); o = link(D.objects.new("pad", me)); o.parent = P; A.append(o); ad = lambda o, loc, par=P: (setattr(o, "parent", par), setattr(o, "location", loc), A.append(o), o)[-1]; n, l, b = nodes(wh); tc = N(n, "TexCoord"); sx_ = N(n, "SeparateXYZ"); l.new(tc.outputs["Object"], sx_.inputs[0]); cm = N(n, "Math"); cm.operation = "GREATER_THAN"; cm.inputs[1].default_value = -.12; l.new(sx_.outputs[2], cm.inputs[0]); mx = N(n, "Mix"); mx.data_type = "RGBA"; l.new(cm.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (.17, .18, .22, 1); mx.inputs[7].default_value = (.86, .84, .80, 1); l.new(mx.outputs[2], b.inputs["Base Color"])
    S["js"] = []
    for sx, sy in STICKS:
        ad(obj("well", lathe([(0, .0), (1.5, .0), (1.5, .05), (0, .05)], 60), dk, 40), (sx, sy, .56)); E = link(D.objects.new("js", None)); E.parent = P; E.location = (sx, sy, .55); S["js"].append(E); ad(obj("dome", lathe([(0, .62), (.5, .60), (.95, .36), (1.14, 0), (1.1, -.1)], 70), dk, 60), (0, 0, 0), E); ad(obj("post", lathe([(0, .5), (.42, .5), (.40, 1.15), (0, 1.15)], 40), dk, 40), (0, 0, 0), E); ad(obj("cap", lathe([(0, 1.05), (.55, 1.07), (.93, 1.20), (1.04, 1.34), (1.04, 1.46), (.97, 1.55), (.86, 1.56), (.74, 1.48), (.4, 1.43), (0, 1.42)], 100), og, 50), (0, 0, 0), E); [ad(obj("g", box(.05, .10, .2, .015, 2), og, 40), (1.04 * math.cos(a), 1.04 * math.sin(a), 1.39), E).__setattr__("rotation_euler", (0, 0, a + math.pi / 2)) for a in np.linspace(0, TAU, 41)[:-1]]
    for i, (x, y) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))): ad(obj("btn", lathe([(0, .30), (.30, .29), (.46, .20), (.50, 0), (.5, -.4)], 60), (dk, og, dk, dk)[i], 50), (4.75 + x * .98, 1.55 + y * .98, 1.28))
    for r in (0, math.pi / 2): o = ad(obj("dpad", box(2.55, .84, .62, .14, 4), dk, 40), (-2.35, -1.05, 1.30)); o.rotation_euler = (0, 0, r)
    for x in (-1.15, 1.15): ad(obj("menu", prism(rrect(.78, .32, .15, 8), 0, .14, "menu", .05, 2), dk, 40), (x - .3, 2.15, 1.24))
    for sx in (-1, 1): o = ad(obj("bump", prism(rrect(3.9, 1.0, .45, 8), -.5, .5, "bump", .22, 4), gy, 40), (sx * 4.55, 3.38, .55)); o.rotation_euler = (.25, 0, -sx * .22)
    decal("logo", lambda u, v: (-1.75 + 2.9 * u, .78 + (v - .5) * .736, 1.300 + 0 * u), hexc("#ff6a1f"), .4, 0, 40, 10, P); A.append(bpy.context.scene.collection.objects[-1])
    # the screen
    T = S["mon"] = link(D.objects.new("mon", None)); T.location = (0, 10.2, 7.9); T.rotation_euler = (-.10, 0, 0); fr = obj("frame", prism(rrect(18.6, 15.8, 1.1, 10), 0, 1.3, "frame", .28, 4), dk, 40); fr.rotation_euler = (math.pi / 2, 0, 0); fr.parent = T; A.append(fr); im = S["im"] = D.images.new("game", 560, 470, float_buffer=True); im.colorspace_settings.name = "Linear Rec.709"; m = mat("game", (0, 0, 0), .22, 0, Coat_Weight=.5, Coat_Roughness=.05); n, l, b = nodes(m); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; x = N(n, "TexImage"); x.image = im; x.interpolation = "Cubic"; l.new(uv.outputs[0], x.inputs[0]); l.new(x.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .92; g = grid(2, 2, "scr"); setv(g, np.array([(-8.75, -1.315, -7.34), (8.75, -1.315, -7.34), (-8.75, -1.315, 7.34), (8.75, -1.315, 7.34)])); o = obj("scr", g, m); o.parent = T; A.append(o); o = obj("foot", prism(rrect(11, 6, 1.4, 10), 0, .5, "foot", .15, 3), dk, 40); o.location = (0, 11.5, -3.1 * K); A.append(o); o = obj("leg", box(3.2, .9, 4.4, .3, 3), dk, 40); o.location = (0, 11.2, -1.8); A.append(o)
    # the two modules
    M = dict(pcb=mat("pcb", hexc("#123f38"), .36, 0, Coat_Weight=.5), trace=mat("trace", hexc("#1f6a5c"), .35), tin=grime(mat("tin", (.80, .80, .78), .28, .9), 2., .05), smd=mat("smd", hexc("#b9926a"), .5), chip=mat("chip", (.03, .03, .035), .42), steel=grime(mat("steelm", (.70, .71, .72), .27, .92), .5, .06), black=mat("blackp", (.03, .03, .033), .45), rub=mat("capr", hexc("#ff6a1f"), .48, 0, Sheen_Weight=.2), house=mat("house", hexc("#e9e4d6"), .42, 0, Coat_Weight=.2), white=mat("hub", (.86, .85, .82), .4), cop=mat("cop", (.93, .47, .22), .25, .9), red=mat("north", hexc("#e5322d"), .32, 0, Coat_Weight=.4), blue=mat("south", hexc("#2763d8"), .32, 0, Coat_Weight=.4), glow=[mat("fl", (.04, .16, .80), .5, 0, Emission_Color=(.05, .22, 1.), Emission_Strength=(.55, .40, .28, .18)[i]) for i in range(4)])
    S["B"], S["lb"] = module(OB, False, M); S["C"], S["lc"] = module(OC, True, M); G = np.meshgrid(np.linspace(-138, 138, 1104), np.linspace(R0, R1, 96)); S["pa"], S["pr"] = G; nz = lambda k: np.asarray(Image.fromarray((rng.random((96 // k + 2, 1104 // k + 2)) * 255).astype("u1")).resize((1104, 96), Image.BICUBIC), "f4") / 255; S["nz"] = nz(3) * .5 + nz(9) * .5; S["nz2"] = nz(24)
    # black dust: falls while the brush runs, stays in the housing and on the board
    b_ = bmesh.new(); bmesh.ops.create_icosphere(b_, subdivisions=1, radius=1.); me = D.meshes.new("dust"); b_.to_mesh(me); b_.free(); me.materials.append(M["black"]); S["dust"] = []
    for i in range(240): o = link(D.objects.new("dust", me)); S["dust"].append((o, rng.uniform(3.85, 6.6), rng.uniform(-1, 1), rng.normal(0, 1, 3), rng.uniform(.09, .24), rng.random()))
    S["B"] += [q[0] for q in S["dust"]]
    for ox, k in ((OB, "B"), (OC, "C")): w_ = obj("wallm", box(700, 2, 500), mat("wallm", bg, .9, 0, Emission_Color=bg, Emission_Strength=.12)); w_.location = (ox, 120, 0); f_ = obj("flm", box(290, 300, 2), mat("flm", bg, .7, 0)); f_.location = (ox, 40, -12); S[k] += [w_, f_]
    S["LA"] = [area((-26, -18, 34), (0, 2, 2), 18, 9000, (1., .97, .92)), area((28, -10, 22), (0, 0, 2), 16, 3600, (.92, .95, 1.)), area((0, 34, 30), (0, 4, 6), 20, 4200, (1., 1., 1.))]; S["LB"] = [q for ox in (OB, OC) for q in (area((ox - 44, -60, 62), (ox, 0, 8), 34, 52000, (1., .97, .93)), area((ox + 60, -40, 30), (ox, 0, 8), 30, 20000, (.93, .96, 1.)), area((ox, 52, 60), (ox, 0, 10), 34, 30000, (1., 1., 1.)))]
    S["cam"] = Cam(40)
def track(t):
    """the black track and its grooves"""
    a, r, nz = S["pa"], S["pr"], S["nz"]; w = worn(t); d = np.zeros_like(a)
    for i, f in enumerate(FING): L = 31 + 2 * i; g = np.exp(-((r - f) / (.10 + .13 * w)) ** 2) * np.clip((L - np.abs(a)) / 4, 0, 1); d = np.maximum(d, g)
    d = np.maximum(d, np.exp(-((r - 5.85) / .85) ** 4) * np.exp(-((a + 2) / 13) ** 2) * np.clip(w * 1.9 - .9, 0, 1)); d = np.clip((d * (.25 + 1.5 * w) - .62 * nz) * 2.6, 0, 1) * min(1., w * 3); k = (.016 + .012 * nz + .010 * S["nz2"])[..., None] * np.array([1., 1., 1.1]); s = np.array([.74, .70, .62]) * (.72 + .28 * nz)[..., None]; put_image(S["tim"], k * (1 - d[..., None]) + s * d[..., None]); put_image(S["rim"], np.stack([.46 - .14 * d, .8 * d, 0 * d], -1))
def frame(t):
    t = t if t < GAP[0] else t + GAP[1]; w = math.sin;          # the look at the restless lamp is cut short
    k = max(i for i, c in enumerate(CUTS) if t >= c - 1e-6); cam = S["cam"]; [setattr(o, "hide_render", k not in (0, 3)) for o in S["A"]]; [setattr(o, "hide_render", k != 1) for o in S["B"]]; [setattr(o, "hide_render", k != 2) for o in S["C"]]; [setattr(o, "hide_render", k not in (0, 3)) for o in S["LA"]]; [setattr(o, "hide_render", not ((k == 1 and i < 3) or (k == 2 and i >= 3))) for i, o in enumerate(S["LB"])]
    if k in (0, 3):
        put_image(S["im"], game(t)); S["js"][0].rotation_euler = (0, tilt(t), 0)
        if k == 0: d = io(seg(t, 0, 3.4)); cam.at((lerp(6., .6, d), lerp(-41, -31, d), lerp(28, 22, d)), (lerp(.2, -.3, d), lerp(1.6, 3.4, d), lerp(3.0, 4.8, d)), 43, focus=(0, 4, 4), fstop=5.6)
        else: d = io(seg(t, 11.7, 14.)); cam.at((lerp(-3, -6.5, d), lerp(-38, -42, d), lerp(26, 29, d)), (0, 1.6, lerp(3.5, 3.0, d)), 43, focus=(0, 4, 4), fstop=5.6)
        return
    s = "b" if k == 1 else "m"; a = tilt(t); q = reading(t); S["st" + s].rotation_euler = (0, a, 0); tr = .012 * w(t * 90) * float(ss((t - 6.8) / .4)) if k == 1 else 0.; S["ax" + s].rotation_euler = (0, a * 1.28 + tr, 0)
    for i, m in enumerate(S["lb"] if k == 1 else S["lc"]): e = math.exp(-((i - 4 - 4 * q) / .55) ** 2); b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Strength"].default_value = 2.4 * e; b.inputs["Base Color"].default_value = (*(np.array([.36, .35, .34]) * (1 - .9 * e) + np.array([1., .22, .01]) * .9 * e), 1)
    if k == 1:
        track(t)
        for o, t0, x, v, r, p in S["dust"]:
            u = t - t0; f = FING[int(p * 2.99)]; an = math.radians(30) * x; x0, z0 = f * w(an), f * math.cos(an); o.hide_render = bool(u < 0)
            if u < 0: continue
            stay = p < .45; zf = -(8.05 ** 2 - min(7.9, abs(x0 + v[0] * .8)) ** 2) ** .5 + abs(v[2]) * .5; X = x0 + v[0] * .8 * min(1, u * 2); Z = z0 - 60 * u * u - abs(v[1]) * u
            if stay: Z = max(Z, zf); Y = -.5 - .25 * abs(v[1])
            else: Y = -1.0 - min(1, u * 2) * (1.2 + 1.4 * abs(v[1])); Z = max(Z, -TZ + r)
            o.location = (OB + X, TY + Y, TZ + Z); o.scale = (r, r * (.8 + .3 * abs(v[0])), r * .8)
        d = io(seg(t, 3.4, 6.2)); e = io(seg(t, 6.3, 7.7)); cam.at((OB + lerp(lerp(26, 12, d), 5, e), lerp(lerp(-104, -92, d), -62, e), lerp(lerp(34, 26, d), 20, e)), (OB + lerp(lerp(0, 0, d), -1.5, e), -6, lerp(lerp(10.5, 10.5, d), 6.4, e)), 36, focus=(OB, TY - 1, TZ), fstop=9.)
    else: d = io(seg(t, 9.0, 11.7)); cam.at((OC + lerp(-16, -4, d), lerp(-84, -74, d), lerp(24, 20, d)), (OC, -6, lerp(10., 8.6, d)), 36, focus=(OC, TY - 1, TZ), fstop=9.)
