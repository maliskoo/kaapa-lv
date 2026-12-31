"""Scene sounds, no voice and no music: python foley.py film.mp4 out.mp4 spec.json
spec: {"dur":21,"tracks":[["rain",0,21,{"g":.3}],["thunk",15.4,{"g":.5}],["file",1.2,"sfx/footstep.ogg",{"g":.6}]]}. Every sound belongs to a thing in the picture."""
import os, json, subprocess, sys, wave, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000; rng = np.random.default_rng(11); N = lambda d: int(d * SR); T = lambda d: np.arange(N(d)) / SR
def bp(x, lo=None, hi=None, o=2):
    if lo and hi: s = butter(o, [lo, hi], "bandpass", fs=SR, output="sos")
    elif lo: s = butter(o, lo, "highpass", fs=SR, output="sos")
    else: s = butter(o, hi, "lowpass", fs=SR, output="sos")
    return sosfilt(s, x)
nz = lambda d: rng.standard_normal(N(d)); norm = lambda x: x / (np.abs(x).max() + 1e-9)
def slow(d, f=.7, a=.25):   # slow random drift around 1
    k = max(4, int(d * f * 2)); return 1 + a * np.interp(T(d), np.linspace(0, d, k), rng.uniform(-1, 1, k))
def ramp(d, pts): p = np.array(pts, float); return np.interp(T(d) / d, p[:, 0], p[:, 1])
def fade(x, a=.01, b=.03):
    n = len(x); e = np.ones(n); i, j = min(n, N(a)), min(n, N(b)); e[:i] = np.linspace(0, 1, i); e[-j:] *= np.linspace(1, 0, j); return x * e
def bubble(f, d=.05): t = T(d); return np.sin(2 * np.pi * (f * t + f * 1.6 * t * t)) * np.exp(-t / (d * .28)) * np.minimum(1, t / .002)
def rain(d, o):
    x = bp(nz(d), 900, 9000, 1) * .5 + bp(nz(d), 250, 900, 1) * .35; x = norm(x) * .55 * slow(d, .5, .15); n = int(d * o.get("drops", 260))
    for _ in range(n):
        i = rng.integers(0, max(1, len(x) - 3000)); f = rng.uniform(1400, 6500); k = rng.integers(180, 900); t = np.arange(k) / SR; x[i:i + k] += np.sin(2 * np.pi * f * t) * np.exp(-t * rng.uniform(500, 1500)) * rng.random() ** 3 * .5
    return x
def tyres(d, o): x = bp(nz(d), 700, 5200, 1) * .8 + bp(nz(d), 60, 220, 1) * 1.6; return norm(x) * slow(d, 3, .12) * ramp(d, o.get("v", [[0, 1], [1, 1]]))
def engine(d, o):
    r = ramp(d, o.get("rpm", [[0, 2200], [1, 2400]])) * slow(d, 4, .012); ph = 2 * np.pi * np.cumsum(r / 60 * 2) / SR; x = sum(np.sin(ph * h + h * h) / h ** .9 for h in (.5, 1, 1.5, 2, 3, 4, 5, 6, 8)); x *= 1 + .25 * np.sin(ph * .5); return norm(bp(x, 45, o.get("lp", 700)) + .12 * bp(nz(d), 100, 900))
def splash(d, o):
    e = np.exp(-T(d) / (d * .28)) * np.minimum(1, T(d) / .012); x = bp(nz(d), 350, 7000, 1) * e; x += bp(nz(d), 80, 400, 1) * np.exp(-T(d) / .09) * 1.2
    for _ in range(int(d * 60)):
        b = bubble(rng.uniform(380, 2400), rng.uniform(.02, .09)); i = int(rng.random() ** 1.6 * max(1, len(x) - len(b))); x[i:i + len(b)] += b * .22 * rng.random()
    return norm(x)
def flow(d, o):   # water pressed through channels
    x = bp(nz(d), 300, 4200, 1) * slow(d, 14, .5)
    for _ in range(int(d * 150)):
        b = bubble(rng.uniform(300, 1900), rng.uniform(.02, .08)); i = rng.integers(0, max(1, len(x) - len(b))); x[i:i + len(b)] += b * .5 * rng.random()
    return norm(x) * ramp(d, o.get("v", [[0, 1], [1, 1]]))
def thunk(d, o):   # hollow plastic
    t = T(.35); f = o.get("f", 170) * rng.uniform(.93, 1.08); x = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * q) for m, a, q in ((1, 1, 18), (2.31, .6, 30), (3.9, .4, 45), (6.2, .2, 70))); return norm(x + bp(nz(.35), 1200, 6000) * np.exp(-t * 160) * .8)
def thud(d, o): t = T(.5); x = np.sin(2 * np.pi * (52 * t + 5 * (1 - np.exp(-t * 30)))) * np.exp(-t * 11); return norm(x + bp(nz(.5), 90, 900) * np.exp(-t * 40) * .9)
def clank(d, o):
    t = T(.9); x = sum(rng.uniform(.3, 1) * np.sin(2 * np.pi * f * t + rng.random() * 6) * np.exp(-t * q) for f, q in ((410, 9), (873, 12), (1390, 15), (2210, 20), (3470, 26), (5120, 34))); return norm(x + bp(nz(.9), 1500, 9000) * np.exp(-t * 120))
def grass(d, o): x = bp(nz(d), 500, 6500, 1) * (slow(d, 40, .9) ** 2) + bp(nz(d), 50, 180, 1) * 1.4 * slow(d, 14, .8); return norm(x)
def jet(d, o):
    c = o.get("peak", .5); a = np.exp(-((T(d) / d - c) / .3) ** 2); x = bp(nz(d), 90, 1600, 1) * 1.2 + bp(nz(d), 1600, 7000, 1) * .35 * a; dp = 1 + .07 * np.tanh((c - T(d) / d) * 9); w = np.sin(2 * np.pi * np.cumsum(2350 * dp) / SR) * .05 + np.sin(2 * np.pi * np.cumsum(3120 * dp) / SR) * .03; return norm(x + w * 2) * (.25 + .75 * a)
def spin(d, o):   # disk motor: 120 turns a second plus air
    v = ramp(d, o.get("v", [[0, 1], [1, 1]])); ph = 2 * np.pi * np.cumsum(120 * v) / SR; x = .5 * np.sin(ph) + .22 * np.sin(2 * ph) + .3 * np.sin(4 * ph + .4) + .12 * np.sin(12 * ph); return norm(x + bp(nz(d), 350, 3800, 1) * .9 * v) * (v ** .5)
def seek(d, o): t = T(.06); return norm(bp(nz(.06), 700, 5200) * np.exp(-t * 130) + np.sin(2 * np.pi * 310 * t) * np.exp(-t * 90) * .7)
def scrape(d, o):
    x = bp(nz(d), 1800, 9500, 2) + 2.2 * bp(nz(d), 2900, 3500, 2) + 1.6 * bp(nz(d), 5100, 5700, 2); s = (np.sin(2 * np.pi * np.cumsum(120 * slow(d, 9, .1)) / SR) > -.2) * .7 + .3; return norm(x * s * slow(d, 16, .6))
def whoosh(d, o): x = bp(nz(d), 250, 2600, 1) * np.sin(np.linspace(0, np.pi, N(d))) ** 2; return norm(x)
def hum(d, o): t = T(d); return norm(np.sin(2 * np.pi * 100 * t) + .4 * np.sin(2 * np.pi * 200 * t) + .1 * np.sin(2 * np.pi * 300 * t)) * .6
def wind(d, o): return norm(bp(nz(d), 80, 700, 1) * slow(d, .8, .7))
def crickets(d, o):
    x = np.zeros(N(d)); t = 0
    while t < d - .3:
        for j in range(3):
            i = N(t + j * .045); k = N(.03); u = np.arange(k) / SR; x[i:i + k] += (np.sin(2 * np.pi * 4350 * u) * np.sin(np.pi * u / .03))[:max(0, len(x) - i)]
        t += rng.uniform(.42, .5)
    return norm(x)
def key(d, o): t = T(.07); return norm(bp(nz(.07), 1500, 8000) * np.exp(-t * 210) + .6 * np.sin(2 * np.pi * rng.uniform(190, 260) * t) * np.exp(-t * 95) + .5 * np.roll(bp(nz(.07), 2500, 9000) * np.exp(-t * 300), N(.028)))
def tick(d, o): t = T(.04); return norm(bp(nz(.04), 2200, 7000) * np.exp(-t * 330) + np.sin(2 * np.pi * 1900 * t) * np.exp(-t * 260))
def tooth(d, o):   # one metal zip tooth clicking into the next
    t = T(.06); v = o.get("s", 1.) * rng.uniform(.94, 1.07); x = sum(a * np.sin(2 * np.pi * f * v * rng.uniform(.985, 1.015) * t + rng.random() * 6) * np.exp(-t * q) for f, a, q in ((1150, .35, 190), (2480, 1, 230), (4120, .8, 330), (6350, .5, 460), (8900, .3, 700))); return norm(x * np.minimum(1, t / .0003) + bp(nz(.06), 1800, 9000) * np.exp(-t * 900) * 1.3 + bp(nz(.06), 250, 900) * np.exp(-t * 130) * .5)
def rub(d, o):   # cloth tape drawn through metal, or yarn over a hook
    x = bp(nz(d), o.get("lo", 700), o.get("hi", 5200), 1) * (.35 + .65 * np.abs(bp(nz(d), 20, 90, 1) * 9).clip(0, 1.6)); return norm(x) * ramp(d, o.get("v", [[0, 0], [.2, 1], [.8, 1], [1, 0]]))
def ring(d, o):   # small piece of metal set down: bright, short, a little ring
    t = T(.8); f0 = o.get("f", 2300) * rng.uniform(.97, 1.03); x = sum(a * np.sin(2 * np.pi * f0 * m * t + rng.random() * 6) * np.exp(-t * q) for m, a, q in ((1, 1, 13), (1.51, .5, 17), (2.27, .7, 22), (3.42, .45, 30), (4.9, .3, 44))); return norm(x * np.minimum(1, t / .0005) + bp(nz(.8), 1500, 9000) * np.exp(-t * 420) * 1.4 + bp(nz(.8), 150, 500) * np.exp(-t * 60) * .5)
def snap(d, o):   # plastic part letting go
    t = T(.12); x = bp(nz(.12), 900, 7000) * np.exp(-t * 260) + .8 * np.sin(2 * np.pi * (o.get("f", 520) * t + 40 * np.exp(-t * 60))) * np.exp(-t * 62) + .4 * np.roll(bp(nz(.12), 1500, 9000) * np.exp(-t * 420), N(.011)); return norm(x)
def thock(d, o):   # soft low body of a keyboard under the click
    t = T(.12); f = o.get("f", 210) * rng.uniform(.95, 1.06); return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 46) + .5 * np.sin(2 * np.pi * f * 2.35 * t) * np.exp(-t * 74) + bp(nz(.12), 300, 1400) * np.exp(-t * 110) * .7)
def pluck(d, o):   # a wool stitch letting go: dull, short, a trace of pitch
    t = T(.11); f = o.get("f", 300) * rng.uniform(.9, 1.12); return norm(bp(nz(.11), 350, 2600) * np.exp(-t * 95) + .55 * np.sin(2 * np.pi * (f * t + 5 * np.exp(-t * 45))) * np.exp(-t * 58))
def room(d, o): x = load("sfx/real/room.ogg"); a = int(rng.uniform(0, max(1, len(x) - N(d)))); x = x[a:a + N(d)]; return norm(np.pad(x, (0, N(d) - len(x)), "wrap"))      # a real, very quiet studio, so that nothing is digitally silent
def slurp(d, o):   # a careful sip of hot tea
    t = T(d); f = 750 + 1500 * (t / d) ** 1.4; ph = 2 * np.pi * np.cumsum(f) / SR; n = bp(nz(d), 500, 6500, 1); x = n * (.45 + .55 * np.abs(np.sin(2 * np.pi * np.cumsum(17 + 9 * slow(d, 5, .5)) / SR))) * (.5 + .5 * np.sin(ph)) * np.sin(np.pi * (t / d) ** .7) ** .6
    for _ in range(int(d * 34)): b = bubble(rng.uniform(500, 1500), .03); i = rng.integers(0, max(1, len(x) - len(b))); x[i:i + len(b)] += b * .16 * rng.random()
    return norm(x)
def breath(d, o): t = T(d); x = bp(nz(d), 350, 1100, 1) + .5 * bp(nz(d), 1500, 2800, 1); return norm(x) * np.sin(np.pi * (t / d) ** .5) ** 1.5
def hiss(d, o):   # air through a narrow gap
    x = bp(nz(d), o.get("lo", 1900), 12000, 1) + .35 * bp(nz(d), 500, 1800, 1); return norm(x) * slow(d, 22, .10) * ramp(d, o.get("v", [[0, 1], [1, 1]]))
def rip(d, o):   # hook-and-loop tape: hundreds of threads letting go
    x = np.zeros(N(d) + 4000); r = ramp(d, o.get("v", [[0, 1], [1, 1]])); k = 0.
    while k < d:
        a = float(r[min(len(r) - 1, int(k * SR))]); 
        if a > .02: n = int(SR * rng.uniform(.002, .009)); t = np.arange(n) / SR; b = rng.standard_normal(n) * np.exp(-t * rng.uniform(500, 1500)); i = int(k * SR); x[i:i + n] += b * rng.exponential(.45) * a
        k += rng.exponential(1 / o.get("rate", 420.)) / max(a, .15)
    x = x[:N(d)]; return norm(bp(x, 700, 9500, 1) + .7 * bp(x, 1400, 3200, 1) + .35 * bp(x, 220, 700, 1))
def buzz(d, o):    # a phone's vibration motor on a table top
    t = T(d); e = np.minimum(1, t / .025) * np.minimum(1, (d - t) / .035); f = 172 + 6 * np.sin(2 * np.pi * 7 * t); ph = 2 * np.pi * np.cumsum(f) / SR; x = np.sin(ph) + .5 * np.sin(2 * ph + .4) + .22 * np.sin(3 * ph); r = bp(nz(d), 700, 3200) * (np.maximum(0, np.sin(ph)) ** 6); return norm(x * e + .55 * norm(r) * e)
def motor(d, o):   # the small brushed motor of a sewing machine; v = speed 0..1 over time
    v = ramp(d, o["v"]); ph = 2 * np.pi * np.cumsum(70 + 150 * v) / SR; x = np.sin(ph) + .55 * np.sin(2 * ph + .7) + .35 * np.sin(3 * ph) + .2 * np.sin(5 * ph) + .5 * norm(bp(nz(d), 900, 4200, 1)) * (1 + .5 * np.sin(ph)); return norm(x) * v ** .8
def flapk(d, o):   # one plastic leaf of a split-flap board landing
    t = T(.05); f = o.get("f", 560); return norm(bp(nz(.05), 700, 5600) * np.exp(-t * 190) + .7 * np.sin(2 * np.pi * f * t) * np.exp(-t * 130) + .3 * np.sin(2 * np.pi * f * 2.7 * t) * np.exp(-t * 220))
def pop(d, o): return norm(bubble(o.get("f", 420), .11))
import functools
@functools.lru_cache(None)
def load(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout; assert len(r) > 400, path + " is empty or missing"; return np.frombuffer(r, np.float32).astype(float)
def grain(d, o, src):   # a real recording stretched over d seconds without changing its colour; v: loudness over time, r: level
    q = o.get("rate", 1.); src = np.interp(np.arange(0, len(src) - 1, q), np.arange(len(src)), src) if q != 1 else src; G = N(o.get("size", .09)); h = np.hanning(G); st = G // 3; n = N(d); x = np.zeros(n + 2 * G); w = np.zeros(n + 2 * G); m = max(1, len(src) - G - 1)
    for i in range(0, n + G, st): p = int(np.clip(i / (n + G) * m + rng.normal() * G * .8, 0, m)); g = src[p:p + G]; x[i:i + G] += g * h; w[i:i + G] += h ** 2
    x = (x / np.sqrt(np.maximum(w, .2)))[G // 2:G // 2 + n]; x = bp(x, o["hp"]) if "hp" in o else x; x = bp(x, None, o["lp"]) if "lp" in o else x; x = x / (np.sqrt((x ** 2).mean()) + 1e-9); x = np.tanh(x / 3.2) * 3.2 * o.get("r", .03); return x * (np.interp(np.linspace(0, 1, n), *zip(*o["v"])) if "v" in o else 1)
if __name__ == "__main__":
    film, out, S = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3])); D = S["dur"]; L = np.zeros(N(D) + SR * 6); R = L.copy(); wet = L.copy()
    long = {"rain", "tyres", "engine", "flow", "grass", "jet", "spin", "scrape", "whoosh", "hum", "wind", "crickets", "splash", "rub", "room", "slurp", "breath", "hiss", "rip", "buzz", "motor"}
    for tr in S["tracks"]:
        assert tr[0] in ("file", "room") or os.environ.get("SYNTH"), f"{tr[0]}: only whole recordings of the real thing (kind file); see README, Sound"
        k = tr[0]; o = tr[-1] if isinstance(tr[-1], dict) else {}; at = tr[1]
        if k == "file":
            x = load(tr[2]); x = x[N(o.get("from", 0)):]; x = x[:N(o["len"])] if "len" in o else x; r_ = o.get("rate", 1.); x = np.interp(np.arange(0, len(x) - 1, r_), np.arange(len(x)), x) if r_ != 1 else x; x = bp(x, o["hp"]) if "hp" in o else x; x = bp(x, None, o["lp"]) if "lp" in o else x; x = norm(x) if "r" not in o else (lambda y: np.tanh(y / 3.2) * 3.2 * o["r"])(x / (np.sqrt((x ** 2).mean()) + 1e-9)); x = x * (np.interp(np.linspace(0, 1, len(x)), *zip(*o["v"])) if "v" in o else 1); x = fade(x, o.get("in", .005), o.get("out", .05))
        elif k == "grain": x = grain(tr[2] - at, o, load(tr[3])); x = fade(x, o.get("in", .05), o.get("out", .08))
        elif k in long: d = tr[2] - at; x = fade(globals()[k](d, o), o.get("in", .05), o.get("out", .08)); y = fade(globals()[k](d, o), o.get("in", .05), o.get("out", .08)) if k in ("rain", "wind", "room") else x
        else: x = globals()[k](0, o)
        if k not in ("rain", "wind", "room"): y = x
        if "lp" in o and k not in ("engine", "file", "grain"): x = bp(x, None, o["lp"]); y = bp(y, None, o["lp"])
        g = o.get("g", .4); p = o.get("pan", 0); i = N(at); n = len(x); L[i:i + n] += (x * g * min(1, 1 - p))[:len(L) - i]; R[i:i + n] += (y * g * min(1, 1 + p))[:len(R) - i]; wet[i:i + n] += (x * g * o.get("room", .12))[:len(wet) - i]
    ir = lambda: bp(nz(S.get("tail", .5)), 200, 6000, 1) * np.exp(-T(S.get("tail", .5)) * 9 / S.get("tail", .5)); a, b = ir(), ir(); a /= np.sqrt((a ** 2).sum()); b /= np.sqrt((b ** 2).sum())
    L += fftconvolve(wet, a)[:len(L)]; R += fftconvolve(wet, b)[:len(R)]; m = np.stack([L, R], 1)[:N(D)]; m[-N(.35):] *= np.linspace(1, 0, N(.35))[:, None]; m = np.tanh(m * S.get("drive", 1.1)); m = np.tanh(m * S.get("gain", 1.)) if S.get("abs") else m / np.abs(m).max() * S.get("peak", .89)      # abs: levels as written, for quiet scenes
    with wave.open("/tmp/_f.wav", "w") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", film, "-i", "/tmp/_f.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
