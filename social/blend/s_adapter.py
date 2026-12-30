"""Still: the label on a laptop charger, volts and amps. Unit: centimetres."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
DUR = 1; SPP = 96; SIZE = (1080, 1350); S = {}; FT = os.path.join(HERE, "..", "fonts"); LW, LH = 8.0, 9.6; PX = 300
def art_site():
    """website version: maker's code and barcode are what matters, volts stay small"""
    W, H = int(LW * PX), int(LH * PX); im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); F = lambda n, s: ImageFont.truetype(f"{FT}/{n}.ttf", s); nb, nr, sb, dp = "LiberationSansNarrow-Bold", "LiberationSansNarrow-Regular", "LiberationSans-Bold", "kaapa-pdf-display"; x, X = 110, W - 110
    d.text((X, 96), "AC ADAPTER", font=F(nb, 112), fill=255, anchor="ra"); d.text((X, 220), "65 W", font=F(nr, 92), fill=215, anchor="ra"); d.text((x, 96), "INPUT 100-240 V~  1.6 A", font=F(nr, 92), fill=225); d.text((x, 220), "OUTPUT 20 V  3.25 A", font=F(nr, 92), fill=225); d.line([(x, 390), (X, 390)], fill=235, width=7)
    d.text((x, 480), "MODEL NO.", font=F(nb, 104), fill=235); f = F(sb, 300); d.text((x - 8, 610), "KP65-20325", font=f, fill=255); S["art"] = [(x, 900), (X, 900)]
    d.line([(x, 1080), (X, 1080)], fill=235, width=7); bits = ean("2065032500179"); bw = (X - x) // 95; bx = x
    for i, v in enumerate(bits):
        if v == "1": d.rectangle([bx + i * bw, 1180, bx + (i + 1) * bw - 1, 1790 if i < 3 or i > 91 or 44 < i < 50 else 1690], fill=245)
    f = F(nr, 128); d.text((bx + 24 * bw, 1712), "065032", font=f, fill=245, anchor="ma"); d.text((bx + 71 * bw, 1712), "500179", font=f, fill=245, anchor="ma"); im.filter(ImageFilter.GaussianBlur(1.6)).save("/tmp/adapter.png")
def ean(c):
    L = "0001101 0011001 0010011 0111101 0100011 0110001 0101111 0111011 0110111 0001011".split(); P = "LLLLLL LLGLGG LLGGLG LLGGGL LGLLGG LGGLLG LGGGLL LGLGLG LGLGGL LGGLGL".split(); inv = lambda s: "".join("10"[int(q)] for q in s)
    return "101" + "".join(L[int(c[k])] if P[int(c[0])][k - 1] == "L" else inv(L[int(c[k])])[::-1] for k in range(1, 7)) + "01010" + "".join(inv(L[int(c[k])]) for k in range(7, 13)) + "101"
SITE = os.environ.get("SITE")
def art():
    if SITE: return art_site()
    W, H = int(LW * PX), int(LH * PX); im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); F = lambda n, s: ImageFont.truetype(f"{FT}/{n}.ttf", s); nb, nr, sb, dp = "LiberationSansNarrow-Bold", "LiberationSansNarrow-Regular", "LiberationSans-Bold", "kaapa-pdf-display"; x, X = 110, W - 110
    d.text((x, 60), "kaapa", font=F(dp, 210), fill=255); d.text((X, 118), "AC ADAPTER", font=F(nb, 112), fill=255, anchor="ra"); d.text((X, 242), "MODEL KP-65", font=F(nr, 92), fill=215, anchor="ra"); d.line([(x, 420), (X, 420)], fill=235, width=7)
    d.text((x, 470), "INPUT  100-240 V~  1.6 A  50/60 Hz", font=F(nr, 122), fill=225); d.line([(x, 660), (X, 660)], fill=235, width=5); 
    d.line([(x, 1290), (X, 1290)], fill=235, width=7); d.text((x, 1345), "OUTPUT", font=F(nb, 104), fill=235); d.text((X, 1345), "65 W", font=F(nb, 104), fill=235, anchor="ra"); f = F(sb, 372); y = 1430; d.text((x - 10, y), "20 V", font=f, fill=255); a = d.textlength("20 V", font=f); b = d.textlength("3.25 A", font=f); gx = x + a + (X - b - x - a) / 2 - 98; gy = y + 232; d.line([(gx, gy - 38), (gx + 196, gy - 38)], fill=255, width=24)
    for k in range(3): d.line([(gx + k * 72, gy + 26), (gx + k * 72 + 52, gy + 26)], fill=255, width=24)
    d.text((X, y), "3.25 A", font=f, fill=255, anchor="ra"); S["art"] = [(x + a / 2, y + 372), (X - b / 2, y + 372)]
    y = 660
    for i, t in enumerate(("FOR INDOOR USE ONLY.  DO NOT OPEN.", "DISCONNECT FROM MAINS BEFORE CLEANING.")): d.text((x, y + 50 + i * 104), t, font=F(nr, 88), fill=205)
    cy = y + 420; q = x + 90       # plug polarity, double insulation, house
    d.ellipse([q - 80, cy - 80, q + 80, cy + 80], outline=230, width=10); d.ellipse([q - 22, cy - 22, q + 22, cy + 22], fill=230); d.line([(q + 22, cy), (q + 230, cy)], fill=230, width=10); d.ellipse([q + 230, cy - 48, q + 326, cy + 48], outline=230, width=10); d.line([(q + 252, cy), (q + 304, cy)], fill=230, width=10); d.line([(q + 278, cy - 26), (q + 278, cy + 26)], fill=230, width=10)
    s = q + 450; d.rectangle([s, cy - 78, s + 156, cy + 78], outline=230, width=10); d.rectangle([s + 38, cy - 40, s + 118, cy + 40], outline=230, width=10); h = s + 250; d.line([(h, cy + 78), (h, cy - 10), (h + 85, cy - 84), (h + 170, cy - 10), (h + 170, cy + 78), (h, cy + 78)], fill=230, width=10, joint="curve")
    R = random.Random(5); bx = X - 900
    while bx < X - 20: w = R.choice((6, 6, 12, 18)); d.rectangle([bx, cy - 90, bx + w, cy + 40], fill=235); bx += w + R.choice((7, 7, 13, 19))
    d.text((X - 450, cy + 50), "S/N KP65-2412-008817", font=F(nr, 66), fill=215, anchor="ma"); im.filter(ImageFilter.GaussianBlur(1.6)).save("/tmp/adapter.png")
def scene():
    art(); world("studio", .75, rot=2.9, tint=(.90, .95, 1.)); bpy.context.scene.render.film_transparent = True
    m = mat("plastic", "#14161a", .50, 0, Specular_IOR_Level=.5); n, l, b = nodes(m); c = N(n, "TexCoord"); v = N(n, "TexVoronoi"); v.inputs["Scale"].default_value = 26; l.new(c.outputs["Object"], v.inputs["Vector"]); ns = N(n, "TexNoise"); ns.inputs["Scale"].default_value = 60; ns.inputs["Detail"].default_value = 3; l.new(c.outputs["Object"], ns.inputs["Vector"]); ad = N(n, "Math", operation="ADD"); l.new(v.outputs[0], ad.inputs[0]); l.new(ns.outputs[0], ad.inputs[1]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .34; B.inputs["Distance"].default_value = .012; l.new(ad.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    big = N(n, "TexNoise"); big.inputs["Scale"].default_value = .9; big.inputs["Detail"].default_value = 7; l.new(c.outputs["Object"], big.inputs["Vector"]); mr = N(n, "MapRange"); mr.inputs[1].default_value = .35; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = .42; mr.inputs[4].default_value = .60; l.new(big.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"])
    uv = N(n, "UVMap"); uv.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = image("/tmp/adapter.png"); t.extension = "CLIP"; t.interpolation = "Cubic"; l.new(uv.outputs[0], t.inputs[0]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*hexc("#14161a"), 1); mx.inputs[7].default_value = (*hexc("#dfe4ea"), 1); l.new(t.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"])
    me = prism(rrect(9.3, 15.0, 1.1, 24), -3., 0, "body", .42, 8); o = obj("body", me, m, 40); planar_uv(o, lambda c_: (c_.x / LW + .5, (c_.y - 2.15) / LH + .5) if c_.z > -.02 else (-2, -2))
    seam = mat("seam", "#050608", .7); g = obj("seam", prism(rrect(9.34, 15.04, 1.12, 24), -1.62, -1.56, "seam"), seam)
    led = mat("led", (1, 1, 1), .3, 0, Emission_Color=hexc("#bfe0ff"), Emission_Strength=5.); q = obj("led", lathe([(0, .015), (.055, .01), (.065, -.01), (.065, -.2)], 40), led, 60); q.location = (-4.0, 7.0, .0)
    cb = mat("cable", "#101216", .55); tube(spline([(2.1, 7.3, -1.6), (2.1, 8.6, -1.6), (2.15, 9.8, -1.75), (2.5, 11.6, -2.35), (3.6, 13.8, -2.72), (5.4, 15.4, -2.75), (8, 16.4, -2.75), (14, 17, -2.75)]), .27, "cable", m=cb, res=10)
    for i in range(7): r = obj("rib", lathe([(.26, -.09), (.50 - i * .028, -.07), (.50 - i * .028, .07), (.26, .09)], 40), cb, 40); r.rotation_euler = (math.pi / 2, 0, 0); r.location = (2.1, 7.65 + i * .24, -1.6)
    f = obj("floor", box(90, 90, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = -3.05; f.is_shadow_catcher = True
    area((-16, 10, 7), (0, 0, 0), 5, 5200, (1, .97, .93)); area((3, 18, 20), (0, 0, 0), 8, 1700, (.92, .96, 1)); area((17, 1, 10), (0, 0, 0), 8, 900, (.8, .89, 1)); S["cam"] = Cam(30)
def frame(t): S["cam"].at((-1.0, -9.0, 21.5), (.1, 4.2, -.4), 34, focus=(0, 3.2, 0), fstop=.9, roll=math.radians(4))
def marks(): return where([(x / PX - LW / 2, LH / 2 - y / PX + 2.15, 0) for x, y in S["art"]])
