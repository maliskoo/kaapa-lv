"""Still: the same boots from two shops on a balance: the scale is level, the prices are not. Unit: centimetres, x right, z up, camera from -y."""
from kit import *
import numpy as np
DUR = 1; SPP = 110; SIZE = (1080, 1350); S = {}; HB = 34.; AR = 13.2; PZ = 11.2
def rx(me, a=math.pi / 2): me.transform(Matrix.Rotation(a, 4, "X")); return me
def scene():
    world("studio", .62, rot=2.4, tint=(1., .99, .97)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    br = mat("brass", (.96, .70, .33), .20, .85); br2 = mat("brass2", (.96, .72, .38), .34, .7); wood = mat("wood", "#3b1d12", .30, 0, Coat_Weight=.7, Coat_Roughness=.08); n, l, b = nodes(wood); c = N(n, "TexCoord"); mp = N(n, "Mapping"); mp.inputs["Scale"].default_value = (.25, 3., 3.); w = N(n, "TexNoise"); w.inputs["Scale"].default_value = 1.6; w.inputs["Detail"].default_value = 8; l.new(c.outputs["Object"], mp.inputs[0]); l.new(mp.outputs[0], w.inputs["Vector"]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = (*hexc("#2a120a"), 1); mx.inputs[7].default_value = (*hexc("#7a4024"), 1); l.new(w.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"]); blk = mat("ink", "#1c0f0a", .5); ivory = mat("ivory", "#fbf3e2", .5)
    obj("base", prism(rrect(25, 12, 1.4, 14), 0, 2.4, "base", .5, 6), wood, 40)
    for x in (-11, 11):
        for y in (-4.6, 4.6): o = obj("foot", lathe([(0, -.9), (1.0, -.9), (1.15, -.5), (1.0, 0), (0, 0)], 32), br, 40); o.location = (x, y, 0)
    cv = [(q.x, q.z) if hasattr(q, "x") else (q[0], q[2]) for q in spline([(3.38, 0, 2.75), (2.9, 0, 3.35), (1.75, 0, 3.95), (1.2, 0, 4.9), (1.02, 0, 6.6), (1.3, 0, 7.6), (1.36, 0, 8.1), (1.22, 0, 8.7), (.98, 0, 9.7), (.84, 0, 12), (.74, 0, 20), (.78, 0, 26.6), (1.12, 0, 27.8), (1.28, 0, 28.5), (1.1, 0, 29.2), (.84, 0, 30.2), (.78, 0, 31.4), (.82, 0, HB - .6)], 9)]
    obj("col", lathe([(0, 2.4), (3.28, 2.4), (3.36, 2.48)] + cv + [(.5, HB + .2), (0, HB + .2)], 128), br, 50)
    # beam: a slender lattice, thicker at the middle, with hooks at the ends
    top = [(x, 1.05 * math.exp(-(x / 7.5) ** 2) + .34 + .10 * math.cos(x / AR * math.pi * .5)) for x in np.linspace(-AR - .5, AR + .5, 60)]; bot = [(x, -(.75 * math.exp(-(x / 6.) ** 2) + .30)) for x in np.linspace(AR + .5, -AR - .5, 60)]; bm_ = obj("beam", rx(prism((top + bot)[::-1], -.28, .28, "beam", .10, 3)), br); xs = []
    for sg in (-1, 1): xs.append(obj("x", rx(prism([(sg * 2.0, -.30), (sg * 2.0, .85), (sg * 5.2, .42), (sg * 8.8, .12), (sg * 8.8, -.02), (sg * 5.2, -.20)][::sg], -2, 2, "x", 0))))
    bpy.context.view_layer.update(); mods(bm_, *[("BOOLEAN", {"object": x, "operation": "DIFFERENCE", "solver": "EXACT"}) for x in xs]); [D.objects.remove(x) for x in xs]; shade(bm_, 35); bm_.location = (0, -1.0, HB)
    o = obj("pivot", rx(lathe([(0, -1.6), (.62, -1.6), (.70, -1.45), (.70, 1.2), (0, 1.2)], 48)), br2, 40); o.location = (0, -.6, HB)
    o = obj("needle", prism([(-.22, 0), (.22, 0), (.06, -8.2), (-.06, -8.2)][::-1], -.05, .05, "nd", .02), blk); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (0, -1.75, HB)
    arc = [(3.0 * math.sin(a), -8.9 + 1.2 - 1.2 * math.cos(a * .9)) for a in np.linspace(-.62, .62, 24)]; o = obj("dial", rx(prism([(x, z + .75) for x, z in arc] + [(x, z - .75) for x, z in arc[::-1]], -.08, .08, "dial", .03)), ivory, 40); o.location = (0, -1.45, HB)
    for i in range(-3, 4): q = obj("tick", box(.07 if i else .13, .03, .55 if i % 2 == 0 else .34), blk); q.location = (i * .50, -1.57, HB - 8.92 + .035 * i * i)
    lk = tube([(.22 * math.cos(a), 0, .36 * math.sin(a) + .0) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)], .062, "link", True, 4, br); mesh = D.meshes.new_from_object(lk.evaluated_get(bpy.context.evaluated_depsgraph_get())); mesh.materials.clear(); mesh.materials.append(br); D.objects.remove(lk); mesh.polygons.foreach_set("use_smooth", np.ones(len(mesh.polygons), "?"))
    for k, sg in enumerate((-1, 1)):
        X = sg * AR; hk = tube(spline([(X, -1., HB - .1), (X + .5, -1., HB - .75), (X + .1, -1., HB - 1.35), (X - .35, -1., HB - 1.0)], 10), .10, "hook", m=br, res=5); A = Vector((X, -1., HB - 1.5))
        o = obj("ring", lathe([(.38, -.08), (.55, -.08), (.55, .08), (.38, .08)], 40), br, 40); o.rotation_euler = (math.pi / 2, 0, 0); o.location = A - Vector((0, 0, .25)); A = A - Vector((0, 0, .7)); R = 7.6
        pan = obj("pan", lathe([(0, 0), (4.6, .0), (6.6, .35), (R - .1, 1.25), (R + .12, 1.32), (R + .15, 1.48), (R - .12, 1.5), (6.5, .62), (4.6, .22), (0, .22)], 160), br, 60); pan.location = (X, -1., PZ)
        for a in (math.pi / 2, math.pi * 7 / 6 - .28, math.pi * 11 / 6 + .28):
            E_ = Vector((X + (R - .05) * math.cos(a), -1. + (R - .05) * math.sin(a), PZ + 1.45)); d = E_ - A; n_ = int(d.length / .60); q = d.to_track_quat("Z", "Y")
            for i in range(n_): o = link(D.objects.new("lk", mesh)); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = q @ Quaternion((0, 0, 1), math.pi / 2 * (i % 2)); o.location = A + d * ((i + .5) / n_)
        # the shoe box
        m = mat(f"box{k}", "#f6f1e8" if k == 0 else "#9e1b32", .62, 0, Specular_IOR_Level=.35); lb = mat(f"lab{k}", (1, 1, 1), .6); n, l, b = nodes(lb); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = image(os.path.join(OUT, f"box{k}.png"), False); t.extension = "EXTEND"; l.new(uv.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs["Base Color"])
        bw, bd, bh = 11., 7., 6.4; G = link(D.objects.new("b", None)); G.location = (X, -1.2, PZ + .62); G.rotation_euler = (0, 0, (-.10, .07)[k]); o = obj("body", prism(rrect(bw, bd, .10, 4), 0, bh, "body", .05, 2), m, 40); o.parent = G; o = obj("lid", prism(rrect(bw + .26, bd + .26, .12, 4), bh - 1.0, bh + .14, "lid", .05, 2), m, 40); o.parent = G
        me = grid(2, 2, "lab"); o = obj("lab", me, lb); y = -bd / 2 - .055; setv(me, np.array([(-bw / 2 + .3, y, .95), (bw / 2 - .3, y, .95), (-bw / 2 + .3, y, bh - 1.12 + .0), (bw / 2 - .3, y, bh - 1.12)])); o.parent = G
    f = obj("floor", box(400, 400, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = -.95; f.is_shadow_catcher = True
    area((-40, -46, 60), (0, 0, 18), 30, 34000, (1, .97, .93)); area((46, -30, 34), (0, 0, 18), 34, 13000, (.94, .96, 1)); L = area((0, -70, 14), (0, 0, 14), 36, 9000, (1, .98, .96)); L.data.use_shadow = False; S["cam"] = Cam(28)
def frame(t): S["cam"].at((-9, -96, 37), (0, 0, 20.9), 32.5, focus=(0, -4, 14), fstop=3.)
