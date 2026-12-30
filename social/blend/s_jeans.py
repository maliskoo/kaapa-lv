"""Still: the leather patch on a pair of jeans, W32 L34. Unit: centimetres."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
DUR = 1; SPP = 96; SIZE = (1080, 1350); S = {}
FT = os.path.join(HERE, "..", "fonts")
def hz(x, y): return .10 * np.sin(x * .55 + .4) * np.cos(y * .31) + .05 * np.sin(x * .9 - y * .8 + 1.) + .035 * np.sin(y * 1.7 + x * .4)
def band(y): return .16 / (1 + np.exp(-(y + 2.62) / .035)) - .16 / (1 + np.exp(-(y - 3.05) / .035)) + .05 * np.exp(-((y + 2.50) / .10) ** 2) + .05 * np.exp(-((y - 2.93) / .10) ** 2)      # the waistband lies on top, a little thicker at the folds
def Zc(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return hz(x, y) + band(y)
def twill():
    """colour and height of right-hand twill, 3 over 1 under, 96 x 96 threads, tiles"""
    n, p = 96, 22; R = np.random.default_rng(3); g = n * p; y, x = np.mgrid[0:g, 0:g]; wx, wy = x // p, y // p; fx, fy = (x % p + .5) / p - .5, (y % p + .5) / p - .5; up = ((wx + wy) % 4) != 0                      # warp on top?
    tone = R.normal(0, 1, n); tw = R.normal(0, 1, n); slub = np.array([np.convolve(np.tile(R.normal(0, 1, n), 3), np.ones(9) / 3, "same")[n:2 * n] for _ in range(n)]).T
    hw = np.sqrt(np.clip(1 - (fx / .56) ** 2, 0, 1)); hf = np.sqrt(np.clip(1 - (fy / .56) ** 2, 0, 1)); run = np.minimum((wx + wy) % 4 - .5 + (fy + 0) * 1., 3.5 - ((wx + wy) % 4 + fy)); arch = np.clip(run / 1.0, 0, 1)
    fib = R.normal(0, 1, (g, g)); from scipy.ndimage import gaussian_filter as gf; f1 = gf(fib, (7, .9), mode="wrap"); f1 /= f1.std(); f2 = gf(fib[::-1], (.9, 7), mode="wrap"); f2 /= f2.std()
    h = np.where(up, .45 + .55 * hw * (.55 + .45 * arch), .42 * hf); h = h + .05 * np.where(up, f1, f2)
    ind = np.array([.010, .019, .055]); hi = np.array([.070, .115, .235]); w = np.clip(.26 + .11 * tone[wx] + .10 * slub[wy, wx] + .10 * f1 + .34 * (hw * arch) ** 3, 0, 1)[..., None]; warp_ = ind * (1 - w) + hi * w; weft = np.array([.52, .53, .52]) * (.80 + .07 * tw[wy] + .08 * f2)[..., None]
    c = np.where(up[..., None], warp_, weft * .60); c = np.clip(c, 0, 1) ** (1 / 2.2); Image.fromarray((c * 255).astype("u1")).save("/tmp/tw-c.png"); Image.fromarray((np.clip(h, 0, 1) * 255).astype("u1")).save("/tmp/tw-h.png")
def patchart():
    W, H = 2800, 1840; im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); f = ImageFont.truetype(FT + "/kaapa-pdf-display.ttf", 560); s = "kaapa"; b = d.textbbox((0, 0), s, font=f); d.text(((W - b[2] - b[0]) / 2, 1050 - b[1]), s, font=f, fill=255)
    f = ImageFont.truetype(FT + "/LiberationSansNarrow-Bold.ttf", 520)
    for t, x in (("W32", W * .30), ("L34", W * .70)): b = d.textbbox((0, 0), t, font=f); d.text((x - (b[0] + b[2]) / 2, 330 - b[1]), t, font=f, fill=255)
    d.line([(330, 870), (W - 330, 870)], fill=255, width=16); im.filter(ImageFilter.GaussianBlur(3)).save("/tmp/patch.png")
def stitch(p0, p1, m, step=.40, L=.31, r=.042, off=.03, seed=1):
    """a run of topstitching: each thread bulges out of the cloth and dives back in"""
    R = random.Random(seed); (x0, y0), (x1, y1) = p0, p1; D_ = math.hypot(x1 - x0, y1 - y0); n = int(D_ / step); ux, uy = (x1 - x0) / D_, (y1 - y0) / D_; c = D.curves.new("st", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 5; c.materials.append(m)
    for i in range(n):
        a = i * step + R.uniform(-.012, .012); s = c.splines.new("POLY"); q = np.linspace(0, 1, 9); s.points.add(8); s.use_smooth = True; dx = R.uniform(-.012, .012)
        for k, v in enumerate(q): d = a + v * L; x, y = x0 + ux * d - uy * dx * math.sin(math.pi * v), y0 + uy * d + ux * dx * math.sin(math.pi * v); s.points[k].co = (x, y, float(stitch.z(x, y)) + off + (.055 * math.sin(math.pi * v) ** .6 - .05), 1); s.points[k].radius = .8 + .25 * math.sin(math.pi * v)
    return link(D.objects.new("st", c))
def scene():
    twill(); patchart(); world("courtyard", .36, rot=.4, tint=(1., .98, .95)); bpy.context.scene.render.film_transparent = True; den = mat("denim", (.1, .2, .4), .86, 0, Sheen_Weight=.25, Sheen_Roughness=.5, Specular_IOR_Level=.25); n, l, b = nodes(den)
    uv = N(n, "UVMap"); uv.uv_map = "UVMap"; tc, th = N(n, "TexImage"), N(n, "TexImage"); tc.image = image("/tmp/tw-c.png", False); th.image = image("/tmp/tw-h.png"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (30 / 5.2, 18.09 / 5.2, 1); l.new(uv.outputs[0], mp.inputs[0]); l.new(mp.outputs[0], tc.inputs[0]); l.new(mp.outputs[0], th.inputs[0])
    at = N(n, "Attribute"); at.attribute_name = "fade"; no = N(n, "TexNoise"); no.inputs["Scale"].default_value = 7.; no.inputs["Detail"].default_value = 8; l.new(uv.outputs[0], no.inputs["Vector"]); ad = N(n, "Math", operation="MULTIPLY_ADD"); ad.inputs[1].default_value = .55; ad.inputs[2].default_value = -.22; l.new(no.outputs[0], ad.inputs[0]); a2 = N(n, "Math", operation="ADD"); a2.use_clamp = True; l.new(at.outputs[2], a2.inputs[0]); l.new(ad.outputs[0], a2.inputs[1]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.blend_type = "SCREEN"; mx.inputs[7].default_value = (.13, .19, .31, 1); l.new(a2.outputs[0], mx.inputs[0]); l.new(tc.outputs[0], mx.inputs[6]); l.new(mx.outputs[2], b.inputs["Base Color"])
    B = N(n, "Bump"); B.inputs["Strength"].default_value = 1.; B.inputs["Distance"].default_value = .022; l.new(th.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    nx = 900; X, Y = np.meshgrid(np.linspace(-15, 15, nx), np.linspace(-15, 3.09, nx)); X, Y = X.ravel(), Y.ravel(); Z0 = Zc(X, Y) - .42 * np.clip((Y - 2.96) / .13, 0, 1) ** 2.2; stitch.z = Zc; lines = [(-2.28, 1), (2.70, 1)]; Z0 = Z0 - sum(.05 * np.exp(-((Y - y) / .09) ** 2) for y, _ in lines) + .02 * np.sin(X * 2.1 + np.sin(X * .7) * 2) * np.exp(-((Y + 2.35) / .5) ** 2)
    me = grid(nx, nx, "denim"); setv(me, np.stack([X, Y, Z0], 1)); fade = .55 * np.exp(-((Y + 2.56) / .10) ** 2) + .50 * np.exp(-((Y - 3.0) / .10) ** 2) + .22 * np.clip(np.sin(X * 2.1 + np.sin(X * .7) * 2), 0, 1) * np.exp(-((Y + 2.45) / .35) ** 2); a = me.attributes.new("fade", "FLOAT", "POINT"); a.data.foreach_set("value", fade.astype("f4")); obj("denim", me, den)
    yarn = mat("thread", "#d98a2b", .55, 0, Sheen_Weight=.4); n, l, b = nodes(yarn); c = N(n, "TexCoord"); w = N(n, "TexWave", bands_direction="DIAGONAL"); w.inputs["Scale"].default_value = 9; w.inputs["Distortion"].default_value = 1.5; l.new(c.outputs["Object"], w.inputs[0]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .7; B.inputs["Distance"].default_value = .02; l.new(w.outputs[1], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    for (y, _), sd in zip(lines, (3, 5)): stitch((-12, y), (12, y), yarn, seed=sd, off=.01)
    for y, sd in ((-3.45, 7), (-4.05, 9)): stitch((-12, y - .0), (12, y + .5), yarn, seed=sd, off=.01)
    # leather patch: 7.0 x 4.6, soft edge, lying over the band
    W, H = 7.0, 4.6; cx, cy = .25, .22; nn = 420; P, Q = np.meshgrid(np.linspace(-1, 1, nn), np.linspace(-1, 1, nn)); px, py = P.ravel() * W / 2, Q.ravel() * H / 2; rc = .32; qx, qy = np.maximum(np.abs(px) - (W / 2 - rc), 0), np.maximum(np.abs(py) - (H / 2 - rc), 0); over = np.hypot(qx, qy); k = np.where(over > rc, rc / np.maximum(over, 1e-6), 1); px = np.sign(px) * (np.minimum(np.abs(px), W / 2 - rc) + qx * k); py = np.sign(py) * (np.minimum(np.abs(py), H / 2 - rc) + qy * k)
    ed = np.minimum(W / 2 - np.abs(px), H / 2 - np.abs(py)); ed = np.where((qx > 0) & (qy > 0), rc - np.hypot(qx * k, qy * k), ed); rnd = np.sqrt(np.clip(1 - (1 - np.clip(ed / .11, 0, 1)) ** 2, 0, 1)); gx, gy = px + cx, py + cy; base = hz(gx, gy) + .17 + .06 * np.cos(gx * .5); sd_ = .26; dent = np.exp(-((ed - sd_) / .075) ** 2) * .045; Zp = base - .02 + .20 * rnd - dent; zz = lambda x, y: hz(x, y) + .17 + .06 * np.cos(np.asarray(x) * .5) + .18 - .045
    pm = grid(nn, nn, "patch"); setv(pm, np.stack([gx, gy, Zp], 1)); le = mat("leather", "#a5652f", .50, 0, Specular_IOR_Level=.45); n, l, b = nodes(le); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (W, H, 1); l.new(uv.outputs[0], mp.inputs[0])
    vo = N(n, "TexVoronoi"); vo.inputs["Scale"].default_value = 15; vo.feature = "DISTANCE_TO_EDGE"; l.new(mp.outputs[0], vo.inputs["Vector"]); ns = N(n, "TexNoise"); ns.inputs["Scale"].default_value = 1.1; ns.inputs["Detail"].default_value = 9; ns.inputs["Roughness"].default_value = .62; l.new(mp.outputs[0], ns.inputs["Vector"]); cr = N(n, "MapRange"); cr.inputs[1].default_value = 0; cr.inputs[2].default_value = .09; l.new(vo.outputs[0], cr.inputs[0])
    at = N(n, "Attribute"); at.attribute_name = "edge"; m1 = N(n, "Mix"); m1.data_type = "RGBA"; m1.inputs[6].default_value = (*hexc("#8a4d20"), 1); m1.inputs[7].default_value = (*hexc("#bd7f45"), 1); r1 = N(n, "MapRange"); r1.inputs[1].default_value = .32; r1.inputs[2].default_value = .68; l.new(ns.outputs[0], r1.inputs[0]); l.new(r1.outputs[0], m1.inputs[0]); m2 = N(n, "Mix"); m2.data_type = "RGBA"; m2.inputs[7].default_value = (*hexc("#4a2611"), 1); l.new(at.outputs[2], m2.inputs[0]); l.new(m1.outputs[2], m2.inputs[6]); l.new(m2.outputs[2], b.inputs["Base Color"])
    b1 = N(n, "Bump"); b1.inputs["Strength"].default_value = .38; b1.inputs["Distance"].default_value = .02; l.new(cr.outputs[0], b1.inputs["Height"]); b2 = N(n, "Bump"); b2.inputs["Strength"].default_value = .5; b2.inputs["Distance"].default_value = .05; l.new(ns.outputs[0], b2.inputs["Height"]); l.new(b1.outputs[0], b2.inputs["Normal"]); l.new(b2.outputs[0], b.inputs["Normal"])
    engrave(le, "/tmp/patch.png", depth=1., dist=.07, color=(.055, .024, .010)); at_ = pm.attributes.new("edge", "FLOAT", "POINT"); at_.data.foreach_set("value", np.clip(np.exp(-ed / .10) * .95 + dent * 6, 0, 1).astype("f4")); po = obj("patch", pm, le)
    stitch.z = zz; e = sd_; xa, xb, ya, yb = cx - W / 2 + e, cx + W / 2 - e, cy - H / 2 + e, cy + H / 2 - e
    for i, (p, q) in enumerate((((xa + .15, ya), (xb - .1, ya)), ((xb, ya + .15), (xb, yb - .1)), ((xb - .15, yb), (xa + .1, yb)), ((xa, yb - .15), (xa, ya + .1)))): stitch(p, q, yarn, seed=20 + i, off=.035)
    area((-15, 9, 6.2), (0, 0, 0), 3.6, 5200, (1, .94, .85)); area((14, 4, 11), (0, 0, 0), 9, 560, (.84, .91, 1)); sc_ = obj("floor", box(80, 80, .1), mat("floor", (.8, .8, .8), .9)); sc_.location.z = -.62; sc_.is_shadow_catcher = True; S["cam"] = Cam(30); S["pt"] = [(cx - W * .20, cy + 1.62, .4), (cx + W * .20, cy + 1.62, .4), (cx - W * .20, 3.09, .2), (cx + W * .20, 3.09, .2)]
def frame(t): S["cam"].at((-.8, -7.4, 19.2), (.2, 1.0, 0), 33, focus=(.2, 0, .3), fstop=.9, roll=math.radians(4))
def marks(): return where(S["pt"])
