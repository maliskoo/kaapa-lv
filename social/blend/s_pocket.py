"""Still: what the small pocket in jeans was made for, a pocket watch. Unit: centimetres, x right, y up the body, z towards the eye."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from s_jeans import twill
DUR = 1; SPP = 110; SIZE = (1080, 1350); S = {}
WC = (1.35, 3.15); WR = 2.35; WT = 1.05; TILT = math.radians(-16)          # the watch: centre, radius, thickness, turned a little
EC, EA, EB = (7.6, 6.4), 13.3, 9.3                                          # the scoop of the big pocket
PX0, PX1, PTOP = -1.95, 4.75, 2.55                                           # the small pocket
ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
def hz(x, y): return .11 * np.sin(x * .42 + .4) * np.cos(y * .27) + .06 * np.sin(x * .75 - y * .6 + 1.) + .03 * np.sin(y * 1.3 + x * .4)
def bump(x, y, soft=1.5): d = np.hypot(x - WC[0], y - WC[1]) - WR + .12; return (WT + .05) * (1 - ss(d / soft)) * np.where(d < 0, 1 - .07 * np.clip(1 + d / WR, 0, 1) * 0, 1)
def z_in(x, y): return hz(x, y) - .02                                        # cloth behind the watch
def z_pk(x, y):                                                              # the small pocket: flat at its sewn sides, lifted by the watch
    s = np.minimum(x - PX0, PX1 - x); return hz(x, y) + .10 + bump(x, y) * ss(s / 1.15) + .030 * np.sin((x - WC[0]) * 3.1 + y * .8) * np.exp(-((y - 1.) / 1.2) ** 2) * ss(s / .8)
def z_fr(x, y): return hz(x, y) + .20 + .92 * bump(x, y, 2.2) + .05 * np.sin(x * .9 + y * 1.4)     # front of the trousers, over the small pocket
def z_wb(x, y): return hz(x, y) + .33 + .05 * np.sin(x * .5)
def curve(a): return EC[0] - EA * np.cos(a), EC[1] - EB * np.sin(a)
def denim(name="denim", rot=0., tone=0.):
    m = mat(name, (.1, .2, .4), .86, 0, Sheen_Weight=.25, Sheen_Roughness=.5, Specular_IOR_Level=.25); n, l, b = nodes(m); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; tc, th = N(n, "TexImage"), N(n, "TexImage"); tc.image = image("/tmp/tw-c.png", False); th.image = image("/tmp/tw-h.png"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1 / 5.2, 1 / 5.2, 1); mp.inputs["Rotation"].default_value = (0, 0, rot); l.new(uv.outputs[0], mp.inputs[0]); l.new(mp.outputs[0], tc.inputs[0]); l.new(mp.outputs[0], th.inputs[0])
    at = N(n, "Attribute"); at.attribute_name = "fade"; no = N(n, "TexNoise"); no.inputs["Scale"].default_value = .32; no.inputs["Detail"].default_value = 9; no.inputs["Roughness"].default_value = .62; l.new(uv.outputs[0], no.inputs["Vector"]); ad = N(n, "Math", operation="MULTIPLY_ADD"); ad.inputs[1].default_value = .62; ad.inputs[2].default_value = -.36 + tone; l.new(no.outputs[0], ad.inputs[0]); a2 = N(n, "Math", operation="ADD"); a2.use_clamp = True; l.new(at.outputs[2], a2.inputs[0]); l.new(ad.outputs[0], a2.inputs[1])
    mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.blend_type = "SCREEN"; mx.inputs[7].default_value = (.15, .21, .33, 1); l.new(a2.outputs[0], mx.inputs[0]); dk = N(n, "Mix"); dk.data_type = "RGBA"; dk.blend_type = "MULTIPLY"; dk.inputs[0].default_value = 1; dk.inputs[7].default_value = (.44, .47, .56, 1); l.new(tc.outputs[0], dk.inputs[6]); l.new(dk.outputs[2], mx.inputs[6]); l.new(mx.outputs[2], b.inputs["Base Color"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = 1.; B.inputs["Distance"].default_value = .022; l.new(th.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); return m
def cloth(name, X, Y, Z, m, fade=None):
    """a sheet from three arrays of the same shape; threads run in centimetres, not along the grid"""
    ny, nx = X.shape; me = grid(nx, ny, name); setv(me, np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)); vi = np.empty(len(me.loops), "i4"); me.loops.foreach_get("vertex_index", vi); me.uv_layers["UVMap"].data.foreach_set("uv", np.stack([X.ravel()[vi], Y.ravel()[vi]], 1).astype("f4").ravel()); a = me.attributes.new("fade", "FLOAT", "POINT"); a.data.foreach_set("value", (np.zeros(X.size) if fade is None else fade.ravel()).astype("f4")); return obj(name, me, m)
def sew(P, m, zf, step=.40, L=.31, r=.043, off=.012, seed=1):
    """topstitching along a line: every thread comes out of the cloth, lies over it and dives back in"""
    R = random.Random(seed); P = np.array(P, float); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); at = lambda d: (np.interp(d, s, P[:, 0]), np.interp(d, s, P[:, 1])); c = D.curves.new("st", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 5; c.materials.append(m)
    for i in range(int(s[-1] / step)):
        a = i * step + R.uniform(-.012, .012); sp = c.splines.new("POLY"); q = np.linspace(0, 1, 9); sp.points.add(8); sp.use_smooth = True; dx = R.uniform(-.014, .014)
        for k, v in enumerate(q): x, y = at(a + v * L); x2, y2 = at(a + v * L + .01); d = math.hypot(x2 - x, y2 - y) or 1; x, y = x - (y2 - y) / d * dx * math.sin(math.pi * v), y + (x2 - x) / d * dx * math.sin(math.pi * v); sp.points[k].co = (x, y, float(zf(x, y)) + off + .055 * math.sin(math.pi * v) ** .6 - .05, 1); sp.points[k].radius = .8 + .25 * math.sin(math.pi * v)
    return link(D.objects.new("st", c))
def dialart():
    G = 2400; im = Image.new("RGB", (G, G), "#f6f0e2"); d = ImageDraw.Draw(im); c = G / 2; f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed.ttf", 330); ink = "#17181c"
    for r, w in ((1130, 8), (1062, 8)): d.ellipse([c - r, c - r, c + r, c + r], outline=ink, width=w)
    for i in range(60): a = math.radians(i * 6); w = 20 if i % 5 == 0 else 7; d.line([(c + 1062 * math.sin(a), c - 1062 * math.cos(a)), (c + 1130 * math.sin(a), c - 1130 * math.cos(a))], fill=ink, width=w)
    for i, s in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        t = Image.new("L", (900, 900), 0); e = ImageDraw.Draw(t); b = e.textbbox((0, 0), s, font=f); w_ = b[2] - b[0]; e.text((450 - (b[0] + b[2]) / 2, 450 - (b[1] + b[3]) / 2), s, font=f, fill=255); k = min(1, 330 / w_); t = t.resize((int(900 * k), 900)); t = t.rotate(-i * 30, resample=Image.BICUBIC, expand=True); a = math.radians(i * 30); x, y = c + 850 * math.sin(a), c - 850 * math.cos(a); im.paste(ink, (int(x - t.width / 2), int(y - t.height / 2)), t)
    for i in range(60): a = math.radians(i * 6); x, y = c + 215 * math.sin(a), c + 520 - 215 * math.cos(a); r = 5 if i % 5 else 11; d.ellipse([x - r, y - r, x + r, y + r], fill=ink)
    im.save("/tmp/dial.png")
def glass():
    m = D.materials.new("glass"); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); o = n.new("ShaderNodeOutputMaterial"); t, g, f, x = n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeBsdfGlossy"), n.new("ShaderNodeFresnel"), n.new("ShaderNodeMixShader"); g.inputs["Roughness"].default_value = .02; f.inputs[0].default_value = 1.32; ge, su = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeMath"); su.operation = "SUBTRACT"; su.use_clamp = True; l.new(f.outputs[0], su.inputs[0]); l.new(ge.outputs["Backfacing"], su.inputs[1]); l.new(su.outputs[0], x.inputs[0]); l.new(t.outputs[0], x.inputs[1]); l.new(g.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); return m
def scene():
    twill(); dialart(); world("courtyard", .34, rot=.4, tint=(1., .98, .95)); den = denim(); den2 = denim("denim2", .02, .06); inner = denim("inner", -.03, -.05)
    yarn = mat("thread", "#d98a2b", .55, 0, Sheen_Weight=.4); n, l, b = nodes(yarn); c = N(n, "TexCoord"); w = N(n, "TexWave", bands_direction="DIAGONAL"); w.inputs["Scale"].default_value = 9; w.inputs["Distortion"].default_value = 1.5; l.new(c.outputs["Object"], w.inputs[0]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .7; B.inputs["Distance"].default_value = .02; l.new(w.outputs[1], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    pk = lambda x, k, p: np.exp(-((x - k) / p) ** 2)
    # cloth behind everything
    X, Y = np.meshgrid(np.linspace(-9, 11, 700), np.linspace(-5, 9, 500)); cloth("inner", X, Y, z_in(X, Y), inner, .10 * np.sin(X * 1.3 + Y) ** 2)
    # the small pocket, its upper edge folded over and sewn twice
    X, Y = np.meshgrid(np.linspace(PX0, PX1, 640), np.linspace(-4.2, PTOP, 640)); side = np.minimum(X - PX0, PX1 - X); e = np.clip((Y - (PTOP - .13)) / .13, 0, 1) ** 2.2; es = np.clip((.11 - side) / .11, 0, 1) ** 2.2; hem = .07 * ss((Y - (PTOP - .92)) / .05); L2 = [(PTOP - .20, .09), (PTOP - .78, .09)]; g = sum(.045 * pk(Y, y, p) for y, p in L2) + sum(.045 * np.exp(-((side - q) / .09) ** 2) for q in (.17, .72))
    zp = lambda x, y: z_pk(x, y) + .07 * ss((np.asarray(y) - (PTOP - .92)) / .05); pf = .62 * pk(Y, PTOP, .10) + .34 * pk(Y, PTOP - .94, .07) + .55 * np.exp(-(side / .10) ** 2) + .40 * np.clip(bump(X, Y) / WT, 0, 1) ** 6 * np.exp(-((np.hypot(X - WC[0], Y - WC[1]) - WR + .25) / .35) ** 2) + .16 * np.clip(np.sin(X * 6 + np.sin(X * 2)), 0, 1) * pk(Y, PTOP - .5, .3)
    cloth("pocket", X, Y, z_pk(X, Y) + hem - .20 * e - .11 * es - g, den2, pf)
    q = np.linspace(PX0 + .17, PX1 - .17, 200)
    for y, sd in ((PTOP - .20, 3), (PTOP - .78, 5)): sew([(x, y) for x in q], yarn, zp, seed=sd)
    for x, sd in ((PX0 + .17, 7), (PX0 + .72, 9), (PX1 - .17, 11), (PX1 - .72, 13)): sew([(x, y) for y in np.linspace(PTOP - .12, -3.5, 200)], yarn, zp, seed=sd)
    # the front: grid that follows the scoop
    a = np.linspace(-.04, 1.75, 900); w_ = np.concatenate([np.linspace(0, .16, 14)[:-1], np.linspace(.16, 1.4, 120)[:-1], np.linspace(1.4, 13, 420)]); cx, cy = curve(a); tx, ty = np.gradient(cx, a), np.gradient(cy, a); nn = np.hypot(tx, ty); nx_, ny_ = -(-ty / nn), -(tx / nn)
    if (nx_[300] * (cx[300] - EC[0]) + ny_[300] * (cy[300] - EC[1])) < 0: nx_, ny_ = -nx_, -ny_
    X = cx[None] + nx_[None] * w_[:, None]; Y = cy[None] + ny_[None] * w_[:, None]; W = np.broadcast_to(w_[:, None], X.shape); A = np.broadcast_to(a[None], X.shape); zf = lambda x, y: z_fr(x, y)
    e = np.clip((.13 - W) / .13, 0, 1) ** 2.2; hemf = .08 * (1 - ss((W - .98) / .05)); g = sum(.05 * np.exp(-((W - q) / .09) ** 2) for q in (.22, .82)); puck = np.clip(np.sin(A * 62 + np.sin(A * 21) * 2), 0, 1) * np.exp(-((W - .55) / .35) ** 2)
    ff = .60 * np.exp(-(W / .11) ** 2) + .34 * np.exp(-((W - 1.0) / .07) ** 2) + .20 * puck + .30 * np.exp(-(((X + 1.5) / 5) ** 2 + ((Y + 7) / 5) ** 2)); cloth("front", X, Y, z_fr(X, Y) + hemf - .32 * e - g - .025 * puck, den, ff)
    zff = lambda x, y: z_fr(x, y) + .08
    for off, sd in ((.22, 21), (.82, 23)): sew(list(zip(cx + nx_ * off, cy + ny_ * off))[15:], yarn, zff, seed=sd)
    # waistband with a belt loop
    X, Y = np.meshgrid(np.linspace(-14, 15, 900), np.linspace(6.35, 14.5, 380)); e = np.clip((6.48 - Y) / .13, 0, 1) ** 2.2; cloth("band", X, Y, z_wb(X, Y) - .40 * e - .05 * pk(Y, 6.62, .09), den, .55 * pk(Y, 6.36, .10) + .18 * np.clip(np.sin(X * 2.3 + np.sin(X) * 2), 0, 1) * pk(Y, 6.6, .4)); sew([(x, 6.62) for x in np.linspace(-11, 12, 300)], yarn, lambda x, y: z_wb(x, y), seed=31)
    zl = lambda x, y: z_wb(x, y) + .16 + .42 * ss((np.asarray(y) - 6.75) / .8)
    X, Y = np.meshgrid(np.linspace(-5.35, -4.05, 120), np.linspace(5.95, 14.5, 560)); sd_ = np.minimum(X + 5.35, -4.05 - X); cloth("loop", X, Y, zl(X, Y) - .14 * np.clip((.12 - sd_) / .12, 0, 1) ** 2.2 - .12 * np.clip((6.07 - Y) / .12, 0, 1) ** 2.2 - .04 * sum(np.exp(-((sd_ - q) / .08) ** 2) for q in (.24,)), den2, .5 * np.exp(-(sd_ / .10) ** 2) + .5 * pk(Y, 5.96, .1) + .25 * pk(Y, 6.9, .3))
    for x, sd in ((-5.11, 41), (-4.29, 43)): sew([(x, y) for y in np.linspace(6.05, 14.3, 260)], yarn, zl, seed=sd)
    sew([(x, 6.22) for x in np.linspace(-5.25, -4.12, 60)], yarn, zl, step=.17, L=.15, r=.05, seed=45); sew([(x, 6.30) for x in np.linspace(-5.25, -4.12, 60)], yarn, zl, step=.17, L=.15, r=.05, seed=46)
    # copper rivets
    cu = mat("copper", (.86, .42, .22), .30, .9); grime(cu, 5., .14, .12)
    def rivet(x, y, z): o = obj("rivet", lathe([(0, .20), (.09, .195), (.13, .16), (.16, .10), (.22, .085), (.32, .10), (.39, .15), (.44, .15), (.48, .10), (.49, 0), (.47, -.06)], 72), cu, 45); o.location = (x, y, z); return o
    for x in (PX0 + .60, PX1 - .60): rivet(x, PTOP - .52, float(zp(x, PTOP - .52)) + .03)
    k = 42; x, y = cx[k] + nx_[k] * .52, cy[k] + ny_[k] * .52; rivet(x, y, float(zff(x, y)) + .03)
    # the watch
    br = mat("silver", (.80, .80, .79), .20, .92); grime(br, 3., .10, .05); wz = float(z_in(*WC)) + .06; T = S["watch"] = link(D.objects.new("W", None)); T.location = (WC[0], WC[1], wz); T.rotation_euler = (math.radians(-3), math.radians(2), TILT); R_ = WR
    ob = lambda nme, me, m, s=40: obj(nme, me, m, s, T); ob("case", lathe([(0, 0), (R_ * .70, .0), (R_ * .90, .10), (R_ * .985, .30), (R_, .50), (R_ * .985, .66), (R_ * .955, .80), (R_ * .925, .88), (R_ * .89, .90), (R_ * .865, .86), (R_ * .855, .74), (R_ * .85, .70), (0, .70)], 200), br); ob("rim", lathe([(R_ * .995, .47), (R_ * 1.012, .49), (R_ * 1.012, .53), (R_ * .995, .55)], 200), br)
    dm = mat("dial", "#f6f0e2", .22, 0, Coat_Weight=.6, Coat_Roughness=.05); n, l, b = nodes(dm); u = N(n, "TexCoord"); mp = N(n, "Mapping"); r_ = R_ * .855; mp.inputs["Scale"].default_value = (.5 / r_, .5 / r_, 1); mp.inputs["Location"].default_value = (.5, .5, 0); t = N(n, "TexImage"); t.image = image("/tmp/dial.png", False); t.interpolation = "Cubic"; l.new(u.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs["Base Color"]); ob("dial", lathe([(0, .716), (r_, .712), (r_, .70), (0, .70)], 160), dm)
    bl = mat("blued", (.03, .05, .16), .22, .85)
    def hand(L, w, ang, z): p = [(-w * .5, -L * .20), (w * .5, -L * .20), (w * .42, L * .55), (w * 1.25, L * .70), (w * .5, L * .82), (0, L), (-w * .5, L * .82), (-w * 1.25, L * .70), (-w * .42, L * .55)]; o = ob("hand", prism(p, z, z + .018, "hand", .005, 2), bl); o.rotation_euler = (0, 0, -ang)
    hand(R_ * .47, .085, math.radians(30 * 10 + 4.5), .755); hand(R_ * .73, .06, math.radians(6 * 9), .785); ob("hub", lathe([(0, .83), (.06, .825), (.09, .80), (.09, .74), (0, .74)], 40), br)
    o = ob("glass", lathe([(0, 1.03), (R_ * .3, 1.02), (R_ * .6, .985), (R_ * .8, .92), (R_ * .875, .87)], 160), glass(), 180)
    # stem, crown and bow
    ob("stem", prism(rrect(.52, .62, .10), .24, .76, "stem", .12, 4), br).location = (0, R_ + .20, 0); rx = lambda me: (me.transform(Matrix.Rotation(-math.pi / 2, 4, "X")), me)[1]; cr = lathe([(0, 0), (.30, .0), (.36, .05), (.36, .38), (.30, .46), (0, .50)], 90); warp(cr, lambda c: c * np.stack([1 + .05 * np.sign(np.sin(np.arctan2(c[:, 1], c[:, 0]) * 30)) * (np.hypot(c[:, 0], c[:, 1]) > .33)] * 2 + [np.ones(len(c))], 1)); o = ob("crown", rx(cr), br, 30); o.location = (0, R_ + .50, .50)
    bow = [(.62 * math.sin(a) * 1.02, R_ + .62 + .60 * (1 - math.cos(a)) / 1.0, .50 + .10 * math.sin(a * .5)) for a in np.linspace(-2.62, 2.62, 40)]; bow = [(x, R_ + .30 + (1.18 - (y - R_ - .62)) if False else y, z) for x, y, z in bow]; bow = [(.66 * math.cos(a), R_ + .92 + .66 * math.sin(a), .52) for a in np.linspace(math.radians(-62), math.radians(242), 60)]; o = tube(bow, .085, "bow", m=br, res=8); o.parent = T
    # chain from the bow to the belt loop
    bpy.context.view_layer.update(); p0 = T.matrix_world @ Vector((0, R_ + 1.62, .52)); top = lambda x, y: float(z_wb(x, y)) + .14 if y > 6.35 else (float(z_fr(x, y)) + .22 if ((x - EC[0]) / EA) ** 2 + ((y - EC[1]) / EB) ** 2 > 1 else float(z_in(x, y)) + .14)
    way = spline([(p0.x, p0.y, 0), (p0.x - .55, p0.y + .30, 0), (p0.x - 1.7, p0.y - .15, 0), (p0.x - 3.2, p0.y - .62, 0), (p0.x - 4.9, p0.y - .15, 0), (-4.75, 7.5, 0), (-4.75, 9., 0), (-4.4, 11.5, 0)], 30); C = np.array([(x, y, 0) for x, y, _ in way]); C[:, 2] = [top(x, y) for x, y, _ in C]; ker = np.hanning(25); ker /= ker.sum(); C[:, 2] = np.convolve(np.pad(C[:, 2], 12, "edge"), ker, "valid"); q = np.clip(np.arange(len(C)) / 18, 0, 1); C[:, 2] = p0.z * (1 - ss(q)) + C[:, 2] * ss(q)
    lk = tube([(.27 * math.cos(a), .165 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)], .052, "lk", True, 6, br); me = D.meshes.new_from_object(lk.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.materials.clear(); me.materials.append(br); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), "?")); D.objects.remove(lk)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); at = lambda v: np.array([np.interp(v, s, C[:, i]) for i in range(3)]); pit = .425; rn = random.Random(4)
    for i in range(int(s[-1] / pit)): p, r = at((i + .5) * pit), at(min(s[-1], (i + .5) * pit + .1)) - at(max(0, (i + .5) * pit - .1)); o = link(D.objects.new("lk", me)); o.rotation_mode = "QUATERNION"; o.location = p; o.rotation_quaternion = Vector(r).to_track_quat("X", "Z") @ Quaternion((1, 0, 0), math.radians(45 if i % 2 else -45) + rn.uniform(-.2, .2))
    area((-17, 11, 8.6), (1, 1, 0), 3.8, 8200, (1, .94, .85)); area((15, 2, 13), (1, 1, 0), 9, 700, (.84, .91, 1)); area((2, 16, 16), (1, 2, 0), 4, 900, (1, 1, 1)); S["cam"] = Cam(30)
def frame(t): S["cam"].at((.6, -7.6, 32.), (.1, .1, 0), 33, focus=(1.2, 3.2, .8), fstop=.9, roll=math.radians(3))
def marks(): return where([(WC[0], WC[1], 1), (WC[0], PTOP - .5, 1.2), (PX1 - .45, PTOP - .49, .4)])
