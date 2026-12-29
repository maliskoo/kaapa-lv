"""Render a post: python social/render.py posts/x.html out.png|out.mp4 [WxH] [seconds] [query]. Films step the page's own window.seek(t)."""
import os, subprocess, sys, threading, http.server, functools
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); FPS = 30
page_, out = sys.argv[1], sys.argv[2]; W, H = map(int, (sys.argv[3] if len(sys.argv) > 3 else "1080x1350").split("x"))
dur = float(sys.argv[4]) if len(sys.argv) > 4 else 0; q = sys.argv[5] if len(sys.argv) > 5 else ""
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Q, directory=os.path.join(HERE, ".."))); threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None, args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    g = b.new_page(viewport={"width": W, "height": H}); g.on("pageerror", lambda e: print("ERR", e)); g.on("console", lambda m: print("LOG", m.text) if m.type == "error" else None)
    g.goto(f"http://127.0.0.1:{srv.server_port}/social/{page_}?{q}"); g.evaluate("document.fonts.ready"); g.wait_for_function("window.ready!==false", timeout=60000); g.wait_for_timeout(400)
    if out.endswith((".png", ".jpg")):
        if dur or "@" in q: g.evaluate(f"window.seek&&window.seek({dur})")
        g.screenshot(path=out, **({"type": "jpeg", "quality": 95} if out.endswith("jpg") else {}))
    else:
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "21", "-preset", "slow", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        for i in range(*[int(x) for x in os.environ.get('PART', f'0,{int(dur * FPS)}').split(',')]):
            g.evaluate(f"window.seek({i / FPS})"); ff.stdin.write(g.screenshot(type="jpeg", quality=93))
        ff.stdin.close(); ff.wait()
    b.close()
