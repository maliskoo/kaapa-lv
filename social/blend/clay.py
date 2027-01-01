"""Clay people for stop-motion films (12.5 pictures a second, no motion blur). One unit is 10 cm. Kneaded shapes, finger marks, glass-bead eyes."""
from kit import *
import numpy as np
SKIN = {"zane": "#d99b78", "elza": "#e6b394", "omite": "#dba586", "martins": "#d79c79"}
def claymat(col, rough=.58, print_=.5, sss=.12, name="clay", tint=None):
    m = mat(name, col, rough, 0, Subsurface_Weight=sss, Subsurface_Radius=(.30, .14, .08), Subsurface_Scale=.35, Specular_IOR_Level=.38); n, l, b = nodes(m); c = N(n, "TexCoord")
    lo = N(n, "TexNoise"); lo.inputs["Scale"].default_value = 1.7; lo.inputs["Detail"].default_value = 4; v = N(n, "TexVoronoi"); v.inputs["Scale"].default_value = 1.05; v.inputs["Randomness"].default_value = 1.; wv = N(n, "TexWave", wave_type="RINGS"); wv.inputs["Scale"].default_value = 9.; wv.inputs["Distortion"].default_value = 2.2; wv.inputs["Detail"].default_value = 1.5
    for q in (lo, v): l.new(c.outputs["Object"], q.inputs["Vector"])
    sb = N(n, "VectorMath", operation="SUBTRACT"); l.new(c.outputs["Object"], sb.inputs[0]); l.new(v.outputs["Position"], sb.inputs[1]); l.new(sb.outputs[0], wv.inputs[0]); fd = N(n, "MapRange"); fd.inputs[1].default_value = .12; fd.inputs[2].default_value = .42; fd.inputs[3].default_value = 1.; fd.inputs[4].default_value = 0.; l.new(v.outputs["Distance"], fd.inputs[0]); mu = N(n, "Math", operation="MULTIPLY"); l.new(wv.outputs[1], mu.inputs[0]); l.new(fd.outputs[0], mu.inputs[1])
    b1 = N(n, "Bump"); b1.inputs["Strength"].default_value = .55; b1.inputs["Distance"].default_value = .16; l.new(lo.outputs[0], b1.inputs["Height"]); b2 = N(n, "Bump"); b2.inputs["Strength"].default_value = print_; b2.inputs["Distance"].default_value = .012; l.new(mu.outputs[0], b2.inputs["Height"]); l.new(b1.outputs[0], b2.inputs["Normal"]); l.new(b2.outputs[0], b.inputs["Normal"])
    mr = N(n, "MapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = rough - .10; mr.inputs[4].default_value = rough + .12; l.new(lo.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"])
    hs = N(n, "HueSaturation"); k = N(n, "MapRange"); k.inputs[1].default_value = .3; k.inputs[2].default_value = .7; k.inputs[3].default_value = .86; k.inputs[4].default_value = 1.10; l.new(lo.outputs[0], k.inputs[0]); l.new(k.outputs[0], hs.inputs["Value"]); hs.inputs["Color"].default_value = (*hexc(col), 1); l.new(hs.outputs[0], b.inputs["Base Color"]); return m
def kneaded(me, amp=.03, freq=1.6, seed=0.):
    def f(c):
        a = np.sin(c[:, 0] * freq * 1.3 + seed) * np.sin(c[:, 1] * freq + seed * 2) + np.sin(c[:, 2] * freq * 1.7 + seed * 3 + c[:, 0] * freq * .6); r = np.linalg.norm(c - c.mean(0), axis=1, keepdims=True) + 1e-6; return c + (c - c.mean(0)) / r * (a * amp)[:, None]
    return warp(me, f)
def ball(rx, ry=None, rz=None, seg_=48, name="ball", amp=.02, seed=0.):
    ry = ry or rx; rz = rz or rx
    def f(b): bmesh.ops.create_uvsphere(b, u_segments=seg_, v_segments=seg_ // 2, radius=1.); bmesh.ops.scale(b, verts=b.verts, vec=(rx, ry, rz))
    return kneaded(bm_mesh(name, f), amp * min(rx, ry, rz), 2.2 / max(rx, .3), seed)
def put(me, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), name="c"):
    o = obj(name, me, None, 180); me.materials.clear(); me.materials.append(m); o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o
def node(parent=None, loc=(0, 0, 0)): e = link(D.objects.new("e", None)); e.location = loc; e.parent = parent; return e
class Limb:
    """clay sausage through moving points"""
    def __init__(s, r, m, n=4, taper=None, parent=None, flat=None):
        c = s.c = D.curves.new("limb", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 8; c.use_fill_caps = True; c.materials.append(m); s.k = 4 * 10 + 1; sp = s.s = c.splines.new("POLY"); sp.points.add(s.k - 1); sp.use_smooth = True; s.taper = taper; s.o = link(D.objects.new("limb", c)); s.o.parent = parent
    def at(s, *P):
        q = spline(P, 10); q = q if len(q) == s.k else [q[round(i * (len(q) - 1) / (s.k - 1))] for i in range(s.k)]
        for i, p in enumerate(q):
            u = i / (len(q) - 1); w = 1. if s.taper is None else float(np.interp(u, np.linspace(0, 1, len(s.taper)), s.taper)); e = min(u, 1 - u) * (len(q) - 1); w *= (.55, .85, 1.)[min(2, int(e))]; s.s.points[i].co = (*p, 1); s.s.points[i].radius = w
        s.c.update_tag()
class Person:
    def __init__(s, x, z, skin, coat, scarf=None, scale=1., seed=0., hips=2.05, tall=5.6):
        s.root = node(None, (x, 0, z)); s.root.scale = (scale,) * 3; s.sk = claymat(skin, .52, .35, .22, "skin"); s.co = claymat(coat, .62, .55, .06, "coat"); s.scale = scale; s.tall = tall; s.up = node(s.root); s.seed = seed
        prof = [(0, -.25), (hips * .8, -.2), (hips, .35), (hips * 1.02, 1.0), (hips * .93, 2.2), (hips * .84, 3.3), (hips * .78, 4.2), (hips * .64, tall - .75), (hips * .42, tall - .15), (.55, tall + .05), (0, tall + .1)]; P = spline([(r, 0, z_) for r, z_ in prof], 6); t = lathe([(max(0, p[0]), p[2]) for p in P], 72); t.transform(Matrix.Diagonal((1, .78, 1, 1))); put(kneaded(t, .05, .9, seed), s.co, s.up)
        s.neck = node(s.up, (0, -.05, tall)); s.arms = [Limb(.62, s.co, 3, [1.1, 1., .82]) for _ in (0, 1)]; s.hands = []; s.hips = hips
    def head(s, r=1.62, eye=.17, nose=(.30, .34, .30), gap=.62, lashes=False):
        h = s.h = node(s.neck, (0, 0, 1.55)); s.r = r; put(ball(r, r * .93, r * 1.04, 72, "head", .02, s.seed), s.sk, h); put(ball(r * .86, r * .62, r * .5, 48, "jaw", .02, s.seed + 1), s.sk, h, (0, -r * .22, -r * .52)); put(ball(*nose, 36, "nose", .03), s.sk, h, (0, -r * .97, -.12)); put(ball(.5, .6, .8), s.sk, s.neck, (0, 0, .1))
        for sx in (-1, 1): put(ball(.18, .30, .38, 32), s.sk, h, (sx * r * .98, .05, -.1), (0, sx * .15, 0))
        bead = mat("bead", "#0d0b0c", .06, 0, Coat_Weight=1.); s.eyes = []; s.lids = []; s.brows = []; s.gap = gap; dark = claymat("#4a2f22", .6, .2, .0, "brow"); s.browm = dark
        for sx in (-1, 1): y = -math.sqrt(max(.01, 1 - (gap / r) ** 2)) * r * .93; e = put(ball(eye, eye * .8, eye * 1.12, 32, "eye", 0.), bead, h, (sx * gap, y * .985, .28)); s.eyes.append((e, sx, y)); ld = put(ball(eye * 1.42, eye * 1.2, eye * 1.42, 32, "lid", .0), s.sk, h, (sx * gap, y * .97, .28)); s.lids.append(ld); b = Limb(.075, dark, 3, [.7, 1.1, .7], h); s.brows.append(b)
        if lashes:
            for (e, sx, y) in s.eyes: [Limb(.022, dark, 3, [1.3, 1, .4], e).at((sx * eye * a, -.03, eye * z), (sx * eye * (a + .30), -.09, eye * (z + .06)), (sx * eye * (a + .66), -.10, eye * (z + .30))) for a, z in ((.90, .22), (.74, .58))]          # two short ones at the outer corner: a fan of three above the eye looked like an angry brow
        s.mouth = Limb(.062, claymat("#7a2b26", .5, .1, .1, "lip"), 5, None, h); s.face()
        return h
    def face(s, smile=.5, brow=0., tilt=0., look=(0., 0.), lid=0., wide=.42, mz=-.72, skew=0.):
        """look: eyes shift sideways and up, lid 0 open to 1 shut, brow up, tilt: inner ends up = worried"""
        r = s.r; lx, lz = look
        for (e, sx, y), ld, b in zip(s.eyes, s.lids, s.brows):
            x = sx * s.gap + lx * .16; z = .28 + lz * .13; yy = -math.sqrt(max(.01, 1 - (x / r) ** 2 - (z / r / 1.04) ** 2)) * r * .93; e.location = (x, yy * 1.005 - .02, z); e.scale = (1, 1, max(.12, 1 - lid * .9)); ld.location = (sx * s.gap, y * lerp(.86, .90, min(1., lid * 3)), .28 + lerp(.30, .05, lid)); ld.scale = (1, 1, 1.0)
            bz = .86 + brow * .22; f = lambda x_, z_: (x_, -math.sqrt(max(.01, 1 - (x_ / r) ** 2 - (z_ / r / 1.04) ** 2)) * r * .93 - .05, z_); i, o = sx * (s.gap - .30), sx * (s.gap + .34); b.at(f(i, bz + tilt * .16 - .02), f((i + o) / 2, bz + .09), f(o, bz - tilt * .14 - .04))
        P = []
        for k in range(5): u = k / 2 - 1; x = u * wide + skew * .1; z = mz + smile * .22 * (u * u) - smile * .10 + skew * .06 * u; y = -math.sqrt(max(.01, 1 - (x / (r * .98)) ** 2 - ((z + .1) / (r * 1.12)) ** 2)) * r * 1.01 - .03; P.append((x, y, z))
        s.mouth.at(*P)
    def pose(s, lean=0., side=0., twist=0., yaw=0., pitch=0., roll=0., breathe=0.): s.up.rotation_euler = (lean, side, twist); s.neck.rotation_euler = (pitch, roll, yaw); s.up.scale = (1, 1, 1 + breathe)
    def world(s, p, frm=None): bpy.context.view_layer.update(); return (frm or s.up).matrix_world @ Vector(p)
    def arm(s, i, hand, out_=.5):
        """hand: point in the scene"""
        sx = (-1, 1)[i]; a = s.world((sx * s.hips * .62, -.05, s.tall - 1.0)); h = Vector(hand); e = (a + h) / 2 + Vector((sx * out_, .15, -.75)); s.arms[i].at(tuple(a), tuple(e), tuple(h))
    def mitten(s, i, m, r=.55): o = put(ball(r, r * .8, r * 1.1, 36, "mit", .04, i + s.seed), m); t = put(ball(r * .34, r * .34, r * .6, 24), m, o, ((-1, 1)[1 - i] * r * .8, 0, r * .1), (0, (-1, 1)[1 - i] * .6, 0)); s.hands.append(o); return o
def boot(m, sole, inner, size=1.):
    """ankle boot, heel at the origin, toe towards -y, opening upwards"""
    n = 64; sec = []
    def ring(z, l0, l1, w, sharp=2.4): return [(w * math.copysign(abs(math.sin(a)) ** (2 / sharp), math.sin(a)) * (1. - .16 * max(0, math.cos(a)) ** 2), lerp(l0, l1, .5 - .5 * math.cos(a)) if False else (l0 + l1) / 2 - (l1 - l0) / 2 * -math.copysign(abs(math.cos(a)) ** (2 / sharp), math.cos(a)), z) for a in [2 * math.pi * i / n for i in range(n)]]
    up = [ring(.28, .78, -2.02, .80), ring(.55, .80, -2.05, .82), ring(.85, .80, -1.98, .80), ring(1.10, .80, -1.72, .75), ring(1.35, .79, -1.25, .70), ring(1.62, .77, -.86, .67), ring(2.0, .76, -.72, .66), ring(2.5, .77, -.70, .68), ring(2.95, .80, -.72, .72), ring(3.02, .78, -.70, .70), ring(2.95, .70, -.62, .62), ring(2.2, .66, -.58, .58)]
    def f(b):
        R = [[b.verts.new(p) for p in r] for r in up]
        for A, B in zip(R, R[1:]):
            for i in range(n): b.faces.new((A[i], A[(i + 1) % n], B[(i + 1) % n], B[i]))
        b.faces.new(R[0][::-1]); b.faces.new(R[-1]); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    E = node(); u = put(kneaded(bm_mesh("upper", f), .02, 2.4, 1.), m, E); u.modifiers.new("s", "SUBSURF").render_levels = 1
    so = [(x * 1.09, y * 1.04 - .01) for x, y, z in ring(0, .84, -2.08, .84)]; put(prism(so, 0, .36, "sole", .07, 3), sole, E); put(prism([(x, y) for x, y in rrect(1.55, .95, .3, 8)], -.16, .02, "heel", .05, 2), sole, E, (0, .36, 0)); put(prism([(x * .96, y * .55) for x, y in rrect(1.6, 2.6, .6, 8)], -.10, .02, "front", .05, 2), sole, E, (0, -1.25, 0))
    for sx in (-1, 1): put(ball(.07, .30, .62, 32, "gore", .0), inner, E, (sx * .655, .02, 2.30))      # elastic side panel
    lp = Limb(.075, inner, 3, None, E); lp.at((0, .80, 2.62), (0, 1.12, 3.15), (0, .72, 2.95)); return E
def tag(txt, m_card, w=1.75, h=1.02):
    """cardboard price tag on a string, hangs from the origin"""
    from PIL import Image, ImageDraw, ImageFont
    p = "/tmp/tag-" + "".join(q for q in txt if q.isdigit()) + ".png"; im = Image.new("RGB", (int(w * 500), int(h * 500)), "#f3ead8"); d = ImageDraw.Draw(im); f = ImageFont.truetype(os.path.join(HERE, "..", "fonts", "kaapa-pdf-display.ttf"), 10)
    k = 10
    while d.textlength(txt, font=f.font_variant(size=k + 2)) < im.width * .80 and k < im.height * .52: k += 2
    f = f.font_variant(size=k); b = d.textbbox((0, 0), txt, font=f); d.text(((im.width - b[0] - b[2]) / 2, (im.height - b[1] - b[3]) / 2 + im.height * .06), txt, font=f, fill="#1b1512"); im.save(p)
    E = node(); mm = mat("card", "#f3ead8", .8); n, l, bs = nodes(mm); u = N(n, "UVMap"); u.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = image(p, False); l.new(u.outputs[0], t.inputs[0]); l.new(t.outputs[0], bs.inputs["Base Color"]); me = prism([(x, y) for x, y in [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - .22), (w / 2 - .22, h / 2), (-w / 2 + .22, h / 2), (-w / 2, h / 2 - .22)]], -.03, .03, "card", .012, 2); o = obj("card", me, mm); planar_uv(o, lambda c: (c.x / w + .5, c.y / h + .5)); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, 0, -.42 - h / 2 + .1); o.parent = E
    st = mat("string", "#b8322f", .7); s = Limb(.028, st, 3, None, E); s.at((0, 0, 0), (.03, 0, -.25), (0, -.02, -.48)); return E
