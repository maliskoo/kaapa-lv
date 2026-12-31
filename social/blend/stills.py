"""python3 blend/stills.py SCENE KEY [W H SPP]: a picture out of a film scene from its own camera place -> out/KEY-final.png; KEYS below: second, camera, target, angle, focus, fstop, hidden objects, up"""
import sys, os, importlib, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
import run_quiet
K = {
 "ink": dict(ink1=(13.5, (200, -246, 118), (200, -244.0, 0), 26, None, .3), ink2=(13.5, (196, -262, 420), (194, -232, 0), 25, None, .5), ink3=(13.5, (206, -520, 1190), (192, -343, 0), 33, None, 1.5)),
 "rain": dict(raincut=(4.55, (10.5, -27.5, 6.0), (15.6, 1.4, 1.05), 27, (12.4, .6, .8), 3.6)),
 "stripe": dict(stripecut=(8.6, (0.9, -21.5, 3.6), (0, 0, 2.55), 30, (0, -.35, 1.6), 8.)),
 "tick": dict(tickcut=(8.05, (-6., -26., 96.), (0., 11.5, 4.), 30, (0, 9., 4.), 7.)),
}
scene, key = sys.argv[1:3]; W, H, N_ = [int(x) for x in sys.argv[3:6]] or (1080, 1350, 72); M = importlib.import_module("s_" + scene); reset(W, H, N_); M.scene(); t, loc, tg, fov, fo, fs = K[scene][key]; bpy.context.scene.render.use_motion_blur = False; t0 = time.time(); bpy.context.scene.render.fps = 25
M.frame(t); S = M.S; S["cam"].at(loc, tg, fov, focus=fo or tg, fstop=fs, upv=(0, 1, 0) if scene == "ink" else None)
if key == "raincut": o, r, x, y = S["still"][0]; M.place(o, 2.45, 12.2, 3.6); [setattr(q[0], "hide_render", True) for q in S["still"] if q[1] > .9 and q[2] > 3]
if scene == "ink": [setattr(o, "hide_render", True) for o in S["head"].children]
run_quiet.go(os.path.join(OUT, key + "-final.png")); print(key, round(time.time() - t0), "s")
