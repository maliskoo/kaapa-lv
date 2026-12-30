"""Still: an AA alkaline battery with a slice taken out: can, manganese rings, separator, zinc, brass pin, seal. Unit: millimetres."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
DUR = 1; SPP = 110; SIZE = (1080, 1350); S = {}; FT = os.path.join(HERE, "..", "fonts")
A0, A1 = math.radians(-90 + 60), math.radians(270 - 60)          # what stays; the open slice of 120 degrees looks at the viewer (towards -y)
def wedge(prof, m, cut, a0=A0, a1=A1, n=150, name="w", bev=.05):
    """closed outline (r, z) turned from a0 to a1; its two sawn faces get their own material"""
    def f(b):
        R = [[b.verts.new((r * math.cos(a0 + (a1 - a0) * i / n), r * math.sin(a0 + (a1 - a0) * i / n), z)) for i in range(n + 1)] for r, z in prof]
        for A, B in zip(R, R[1:] + R[:1]):
            for i in range(n): b.faces.new((A[i], A[i + 1], B[i + 1], B[i]))
        for k in (0, n): q = b.faces.new([r[k] for r in R]); q.material_index = 1
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
    me = bm_mesh(name, f); o = obj(name, me); me.materials.append(m); me.materials.append(cut); shade(o, 35)
    if bev: mods(o, ("BEVEL", {"width": bev, "segments": 2, "limit_method": "ANGLE", "angle_limit": .9}))
    return o
def art():
    W, H = 4400, 4400; im = Image.new("RGB", (W, H), "#f4f5f7"); d = ImageDraw.Draw(im); F = lambda n, s: ImageFont.truetype(f"{FT}/{n}.ttf", s); d.rectangle([0, 0, W, 1050], fill="#1a2340")                     # round the cell once, z upwards
    for cx in (W * .10, W * .43, W * .76):
        t = Image.new("L", (2600, 900), 0); q = ImageDraw.Draw(t); q.text((0, 0), "kaapa", font=F("kaapa-pdf-display", 640), fill=255); t = t.crop(t.getbbox()).rotate(90, expand=True); im.paste("#1a2340", (int(cx - t.width / 2), int(2300 - t.height / 2 + 200)), t)
    for cx in (W * .27, W * .60, W * .93):
        t = Image.new("L", (3000, 700), 0); q = ImageDraw.Draw(t); q.text((0, 0), "AA  LR6  1,5 V", font=F("LiberationSansNarrow-Bold", 330), fill=255); t = t.crop(t.getbbox()).rotate(90, expand=True); im.paste("#1a2340", (int(cx - t.width / 2), int(2500 - t.height / 2)), t)
    d.text((W * .43, 520), "+", font=F("LiberationSans-Bold", 700), fill="#f4f5f7", anchor="mm"); d.text((W * .93, 520), "+", font=F("LiberationSans-Bold", 700), fill="#f4f5f7", anchor="mm"); im.save("/tmp/bat.png")
def scene():
    art(); world("studio", .55, rot=2.4, tint=(1., .98, .96)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    lab = mat("label", "#f4f5f7", .28, 0, Coat_Weight=.5, Coat_Roughness=.1); n, l, b = nodes(lab); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = image("/tmp/bat.png", False); l.new(uv.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs["Base Color"]); labc = mat("labc", "#dfe2e8", .6)
    st = grime(mat("steel", (.74, .75, .78), .22, 1.), 2., .05); stc = mat("steelc", (.42, .44, .48), .40, .9)
    # manganese dioxide pressed with graphite: matt black with a faint glitter
    mn = mat("mno2", (.020, .019, .020), .72, 0, Specular_IOR_Level=.5); n, l, b = nodes(mn); c = N(n, "TexCoord"); v = N(n, "TexVoronoi"); v.inputs["Scale"].default_value = 9; l.new(c.outputs["Object"], v.inputs["Vector"]); ns = N(n, "TexNoise"); ns.inputs["Scale"].default_value = 5; ns.inputs["Detail"].default_value = 9; ns.inputs["Roughness"].default_value = .7; l.new(c.outputs["Object"], ns.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .55; B.inputs["Distance"].default_value = .10; l.new(ns.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    wn = N(n, "TexWhiteNoise"); l.new(v.outputs["Position"], wn.inputs["Vector"]); gt = N(n, "Math", operation="GREATER_THAN"); gt.inputs[1].default_value = .93; l.new(wn.outputs["Value"], gt.inputs[0]); l.new(gt.outputs[0], b.inputs["Metallic"]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.020, .019, .020, 1); mx.inputs[7].default_value = (.30, .30, .32, 1); l.new(gt.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"])
    pap = mat("paper", "#f3ecdc", .85, 0, Subsurface_Weight=.2)
    # zinc: metal grains in a clear gel
    zn = mat("zinc", (.42, .45, .50), .34, .85, Coat_Weight=.7, Coat_Roughness=.08); n, l, b = nodes(zn); c = N(n, "TexCoord"); v = N(n, "TexVoronoi"); v.inputs["Scale"].default_value = 2.9; l.new(c.outputs["Object"], v.inputs["Vector"]); B = N(n, "Bump"); B.invert = True; B.inputs["Strength"].default_value = .95; B.inputs["Distance"].default_value = .30; l.new(v.outputs["Distance"], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); wn = N(n, "TexWhiteNoise"); l.new(v.outputs["Position"], wn.inputs["Vector"]); mr = N(n, "MapRange"); mr.inputs[3].default_value = .16; mr.inputs[4].default_value = .62; l.new(wn.outputs["Value"], mr.inputs[0]); cc = N(n, "CombineColor"); [l.new(mr.outputs[0], cc.inputs[i]) for i in range(3)]; ti = N(n, "Mix"); ti.data_type = "RGBA"; ti.blend_type = "MULTIPLY"; ti.inputs[0].default_value = 1; ti.inputs[7].default_value = (.86, .93, 1.05, 1); l.new(cc.outputs[0], ti.inputs[6]); l.new(ti.outputs[2], b.inputs["Base Color"])
    br = grime(mat("brass", (.90, .62, .24), .20, 1.), 3., .05); ny = mat("nylon", "#1f6bdb", .42, 0, Subsurface_Weight=.25, Subsurface_Radius=(.3, .5, 1.), Subsurface_Scale=.6); nyc = mat("nylonc", "#4d8fee", .5, 0, Subsurface_Weight=.2)
    H = 49.2; o = wedge([(7.02, 1.5), (7.25, 1.5), (7.25, 47.9), (6.5, 48.5), (6.3, 48.35), (7.02, 47.7)], lab, labc, name="label"); uv = o.data.uv_layers.new(name="UVMap")
    for lo in o.data.loops: v_ = o.data.vertices[lo.vertex_index].co; a = math.atan2(v_.y, v_.x); a = a if a > A0 - .01 else a + 2 * math.pi; uv.data[lo.index].uv = ((a - A0) / (2 * math.pi), (v_.z - 1.5) / 46.4)
    wedge([(6.55, 1.2), (7.0, 1.0), (7.0, 47.55), (6.3, 48.2), (3.3, 48.5), (2.75, 48.7), (2.75, 49.9), (2.45, 50.2), (.0001, 50.2), (.0001, 49.75), (2.25, 49.75), (2.3, 48.3), (6.0, 47.65), (6.5, 47.2)], st, stc, name="can", bev=.04)
    for i in range(4): z0 = 5.2 + i * 10.35; wedge([(4.62, z0 + .12), (4.75, z0), (6.38, z0), (6.5, z0 + .12), (6.5, z0 + 10.12), (6.38, z0 + 10.24), (4.75, z0 + 10.24), (4.62, z0 + 10.12)], mn, mn, name="ring", bev=0)
    wedge([(4.16, 5.6), (4.56, 5.6), (4.56, 46.6), (.001, 46.6), (.001, 46.2), (4.16, 46.2)], pap, pap, name="paper", bev=0)
    z = wedge([(.72, 6.4), (4.12, 6.4), (4.12, 43.2), (.72, 43.8)], zn, zn, name="zinc", bev=0)
    pin = obj("pin", lathe([(0, 1.0), (1.6, 1.0), (1.6, 1.5), (.70, 1.9), (.70, 36.4), (.45, 37.4), (0, 37.7)], 64), br, 40)
    # nylon seal and the flat minus cap
    wedge([(.74, 2.6), (1.7, 2.6), (1.9, 3.9), (4.2, 3.9), (4.5, 3.0), (5.9, 2.0), (6.5, 1.6), (6.5, 5.0), (5.6, 5.0), (4.7, 5.0), (4.3, 5.5), (1.8, 5.5), (1.6, 6.2), (.74, 6.2)], ny, nyc, name="seal"); wedge([(.001, .2), (4.6, .2), (5.0, .5), (6.2, .9), (6.3, 1.4), (5.0, 1.0), (4.5, .75), (.001, .75)], st, stc, name="cap", bev=.03)
    f = obj("floor", box(400, 400, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = .05; f.is_shadow_catcher = True
    area((-60, -70, 85), (0, 0, 25), 26, 62000, (1, .97, .93)); area((75, -40, 40), (0, 0, 25), 36, 20000, (.90, .95, 1)); area((-10, 70, 70), (0, 0, 30), 40, 26000, (1, 1, 1)); area((0, -90, 20), (0, 0, 22), 30, 9000, (1, 1, 1)); S["cam"] = Cam(30)
def frame(t): S["cam"].at((14, -150, 62), (0, 0, 28.9), 23.4, focus=(0, -4, 26), fstop=6.)
def marks(): return where([(-5.4 * .5, -5.4 * .87, 38), (-6.9 * .5, -6.9 * .87, 44.5), (2.4 * .5 + 1., -2.2, 41), (0, -.7, 30), (4.36 * .5, -4.36 * .87, 20), (5 * .5, -5 * .87, 4.3)])
