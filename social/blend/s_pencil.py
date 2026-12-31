"""A zip that sticks: the slider jerks and stays put, an ordinary pencil is rubbed along the teeth, graphite is slippery, the slider runs. The zip itself is s_zipper (1 unit = one tooth step)."""
from kit import *
import numpy as np
import s_zipper as Z
DUR = 12.4; SPP = 38; SHUTTER = .45; S = {}; CUTS = (0., 3.1, 8.1); S1 = 2.0
RP = 2.25                                                            # half of the pencil, flat to flat
def tug(t): return sum(a * math.exp(-((t - b) / .10) ** 2) * (1 if t < b else 1) + .10 * cl((t - b) / .1) for a, b in ((.70, .55), (.85, 1.12), (.75, 1.55), (1.10, 2.22)))
def scene():
    Z.scene(); W = Z.S0; vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    for m in D.materials:
        b = m.node_tree.nodes.get("Principled BSDF") if m.use_nodes else None
        if b is None: continue
        if m.name.startswith("shell"): b.inputs["Base Color"].default_value = (.60, .50, .36, 1); b.inputs["Sheen Tint"].default_value = (1., .95, .85, 1)
        if m.name.startswith("lin"): b.inputs["Base Color"].default_value = (.10, .13, .06, 1)
        if m.name.startswith("tape"):
            for n in m.node_tree.nodes:
                if n.type == "VALTORGB": n.color_ramp.elements[0].color = (.060, .085, .035, 1); n.color_ramp.elements[1].color = (.150, .195, .085, 1)
    # the tab stays plain here: no name on a garment, only on the pencil
    for o in D.objects:
        if o.name.startswith("tab"): o.data.materials.clear(); o.data.materials.append(grime(mat("tabplain", (.86, .60, .27), .20, 1.0), 13, .02))
    # graphite on the teeth: how much is written in each tooth's own colour
    m = W["brass"]; n, l, b = nodes(m); oi = N(n, "ObjectInfo"); sp = N(n, "SeparateColor"); l.new(oi.outputs["Color"], sp.inputs[0]); geo = N(n, "NewGeometry"); sx = N(n, "SeparateXYZ"); l.new(geo.outputs["Position"], sx.inputs[0]); up = N(n, "MapRange"); up.inputs[1].default_value = -.30; up.inputs[2].default_value = .45; l.new(sx.outputs[2], up.inputs[0]); no = N(n, "TexNoise"); no.inputs["Scale"].default_value = 3.4; no.inputs["Detail"].default_value = 6; l.new(geo.outputs["Position"], no.inputs["Vector"]); nr = N(n, "MapRange"); nr.inputs[1].default_value = .16; nr.inputs[2].default_value = .44; l.new(no.outputs[0], nr.inputs[0])
    def mul(p, q): x = N(n, "Math"); x.operation = "MULTIPLY"; l.new(p, x.inputs[0]); l.new(q, x.inputs[1]); return x.outputs[0]
    f = mul(mul(sp.outputs[0], up.outputs[0]), nr.outputs[0]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = b.inputs["Base Color"].default_value; mx.inputs[7].default_value = (.100, .098, .098, 1); l.new(f, mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"])
    for o, *_ in W["teeth"]: o.color = (0, 0, 0, 1)
    # the pencil: six flat sides, sharpened, the name in gold
    P = S["pen"] = link(D.objects.new("pencil", None)); a = [math.pi / 6 + i * math.pi / 3 for i in range(6)]; rc = RP / math.cos(math.pi / 6); hx = obj("hex", prism([(rc * math.cos(q), rc * math.sin(q)) for q in a], 0, 96, "hex", .16, 3)); sl = .245; con = obj("con", lathe([(0, 0), (.30, 0), (.30 + sl * 1.7, 1.7), (.30 + sl * 1.9, 1.9), (.30 + sl * 100, 100), (0, 100)], 160)); bpy.context.view_layer.update(); mods(hx, ("BOOLEAN", {"object": con, "operation": "INTERSECT", "solver": "EXACT"})); D.objects.remove(con); me = hx.data; me.materials.clear()
    pt = mat("paint", (.62, .035, .022), .20, 0, Coat_Weight=1., Coat_Roughness=.05); wd = mat("cedar", (.66, .40, .20), .62); nn, l, b = nodes(wd); c = N(nn, "TexCoord"); mp = N(nn, "Mapping"); mp.inputs["Scale"].default_value = (2.2, 2.2, .18); l.new(c.outputs["Object"], mp.inputs[0]); q = N(nn, "TexNoise"); q.inputs["Scale"].default_value = 2.; q.inputs["Detail"].default_value = 6; l.new(mp.outputs[0], q.inputs["Vector"]); r = N(nn, "MapRange"); r.inputs[1].default_value = .35; r.inputs[2].default_value = .65; r.inputs[3].default_value = .78; r.inputs[4].default_value = 1.18; l.new(q.outputs[0], r.inputs[0]); hs = N(nn, "HueSaturation"); hs.inputs["Color"].default_value = (.66, .40, .20, 1); l.new(r.outputs[0], hs.inputs["Value"]); l.new(hs.outputs[0], b.inputs["Base Color"]); gr = grime(mat("graphite", (.055, .056, .062), .36, .55), 6., .08); [me.materials.append(x) for x in (pt, wd, gr)]
    for p in me.polygons: v = p.center; rr = math.hypot(v.x, v.y); on = abs(rr - (.30 + sl * v.z)) < .10 and abs(p.normal.z) > .12; p.material_index = 0 if not on and v.z > .05 else (2 if v.z < 1.80 else 1); p.use_smooth = on
    hx.parent = P; S["ph"] = hx
    g = mat("gold", (.86, .60, .24), .25, 1.); S["plogo"] = decal("logo", lambda u, v: (RP + .012 + 0 * u, (v - .5) * 1.62, 11.2 + (1 - u) * 1.62 * 3.94), (.93, .78, .44), .38, 0., 80, 20, P)
    tip = obj("lead", lathe([(0, -.05), (.16, -.02), (.29, .10), (.33, .30), (.30 + sl * .5, .5), (0, .5)], 40), gr, 60, P)
    S["cam"] = Z.S0["cam"]
def slider(t):
    if t < CUTS[2]: return S1 + tug(min(t, 3.0))
    return keys(t, (8.30, S1 + tug(3.)), (10.0, 27.))
PATH = ((3.95, -1, 2.2), (5.35, -1, 15.5), (5.75, 1, 15.5), (7.1, 1, 2.2))          # time, which row, steps above the slider
def rub(t):
    """tip of the pencil: which row it is on (as x), how far along, height above the teeth"""
    s0 = slider(3.)
    if t < PATH[1][0]: q = cl((t - PATH[0][0]) / (PATH[1][0] - PATH[0][0])); v = lerp(PATH[0][2], PATH[1][2], q); x = -Z.g(v); h = 0.
    elif t < PATH[2][0]: q = io(cl((t - PATH[1][0]) / .4)); v = PATH[1][2]; x = lerp(-Z.g(v), Z.g(v), q); h = 1.6 * math.sin(math.pi * q)
    else: q = cl((t - PATH[2][0]) / (PATH[3][0] - PATH[2][0])); v = lerp(PATH[2][2], PATH[3][2], q); x = Z.g(v); h = 0.
    on = PATH[0][0] < t < PATH[3][0] and h == 0.; x += (.42 * math.sin(t * 26.) if on else 0.) ; return x, v + s0, h
def frame(t):
    c = S["cam"]; k = 0 if t < CUTS[1] else 1 if t < CUTS[2] else 2; s_ = slider(t); pull = math.exp(-((t - .55) / .12) ** 2) + math.exp(-((t - 1.12) / .12) ** 2) + math.exp(-((t - 1.55) / .12) ** 2) + 1.2 * math.exp(-((t - 2.22) / .14) ** 2) if k == 0 else 0.
    if k == 1: Z.pose(s_, 0, lerp(-2.25, -.45, io(cl((t - 3.1) / .1))), 1.6)
    elif k == 2: x = cl((t - 10.05) / 1.2); Z.pose(s_, 0, -2.45 + .05 * math.sin(t * 9) + 1.95 * io(x), 1.6)
    else: Z.pose(s_, 0, -2.15 - .32 * pull, 1.6, -.012 * pull)
    for o, side, i in Z.S0["teeth"]:
        v = i - slider(3.); g = 0.
        if 1. < v < 17.: tt = PATH[0][0] + (v - 2.2) / 13.3 * 1.4 if side < 0 else PATH[2][0] + (15.5 - v) / 13.3 * 1.35; g = cl((t - tt) / .12) * (.80 + .2 * math.sin(i * 7.3))
        o.color = (g, 0, 0, 1)
    P = S["pen"]
    if k == 0: [setattr(o, "hide_render", True) for o in P.children]
    else: [setattr(o, "hide_render", False) for o in P.children]
    if k == 1:
        x, y, h = rub(t); e = 1 - io(cl((t - 3.15) / .8)); f = io(cl((t - PATH[3][0]) / .8)); q = max(e, f); d = Vector((.62, -.42 + .05 * math.sin(t * 13), .66)).normalized(); P.location = Vector((x, y, .84 + h)) + d * (26 * q) + Vector((6 * q, -5 * q, 4 * q)); W = Vector((-.55, -.30, .30)); X_ = (W - d * W.dot(d)).normalized(); Y_ = d.cross(X_); P.rotation_euler = Matrix((X_, Y_, d)).transposed().to_euler()
    if k == 2:
        d = Vector((-.035, -.99, .03)).normalized(); X_ = Vector((0, 0, 1)); X_ = (X_ - d * X_.dot(d)).normalized(); Y_ = d.cross(X_); P.location = (6.7, 28.2, 6.1); P.rotation_euler = Matrix((X_, Y_, d)).transposed().to_euler()
    if k == 0: z_ = io(cl(t / 3.1)); c.at((-7 + 3 * z_, -15.5 + 1. * z_, 27 - 2 * z_), (0, 4.4, .4), 34, focus=(0, 2.5, 1.8), fstop=.7)
    elif k == 1: u = t - 3.1; z_ = io(cl(u / 4.8)); yy = keys(t, (3.6, 6.), (5.3, 9.), (7.2, 6.)); c.at((-6.5 + 2. * z_, yy - 14.5, 24.5), (.4, yy + 2.2, .6), 34, focus=(0, yy + 1.5, .9), fstop=.6)
    else: y = keys(t, (8.1, 6.5), (10.2, 16.5)); d = keys(t, (8.1, 26.), (11.0, 40.)); c.at((-6 + 7.5 * io(cl((t - 8.1) / 2.9)), y - 16 - .1 * (d - 26), d), (keys(t, (8.1, 0.), (10.9, 3.4)), y + .5, 0), 34, focus=(1, y, 2.), fstop=.9)
