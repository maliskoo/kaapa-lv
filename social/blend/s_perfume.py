"""What happens in a perfume bottle when you press: spray, the bottle cut open, piston down (the ball shuts the way back, liquid goes up and out), spring lifts it (the ball rises, liquid is drawn up the tube). Unit: millimetres."""
from kit import *
import numpy as np, s_key as K
from s_key import halves
DUR = 13.8; SPP = 52; SHUTTER = .4; S = {}; BG = "#0e5a49"; TR = 6.; NZ = (-7.3, 0., 73.6); NP = 1700
PRESS = [(0, 0.), (.75, 0.), (1.0, 1.), (1.25, 1.), (1.75, 0.), (4.3, 0.), (6.3, 1.), (6.7, 1.), (8.9, 0.), (9.35, 0.), (9.65, 1.), (9.9, 1.), (10.5, 0.), (12.05, 0.), (12.3, 1.), (12.55, 1.), (13.1, 0.)]
OPEN = [(0, 0.), (2.1, 0.), (3.3, 1.), (10.6, 1.), (11.6, 0.)]
SPR = [(.78, 1.05, 1.), (4.75, 6.3, .55), (9.38, 9.68, 1.), (12.08, 12.33, 1.)]                 # when mist leaves, and how fast
press = lambda t: keys(t, *PRESS)
def ring(prof, m, n=160, name="p"):
    p = np.array(prof, float); k = len(p); a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.stack([p[:, 0][:, None] * np.cos(a), p[:, 0][:, None] * np.sin(a), np.repeat(p[:, 1][:, None], n, 1)], -1).reshape(-1, 3); F = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % k) * n + (j + 1) % n, ((i + 1) % k) * n + j) for i in range(k) for j in range(n)]
    o = fast(V, F, name, m); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
def clear(name, tint, rough, ior, shade_=(1, 1, 1), dens=None):
    """glass or liquid: lamps shine through instead of casting a black shadow"""
    m = mat(name, tint, rough, 0, Transmission_Weight=1., IOR=ior); n, l, b = nodes(m); o = [x for x in n if x.type == "OUTPUT_MATERIAL"][0]; t = N(n, "BsdfTransparent"); t.inputs[0].default_value = (*shade_, 1); p = N(n, "LightPath"); x = N(n, "MixShader"); s = N(n, "Math", operation="MAXIMUM"); l.new(p.outputs["Is Shadow Ray"], s.inputs[0]); l.new(p.outputs["Is Diffuse Ray"], s.inputs[1]); l.new(s.outputs[0], x.inputs[0]); l.new(b.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); return m
def scene():
    vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; vs.exposure = -.05; world("studio", .55, rot=2.0, tint=(1., .98, .94), bg=hexc(BG)); rng = np.random.default_rng(11)
    gl = clear("glass", (.97, 1., .985), .0, 1.46, (.93, .98, .96)); gcut = mat("gcut", "#dff3ec", .32, 0, Subsurface_Weight=.2, Subsurface_Scale=1.); liq = clear("liq", (1., .50, .34), .0, 1.33, (1., .78, .70)); [setattr(liq.node_tree.nodes["Principled BSDF"].inputs[k], "default_value", v) for k, v in (("Transmission Weight", .80), ("Emission Color", (*hexc("#ff7a4d"), 1)), ("Emission Strength", .20))]; lcut = mat("lcut", "#ff9d78", .12, 0, Subsurface_Weight=.35, Subsurface_Scale=2.2, Coat_Weight=.6, Coat_Roughness=.05); gold = grime(mat("gold", (.95, .69, .36), .17, 1.), 3., .035); gocut = mat("gocut", (.93, .70, .40), .42, .7); wh = mat("wh", "#f1eeea", .36, 0, Subsurface_Weight=.1, Subsurface_Scale=.6); whc = mat("whc", "#fbf8f4", .5); steel = grime(mat("steel", (.74, .75, .78), .2, 1.), 3., .03); pis = mat("pis", "#2a7bd8", .36, 0, Coat_Weight=.3); pcut = mat("pcut", "#4b98ee", .45); tub = mat("tub", "#fff4ec", .25, 0, Transmission_Weight=.35, IOR=1.1, Emission_Color=hexc("#ffd9c6"), Emission_Strength=.22); red = mat("ball", (.80, .81, .84), .1, 1.)
    P = S["parts"] = []
    def part(prof, m, cm, mv=0, sm=40, n=160):
        o = ring(prof, m, n); h = halves(o, cm); [shade(q, sm) for q in (o, *h)]; P.append((o, *h, mv)); return P[-1]
    part([(.001, 0.), (15.2, 0.), (16.6, .5), (17., 1.6), (17., 45.5), (16.2, 48.6), (13.2, 50.2), (8.6, 50.7), (7.6, 51.5), (7.6, 58.), (5.3, 58.), (5.3, 50.), (6.4, 48.6), (12.2, 47.4), (14.0, 45.6), (14.4, 43.5), (14.4, 8.2), (13.6, 6.5), (11.6, 5.7), (.001, 5.4)], gl, gcut)
    lq = [(.001, 5.42), (11.6, 5.72), (13.6, 6.52), (14.38, 8.2), (14.38, 33.4), (14.3, 33.7), (13.9, 33.5), (2.64, 33.45), (2.59, 29.94), (1.56, 29.94), (1.54, 7.15), (.001, 7.2)]; part(lq, liq, lcut)
    part([(7.75, 50.6), (9.1, 50.6), (9.3, 50.9), (9.3, 59.4), (8.9, 60.), (2.3, 60.), (2.3, 58.9), (7.75, 58.9)], gold, gocut)
    part([(4.9, 58.8), (4.9, 38.6), (4.6, 37.6), (2.6, 34.6), (2.55, 30.), (1.55, 30.), (1.55, 34.8), (.95, 35.6), (.95, 36.3), (1.7, 37.2), (3.7, 39.), (3.7, 58.8)], wh, whc)                      # pump housing with the seat of the ball
    part([(1.0, 7.4), (1.5, 7.2), (1.5, 34.8), (1.0, 34.8)], tub, whc)
    part([(.8, 51.6), (3.0, 51.6), (3.66, 50.6), (3.66, 53.8), (2.9, 53.2), (1.9, 53.6), (1.9, 70.8), (.8, 70.8)], pis, pcut, 1)                                                              # piston and hollow stem
    # push button: gold cylinder with the little nozzle
    bt = ring([(1.9, 66.6), (6.6, 66.6), (7.1, 67.), (7.1, 78.), (6.5, 78.8), (.001, 79.), (.001, 74.4), (.8, 74.3), (.8, 73.), (.8, 70.8), (1.9, 70.8)], gold); hole = obj("x", lathe([(0, 0), (.62, 0), (.62, 9), (0, 9)], 32)); hole.rotation_euler = (0, -math.pi / 2, 0); hole.location = (0, 0, 73.6); ins = obj("x2", lathe([(0, 6.3), (1.9, 6.3), (1.9, 9), (0, 9)], 48)); ins.rotation_euler = (0, -math.pi / 2, 0); ins.location = (0, 0, 73.6); bpy.context.view_layer.update()
    mods(bt, ("BOOLEAN", {"object": hole, "operation": "DIFFERENCE", "solver": "EXACT"}), ("BOOLEAN", {"object": ins, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(hole); D.objects.remove(ins); h = halves(bt, gocut); [shade(q, 40) for q in (bt, *h)]; P.append((bt, *h, 1))
    nz = ring([(.24, 5.9), (1.86, 5.9), (1.86, 7.2), (1.5, 7.35), (.7, 7.0), (.24, 6.8)], wh, 64); nz.rotation_euler = (0, -math.pi / 2, 0); nz.location = (0, 0, 73.6); bpy.context.view_layer.update(); nz.data.transform(nz.matrix_world); nz.matrix_world = Matrix.Identity(4); h = halves(nz, whc); [shade(q, 40) for q in (nz, *h)]; P.append((nz, *h, 1))
    # liquid on its way: tube, chamber (follows the piston), stem and nozzle channel: only drawn as cut faces' fill
    def rod(r, z0, z1): return ring([(.001, z0), (r, z0), (r, z1), (.001, z1)], liq, 64)
    for prof, mv in (([(.001, 7.3), (.98, 7.3), (.98, 35.5), (.93, 36.2), (.001, 36.2)], 0), ([(.001, 51.0), (.78, 51.0), (.78, 74.22), (.001, 74.22)], 1)): o = ring(prof, liq, 64); h = halves(o, lcut); D.objects.remove(h[1]); [shade(q, 40) for q in (o, h[0])]; P.append((o, h[0], None, mv))
    ch = ring([(.001, 0), (3.68, 0), (3.68, 1), (.001, 1)], liq, 96); h = halves(ch, lcut); D.objects.remove(ch); D.objects.remove(h[1]); S["chamber"] = shade(h[0], 40); cn = ring([(.001, 37.0), (1.6, 37.15), (3.66, 39.0), (3.66, 39.05), (.001, 39.05)], liq, 96); h = halves(cn, lcut); D.objects.remove(cn); D.objects.remove(h[1]); S["cone"] = shade(h[0], 40)
    side = ring([(.001, 0), (.60, 0), (.60, 6.0), (.24, 6.3), (.24, 7.0), (.001, 7.0)], liq, 48); side.rotation_euler = (0, -math.pi / 2, 0); side.location = (0, 0, 73.6); bpy.context.view_layer.update(); side.data.transform(side.matrix_world); side.matrix_world = Matrix.Identity(4); h = halves(side, lcut); D.objects.remove(side); D.objects.remove(h[1]); S["side"] = shade(h[0], 40)
    S["ball"] = obj("ball", lathe([(1.32 * math.sin(a), -1.32 * math.cos(a)) for a in np.linspace(0, math.pi, 30)], 48), red, 180); K.spring(2.75, .27, 6.5, 0, 1, steel)
    # bubbles that show which way the liquid moves
    bub = mat("bub", "#fff3ea", .1, 0, Emission_Color=hexc("#ffe9dc"), Emission_Strength=.5); me = lathe([(0, -.17), (.12, -.12), (.17, 0), (.12, .12), (0, .17)], 12); me.materials.append(bub); S["bub"] = [(obj("bub", me), i / 34 + rng.uniform(-.01, .01), rng.uniform(-1, 1), rng.uniform(.6, 1.35)) for i in range(34)]
    # mist: fine drops drawn out along their way
    fogm = mat("fog", "#ffffff", .3, 0, Emission_Color=(1., .97, .94), Emission_Strength=.75)
    q = []; F = []
    for i in range(NP * 4): k = i * 6; F += [(k, k + 1, k + 2, k + 3), (k + 1, k + 4, k + 5, k + 2), (k + 4, k, k + 3, k + 5)]
    S["fogo"] = fast(np.zeros((NP * 4 * 6, 3)), np.array(F), "fog", fogm, smooth=True); S["rnd"] = rng.uniform(0, 1, (4, NP, 6))
    back = mat("back", BG, .9, 0, Emission_Color=hexc(BG), Emission_Strength=.42); pf = [(-900, 0), (160, 0)] + [(160 + 300 * math.sin(a), 300 - 300 * math.cos(a)) for a in np.linspace(.08, math.pi / 2, 24)] + [(460, 1500)]
    def sweep(bm):
        X, Y = [[bm.verts.new((x, y, z)) for y, z in pf] for x in (-1500, 1500)]
        for i in range(len(pf) - 1): bm.faces.new((X[i], Y[i], Y[i + 1], X[i + 1]))
    shade(obj("back", bm_mesh("back", sweep), back), 60); S["cam"] = Cam(30)
    area((-120, -110, 130), (0, 0, 40), 60, 330000, (1, .97, .93)); area((130, -40, 80), (0, 0, 40), 46, 210000, (.92, .97, 1), 130); area((-60, 130, 110), (-20, 0, 60), 60, 330000, (1, .95, .88)); area((60, 110, 40), (0, 0, 30), 60, 120000, (.9, 1, .97))
def flow(t):
    """how far liquid has moved: up out of the chamber while pressed, up the tube while let go"""
    up = 0.; tu = 0.; dt = .04; p0 = press(0); x = 0.
    while x < t: x += dt; p1 = press(min(x, t)); up += max(0, p1 - p0); tu += max(0, p0 - p1); p0 = p1
    return up, tu
def frame(t):
    p = press(t); op = keys(t, *OPEN); cut = op > .001; far = op > .985; dz = -TR * p; c = S["cam"]
    for o, bk, fr, mv in S["parts"]:
        z = dz if mv else 0.; o.hide_render = cut; bk.hide_render = not cut; o.location.z = bk.location.z = z
        if fr: fr.hide_render = not cut or far; fr.location = (0, -95 * op ** 1.5, z - 30 * op ** 2)
    v = (press(t + .04) - press(t - .04)) / .08; lift = keys(cl(-v * 1.3), (0, 0.), (1, 1.)) * 1.5; S["ball"].location = (0, 0, 37.95 + lift + .06 * math.sin(t * 40) * min(1, lift)); K.setspring(39.6, 51.4 + dz)
    for k in ("chamber", "cone", "side"): S[k].hide_render = not cut
    zt = 51.35 + dz; S["chamber"].location.z = 39.0; S["chamber"].scale = (1, 1, zt - 39.0); S["side"].location.z = dz
    up, tu = flow(t)
    for i, (b, s0, r, sz) in enumerate(S["bub"]):
        b.hide_render = not cut; b.scale = (sz,) * 3
        if i < 16: s = (s0 * 34 / 16 + tu * .62) % 1.; q = (.6 * r, 8.5 + 26.5 * s)                                   # in the dip tube
        elif i < 27: s = ((i - 16) / 11 + up * .0 + tu * .12) % 1.; q = (3.0 * r, 40.2 + (zt - 41.0) * s)              # waiting in the chamber
        else: s = ((i - 27) / 7 + up * 1.25) % 1.; q = (.45 * r, 52.2 + dz + 20.8 * s)                                  # in the stem
        b.location = (q[0], .02, q[1])
    V = np.zeros((4, NP, 6, 3)); R_ = S["rnd"]
    for e, (a0, a1, pw) in enumerate(SPR):
        r = R_[e]; born = a0 + (a1 - a0) * r[:, 0]; age = t - born; life = .9 + 1.3 * r[:, 1]; ok = (age > 0) & (age < life); an = (r[:, 2] ** .6) * .33; ph = r[:, 3] * 2 * math.pi; d = np.stack([-np.cos(an), np.sin(an) * np.cos(ph), np.sin(an) * np.sin(ph)], 1); D_ = (20 + 40 * r[:, 4] ** 1.3) * (.6 + .4 * pw); k = 5.2; f = 1 - np.exp(-k * np.clip(age, 0, 9)); sp = D_ * k * np.exp(-k * np.clip(age, 0, 9))
        z0 = NZ[2] - TR * np.array([press(x) for x in born]); pos = np.stack([np.full(NP, NZ[0]), np.zeros(NP), z0], 1) + d * (D_ * f)[:, None]; pos[:, 2] -= 3.2 * np.clip(age, 0, 9) ** 1.6; pos += (2.2 * np.clip(age, 0, 3))[:, None] * np.stack([np.sin(age * 1.7 + ph * 3), np.cos(age * 1.3 + ph * 5), np.sin(age * 1.9 + ph * 2)], 1); rad = np.where(ok, (.028 + .055 * r[:, 5] ** 2) * np.clip(age * 14 + .3, 0, 1) * np.clip((life - age) / .5, 0, 1), 0.); L = np.clip(sp * .0065, rad * 1.4, 1.15) * ok
        s1 = np.cross(d, (0, 1., 0)); s1 /= np.linalg.norm(s1, axis=1)[:, None] + 1e-9; s2 = np.cross(d, s1)
        for j in range(3): w = (math.cos(j * 2.0944) * s1 + math.sin(j * 2.0944) * s2) * rad[:, None]; V[e, :, (0, 1, 4)[j]] = pos + w - d * L[:, None]; V[e, :, (3, 2, 5)[j]] = pos + w
        V[e][~ok] = (0, 0, -50)
    setv(S["fogo"].data, V.reshape(-1, 3))
    a = keys(t, (0, -.22), (2.4, -.08), (6.5, .06), (10.4, -.04), (13.8, -.20)); dst = keys(t, (0, 240.), (1.9, 233.), (4.0, 118.), (6.4, 104.), (8.9, 98.), (10.3, 122.), (11.8, 234.)); z = keys(t, (0, 44.), (1.9, 44.), (4.0, 55.), (6.4, 57.), (8.9, 48.), (10.3, 55.), (11.8, 44.)); x = keys(t, (0, -12.), (1.9, -12.), (4., -5.), (8.9, -3.), (10.3, -8.), (11.8, -12.)); el = keys(t, (0, 14.), (3., 10.), (4., 4.), (10.3, 4.), (11.8, 14.))
    c.at((x + dst * math.sin(a), -dst * math.cos(a), z + el), (x, 0, z), 30, focus=(0, -2 if cut else -14, z), fstop=keys(t, (2., 7.), (4., 5.), (10.3, 5.), (11.8, 7.)))
