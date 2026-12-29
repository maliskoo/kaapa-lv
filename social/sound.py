"""Original sound for a film, made here (no music rights): python social/sound.py film.mp4 out.mp4 '{"dur":9.4,"bpm":104,"events":[["roll",0,1.3],["thud",1.35],["tick",3.8],["ding",6],["swoosh",7.3]]}'"""
import json, subprocess, sys, wave, numpy as np
SR = 44100; film, out, spec = sys.argv[1], sys.argv[2], json.loads(sys.argv[3]); D = spec["dur"]; n = int(D * SR); m = np.zeros(n + SR * 2); rng = np.random.default_rng(spec.get("seed", 7))
def put(x, t, g=1.0):
    i = int(t * SR); m[i:i + len(x)] += g * x[:max(0, len(m) - i)]
def env(k, a=.004, d=.2):
    t = np.arange(k) / SR; return np.minimum(t / a, 1) * np.exp(-t / d)
def lp(x, f):
    a = np.exp(-2 * np.pi * f / SR); y = np.empty_like(x); s = 0.0
    for i, v in enumerate(x): s = (1 - a) * v + a * s; y[i] = s
    return y
def tone(f, d, dec, h=(1, .35, .12)):
    k = int(d * SR); t = np.arange(k) / SR; return sum(a * np.sin(2 * np.pi * f * (i + 1) * t) for i, a in enumerate(h)) * env(k, .004, dec)
def kick():
    k = int(.35 * SR); t = np.arange(k) / SR; return np.sin(2 * np.pi * (48 * t + 9 * (1 - np.exp(-t * 28)))) * env(k, .002, .13)
hat = np.diff(rng.standard_normal(int(.06 * SR) + 1)) * env(int(.06 * SR), .001, .018)
beat = 60 / spec.get("bpm", 104); root = spec.get("root", 110.0); prog = spec.get("prog", [0, 5, 3, 7]); st = spec.get("beat_from", 0)
t, i = st, 0
while t < D - .4:   # a light, dry groove: kick, hat, plucked bass, a soft chord every two bars
    put(kick(), t, .55)
    put(hat, t + beat / 2, .10); put(hat, t + beat * .75, .05)
    r = root * 2 ** (prog[(i // 4) % len(prog)] / 12)
    if i % 4 in (0, 2, 3): put(tone(r / 2 * (1.5 if i % 4 == 3 else 1), .4, .16, (1, .5, .2)), t, .30)
    if i % 4 == 0:
        for s_ in (0, 3, 7, 10): put(tone(r * 2 * 2 ** (s_ / 12), 1.6, .55, (1, .15)), t + .01 * s_, .05)
    t += beat; i += 1
c = 0
for e in spec["events"]:
    k, at = e[0], e[1]
    if k == "roll":
        L = int((e[2] - at) * SR); x = lp(rng.standard_normal(L), 160) * 6; w = np.linspace(.2, 1, L) * (1 + .5 * np.sin(np.cumsum(np.linspace(26, 9, L)) * 2 * np.pi / SR)); put(x * w * np.minimum(1, (L - np.arange(L)) / 2000), at, .30)
    elif k == "thud": put(kick(), at, .9); put(lp(rng.standard_normal(int(.12 * SR)), 500) * env(int(.12 * SR), .001, .03), at, 1.2)
    elif k == "tick": put(tone(660 * 2 ** ([0, 2, 4, 7, 9, 12, 14][c % 7] / 12), .25, .05, (1, .2)), at, .20); c += 1
    elif k == "ding":
        for f in (880, 1318.5, 1760): put(tone(f, 1.2, .35, (1, .1)), at, .10)
    elif k == "swoosh":
        L = int(.5 * SR); x = np.diff(rng.standard_normal(L + 1)); put(lp(x, 2500) * np.sin(np.linspace(0, np.pi, L)) ** 2, at, .55)
    elif k == "paper":
        L = int(.22 * SR); x = np.diff(rng.standard_normal(L + 1)) * env(L, .01, .05) * (rng.random(L) > .4); put(x, at, .14)
    elif k == "print":
        for j in np.arange(at, e[2], .045): put(np.diff(rng.standard_normal(700)) * env(699, .001, .004), j, .10)
if spec.get("rain"):
    x = lp(np.diff(rng.standard_normal(n + 1)), 3500); m[:n] += x / np.abs(x).max() * spec["rain"]
if spec.get("voice"):   # narration on top, music ducked under it
    import soundfile as sf
    v, vs = sf.read(spec["voice"]); v = np.interp(np.arange(int(len(v) * SR / vs)) * vs / SR, np.arange(len(v)), v)[:n]; e = np.convolve(np.abs(v), np.ones(4410) / 4410, "same"); duck = 1 - .72 * np.minimum(1, e / .05); m[:len(v)] *= duck; m *= spec.get("music", .5); m[:len(v)] += v * 1.15
m = m[:n]; m *= np.minimum(1, (n - np.arange(n)) / (SR * .7)); m = np.tanh(m * 1.3); m = m / np.abs(m).max() * .8
with wave.open("/tmp/_s.wav", "w") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype("<i2").tobytes())
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", film, "-i", "/tmp/_s.wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ac", "2", "-shortest", "-movflags", "+faststart", out], check=True)
