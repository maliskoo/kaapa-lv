"""Why tyres go soft in the frost: cold air takes less room, the needle of the gauge sinks, the tyre squats; from under a sheet of glass the footprint grows and its middle lifts; air goes in again. Units: cm, axle = y, the wheel looks at -y, the road is z = 0."""
from kit import *
import numpy as np
import s_wheel as WH
from s_tyre import RAD
from s_velvet import hairs, move
DUR = 13.4; SPP = 38; SHUTTER = .4; S = {}; CUTS = (0., 4.6, 9.0); TAU = 2 * math.pi; RIM = 10.9
PUMP = (9.55, 10.25, 10.95, 11.65)
def bar(t):
    """what the gauge shows"""
    v = keys(t, (.9, 2.30), (4.2, 1.90), (6.2, 1.90)) if t < 9 else 1.90 + sum(.105 * (1 - math.exp(-7 * (t - p))) * (1 + .5 * math.exp(-5 * (t - p)) * math.sin(22 * (t - p))) for p in PUMP if t > p); return v
def sink(t):
    if 4.6 <= t < 9.: return keys(t, (5.0, 1.45), (6.9, 3.55), (7.6, 3.55), (8.6, 1.45))
    return 1.45 + (2.32 - max(1.85, min(2.32, bar(t)))) / .42 * 2.1
def cold(t): return io(cl((t - .5) / 3.6)) if t < 9. else 1.
def ss(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def scene():
    rng = np.random.default_rng(14); WH.scene(); sc = bpy.context.scene; sc.render.film_transparent = False; bg = hexc("#b9c7ee"); sc.world = D.worlds.new("w2"); world("studio", .42, rot=2.2, tint=(.95, .98, 1.), bg=bg); S["def"] = []
    for o in list(D.objects):
        if o.type in ("LIGHT", "CAMERA") or o.name.startswith("well"): D.objects.remove(o)
        elif o.type == "MESH" and o.name.startswith(("tread", "side")):
            n = len(o.data.vertices); c = np.empty(n * 3, "f4"); o.data.vertices.foreach_get("co", c); c = c.reshape(-1, 3); i = np.where((c[:, 2] < RIM) & (np.abs(c[:, 0]) < 17))[0]; S["def"].append((o, c.copy(), i, o.name.startswith("side")))
    S["wheel"] = [o for o in D.objects if o.type == "MESH"]
    for m in D.materials:
        if not m.use_nodes: continue
        nn, l = m.node_tree.nodes, m.node_tree.links
        for x in [x for x in nn if x.type == "NEW_GEOMETRY"]:
            to = [k_.to_socket for k_ in x.outputs["Position"].links]
            if to: tc = N(nn, "TexCoord"); [l.new(tc.outputs["Object"], q) for q in to]
    # frost that creeps over the rubber, and what is seen through milky glass from below
    rub = next(m for m in D.materials if m.name.startswith("rubber")); n, l, b = nodes(rub); ou = next(x for x in n if x.type == "OUTPUT_MATERIAL"); tc = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = 3.1; a.inputs["Detail"].default_value = 14; a.inputs["Roughness"].default_value = .66; l.new(tc.outputs["Object"], a.inputs["Vector"]); v2 = N(n, "TexVoronoi"); v2.inputs["Scale"].default_value = 7.; l.new(tc.outputs["Object"], v2.inputs["Vector"]); sb = N(n, "Math"); sb.operation = "SUBTRACT"; ml = N(n, "Math"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = .10; l.new(v2.outputs[0], ml.inputs[0]); l.new(a.outputs[0], sb.inputs[0]); l.new(ml.outputs[0], sb.inputs[1]); S["fr"] = N(n, "Value"); mr = N(n, "MapRange"); mr.interpolation_type = "SMOOTHSTEP"; l.new(sb.outputs[0], mr.inputs[0]); l.new(S["fr"].outputs[0], mr.inputs[1]); ad = N(n, "Math"); ad.operation = "ADD"; ad.inputs[1].default_value = .42; mr.inputs[4].default_value = .50; l.new(S["fr"].outputs[0], ad.inputs[0]); l.new(ad.outputs[0], mr.inputs[2]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = b.inputs["Base Color"].default_value; mx.inputs[7].default_value = (.72, .80, .90, 1); l.new(mr.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"])
    g = N(n, "NewGeometry"); sx = N(n, "SeparateXYZ"); l.new(g.outputs["Position"], sx.inputs[0]); hz = N(n, "MapRange"); hz.interpolation_type = "SMOOTHSTEP"; hz.inputs[1].default_value = .015; hz.inputs[2].default_value = .55; l.new(sx.outputs[2], hz.inputs[0]); em = N(n, "Emission"); cr = N(n, "Mix"); cr.data_type = "RGBA"; cr.inputs[6].default_value = (.012, .013, .017, 1); cr.inputs[7].default_value = (.50, .60, .78, 1); l.new(hz.outputs[0], cr.inputs[0]); l.new(cr.outputs[2], em.inputs[0]); S["glass"] = N(n, "Value"); x = N(n, "MixShader"); l.new(S["glass"].outputs[0], x.inputs[0]); l.new(b.outputs[0], x.inputs[1]); l.new(em.outputs[0], x.inputs[2]); l.new(x.outputs[0], ou.inputs[0])
    # the road: rough, frozen, with snow blown into the hollows
    rm = mat("road", (.16, .17, .19), .75); n, l, b = nodes(rm); tc = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = .09; a.inputs["Detail"].default_value = 9; a.inputs["Roughness"].default_value = .62; l.new(tc.outputs["Object"], a.inputs["Vector"]); r = N(n, "MapRange"); r.interpolation_type = "SMOOTHSTEP"; r.inputs[1].default_value = .34; r.inputs[2].default_value = .56; l.new(a.outputs[0], r.inputs[0]); vo = N(n, "TexVoronoi"); vo.inputs["Scale"].default_value = 1.7; l.new(tc.outputs["Object"], vo.inputs["Vector"]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (.17, .18, .205, 1); mx.inputs[7].default_value = (.74, .80, .90, 1); l.new(r.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"]); ad = N(n, "Math"); ad.operation = "ADD"; l.new(vo.outputs[0], ad.inputs[0]); l.new(r.outputs[0], ad.inputs[1]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .25; B.inputs["Distance"].default_value = .15; l.new(ad.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"]); S["road"] = obj("road", box(900, 700, 2.), rm); S["road"].location = (0, 0, -1.0)
    # the gauge
    G = S["gau"] = link(D.objects.new("gauge", None)); G.location = (-6.2, -25., 30.2); G.scale = (.90, .90, .90); G.rotation_euler = (.10, .0, -.30); red = mat("red", (.62, .035, .022), .26, 0, Coat_Weight=.8, Coat_Roughness=.05); chrome = mat("chrome", (.80, .81, .83), .10, 1.); wh = mat("dial", (.88, .87, .84), .5); ink = mat("ink", (.02, .02, .022), .5); ry = lambda me: (me.transform(Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))), me)[1]; Q = S["gq"] = [obj("case", ry(lathe([(0, -3.2), (5.6, -3.2), (6.2, -2.9), (6.4, -2.2), (6.4, .5), (6.25, .8), (0, .8)], 160)), red, 40, G), obj("rim", ry(lathe([(5.75, .55), (6.3, .55), (6.5, .75), (6.5, 1.15), (6.25, 1.4), (5.95, 1.35), (5.75, 1.1), (5.75, .55)], 160)), chrome, 50, G), obj("face", ry(lathe([(0, .80), (5.8, .80), (5.8, .86), (0, .86)], 160)), wh, 40, G)]
    ang = lambda v: math.radians(225 - 270 * v / 4.); S["ang"] = ang
    for i in range(41):
        v = i / 10; a_ = ang(v); L = .85 if i % 10 == 0 else .62 if i % 5 == 0 else .38; q = obj("tk", box(L, .02, .13 if i % 10 == 0 else .075), ink, None, G); rr = 5.35 - L / 2; q.location = (rr * math.cos(a_), -.875, rr * math.sin(a_)); q.rotation_euler = (0, -a_, 0); Q.append(q)
    for i in range(5): a_ = ang(i); q = obj("nm", text(str(i), .86, depth=.03, bevel=.0), ink, 30, G); q.rotation_euler = (math.pi / 2, 0, 0); q.location = (3.75 * math.cos(a_), -.87, 3.75 * math.sin(a_)); Q.append(q)
    q = obj("nm", text("bar", .55, depth=.03, bevel=.0), ink, 30, G); q.rotation_euler = (math.pi / 2, 0, 0); q.location = (0, -.87, -4.1); Q.append(q); Q.append(decal("logo", lambda u, v: ((u - .5) * 3.5, 0 * u - .875, -2.35 + (v - .5) * 3.5 / 3.94), (.03, .03, .032), .5, 0, 60, 20, G))
    H = S["ndl"] = link(D.objects.new("ndl", None)); H.parent = G; H.location = (0, -1.0, 0); q = obj("needle", ry(prism([(-1.1, -.16), (4.6, -.035), (4.75, 0), (4.6, .035), (-1.1, .16)], 0, .06)), mat("ndlm", (.75, .03, .02), .35), 40, H); Q.append(q); Q.append(obj("hub", ry(lathe([(0, -.05), (.42, -.05), (.42, .16), (.3, .24), (0, .26)], 40)), ink, 40, H)); gl = D.materials.new("pane"); gl.use_nodes = True; nn, l = gl.node_tree.nodes, gl.node_tree.links; nn.clear(); ou = N(nn, "OutputMaterial"); tr = N(nn, "BsdfTransparent"); gs = N(nn, "BsdfGlossy"); gs.inputs["Roughness"].default_value = .02; lw = N(nn, "LayerWeight"); lw.inputs[0].default_value = .12; x = N(nn, "MixShader"); l.new(lw.outputs["Fresnel"], x.inputs[0]); l.new(tr.outputs[0], x.inputs[1]); l.new(gs.outputs[0], x.inputs[2]); l.new(x.outputs[0], ou.inputs[0]); q = obj("pane", ry(lathe([(0, 1.32), (3., 1.30), (5.9, 1.16)], 120)), gl, 180, G); q.visible_shadow = False; Q.append(q); Q.append(obj("stub", lathe([(0, -8.2), (.62, -8.2), (.62, -7.4), (.9, -7.3), (.9, -6.2), (0, -6.2)], 6), chrome, 30, G)); Q.append(obj("tag", box(.01, .01, .01), chrome, None, G))
    S["hose"] = hairs("hose", np.zeros((1, 60, 3)), .52, .52, mat("hosem", (.025, .025, .028), .45, 0, Coat_Weight=.2)); vs_ = obj("valve", lathe([(0, 0), (.42, 0), (.42, 1.4), (.55, 1.5), (.55, 3.2), (0, 3.2)], 40), chrome, 40); S["valve"] = vs_; a_ = math.radians(-106); S["va"] = np.array([17.9 * math.cos(a_), -8.6, RAD + 17.9 * math.sin(a_)]); vs_.rotation_euler = (math.pi / 2, 0, 0); S["g1"] = Q + [S["hose"], vs_]
    # falling snow
    b_ = bmesh.new(); bmesh.ops.create_icosphere(b_, subdivisions=2, radius=1.); me = D.meshes.new("fl"); b_.to_mesh(me); b_.free(); me.materials.append(mat("snow", (.93, .95, 1.), .7, 0, Emission_Color=(.9, .94, 1.), Emission_Strength=.35)); [setattr(p_, "use_smooth", True) for p_ in me.polygons]; S["snow"] = [(link(D.objects.new("fl", me)), rng.uniform(-34, 34), rng.uniform(-46, 55), rng.random(), rng.uniform(.10, .26), rng.uniform(0, TAU), rng.uniform(8, 13)) for _ in range(240)]
    S["LA"] = [area((-70, -90, 95), (0, 0, 15), 46, 92000, (1., .98, .96)), area((85, -70, 40), (0, 0, 18), 50, 42000, (.88, .94, 1.)), area((10, -150, 30), (0, 0, 16), 80, 26000, (.96, .98, 1.)), area((-20, 90, 120), (0, 0, 20), 60, 90000, (.92, .96, 1.))]; S["cam"] = Cam(30)
def squat(t, s, mid=0.):
    """the wheel goes down by s, the rubber below gives way and bulges"""
    for o, C, i, side in S["def"]:
        c = C[i]; x = c[:, 0]; zb = RAD - np.sqrt(np.clip(RAD ** 2 - x ** 2, 1, None)); d = s - zb; d = np.where(d > 2.5, d, .5 * np.log1p(np.exp(np.clip(d / .5, -30, 30)))) ; k = (RIM - zb - d) / (RIM - zb); z = RIM - (RIM - c[:, 2]) * k; q = np.clip((RIM - c[:, 2]) / (RIM - zb), 0, 1); w = np.clip((np.abs(c[:, 1]) - 5.) / 4., 0, 1); y = c[:, 1] + np.sign(c[:, 1]) * w * d * .85 * np.sin(math.pi * np.clip(q, 0, 1) ** 1.15); z = z + mid * np.exp(-(c[:, 1] / 3.4) ** 2) * ss(d / 1.2) * q ** 3; V = C.copy(); V[i, 1], V[i, 2] = y, np.maximum(z, s); V[:, 2] -= s; o.data.vertices.foreach_set("co", V.ravel()); o.data.update()
    for o in S["wheel"]:
        if not o.name.startswith(("tread", "side")): o.location.z = -s
def frame(t):
    k = 0 if t < CUTS[1] else 1 if t < CUTS[2] else 2; c = S["cam"]; s = sink(t); fr = cold(t); low = (s - 1.45) / 2.1; squat(t, s, .62 * low if k == 1 else 0.); S["fr"].outputs[0].default_value = lerp(.80, .35, fr); S["glass"].outputs[0].default_value = 1. if k == 1 else 0.
    for o in (*S["g1"], S["road"], *S["LA"], *[q[0] for q in S["snow"]]): o.hide_render = k == 1
    for o in S["wheel"]:
        if not o.name.startswith("tread"): o.hide_render = k == 1
    if k == 1:
        u = t - CUTS[1]; z_ = io(cl(u / 4.4)); c.at((4. - 3 * z_, 3. - 4. * z_, -86 + 4 * z_), (0, 0, 0), 30, upv=(1, .12 - .16 * z_, 0)); return
    S["ndl"].rotation_euler = (0, -S["ang"](bar(t) + (.006 * math.sin(31 * t) if k == 0 else 0)), 0); va = S["va"] - [0, 0, s]; S["valve"].location = va; G = S["gau"]; bpy.context.view_layer.update(); g0 = np.array(G.matrix_world @ Vector((0, 0, -8.0))); gd = np.array(G.matrix_world.to_3x3() @ Vector((0, 0, -1))); v1 = va + [0, -3.1, 0]; u = np.linspace(0, 1, 60)[:, None]; pulse = 0.
    p1, p2 = g0 + gd * 11., v1 + np.array([-1., -8., -5.]); move(S["hose"], ((1 - u) ** 3 * g0 + 3 * (1 - u) ** 2 * u * p1 + 3 * (1 - u) * u * u * p2 + u ** 3 * v1)[None])
    for o, x, y, ph, r, a, v in S["snow"]: p = (ph + t * v / 62.) % 1.; o.location = (x + 1.6 * math.sin(1.3 * t + a), y + 1.2 * math.cos(1.1 * t + a), 60 - 62 * p); o.scale = (r, r, r)
    if k == 0: z_ = io(cl(t / 4.6)); c.at((-25 + 4 * z_, -87 + 5 * z_, 22 - 3 * z_), (.9, -9, 19.6 + .3 * z_), 31, focus=(-5, -25, 28), fstop=2.8)
    else: u = t - CUTS[2]; z_ = io(cl(u / 4.4)); c.at((-21 - 2 * z_, -82 - 7 * z_, 19 + 3 * z_), (.9, -9, 18.6 + .9 * z_), 31, focus=(-5, -25, 28), fstop=2.8)
