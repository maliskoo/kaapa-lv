"""Still: tights under a magnifier, 20, 40 and 80 DEN: the same loops, thicker yarn. The yarn's cross-section grows with the DEN number, so its radius grows with the square root. Unit: one loop is 1 wide (about 0.42 mm)."""
from kit import *
from s_velcro import tubes
import numpy as np
DUR = 1; SPP = 128; SIZE = (1080, 1350); S = {}; BG = "#f4705f"; W = 15.5; C = .80; H = .74; A = .215; ROWS = 4; NT = 36
BANDS = [(20, 3.02, 8), (40, -1.94, 11), (80, -6.90, 16)]                # DEN, height in the picture, filaments in the yarn
def rad(den): return .058 * math.sqrt(den / 20)
def band(den, y0, nf, m, seed):
    R = np.random.default_rng(seed); r = rad(den); rf = r * math.sqrt(.70 / nf); s = np.linspace(-10, 10, 20 * NT + 1); zd = max(.075, r * 1.12); g = np.exp(-.5 * (np.arange(-60, 61) / 22) ** 2); g /= np.sqrt((g ** 2).sum()); n = len(s); P = []
    wob = lambda a: a * np.convolve(R.normal(0, 1, n + 120), g, "valid")
    # places of the filaments in the yarn's cross-section: a sunflower disc
    k = np.arange(nf); q = (r - rf) * np.sqrt((k + .5) / nf); th = k * 2.39996
    for j in range(ROWS):
        a = (s - np.floor(s)) * 2 * np.pi; x = s + A * np.sin(2 * a) + wob(.022); y = -H * np.cos(a) + j * C + wob(.028); z = -zd * np.cos(2 * a) + wob(.010)
        z = z + .13 * np.sin(x * .42 + seed * 1.7) + .07 * np.sin(x * .9 + y * .8 + seed); y = y + .045 * np.sin(x * .33 + seed * 2.1) + .05 * np.sin(x * .8 + seed); c = np.stack([x, y, z], 1); T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.cross(T, (0, 0, 1.)); U /= np.linalg.norm(U, axis=1, keepdims=True); V = np.cross(T, U); ph = s * 1.1 + j
        for i in range(nf): t = th[i] + ph; e = 1 + .10 * np.sin(s * 2.1 + i * 1.9 + j); P.append(c + U * (q[i] * e * np.cos(t))[:, None] + V * (q[i] * e * np.sin(t))[:, None])
    P = np.array(P); P[..., 1] += y0 - (ROWS - 1) * C / 2; P[..., 2] += .42; return tubes(P, rf, f"d{den}", m, 8)
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .24, rot=2.2, tint=(1., .98, .96))
    ny = mat("nylon", "#1b1420", .30, 0, Specular_IOR_Level=.6, Sheen_Weight=.12, Coat_Weight=.25, Coat_Roughness=.25)
    for i, (d, y, f) in enumerate(BANDS): band(d, y, f, ny, i + 2)
    fl = obj("floor", box(80, 80, .2), mat("floor", (.8, .8, .8), .9)); fl.location.z = -.1; fl.is_shadow_catcher = True; bpy.context.scene.render.film_transparent = True
    area((-13, 12, 24), (0, 0, 0), 3., 7600, (1, .97, .93)); area((10, 4, 26), (0, 0, 0), 18, 5200, (.95, .97, 1)); S["cam"] = Cam(20)
def frame(t):
    h = W * 1350 / 1080 / 2 / math.tan(math.radians(10)); S["cam"].at((0, -.01, h), (0, 0, 0), 20, focus=(0, 0, .4), fstop=8.)
def marks(): return where([(0, y + s * (C * (ROWS - 1) / 2 + H), 1) for _, y, _ in BANDS for s in (1, -1)])
