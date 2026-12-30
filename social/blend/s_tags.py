"""Still: four shop tags for one dress, hung lower the cheaper they are. Tag pictures come from posts/tag.html. Unit: centimetres, z towards the camera."""
from kit import *
import numpy as np
DUR = 1; SPP = 110; SIZE = (1080, 1350); S = {}; W, H = 5.2, 8.6
def card():
    c = .55; P = [(-W / 2, -H / 2 + .12), (-W / 2 + .12, -H / 2), (W / 2 - .12, -H / 2), (W / 2, -H / 2 + .12), (W / 2, H / 2 - 1.15), (W / 2 - 1.15, H / 2), (-W / 2 + 1.15, H / 2), (-W / 2, H / 2 - 1.15)]; return prism(P, -.04, .04, "card", .012, 2)
def cord(P, r, m, twist=5.2):
    """two-ply string along a path"""
    P = np.array(spline(P, 60)); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u = np.cross(d, (0, 0, 1.)); u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-9; v = np.cross(d, u)
    for k in (0, math.pi): a = L * twist + k; tube((P + r * .56 * (u * np.cos(a)[:, None] + v * np.sin(a)[:, None])).tolist(), r * .62, "ply", m=m, res=5)
def scene():
    world("studio", .62, rot=1.6, tint=(1., .98, .97)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    brass = mat("brass", (.92, .70, .38), .22, 1.); st = mat("string", "#efe6d6", .9, 0, Sheen_Weight=.5)
    #          x,    y (centre), z,   turn, tilt
    S["c"] = [(-7.55, 6.3, .6, .30, .035), (-2.55, 3.5, 2.2, -.20, -.045), (2.6, 2.5, .9, .18, .03), (7.35, -.9, 3.6, -.24, -.035)]
    for i, (x, y, z, ry, rz) in enumerate(S["c"]):
        m = mat("paper" + str(i), (1, 1, 1), .72, 0, Specular_IOR_Level=.3); n, l, b = nodes(m); uv = N(n, "UVMap"); uv.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = image(os.path.join(OUT, f"tag{i}.png"), False); t.extension = "EXTEND"; l.new(uv.outputs[0], t.inputs[0]); l.new(t.outputs[0], b.inputs["Base Color"])
        c = N(n, "TexCoord"); q = N(n, "TexNoise"); q.inputs["Scale"].default_value = 34; q.inputs["Detail"].default_value = 5; l.new(c.outputs["Object"], q.inputs["Vector"]); B = N(n, "Bump"); B.inputs["Strength"].default_value = .16; B.inputs["Distance"].default_value = .02; l.new(q.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
        o = obj("tag", card(), m, 30); hole = obj("x", lathe([(0, -1), (.27, -1), (.27, 1), (0, 1)], 48)); hole.location = (0, H / 2 - .95, 0); bpy.context.view_layer.update(); mods(o, ("BOOLEAN", {"object": hole, "operation": "DIFFERENCE", "solver": "EXACT"})); D.objects.remove(hole); planar_uv(o, lambda c_: (c_.x / W + .5, c_.y / H + .5))
        # a slight bend, like card that has been carried around
        me = o.data; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 1.2], cuts=10, use_grid_fill=True); bm.to_mesh(me); bm.free()
        ey = obj("eye", lathe([(.24, -.07), (.25, .05), (.30, .085), (.42, .08), (.47, .045), (.47, .0), (.27, -.07)], 64), brass, 50); M = Matrix.Translation((x, y, z)) @ Euler((0, ry, rz)).to_matrix().to_4x4(); o.matrix_world = M; ey.matrix_world = M @ Matrix.Translation((0, H / 2 - .95, 0))
        h = M @ Vector((0, H / 2 - .95, 0)); f = M.to_3x3() @ Vector((0, 0, 1)); k = h + Vector((0, 2.1, 0)); cord([h - f * .10 + Vector((0, .02, 0)), h - f * .16 + Vector((-.12, .55, 0)), k + Vector((-.05, -.4, -.05)), k], .075, st); cord([h - f * .10, h + f * .10 + Vector((0, .1, 0)), h + f * .20 + Vector((.13, .6, 0)), k + Vector((.05, -.4, .05)), k], .075, st)
        kn = obj("knot", lathe([(0, -.24), (.12, -.20), (.17, -.08), (.15, .06), (.17, .12), (.10, .22), (0, .24)], 24), st, 60); kn.rotation_euler = (-math.pi / 2, 0, 0); kn.location = k; cord([k, k + Vector((.03, 3, -.1)), k + Vector((-.04, 8, -.25)), k + Vector((0, 20, -.6))], .085, st)
    f = obj("wall", box(200, 200, .1), mat("wall", (.8, .8, .8), .9)); f.location.z = -1.4; f.is_shadow_catcher = True
    area((-22, 20, 26), (0, 0, 0), 9, 10200, (1, .97, .93)); L = area((20, 4, 22), (0, 0, 0), 16, 2600, (.93, .96, 1)); L.data.use_shadow = False; S["cam"] = Cam(20)
def frame(t): S["cam"].at((.67, -3.9, 66), (.35, .5, 0), 22.5, focus=(7.4, -2, 3.6), fstop=1.5)
