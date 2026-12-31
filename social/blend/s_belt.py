"""What is inside a tyre: the tread unrolls, two belts of steel wire slide off, the sidewalls come away, below are threads from one ring of wire to the other. Then everything goes back. Unit 1 cm; axle along y, the camera side is -y, x to the right, z up, floor z = 0."""
from kit import *
import numpy as np
from s_pleat import smooth
DUR = 13.8; SPP = 30; SHUTTER = .4; S = {}; CUTS = (0.,); BG = "#a9dcc8"; RT = 32.45; TAU = 2 * math.pi
H_ = [(-7.9, 20.5), (-8.3, 21.6), (-9.3, 23.6), (-10.05, 25.6), (-9.95, 27.3), (-9.1, 28.75), (-7.4, 29.65), (-4., 30.2), (0, 30.4)]
C_ = np.array(spline([(a, 0, b) for a, b in H_] + [(-a, 0, b) for a, b in H_[-2::-1]], 16))[:, (0, 2)]; AL = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C_, axis=0), axis=1))]
def cur(p, off=0.):
    """inner outline of the tyre at p (0..1, ring to ring), off = distance outwards: y, r"""
    p = np.asarray(p, float); a = p * AL[-1]; y, r = np.interp(a, AL, C_[:, 0]), np.interp(a, AL, C_[:, 1]); g = np.gradient(C_, AL, axis=0); ty, tr = np.interp(a, AL, g[:, 0]), np.interp(a, AL, g[:, 1]); n = np.hypot(ty, tr); return y - tr / n * off, r + ty / n * off
_m = np.linspace(0, 1, 1201); _y, _r = cur(_m); _k = (np.abs(_y) < 9.9) & (_r > 27.2); CR = lambda y: np.interp(y, _y[_k], _r[_k])      # radius of the crown at y
def tubes(P, r, name, m, k=6):
    """many thin round wires: P (wires, points, 3)"""
    n, q = P.shape[:2]; o = fast(np.random.rand(n * q * k, 3), (lattice(q, k)[None] + (np.arange(n) * q * k)[:, None, None]).reshape(-1, 4), name, m); S[name] = (o, r, k); wires(name, P); return o
def wires(name, P):
    o, r, k = S[name]; T = np.gradient(P, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; A = P.copy(); A[:, :, 1] = 0; A /= np.linalg.norm(A, axis=2, keepdims=True) + 1e-9; A = np.stack([-A[:, :, 2], 0 * A[:, :, 0], A[:, :, 0]], -1) if name == "cords" else A; U = np.cross(T, A); U /= np.linalg.norm(U, axis=2, keepdims=True) + 1e-9; W = np.cross(U, T); a = np.arange(k) * TAU / k; V = P[:, :, None] + r * (np.cos(a)[None, None, :, None] * U[:, :, None] + np.sin(a)[None, None, :, None] * W[:, :, None]); setv(o.data, V.reshape(-1, 3))
NB, LQ, BW, TB = 158, 46, 8.3, math.radians(24)                     # belts: wires, points, half width, angle
def belt(name, off, sgn, d):
    """steel wires lying slantwise round the tyre; every wire is pulled out along itself by d (cm)"""
    L_ = 2 * BW / math.sin(TB); l = np.linspace(0, L_, LQ)[None] + d[:, None]; on = np.minimum(l, L_); y = (-BW + on * math.sin(TB)) * (-1); R = CR(y) + off; th = np.arange(NB)[:, None] * TAU / NB + sgn * (on - L_ / 2) * math.cos(TB) / 30.6; P = np.stack([R * np.cos(th), y, R * np.sin(th)], -1); ex = (l - on)[..., None]
    y1 = np.full(NB, -BW); t1 = np.arange(NB) * TAU / NB + sgn * L_ / 2 * math.cos(TB) / 30.6; lift = .16; T = np.stack([-np.sin(t1) * sgn * math.cos(TB) + lift * np.cos(t1), -math.sin(TB) * np.ones(NB), np.cos(t1) * sgn * math.cos(TB) + lift * np.sin(t1)], -1); P = P + ex * T[:, None]; wires(name, P)
NU, NV, TW = 1800, 132, 9.35                                        # tread: along, across, half width
def treadmap(s=None, y=None):
    """height of the rubber blocks over the strip (0 = bottom of a groove, 1 = top)"""
    s = np.linspace(0, TAU * 31.4, NU) if s is None else s; y = np.linspace(-TW, TW, NV) if y is None else y; SS, Y = np.meshgrid(s, y, indexing="ij"); h = np.ones_like(SS); w = lambda d, a: np.clip((np.abs(d) - a) / .13, 0, 1); pitch = TAU * 31.4 / 64
    for c in (-5.35, -1.85, 1.85, 5.35): h *= w(Y - c, .42)
    def lat(y0, y1, ph, sl, wd): f = ((SS / pitch + ph + sl * (Y - (y0 + y1) / 2)) + .5) % 1 - .5; m = np.where((Y > y0) & (Y < y1), w(f * pitch, wd), 1); return m
    for y0, y1, ph, sl, wd in ((5.35, 9.9, 0, .035, .22), (-9.9, -5.35, .5, .035, .22), (3.0, 5.35, .25, .16, .10), (-5.35, -3.0, .75, .16, .10), (-1.85, .1, .0, -.12, .07), (-.1, 1.85, .5, -.12, .07)): h *= lat(y0, y1, ph, sl, wd)
    e = np.clip((TW - np.abs(Y)) / 1.5, 0, 1); return s, y, h * (.86 * e ** .55 + .02) + .30 * e ** .5 + .05
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; bg = hexc(BG); world("studio", .75, rot=1.0, tint=(1., .99, .97), bg=bg); R = S["R"] = link(D.objects.new("wheel", None))
    rub = grime(mat("rubber", (.0125, .012, .0125), .50, 0, Specular_IOR_Level=.42, Sheen_Weight=.03), .55, .10, .10); lin = grime(mat("liner", (.045, .047, .052), .30, 0), .3, .08); crd = mat("cord", (.60, .52, .385), .7, 0, Sheen_Weight=.3); br = mat("brass", (.90, .60, .23), .30, 1.); br2 = mat("steelwire", (.50, .51, .53), .32, 1.); bro = mat("bronze", (.78, .42, .20), .26, 1.)
    for m, s_ in ((br, 9.), (br2, 9.)): n, l, b = nodes(m); c = N(n, "TexCoord"); w = N(n, "TexWave", bands_direction="DIAGONAL"); w.inputs["Scale"].default_value = s_; l.new(c.outputs["Object"], w.inputs[0]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .35; B.inputs["Distance"].default_value = .02; l.new(w.outputs[1], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    na = 300; th = np.arange(na) * TAU / na
    def rev(name, p, o0, o1, m, ang=40):
        """a closed ring of rubber between the distances o0(p) and o1(p)"""
        y0, r0 = cur(p, 0); ya, ra = cur(p, 1.); dy, dr = ya - y0, ra - r0; Y = np.r_[y0 + dy * o1, (y0 + dy * o0)[::-1]]; Q = np.r_[r0 + dr * o1, (r0 + dr * o0)[::-1]]; V = np.stack([Q[None] * np.cos(th)[:, None], np.repeat(Y[None], na, 0), Q[None] * np.sin(th)[:, None]], -1); k = len(Y); i, j = np.meshgrid(np.arange(na), np.arange(k), indexing="ij"); F = np.stack([i * k + j, i * k + (j + 1) % k, ((i + 1) % na) * k + (j + 1) % k, ((i + 1) % na) * k + j], -1).reshape(-1, 4); o = fast(V.reshape(-1, 3), F, name, m); shade(o, ang); o.parent = R; return o
    p = np.linspace(0, 1, 120); S["liner"] = rev("liner", p, 0 * p, 0 * p + .16, lin)
    # threads from ring to ring
    nc = 420; p = np.linspace(.0, 1., 74); y, r = cur(p, .25); a = np.arange(nc) * TAU / nc; o = tubes(np.stack([r[None] * np.cos(a)[:, None], np.repeat(y[None], nc, 0), r[None] * np.sin(a)[:, None]], -1), .125, "cords", crd); o.parent = R
    # the two rings: bundles of wire
    P = []
    for sd in (-1, 1):
        for i in range(5):
            for j in range(4 + (i % 2 == 0)): a = np.linspace(0, TAU, 160); rr = 20.15 + i * .20; yy = sd * (8.05 + (j - 2) * .23 + (.115 if i % 2 else 0)); P.append(np.stack([rr * np.cos(a), 0 * a + yy, rr * np.sin(a)], -1))
    o = tubes(np.array(P), .115, "ring", bro, 8); o.parent = R
    q = np.zeros((NB, LQ, 3)); q[:, :, 0] = np.linspace(1, 2, LQ); [setattr(tubes(q + np.arange(NB)[:, None, None], .135, n_, m_), "parent", R) for n_, m_ in (("b1", br2), ("b2", br))]
    # sidewalls with rings and the name in raised white letters
    S["sw"] = []; pe = .335
    for sd in (-1, 1):
        p = np.linspace(0, pe, 110); u = p / pe; th_ = I(u, [(0, .75), (.05, .95), (.13, 1.25), (.19, 1.18), (.24, .70), (.5, .58), (.78, .66), (.9, .80), (.965, .45), (1, .02)]); th_ = th_ + .07 * np.exp(-((u - .30) / .012) ** 2) + .07 * np.exp(-((u - .33) / .012) ** 2) + .08 * np.exp(-((u - .80) / .014) ** 2) + .06 * np.exp(-((u - .84) / .010) ** 2); e = link(D.objects.new("side", None)); e.parent = R; o = rev("sidewall", p if sd < 0 else 1 - p, .36 + 0 * p, .36 + th_, rub, 60); o.parent = e; S["sw"].append((e, sd))
    wh = mat("letters", (.86, .85, .81), .55, 0);
    def lay(u, v): rr = 23.75 + 4.15 * v; q = np.interp(rr, _rs, _ps); yy, r2 = cur(q, .36 + np.interp(q / pe, _uu, _tt) + .035); a = math.pi / 2 - (u - .5) * 4.15 * 3.94 / 25.8; return r2 * np.cos(a), yy, r2 * np.sin(a)
    _ps = np.linspace(0, pe, 400); _rs = cur(_ps, .95)[1]; _uu = np.linspace(0, 1, 200); _tt = I(_uu, [(0, .75), (.05, .95), (.13, 1.25), (.19, 1.18), (.24, .70), (.5, .58), (.78, .66), (.9, .80), (.965, .45), (1, .02)]); dc = decal("logo", lay, (.86, .85, .81), .6, 0, 200, 60, S["sw"][0][0]); S["logo"] = dc
    S["ts"], S["ty"], S["th"] = treadmap(); M_ = 2 * NV; F = [lattice(NU, M_)]; o = S["tread"] = fast(np.random.rand(NU * M_, 3), F[0], "tread", rub); shade(o, 38); o.parent = R
    fm = mat("floor", tuple(.12 * q for q in bg), .8, 0, Specular_IOR_Level=.0); fb = fm.node_tree.nodes["Principled BSDF"]; fb.inputs["Emission Color"].default_value = (*bg, 1); fb.inputs["Emission Strength"].default_value = .93; Y_ = np.r_[-700, np.linspace(-600, 260, 30), 260 + 240 * np.sin(np.linspace(0, math.pi / 2, 30)), 500, 500]; Z_ = np.r_[0, np.zeros(30), 240 * (1 - np.cos(np.linspace(0, math.pi / 2, 30))), 900, 2500]; n = len(Y_); fl = fast(np.stack([np.repeat([-3000., 3000.], n), np.tile(Y_, 2), np.tile(Z_, 2)], -1), np.stack([np.arange(n - 1), np.arange(n - 1) + n, np.arange(1, n) + n, np.arange(1, n)], -1), "floor", fm)
    area((-90, -150, 150), (0, 0, 40), 90, 520000, (1., .98, .95)); area((150, -90, 90), (0, 0, 36), 70, 240000, (.95, .97, 1.)); area((-40, 130, 130), (0, 0, 40), 110, 420000, (1., .97, .93)); area((-160, 10, 50), (0, 0, 40), 60, 150000, (1., .98, .96)); S["cam"] = Cam(28)
I = lambda x, P: np.interp(x, [p[0] for p in P], [p[1] for p in P])
ROLL = lambda t: keys(t, (-2.2, -235.), (1.25, 0.)) if t < 6 else 68. * cl((t - 12.45) / 1.35) ** 2
def spin(t):
    """turn of the wheel; opening the tread needs one whole turn"""
    return keys(t, (1.55, 0.), (3.65, TAU + .05)) + .16 * (cl(t, 3.4, 10.2) - 3.4) if t < 10.2 else (TAU + .05 + 1.088) * (1 - io(cl((t - 10.3) / 1.45)))
def frame(t):
    x0 = ROLL(t); sp = spin(t); rock = .05 * math.exp(-(t - 1.25) * 3) * math.sin((t - 1.25) * 7) if 1.25 < t < 3 else 0.; up = 9. * (io(cl((t - 1.45) / .55)) if t < 6 else 1 - cl((t - 11.75) / .137) ** 2); u = t - 11.887; up += 2.3 * abs(math.sin(u * math.pi / .30)) * math.exp(-u * 5.5) if 0 < u < 1.4 else 0.; R = S["R"]; R.location = (x0 + 32.45 * rock, 0, RT + up); R.rotation_euler = (0, x0 / RT + rock - sp, 0)
    # tread: on the wheel up to the contact, beyond it a straight strip along the tangent
    ac = 1.18; ex0 = max(0., sp - TAU) * 31.4 + (230. * cl((t - 3.45) / .55) ** 2 if t < 6 else 230. * (1 - cl((t - 10.0) / .5)) ** 2); sc = max(0., TAU - sp) * 31.4
    s, y, h = S["ts"], S["ty"], S["th"]; show = not 4.0 < t < 10.02; S["tread"].hide_render = not show
    if show:
        # world angle of the contact stays; on the wheel this is the angle a0 + s / 31.4
        a0 = ac + .0; on = np.minimum(s, sc); al = a0 + on / 31.4 - TAU - max(0., sp - TAU); ex = (s - on)[:, None] + ex0; bend = np.clip(ex / 60, 0, 1); hh = np.concatenate([h, 0 * h - .0], 1); yy = np.r_[y, y[::-1]]; base = np.r_[CR(y), CR(y[::-1])] + .90; rr = base[None] + np.concatenate([h * 1.0, (0 * h)], 1) * 1.; ca, sa = np.cos(al)[:, None], np.sin(al)[:, None]; X = rr * ca - ex * sa + 0 * bend; Z = rr * sa + ex * ca; lf = ex * .10 * np.clip(ex / 40, 0, 1); X = X + lf * ca; Z = Z + lf * sa; V = np.stack([X, np.repeat(yy[None], NU, 0), Z], -1); setv(S["tread"].data, V.reshape(-1, 3))
    # belts: a wave runs round the wheel; the wires that face the camera go first
    a = np.arange(NB) * TAU / NB; wv = ((a - 1.2) % TAU) / TAU
    d2 = np.array([95. * cl((t - 3.75 - .75 * q) / .75) ** 2.2 if t < 8 else 95. * (1 - io(cl((t - 9.95 - .22 * q) / .5))) for q in wv]); d1 = np.array([95. * cl((t - 5.35 - .75 * q) / .75) ** 2.2 if t < 8 else 95. * (1 - io(cl((t - 9.65 - .22 * q) / .5))) for q in wv]); belt("b2", .755, 1, d2); belt("b1", .485, -1, d1)
    for n_, d in (("b1", d1), ("b2", d2)): S[n_][0].hide_render = bool(d.min() > 94.)
    off = 75. * (cl((t - 6.75) / .95) ** 2.4) if t < 8.2 else 75. * (1 - io(cl((t - 9.2) / .75)))
    for e, sd in S["sw"]: e.location = (0, sd * off, 0); [setattr(c_, "hide_render", off > 74.) for c_ in e.children]
    K = ((0., (-84., -262., 88.), (1., 0, 40.)), (1.4, (-80., -244., 84.), (0., 0, 40.)), (2.7, (-66., -196., 104.), (-7., 0, 52.)), (4.2, (-46., -98., 108.), (-7., -1, 62.)), (6.4, (-38., -92., 100.), (-4., -1, 61.)), (7.8, (-32., -104., 86.), (0., -3, 57.)), (9.1, (-22., -86., 82.), (1., -5, 60.)), (10.8, (-66., -204., 96.), (-4., 0, 47.)), (12.0, (-84., -250., 84.), (0., 0, 39.)), (13.8, (-90., -262., 80.), (4., 0, 37.)))
    g = lambda i: smooth(t, [q[0] for q in K], [q[i] for q in K]); T_ = g(2); S["cam"].at(tuple(g(1)), tuple(T_), 28, focus=(T_[0], -9, T_[2]), fstop=keys(t, (1.4, 9.), (4.2, 4.5), (9.1, 4.5), (10.6, 9.)))
