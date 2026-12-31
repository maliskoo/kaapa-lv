"""One second to midnight: a pocket watch, its dial opens, two rubies hold a golden wheel and let it go tooth by tooth, the hands meet at XII. Movement worked out in watch_geo.py. Unit: escape wheel radius 10."""
from kit import *
import numpy as np, watch_geo as G
from PIL import Image
from shapely.geometry import Point, LineString, Polygon
from shapely.ops import unary_union
DUR = 14.9; SPP = 52; SHUTTER = .5; S = {}; CX, CY = 0., 13.; ZD = 17.; AMP = 100.; TAB = G.table(AMP); BX, BY = G.BC; PX, PY = G.PC
# ticks: five a second, then time slows down inside the watch, and the last one is midnight
TK = [.06 + .2 * k for k in range(13)] + [2.68, 2.92, 3.22, 3.62, 4.16, 4.90, 6.06, 7.36, 8.62, 9.60, 10.26, 10.74, 11.16, 11.60, 12.10]; TK = [TK[0] - .4, TK[0] - .2] + TK; K1 = len(TK) - 1; TK += [12.74, 13.02, 13.26] + [13.48 + .2 * k for k in range(10)]
def beat(t):
    """beats done at second t; each crossing is stretched when time is slow"""
    k = max(i for i, x in enumerate(TK) if x <= t); a, b = TK[k], TK[k + 1]; w = (t - a) / (b - a); c = lerp(1., .24, cl((b - a - .2) / .8)); g = lambda u: u * (c + (1 - c) * (2 * abs(u)) ** 1.5); return k + g(w) if w < .5 else k + 1 + g(w - 1)
def state(t):
    p = beat(t); q = p % 2.; i = min(len(TAB) - 1, q / 2. * (len(TAB) - 1)); j = int(i); f = i - j; r = TAB[j] * (1 - f) + TAB[min(j + 1, len(TAB) - 1)] * f; return p, AMP * math.sin(math.pi * p), r[1], r[2] - TAB[0, 2] + 24. * math.floor(p / 2.)
def seconds(t):
    """second hand: a small step at every tick"""
    n = -K1 - 1.
    for k, x in enumerate(TK): u = cl((t - x + .012) / .055); n += 1. if u >= 1 else (u * u * (3 - 2 * u) + .16 * math.sin(math.pi * u) * u if u > 0 else 0)
    return n * .2
def plates():
    N=4096; S=60.; q=N/S; H=np.full((N,N),.5,np.float32); rng=np.random.default_rng(4); R=2.05*q; n=int(R)+2; yy,xx=np.mgrid[-n:n+1,-n:n+1].astype(np.float32); rr=np.hypot(xx,yy); L=4000; base=rng.normal(size=(24,L)); ker=np.hanning(5); base=np.stack([np.convolve(b,ker/ker.sum(),'same') for b in base]); base=(base-base.mean(1,keepdims=True))/base.std(1,keepdims=True)
    for j in range(-1,int(S/2.55)+2):
        for i in range(-1,int(S/2.75)+2):
            x=int((i*2.75+(j%2)*1.37)*q); y=int(j*2.55*q); m=rr<R; v=.5+.13*base[rng.integers(24)][np.clip((rr*1.5).astype(int),0,L-1)]-.10*(rr/R)**6; x0,y0=x-n,y-n; a0,b0=max(0,-x0),max(0,-y0); a1,b1=min(2*n+1,N-x0),min(2*n+1,N-y0)
            if a1<=a0 or b1<=b0: continue
            sl=(slice(y0+b0,y0+b1),slice(x0+a0,x0+a1)); mm=m[b0:b1,a0:a1]; H[sl][mm]=v[b0:b1,a0:a1][mm]
    Image.fromarray((np.clip(H,0,1)*255).astype('u1')).save('/tmp/tick-plate.png')
def slab(g, z0, z1, m, bev=.08, name="slab", smooth=30, segs=2):
    """a flat part cut from sheet: any outline with holes, soft edges"""
    c = D.curves.new(name, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = (z1 - z0) / 2 - bev; c.bevel_depth = bev; c.bevel_resolution = segs; c.offset = -bev
    for p in (g.geoms if hasattr(g, "geoms") else [g]):
        for r in (p.exterior, *p.interiors):
            q = list(r.simplify(.004).coords)[:-1]; s = c.splines.new("POLY"); s.points.add(len(q) - 1); s.use_cyclic_u = True
            for i, v in enumerate(q): s.points[i].co = (v[0], v[1], 0, 1)
    o = link(D.objects.new(name, c)); bpy.context.view_layer.update(); me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o); me.transform(Matrix.Translation((0, 0, (z0 + z1) / 2))); me.materials.clear(); return obj(name, me, m, smooth)
def recentre(o, x, y): o.data.transform(Matrix.Translation((-x, -y, 0))); o.location = (x, y, 0); return o
def brushed(name, col, rough, scale=(60., 1.2, 1.), bump=.10, turned=False, aniso=0., **k):
    """metal with the fine lines of its polishing; turned: lines run round the middle"""
    m = mat(name, col, rough, 1., **k); n, l, b = nodes(m); c = N(n, "TexCoord"); v = c.outputs["Object"]
    if turned:
        s = N(n, "SeparateXYZ"); l.new(v, s.inputs[0]); x2 = N(n, "VectorMath", operation="LENGTH"); cb = N(n, "CombineXYZ"); l.new(s.outputs[0], cb.inputs[0]); l.new(s.outputs[1], cb.inputs[1]); l.new(cb.outputs[0], x2.inputs[0]); c2 = N(n, "CombineXYZ"); l.new(x2.outputs["Value"], c2.inputs[0]); v = c2.outputs[0]; scale = (26., 1., 1.)
    mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = scale; l.new(v, mp.inputs[0]); t = N(n, "TexNoise"); t.inputs["Scale"].default_value = 1.; t.inputs["Detail"].default_value = 5.; l.new(mp.outputs[0], t.inputs["Vector"]); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = 1.7; g.inputs["Detail"].default_value = 8.; l.new(c.outputs["Object"], g.inputs["Vector"])
    mr = N(n, "MapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .72; mr.inputs[3].default_value = rough * .95; mr.inputs[4].default_value = rough * 1.08; l.new(g.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"])
    bp = N(n, "Bump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .02; l.new(t.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"]); return m
def screw(x, y, z, r, m, a=.4):
    g = Point(0, 0).buffer(r, 48).difference(LineString([(-2 * r, 0), (2 * r, 0)]).buffer(r * .13, cap_style=2)); o = slab(g, 0, .55, m, .07, "screw", 30); o.location = (x, y, z); o.rotation_euler.z = a; f = obj("slot", lathe([(0, .16), (r * .96, .16), (r * .96, -.3)], 48), m, 30); f.parent = o; return o
def jewel(x, y, z, r, ruby, gold, parent=None):
    a = obj("chaton", lathe([(r * 1.02, -.3), (r * 1.02, .14), (r * 1.10, .20), (r * 1.42, .20), (r * 1.52, .10), (r * 1.52, -.3)], 72), gold, 40); b = obj("ruby", lathe([(0, .02), (.34 * r, .02), (.62 * r, .13), (.88 * r, .17), (r, .08), (r, -.3)], 72), ruby, 50)
    for o in (a, b): o.location = (x, y, z)
    return a, b
def scene():
    bpy.context.scene.cycles.transparent_max_bounces = 40; plates(); rng = np.random.default_rng(2); vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .36, rot=2.0, tint=(1., .97, .93), bg=hexc("#0e2a26"))
    gold = brushed("gold", (.93, .62, .24), .20, turned=True, bump=.12); gold2 = brushed("gold2", (.90, .58, .22), .16, (1.2, 1.2, 1.2), .03); steel = brushed("steel", (.60, .61, .64), .15, (1.4, 46., 1.), .10); blue = brushed("blue", (.020, .075, .42), .16, (2., 2., 2.), .03); dark = mat("dark", (.05, .05, .055), .4, 1.); pol_ = mat("pol", (.72, .73, .76), .07, 1.)
    ruby = mat("ruby", (.86, .015, .075), .04, 0, IOR=1.76, Transmission_Weight=.62, Coat_Weight=1., Coat_Roughness=.02); ruby.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (.9, .01, .06, 1); ruby.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = .10
    # plate: turned rings, a well for the balance and one for the wheel
    pm = mat("plate", (.66, .645, .62), .23, 1.); n, l, b = nodes(pm); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1 / 60., 1 / 60., 1); mp.inputs["Location"].default_value = (.5, .28, 0); l.new(c.outputs["Object"], mp.inputs[0]); t = N(n, "TexImage"); t.image = image("/tmp/tick-plate.png"); t.interpolation = "Cubic"; l.new(mp.outputs[0], t.inputs[0]); bp = N(n, "Bump"); bp.inputs["Strength"].default_value = .55; bp.inputs["Distance"].default_value = .045; l.new(t.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"]); g = N(n, "TexNoise"); g.inputs["Scale"].default_value = .5; g.inputs["Detail"].default_value = 9; l.new(c.outputs["Object"], g.inputs["Vector"]); mr = N(n, "MapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = .19; mr.inputs[4].default_value = .33; l.new(g.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"])
    well = unary_union([Point(BX, BY).buffer(15.4, 128), Point(0, 0).buffer(11.6, 96), LineString([(BX, BY), (0, 0)]).buffer(6.2, cap_style=2)]).buffer(.8, 16).buffer(-.8, 16); top = Point(0, 13).buffer(50, 160).difference(well); obj("floor", lathe([(0, -1.5), (54, -1.5)], 8), pm).location = (0, 13, 0); D.objects["floor"].location = (0, 0, 0); slab(top, -1.6, 0., pm, .10, "plate", 30)
    slab(Point(-12, -14.2).buffer(3.1, 64), -1.5, -.6, pm, .1, "post")
    for x, y, r, a in ((9.9, -13.2, 1.55, .5), (-13.8, 6.2, 1.55, 1.2), (12.4, 4.4, 1.2, 2.1), (-15.5, 34.5, 1.4, .2), (4.2, -17.5, 1.1, .9)): obj("sink", lathe([(r * 1.32, .012), (r * 1.32, .05), (r * 1.20, .02), (r * 1.18, -.4)], 64), pol_, 40).location = (x, y, 0); screw(x, y, -.12, r, blue, a)
    for x, y, z in ((0, 0, -1.5), (PX, PY, -1.5), (BX, BY, -1.5)): jewel(x, y, z + .02, .85, ruby, gold2)
    # the wheel that is held and let go, its pinion, and the big wheel that drives it
    w = S["wheel"] = link(D.objects.new("wh", None)); o = slab(G.wheel(), 2.15, 2.95, gold, .07, "escape", 30); o.parent = w; q = [obj("hub", lathe([(0, 3.7), (.55, 3.7), (.62, 3.55), (.62, 3.25), (1.55, 3.25), (1.65, 3.15), (1.65, 2.9)], 64), pol_, 30), slab(unary_union([Point(0, 0).buffer(1.25, 40), *[LineString([(0, 0), (2.05 * math.sin(i * math.tau / 7), 2.05 * math.cos(i * math.tau / 7))]).buffer(.33, 8) for i in range(7)]]), -.2, 1.95, pol_, .05, "pinion", 30)]
    for o in q: o.parent = w
    nt = 63; r4 = 17.; teeth = [Polygon([(math.cos(a + da) * r, math.sin(a + da) * r) for r, da in ((r4 - 1.1, -.028), (r4 - .1, -.026), (r4 + .55, -.013), (r4 + .85, 0), (r4 + .55, .013), (r4 - .1, .026), (r4 - 1.1, .028))]) for a in (i * math.tau / nt for i in range(nt))]; g4 = unary_union([Point(0, 0).buffer(r4 - .95, 128).difference(Point(0, 0).buffer(r4 - 3.4, 128)), *teeth, Point(0, 0).buffer(3.2, 48), *[LineString([(0, 0), (math.cos(i * math.tau / 5) * (r4 - 2), math.sin(i * math.tau / 5) * (r4 - 2))]).buffer(1.0) for i in range(5)]]).buffer(-.5, 12).buffer(.5, 12); g4 = unary_union([g4, *teeth]).difference(Point(0, 0).buffer(.8)); f = S["four"] = slab(g4, .55, 1.35, gold, .07, "fourth", 30); f.location = (-12.05, -14.15, 0); obj("h4", lathe([(0, 2.6), (.6, 2.6), (.7, 2.45), (.7, 1.9), (1.7, 1.9), (1.8, 1.75), (1.8, 1.3)], 48), pol_, 30).location = f.location
    # lever with its two rubies
    v = S["lever"] = link(D.objects.new("lv", None)); v.location = (PX, PY, 0); o = slab(G.lever(), 2.0, 3.05, steel, .11, "fork", 30, 3); o.data.transform(Matrix.Translation((-PX, -PY, 0))); o.parent = v
    for s in (-1, 1): o = slab(G.stone(s), 1.75, 3.30, ruby, .05, "stone", 30); o.data.transform(Matrix.Translation((-PX, -PY, 0))); o.parent = v
    obj("arbor", lathe([(0, 4.3), (.34, 4.3), (.42, 4.2), (.42, 3.7), (.95, 3.62), (1.05, 3.5), (1.05, 3.0)], 64), pol_, 30).parent = v
    # balance: rim with its screws, two arms, roller with the ruby pin, blue spring
    h = S["bal"] = link(D.objects.new("bl", None)); h.location = (BX, BY, 0); ro, ri = 12.6, 11.1; rim = Point(0, 0).buffer(ro, 160).difference(Point(0, 0).buffer(ri, 160)); arm = unary_union([Polygon([(-1.5, 0), (-.85, ri + .4), (.85, ri + .4), (1.5, 0), (.85, -ri - .4), (-.85, -ri - .4)]), Point(0, 0).buffer(2.5, 48)]); arm = unary_union([rim, arm]).buffer(-.5, 14).buffer(.5, 14)
    for o in (slab(rim, 6.0, 7.7, gold, .10, "rim", 30), slab(arm, 6.35, 7.05, gold, .08, "arms", 30), obj("roller", lathe([(0, 4.25), (2.95, 4.25), (3.05, 4.35), (3.05, 4.7), (2.95, 4.8), (.9, 4.8), (.9, 6.4)], 96), pol_, 30), obj("staff", lathe([(0, 10.9), (.3, 10.9), (.4, 10.8), (.4, 9.6), (1.25, 9.55), (1.35, 9.45), (1.35, 8.3), (1.0, 8.2), (1.0, 7.0)], 64), pol_, 30)): o.parent = h
    pin = slab(Point(0, 0).buffer(.43, 24).intersection(Point(0, .20).buffer(.52, 24)), 2.0, 4.4, ruby, .04, "pin", 40); pin.parent = h; pin.location = (0, -G.RJ, 0)
    sc = lathe([(0, 1.35), (.46, 1.35), (.56, 1.25), (.56, .35), (.30, .30), (.30, -.2)], 32)
    for i in range(16):
        a = i * math.tau / 16 + math.tau / 32; o = obj("bs", sc, gold2, 30); o.parent = h; o.location = (ro * math.cos(a), ro * math.sin(a), 6.85); o.rotation_euler = (0, math.pi / 2, a); o.rotation_mode = "XYZ"
    N_ = 1500; S["n"] = N_; S["sp"] = fast(np.zeros((N_ * 4, 3)), G4(N_), "spring", blue); S["sp"].location = (BX, BY, 0)
    # bridge over the balance, striped, with a jewel and two blue screws
    cm = mat("cock", (.70, .685, .66), .22, 1.); n, l, b = nodes(cm); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Rotation"].default_value = (0, 0, .62); l.new(c.outputs["Object"], mp.inputs[0]); wv = N(n, "TexWave"); wv.wave_profile = "SAW"; wv.inputs["Scale"].default_value = .115; l.new(mp.outputs[0], wv.inputs["Vector"]); nz = N(n, "TexNoise"); m2 = N(n, "Mapping"); m2.inputs["Scale"].default_value = (.5, 22., 1); l.new(mp.outputs[0], m2.inputs[0]); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 5; l.new(m2.outputs[0], nz.inputs["Vector"]); ad = N(n, "Math", operation="MULTIPLY_ADD"); ad.inputs[1].default_value = .05; l.new(nz.outputs[0], ad.inputs[0]); l.new(wv.outputs["Fac"], ad.inputs[2]); bp = N(n, "Bump"); bp.inputs["Strength"].default_value = .8; bp.inputs["Distance"].default_value = .55; l.new(ad.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Normal"])
    ck = unary_union([Point(BX, BY).buffer(3.5, 48), Polygon([(BX - 1.2, BY + 2.6), (BX + 3.2, BY - .6), (BX + 11.5, BY + 9.6), (BX + 20., BY + 13.), (BX + 14., BY + 23.), (BX + 7.4, BY + 13.6)])]).buffer(.9, 14).buffer(-1.8, 14).buffer(.9, 14).difference(Point(BX, BY).buffer(1.95, 48)); slab(ck, 11.0, 12.9, cm, .22, "cock", 30, 4); slab(ck.intersection(Polygon([(BX + 10.8, BY + 24), (BX + 14.2, BY + 9.8), (BX + 30, BY), (BX + 30, BY + 30)])), -.1, 11.1, cm, .1, "foot", 30); jewel(BX, BY, 12.72, 1.28, ruby, gold2)
    for x, y, a in ((14.6, 14.3, .3), (12.7, 18.2, 1.4)): screw(BX + x, BY + y, 12.75, 1.15, blue, a)
    # dial, hands, case; everything here opens like an iris when S["hole"] grows
    S["iris"] = []
    def iris(m, edge=True):
        n, l, b = nodes(m); ge = N(n, "NewGeometry"); sb = N(n, "VectorMath", operation="SUBTRACT"); sb.inputs[1].default_value = (CX, CY, 0); l.new(ge.outputs["Position"], sb.inputs[0]); mu = N(n, "VectorMath", operation="MULTIPLY"); mu.inputs[1].default_value = (1, 1, 0); l.new(sb.outputs[0], mu.inputs[0]); ln = N(n, "VectorMath", operation="LENGTH"); l.new(mu.outputs[0], ln.inputs[0]); gt = N(n, "Math", operation="GREATER_THAN"); l.new(ln.outputs["Value"], gt.inputs[0]); S["iris"].append(gt.inputs[1]); gt.inputs[1].default_value = -1.
        o = next(x for x in n if x.type == "OUTPUT_MATERIAL"); tr = N(n, "BsdfTransparent"); mx = N(n, "MixShader"); l.new(gt.outputs[0], mx.inputs[0]); l.new(tr.outputs[0], mx.inputs[1]); l.new(b.outputs[0], mx.inputs[2]); l.new(mx.outputs[0], o.inputs[0]); return m
    en = mat("enamel", (.86, .835, .77), .22, 0, Coat_Weight=1., Coat_Roughness=.03, Coat_IOR=1.55, Subsurface_Weight=.12); en.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (.5, .4, .3); n, l, b = nodes(en); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (1 / 108., 1 / 108., 1); mp.inputs["Location"].default_value = (.5, .5, 0); l.new(c.outputs["Object"], mp.inputs[0]); t = N(n, "TexImage"); t.image = image(os.path.join(HERE, "..", "data", "tick-dial.png")); t.interpolation = "Cubic"; t.extension = "CLIP"; l.new(mp.outputs[0], t.inputs[0]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.86, .835, .77, 1); mx.inputs[7].default_value = (.010, .010, .014, 1); l.new(t.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"]); wv = N(n, "TexNoise"); wv.inputs["Scale"].default_value = .11; l.new(c.outputs["Object"], wv.inputs["Vector"]); bp = N(n, "Bump"); bp.inputs["Strength"].default_value = .25; bp.inputs["Distance"].default_value = .5; l.new(wv.outputs[0], bp.inputs["Height"]); l.new(bp.outputs[0], b.inputs["Coat Normal"]); iris(en)
    dl = obj("dial", lathe([(0, .55), (20, .52), (38, .36), (48, .12), (51.4, 0), (52, -.2), (52, -1.4), (0, -1.4)], 200), en, 40); dl.location = (CX, CY, ZD); bh = iris(brushed("bluehand", (.016, .06, .36), .13, (2., 2., 2.), .03)); rh = iris(mat("red", (.62, .020, .018), .22, 0, Coat_Weight=1.)); gh = iris(brushed("goldhand", (.92, .62, .25), .16, (2, 2, 2), .03)); S["hands"] = []
    spade = lambda L, w, s: unary_union([Polygon([(-w * .55, -7 * s), (w * .55, -7 * s), (w * .5, 0), (w, L * .52), (-w, L * .52), (-w * .5, 0)]), Point(0, 0).buffer(2.4, 48), Point(-1.9 * s, L * .60).buffer(2.3 * s, 32), Point(1.9 * s, L * .60).buffer(2.3 * s, 32), Polygon([(-3.6 * s, L * .63), (3.6 * s, L * .63), (.35, L * .88), (.22, L), (-.22, L), (-.35, L * .88)])]).buffer(.4, 10).buffer(-.8, 10).buffer(.4, 10)
    for g, z, m in ((spade(29.5, .85, 1.05), 1.6, bh), (unary_union([Polygon([(-.55, -8), (.55, -8), (.62, 0), (.95, 22), (.22, 46.2), (-.22, 46.2), (-.95, 22), (-.62, 0)]), Point(0, 0).buffer(2.0, 48)]).buffer(.3, 8).buffer(-.3, 8), 2.7, bh), (unary_union([Polygon([(-.34, -13), (.34, -13), (.30, 0), (.11, 48.6), (-.11, 48.6), (-.30, 0)]), Point(0, 0).buffer(1.5, 40), Point(0, -13).buffer(1.7, 40)]).buffer(.15, 6).buffer(-.15, 6), 3.8, rh)): o = slab(g, z, z + .62, m, .16, "hand", 30, 3); o.location = (CX, CY, ZD); S["hands"].append(o)
    cp = obj("cap", lathe([(0, 5.5), (.7, 5.42), (1.05, 5.1), (1.1, 4.4), (1.1, 1.0)], 64), gh, 40); cp.location = (CX, CY, ZD); cs = iris(brushed("case", (.93, .62, .25), .12, turned=True, bump=.05)); obj("bezel", lathe([(52., -2.), (52., .9), (52.5, 1.6), (53.6, 2.9), (55.2, 4.1), (57.2, 4.5), (59.2, 3.8), (60.6, 2.2), (61.2, 0), (61.2, -6)], 240), cs, 40).location = (CX, CY, ZD)
    area((-95, 85, 95), (0, 18, 0), 62, 225000, (1., .95, .88)); S["top"] = area((26, 62, 150), (0, 12, 0), 62, 1, (1., .97, .93)); area((110, 0, 62), (0, 10, 0), 40, 60000, (.84, .92, 1.)); area((-10, -120, 48), (0, 10, 2), 46, 42000, (1., .96, .90)); S["fw"] = [area((-75, 125, 62), (0, 30, 17), 34, 1, (1., .10, .06)), area((95, 118, 56), (0, 30, 17), 34, 1, (1., .55, .12))]; S["cam"] = Cam(28); S["front"] = [dl, cp, D.objects["bezel"], *S["hands"]]
def G4(n):
    i = np.arange(n - 1)[:, None] * 4; j = np.arange(4)[None]; k = (j + 1) % 4; return np.stack([i + j, i + k, i + 4 + k, i + 4 + j], -1).reshape(-1, 4)
def spring(phi):
    """flat spiral: inner end turns with the balance, outer end stays; the length of the wire does not change"""
    n = S["n"]; a, b, T0 = 1.45, 9.4, 11.5 * math.tau; L = T0 * (a + b) / 2; T = T0 - math.radians(phi); g = (b - a) / (L / T - a) - 1; u = np.linspace(0, 1, n); r = a + (b - a) * u ** g; th = .9 + T * u - T; w = .085; c, s = np.cos(th), np.sin(th); V = np.empty((n, 4, 3)); br = np.clip((u - .975) / .02, 0, 1) * .0
    for k, (dr, z) in enumerate(((-w, 8.55), (w, 8.55), (w, 9.35), (-w, 9.35))): V[:, k] = np.stack([(r + dr) * c, (r + dr) * s, np.full(n, z) + br], -1)
    setv(S["sp"].data, V.reshape(-1, 3))
def frame(t):
    p, phi, al, th = state(t); S["wheel"].rotation_euler = (0, 0, -math.radians(th)); S["four"].rotation_euler = (0, 0, math.radians(th * 7 / 63) + .024); S["lever"].rotation_euler = (0, 0, math.radians(al)); S["bal"].rotation_euler = (0, 0, math.radians(phi)); spring(phi)
    s = seconds(t); [setattr(o, "rotation_euler", (0, 0, -math.radians(a))) for o, a in zip(S["hands"], (s / 120., s / 10., s * 6.))]
    hole = keys(t, (2.30, -1.), (3.30, 66.), (9.95, 66.), (10.95, -1.)); [setattr(i, "default_value", hole) for i in S["iris"]]; [setattr(o, "hide_render", hole > 63) for o in S["front"]]; S["top"].data.energy = 1 + 58000 * io(seg(hole, 0, 62))
    # midnight: two fireworks somewhere outside light the dial, the second one crackles
    red = 560000 * (math.exp(-(t - 12.50) / .34) * cl((t - 12.50) / .05) if t > 12.50 else 0); u = t - 12.93; gd = 470000 * (math.exp(-u / .42) * cl(u / .05) + .55 * math.exp(-((u - .75) / .45) ** 2) * (.35 + abs(noise1(t * 11., 2.)))) if u > 0 else 0
    for o, e in zip(S["fw"], (red, gd)): o.data.energy = 1 + e
    K = ((0., (-26., -30., 66.), (1., 39., 17.), 30., 5.), (1.7, (-20., -22., 74.), (.5, 37., 17.), 30., 5.), (3.5, (-9., -20., 100.), (0., 13., 4.), 28., 5.), (4.5, (-9., -24., 76.), (-1., 11.5, 3.), 27., 3.), (5.9, (-13., -13., 48.), (-4.0, 9.3, 2.6), 17.5, 2.4), (6.5, (-10., -13., 48.), (-2.6, 9.4, 2.6), 17.5, 2.4), (7.35, (12., -12., 48.), (4.0, 9.4, 2.6), 17.5, 2.4), (8.6, (7., -19., 25.), (.1, 18.8, 3.2), 27., 2.0), (9.7, (-8., -14., 92.), (0., 14., 5.), 28., 5.), (11.2, (0., 6., 172.), (0., 14., 17.), 36., 8.), (14.9, (0., 8., 158.), (0., 15.5, 17.), 36., 8.))
    g = lambda i: smooth(t, [k[0] for k in K], [k[i] for k in K]); S["cam"].at(tuple(g(1)), tuple(g(2)), float(g(3)[0]), focus=tuple(g(2)), fstop=float(g(4)[0]))
def smooth(t, X, Y):
    """one flowing camera path through all points (no stop at each one)"""
    Y = [np.atleast_1d(np.array(y, float)) for y in Y]
    if t <= X[0]: return Y[0]
    if t >= X[-1]: return Y[-1]
    i = max(j for j in range(len(X) - 1) if X[j] <= t); h = X[i + 1] - X[i]; u = (t - X[i]) / h
    def m(j):
        if j in (0, len(X) - 1): return 0 * Y[0]
        a, b = (Y[j] - Y[j - 1]) / (X[j] - X[j - 1]), (Y[j + 1] - Y[j]) / (X[j + 1] - X[j]); return np.where(a * b <= 0, 0, 2 * a * b / np.where(a + b == 0, 1, a + b))
    return (2 * u ** 3 - 3 * u * u + 1) * Y[i] + (u ** 3 - 2 * u * u + u) * h * m(i) + (3 * u * u - 2 * u ** 3) * Y[i + 1] + (u ** 3 - u * u) * h * m(i + 1)
