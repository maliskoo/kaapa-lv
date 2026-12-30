"""python3 blend/sounds.py SCENE -> data/SCENE-sound.json for foley.py. Times come from the same curves that move the picture."""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); R = random.Random(3)
io = lambda x: x * x * x * (x * (6 * x - 15) + 10)
def keys(t, *ks):
    if t <= ks[0][0]: return ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t <= b: return va + (vb - va) * io((t - a) / (b - a))
    return ks[-1][1]
def cross(f, a, b, step=.5):
    """moments where f passes a whole number of steps, with the speed there"""
    r = []; dt = .001; t = a; v = f(t)
    while t < b:
        w = f(t + dt)
        if math.floor(w / step) != math.floor(v / step): r.append((round(t + dt, 4), abs(w - v) / dt))
        v = w; t += dt
    return r
def zipper():
    T = []
    def run(f, a, b, g, cut=0., s=1.):
        ev = cross(f, a, b)
        for t, v in ev:
            if t < cut: continue
            T.append(["tooth", t, {"g": round(g * min(1.15, .7 + v / 22) * R.uniform(.75, 1.1), 3), "s": s * R.uniform(.96, 1.04), "pan": round(R.uniform(-.18, .18), 2), "room": .1}])
        m = max(v for _, v in ev); n = 24; T.append(["rub", a, b, {"g": g * .085, "lo": 420, "hi": 3000, "v": [[i / n, max(0., min(1, abs(f(a + (b - a) * (i + .5) / n + .01) - f(a + (b - a) * (i + .5) / n - .01)) / .02 / m))] for i in range(n + 1)], "in": .02, "out": .05}])
    run(lambda t: keys(t, (-.3, -17.), (2.8, 8.)), .0, 2.8, .42)
    T += [["ring", 2.97, {"g": .12, "f": 1900}], ["rub", 2.95, 3.4, {"g": .035, "lo": 1800, "hi": 6000}], ["room", 0, 15., {"g": .02, "in": .3, "out": .4}]]
    run(lambda t: keys(t - 2.8, (0, 8.), (1., 8.), (3.8, 12.6)), 3.8, 6.6, .60, s=.86); run(lambda t: keys(t - 6.6, (0, 12.), (3.2, 15.2)), 6.62, 9.8, .72, s=.72)
    run(lambda t: keys(t - 9.8, (0, 15.), (.25, 15.), (2.1, 3.)), 10.0, 11.9, .40, s=.97); run(lambda t: keys(t - 11.9, (0, -14.), (1.15, 4.)), 11.9, 13.05, .40, s=1.05)
    T += [["ring", 13.27, {"g": .36, "f": 2500, "room": .2}], ["ring", 14.26, {"g": .13, "f": 2600, "room": .2}], ["file", .0, "sfx/cloth2.ogg", {"g": .10}], ["file", 11.88, "sfx/cloth1.ogg", {"g": .12}]]
    return {"dur": 15., "tail": .35, "drive": 1.0, "tracks": T}
def key():
    T = [["room", 0, 14.4, {"g": .02, "in": .3, "out": .4}]]; d = [1, 3, 2, 4, 6]; u = [1, 2, 3, 1, 2]
    def hit(t, i, down, hold, up, g=.6, pan=0.):
        T.append(["file", round(t + down - .008, 3), f"sfx/key-d{d[i]}.ogg", {"g": g * .8, "pan": pan}]); T.append(["thock", round(t + down - .002, 3), {"g": g * .75, "f": 185 + 9 * i, "pan": pan}]); T.append(["file", round(t + down + hold + up * .8, 3), f"sfx/key-u{u[i]}.ogg", {"g": g * .33, "pan": pan}])
    for i in range(5): hit(.45 + .28 * i, i, .055, .05, .09, .62 * [1, .9, .95, .88, 1][i], -.3 + .12 * i)
    T += [["snap", 2.86, {"g": .34, "f": 410}], ["thock", 2.86, {"g": .22, "f": 260}], ["snap", 3.78, {"g": .30, "f": 640}], ["rub", 3.8, 4.35, {"g": .03, "lo": 900, "hi": 4000}]]
    # slow press: spring, contact, bottom; then the way up
    T += [["rub", 5.55, 6.72, {"g": .022, "lo": 1500, "hi": 5000, "v": [[0, 0], [.5, 1], [1, 0]]}], ["tick", 5.98, {"g": .34}], ["thock", 6.70, {"g": .46, "f": 175}], ["file", 6.70, "sfx/key-d3.ogg", {"g": .20}], ["tick", 7.47, {"g": .20}], ["snap", 7.76, {"g": .16, "f": 480}]]
    hit(5.2 + 2.95, 0, .09, .25, .16, .66); T.append(["tick", 9.2 + .67, {"g": .42}]); T.append(["rub", 9.35, 10.6, {"g": .022, "lo": 1500, "hi": 5000}]); T.append(["thock", 11.45, {"g": .28, "f": 170}])
    for i in range(5): hit(11.6 + .35 + .15 * i, i, .045, .04, .08, .66 * [1, .88, .95, .9, 1.05][i], -.1 + .05 * i)
    return {"dur": 14.4, "tail": .3, "drive": 1.0, "tracks": T}
def bench():
    T = [["wind", 0, 12.8, {"g": .11, "lp": 500, "in": .4, "out": .5}], ["room", 0, 12.8, {"g": .02}]]
    for k in range(1, 3): T.append(["thud", round((2 * math.pi * k - 0) / 7.5, 2), {"g": .20, "lp": 900}])      # Zane's toe
    T += [["file", 1.95, "sfx/cloth3.ogg", {"g": .20}], ["file", 3.02, "sfx/cloth1.ogg", {"g": .16}], ["thud", 3.40, {"g": .16, "lp": 700}]]
    for k in range(3): T.append(["file", 3.75 + k * .60, f"sfx/cloth{2 + k % 3}.ogg", {"g": .07, "len": .4}])                # short legs swinging
    T += [["file", 6.15, "sfx/cloth2.ogg", {"g": .30, "pan": -.2}], ["file", 6.35, "sfx/cloth4.ogg", {"g": .26}], ["file", 6.55, "sfx/creak1.ogg", {"g": .17, "len": .7}], ["slurp", 6.55, 7.45, {"g": .30, "pan": .2, "in": .03, "out": .06}]]
    T += [["file", 7.50, "sfx/cloth1.ogg", {"g": .22, "pan": -.15}], ["file", 8.62, "sfx/cloth3.ogg", {"g": .20, "pan": -.1}], ["file", 9.75, "sfx/cloth2.ogg", {"g": .14}], ["file", 11.2, "sfx/cloth4.ogg", {"g": .12}], ["slurp", 11.65, 12.45, {"g": .42, "in": .03, "out": .06}]]
    return {"dur": 12.8, "tail": .35, "drive": 1., "tracks": T}
def knit():
    # recordings only and quiet: cloth sliding under a hand follows the hook, nothing clicks (sfx/real, see LICENSE.txt)
    T = [["room", 0, 14.6, {"g": .011, "in": .5, "out": .6}], ["file", .35, "sfx/real/jacket.ogg", {"g": 1, "r": .028, "hp": 140, "lp": 2400, "len": 2.7, "in": .5, "out": 1.1, "v": [[0, .3], [.4, 1], [1, .2]]}]]
    P = [(5.2, 0), (6.35, 1), (7.3, 2), (8.05, 3), (8.65, 4)]; at = lambda r: next((a + (r - n) * (b - a) for (a, n), (b, _) in zip(P, P[1:]) if r < n + 1), 8.65 + (r - 4) * .36)
    def soft(a, b, g, lp): d = b - a; T.append(["file", round(a, 3), "sfx/real/cloth-slide.ogg", {"g": 1, "r": round(g * R.uniform(.8, 1.15), 4), "from": round(R.uniform(.08, max(.1, 1.45 - d)), 2), "len": round(d, 3), "hp": 420, "lp": round(lp * R.uniform(.85, 1.15)), "in": round(d * .45, 3), "out": round(d * .5, 3), "pan": round(R.uniform(-.12, .12), 2)}])
    soft(4.15, 5.25, .030, 2600)
    for n in range(14): soft(at(n + .02), at(n + .40), .018, 4200); soft(at(n + .36), at(n + .88), .036, 4800)
    T.append(["file", 4.3, "sfx/real/jacket.ogg", {"g": 1, "r": .024, "from": 2.6, "hp": 260, "lp": 3600, "len": 8.2, "in": 1.2, "out": 1.0}]); soft(12.25, 13.0, .022, 3600)
    return {"dur": 14.6, "tail": .2, "drive": 1., "abs": True, "tracks": T}
def valve():
    T = [["room", 0, 14.4, {"g": .02, "in": .3, "out": .4}]]
    for a, b in ((.35, 1.75), (12.7, 13.8)):                       # plastic cap on a brass thread
        T.append(["rub", a, b, {"g": .13, "lo": 900, "hi": 5200, "v": [[0, 0], [.3, 1], [.7, 1], [1, 0]]}]); T += [["tick", round(t, 3), {"g": .06 * R.uniform(.7, 1.2), "lp": 4500}] for t, _ in cross(lambda t: keys(t, (a, 0.), (b, 5.2)), a, b, .5)]
    T += [["snap", 1.78, {"g": .20, "f": 700}], ["rub", 2.76, 3.7, {"g": .035, "lo": 500, "hi": 2600}], ["rub", 6.0, 6.7, {"g": .10, "lo": 250, "hi": 1500, "v": [[0, 0], [.6, 1], [1, .2]]}], ["thock", 6.70, {"g": .42, "f": 230}], ["ring", 6.72, {"g": .10, "f": 1700}]]
    T += [["hiss", 6.62, 9.72, {"g": .34, "v": [[0, 0], [.03, 1.], [.08, .78], [1, .72]], "in": .01, "out": .02}], ["hiss", 9.70, 10.32, {"g": .30, "v": [[0, .72], [.60, .8], [.80, 1.5], [1, 0]], "in": .01, "out": .02}], ["tick", 10.31, {"g": .42}], ["ring", 10.32, {"g": .10, "f": 3100}], ["snap", 10.44, {"g": .22, "f": 420}]]
    T += [["rub", 11.72, 12.5, {"g": .03, "lo": 500, "hi": 2600}], ["thock", 12.74, {"g": .16, "f": 420}], ["thock", 13.80, {"g": .26, "f": 330}]]
    return {"dur": 14.4, "tail": .3, "drive": 1., "tracks": T}
def velcro():
    T = [["room", 0, 13.6, {"g": .02, "in": .3, "out": .4}], ["file", .1, "sfx/cloth1.ogg", {"g": .08}]]
    T += [["rip", 1.2, 2.75, {"g": .16, "rate": 160, "v": [[0, 0], [.55, .4], [.85, 1], [1, 0]]}], ["thud", 2.45, {"g": .14, "lp": 500}], ["rub", 3.0, 5.4, {"g": .012, "lo": 600, "hi": 2600}]]
    T += [["rip", 6.75, 11.05, {"g": .62, "rate": 430, "v": [[0, 0], [.08, .5], [.2, 1], [.5, .85], [.8, 1.05], [.96, .9], [1, 0]], "in": .01, "out": .03}], ["file", 11.0, "sfx/cloth2.ogg", {"g": .14}]]
    return {"dur": 13.6, "tail": .3, "drive": 1., "tracks": T}
def usbc():
    T = [["room", 0, 15.2, {"g": .02, "in": .3, "out": .4}], ["file", .05, "sfx/cloth1.ogg", {"g": .05}]]
    def into(a, b, g=1., many=0): 
        m = a + (b - a) * .46; T.append(["rub", round(m, 3), b, {"g": .085 * g, "lo": 1400, "hi": 7000, "v": [[0, .2], [.7, 1], [1, .4]]}]); T.extend([["snap", b - .012, {"g": .40 * g, "f": 780}], ["tick", b - .004, {"g": .40 * g}], ["thock", b, {"g": .34 * g, "f": 240}], ["ring", b + .003, {"g": .07 * g, "f": 3300}]])
        for k in range(many): T.append(["tick", round(a + (b - a) * (.60 + .12 * k / many), 3), {"g": .10 * R.uniform(.7, 1.2), "lp": 6500, "pan": round(-.2 + .4 * k / many, 2)}])
    def outof(a, b, g=1.): T.extend([["tick", a + .10, {"g": .26 * g}], ["snap", a + .11, {"g": .20 * g, "f": 620}], ["rub", a + .1, a + (b - a) * .62, {"g": .07 * g, "lo": 1400, "hi": 7000, "v": [[0, 1], [1, .1]]}]])
    into(.45, 1.0); T.append(["buzz", 1.12, 1.36, {"g": .19}]); outof(2.15, 2.55); T.append(["rub", 2.5, 3.1, {"g": .018, "lo": 500, "hi": 2600}]); into(3.05, 3.55); T.append(["buzz", 3.66, 3.90, {"g": .19}])
    T.append(["rub", 5.95, 6.95, {"g": .02, "lo": 500, "hi": 2600, "v": [[0, 0], [.5, 1], [1, 0]]}]); into(7.75, 8.75, 1.1, 12); outof(9.75, 10.35, 1.05); T.append(["rub", 10.3, 11.0, {"g": .02, "lo": 500, "hi": 2600}]); into(10.95, 11.75, 1.1, 12)
    T += [["hum", 8.82, 9.76, {"g": .035, "in": .08, "out": .06}], ["hum", 11.82, 12.9, {"g": .035, "in": .08, "out": .06}]]; outof(14.35, 14.8)
    return {"dur": 15.2, "tail": .3, "drive": 1., "tracks": T}
def stitch():
    D = 14.8; SP = [(0, 4.6), (1.7, 4.6), (2.75, .13), (9.6, .13), (11.2, .9), (12.9, 4.6), (14.8, 4.6)]; ts = [i * .001 for i in range(int(D * 1000) + 1)]; v = [keys(t, *SP) for t in ts]; n = [0.]      # the same speed curve as s_stitch.py
    for a, b in zip(v, v[1:]): n.append(n[-1] + (a + b) / 2 * .001)
    off = n[2750]; n = [x - off + math.ceil(off) + .17 for x in n]; T = [["room", 0, D, {"g": .02, "in": .3, "out": .4}], ["motor", 0, 3.0, {"g": .10, "v": [[i / 30, max(0, (v[min(len(v) - 1, i * 100)] - .13) / 4.5)] for i in range(31)], "in": .01, "out": .1}], ["motor", 10.2, D, {"g": .10, "v": [[i / 40, max(0, (v[min(len(v) - 1, int(10200 + i * 115))] - .13) / 4.5)] for i in range(41)], "in": .1, "out": .02}]]
    def at(u0):
        r = []; m = math.floor(n[0] - u0)
        for i in range(1, len(n)):
            k = math.floor(n[i] - u0)
            if k != m: r.append((ts[i], v[i])); m = k
        return r
    for t, q in at(.56): f = min(1, q / 3); T += [["thock", round(t, 3), {"g": .30 + .16 * f, "f": 150 + 40 * f}], ["tick", round(t + .004, 3), {"g": .05 + .15 * f}]]
    for t, q in at(.06): f = min(1, q / 3); T += [["thock", round(t, 3), {"g": .16 + .14 * f, "f": 230}], ["ring", round(t, 3), {"g": .03 + .05 * f, "f": 2600}]]
    for t, q in at(.31):
        if q < 1.5: T += [["pluck", round(t, 3), {"g": .42, "f": 180}], ["rub", round(t, 3), round(t + .5, 3), {"g": .10, "lo": 400, "hi": 2600}], ["thud", round(t, 3), {"g": .16, "lp": 600}]]
        else: T.append(["pluck", round(t, 3), {"g": .16, "f": 240}])
    for t, q in at(.02):
        if q > 1.5: T.append(["snap", round(t, 3), {"g": .12, "f": 520}])
    T += [["rub", 6.62, 8.45, {"g": .07, "lo": 900, "hi": 5200, "v": [[0, 0], [.1, .6], [.6, 1], [1, .3]]}], ["ring", 6.66, {"g": .16, "f": 2900}], ["snap", 8.30, {"g": .22, "f": 700}], ["rub", 8.45, 9.05, {"g": .10, "lo": 600, "hi": 4200, "v": [[0, .3], [.8, 1], [1, 0]]}], ["pluck", 9.06, {"g": .5, "f": 330}], ["rub", 9.15, 10.6, {"g": .05, "lo": 300, "hi": 1800}]]
    return {"dur": D, "tail": .3, "drive": 1., "tracks": T}
def lock():
    sys.path.insert(0, HERE); import s_lock as K; D = 15.; T = [["room", 0, D, {"g": .02, "in": .3, "out": .4}]]; H = [[], [], [], [], []]; ts = [1.62 + i * .002 for i in range(int((9.3 - 1.62) / .002))]
    for t in ts:
        k, o, _ = K.state(t); [H[i].append(h) for i, h in enumerate(K.lift(k, o))]
    for i in range(5):                                             # a pin drops off a tooth into the next cut
        last = -1.
        for j in range(2, len(ts) - 20):
            if H[i][j] > H[i][j - 1] + 1e-5 and H[i][j + 1] <= H[i][j] + 1e-5: pk = H[i][j]
            if H[i][j - 1] > H[i][j] + 1e-4 and H[i][j + 1] >= H[i][j] - 1e-4 and ts[j] - last > .06: last = ts[j]; T.append(["tooth", round(ts[j], 3), {"g": round(.42 * R.uniform(.75, 1.1), 3), "s": R.uniform(.62, .74), "pan": round(-.25 + .1 * i, 2), "room": .14}])
    for a, b in ((1.5, 3.7), (5.45, 6.2), (6.9, 9.1)): T.append(["rub", a, b, {"g": .055, "lo": 1200, "hi": 6500, "v": [[0, .3], [.5, 1], [1, .2]]}])
    T += [["ring", 1.5, {"g": .12, "f": 2700}], ["thock", 3.74, {"g": .30, "f": 300}], ["ring", 3.75, {"g": .14, "f": 2300}], ["ring", 6.88, {"g": .10, "f": 2700}], ["thock", 9.14, {"g": .34, "f": 290}], ["ring", 9.15, {"g": .15, "f": 2400}]]
    for i in range(5): t = 4.0 + .13 + i * .26; T += [["thock", round(t, 3), {"g": .34 * (1 - .12 * abs(i - 2)), "f": 340}], ["tick", round(t, 3), {"g": .16}]]           # it will not turn
    T += [["rub", 9.8, 11.0, {"g": .07, "lo": 700, "hi": 3800, "v": [[0, 0], [.4, 1], [1, .3]]}], ["snap", 10.0, {"g": .16, "f": 900}], ["rub", 11.68, 12.35, {"g": .07, "lo": 700, "hi": 3800}], ["thunk", 12.38, {"g": .5}], ["thock", 12.38, {"g": .5, "f": 150}], ["ring", 12.40, {"g": .16, "f": 1500}], ["file", 12.85, "sfx/creak1.ogg", {"g": .26, "len": 1.9}]]
    return {"dur": D, "tail": .35, "drive": 1., "tracks": T}
def flap():
    sys.path.insert(0, HERE); import s_flap as K; P, fl = K.plan(); T = [["room", 0, 12., {"g": .02, "in": .3, "out": .4}]]
    for (r, c), L in P.items():
        for t, a, b in L: T.append(["flapk", round(t + fl * .92, 4), {"g": round(.085 * R.uniform(.55, 1.2), 3), "f": round(R.uniform(430, 760)), "pan": round((c - 5) * .07, 2), "room": .2}])
    return {"dur": 12., "tail": .4, "drive": 1.3, "tracks": T}
if __name__ == "__main__":
    n = sys.argv[1]; json.dump(globals()[n](), open(os.path.join(HERE, "..", "data", n + "-sound.json"), "w")); print(n, "ok")
