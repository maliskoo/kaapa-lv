"""Still: one pair of jeans from five shops, folded on a pile, a price tag on each. Prices with date in ROWS. Unit: about 4 cm."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import s_jeans as J
DUR = 1; SPP = 96; SIZE = (1080, 1350); S = {}
ROWS = [("Weekend", "31,19 €"), ("Modivo", "31,99 €"), ("Zalando", "41,99 €"), ("About You", "44,90 €"), ("Vero Moda", "49,99 €")]      # vmtessa 10283858, 29 Dec 2026, from the bottom of the pile up
HT = 1.50; HW = 4.05
def denim(su, sv, lift=.45):
    den = mat("denim", (.2, .3, .5), .88, 0, Sheen_Weight=.25, Sheen_Roughness=.5, Specular_IOR_Level=.22); n, l, b = nodes(den); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; tc, th = N(n, "TexImage"), N(n, "TexImage"); tc.image = image("/tmp/tw-c.png", False); th.image = image("/tmp/tw-h.png"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (su, sv, 1); l.new(uv.outputs[0], mp.inputs[0]); l.new(mp.outputs[0], tc.inputs[0]); l.new(mp.outputs[0], th.inputs[0])
    at = N(n, "Attribute"); at.attribute_name = "fade"; oi = N(n, "ObjectInfo"); no = N(n, "TexNoise"); no.inputs["Scale"].default_value = 5.; no.inputs["Detail"].default_value = 8; m0 = N(n, "Mapping"); l.new(uv.outputs[0], m0.inputs[0]); cx = N(n, "CombineXYZ"); l.new(oi.outputs["Random"], cx.inputs[0]); l.new(cx.outputs[0], m0.inputs["Location"]); m0.inputs["Scale"].default_value = (1, 4, 1); l.new(m0.outputs[0], no.inputs["Vector"])
    ad = N(n, "Math", operation="MULTIPLY_ADD"); ad.inputs[1].default_value = .7; ad.inputs[2].default_value = lift - .35; l.new(no.outputs[0], ad.inputs[0]); a2 = N(n, "Math", operation="ADD"); a2.use_clamp = True; l.new(at.outputs[2], a2.inputs[0]); l.new(ad.outputs[0], a2.inputs[1]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.blend_type = "SCREEN"; mx.inputs[7].default_value = (.27, .42, .66, 1); l.new(a2.outputs[0], mx.inputs[0]); l.new(tc.outputs[0], mx.inputs[6]); l.new(mx.outputs[2], b.inputs["Base Color"])
    B = N(n, "Bump"); B.inputs["Strength"].default_value = .9; B.inputs["Distance"].default_value = .014; l.new(th.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return den
def path(seed):
    """side view of one folded pair: four layers, two round folds towards the viewer. Returns points (y, z) and their normals"""
    R = np.random.default_rng(seed); g = HT / 4; F, K = -3.4, 3.2; P = [(K, g * .5)]; r = g * .5
    P += [(y, g * .5) for y in np.linspace(K - .5, F + r, 12)] + [(F + r - r * 1.25 * math.sin(a), g * 1. - r * 1.06 * math.cos(a)) for a in np.linspace(.35, math.pi - .35, 9)] + [(y, g * 1.5) for y in np.linspace(F + r, K - r, 12)]
    P += [(K - r + r * math.sin(a), g * 2. - r * math.cos(a)) for a in np.linspace(.4, math.pi - .4, 7)] + [(y, g * 2.5) for y in np.linspace(K - r, F + r - .06, 12)] + [(F + r - .06 - r * 1.25 * math.sin(a), g * 3. - r * math.cos(a)) for a in np.linspace(.35, math.pi - .35, 9)] + [(y, g * 3.5) for y in np.linspace(F + r, K, 13)]
    return np.array([(p[1], p[2]) for p in spline([(0, a, b) for a, b in P], 5)])
def scene():
    J.twill(); world("courtyard", .42, rot=.9, tint=(1., .98, .96)); bpy.context.scene.render.film_transparent = True; R = np.random.default_rng(4); base = path(0); nv = len(base); ln = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(base, axis=0).T))]); den = denim(8.1 / 1.9, ln[-1] / 1.9, .30); nu = 190
    yarn = mat("thread", "#d9943c", .6, 0, Sheen_Weight=.4); S["pt"] = []; card = {}
    for k, (shop, price) in enumerate(ROWS):
        ph = R.uniform(0, 6.28, 6); ox, oy, rot = R.uniform(-.12, .12), R.uniform(-.14, .10), R.uniform(-.018, .018); U, V = np.meshgrid(np.linspace(-1, 1, nu), np.arange(nv)); U, V = U.ravel(), V.ravel().astype(int); x = U * HW; y, z = base[V, 0], base[V, 1]; w = np.clip((-y - .5) / 2.5, 0, 1)
        sag = lambda x_: .045 * np.sin(x_ * .8 + ph[0]) + .025 * np.sin(x_ * 1.9 + ph[1]) + .012 * np.sin(x_ * 4.1 + ph[2]); fr = lambda x_, z_: .06 * np.sin(x_ * 1.1 + ph[3] + z_ * .8) + .03 * np.sin(x_ * 2.6 + ph[4] + z_ * .9) + .010 * np.sin(x_ * 6.2 + z_ * 2. + ph[5])
        def place(x_, y_, z_, v_): ww = np.clip((-y_ - .5) / 2.5, 0, 1); X = x_ + ox; Y = y_ + oy + ww * fr(x_, z_); return np.stack([X * math.cos(rot) - Y * math.sin(rot), X * math.sin(rot) + Y * math.cos(rot), z_ * (1 + .02 * np.sin(ph[2])) + k * HT * 1.0 + sag(x_) * (.35 + .65 * (z_ / HT)) - .05 * k], -1)
        me = grid(nu, nv, "leg"); ed = np.exp(-((np.abs(U) - 1) / .012) ** 2) * .5; sm = np.exp(-((np.abs(x) - (HW - .42)) / .05) ** 2) * .35 + np.exp(-((np.abs(x) - (HW - .30)) / .05) ** 2) * .22; cr = np.exp(-(np.minimum(np.abs(z - HT * .25), np.abs(z - HT * .75)) / .10) ** 2) * (y < -3.2) * .28
        co = place(x, y, z, V); setv(me, co); at = me.attributes.new("fade", "FLOAT", "POINT"); at.data.foreach_set("value", (ed + sm + cr).astype("f4")); o = obj("leg", me, den); so = o.modifiers.new("s", "SOLIDIFY"); so.thickness = .12; so.offset = 0; bv = o.modifiers.new("b", "BEVEL"); bv.width = .02; bv.segments = 2; bv.limit_method = "ANGLE"
        # double row of stitches running over both folds
        for sx in (-1, 1):
            for dx in (.36, .50):
                c = D.curves.new("st", "CURVE"); c.dimensions = "3D"; c.bevel_depth = .020; c.bevel_resolution = 4; c.materials.append(yarn); s_ = 0.
                while s_ < ln[-1] - .2:
                    q = np.linspace(s_, s_ + .15, 7); yy, zz = np.interp(q, ln, base[:, 0]), np.interp(q, ln, base[:, 1]); vv = np.interp(q, ln, np.arange(nv)); ty, tz = np.gradient(yy), np.gradient(zz); m_ = np.hypot(ty, tz) + 1e-9
                    if yy.mean() < -2.2:
                        for sg in (1,): bul = .038 + .028 * np.sin(np.linspace(0, math.pi, 7)) - .022; p3 = place(np.full(7, sx * (HW - dx)), yy, zz, vv); nrm = np.stack([-tz / m_, ty / m_], 1); sp = c.splines.new("POLY"); sp.points.add(6); sp.use_smooth = True; flip = -1 if nrm[:, 0].mean() > 0 else 1
                        for i in range(7): sp.points[i].co = (p3[i, 0], p3[i, 1] + nrm[i, 0] * flip * (bul[i] + .03), p3[i, 2] + nrm[i, 1] * flip * (bul[i] + .03), 1)
                    s_ += .195
                link(D.objects.new("st", c))
        # tag
        W, H = 3.05, 1.16; best = k == 0; p = f"/tmp/pile-{k}.png"; im = Image.new("RGB", (int(W * 420), int(H * 420)), "#a81f38" if best else "#f6f0e4"); d = ImageDraw.Draw(im); ink = "#ffffff" if best else "#17171a"; f1 = ImageFont.truetype(J.FT + "/kaapa-pdf-display.ttf", 200); f2 = ImageFont.truetype(J.FT + "/kaapa-pdf-bold.ttf", 118); d.text((190, 52), shop, font=f2, fill=ink); b_ = d.textbbox((0, 0), price, font=f1); d.text((186 - b_[0], 440 - b_[3]), price, font=f1, fill=ink); im.save(p)
        cm = mat("card", "#f6f0e4", .75); n, l, b = nodes(cm); u_ = N(n, "UVMap"); u_.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = image(p, False); l.new(u_.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs["Base Color"]); ns = N(n, "TexNoise"); ns.inputs["Scale"].default_value = 60; B = N(n, "Bump"); B.inputs["Strength"].default_value = .12; B.inputs["Distance"].default_value = .01; l.new(ns.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
        cu = .26; m = prism([(-W / 2 + cu, -H / 2), (W / 2, -H / 2), (W / 2, H / 2), (-W / 2 + cu, H / 2), (-W / 2, H / 2 - cu), (-W / 2, -H / 2 + cu)], -.025, .025, "card", .01, 2); to = obj("card", m, cm); planar_uv(to, lambda c_: (c_.x / W + .5, c_.y / H + .5)); tx = 1.55 + R.uniform(-.10, .10); to.location = (tx, -4.02 + oy, k * HT * 1. - .05 * k + HT * .50); to.rotation_euler = (math.pi / 2 - .05, R.uniform(-.035, .035), R.uniform(-.03, .03)); hole = put_hole(to, (-W / 2 + .19, 0)); st = mat("str", "#c23a2e" if not best else "#f1e6d2", .7)
        a_ = to.matrix_basis @ Vector((-W / 2 + .19, 0, .04)); tube(spline([tuple(a_ + Vector((0, .12, 0))), tuple(a_ + Vector((-.05, -.06, .02))), tuple(a_ + Vector((-.32, -.02, .16))), tuple(a_ + Vector((-.66, .22, .20))), tuple(a_ + Vector((-.86, .55, .10)))], 8), .018, "str", m=st, res=4); tube(spline([tuple(a_ + Vector((0, .12, 0))), tuple(a_ + Vector((-.05, -.05, -.02))), tuple(a_ + Vector((-.36, -.03, .02))), tuple(a_ + Vector((-.68, .22, .10))), tuple(a_ + Vector((-.86, .55, .08)))], 8), .018, "str", m=st, res=4)
    f = obj("floor", box(120, 120, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = -.05; f.is_shadow_catcher = True
    area((-11, -9, 11), (0, -2, 4), 4., 1500, (1, .95, .88)); area((12, -10, 6), (0, 0, 3), 9, 260, (.86, .92, 1)); area((0, 6, 16), (0, 0, 5), 7, 330, (1, 1, 1)); S["cam"] = Cam(30)
def put_hole(o, p):
    m = mat("eyelet", (.75, .62, .38), .25, 1.); e = lathe([(.055, -.032), (.095, -.030), (.095, .030), (.055, .032), (.045, 0), (.055, -.032)], 40); r = obj("eyelet", e, m, 60); r.parent = o; r.location = (p[0], p[1], 0); bpy.context.view_layer.update(); return r
def frame(t): S["cam"].at((-3.0, -26, 9.4), (.12, -2.0, 4.72), 26.3, focus=(1.2, -4, 4), fstop=1.6)
