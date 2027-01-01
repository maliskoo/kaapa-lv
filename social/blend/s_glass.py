"""A glass protector goes on a phone: it is laid down and the contact runs outwards by itself with rainbow rings at its edge; bubbles are pushed out with a card; one stays, because a speck of dust holds the glass up; a strip of tape takes the speck, and the last bubble closes. Unit mm, the phone's screen is z = 0, its long side is y."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter as gf, distance_transform_edt as edt
DUR = 13.8; SPP = 34; SHUTTER = .35; S = {}; TAU = 2 * math.pi; BG = "#f6c34a"; PW, PL, PH = 71., 148., 8.; GW, GL = 67., 144.; PPM = 9; W, H = int(GW * PPM), int(GL * PPM); DU = (11., 21.)         # the speck
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
LAND = .95; CARD = ((4.15, 5.15, -11.), (5.55, 6.55, 14.))                       # the card's two strokes: from, to, across (mm)
def cardy(t):
    """where the card's edge is, and whether it is down"""
    for a, b, x in CARD:
        if a <= t <= b: return x, lerp(50., -80., float(ss((t - a) / (b - a)) * .6 + .4 * (t - a) / (b - a))), 1.
    return None
def gap(t):
    """air between glass and screen in thousandths of a millimetre"""
    x, y = S["gx"], S["gy"]; n = S["nz"]; h = np.zeros_like(x)
    if t < LAND: return None
    q = float(ss((t - LAND) / 2.35)) * .55 + .45 * np.clip((t - LAND) / 2.35, 0, 1); r = -4 + 118 * q ** 1.25; d = np.hypot(x * 1.28 + 4, (y - 6) * .80) + 7. * n * min(1, q * 2.5) - r; h = np.where(d > 0, .020 * np.clip(d, 0, None) ** 1.42 + .008 * d, 0.)
    hy = lambda f: f                                                     # bubbles the front leaves behind
    for (bx, by, rx, ry, t0, k) in ((-13., 18., 13.5, 9.5, 2.0, 0), (-7., -34., 8.5, 11.5, 2.35, 0), (17., -12., 8., 7., 2.1, 1), (*DU, 9.5, 8.5, 1.9, 2)):
        bx0, by0, sc = bx, by, 1.
        for j, (a, b_, cx) in enumerate(CARD):
            if k == j and t > a:
                c = cardy(min(t, b_ - 1e-4)); lim = c[1] - ry * .80
                if lim < by: by = lim; rx, ry = rx * (1 + .25 * min(1, (by0 - by) / 30)), ry * (1 - .18 * min(1, (by0 - by) / 30))
                if by < -GL / 2 + 6: sc = float(np.clip((by + GL / 2 + 4) / 10., 0, 1))
        if k == 2:
            p = sum(math.exp(-((t - tt) / .13) ** 2) for tt in (5.86,)); sc = (1 - .55 * p); li = float(ss((t - 8.15) / .5)) * (1 - float(ss((t - 10.35) / .55))); sc *= 1 - float(ss((t - 10.5) / 1.0)) if t > 10.5 else 1.
        else: li = 0.
        if sc <= .02: continue
        u = np.hypot((x - bx) / (rx * sc), (y - by) / (ry * sc)) + .10 * n; b = np.clip(1 - u * u, 0, None) ** 2.1 * 7.5 * sc; h = np.maximum(h, b * (1. if d is None else 1.))
        if li > 0: e = (x - 4.) * .55 + (y - 4.) * .9 - (34 - 46 * li) + 2.5 * n; h = np.maximum(h, np.where(e > 0, .05 * np.clip(e, 0, None) ** 1.5, 0))
    return h
def film(h):
    """what such a layer of air looks like over a black screen: rings of colour near the contact, a pale shine where it is thick"""
    lam = np.array([.630, .535, .455]); vis = np.exp(-(h / 2.6) ** 1.6)[..., None]; I = .5 - .5 * np.cos(4 * math.pi * h[..., None] / lam) * vis; I = np.where(h[..., None] < .012, 0, I); thick = ss((h - 1.2) / 3.6)[..., None]; gy, gx = np.gradient(np.minimum(h, 8.)); rel = np.clip((gx * .55 - gy * .85) * 5.5, -.25, .75)[..., None]; c = I * (1 - .66 * thick) + np.array([.10, .12, .14]) * thick + rel * np.array([.9, .96, 1.]) * ss(h / .8)[..., None]; a = np.clip(1.25 * I.max(-1), 0, .88) * (1 - .42 * thick[..., 0]) + np.clip(np.abs(rel[..., 0]), 0, .5); a = np.clip(a, 0, .92) * (h > .004) * S["mask"]; return np.concatenate([np.clip(c * 1.25, 0, 1), a[..., None]], -1).astype("f4")
def scene():
    rng = np.random.default_rng(4); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .95, rot=2.3, tint=(1., .99, .97)); bpy.context.scene.cycles.transparent_max_bounces = 20; t = obj("table", box(900, 900, 4), mat("table", BG, .55, 0, Specular_IOR_Level=.2, Emission_Color=hexc(BG), Emission_Strength=.22)); t.location = (0, 0, -PH - 2.2)
    alu = mat("alu", (.55, .58, .64), .26, 1.); blk = mat("front", (.004, .004, .005), .03, 0, Coat_Weight=1., Coat_Roughness=.01); b0 = obj("body", prism(rrect(PW, PL, 10.8, 14), -PH, -.35, "body", 1.5, 5), alu, 40); obj("frontg", prism(rrect(PW - 1.6, PL - 1.6, 10.1, 14), -.6, 0, "frontg", .25, 3), blk, 40)
    for y, h in ((30, 9), (11, 16)): o = obj("key", box(1.4, h, 2.6, .5, 3), alu, 40); o.location = (PW / 2 + .2, y, -4)
    im = S["scr"] = D.images.new("scr", 600, 1300); sc = mat("scr", (.004, .004, .005), .03, 0, Coat_Weight=1., Coat_Roughness=.01); n, l, b = nodes(sc); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1 / 65., 1 / 141., 1); mp.inputs["Location"].default_value = (.5, .5, 0); l.new(c.outputs["Object"], mp.inputs[0]); ti = N(n, "TexImage"); ti.image = im; ti.extension = "CLIP"; l.new(mp.outputs[0], ti.inputs[0]); l.new(ti.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.; S["sb"] = b; obj("screen", prism(rrect(65, 141, 8.4, 14), -.01, .012, "screen"), sc)
    A = Image.new("RGB", (600, 1300)); q = np.linspace(0, 1, 1300)[:, None, None]; a = (np.array([255, 92, 72]) * (1 - q) + np.array([255, 196, 84]) * q); yy, xx = np.mgrid[0:1300, 0:600]; a = np.repeat(a, 600, 1); 
    for cy, am, co in ((760, 46, (232, 64, 92)), (900, 60, (150, 44, 108)), (1060, 70, (74, 34, 96))): m = (yy > cy + am * np.sin(xx * .009 + cy) + 24 * np.sin(xx * .021 + cy * .5))[..., None]; a = np.where(m, np.array(co), a)
    r = np.hypot(xx - 300, yy - 430); a = np.where((r < 135)[..., None], np.array([255, 238, 196]), a); A = Image.fromarray(a.astype("u1")).filter(ImageFilter.GaussianBlur(1)); lo = Image.open(os.path.join(HERE, "logo.png")).convert("L"); lo = lo.resize((380, int(380 * lo.height / lo.width)), Image.LANCZOS); A.paste((255, 255, 255), (110, 1120), lo); a = np.asarray(A)[::-1].astype("f4") / 255; im.pixels.foreach_set(np.concatenate([a, np.ones((1300, 600, 1), "f4")], -1).ravel())
    # the air seen through the glass
    fi = S["film"] = D.images.new("film", W, H, alpha=True); fi.colorspace_settings.name = "Non-Color"; fm = mat("film", (0, 0, 0), .5, 0, Specular_IOR_Level=0.); n, l, b = nodes(fm); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; ti = N(n, "TexImage"); ti.image = fi; ti.interpolation = "Cubic"; ti.extension = "EXTEND"; l.new(uv.outputs[0], ti.inputs[0]); l.new(ti.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = .85; l.new(ti.outputs[1], b.inputs["Alpha"]); g = grid(2, 2, "film"); setv(g, np.array([(-GW / 2, -GL / 2, .05), (GW / 2, -GL / 2, .05), (-GW / 2, GL / 2, .05), (GW / 2, GL / 2, .05)])); S["fo"] = obj("film", g, fm); S["fo"].visible_shadow = False; yy, xx = np.meshgrid(np.linspace(-GL / 2, GL / 2, H), np.linspace(-GW / 2, GW / 2, W), indexing="ij"); S["gx"], S["gy"] = xx.astype("f4"), yy.astype("f4"); nz = gf(rng.normal(0, 1, (H, W)), 46) ; nz /= nz.std(); n2 = gf(rng.normal(0, 1, (H, W)), 15); n2 /= n2.std(); S["nz"] = (nz * .8 + n2 * .22).astype("f4"); qx, qy = np.clip(np.abs(xx) - (GW / 2 - 8.6), 0, None), np.clip(np.abs(yy) - (GL / 2 - 8.6), 0, None); S["mask"] = np.clip((8.5 - np.hypot(qx, qy)) / .15, 0, 1)
    # the glass
    from s_epaper import clear; gm = clear("pane", (.985, 1., .995), .25, 1.35, .16); pane = obj("pane", prism(rrect(GW, GL, 8.6, 16), .12, .52, "pane", .10, 3), gm, 40); S["pane"] = pane; ed = mat("edge", (.55, .80, .78), .1, 0, Alpha=.55, Emission_Color=(.5, .85, .82), Emission_Strength=.12); P = np.array(rrect(GW - .1, GL - .1, 8.5, 16)); rim = tube([(*p, .32) for p in P], .17, "edge", True, 6, ed); rim.parent = pane; S["edge"] = rim
    # the speck, smudges of dust before the glass comes, the card, the tape
    du = mat("dust", (.62, .58, .50), .8); S["spk"] = obj("speck", tube(spline([(-1.5, -.5, .0), (-.5, .5, .25), (.5, -.2, .3), (1.4, .6, .05)], 8), .17, "speck", False, 8, du).data); S["spk"].location = (*DU, .2); D.objects.remove(D.objects["speck"]) if D.objects.get("speck") and D.objects["speck"] != S["spk"] else None
    ca = S["card"] = link(D.objects.new("card", None)); cm = mat("cardm", "#1463d6", .30, 0, Coat_Weight=.4, Coat_Roughness=.12); o = obj("card", prism(rrect(85.6, 54, 3.2, 10), -.4, .4, "card", .12, 3), cm, 40); o.parent = ca; o.location = (0, 27, 0); q = decal("logo", lambda u, v: ((u - .5) * 52, 29 + (v - .5) * 52 / 3.94, 0 * u + .43), (.96, .96, .94), .3, 0, 60, 16, ca); S["cp"] = (o, q)
    tp = S["tape"] = obj("tape", grid(60, 14, "tape"), mat("tapem", (.90, .78, .52), .22, 0, Alpha=.55, Coat_Weight=.7, Coat_Roughness=.08))
    [setattr(q, "visible_glossy", False) for q in (area((-160, 120, 240), (0, 0, 0), 110, 760000, (1., .98, .95)), area((220, -40, 130), (0, 0, 0), 70, 300000, (.94, .97, 1.)))]; S["gl"] = area((0, 260, 210), (0, 0, 0), 46, 90000, (1, 1, 1)); S["cam"] = Cam(30)
def frame(t):
    w = math.sin; h = gap(t); S["fo"].hide_render = h is None
    if h is not None: S["film"].pixels.foreach_set((film(h) * (1. if t > LAND + .3 else float(ss((t - LAND + .02) / .30)))).astype("f4").ravel()); S["film"].update()
    q = cl(t / LAND); z = 46 * (1 - q) ** 1.5 + .6 * (1 - float(ss((t - LAND) / 1.2))); S["pane"].location = (0, 3. * (1 - q), z); li = float(ss((t - 8.15) / .5)) * (1 - float(ss((t - 10.35) / .55))); S["pane"].rotation_euler = (.16 * (1 - q) + .022 * li, -.05 * (1 - q) - .03 * li, .03 * (1 - q)); S["pane"].location.z += .7 * li
    # the card: lies on its edge, leans back and is drawn towards us
    c = cardy(t); ca = S["card"]; [setattr(o, "hide_render", not 3.5 < t < 7.1) for o in S["cp"]]
    if c: x, y, d = c; zc = .6
    else:
        if t < CARD[0][0]: u = 1 - cl((t - 3.5) / (CARD[0][0] - 3.5)); x, y, zc = CARD[0][2] + 30 * u, 50. + 70 * u, .6 + 60 * u
        elif t < CARD[1][0]: u = (t - CARD[0][1]) / (CARD[1][0] - CARD[0][1]); x, y, zc = lerp(CARD[0][2], CARD[1][2], u), lerp(-80, 50, float(ss(u))), .6 + 42 * math.sin(math.pi * u)
        else: u = cl((t - CARD[1][1]) / .5); x, y, zc = CARD[1][2] + 40 * u, -80. - 70 * u, .6 + 50 * u ** 1.5
    ca.location = (x, y, zc); ca.rotation_euler = (math.radians(38), 0, .06 * w(t * 2))
    # the tape takes the speck
    tp = S["tape"]; tp.hide_render = not 8.55 < t < 10.75; dn = float(ss((t - 8.55) / .55)); up = float(ss((t - 9.45) / 1.1)); u, v = np.meshgrid(np.linspace(0, 1, 60), np.linspace(-1, 1, 14)); u, v = u.ravel(), v.ravel(); s = u * 64 - 14; hgt = 58 * (1 - dn) + 62 * up ** 1.3; bend = .0125 * np.clip(s - 3, 0, None) ** 1.65 * (1 + .5 * up); ang = .5; X = DU[0] + s * math.cos(ang) - v * 8.5 * math.sin(ang); Y = DU[1] + s * math.sin(ang) + v * 8.5 * math.cos(ang); setv(tp.data, np.stack([X + 26 * up, Y + 20 * up, .9 + hgt + bend], -1)); sp = S["spk"]; sp.location = (DU[0] + 26 * up, DU[1] + 20 * up, .22 + (.55 + hgt - .0 if t > 9.45 else 0)); sp.hide_render = t > 10.75
    on = float(ss((t - 11.75) / .35)); S["sb"].inputs["Emission Strength"].default_value = 1.05 * on; gx = lerp(-240, 240, float(ss((t - 11.1) / 2.2))) if t > 11.1 else -240.; S["gl"].location = (gx, 230, 210)
    K = ((0., (-40., -250., 250., 0., -4.)), (1.0, (-34., -228., 222., 0., -2.)), (3.6, (-20., -205., 200., 0., 0.)), (6.7, (20., -205., 200., 0., -2.)), (7.9, (38., -72., 70., 11., 17.)), (10.9, (30., -80., 84., 11., 14.)), (12.2, (-10., -220., 225., 0., -2.)), (13.8, (-26., -226., 230., 0., -2.))); k = keys(t, *K); S["cam"].at((k[0], k[1], k[2]), (k[3], k[4], 0), 32, focus=(k[3], k[4], 0), fstop=7.)
