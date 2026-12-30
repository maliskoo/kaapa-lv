"""Still: why a 1 TB drive shows 931 GB: one length, two scales. An M.2 drive (no brand) lies beside a steel ruler. Unit: centimetres, y up the picture, z towards the eye."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont
DUR = 1; SPP = 130; SIZE = (1080, 1350); S = {}; BG = "#3a57e8"; FT = os.path.join(HERE, "..", "fonts")
LEN = 8.0; Y0 = -4.0; RW, RX = 2.7, -1.62; DX = 1.35                                      # the drive is 8 cm long and starts where the ruler's zero is
def scale():
    """both scales as a picture: black = filled with ink. 250 px to the centimetre"""
    k = 250; H0, H1 = -.62, 8.72; W, H = int(RW * k), int((H1 - H0) * k); im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); Y = lambda v: H - (v - H0) * k; f = ImageFont.truetype(FT + "/LiberationSans-Bold.ttf", 78); g = ImageFont.truetype(FT + "/LiberationSans-Bold.ttf", 78)
    for side, top in ((0, 1000.), (1, 931.32)):
        n = int(top // 10); x0 = 0 if side == 0 else W; sg = 1 if side == 0 else -1
        for i in list(range(n + 1)) + ([93.132] if side else []):
            y = Y(i * 10 / top * LEN); L = 118 if i % 10 == 0 or i == 93.132 else (84 if i % 5 == 0 else 54); w = 7 if i % 10 == 0 or i == 93.132 else 5; d.line([(x0, y), (x0 + sg * L, y)], fill=255, width=w)
            if i % 10 == 0 and not (side and i == 90) or i == 93.132: s = str(int(round(i * 10))); b = d.textbbox((0, 0), s, font=f); x = x0 + sg * 136 if side == 0 else x0 - 136 - (b[2] - b[0]); d.text((x - b[0], y - (b[1] + b[3]) / 2), s, font=f, fill=255)
    for s, x in (("GB", 60), ("GiB", W - 60)): b = d.textbbox((0, 0), s, font=g); d.text((x - b[0] if x < W / 2 else x - b[2], Y(8.45) - (b[1] + b[3]) / 2), s, font=g, fill=255)
    im.save("/tmp/ruler.png"); return H0, H1
def art():
    im = Image.new("RGB", (760, 1500), "#f4f1ea"); d = ImageDraw.Draw(im); f = ImageFont.truetype(FT + "/kaapa-pdf-display.ttf", 250); g = ImageFont.truetype(FT + "/kaapa-pdf-bold.ttf", 84); t = Image.new("RGB", (1500, 760), "#f4f1ea"); e = ImageDraw.Draw(t); e.text((90, 110), "1 TB", font=f, fill="#17181c"); e.text((100, 470), "M.2 2280  NVMe", font=g, fill="#17181c"); e.rectangle([0, 660, 1500, 760], fill="#3a57e8"); t.rotate(90, expand=True).save("/tmp/ssd.png")
def scene():
    H0, H1 = scale(); art(); world("studio", .75, rot=2.3, tint=(1., .99, .97)); sc = bpy.context.scene; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    fl = obj("floor", box(120, 120, .1), mat("floor", BG, .78)); fl.location.z = -.05
    # the ruler: brushed steel, etched scale filled with black
    st = mat("steel", (.66, .68, .70), .30, 1., Anisotropic=.55); n, l, b = nodes(st); u = N(n, "UVMap"); u.uv_map = "UVMap"; ti = N(n, "TexImage"); ti.image = image("/tmp/ruler.png"); ti.interpolation = "Cubic"; ti.extension = "CLIP"; l.new(u.outputs[0], ti.inputs[0]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.66, .68, .70, 1); mx.inputs[7].default_value = (.012, .012, .014, 1); l.new(ti.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"]); iv = N(n, "Math", operation="SUBTRACT"); iv.inputs[0].default_value = 1.; l.new(ti.outputs[0], iv.inputs[1]); l.new(iv.outputs[0], b.inputs["Metallic"])
    c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (90, 1.2, 1); l.new(c.outputs["Object"], mp.inputs[0]); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 2.; a.inputs["Detail"].default_value = 6; l.new(mp.outputs[0], a.inputs["Vector"]); mr = N(n, "MapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = .22; mr.inputs[4].default_value = .42; l.new(a.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .25; B.inputs["Distance"].default_value = .004; l.new(a.outputs[0], B.inputs["Height"]); B2 = N(n, "Bump"); B2.invert = True; B2.inputs["Strength"].default_value = .8; B2.inputs["Distance"].default_value = .012; l.new(ti.outputs[0], B2.inputs["Height"]); l.new(B.outputs[0], B2.inputs["Normal"]); l.new(B2.outputs[0], b.inputs["Normal"])
    pts = [(-RW / 2, H0), (RW / 2, H0), (RW / 2, H1 + .5)] + [(RW / 2 * math.cos(q), H1 + .5 + RW / 2 * .55 * math.sin(q)) for q in np.linspace(.12, math.pi - .12, 24)] + [(-RW / 2, H1 + .5)]; r = obj("ruler", prism(pts, 0, .11, "ruler", .02, 3), st, 40); hl = obj("x", lathe([(0, -1), (.26, -1), (.26, 1), (0, 1)], 64)); hl.location = (0, H1 + .72, 0); bpy.context.view_layer.update(); mods(r, ("BOOLEAN", {"object": hl, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(hl); shade(r, 40); r.data.materials.clear(); r.data.materials.append(st); planar_uv(r, lambda q: ((q.x + RW / 2) / RW, (q.y - H0) / (H1 - H0))); r.location = (RX, Y0, 0)
    # the drive
    pcb = mat("pcb", "#101a16", .38, 0, Coat_Weight=.5, Coat_Roughness=.15); grime(pcb, 2., .08); gold = mat("gold", (.96, .72, .34), .22, 1.); chip = mat("chip", (.018, .018, .020), .50); grime(chip, 6., .10, .10); tin = mat("tin", (.80, .80, .82), .25, 1.); cap = mat("cap", "#b98a5a", .45); lab = mat("label", "#f4f1ea", .5); G = link(D.objects.new("ssd", None)); G.location = (DX, Y0, .30); P = lambda o: setattr(o, "parent", G) or o
    W = 2.2; nt = []; edge = [(-W / 2, .0), (.55, .0), (.55, .38), (.70, .38), (.70, .0), (W / 2, .0), (W / 2, LEN)] + [(.17 * math.cos(q), LEN - .17 * math.sin(q)) for q in np.linspace(0, math.pi, 18)] + [(-W / 2, LEN)]; P(obj("pcb", prism(edge, 0, .08, "pcb", .008, 2), pcb, 40))
    ring = [(.34 * math.cos(q), LEN - .34 * math.sin(q)) for q in np.linspace(0, math.pi, 24)] + [(.17 * math.cos(q), LEN - .17 * math.sin(q)) for q in np.linspace(math.pi, 0, 24)]; P(obj("ring", prism(ring, .081, .086, "ring"), gold))
    for i in range(38):
        x = -W / 2 + .10 + i * .0535
        if .50 < x < .74 or x > W / 2 - .06: continue
        o = P(obj("pin", box(.034, .30, .004, .001, 1), gold)); o.location = (x, .17, .083)
    def bga(w, h, x, y, z=.12, m=chip): o = P(obj("chip", prism(rrect(w, h, .03, 4), 0, z, "chip", .012, 2), m, 40)); o.location = (x, y, .085); return o
    bga(1.25, 1.35, 0, 5.72); bga(1.25, 1.35, 0, 4.15); bga(1.15, 1.15, -.08, 1.95, .10); bga(.62, .42, .55, .92, .08); bga(.32, .32, -.62, 1.02, .07); R = random.Random(7)
    dot = lambda x, y: P(obj("dot", lathe([(0, .003), (.045, .003), (.045, 0), (0, 0)], 20), mat("dot", (.25, .25, .26), .6)))
    for x, y, z in ((-.52, 6.28, .206), (-.52, 4.71, .206), (-.54, 2.42, .186)): dot(x, y).location = (x, y, z)
    def smd(x, y, a=0, s=1.): 
        o = P(obj("smd", box(.055 * s, .05 * s, .045 * s, .006, 1), cap)); o.location = (x, y, .108); o.rotation_euler = (0, 0, a)
        for k in (-1, 1): q = P(obj("t", box(.022 * s, .052 * s, .047 * s, .005, 1), tin)); q.location = (x + k * .036 * s * math.cos(a), y + k * .036 * s * math.sin(a), .108); q.rotation_euler = (0, 0, a)
    for x in np.arange(-.95, 1.0, .16):
        for y in (.62, 1.22, 3.02, 3.20): 
            if R.random() < .72 and not (y < 1.3 and (abs(x - .55) < .40 or abs(x + .62) < .26)): smd(x + R.uniform(-.02, .02), y, math.pi / 2 * R.randint(0, 1), R.choice((1., 1., 1.35)))
    for y in np.arange(3.6, 6.6, .22):
        for x in (-.90, .90):
            if R.random() < .75: smd(x, y, math.pi / 2)
    # label over the two memory chips
    lm = mat("ssdlab", (1, 1, 1), .46); n, l, b = nodes(lm); u = N(n, "UVMap"); u.uv_map = "UVMap"; ti = N(n, "TexImage"); ti.image = image("/tmp/ssd.png", False); ti.interpolation = "Cubic"; l.new(u.outputs[0], ti.inputs[0]); l.new(ti.outputs[0], b.inputs["Base Color"]); lw, lh = 1.52, 3.0; o = P(obj("label", prism(rrect(lw, lh, .05, 4), 0, .006, "label"), lm)); planar_uv(o, lambda q: (q.x / lw + .5, q.y / lh + .5)); o.location = (0, 4.93, .206)
    ln = mat("line", "#ffffff", .6)
    area((-9, 9, 11), (0, 0, 0), 4.5, 1500, (1, .96, .90)); area((9, 3, 9), (0, 0, 0), 7, 420, (.92, .95, 1)); area((0, -9, 13), (0, 0, 0), 8, 300, (1, 1, 1)); S["cam"] = Cam(30)
    S["pt"] = [(RX - RW / 2, Y0 + LEN, .11), (RX - RW / 2, Y0, .11), (RX + RW / 2 - .5, Y0 + LEN, .11), (DX + 1.1, Y0 + LEN - 1.2, .3)]
def frame(t): S["cam"].at((.15, -1.1, 25.), (.0, 1.72, 0), 31.6, focus=(0, 0, .1), fstop=3.)
def marks(): return where(S["pt"])
