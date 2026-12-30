"""Still: the bottom of a cream jar with its three marks (open jar 12M, the e after the volume, the batch number), a second jar standing behind it. Unit: centimetres, z up."""
from kit import *
import numpy as np
DUR = 1; SPP = 110; SIZE = (1080, 1350); S = {}; R = 3.5; H = 4.1
def scene():
    world("studio", .60, rot=2.2, tint=(1., .99, .97)); sc = bpy.context.scene; sc.render.film_transparent = True; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    body = mat("body", "#fbf5f0", .16, 0, Coat_Weight=.9, Coat_Roughness=.05, Subsurface_Weight=.22, Subsurface_Scale=.5, Subsurface_Radius=(1., .8, .7)); lid = mat("lid", "#ff5f4a", .20, 0, Coat_Weight=.7, Coat_Roughness=.08, Subsurface_Weight=.12, Subsurface_Scale=.3)
    pr = body.copy(); pr.name = "print"; n, l, b = nodes(pr); u = N(n, "UVMap"); u.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = image(os.environ.get("SITE") and "/tmp/jar-site.png" or "../data/jar-marks.png"); t.extension = "CLIP"; t.interpolation = "Cubic"; l.new(u.outputs[0], t.inputs[0]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = b.inputs["Base Color"].default_value; mx.inputs[7].default_value = (*hexc("#123c3b"), 1); l.new(t.outputs[0], mx.inputs[0]); l.new(mx.outputs[2], b.inputs["Base Color"]); inv = N(n, "Math", operation="MULTIPLY"); inv.inputs[1].default_value = -.22; ad = N(n, "Math", operation="ADD"); ad.inputs[1].default_value = .22; l.new(t.outputs[0], inv.inputs[0]); l.new(inv.outputs[0], ad.inputs[0]); l.new(ad.outputs[0], b.inputs["Subsurface Weight"])
    q = lambda r, z, rr, a, b_, k=9: [(r + rr * math.cos(x), z + rr * math.sin(x)) for x in np.linspace(math.radians(a), math.radians(b_), k)]
    def jar():
        g = link(D.objects.new("jar", None))
        o = obj("body", lathe([(0, .16), (2.86, .16)] + q(2.86, .10, .06, 90, 20, 5) + [(3.0, .03)] + q(3.10, .10, .10, -120, -60, 5) + q(R - .34, .34, .34, -80, 0, 10) + [(R, 1.2), (R, 3.2)] + q(R - .28, H - .28, .28, 0, 88, 8) + [(2.9, H), (0, H)], 200), body, 40); o.parent = g
        d = obj("mark", lathe([(0, .152), (2.84, .152)], 160), pr); d.parent = g; planar_uv(d, lambda c: ((-c.x / 3.05 + 1) / 2 if 0 else (c.x / 2.62 + 1) / 2, (c.y / 2.62 + 1) / 2))
        k = 90; pts = lambda rr, z: [((rr + .035 * math.cos(k * a)) * math.cos(a), (rr + .035 * math.cos(k * a)) * math.sin(a), z) for a in np.linspace(0, 2 * math.pi, k * 8, endpoint=False)]
        def cap(bm):
            rows = [[bm.verts.new(p) for p in pts(rr, z)] for rr, z in [(3.2, H + .10), (R + .06, H + .10), (R + .10, H + .16), (R + .10, H + 1.55), (R + .02, H + 1.74), (R - .14, H + 1.86)]]; m_ = len(rows[0])
            top = [[bm.verts.new((rr * math.cos(a), rr * math.sin(a), z)) for a in np.linspace(0, 2 * math.pi, m_, endpoint=False)] for rr, z in [(R - .32, H + 1.92), (2.6, H + 1.93), (.02, H + 1.93)]]; rows += top
            for A, B in zip(rows, rows[1:]):
                for i in range(m_): bm.faces.new((A[i], A[(i + 1) % m_], B[(i + 1) % m_], B[i]))
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        c = obj("lid", bm_mesh("lid", cap), lid, 32); c.parent = g; return g
    a = jar(); a.rotation_mode = "XYZ"; a.matrix_world = Matrix.Translation((.15, -1.2, R + .10)) @ Matrix.Rotation(math.radians(-13), 4, "Z") @ Matrix.Rotation(math.radians(-90 - 0), 4, "X") @ Matrix.Rotation(math.radians(180), 4, "Z") if 0 else Matrix.Identity(4)
    # lying on its side, the bottom (its -z) towards the eye (-y): z axis of the jar goes to +y
    M = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))).to_4x4(); a.matrix_world = Matrix.Translation((-.35, -3.0, R + .10)) @ Matrix.Rotation(math.radians(16), 4, "Z") @ Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    b = jar(); b.location = (3.6, 7.4, 0); b.rotation_euler.z = 1.
    f = obj("floor", box(400, 400, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = -.05; f.is_shadow_catcher = True
    area((-17, -22, 24), (0, -1, 3), 11, 3900, (1, .97, .93)); area((17, -24, 9), (0, 0, 4), 13, 1500, (.93, .97, 1)); area((3, 22, 24), (0, 2, 3), 14, 2600, (1, .98, .95)); S["cam"] = Cam(26)
def frame(t): S["cam"].at((.9, -38, 11.5), (.55, 0, 4.7), 23.5, focus=(-.2, -3.2, 3.6), fstop=3.2)
def marks(): return where([(-.35, -3.05, 3.6), (.6, -3.05, 5.4), (-.3, -3.05, 1.9)])
