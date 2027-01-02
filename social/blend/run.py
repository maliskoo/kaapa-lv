"""python3 blend/run.py SCENE still T [W H SAMPLES]  |  strip T1 T2 ...  |  film [FPS] [from,to]"""
import sys, os, time, math, importlib, subprocess, logging
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from kit import *
name, mode, a = sys.argv[1], sys.argv[2], sys.argv[3:]; name, _, only = name.partition("@"); M = importlib.import_module("s_" + name)
if getattr(M, "TRIM", ()):                                        # pieces of the scene's own time that are left out of the film: ((from, to), ...)
    def _src(t):
        for a_, b_ in M.TRIM: t += (b_ - a_) if t >= a_ - 1e-6 else 0.
        return t
    _at = lambda t: t - sum(max(0., min(t, b_) - a_) for a_, b_ in M.TRIM); _f = M.frame; M.frame = lambda t: _f(_src(t)); M.DUR = round(_at(M.DUR), 3); M.CUTS = tuple(_at(c) for c in getattr(M, "CUTS", ()))
def quiet(p):
    fd = os.dup(1); nul = os.open(os.devnull, os.O_WRONLY); os.dup2(nul, 1); e = os.dup(2); os.dup2(nul, 2)
    try: render(p)
    finally: os.dup2(fd, 1); os.dup2(e, 2); os.close(nul); os.close(fd); os.close(e)
FPS = 25
def drive(fps):                                                   # the pose follows Blender's own clock, so motion blur sees the movement inside a frame
    global FPS; FPS = fps; bpy.context.scene.render.fps = math.ceil(fps)
    def h(sc, *_):
        try: M.frame(max(0., sc.frame_current_final / FPS))
        except Exception: import traceback; traceback.print_exc(); os._exit(1)      # Blender itself would carry on with a wrong picture
    bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(h); r = bpy.context.scene.render; r.use_motion_blur = os.environ.get("BLUR", "1") == "1" and not hasattr(M, "FPS"); r.motion_blur_shutter = getattr(M, "SHUTTER", .5)
def go(t):
    f = t * FPS; bpy.context.scene.frame_set(int(f + 1e-6), subframe=0.)
if mode == "still":
    w, h, sp = (list(map(int, a[1:4])) + [*getattr(M, 'SIZE', (1080, 1920)), getattr(M, 'SPP', 96)][len(a[1:4]):]); s = reset(w, h, sp); M.scene(); drive(getattr(M, 'FPS', 25)); go(float(a[0])); t = time.time(); quiet(f"{OUT}/{name}-{a[0]}.png"); print(name, a[0], round(time.time() - t, 1), "s"); hasattr(M, "marks") and print(M.marks())
elif mode == "strip":
    W, H = (360, 640) if "WH" not in os.environ else map(int, os.environ["WH"].split("x")); s = reset(W, H, int(os.environ.get("SPP", 16))); M.scene(); drive(getattr(M, 'FPS', 25)); fs = []; t0 = time.time()
    for x in a: go(float(x)); p = f"/tmp/b-{name}-{x}.png"; quiet(p); fs.append(p)
    subprocess.run(["montage", *fs, "-tile", os.environ.get("TILE", "x1"), "-geometry", "+4+4", "/tmp/strip.jpg"]); print(len(fs), "frames", round(time.time() - t0, 1), "s")
elif mode == "draft":                                             # small moving preview, every second frame: /tmp/d-SCENE.mp4
    Q = int(os.environ.get("STEP", "0")); s = reset(*((216, 384, 5) if Q else (270, 480, 8))); M.scene(); drive(getattr(M, 'FPS', 25)); s.render.use_motion_blur = False; d = f"/tmp/d-{name}"; os.makedirs(d, exist_ok=True); lo, hi = [float(x) for x in a[0].split(",")] if a else (0, M.DUR); t0 = time.time()
    for k, i in enumerate(range(round(lo * FPS), round(hi * FPS), Q or (1 if FPS < 20 else 2))): s.frame_set(i); quiet(f"{d}/{k:04d}.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "12.5", "-i", f"{d}/%04d.png", "-pix_fmt", "yuv420p", "-crf", "18", f"/tmp/d-{name}.mp4"]); print("draft", k + 1, "frames", round(time.time() - t0), "s")
elif mode == "mark":                                              # python3 run.py NAME mark FRAMESDIR FROM TO: renders only the small area round some objects (MARK=name,name; else those called logo...) and lays it into pictures that exist already; EDGE = pixels round it
    from bpy_extras.object_utils import world_to_camera_view as wcv; from mathutils import Vector; from PIL import Image, ImageFilter; import shutil
    d, lo, hi = a[0], int(a[1]), int(a[2]); fps = getattr(M, 'FPS', 25); W, H = getattr(M, "SIZE", (1080, 1920)); s = reset(W, H, int(os.environ.get("SPP", getattr(M, "SPP", 40)))); M.scene(); drive(fps); r = s.render; r.use_border = r.use_crop_to_border = True; r.use_persistent_data = True
    G = [[o for o in D.objects if o.name.startswith(n)] for n in os.environ.get("MARK", "logo").split(",")]; m = int(os.environ.get("EDGE", 26)); keep = d.rstrip("/") + "-plain"; os.makedirs(keep, exist_ok=True); t0 = time.time(); k = 0
    for i in range(lo, hi + 1):
        f = f"{d}/{i:04d}.jpg"; g = f"{keep}/{i:04d}.jpg"; im = None
        if not os.path.exists(f): print("no", f); continue
        r.use_motion_blur = not hasattr(M, "FPS") and not any(abs(i - c * fps) < .75 for c in getattr(M, "CUTS", ()) if c > 0); s.frame_set(i); bpy.context.view_layer.update()
        for L in G:
            Q = [wcv(s, s.camera, o.matrix_world @ Vector(v)) for o in L if not o.hide_render for v in o.bound_box]; Q = [(q.x * W, (1 - q.y) * H) for q in Q if q.z > 0]
            if not Q: continue
            x0, y0, x1, y1 = max(0, min(q[0] for q in Q) - m), max(0, min(q[1] for q in Q) - m), min(W, max(q[0] for q in Q) + m), min(H, max(q[1] for q in Q) + m)
            if x1 - x0 < 30 or y1 - y0 < 30: continue
            x0, y0, x1, y1 = map(round, (x0, y0, x1, y1)); r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0 / W, x1 / W, 1 - y1 / H, 1 - y0 / H; quiet("/tmp/mk.png"); q = Image.open("/tmp/mk.png").convert("RGB")
            if not os.path.exists(g): shutil.copy(f, g)
            im = im or Image.open(g).convert("RGB"); e = Image.new("L", q.size, 0); e.paste(255, (0 if x0 == 0 else 9, 0 if y0 == 0 else 9, q.size[0] - (0 if x1 == W else 9), q.size[1] - (0 if y1 == H else 9))); im.paste(q, (x0, y0), e.filter(ImageFilter.GaussianBlur(4)))
        if im: im.save(f, quality=98, subsampling=0); k += 1; print("marked", i, round((time.time() - t0) / k, 1), "s each", flush=True)
elif mode == "farm":                                              # part i of n, every n-th frame, as very light JPEG
    i0, n0 = int(a[0]), int(a[1]); fps = getattr(M, 'FPS', 25); s = reset(*getattr(M, "SIZE", (1080, 1920)), getattr(M, "SPP", 40)); M.scene(); drive(fps); s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 98; d = f"{OUT}/fr-{name}"; os.makedirs(d, exist_ok=True); fr = [round(float(x) * fps) for x in a[2:]] or ([i for p in only.split(',') for i in range(round(float(p.split('-')[0]) * fps), round(float(p.split('-')[1]) * fps) + 1)] if only else list(range(round(M.DUR * fps))))
    for i in fr[i0::n0]: t0 = time.time(); s.render.use_motion_blur = os.environ.get("BLUR", "1") == "1" and not hasattr(M, "FPS") and not any(abs(i - c * fps) < .75 for c in getattr(M, "CUTS", ()) if c > 0); s.frame_set(i); quiet(f"{d}/{i:04d}.jpg"); print(i, round(time.time() - t0, 1), "s", flush=True)
else:
    fps = int(a[0]) if a else 25; n = round(M.DUR * fps); lo, hi = map(int, a[1].split(",")) if len(a) > 1 else (0, n); s = reset(1080, 1920, getattr(M, "SPP", 40)); M.scene(); drive(fps); d = f"{OUT}/fr-{name}"; os.makedirs(d, exist_ok=True); t0 = time.time(); k = 0
    for i in range(lo, min(hi, n)):
        p = f"{d}/{i:04d}.png"
        if os.path.exists(p) and os.path.getsize(p) > 1000: continue
        bpy.context.scene.frame_set(i); quiet(p); k += 1
        if k % 10 == 0: print(i, "/", n, round((time.time() - t0) / k, 1), "s a frame", flush=True)
    print("done", flush=True)
