"""A split-flap board looks a price up: the same shoes in three shops, dear to cheap, then the name. One mesh for every flap; pictures of letters come from one atlas. Unit: one letter is 1 wide."""
from kit import *
import numpy as np
from PIL import Image, ImageDraw, ImageFont
DUR = 12.; SPP = 40; S = {}; NC, NR = 11, 11; W, H = .92, 1.42; PX, PY = 1.0, 1.66; FPS_ = 25
CH = " AĀBCČDEĒFGHIĪJKĶLĻMNŅOPRSŠTUŪVZŽ0123456789,.€-"; COL = 8; ROW = math.ceil(len(CH) / COL); CW, CHH = 230, 355
MAIN = ["ADIDAS", "SAMBA OG", "30.12.", "", "MODIVO", "   111,99 €", "SPORTLAND", "    96,00 €", "ZALANDO", "    83,95 €", ""]   # IE5836, read in the shops on 30 Dec
END = ["", "", "", "", "", "   KAAPA", "", "", "", "", ""]
START = END                                   # so that the last frame runs into the first
HOT = {9}
def pad(r): return [(x + " " * NC)[:NC] for x in r]
def atlas():
    im = Image.new("RGB", (COL * CW, ROW * CHH * 2), "#1f2024"); d = ImageDraw.Draw(im); f = ImageFont.truetype(os.path.join(HERE, "..", "fonts", "LiberationSansNarrow-Bold.ttf"), 330)
    for hot in (0, 1):
        for i, c in enumerate(CH):
            x, y = (i % COL) * CW, (i // COL + hot * ROW) * CHH; b = d.textbbox((0, 0), c, font=f); cx = x + CW / 2 - (b[0] + b[2]) / 2; d.text((cx, y + CHH / 2 + 113), c, font=f, fill="#ff6a45" if hot else "#f3efe6", anchor="ls")
    im.save("/tmp/flap.png")
def plan():
    """for every module: list of (start second, characters shown one after another); flips are 0.075 s"""
    rng = np.random.default_rng(12); ev = {}; FL = .078
    def go(txt, prev, t0, order, extra):
        for r in range(NR):
            for c in range(NC):
                a, b = prev[r][c], txt[r][c]; k = (r, c); t = t0 + order(r, c) + rng.uniform(0, .05)
                if a == b and b == " " and rng.random() < .55 and extra < 9: continue
                n = int(extra + rng.integers(0, 5)); seq = [CH.index(q) for q in rng.choice(list(CH[1:]), n)] + [CH.index(b)]; ev.setdefault(k, []).append((t, seq, r in HOT and txt is M_))
    M_, E_, Z_ = pad(MAIN), pad(END), pad(START)
    go(M_, Z_, .25, lambda r, c: .29 * r + .035 * c, 5); go(E_, M_, 8.1, lambda r, c: .02 * r + .045 * abs(c - 5), 5)
    out_ = {}
    for r in range(NR):
        for c in range(NC):
            L = []; cur = (CH.index(pad(START)[r][c]), False)
            for t, seq, hot in ev.get((r, c), []):
                for i, q in enumerate(seq): L.append((t + i * FL, cur, (q, hot and i == len(seq) - 1))); cur = (q, hot and i == len(seq) - 1)
            out_[(r, c)] = L
    return out_, FL
def uvof(q, top):
    i, hot = q; x = (i % COL) / COL; y = 1 - (i // COL + (ROW if hot else 0) + 1) / (2 * ROW); h = 1 / (2 * ROW); m = 4 / (COL * CW); return (x + m, y + h / 2 if top else y, x + 1 / COL - m, y + h if top else y + h / 2)
def scene():
    atlas(); S["plan"], S["fl"] = plan(); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .55, rot=2.4, tint=(1., .98, .97))
    card = mat("card", (1, 1, 1), .46, 0, Specular_IOR_Level=.4); n, l, b = nodes(card); u = N(n, "UVMap"); u.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = image("/tmp/flap.png", False); t.interpolation = "Cubic"; l.new(u.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs["Base Color"])
    c = N(n, "TexCoord"); nz = N(n, "TexNoise"); nz.inputs["Scale"].default_value = 60; l.new(c.outputs["Object"], nz.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .06; B.inputs["Distance"].default_value = .01; l.new(nz.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    case = grime(mat("case", "#b3203a", .40, 0, Coat_Weight=.3, Coat_Roughness=.2), 1.2, .05); well = mat("well", "#0a0a0b", .6); axle = mat("axle", (.62, .62, .64), .28, .9)
    N_ = NR * NC; me = D.meshes.new("flaps"); me.from_pydata([(0, 0, 0)] * (N_ * 16), [], [[q * 4 + i for i in range(4)] for q in range(N_ * 4)]); me.uv_layers.new(name="UVMap"); me.materials.append(card); S["me"] = me; o = obj("flaps", me)
    # cut-outs of the front plate: a grid of thin bars, so that every window has an edge
    BW, BH = NC * PX, NR * PY; X0, Y0 = -BW / 2 + PX / 2, BH / 2 - PY / 2; S["o"] = (X0, Y0); bars = []
    pl = obj("plate", prism(rrect(BW + 1.5, BH + 1.5, .5, 12), -.75, .20, "plate", .14, 4), case, 40); xs = obj("x", prism(rrect(BW - (PX - W) + .10, BH - (PY - H) + .10, .06, 4), -.5, 3, "x", 0)); bpy.context.view_layer.update(); mods(pl, ("BOOLEAN", {"object": xs, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(xs); pl.data.materials.clear(); pl.data.materials.append(case); shade(pl, 40)
    bk = obj("back", box(BW + .5, BH + .5, .05), well); bk.location.z = -.46
    for i in range(1, NC): v = obj("v", prism(rrect(PX - W - .02, BH, .01, 2), -.45, .14, "v", .012), well, 40); v.location.x = -BW / 2 + i * PX
    for j in range(1, NR): h = obj("h", prism(rrect(BW, PY - H - .03, .02, 2), -.45, .17, "h", .02), case, 40); h.location.y = -BH / 2 + j * PY
    ax = []
    for r in range(NR):
        for k in range(NC):
            x, y = X0 + k * PX, Y0 - r * PY
            for sg in (-1, 1): q = lathe([(0, -.03), (.055, -.03), (.055, .03), (0, .03)], 14); q.transform(Matrix.Translation((x + sg * (W / 2 - .01), y, .015)) @ Matrix.Rotation(math.pi / 2, 4, "Y")); ax.append(obj("ax", q, axle, 40))
    bm = bmesh.new()
    for q in ax: bm.from_mesh(q.data)
    m2 = D.meshes.new("axles"); bm.to_mesh(m2); m2.materials.append(axle); obj("axles", m2); [D.objects.remove(q) for q in ax]
    for sx in (-1, 1):
        for sy in (-1, 1): s = obj("screw", lathe([(0, .10), (.13, .10), (.20, .05), (.21, 0), (.21, -.1), (0, -.1)], 32), axle, 40); s.location = (sx * (BW / 2 + .45), sy * (BH / 2 + .45), .20)
    wl = obj("wall", box(400, 400, .1), mat("wall", "#f3b4c2", .85)); wl.location.z = -.86
    area((-13, 17, 19), (0, 1, 0), 8, 8800, (1, .96, .91)); area((17, -4, 17), (0, -2, 0), 14, 3000, (.92, .96, 1)); L = area((0, -16, 14), (0, -4, 0), 12, 1500, (1, .93, .93)); L.data.use_shadow = False; S["cam"] = Cam(30)
def frame(t):
    X0, Y0 = S["o"]; V = np.zeros((NR * NC * 4, 4, 3)); U = np.zeros((NR * NC * 4, 4, 2)); k = 0; w, h = W / 2, H / 2; fl = S["fl"]
    def quad(x0, x1, yz0, yz1, uv, flip=False):
        nonlocal k; (y0, z0), (y1, z1) = yz0, yz1; V[k] = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z1), (x0, y1, z1)]; a, b, c, d = uv; U[k] = [(a, b), (c, b), (c, d), (a, d)] if not flip else [(a, d), (c, d), (c, b), (a, b)]; k += 1
    for r in range(NR):
        for c in range(NC):
            L = S["plan"][(r, c)]; x, y = X0 + c * PX, Y0 - r * PY; cur = nxt = L[0][1] if L else (0, False); ph = 0.
            for ts, a, b in L:
                if t >= ts + fl: cur = nxt = b; ph = 0.
                elif t >= ts: cur, nxt = a, b; ph = (t - ts) / fl; break
                else: break
            g = .012; an = math.pi * min(1, ph ** 1.7 * 1.0); sh = .0 if ph == 0 else 0
            quad(x - w, x + w, (y + g, .0), (y + h, .0), uvof(nxt if ph > 0 else cur, True)); quad(x - w, x + w, (y - h, .0), (y - g, .0), uvof(cur, False))
            ca, sa = math.cos(an), math.sin(an); zz = .022                       # the falling leaf: front carries the old upper half, back the new lower half
            quad(x - w, x + w, (y + g * ca, zz + g * sa), (y + h * ca, zz + h * sa), uvof(cur, True)); quad(x + w, x - w, (y + h * ca, zz + .004 * (1 if an < 1.57 else 1) + h * sa - .008 * ca), (y + g * ca, zz + g * sa - .008 * ca), tuple(uvof(nxt if ph > 0 else cur, False)[i] for i in (2, 1, 0, 3)))
            if ph == 0: V[k - 2:k] = V[k - 4:k - 2] - np.array([0, 0, .03])
    me = S["me"]; me.vertices.foreach_set("co", V.astype("f4").ravel()); me.uv_layers[0].data.foreach_set("uv", U.astype("f4").ravel()); me.update()
    c = S["cam"]; a = io(seg(t, 0, 4.6)); b = io(seg(t, 4.9, 6.6)); d = io(seg(t, 8.0, 9.8))
    P = lambda *q: tuple(q)
    p0, l0 = P(lerp(-3.0, -5.5, a), lerp(-4.5, -5, a), lerp(16, 34.5, a)), P(0, lerp(0, .2, a), 0); p1, l1 = P(4.6, -14.0, 14.5), P(1.7, -6.1, 0); p2, l2 = P(-3.0, -4.5, 16), P(0, 0, 0)
    m = lambda A, B_, q: tuple(lerp(x, y, q) for x, y in zip(A, B_)); p = m(m(p0, p1, b), p2, d); q = m(m(l0, l1, b), l2, d); c.at(p, q, 38, focus=q, fstop=2.4, upv=(0, 1, 0))
