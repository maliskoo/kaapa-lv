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
Q = "sfx/real/"                       # recordings of the real thing (LICENSE.txt); levels are written out, nothing is turned up afterwards
def ride(f, a, b, src, r, **k):
    """a recording that follows the speed of a movement f(t)"""
    n = 28; h = (b - a) / n; v = [abs(f(a + h * (i + .5)) - f(a + h * (i - .5))) / h for i in range(n + 1)]; m = max(v) or 1; return ["grain", a, b, Q + src + ".ogg", {"r": r, "v": [[i / n, round(min(1, (x / m) ** .7), 3)] for i, x in enumerate(v)], "in": .03, "out": .05, **k}]
def hit(t, name, g, **k): return ["file", round(t, 3), Q + name + ".ogg" if "/" not in name else name + ".ogg", {"g": g, **k}]
def zipper():
    T = [["room", 0, 15., {"g": .010, "in": .4, "out": .5}]]
    T.append(ride(lambda t: keys(t, (-.3, -17.), (2.8, 8.)), 0, 2.8, "zip", .040, lp=7000)); T.append(ride(lambda t: keys(t - 2.8, (0, 8.), (1., 8.), (3.8, 12.6)), 3.8, 6.6, "zip-slow", .034, rate=.86, lp=6000))
    T.append(ride(lambda t: keys(t - 6.6, (0, 12.), (3.2, 15.2)), 6.62, 9.8, "zip-slow", .036, rate=.74, lp=5200)); T.append(ride(lambda t: keys(t - 9.8, (0, 15.), (.25, 15.), (2.1, 3.)), 10.0, 11.9, "zip", .032, lp=7000)); T.append(ride(lambda t: keys(t - 11.9, (0, -14.), (1.15, 4.)), 11.9, 13.05, "zip", .042, lp=7500))
    T += [hit(2.95, "sfx/metalClick", .035, lp=5000), hit(13.25, "sfx/metalClick", .06, lp=6000), hit(0, "sfx/cloth2", .05, lp=4000), hit(11.88, "sfx/cloth1", .06, lp=4000)]
    return {"dur": 15., "tail": .25, "drive": 1., "abs": True, "gain": 2.2, "tracks": T}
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
def clip(t, n, r, a, d, lp, hp=140, **k):
    """a piece of a recording at a written level: from second a, d seconds long"""
    return ["file", round(t, 3), Q + n + ".ogg", {"g": 1, "r": r, "from": a, "len": d, "hp": hp, "lp": lp, "in": .012, "out": min(.14, d * .4), **k}]
def rustle(a, b, r, v=((0, 0), (.4, 1), (1, 0)), lp=3000): return ["grain", a, b, Q + "cloth-slide.ogg", {"r": r, "hp": 220, "lp": lp, "in": .05, "out": .08, "v": [list(x) for x in v]}]
def wash():
    # wool, the dial's detents, the drum with its slosh, a small dog breathing; recordings only
    c = rustle; T = [["room", 0, 13.2, {"g": .007, "in": .4, "out": .5}]]
    T += [c(.0, .45, .016), c(.75, 1.15, .010), c(1.4, 2.2, .010, [(i / 12, abs(math.sin(i / 12 * .8 * 3.4 * 2))) for i in range(13)])]
    for i, a in enumerate((2.93, 3.05, 3.15, 3.27)): T.append(clip(a, "dial-click", .030 - .002 * i, 0 if i % 2 else .24, .16, 6500))
    T += [c(2.45, 2.75, .010), c(3.5, 3.85, .010), ["grain", 3.86, 5.74, Q + "washer.ogg", {"r": .034, "hp": 45, "lp": 3600, "size": .5, "in": .06, "out": .10, "v": [[0, .35], [.3, .8], [.8, 1], [1, .9]]}]]
    T += [c(5.7, 6.1, .013), c(6.56, 6.92, .022, ((0, 0), (.5, 1), (.8, .5), (1, 0)), 3600), c(6.96, 7.38, .024, ((0, 0), (.5, 1), (.8, .5), (1, 0)), 3600), c(7.8, 8.2, .008), c(8.36, 9.0, .015)]
    T += [["grain", 8.40, 10.22, Q + "dog-pant.ogg", {"r": .010, "hp": 160, "lp": 4200, "size": .7, "in": .25, "out": .05, "v": [[0, .4], [.35, .15], [.7, .2], [.75, 1], [1, 1]]}], ["grain", 10.26, 13.0, Q + "dog-pant.ogg", {"r": .016, "hp": 160, "lp": 4600, "size": 1.2, "in": .05, "out": .3, "v": [[0, 1], [1, .8]]}]]
    n = 40; T.append(c(10.4, 13.0, .013, [(i / n, abs(math.cos(i / n * 2.6 * 2 * math.pi * 1.5)) * min(1, (n - i) / 6)) for i in range(n + 1)]))
    for i in range(7): T.append(hit(9.70 + i * .242 if i < 3 else 10.30 + (i - 3) * .42, "sfx/cloth3", .010, lp=1400))          # the tail on the floor
    # what a man and a small dog would really let out, no words: a start at the tiny jumper, a sigh, one bark, a chuckle
    T += [clip(5.98, "man-gasp", .026, 0, .44, 6500), clip(7.50, "man-sigh", .013, 0, 1.15, 5000), clip(9.72, "dog-bark", .030, 0, .55, 6000), clip(10.95, "man-laugh", .024, 0, 1.45, 5500)]
    return {"dur": 13.2, "tail": .3, "drive": 1., "abs": True, "gain": 1.8, "tracks": T}
def parcel():
    # a big empty box, packing paper, a cat; recordings only
    c = rustle; T = [["room", 0, 13.2, {"g": .007, "in": .4, "out": .5}]]
    T += [clip(.20, "box-thump", .036, 0, .60, 1800, 35), clip(.21, "box-rustle", .016, 0, .5, 5000), c(.55, 1.2, .012, [(i / 16, abs(math.sin(i / 16 * .65 * 2 * math.pi * 2.6))) for i in range(17)])]
    T += [hit(.62 + i * .192, "sfx/cloth1", .018, lp=2600) for i in range(4)] + [clip(1.32, "box-rustle", .020, .02, .46, 5200), clip(1.66, "box-rustle", .020, .16, .46, 4800), clip(1.74, "box-knock", .020, 0, .35, 1500, 45), clip(2.08, "box-knock", .017, 0, .35, 1300, 45)]
    T += [["grain", 2.42, 4.94, Q + "paper-crumple.ogg", {"r": .020, "hp": 200, "lp": 5200, "size": .5, "in": .05, "out": .06, "v": [[0, .3], [.15, 1], [.4, .6], [.6, 1], [.8, .55], [1, .8]]}]] + [clip(2.62 + i * .42, "box-knock", .020 + .004 * (i % 2), 0, .4, 1100, 45) for i in range(6)]
    T += [["grain", 4.98, 5.75, Q + "paper-crumple.ogg", {"r": .020, "hp": 200, "lp": 5200, "size": .4, "in": .03, "out": .2, "v": [[0, 1], [.4, .5], [1, .1]]}], c(6.7, 7.0, .008), ["grain", 5.8, 7.4, Q + "cloth-slide.ogg", {"r": .008, "hp": 300, "lp": 2400, "in": .2, "out": .3}]]
    T += [["grain", 8.0, 8.76, Q + "cloth-slide.ogg", {"r": .009, "hp": 700, "lp": 5200, "in": .06, "out": .08}], clip(8.74, "pen-down", .012, 0, .16, 3200)]
    T += [c(9.75, 10.1, .010), clip(9.95, "box-rustle", .014, .1, .5, 4200), clip(10.62, "box-knock", .013, 0, .3, 1500, 45), clip(10.80, "box-knock", .013, 0, .3, 1400, 45), ["grain", 10.7, 13.05, Q + "purr.ogg", {"r": .026, "hp": 45, "lp": 2600, "size": 1.3, "in": .5, "out": .35, "v": [[0, .5], [.3, 1], [1, .9]]}]]
    # a small gasp as she tips in, a sigh over the one tiny lipstick, the cat says hello, she giggles
    T += [clip(1.98, "woman-gasp", .030, 0, .36, 7000), clip(6.18, "woman-sigh", .015, 0, 1.0, 6000), clip(10.42, "cat-trill", .026, 0, .82, 6000), clip(11.55, "woman-giggle", .028, 0, .52, 7000)]
    return {"dur": 13.2, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def pen():
    # one real spring click taken apart: down, then up; slowed down by keeping the clicks and letting the slide run long
    import s_pen as P
    T = [["room", 0, 14.4, {"g": .008, "in": .3, "out": .5}]]
    for t in P.FAST: T += [clip(t + .075, "pen-down", .024, 0, .20, 7000), clip(t + .205, "pen-up", .026, 0, .22, 7000)]
    for a, b, c_, d in P.SLOWP: T += [["grain", a + .1, b, Q + "usb-in.ogg", {"r": .006, "hp": 900, "lp": 4200, "size": .06, "in": .1, "out": .08}]]
    T += [clip(4.86, "pen-down", .024, 0, .20, 5200), clip(6.16, "pen-up", .024, 0, .22, 5000), clip(7.93, "pen-down", .024, 0, .20, 5200), clip(9.36, "pen-up", .030, 0, .24, 6000), rustle(2.4, 3.4, .012, lp=2600)]
    th = lambda t: keys(t, (11.6, .035), (11.9, .06), (14.1, .97), (14.4, .985)); n = 60; pos = lambda s: (-9.5 + 17. * s - 1.55 * math.sin(s * 28.9), -1.75 * math.cos(s * 28.9)); v = [math.dist(pos(th(11.62 + 2.7 * i / n + .02)), pos(th(11.62 + 2.7 * i / n - .02))) / .04 for i in range(n + 1)]; m = max(v)
    T.append(["grain", 11.62, 14.32, Q + "paper-stroke.ogg", {"r": .018, "hp": 350, "lp": 6500, "size": .12, "in": .05, "out": .08, "v": [[i / n, round((x / m) ** .8, 3)] for i, x in enumerate(v)]}])
    return {"dur": 14.4, "tail": .3, "drive": 1., "abs": True, "gain": 2.0, "tracks": T}
def tube():
    # a bathroom: thin plastic, scissors, wet cream, a dressing gown; recordings only
    c = lambda a, b, r, v=((0, 0), (.4, 1), (1, 0)): ["grain", a, b, Q + "cloth-slide.ogg", {"r": r, "hp": 220, "lp": 3000, "in": .05, "out": .08, "v": [list(x) for x in v]}]
    f = lambda t, n, r, a, d, lp, **k: ["file", round(t, 3), Q + n + ".ogg", {"g": 1, "r": r, "from": a, "len": d, "hp": 160, "lp": lp, "in": .012, "out": min(.12, d * .4), **k}]
    T = [["room", 0, 13.2, {"g": .007, "in": .4, "out": .5}]]
    T += [f(.44, "plastic-squeeze", .017, .18, .40, 4200), f(1.17, "plastic-squeeze", .021, .98, .30, 4400), f(1.90, "plastic-squeeze", .025, .12, .46, 4600), f(1.02, "plastic-squeeze", .006, 2.30, .25, 3200), f(1.78, "plastic-squeeze", .006, 2.36, .20, 3200), f(2.42, "plastic-squeeze", .008, 2.30, .26, 3400)]
    n = 24; T.append(c(2.52, 3.08, .022, [(i / n, abs(math.cos(i / n * .56 * 2 * math.pi * 3.4))) for i in range(n + 1)]))
    T += [c(3.46, 4.05, .014), c(4.72, 5.15, .015), c(6.0, 6.4, .010), f(6.46, "scissors-snip", .030, 0, .56, 7000), f(7.00, "scissors-snip", .034, 0, .60, 7000), f(7.93, "plastic-squeeze", .010, 3.13, .22, 3600), c(8.35, 8.95, .012)]
    T += [f(8.98, "squish", .022, .10, .30, 2600), f(9.32, "squish", .016, .42, .34, 2400), c(9.6, 9.95, .009), c(10.02, 10.34, .010), f(10.35, "squish", .013, .14, .11, 2200), c(10.5, 10.8, .008), f(10.83, "squish", .013, .40, .12, 2200), f(11.19, "squish", .010, .14, .10, 2200)]
    n = 30; T.append(c(11.45, 12.6, .015, [(i / n, (.35 + .65 * abs(math.sin(i / n * 1.15 * 2 * math.pi * 1.25))) * min(1, (n - i) / 5, i / 3)) for i in range(n + 1)])); T.append(c(12.62, 13.0, .009))
    return {"dur": 13.2, "tail": .3, "drive": 1., "abs": True, "gain": 1.95, "tracks": T}
def bench():
    # a snowy evening: wind, boots in snow, coats; recordings only
    c = lambda a, b, r, v=((0, 0), (.4, 1), (1, 0)): ["grain", a, b, Q + "cloth-slide.ogg", {"r": r, "hp": 220, "lp": 3200, "in": .05, "out": .08, "v": [list(x) for x in v]}]
    T = [["room", 0, 12.8, {"g": .008, "in": .4, "out": .5}], ["grain", 0, 12.8, Q + "wind-winter.ogg", {"r": .026, "lp": 1600, "size": .9, "in": .6, "out": .7, "v": [[0, .8], [.3, 1], [.6, .75], [.85, 1], [1, .8]]}]]
    T += [hit(2 * math.pi * k / 7.5 - .03, "snow-step", .085, lp=3800) for k in (1, 2)] + [hit(3.38, "snow-step", .07, lp=3200), c(1.9, 2.6, .020), c(2.9, 3.4, .016)]
    T += [c(3.75 + k * .6, 4.15 + k * .6, .010) for k in range(3)] + [c(6.1, 6.9, .024), c(7.45, 7.95, .018), c(8.55, 9.1, .016), c(9.7, 10.2, .012), c(11.15, 11.7, .014), hit(6.62, "sip", .045, lp=4600), hit(11.68, "sip", .045, lp=4600)]
    return {"dur": 12.8, "tail": .4, "drive": 1., "abs": True, "gain": 2.2, "tracks": T}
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
    T = [["room", 0, 14.4, {"g": .010, "in": .4, "out": .5}]]
    for a, b in ((.35, 1.75), (12.7, 13.8)): T.append(["grain", a, b, Q + "cloth-slide.ogg", {"r": .020, "hp": 500, "lp": 4200, "v": [[0, 0], [.15, 1], [.32, .15], [.48, 1], [.64, .15], [.8, 1], [1, 0]]}])       # three twists of the cap
    T += [hit(1.76, "sfx/click_003", .05, lp=4000), hit(6.0, "sfx/handleSmallLeather", .07, lp=3500), hit(6.68, "sfx/metalLatch", .10, lp=4500)]
    T += [["grain", 6.66, 9.74, Q + "air.ogg", {"r": .040, "hp": 300, "lp": 6500, "in": .03, "out": .06, "size": .16, "v": [[0, .3], [.04, 1], [.3, .8], [1, .7]]}], ["grain", 9.70, 10.34, Q + "air.ogg", {"r": .034, "hp": 500, "lp": 7500, "in": .02, "out": .05, "v": [[0, .8], [.6, 1], [.85, .6], [1, 0]]}], hit(10.31, "sfx/metalClick", .07, lp=6000), hit(10.45, "sfx/handleSmallLeather", .05, lp=3500), hit(13.80, "sfx/click_003", .05, lp=3500)]
    return {"dur": 14.4, "tail": .25, "drive": 1., "abs": True, "gain": 1.7, "tracks": T}
def velcro():
    T = [["room", 0, 13.6, {"g": .010, "in": .4, "out": .5}], hit(.1, "sfx/cloth1", .05, lp=4000), ["grain", 1.2, 2.75, Q + "velcro-soft.ogg", {"r": .016, "lp": 3600, "rate": .8, "v": [[0, 0], [.55, .5], [.85, 1], [1, 0]]}], hit(2.4, "sfx/cloth4", .07, lp=2500)]
    T += [["grain", 6.75, 11.05, Q + "velcro-long.ogg", {"r": .050, "hp": 120, "lp": 6500, "rate": .86, "size": .12, "in": .05, "out": .06, "v": [[0, .05], [.08, .5], [.2, .95], [.5, .85], [.8, 1.], [.96, .8], [1, 0]]}], hit(11.0, "sfx/cloth2", .07, lp=4000)]
    return {"dur": 13.6, "tail": .25, "drive": 1., "abs": True, "gain": 1.7, "tracks": T}
def usbc():
    T = [["room", 0, 15.2, {"g": .010, "in": .4, "out": .5}]]
    def into(a, b, g=.15): m = a + (b - a) * .46; T.append(["grain", round(m, 3), b, Q + "cloth-slide.ogg", {"r": .012, "hp": 900, "lp": 7000, "in": .04, "out": .03}]); T.append(hit(b - .10, "usb-in", g))
    def outof(a, b, g=.10): T.append(hit(a + .04, "usb-in", g, rate=1.18, lp=6000)); T.append(["grain", a + .12, a + (b - a) * .62, Q + "cloth-slide.ogg", {"r": .010, "hp": 900, "lp": 7000}])
    into(.45, 1.0); T.append(["buzz", 1.12, 1.36, {"g": .040}]); outof(2.15, 2.55); into(3.05, 3.55); T.append(["buzz", 3.66, 3.90, {"g": .040}]); into(7.75, 8.75, .16); outof(9.75, 10.35); into(10.95, 11.75, .16); outof(14.35, 14.8)
    for a, b in ((2.5, 3.1), (5.95, 6.95), (10.3, 11.0)): T.append(["grain", a, b, Q + "cloth-slide.ogg", {"r": .007, "hp": 300, "lp": 2600, "v": [[0, 0], [.5, 1], [1, 0]]}])
    return {"dur": 15.2, "tail": .22, "drive": 1., "abs": True, "gain": 2.0, "tracks": T}
def stitch():
    # a sewing machine recorded while it stops and starts; in between only thread and cloth
    T = [["room", 0, 14.8, {"g": .010, "in": .4, "out": .5}], ["file", 0, Q + "sew-stop.ogg", {"g": 1, "r": .050, "lp": 6500, "len": 2.85, "in": .05, "out": .5}], ["file", 10.75, Q + "sew-start.ogg", {"g": 1, "r": .050, "lp": 6500, "len": 4.05, "in": .35, "out": .3, "v": [[0, .25], [.25, .5], [.55, 1], [1, 1]]}]]
    T += [["grain", 4.05, 5.6, Q + "cloth-slide.ogg", {"r": .020, "hp": 200, "lp": 2800, "v": [[0, 0], [.12, 1], [.4, .5], [1, .1]]}], hit(4.12, "sfx/cloth4", .07, lp=2600), ["grain", 6.62, 8.5, Q + "cloth-slide.ogg", {"r": .016, "hp": 500, "lp": 4200, "v": [[0, 0], [.2, .7], [.6, 1], [1, .2]]}], hit(6.64, "sfx/metalClick", .022, lp=4500), ["grain", 8.45, 9.1, Q + "cloth-slide.ogg", {"r": .022, "hp": 400, "lp": 3600, "v": [[0, .3], [.8, 1], [1, 0]]}], hit(9.0, "sfx/cloth3", .06, lp=3000), ["grain", 9.6, 10.8, Q + "jacket.ogg", {"r": .010, "lp": 2400}]]
    return {"dur": 14.8, "tail": .22, "drive": 1., "abs": True, "gain": 0.75, "tracks": T}
def lock():
    # a key in a front door lock, recorded
    T = [["room", 0, 15., {"g": .010, "in": .4, "out": .5}]]
    for a, b, r in ((1.5, 3.75, .030), (5.40, 6.25, .024), (6.9, 9.15, .030)): T.append(["grain", a, b, Q + "key-teeth.ogg", {"r": r, "lp": 7500, "size": .14, "in": .08, "out": .06, "v": [[0, .4], [.3, .8], [.9, 1], [1, .5]]}])
    T += [hit(1.42, "key-in", .10, lp=6500), hit(3.72, "key-turn2", .10, len=.22, lp=6000), hit(4.08, "lock-rattle", .16, lp=5000), hit(4.72, "lock-rattle", .12, rate=.94, lp=5000), hit(6.82, "key-in", .09, lp=6500), hit(9.12, "key-turn2", .11, len=.22, lp=6000), hit(9.95, "key-turn", .16, lp=6500), hit(12.28, "bolt", .24, lp=7000), hit(12.72, "sfx/doorOpen_1", .10, lp=5000)]
    return {"dur": 15., "tail": .3, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def flap():
    # single cards flicked by hand, one for every leaf that lands
    sys.path.insert(0, HERE); import s_flap as K; P, fl = K.plan(); T = [["room", 0, 12., {"g": .010, "in": .3, "out": .4}]]
    for (r, c), L in P.items():
        for t, a, b in L: T.append(hit(t + fl * .92 - .028, f"card{R.randint(1, 7)}", round(.018 * R.uniform(.5, 1.25), 4), rate=round(R.uniform(1.0, 1.35), 2), lp=6500, pan=round((c - 5) * .07, 2), room=.18))
    return {"dur": 12., "tail": .35, "drive": 1., "abs": True, "gain": 3.4, "tracks": T}
def escalator():
    T = [["room", 0, 14., {"g": .010, "in": .2, "out": .3}], ["file", 0, Q + "escalator.ogg", {"g": 1, "r": .022, "lp": 3800, "len": 13.4, "in": .3, "out": .8, "v": [[0, .5], [.2, .5], [.38, 1], [.9, 1], [1, .5]]}], ["grain", 0, 14., Q + "escalator.ogg", {"r": .012, "lp": 1800, "size": .30, "in": .2, "out": .2, "v": [[0, .5], [.25, .6], [.4, 1], [.9, 1], [1, .5]]}]]
    T += [hit(.24, "bag", .13, lp=6500, len=.35), hit(5.05, "bag", .10, lp=5500, out=.2)]
    return {"dur": 14., "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def coin():
    # coin lock of a shopping trolley: tray, coin, latch, chain
    sl = lambda a, b, r, v: ["grain", a, b, Q + "cloth-slide.ogg", {"r": r, "hp": 700, "lp": 5200, "in": .04, "out": .05, "v": v}]
    kx = lambda t: keys(t, (5.4, -50.), (6.3, -118.), (7.0, -118.), (8.6, -42.), (9.25, -26.5))
    T = [["room", 0, 13.2, {"g": .010, "in": .4, "out": .5}], sl(.5, 1.65, .014, [[0, 0], [.45, 1], [1, .2]]), sl(2.6, 4.5, .018, [[0, 0], [.4, 1], [1, .1]]), sl(9.3, 10.6, .016, [[0, .1], [.5, 1], [1, .1]]), sl(11.05, 11.75, .016, [[0, .3], [.5, 1], [1, 0]])]
    T += [hit(1.60, "coin-in", .11, lp=6500), hit(3.08, "sfx/metalClick", .06, lp=5000), hit(3.42, "sfx/metalLatch", .10, lp=5000), hit(4.60, "sfx/metalLatch", .15, lp=6000), hit(4.92, "chain-drop", .07, lp=6000)]
    T += [ride(kx, 5.45, 6.45, "chain-soft", .020, lp=7000), ride(kx, 7.05, 9.2, "chain-soft", .018, lp=7000), hit(6.28, "chain-drop", .05, rate=.92, lp=5000)]
    T += [hit(9.20, "key-in", .09, lp=6000), hit(10.10, "sfx/metalClick", .05, lp=5000), hit(10.92, "sfx/metalLatch", .17, rate=.95, lp=6000), hit(11.70, "coin-out", .09, lp=7000)]
    return {"dur": 13.2, "tail": .3, "drive": 1., "abs": True, "gain": 3.0, "tracks": T}
def snap():
    # snap button: closed, opened slowly, closed, twice quickly, opened; the clicks are one small metal switch recorded close
    sl = lambda a, b, r, v: ["grain", a, b, Q + "cloth-slide.ogg", {"r": r, "hp": 500, "lp": 4600, "in": .04, "out": .06, "v": v}]
    T = [["room", 0, 12.4, {"g": .010, "in": .4, "out": .5}], sl(.2, 1.02, .027, [[0, 0], [.4, 1], [1, .3]]), sl(1.5, 2.6, .022, [[0, 0], [.4, 1], [1, 0]]), sl(3.5, 5.0, .014, [[0, 0], [.8, 1], [1, .6]]), sl(5.08, 5.6, .027, [[0, 1], [1, 0]]), sl(6.05, 7.7, .017, [[0, 0], [.3, 1], [1, .5]]), sl(8.74, 9.12, .024, [[0, 1], [1, .3]]), sl(9.8, 10.75, .022, [[0, 0], [.5, 1], [1, 0]]), sl(11.64, 12.3, .027, [[0, 1], [.7, .7], [1, 0]])]
    for t, n, g in ((1.045, "snap-in", .11), (5.055, "snap-out", .10), (7.765, "snap-in", .12), (8.70, "snap-out", .10), (9.17, "snap-in2", .07), (11.60, "snap-out", .10)): T.append(hit(t, n, g, lp=9000)); T.append(hit(t + .012, "sfx/handleSmallLeather", .035, lp=1800))
    return {"dur": 12.4, "tail": .3, "drive": 1., "abs": True, "gain": 3.0, "tracks": T}
def ice():
    # studded tyre on ice: near and bright on top, dull and close from under the ice, one stud breaking in, rolling off
    g = lambda a, b, n, r, v, **k: ["grain", a, b, Q + n + ".ogg", {"r": r, "in": .05, "out": .08, "v": v, **k}]
    T = [["room", 0, 13.6, {"g": .010, "in": .4, "out": .5}], ["wind", 0, 13.6, {"g": .010, "in": .6, "out": .6}]]
    T += [g(.0, 2.9, "ice-crunch", .020, [[0, .25], [.7, .8], [1, 1]], size=.30, lp=5200), g(.0, 2.9, "ice-ticks", .022, [[0, .2], [.7, .8], [1, 1]], size=.42, lp=9000)]
    T += [g(2.9, 7.7, "ice-crunch", .024, [[0, .5], [.3, 1], [.7, 1], [1, .4]], size=.34, lp=1500), g(2.9, 7.7, "ice-ticks", .024, [[0, .4], [.3, 1], [.7, 1], [1, .3]], size=.46, lp=4200)]
    T += [g(7.75, 8.75, "ice-crunch", .012, [[0, .2], [.6, 1], [1, .2]], size=.3, lp=3500), hit(8.27, "ice-crack", .105, lp=9000), hit(8.36, "ice-split", .042, lp=6500), g(8.6, 10.7, "ice-crunch", .007, [[0, .6], [.5, .4], [1, .7]], size=.36, lp=1600), hit(10.98, "ice-split", .030, rate=1.1, lp=5000), g(10.8, 11.7, "ice-ticks", .008, [[0, .3], [.4, 1], [1, .6]], size=.4, lp=7000)]
    T += [g(11.7, 13.55, "ice-crunch", .019, [[0, 1], [1, .25]], size=.30, lp=5000), g(11.7, 13.55, "ice-ticks", .022, [[0, 1], [1, .3]], size=.42, lp=9000)]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 2.9, "tracks": T}
def sequin():
    # ball over sequins: a fine dry rustle of thin foil and a soft roll under it
    g = lambda a, b, n, r, v, **k: ["grain", a, b, Q + n + ".ogg", {"r": r, "in": .06, "out": .10, "v": v, **k}]
    T = [["room", 0, 12.6, {"g": .010, "in": .4, "out": .5}]]
    T += [g(.0, 4.4, "sequins", .030, [[0, .1], [.12, .8], [.5, 1], [.85, .8], [1, .25]], size=.2, lp=9500), g(.0, 4.4, "cloth-slide", .012, [[0, .2], [.4, 1], [1, .3]], size=.3, lp=1600)]
    T += [g(4.4, 8.6, "sequins", .022, [[0, .3], [.3, 1], [.8, .9], [1, .4]], size=.16, rate=.72, lp=6500), g(4.4, 8.6, "cloth-slide", .014, [[0, .4], [.5, 1], [1, .4]], size=.36, rate=.7, lp=1200)]
    T += [g(8.6, 12.55, "sequins", .030, [[0, .3], [.15, .8], [.5, 1], [.88, .8], [1, .1]], size=.2, rate=1.06, lp=9500), g(8.6, 12.55, "cloth-slide", .012, [[0, .3], [.5, 1], [1, .1]], size=.3, lp=1600)]
    return {"dur": 12.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def tilt():
    # phone turned in the hand; inside: a lid, a thin metal plate sliding on its springs; the phone turned back
    sl = lambda a, b, r, v, **k: ["grain", a, b, Q + "jacket.ogg", {"r": r, "hp": 150, "lp": 3000, "in": .08, "out": .15, "v": v, **k}]
    T = [["room", 0, 14., {"g": .010, "in": .4, "out": .5}], sl(.45, 1.6, .030, [[0, 0], [.5, 1], [1, 0]]), hit(.60, "sfx/handleSmallLeather", .05, lp=2200), hit(1.42, "sfx/handleSmallLeather", .035, rate=.85, lp=2000)]
    T += [["grain", 1.7, 5.0, Q + "cloth-slide.ogg", {"r": .010, "lp": 900, "in": .5, "out": .7, "v": [[0, .3], [.35, 1], [1, .2]]}], hit(2.78, "sfx/metalClick", .030, lp=4200), ["grain", 2.8, 3.7, Q + "key-teeth.ogg", {"r": .010, "lp": 5000, "in": .05, "out": .3, "v": [[0, 1], [1, .2]]}]]
    T += [ride(lambda t: keys(t, (6.35, 0.), (7.35, 1.)), 6.30, 7.40, "zip-slow", .016, rate=.7, lp=3600), hit(7.33, "snap-in2", .045, rate=.9, lp=5200), hit(7.52, "snap-in2", .014, rate=1.05, lp=4200)]
    T += [sl(11.95, 13.1, .030, [[0, 0], [.5, 1], [1, 0]]), hit(12.10, "sfx/handleSmallLeather", .05, lp=2200), hit(12.92, "sfx/handleSmallLeather", .035, rate=.85, lp=2000)]
    return {"dur": 14., "tail": .3, "drive": 1., "abs": True, "gain": 5.2, "tracks": T}
def lipstick():
    # cap pulled off, a plastic screw turning softly, metal sleeves sliding, one stroke of something waxy on paper
    rise = lambda t: keys(t, (1.55, 0.), (3.15, 1.), (4.75, 1.), (6.0, .0), (6.25, 0.), (8.7, 1.))
    sl = lambda a, b, r, v, **k: ["grain", a, b, Q + "cloth-slide.ogg", {"r": r, "hp": 300, "lp": 4200, "in": .05, "out": .1, "v": v, **k}]
    T = [["room", 0, 13.6, {"g": .010, "in": .4, "out": .5}], sl(.45, .95, .024, [[0, .3], [.6, 1], [1, 0]]), hit(.80, "snap-out", .05, rate=.72, lp=3600), hit(.81, "sfx/handleSmallLeather", .04, rate=.9, lp=1800)]
    for a, b in ((1.55, 3.15), (4.75, 6.0), (6.25, 8.7)): T += [ride(rise, a, b, "zip-slow", .015, rate=.55, lp=2600), ride(rise, a, b, "cloth-slide", .013, lp=2200)]
    T += [sl(3.5, 4.5, .022, [[0, 0], [.6, 1], [1, .2]], rate=.8), sl(9.0, 9.92, .022, [[0, .2], [.5, 1], [1, .4]], rate=.8), hit(9.86, "sfx/metalClick", .030, rate=.8, lp=3200)]
    T += [["grain", 10.72, 12.48, Q + "paper-stroke.ogg", {"r": .024, "size": .16, "hp": 250, "lp": 5200, "rate": .8, "in": .05, "out": .12, "v": [[0, .3], [.2, .8], [.55, 1], [.9, .7], [1, .2]]}], hit(10.70, "sfx/dropLeather", .030, lp=1400)]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 3.0, "tracks": T}
def perfume():
    # a real spray bottle, near; inside: the same press slowed down, liquid drawn up a tube, glass touching glass once
    T = [["room", 0, 13.8, {"g": .010, "in": .4, "out": .5}]]
    for a, g in ((.76, .15), (9.36, .12), (12.06, .15)): T.append(hit(a, "spray", g, lp=9000))
    T += [hit(2.12, "sfx/glass_002", .020, rate=.8, lp=4000), ["grain", 2.15, 3.3, Q + "cloth-slide.ogg", {"r": .010, "lp": 1400, "in": .1, "out": .4, "v": [[0, .3], [.3, 1], [1, .1]]}]]
    T += [["grain", 4.4, 6.35, Q + "spray.ogg", {"r": .012, "size": .22, "rate": .55, "lp": 2600, "hp": 150, "in": .3, "out": .15, "v": [[0, .2], [.6, 1], [1, .5]]}], ride(lambda t: keys(t, (4.3, 0.), (6.3, 1.)), 4.3, 6.3, "zip-slow", .008, rate=.5, lp=1800)]
    T += [hit(6.95, "sip", .030, rate=.62, lp=2200), hit(7.62, "sip", .024, rate=.55, lp=1900), ride(lambda t: keys(t, (6.7, 1.), (8.9, 0.)), 6.7, 8.9, "zip-slow", .007, rate=.46, lp=1500), hit(10.62, "sfx/glass_002", .024, rate=.82, lp=4000)]
    return {"dur": 13.8, "tail": .3, "drive": 1., "abs": True, "gain": 1.55, "tracks": T}
if __name__ == "__main__":
    n = sys.argv[1]; json.dump(globals()[n](), open(os.path.join(HERE, "..", "data", n + "-sound.json"), "w")); print(n, "ok")
