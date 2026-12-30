"""Still, an advertisement for kaapa: four shops on one shelf. The same jumper four times, each with its own price label. Unit: centimetres, x right, z up, camera from -y."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont
DUR = 1; SPP = 110; SIZE = (1080, 1350); S = {}; WALL = "#ff9a7d"
ROWS = [("About You", "33,92", -19.5, 38.), ("Only", "29,99", 19.5, 38.), ("Weekend", "24,59", -19.5, 0.), ("Modivo", "18,99", 19.5, 0.)]      # ONLY jumper Elsa 15210667 grey, looked up in the shops on 30 Dec 2026
FT = os.path.join(HERE, "..", "fonts"); HX, HY = 15.6, 12.6
def knit():
    """plain knitting, 3.6 stitches to the centimetre, grey melange yarn; colour and height, tiles"""
    n, p = 60, 26; g = n * p; R = np.random.default_rng(5); y, x = np.mgrid[0:g, 0:g] / p; ix, iy = np.floor(x), np.floor(y); fx, fy = x - ix - .5, y - iy; h = np.zeros((g, g)); from scipy.ndimage import gaussian_filter as gf
    for sg in (-1, 1):
        for k in (-1, 0, 1):
            v = fy - k; c = sg * (.10 + .30 * np.clip(v, -.2, 1.2) ** 1.0); w = np.clip(1 - ((fx - c) / .215) ** 2, 0, 1); e = np.clip((v + .22) / .25, 0, 1) * np.clip((1.22 - v) / .25, 0, 1); h = np.maximum(h, np.sqrt(w) * (.55 + .45 * np.sin(np.clip((v + .1) / 1.2, 0, 1) * np.pi)) * e)
    f = lambda s: (lambda q: q / q.std())(gf(R.normal(0, 1, (g, g)), s, mode="wrap")); fine, mid = f((3.4, 1.0)), f((9, 9)); fleck = np.clip(f((3.0, 1.3)) - 1.1, 0, 2); t = .034 + .008 * mid + .010 * fine + .085 * fleck; c = np.clip(t[..., None] * np.array([1., 1.01, 1.05]) * (.22 + .78 * h[..., None]), 0, 1) ** (1 / 2.2)
    Image.fromarray((c * 255).astype("u1")).save("/tmp/kn-c.png"); Image.fromarray((np.clip(h * .85 + .05 * fine, 0, 1) * 255).astype("u1")).save("/tmp/kn-h.png")
def wool(rib=False):
    m = mat("wool", (.1, .1, .1), .95, 0, Sheen_Weight=.55, Sheen_Roughness=.45, Specular_IOR_Level=.15); n, l, b = nodes(m); u = N(n, "UVMap"); u.uv_map = "UVMap"; mp = N(n, "Mapping"); k = 3.6 / 60; mp.inputs["Scale"].default_value = (k, k, 1); tc, th = N(n, "TexImage"), N(n, "TexImage"); tc.image = image("/tmp/kn-c.png", False); th.image = image("/tmp/kn-h.png"); l.new(u.outputs[0], mp.inputs[0]); l.new(mp.outputs[0], tc.inputs[0]); l.new(mp.outputs[0], th.inputs[0]); l.new(tc.outputs[0], b.inputs["Base Color"])
    B = N(n, "Bump"); B.inputs["Strength"].default_value = 1.; B.inputs["Distance"].default_value = .10; l.new(th.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
def setuv(me, UV): vi = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", vi); me.uv_layers["UVMap"].data.foreach_set("uv", UV[vi].astype("f4").ravel())
def jumper(m, seed, H, collar, lab):
    """a folded jumper: soft slab of two layers with a crease all round; the uppermost one shows its neckline. Returns a parent object"""
    R = np.random.default_rng(seed); ph = R.uniform(0, 6.28, 12); G = link(D.objects.new("J", None)); nt, ns = 560, 200; th = np.linspace(0, 2 * np.pi, nt); e = 2 / 5.2; ox, oy = HX * np.sign(np.cos(th)) * np.abs(np.cos(th)) ** e, HY * np.sign(np.sin(th)) * np.abs(np.sin(th)) ** e
    top = np.concatenate([np.linspace(1, 0, 90)[:-1], np.zeros(80), np.linspace(0, .6, 31)]); phi = np.concatenate([np.zeros(89), np.linspace(0, np.pi, 80), np.full(31, np.pi)]); rad = H / 2
    def shape(ox, oy, tp, ph_):
        fr = np.clip(-oy / HY, 0, 1); groove = 1.05 * np.exp(-((ph_ - 1.62 - .06 * np.sin(ox * .35 + ph[0])) / .15) ** 2) + .30 * np.exp(-((ph_ - .82) / .11) ** 2) * (.4 + .6 * np.sin(ox * .13 + ph[1]) ** 2) + .30 * np.exp(-((ph_ - 2.35) / .11) ** 2); d = rad * (1 - np.sin(ph_)) * 1.05 + groove
        fx, fy = 1 - d / HX, 1 - d / HY; k = (1 - tp); x, y = ox * fx * k, oy * fy * k; z = rad * (1 + np.cos(ph_)); up = np.clip((np.cos(ph_) + 1) / 2, 0, 1); r = ((np.abs(x) / HX) ** 4 + (np.abs(y) / HY) ** 4) ** .25
        z = z + up * (.42 * np.sin(x * .21 + ph[2]) * np.cos(y * .17 + ph[3]) + .16 * np.sin(x * .5 + y * .32 + ph[4]) - .75 * np.clip(r - .45, 0, 1) ** 2 * 2.2); y = y + (.38 * np.sin(ox * .23 + ph[5]) + .16 * np.sin(ox * .61 + ph[6] + ph_)) * np.sin(ph_) * np.sign(oy) ; x = x + .35 * np.sin(oy * .25 + ph[7] + ph_ * .8) * np.sin(ph_); return x, y, z
    O = np.meshgrid(np.arange(nt), np.arange(ns)); ti, si = O[0].ravel(), O[1].ravel(); X, Y, Z = shape(ox[ti], oy[ti], top[si], phi[si]); cx, cy, ra, rb = .2, -4.7, 7.4, 5.3
    q = np.hypot((X - cx) / ra, (Y - cy) / rb)
    if collar:                                                     # shoulder seams from the neckline to the sides
        ds = Y - (cy + 1.2 + .30 * (np.abs(X) - 7.) - .02 * (np.abs(X) - 7.) ** 2); Z = Z + (si < 110) * np.clip((np.abs(X) - 6.6) / .8, 0, 1) * (.16 * np.exp(-((ds - .16) / .16) ** 2) - .16 * np.exp(-((ds + .10) / .10) ** 2))
    if collar: Z = np.where(si < 100, Z - 1.7 * np.clip((1.02 - q) / .22, 0, 1) ** 2 * (3 - 2 * np.clip((1.02 - q) / .22, 0, 1)), Z)
    me = grid(nt, ns, "body"); setv(me, np.stack([X, Y, Z], 1)); arc = phi[si] * rad; side = (np.abs(ox[ti]) / HX > np.abs(oy[ti]) / HY) & (si > 92); UA, UB = np.stack([Y + 40, np.abs(X) + arc], 1), np.stack([X, Y - arc * np.sign(-oy[ti] + 1e-6)], 1); vi = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", vi); pick = np.repeat(side[vi].reshape(-1, 4).mean(1) > .5, 4)[:, None]; me.uv_layers["UVMap"].data.foreach_set("uv", np.where(pick, UA[vi], UB[vi]).astype("f4").ravel()); obj("body", me, m).parent = G
    if collar:
        na, nb = 1500, 26; A, B_ = np.meshgrid(np.linspace(0, 2 * np.pi, na), np.linspace(0, 1, nb)); A, B_ = A.ravel(), B_.ravel(); w = 2.0; f = B_; rr = 1 + (f - .5) * w / 6.2; xx, yy = cx + ra * rr * np.cos(A), cy + rb * (1 + (f - .5) * w / 4.6) * np.sin(A); base = H + .42 * np.sin(xx * .21 + ph[2]) * np.cos(yy * .17 + ph[3]) + .16 * np.sin(xx * .5 + yy * .32 + ph[4]) - .75 * np.clip(((np.abs(xx) / HX) ** 4 + (np.abs(yy) / HY) ** 4) ** .25 - .45, 0, 1) ** 2 * 2.2
        hump = np.sqrt(np.clip(1 - (2 * f - 1) ** 4, 0, 1)); rib = np.abs(np.sin(A * 58)) ** .7; zz = base - .35 + (.62 + .16 * rib) * hump - .55 * (1 - f) ** 3; me = grid(na, nb, "rib"); setv(me, np.stack([xx, yy, zz], 1)); setuv(me, np.stack([A * 6.2, f * w], 1)); obj("rib", me, m).parent = G
        t = obj("label", box(2.7, .05, 1.5, .02), lab); t.location = (cx + .1, cy + rb * .62, H - .98); t.rotation_euler = (-1.22, 0, .04); t.parent = G
    return G
def label(k, shop, price):
    W, H, best = 1900, 820, k == 3; im = Image.new("RGB", (W, H), "#9e1b32" if best else "#fbfaf6"); d = ImageDraw.Draw(im); ink = "#ffffff" if best else "#141416"; a, b, c = (ImageFont.truetype(FT + "/" + f, s) for f, s in (("kaapa-pdf-bold.ttf", 176), ("kaapa-pdf-display.ttf", 380), ("kaapa-pdf-display.ttf", 200)))
    d.text((90, 66), shop, font=a, fill=ink); b_ = d.textbbox((0, 0), price, font=b); d.text((84 - b_[0], 740 - b_[3]), price, font=b, fill=ink); e_ = d.textbbox((0, 0), "€", font=c); d.text((84 + b_[2] - b_[0] + 46, 740 - e_[3] - (b_[3] - 0) + b_[3]), "€", font=c, fill=ink); p = f"/tmp/shelf-{k}.png"; im.save(p); return p
def scene():
    knit(); world("studio", .62, rot=2.2, tint=(1., .985, .97)); sc = bpy.context.scene; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; w = wool(); lab = mat("woven", "#f3efe6", .7)
    wl = mat("wall", WALL, .92); n, l, b = nodes(wl); ns = N(n, "TexNoise"); ns.inputs["Scale"].default_value = 90; ns.inputs["Detail"].default_value = 6; c = N(n, "TexCoord"); l.new(c.outputs["Generated"], ns.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .12; B.inputs["Distance"].default_value = .15; l.new(ns.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); o = obj("wall", box(500, 1, 400), wl); o.location = (0, 15.5, 40)
    bd = mat("board", "#f7f3ea", .42, 0, Coat_Weight=.25, Coat_Roughness=.2); grime(bd, .4, .08); rail = mat("rail", "#e9e6df", .3); clearm = mat("bezel", "#202126", .35)
    for z in (0., 38.):
        o = obj("shelf", prism(rrect(96, 31, .5, 6), z - 3.4, z, "shelf", .25, 4), bd, 40); o.location = (0, -.2, 0)
    k = 0
    for i, (shop, price, x, z) in enumerate(ROWS):
        for j, (H, sd) in enumerate(((6.6, 1), (6.4, 2), (6.5, 3))):
            G = jumper(w, 40 + i * 7 + sd, H, j == 2, lab); R = random.Random(i * 5 + j); G.location = (x + R.uniform(-.5, .5), .2 + R.uniform(-.6, .4), z + .05 + j * 6.05); G.rotation_euler = (0, 0, R.uniform(-.03, .03))
        cm = mat(f"lab{i}", (1, 1, 1), .38); n, l, b = nodes(cm); u = N(n, "UVMap"); u.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = image(label(i, shop, price), False); t.extension = "EXTEND"; t.interpolation = "Cubic"; l.new(u.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs["Base Color"])
        W, HH = 19.6, 8.46; P = link(D.objects.new("P", None)); P.location = (x, -16.6, z - 4.25); P.rotation_euler = (math.radians(-9), 0, 0); f = obj("frame", (lambda me: (me.transform(Matrix.Rotation(math.pi / 2, 4, "X")), me)[1])(prism(rrect(W + .9, HH + .9, .7, 8), -.45, .45, "frame", .15, 3)), clearm if i != 3 else mat("bezelr", "#6e1022", .35), 40); f.parent = P
        me = grid(2, 2, "face"); q = obj("face", me, cm); y = -.47; setv(me, np.array([(-W / 2, y, -HH / 2), (W / 2, y, -HH / 2), (-W / 2, y, HH / 2), (W / 2, y, HH / 2)])); q.parent = P
    area((-90, -120, 130), (0, 0, 24), 70, 520000, (1, .96, .91)); area((120, -90, 60), (0, 0, 20), 90, 90000, (.93, .96, 1)); area((0, -60, 170), (0, 0, 20), 60, 90000, (1, 1, 1)); S["cam"] = Cam(28)
def frame(t): S["cam"].at((9, -205, 82), (0, -4, 33.5), 26.4, focus=(0, -14, 20), fstop=5.)
def marks(): return where([(0, 0, 60), (-19.5, -16, 38), (19.5, -16, 0)])
