"""What the coin does in a shopping trolley lock: it spreads two arms, their hooks let the key go; the key comes back and pushes the coin out. Unit: millimetres. x: the coin comes in from the right, the key from the left; z up."""
from kit import *
import numpy as np
from s_usbc import clear
DUR = 13.2; SPP = 34; S = {}; RC = 11.6; PV = (30., 19.); BG = "#8ea2ff"; XIN = -2.; XOUT = 58.
clip = lambda x, a=0., b=1.: min(b, max(a, x))
# inner edge of the upper arm at rest: (x, y)
EDGE = np.array([(29, 15.2), (22, 12.6), (15.5, 7.9), (12.5, 7.4), (9.5, 7.9), (6, 8.8), (-8, 8.8), (-11, 7.8), (-13.6, 7.0), (-14.2, 3.4), (-20.4, 3.4), (-21.6, 5.0), (-23, 7.2)])
_x = np.linspace(-22.9, 28.9, 420); _y = np.interp(-_x, -EDGE[:, 0], EDGE[:, 1])
KEY = np.array([(0, 1.6), (3.2, 5.9), (6.4, 6.), (6.6, 3.2), (13.2, 3.2), (13.4, 6.), (30, 6.)])      # half width of the key, measured from its tip
def spread(xc, xt):
    """angle of the arms that the coin at xc and the key with its tip at xt ask for"""
    d = RC ** 2 - (_x - xc) ** 2; need = np.where(d > 0, (np.sqrt(np.maximum(d, 0)) - _y) / (PV[0] - _x), 0); s = xt - _x; k = np.where((s >= 0) & (s <= 30), np.interp(s, KEY[:, 0], KEY[:, 1]), -9); n2 = np.where(s >= 0, (k - _y) / (PV[0] - _x), 0); return max(0., float(need.max()), float(n2.max()))
TIP0 = -7.4                                  # where the key's tip sits when it is locked in
def state(t):
    xc = keys(t, (.45, XOUT), (1.7, 31.), (2.3, 29.), (4.7, XIN), (8.9, XIN)); xt = TIP0; tongue = xc - 24.5      # end of the tray's tongue
    if t < 4.62: xt = min(TIP0, tongue)
    elif t < 8.6: xt = keys(t, (4.62, -26.4), (4.95, -47.), (5.4, -50.), (6.3, -118.), (7.0, -118.), (8.6, -42.))
    else: xt = keys(t, (8.6, -42.), (9.25, -26.5), (10.7, TIP0), (13.2, TIP0))
    if t >= 8.6:
        xc = max(XIN, xt + 24.5) if t < 10.7 else keys(t, (10.7, TIP0 + 24.5), (11.0, 24.), (11.75, XOUT))
        if t < 10.7: xc = max(XIN, xt + 24.5)
    return xc, xt
def rx(me, a=math.pi / 2): me.transform(Matrix.Rotation(a, 4, "X")); return me
def diff(o, xs):
    bpy.context.view_layer.update(); mods(o, *[("BOOLEAN", {"object": x, "operation": "DIFFERENCE", "solver": "EXACT"}) for x in xs]); [D.objects.remove(x) for x in xs]; return o
def scene():
    sc = bpy.context.scene; sc.cycles.transparent_max_bounces = 20; vs = sc.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"; world("studio", .5, rot=2.2, tint=(1., .99, .97), bg=hexc(BG))
    red = mat("shell", "#e63b2e", .38, 0, Coat_Weight=.3, Coat_Roughness=.15); S["k"] = clear(red, 1.3, (1., .95, .94)); steel = mat("steel", (.64, .67, .72), .24, .75); arm = mat("arm", (.66, .69, .75), .26, .72); tray = mat("tray", "#22252d", .45); keym = mat("key", "#ffc92e", .40, 0, Coat_Weight=.2); gold = mat("gold", (.98, .72, .30), .24, .75); silver = mat("silver", (.84, .85, .87), .24, .75); grip = mat("grip", "#1d2026", .55); pin = mat("pin", (.62, .64, .68), .3, .7); plate = mat("plate", "#3a4fc4", .5); chain = mat("chain", (.74, .76, .80), .26, .75)
    # housing: tub and lid, slot on the right, key hole on the left
    h = obj("shell", prism(rrect(100, 62, 11, 14), 0, 25, "shell", 2.4, 5), red, 40); inn = obj("x", prism(rrect(93, 55, 8, 12), 3.2, 21.8, "x", 0)); s1 = obj("x", prism(rrect(60, 34, 1.2, 6), 9.0, 16.6, "x", 0)); s1.location.x = 60; s2 = obj("x", prism(rrect(40, 14.2, 1.5, 6), 8.8, 15.6, "x", 0)); s2.location.x = -58; diff(h, [inn, s1, s2]); h.data.materials.clear(); h.data.materials.append(red); shade(h, 40); S["shell"] = h
    b_ = obj("bed", prism(rrect(92.6, 54.6, 7.8, 12), 3.2, 4.6, "bed", .2), plate, 40)
    # tray with the coin, and the tongue that pushes the key out
    T = S["tray"] = link(D.objects.new("T", None)); t = obj("tray", prism(rrect(33, 31, 3.5, 10), 9.6, 13.0, "tray", .35, 3), tray, 40); hole = obj("x", lathe([(0, 10.9), (RC + .35, 10.9), (RC + .35, 20), (0, 20)], 96)); diff(t, [hole]); shade(t, 40); t.parent = T; g = obj("lip", prism(rrect(6, 33, 2.6, 10), 7.6, 17.8, "lip", 1.0, 4), keym, 40); g.location.x = 18.5; g.parent = T; tg = obj("tongue", prism(rrect(12, 7.2, 1.2, 6), 9.7, 12.7, "tongue", .3, 2), tray, 40); tg.location.x = -18.5; tg.parent = T
    c = obj("ring", lathe([(8.2, 11.0), (RC - .3, 11.0), (RC, 11.25), (RC, 13.05), (RC - .25, 13.3), (RC - 1.1, 13.3), (RC - 1.25, 13.1), (8.2, 13.1)], 128), gold, 40); c.parent = T; c = obj("core", lathe([(0, 11.0), (8.2, 11.0), (8.2, 13.1), (7.7, 13.12), (7.5, 13.0), (0, 13.0)], 96), silver, 40); c.parent = T; n1 = obj("one", text("1", 8.6, "kaapa-pdf-display.ttf", .5, .08), mat("num", "#5b626e", .35, .5)); n1.location.z = 12.95; n1.parent = T; n1.location.x = -.2; n1.rotation_euler = (0, 0, math.radians(90 - 14))
    for i in range(24): a = i / 24 * 2 * math.pi; q = obj("dot", lathe([(0, .16), (.22, .10), (.3, 0), (0, 0)], 12), gold, 60); q.location = (9.35 * math.cos(a), 9.35 * math.sin(a), 13.08); q.parent = T
    # the two arms
    outer = [(-23, 11.4), (-19, 13.4), (-10, 14.6), (4, 14.8), (16, 17.4), (25, 22.6)] + [(PV[0] + 4.6 * math.cos(a), PV[1] + 4.6 * math.sin(a)) for a in np.linspace(math.radians(125), math.radians(-70), 14)]; poly = [tuple(p) for p in EDGE[::-1]] + outer[::-1]; S["arm"] = []
    for sg in (1, -1):
        me = prism([(x - PV[0], (y - PV[1]) * sg) for x, y in (poly if sg < 0 else poly[::-1])], 8.6, 14.6, "arm", .5, 3); o = obj("arm", me, arm, 35); hl = obj("x", lathe([(0, 0), (2.0, 0), (2.0, 30), (0, 30)], 32)); diff(o, [hl]); shade(o, 35); o.location = (PV[0], PV[1] * sg, 0); S["arm"].append((o, sg)); p = obj("pin", lathe([(0, 4), (1.9, 4), (1.9, 16.2), (3.1, 16.2), (3.2, 16.8), (2.6, 17.4), (0, 17.6)], 40), pin, 40); p.location = (PV[0], PV[1] * sg, 0)
    S["spr"] = []
    for sg in (1, -1): cv = D.curves.new("sp", "CURVE"); cv.dimensions = "3D"; cv.bevel_depth = .42; cv.bevel_resolution = 5; sp = cv.splines.new("POLY"); sp.points.add(260); sp.use_smooth = True; o = link(D.objects.new("sp", cv)); cv.materials.append(steel); S["spr"].append((o, sg))
    for sg in (1, -1): o = obj("seat", box(7, 1.6, 8.6), plate); o.location = (-2, sg * 26.6, 11.6)
    # key with its ring, chain, handles of both trolleys
    K = S["key"] = link(D.objects.new("K", None)); P = [(-x, y) for x, y in KEY] ; kp = prism([p for p in P] + [(x, -y) for x, y in P[::-1]], 9.6, 14.8, "key", .45, 3); o = obj("key", kp, keym, 35); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.parent = K; o = obj("khead", prism(rrect(24, 27, 8, 14), 6.2, 18.2, "kh", 2.2, 5), keym, 40); hl = obj("x", prism(rrect(5, 11, 2.4, 10), 0, 30, "x", 0)); hl.location.x = -6.5; diff(o, [hl]); shade(o, 40); o.location.x = -41; o.parent = K
    lk = tube([(4.6 * math.cos(a) * (1.25 if abs(math.cos(a)) > .5 else 1.12), 3.1 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)], 1.05, "lk", True, 6, chain); me = D.meshes.new_from_object(lk.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.materials.clear(); me.materials.append(chain); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), "?")); D.objects.remove(lk); S["lk"] = []
    for i in range(34): o = link(D.objects.new("lk", me)); o.rotation_mode = "QUATERNION"; S["lk"].append(o)
    for x, m in ((8, grip), (-205, grip)): o = obj("bar", rx(lathe([(0, -330), (13, -330), (13, 330), (0, 330)], 64)), m, 40); o.location = (x, 0, -13.5)
    for x in (8, -205):
        for y in (-52, 52): o = obj("cuff", rx(lathe([(13.2, -9), (15.5, -9), (16, -8), (16, 8), (15.5, 9), (13.2, 9)], 64)), red if False else keym, 40); o.location = (x, y, -13.5)
    f = S["floor"] = obj("floor", box(3000, 3000, 2), mat("floor", BG, .8)); f.location.z = -120
    S["L"] = [area((-130, -190, 250), (0, 0, 8), 150, 8.6e5, (1, .97, .93)), area((210, -60, 160), (0, 0, 8), 160, 2.9e5, (.95, .97, 1)), area((20, 230, 170), (0, 0, 8), 140, 3.2e5, (1, 1, 1))]; S["cam"] = Cam(30)
def frame(t):
    xc, xt = state(t); S["tray"].location.x = xc; S["key"].location.x = xt; an = spread(xc, xt)
    for o, sg in S["arm"]: o.rotation_euler = (0, 0, -an * sg)
    q = np.linspace(0, 1, 261); w = np.interp(q, [0, .12, .88, 1], [0, .04, .96, 1]); a = q * 6.5 * 2 * np.pi
    for o, sg in S["spr"]:
        y0 = 14.7 + an * 32; y1 = 25.8; co = np.ones((261, 4), "f4"); co[:, 0] = -2 + 2.9 * np.cos(a); co[:, 2] = 11.6 + 2.9 * np.sin(a); co[:, 1] = sg * (y0 + .4 + (y1 - y0 - .8) * w); o.data.splines[0].points.foreach_set("co", co.ravel()); o.data.update_tag()
    # chain hangs between the key and the other trolley
    A = np.array([xt - 50.5, 0, 12.]); B = np.array([-196. + min(0, xt + 50) * .55, -16, -6.]); n = len(S["lk"]); pit = 8.4; L = n * pit; d = np.linalg.norm(B - A); sag = math.sqrt(max(0, (L ** 2 - d ** 2)) * 3 / 16) * .86; u = np.linspace(0, 1, 200); C = A[None] * (1 - u)[:, None] + B[None] * u[:, None]; C[:, 2] -= 4 * sag * u * (1 - u); C[:, 1] -= .35 * sag * np.sin(u * np.pi); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); at = lambda v: np.array([np.interp(v, s, C[:, i]) for i in range(3)]); st = s[-1] / n
    for i, o in enumerate(S["lk"]): p, r = at((i + .5) * st), at(min(s[-1], (i + .5) * st + 1.)) - at(max(0, (i + .5) * st - 1.)); o.location = p; o.rotation_quaternion = Vector(r).to_track_quat("X", "Z") @ Quaternion((1, 0, 0), math.pi / 2 * (i % 2) + .4)
    k = io(seg(t, 1.5, 2.4)) * (1 - io(seg(t, 11.1, 12.0))); S["k"].default_value = k
    g = lambda *z: keys(t, *z); c = S["cam"]; p = g((0, (205., -92., 128.)), (2.3, (112., -34., 236.)), (4.7, (96., -26., 244.)), (5.7, (76., -30., 262.)), (8.8, (80., -30., 258.)), (10.6, (110., -34., 238.)), (13.2, (205., -92., 128.))); q_ = g((0, (26., 0., 6.)), (2.3, (2., 0., 8.)), (4.7, (-10., 0., 8.)), (5.7, (-34., 0., 2.)), (8.8, (-24., 0., 4.)), (10.6, (2., 0., 8.)), (13.2, (26., 0., 6.))); c.at(p, q_, g((0, 38.), (2.3, 40.), (4.7, 38.), (5.7, 46.), (8.8, 44.), (10.6, 40.), (13.2, 38.)), focus=(q_[0] + 6, q_[1], 12.), fstop=1.2, upv=(-.7, 0, .7))
