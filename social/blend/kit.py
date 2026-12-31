"""kaapa film studio on Blender (pip install bpy). Path-traced light, real materials, a camera with depth of field.
Every scene file defines scene() -> build once, and frame(t) -> pose at second t. Run: python3 blend/run.py zipper still 2.0 | strip 0 1 2 | film"""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "out"); os.makedirs(OUT, exist_ok=True)
HDR = bpy.utils.resource_path("LOCAL") + "/datafiles/studiolights/world/"
D = bpy.data
def cl(x, a=0., b=1.): return min(b, max(a, x))
def seg(t, a, b): return cl((t - a) / (b - a))
def lerp(a, b, x): return a + (b - a) * x
def io(x): return x * x * x * (x * (6 * x - 15) + 10)            # smooth start and stop
def out(x): return 1 - (1 - x) ** 3
def keys(t, *ks):                                                 # keys(t,(0,v0),(1,v1),...) smooth between points; numbers or tuples
    if t <= ks[0][0]: return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t <= b:
            q = io((t - a) / (b - a)); return tuple(lerp(x, y, q) for x, y in zip(va, vb)) if isinstance(va, (tuple, list)) else lerp(va, vb, q)
    return ks[-1][1]
def noise1(t, s=0.): return sum(math.sin(t * f + s * k) / f ** .6 for f, k in ((1.1, 3.1), (2.3, 1.7), (3.7, 5.3), (6.1, 2.2))) * .35

def reset(w=1080, h=1920, samples=48, look="AgX - Medium High Contrast", exposure=0.):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    bpy.ops.preferences.addon_enable(module="cycles"); s.render.engine = "CYCLES"; c = s.cycles
    c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.max_bounces = 8; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 8; c.transparent_max_bounces = 8; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6; c.blur_glossy = .5
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.use_persistent_data = False; r.film_transparent = False; r.image_settings.file_format = "PNG"; r.threads_mode = "AUTO"
    s.view_settings.view_transform = "AgX"; s.view_settings.look = look; s.view_settings.exposure = exposure
    s.world = D.worlds.new("w"); return s
def world(exr="studio", strength=1., rot=0., tint=(1, 1, 1), bg=None):
    w = bpy.context.scene.world; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; n.clear()
    o = n.new("ShaderNodeOutputWorld"); b = n.new("ShaderNodeBackground"); e = n.new("ShaderNodeTexEnvironment"); m = n.new("ShaderNodeMapping"); c = n.new("ShaderNodeTexCoord"); mx = n.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1
    e.image = D.images.load(HDR + exr + ".exr", check_existing=True); m.inputs["Rotation"].default_value[2] = rot; b.inputs[1].default_value = strength
    l.new(c.outputs["Generated"], m.inputs[0]); l.new(m.outputs[0], e.inputs[0]); l.new(e.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*tint, 1); l.new(mx.outputs[2], b.inputs[0])
    if bg is None: l.new(b.outputs[0], o.inputs[0])
    else:                                                         # plain colour behind the scene, HDR only lights it
        b2 = n.new("ShaderNodeBackground"); b2.inputs[0].default_value = (*bg, 1); p = n.new("ShaderNodeLightPath"); x = n.new("ShaderNodeMixShader"); l.new(p.outputs["Is Camera Ray"], x.inputs[0]); l.new(b.outputs[0], x.inputs[1]); l.new(b2.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0])
def link(o): bpy.context.scene.collection.objects.link(o); return o
def area(loc, target=(0, 0, 0), size=2., power=100., color=(1, 1, 1), size_y=None, spread=math.pi):
    L = D.lights.new("a", "AREA"); L.energy = power; L.color = color; L.size = size; L.spread = spread
    if size_y: L.shape = "RECTANGLE"; L.size_y = size_y
    o = link(D.objects.new("a", L)); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
class Cam:
    def __init__(s, fov=35):
        s.c = D.cameras.new("c"); s.o = link(D.objects.new("c", s.c)); bpy.context.scene.camera = s.o; s.c.clip_start = .01; s.c.clip_end = 5000; s.c.sensor_fit = "VERTICAL"; s.c.angle = math.radians(fov)
    def at(s, loc, target, fov=None, focus=None, fstop=None, roll=0., up="Y", upv=None):
        s.o.location = loc; q = (Vector(target) - Vector(loc)).to_track_quat("-Z", up); s.o.rotation_mode = "QUATERNION"; s.o.rotation_quaternion = q @ Quaternion((0, 0, 1), roll)
        if upv is not None:                                       # looking along z: say which way is up
            f = (Vector(target) - Vector(loc)).normalized(); r = f.cross(Vector(upv)).normalized(); s.o.rotation_quaternion = Matrix((r, r.cross(f), -f)).transposed().to_quaternion() @ Quaternion((0, 0, 1), roll)
        if fov: s.c.angle = math.radians(fov)
        s.c.dof.use_dof = fstop is not None
        if fstop is not None: s.c.dof.aperture_fstop = fstop; s.c.dof.aperture_blades = 0; s.c.dof.focus_distance = (Vector(focus if focus is not None else target) - Vector(loc)).length
def hexc(h): h = h.lstrip("#"); f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4; return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
def mat(name, color=(.8, .8, .8), rough=.5, metal=0., **k):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*(hexc(color) if isinstance(color, str) else color), 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    for a, v in k.items():
        i = b.inputs[a.replace("_", " ")]; i.default_value = (*v, 1) if isinstance(v, tuple) and len(v) == 3 and i.type == "RGBA" else v
    return m
def nodes(m): return m.node_tree.nodes, m.node_tree.links, m.node_tree.nodes["Principled BSDF"]
def N(n, kind, **k):
    x = n.new("ShaderNode" + kind)
    for a, v in k.items():
        if hasattr(x, a): setattr(x, a, v)
    return x
def grime(m, scale=8., amount=.12, bump=.0, coord="Object", rough=(None, None)):
    """breaks up perfect surfaces: roughness and a trace of bump follow a fine noise"""
    n, l, b = nodes(m); c = N(n, "TexCoord"); a = N(n, "TexNoise"); a.inputs["Scale"].default_value = scale; a.inputs["Detail"].default_value = 8; a.inputs["Roughness"].default_value = .62; l.new(c.outputs[coord], a.inputs["Vector"])
    r = b.inputs["Roughness"].default_value; mr = N(n, "MapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = max(.02, r - amount) if rough[0] is None else rough[0]; mr.inputs[4].default_value = r + amount if rough[1] is None else rough[1]; l.new(a.outputs[0], mr.inputs[0]); l.new(mr.outputs[0], b.inputs["Roughness"])
    if bump: B = N(n, "Bump"); B.inputs["Strength"].default_value = bump; B.inputs["Distance"].default_value = .02; l.new(a.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    return m
def obj(name, mesh, m=None, smooth=None, parent=None):
    o = link(D.objects.new(name, mesh))
    if m: (mesh.materials.append(m) if not mesh.materials else None)
    if smooth is not None: shade(o, smooth)
    if parent: o.parent = parent
    return o
def shade(o, angle=35):
    for p in o.data.polygons: p.use_smooth = True
    if angle < 180:
        bpy.context.view_layer.objects.active = o; o.select_set(True)
        try: bpy.ops.object.shade_auto_smooth(angle=math.radians(angle))
        except Exception: pass
        o.select_set(False)
    return o
def bm_mesh(name, fn):
    b = bmesh.new(); fn(b); me = D.meshes.new(name); b.to_mesh(me); b.free(); return me
def prism(pts, z0, z1, name="prism", bevel=0., segs=3):
    """flat outline [(x,y)..] pulled from z0 to z1, soft edges"""
    def f(b):
        vs = [b.verts.new((x, y, z0)) for x, y in pts]; fc = b.faces.new(vs); r = bmesh.ops.extrude_face_region(b, geom=[fc]); b.faces.new([v for v in vs]) if not [f for f in b.faces if set(f.verts) == set(vs)] else None; up = [v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)]; bmesh.ops.translate(b, verts=up, vec=(0, 0, z1 - z0)); bmesh.ops.recalc_face_normals(b, faces=b.faces)
        if bevel:
            es = [e for e in b.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .6]; bmesh.ops.bevel(b, geom=es, offset=bevel, segments=segs, profile=.5, affect="EDGES", clamp_overlap=True)
    return bm_mesh(name, f)
def box(sx, sy, sz, bevel=0., segs=3, name="box"): return prism([(-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2)], -sz / 2, sz / 2, name, bevel, segs)
def rrect(w, h, r, n=10):
    p = []
    for cx, cy, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        p += [(cx + r * math.cos(math.radians(a + 90 * i / n)), cy + r * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return p
def lathe(prof, n=96, name="lathe"):
    """[(r,z)..] turned round z"""
    def f(b):
        rows = [[b.verts.new((r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z)) for i in range(n)] if r > 1e-6 else [b.verts.new((0, 0, z))] for r, z in prof]
        for A, B in zip(rows, rows[1:]):
            for i in range(n):
                j = (i + 1) % n; q = [A[i % len(A)], A[j % len(A)], B[j % len(B)], B[i % len(B)]]; q = list(dict.fromkeys(q))
                if len(q) > 2: b.faces.new(q)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
    return bm_mesh(name, f)
def mods(o, *ms):
    """apply modifiers: ("BOOLEAN",{"object":x,"operation":"DIFFERENCE"}), ("REMESH",{...}) ..."""
    for k, a in ms:
        m = o.modifiers.new(k, k)
        for n_, v in a.items(): setattr(m, n_, v)
    dg = bpy.context.evaluated_depsgraph_get(); me = D.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o
def tube(pts, r, name="tube", cyclic=False, res=8, m=None, taper=None):
    c = D.curves.new(name, "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = res; c.use_fill_caps = True; s = c.splines.new("POLY"); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts): s.points[i].co = (*p, 1); s.points[i].radius = 1 if taper is None else taper[i]
    s.use_cyclic_u = cyclic; s.use_smooth = True; o = link(D.objects.new(name, c))
    if m: c.materials.append(m)
    return o
def spline(P, n=14):
    """smooth curve through the points (Catmull-Rom)"""
    P = [Vector(p) for p in P]; Q = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; r = []
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]): r += [tuple(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for t in (i / n for i in range(n))]
    return r + [tuple(P[-1])]
def grid(nx, ny, name="grid"):
    """nx * ny vertices, uv 0..1; positions are set with setv()"""
    me = D.meshes.new(name); f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]; me.from_pydata([(0, 0, 0)] * (nx * ny), [], f); uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        p.use_smooth = True
        for li in p.loop_indices: v = me.loops[li].vertex_index; uv.data[li].uv = ((v % nx) / (nx - 1), (v // nx) / (ny - 1))
    return me
def setv(me, co): me.vertices.foreach_set("co", co.astype("f4").ravel()); me.update()
def image(path, noncolor=True):
    im = D.images.load(path if os.path.isabs(path) else os.path.join(HERE, path), check_existing=True)
    if noncolor: im.colorspace_settings.name = "Non-Color"
    return im
def engrave(m, img="logo.png", depth=.6, dist=.05, dark=.45, uv="UVMap", color=None):
    """presses a picture (white = pressed in) into a material that has uv 0..1 over the picture's box"""
    n, l, b = nodes(m); u = N(n, "UVMap"); u.uv_map = uv; t = N(n, "TexImage"); t.image = image(img); t.extension = "CLIP"; t.interpolation = "Cubic"; l.new(u.outputs[0], t.inputs[0])
    B = N(n, "Bump"); B.invert = True; B.inputs["Strength"].default_value = depth; B.inputs["Distance"].default_value = dist; l.new(t.outputs[0], B.inputs["Height"])
    if b.inputs["Normal"].is_linked: l.new(b.inputs["Normal"].links[0].from_socket, B.inputs["Normal"])
    l.new(B.outputs[0], b.inputs["Normal"]); mx = N(n, "Mix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = b.inputs["Base Color"].default_value; c = b.inputs["Base Color"].default_value; mx.inputs[7].default_value = (*(color or tuple(v * dark for v in c[:3])), 1); l.new(t.outputs[0], mx.inputs[0])
    if b.inputs["Base Color"].is_linked: l.new(b.inputs["Base Color"].links[0].from_socket, mx.inputs[6])
    l.new(mx.outputs[2], b.inputs["Base Color"]); return m
def planar_uv(o, fn, name="UVMap"):
    me = o.data; uv = me.uv_layers.get(name) or me.uv_layers.new(name=name)
    for lo in me.loops: uv.data[lo.index].uv = fn(me.vertices[lo.vertex_index].co)
    return o
def render(path, w=None): bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
_F = {}
def text(s, size=1., font="LiberationSansNarrow-Bold.ttf", depth=.05, bevel=.012, track=1., name="text", align="CENTER", res=5):
    """letters as a solid, lying in x-y, centred on the cap height; size = cap height"""
    p = os.path.join(HERE, "..", "fonts", font); f = _F.get(p)
    try: f and f.name
    except ReferenceError: f = None
    if f is None: f = _F[p] = D.fonts.load(p)
    c = D.curves.new(name, "FONT"); c.body = s; c.font = f; c.size = size / .70; c.align_x = align; c.space_character = track; c.resolution_u = res; c.extrude = depth / 2; c.bevel_depth = bevel; c.bevel_resolution = 2; c.offset = -bevel; o = link(D.objects.new(name, c)); bpy.context.view_layer.update()
    me = D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); D.objects.remove(o); me.transform(Matrix.Translation((0, -size / 2, depth / 2))); return me
def warp(me, fn):
    """moves every vertex: fn(array n x 3) -> array n x 3"""
    import numpy as np
    co = np.empty(len(me.vertices) * 3, "f4"); me.vertices.foreach_get("co", co); me.vertices.foreach_set("co", np.asarray(fn(co.reshape(-1, 3).astype("f8")), "f4").ravel()); me.update(); return me
def where(pts):
    """picture coordinates 0..1 (from the top left) of points in the scene, for thin callout lines"""
    from bpy_extras.object_utils import world_to_camera_view as w
    s = bpy.context.scene; bpy.context.view_layer.update(); return [(round(q.x, 4), round(1 - q.y, 4)) for q in (w(s, s.camera, Vector(p)) for p in pts)]
def fast(V, F, name="big", m=None, smooth=True):
    """big quad meshes from numpy arrays without Python lists"""
    import numpy as np
    me = D.meshes.new(name); V = np.asarray(V, "f4").reshape(-1, 3); F = np.asarray(F, "i4").reshape(-1, 4); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, "i4")); me.polygons.foreach_set("loop_total", np.full(len(F), 4, "i4")); me.polygons.foreach_set("use_smooth", np.full(len(F), smooth)); me.update(calc_edges=True); return obj(name, me, m)
def lattice(nu, nv, wrap=True):
    """quads of a nu * nv grid (v closed around a tube when wrap)"""
    import numpy as np
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv if wrap else nv - 1), indexing="ij"); k = (j + 1) % nv; return np.stack([i * nv + j, (i + 1) * nv + j, (i + 1) * nv + k, i * nv + k], -1).reshape(-1, 4)
def decal(name, fn, color, rough=.35, metal=0., nu=120, nv=30, parent=None, emit=0., img="logo.png", bump=0.):
    """the kaapa logo (1922 x 488, white on black) as a thin print on any surface: fn(u, v) -> point, u along the word, v upwards; both numpy grids 0..1"""
    import numpy as np
    U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); me = grid(nu, nv, name); setv(me, np.stack(np.broadcast_arrays(*fn(U, V)), -1).reshape(-1, 3)); m = mat(name, color, rough, metal, Coat_Weight=.2 if not metal else 0.); n, l, b = nodes(m); o = [x for x in n if x.type == "OUTPUT_MATERIAL"][0]; uv = N(n, "UVMap"); uv.uv_map = "UVMap"; t = N(n, "TexImage"); t.image = image(img); t.extension = "CLIP"; t.interpolation = "Cubic"; l.new(uv.outputs[0], t.inputs[0]); tr = N(n, "BsdfTransparent"); x = N(n, "MixShader"); l.new(t.outputs[0], x.inputs[0]); l.new(tr.outputs[0], x.inputs[1]); l.new(b.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0])
    if emit: b.inputs["Emission Color"].default_value = b.inputs["Base Color"].default_value; b.inputs["Emission Strength"].default_value = emit
    if bump: B = N(n, "Bump"); B.inputs["Strength"].default_value = bump; B.inputs["Distance"].default_value = .1; l.new(t.outputs[0], B.inputs["Height"]); l.new(B.outputs[0], b.inputs["Normal"])
    q = obj(name, me, m, None, parent); q.visible_shadow = False; return q
class Steam:
    """soft sheets of vapour that face the camera; put() lays them out for this moment"""
    def __init__(s, ns, rng, color=(1., .98, .96), power=1.08, zoom=.36, soft=(.36, .68), name="steam"):
        import numpy as np
        s.n = ns; m = mat(name); n, l, b = nodes(m); o = [x for x in n if x.type == "OUTPUT_MATERIAL"][0]; uv = N(n, "UVMap"); sub = N(n, "VectorMath"); sub.operation = "SUBTRACT"; sub.inputs[1].default_value = (.5, .5, 0); l.new(uv.outputs[0], sub.inputs[0]); ln = N(n, "VectorMath"); ln.operation = "LENGTH"; l.new(sub.outputs[0], ln.inputs[0]); mr = N(n, "MapRange"); mr.interpolation_type = "SMOOTHERSTEP"; mr.inputs[1].default_value = .5; mr.inputs[2].default_value = .04; l.new(ln.outputs["Value"], mr.inputs[0]); at = N(n, "Attribute"); at.attribute_name = "seed"; no = N(n, "TexImage"); no.image = image("../data/steam.png"); sc = N(n, "VectorMath"); sc.operation = "SCALE"; sc.inputs["Scale"].default_value = zoom; add = N(n, "VectorMath"); add.operation = "ADD"; l.new(uv.outputs[0], add.inputs[0]); l.new(at.outputs["Vector"], add.inputs[1]); l.new(add.outputs[0], sc.inputs[0]); l.new(sc.outputs[0], no.inputs["Vector"]); m2 = N(n, "MapRange"); m2.inputs[1].default_value, m2.inputs[2].default_value = soft; l.new(no.outputs[0], m2.inputs[0]); a2 = N(n, "Attribute"); a2.attribute_name = "alpha"
        def mul(a, b): q = N(n, "Math"); q.operation = "MULTIPLY"; l.new(a, q.inputs[0]); l.new(b, q.inputs[1]); return q.outputs[0]
        al = mul(mul(mr.outputs[0], m2.outputs[0]), a2.outputs["Fac"]); em = N(n, "Emission"); em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = power; tr = N(n, "BsdfTransparent"); x = N(n, "MixShader"); l.new(al, x.inputs[0]); l.new(tr.outputs[0], x.inputs[1]); l.new(em.outputs[0], x.inputs[2]); l.new(x.outputs[0], o.inputs[0]); c = bpy.context.scene.cycles; c.transparent_max_bounces = max(c.transparent_max_bounces, 40)
        o = s.o = fast(np.random.rand(ns * 4, 3), np.arange(ns * 4).reshape(ns, 4), name, m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; u = o.data.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", np.tile(np.array([0, 0, 1, 0, 1, 1, 0, 1], "f4"), ns)); o.data.attributes.new("alpha", "FLOAT", "POINT"); q = o.data.attributes.new("seed", "FLOAT_VECTOR", "POINT"); q.data.foreach_set("vector", np.repeat(rng.uniform(0, 50, (ns, 3)), 4, 0).astype("f4").ravel()); s.rot = rng.uniform(0, 6.28, ns); s.ph = rng.random(ns); s.s = rng.uniform(.7, 1.3, ns); s.r = rng.normal(0, 1, (ns, 3)); s.u = rng.random((ns, 3))
    def put(s, P, size, alpha, turn, cam):
        """P (n, 3) middles, size and alpha per sheet; cam = the Blender camera object"""
        import numpy as np
        bpy.context.view_layer.update(); R = np.array(cam.matrix_world.to_3x3()); r, up = R[:, 0], R[:, 1]; ca, sa = np.cos(s.rot + turn), np.sin(s.rot + turn); sz = np.where(alpha < .004, 1e-4, size); V = np.stack([P + (sz * (a * ca - b * sa))[:, None] * r + (sz * (a * sa + b * ca))[:, None] * up for a, b in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))], 1); setv(s.o.data, V.reshape(-1, 3)); s.o.data.attributes["alpha"].data.foreach_set("value", np.repeat(alpha, 4).astype("f4")); s.o.data.update()
