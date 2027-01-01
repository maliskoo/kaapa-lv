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
def pen():
    # one real spring click, down and up, at every press; at the end a ballpoint scribbling on paper
    import s_pen as P
    T = [["room", 0, 14.4, {"g": .008, "in": .3, "out": .5}]]
    for t in P.FAST: T += [clip(t + .075, "pen-down", .024, 0, .20, 7000), clip(t + .205, "pen-up", .026, 0, .22, 7000)]
    T += [clip(4.86, "pen-down", .024, 0, .20, 5200), clip(6.16, "pen-up", .024, 0, .22, 5000), clip(7.93, "pen-down", .024, 0, .20, 5200), clip(9.36, "pen-up", .030, 0, .24, 6000), clip(11.66, "pen-writes", .020, 0, 2.6, 10000, 150, **{"in": .06, "out": .2})]
    return {"dur": 14.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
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
def usbc():
    # a charging cable put into a phone and taken out of it, recorded once and close; between them nothing sounds
    T = [["room", 0, 15.2, {"g": .008, "in": .4, "out": .5}]]
    into = lambda b, r=.034, q=1.: T.append(clip(b - .105, "phone-plug", r, 0, .46, 12000, 90, rate=q)); outof = lambda a, r=.026, q=1.: T.append(clip(a - .06, "phone-unplug", r, 0, .38, 12000, 90, rate=q))
    into(.99); outof(2.19); into(3.54, .034, .98); into(8.73, .036, .95); outof(9.80, .026, .97); into(11.73, .036, .96); outof(14.40)
    return {"dur": 15.2, "tail": .22, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def stitch():
    # a sewing machine recorded while it stops and starts; in between only thread and cloth
    T = [["room", 0, 14.8, {"g": .010, "in": .4, "out": .5}], ["file", 0, Q + "sew-stop.ogg", {"g": 1, "r": .050, "lp": 6500, "len": 2.85, "in": .05, "out": .5}], ["file", 10.75, Q + "sew-start.ogg", {"g": 1, "r": .050, "lp": 6500, "len": 4.05, "in": .35, "out": .3, "v": [[0, .25], [.25, .5], [.55, 1], [1, 1]]}]]
    T += [["grain", 4.05, 5.6, Q + "cloth-slide.ogg", {"r": .020, "hp": 200, "lp": 2800, "v": [[0, 0], [.12, 1], [.4, .5], [1, .1]]}], hit(4.12, "sfx/cloth4", .07, lp=2600), ["grain", 6.62, 8.5, Q + "cloth-slide.ogg", {"r": .016, "hp": 500, "lp": 4200, "v": [[0, 0], [.2, .7], [.6, 1], [1, .2]]}], hit(6.64, "sfx/metalClick", .022, lp=4500), ["grain", 8.45, 9.1, Q + "cloth-slide.ogg", {"r": .022, "hp": 400, "lp": 3600, "v": [[0, .3], [.8, 1], [1, 0]]}], hit(9.0, "sfx/cloth3", .06, lp=3000), ["grain", 9.6, 10.8, Q + "jacket.ogg", {"r": .010, "lp": 2400}]]
    return {"dur": 14.8, "tail": .22, "drive": 1., "abs": True, "gain": 0.75, "tracks": T}
def flap():
    # single cards flicked by hand, one for every leaf that lands
    sys.path.insert(0, HERE); import s_flap as K; P, fl = K.plan(); T = [["room", 0, 12., {"g": .010, "in": .3, "out": .4}]]
    for (r, c), L in P.items():
        for t, a, b in L: T.append(hit(t + fl * .92 - .028, f"card{R.randint(1, 7)}", round(.018 * R.uniform(.5, 1.25), 4), rate=round(R.uniform(1.0, 1.35), 2), lp=6500, pan=round((c - 5) * .07, 2), room=.18))
    return {"dur": 12., "tail": .35, "drive": 1., "abs": True, "gain": 3.4, "tracks": T}
def snap():
    # one metal snap button, recorded while it is pulled open and pressed shut, and a spring jacket moved in the hands; nothing else
    J = lambda t, a, d, r, **k: clip(t, "jacket", r, a, d, 9000, 160, **{"in": .10, "out": .18, **k})
    T = [["room", 0, 12.4, {"g": .008, "in": .4, "out": .5}], J(.15, 1.2, .85, .0075), J(5.12, 3.1, .55, .0060), J(6.0, 4.4, 1.6, .0050), J(11.62, 6.2, .75, .0075)]
    T += [clip(1.00, "popper-close", .050, 0, .38, 12000, 90), clip(5.01, "popper-open", .050, 0, .34, 12000, 90), clip(7.71, "popper-close2", .054, 0, .35, 12000, 90), clip(8.67, "popper-open2", .042, 0, .30, 12000, 90), clip(9.12, "popper-close", .042, 0, .38, 12000, 90, rate=1.03), clip(11.57, "popper-open", .048, 0, .34, 12000, 90, rate=.98)]
    return {"dur": 12.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def tick():
    # one pocket watch: as it runs while we look at the dial, then single ticks of the same recording where the wheel stops at a ruby; at midnight fireworks heard through a window
    sys.path.insert(0, HERE); import s_tick as K; T = [["room", 0, 14.9, {"g": .006, "in": .4, "out": .5}], clip(0., "watch-run", .020, 0, 2.52, 12000, 300, **{"in": .02, "out": .02})]
    for k, t in enumerate(K.TK):
        if 2.55 < t < 14.8: g = .034 + .020 * max(0, 1 - abs(t - 7.3) / 2.6); g = .016 if t > 12.2 else g; T.append(clip(t - .014, "watch-tick" if (k + 1) % 2 else "watch-tock", g, 0, .080, 12000, 300, **{"in": .003, "out": .055}))
    T.append(clip(12.47, "fireworks-window", .017, 0, 2.40, 6500, 60, **{"in": .01, "out": .5}))
    return {"dur": 14.9, "tail": .3, "drive": 1., "abs": True, "gain": 1.3, "tracks": T}
def trio():
    # a photograph with a self-timer: the dog waits, slippers on a wooden floor, a camera, a cat that was not asked, one lick, the frame on the wall
    T = [["room", 0, 13.2, {"g": .007, "in": .4, "out": .5}], clip(.42, "dog-pant2", .016, 0, 1.12, 9000, 120, **{"in": .08, "out": .2})] + [clip(t - .05, "cam-shutter", .030, 0, .44, 11000, 120) for t in (1.60, 4.96, 9.92)]
    T += [clip(1.785, "slippers", .024, 0, 1.75, 9000, 70, **{"in": .05, "out": .15}), clip(3.50, "sweater-a", .012, 0, .75, 8000), clip(4.05, "dog-pant2", .010, 1.2, .85, 9000, 120, **{"in": .1, "out": .2}), clip(5.25, "sweater-b", .010, 0, .8, 8000), clip(5.98, "cat-annoyed", .024, 0, 1.45, 7000, 200, **{"in": .03, "out": .3}), clip(7.16, "sweater-d", .008, 0, .5, 8000)]
    T += [clip(7.85, "dog-sniff", .012, 0, 1.0, 9000), clip(9.40, "dog-lick", .020, 0, .50, 9000, 200, **{"in": .03, "out": .10}), clip(10.12, "frame-knock", .018, 0, .28, 8000, 80), clip(10.75, "man-laugh", .016, 0, 1.45, 5500, 120, **{"in": .05, "out": .3})]
    return {"dur": 13.2, "tail": .3, "drive": 1., "abs": True, "gain": 1.3, "tracks": T}
def stripe():
    # toothpaste being put on a brush, recorded close; the plastic of a tube when the rollers press it; inside only the paste, low
    P = lambda t, n, r, lp=12000: clip(t, n, r, 0, 1.2, lp, 500, **{"in": .08, "out": .12}); T = [["room", 0, 13.4, {"g": .007, "in": .4, "out": .5}], P(.12, "paste-out", .012), P(1.36, "paste-out2", .012)]
    T += [clip(3.50, "tube-press", .016, 0, .98, 6000, 150, **{"in": .05, "out": .25}), P(4.7, "paste-out2", .008, 5000), P(6.3, "paste-out", .008, 5000), P(8.0, "paste-out2", .008, 6000), P(9.80, "paste-out", .012), P(11.04, "paste-out2", .012)]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.75, "tracks": T}
def rain():
    # light rain on stretched cloth, one recording without a cut; inside the web the same rain, heard through it
    T = [["room", 0, 13.6, {"g": .006, "in": .4, "out": .5}], clip(0., "rain-umbrella", .026, 0, 5.98, 9500, 110, **{"in": .15, "out": .04}), clip(5.94, "rain-umbrella", .017, 5.94, 4.50, 3200, 90, **{"in": .04, "out": .04}), clip(10.40, "rain-umbrella", .026, 10.40, 3.2, 9500, 110, **{"in": .04, "out": .5})]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.2, "tracks": T}
def lash():
    # a cap being turned; bristles drawn once over a hand for every pass through the ring; the wet part is a cream leaving its tube; strokes of a small brush at the lashes
    B = lambda t, g, lp, d=.72, hp=300: clip(t, "bristles-once", g, 0, d, lp, hp, **{"in": .06, "out": .16}); T = [["room", 0, 13.4, {"g": .006, "in": .3, "out": .5}], clip(.06, "lipstick-twist", .020, 0, .74, 9000, 120, **{"in": .03, "out": .12})]
    T += [B(1.86, .010, 9000), clip(1.05, "paste-out", .008, 0, .9, 6500, 300, **{"in": .1, "out": .25})]
    T += [clip(3.35, "paste-out2", .007, 0, 1.2, 3000, 250, **{"in": .2, "out": .35}), clip(4.75, "paste-out", .011, 0, 1.2, 3800, 250, **{"in": .12, "out": .35}), B(5.55, .006, 4200), clip(6.05, "paste-out2", .010, 0, 1.2, 4200, 250, **{"in": .12, "out": .35}), B(7.05, .011, 8500)]
    T += [clip(9.25, "bristles-back", .010, .05, 1.36, 8500, 300, **{"in": .12, "out": .22}), clip(10.98, "bristles-back", .010, 1.32, 1.30, 8500, 300, **{"in": .12, "out": .25})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 2.0, "tracks": T}
def kettle():
    # one uncut recording of a kettle: it boils, switches itself off (the click is at 8.34 s, like in the picture) and calms down; softer while we are inside the handle
    v = [[0, .62], [.18, 1], [.32, .85], [.44, .55], [.60, .50], [.615, .62], [.70, .62], [.86, 1], [1, 1]]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.3, "tracks": [["room", 0, 13.4, {"g": .005, "in": .3, "out": .5}], clip(0., "kettle", .026, 0, 13.38, 11000, 60, **{"in": .25, "out": .7, "v": v})]}
def touch():
    # a finger stroking something smooth, a knock on a touchscreen, a wool sleeve moving; the wool finger knocks through its wool, so duller
    F = lambda t, a, d, g=.017: clip(t, "finger-strokes", g, a, d, 10000, 200, **{"in": .04, "out": .10}); K = lambda t, g, lp: clip(t - .05, "glass-tap", g, 0, .5, lp, 60, **{"in": .01, "out": .2}); W = lambda t, a, d, g=.014: clip(t, "wool-strokes", g, a, d, 7000, 100, **{"in": .10, "out": .22})
    T = [["room", 0, 14.2, {"g": .006, "in": .3, "out": .5}], K(.41, .016, 8000), F(.44, 0, .78), F(1.20, 4.68, .80), F(1.96, 1.62, .82), K(3.49, .012, 1600), W(3.50, 7.55, 1.32), K(5.22, .014, 1600), K(5.67, .010, 1600)]
    T += [K(6.72, .016, 7000), K(8.93, .013, 1300), W(8.90, 7.55, .8, .008), K(10.91, .012, 1600), W(10.92, .10, 2.55)]
    return {"dur": 14.2, "tail": .3, "drive": 1., "abs": True, "gain": 1.7, "tracks": T}
def pulse():
    # a small thing turned in the hand and laid on skin; inside the arm a recorded heart, its first sound just before every wave in the picture
    T = [["room", 0, 13.6, {"g": .006, "in": .3, "out": .5}], clip(.1, "phone-handling", .013, 0, 2.6, 9000, 120, **{"in": .12, "out": .3}), clip(2.62, "skin-rub", .010, .2, .7, 5000, 150, **{"in": .1, "out": .25}), clip(3.4, "heart", .040, 0, 6.5, 900, 28, **{"in": .06, "out": .05}), clip(9.88, "heart", .026, 6.48, 3.7, 900, 28, **{"in": .05, "out": .5})]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def sipe():
    # a car on a snowy road, passing slowly; a block of hard snow being pushed and pressed by hand, once for every squeeze in the picture
    r = lambda t, a, d, g, lp, v, **k: clip(t, "snow-roll", g, a, d, lp, 60, v=v, **k); P = lambda t, a, d, g, lp, v, **k: clip(t, "snow-press", g, a, d, lp, 90, v=v, **k)
    T = [["room", 0, 13.6, {"g": .006, "in": .3, "out": .5}], r(0., 0., 3.72, .018, 9000, [[0, .6], [.25, 1], [1, .5]], **{"in": .2, "out": .04}), P(.62, 4.35, 3.05, .015, 8000, [[0, .2], [.12, 1], [.8, .7], [1, .3]], **{"in": .12, "out": .06})]
    T += [r(3.7, 6.2, 3.0, .020, 9000, [[0, 1], [.5, .8], [.85, .15], [1, 0]], **{"in": .04, "out": .3}), P(4.75, .05, 1.9, .014, 9000, [[0, .1], [.6, 1], [1, .1]], **{"in": .15, "out": .3})]
    T += [P(7.62, .05, 1.9, .017, 9500, [[0, .1], [.45, 1], [1, .05]], **{"in": .1, "out": .3}), P(9.66, 4.5, 1.0, .013, 7000, [[0, .1], [.8, 1], [1, .6]], **{"in": .1, "out": .1}), r(10.6, 6.6, 3.0, .020, 9500, [[0, .15], [.45, 1], [1, .4]], **{"in": .15, "out": .5})]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def foam():
    # a sneaker on a hard floor: heel, then the ball of the foot, as far apart as in the picture; foam being pulled and pressed by hand, once for every squeeze of the bubbles
    v = [[0, .04], [.22, 1], [.48, .25], [.72, .85], [1, .03]]; F = lambda t, n, a, d, g, lp: clip(t, n, g, a, d, lp, 100, v=v, **{"in": .10, "out": .30})
    T = [["room", 0, 13.2, {"g": .006, "in": .3, "out": .5}], clip(.90, "step-heel", .040, 0, .145, 7000, 50, **{"in": .005, "out": .05}), clip(1.43, "step-ball", .022, 0, .55, 7000, 50, **{"in": .005, "out": .2}), F(.98, "foam-press2", .2, 1.05, .003, 3000)]
    T += [F(4.28, "foam-press", .1, 2.60, .015, 1800), F(7.05, "foam-press2", .1, 2.36, .015, 1800)]
    T += [clip(10.31, "step-heel2", .040, 0, .125, 7000, 50, **{"in": .005, "out": .05}), clip(10.82, "step-ball2", .024, 0, .6, 7000, 50, **{"in": .005, "out": .2}), F(10.38, "foam-press", .6, 1.05, .003, 3000)]
    return {"dur": 13.2, "tail": .3, "drive": 1., "abs": True, "gain": 2.2, "tracks": T}
def pleat():
    # cloth moved through the air and laid down, card put on it and folded by hand, an iron's steam, cloth again; the turn of the skirt is one whole swing of the recording
    T = [["room", 0, 13.6, {"g": .006, "in": .3, "out": .5}], clip(.0, "cloth-glide", .014, 0, 1.55, 7000, 120, **{"in": .25, "out": .08}), clip(2.10, "card-lands", .020, 0, .5, 7000, 60, **{"in": .02, "out": .15})]
    T += [clip(2.60, "card-folds", .017, 0, 2.75, 7500, 150, v=[[0, .15], [.35, 1], [.75, .9], [1, .1]], **{"in": .1, "out": .3}), clip(5.05, "steam-iron", .013, 0, 3.35, 8500, 200, **{"in": .3, "out": .9}), clip(8.15, "card-off", .013, 0, .84, 7000, 100, **{"in": .05, "out": .25}), clip(9.05, "cloth-lift", .013, 0, 1.17, 7500, 140, **{"in": .1, "out": .12})]
    T += [clip(10.32, "cloth-twirl", .022, 0, 2.12, 4500, 140, **{"in": .10, "out": .3}), clip(11.95, "cloth-settle", .010, 0, 1.6, 4500, 140, **{"in": .3, "out": .5})]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.7, "tracks": T}
def heel():
    # the air of a machine, plastic that breaks and a piece that falls, a metal rod pushed into a tube, high heels on a floor (four steps of one recording, the picture follows them)
    A = lambda t, g, d=1.4: clip(t, "press-air", g, 0, d, 7000, 200, **{"in": .03, "out": .5}); T = [["room", 0, 13.6, {"g": .006, "in": .3, "out": .5}], A(.05, .009), clip(1.07, "step-ball", .012, 0, .4, 2500, 50, **{"in": .005, "out": .2})]
    T += [clip(2.05 - .044, "plastic-snap", .075, 0, .44, 9000, 60, **{"in": .003, "out": .12}), clip(2.05 + .24, "plastic-falls", .022, 0, .95, 8000, 100, **{"in": .005, "out": .3})]
    T += [clip(4.27, "tube-slides", .012, 0, 1.11, 8000, 200, **{"in": .05, "out": .03}), clip(6.02, "frame-knock", .018, 0, .28, 7000, 80, **{"in": .004, "out": .1}), A(6.85, .008, .95), clip(7.72, "step-ball2", .012, 0, .4, 2500, 50, **{"in": .005, "out": .2}), A(8.82, .008)]
    T += [clip(9.90, "step-ball", .008, 0, .4, 3000, 60, **{"in": .005, "out": .2}), clip(11.05 - .054, "heels-walk", .055, 0, 2.33, 9000, 60, **{"in": .004, "out": .2})]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.45, "tracks": T}
def belt():
    # a tyre rolling and dropped, rubber being pulled off, rods sliding out of a tube and thin poles swung through the air, the steel band of a tape measure running back
    W = lambda t, i, g=.012: clip(t, f"pole-swish{i}", g, 0, .20, 7000, 150, **{"in": .01, "out": .05}); T = [["room", 0, 13.8, {"g": .006, "in": .3, "out": .5}], clip(0., "tyre-rolls", .022, 0, 1.7, 2200, 40, v=[[0, 1], [.5, .8], [.8, .15], [1, 0]], **{"in": .05, "out": .2})]
    T += [clip(1.78, "rubber-peels", .015, 0, 1.94, 5000, 80, **{"in": .15, "out": .2}), clip(3.95, "rod-slides", .010, 0, .93, 7000, 200, **{"in": .05, "out": .1}), W(4.30, 1), W(4.55, 3), W(4.82, 2), W(5.05, 4, .009), clip(5.62, "rod-slides2", .010, 0, .55, 7000, 200, **{"in": .05, "out": .1}), W(5.92, 4), W(6.18, 1), W(6.42, 3), W(6.68, 2, .009)]
    T += [clip(6.95, "rubber-pulls", .012, 0, .68, 5000, 80, **{"in": .08, "out": .15}), clip(9.86, "tyre-hit2", .010, 0, .6, 900, 40, **{"in": .01, "out": .3}), clip(9.95, "tape-measure", .008, 0, .75, 6500, 200, **{"in": .1, "out": .2}), clip(10.45, "rubber-peels2", .010, 0, 1.3, 4000, 80, **{"in": .15, "out": .2})]
    T += [clip(11.887 - .03, "tyre-hit", .055, 0, .6, 3000, 40, **{"in": .003, "out": .45}), clip(12.187 - .02, "tyre-hit2", .022, 0, .5, 2000, 40, **{"in": .003, "out": .3}), clip(12.487 - .02, "tyre-hit2", .010, 0, .4, 1500, 40, **{"in": .003, "out": .25}), clip(12.6, "tyre-rolls2", .020, 0, 1.2, 2200, 40, v=[[0, 0], [.4, .4], [1, 1]], **{"in": .1, "out": .4})]
    return {"dur": 13.8, "tail": .3, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def velvet():
    # a clothes brush over cloth, one stroke of the recording for every stroke in the picture; close up a hairbrush drawn slowly through a carpet; a heavy cloth moving
    T = [["room", 0, 13.6, {"g": .006, "in": .3, "out": .5}]] + [clip(t - .22, n, .020, 0, .45, 8500, 120, **{"in": .06, "out": .12}) for t, n in ((.80, "brush-coat1"), (2.20, "brush-coat2"), (3.60, "brush-coat3"))]
    v = [[0, .15], [.3, .8], [.55, 1], [.8, .7], [1, .1]]; T += [clip(5.22, "brush-pile1", .020, 0, 1.36, 5000, 90, v=v, **{"in": .15, "out": .25}), clip(7.30, "brush-pile2", .020, 0, 1.42, 5000, 90, v=v, **{"in": .15, "out": .25}), clip(9.55, "cloth-settle", .010, 0, 1.75, 3500, 140, **{"in": .4, "out": .7}), clip(11.2, "cloth-lift", .006, 0, 1.15, 3500, 140, **{"in": .3, "out": .5})]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.8, "tracks": T}
def powder():
    # fine grains poured into a metal bowl, the air of a press, a step on fine sand, salt grains sliding over each other, a make-up brush on skin
    T = [["room", 0, 13.6, {"g": .006, "in": .3, "out": .5}], clip(.0, "powder-pours", .016, 0, 3.05, 7500, 150, **{"in": .05, "out": .6}), clip(3.05, "press-air", .006, 0, 1.15, 5000, 200, **{"in": .1, "out": .4}), clip(4.18, "sand-step", .022, 0, .44, 6000, 80, **{"in": .02, "out": .1}), clip(4.75, "sand-step", .014, 0, .44, 4000, 80, **{"in": .05, "out": .15})]
    T += [clip(6.20, "grains-slide", .016, 0, .49, 4500, 150, **{"in": .12, "out": .15}), clip(6.62, "grains-slide2", .016, 0, .49, 4500, 150, **{"in": .12, "out": .15}), clip(7.05, "grains-slide", .012, 0, .49, 3500, 150, **{"in": .12, "out": .2}), clip(7.5, "grains-slide2", .007, 0, .49, 3000, 150, **{"in": .12, "out": .3}), clip(8.72, "press-air", .006, 0, 1.1, 5000, 200, **{"in": .05, "out": .5}), clip(10.85, "makeup-brush", .016, 0, .66, 7000, 150, **{"in": .08, "out": .15}), clip(11.45, "makeup-brush2", .012, 0, .84, 7000, 150, **{"in": .1, "out": .25})]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.8, "tracks": T}
def vent():
    # flexible teeth strummed one after another (a comb, dulled: rubber does not ring), the air of a press, steam, rubber being pulled off, a tyre rolling
    T = [["room", 0, 13.8, {"g": .006, "in": .3, "out": .5}], clip(.42, "comb-strum", .020, 0, 1.84, 1600, 80, v=[[0, .5], [.4, 1], [.8, .8], [1, .3]], **{"in": .02, "out": .1}), clip(3.32, "press-air", .008, 0, 1.4, 5000, 200, **{"in": .05, "out": .5}), clip(4.72, "tyre-hit2", .010, 0, .5, 700, 40, **{"in": .02, "out": .3})]
    T += [clip(4.80, "steam-iron", .010, 0, 2.5, 6500, 250, v=[[0, .3], [.2, 1], [.75, .8], [1, .1]], **{"in": .1, "out": .7}), clip(8.42, "rubber-pulls", .012, 0, .68, 3500, 80, **{"in": .1, "out": .15}), clip(8.95, "press-air", .006, 0, 1.2, 5000, 200, **{"in": .1, "out": .5})]
    T += [clip(10.2, "tyre-rolls", .022, 0, 1.7, 2200, 40, v=[[0, 1], [.5, .8], [.85, .2], [1, 0]], **{"in": .05, "out": .2}), clip(12.45, "tyre-rolls2", .020, 0, 1.3, 2200, 40, v=[[0, 0], [.4, .4], [1, 1]], **{"in": .1, "out": .4})]
    return {"dur": 13.8, "tail": .3, "drive": 1., "abs": True, "gain": 1.9, "tracks": T}
def mouse():
    # a mouse sliding on a desk (every move in the picture is one slide), a plastic case in the hands, the same sliding heard from inside, one click
    M = lambda t, i, d, g=.022, lp=9000: clip(t, f"mouse-slide{i}", g, 0, d, lp, 180, **{"in": .08, "out": .15}); T = [["room", 0, 13.8, {"g": .006, "in": .3, "out": .5}], M(.02, 1, .65), M(.95, 3, .8), M(1.92, 1, .6, .016), clip(2.80, "phone-handling", .010, .3, 1.1, 8000, 150, **{"in": .1, "out": .3})]
    T += [M(4.75, 2, 1.1, .024, 1500), M(6.35, 2, 1.3, .024, 1500)] + [M(7.6 + s - .02, 1 if i % 2 else 3, .20, .020, 2600) for i, s in enumerate((.75, 1.10, 1.45, 1.80, 2.15, 2.50))]
    T += [clip(10.75, "phone-handling", .008, 1.6, .6, 8000, 150, **{"in": .08, "out": .15}), clip(11.37, "mouse-down", .020, 0, .05, 7000, 200, **{"in": .002, "out": .02}), M(11.5, 1, .62), M(12.2, 3, .75), M(13.0, 1, .3, .010), clip(13.27, "mouse-click", .030, 0, .25, 9000, 200, **{"in": .002, "out": .06})]
    return {"dur": 13.8, "tail": .3, "drive": 1., "abs": True, "gain": 1.3, "tracks": T}
def loft():
    # a feather pillow squeezed and let go, softly; a metal disc set down; a duvet shaken once for the jacket that fills
    T = [["room", 0, 13.8, {"g": .006, "in": .3, "out": .5}], clip(.98, "frame-knock", .008, 0, .28, 3500, 80, **{"in": .004, "out": .12}), clip(1.05, "down-press", .016, 0, 1.45, 7000, 60, v=[[0, .3], [.5, 1], [1, .2]], **{"in": .1, "out": .3}), clip(2.55, "down-rise", .014, 0, 1.85, 6500, 60, v=[[0, .2], [.4, 1], [1, .15]], **{"in": .15, "out": .5})]
    T += [clip(4.95, "down-soft", .014, 0, 1.24, 6000, 60, **{"in": .2, "out": .4}), clip(6.0, "down-rise", .010, .5, 1.3, 5000, 60, **{"in": .2, "out": .5}), clip(8.25, "down-press", .017, .3, 2.0, 7000, 60, v=[[0, .2], [.45, 1], [1, .1]], **{"in": .15, "out": .5})]
    T += [clip(11.0, "duvet", .020, 0, 1.14, 6500, 60, **{"in": .1, "out": .4}), clip(11.95, "down-rise", .012, 0, 1.4, 6000, 60, **{"in": .2, "out": .6})]
    return {"dur": 13.8, "tail": .3, "drive": 1., "abs": True, "gain": 2.15, "tracks": T}
def yarn():
    # fibres slide out of each other, a weight lands on a board; a bearing turns; the finished thread creaks a little under the load
    T = [["room", 0, 11.1, {"g": .006, "in": .3, "out": .5}], clip(0.65, "wool-strokes", .012, 0, .7, 6000, 200, **{"in": .2, "out": .2}), clip(1.08, "thread-part", .018, 0, .55, 8000, 200, **{"in": .1, "out": .15}), clip(1.461, "weight-wood", .050, 0, .82, 4200, 45, **{"in": .004, "out": .3})]
    T += [clip(2.9, "head-spin", .019, 0, 3.75, 3600, 120, v=[[0, 0], [.22, .8], [.5, 1], [.8, .5], [1, 0]], **{"in": .3, "out": .6}), clip(3.2, "wool-strokes", .009, .1, 1.0, 5000, 200, **{"in": .3, "out": .3}), clip(4.8, "thread-part", .008, 0, .5, 6000, 200, **{"in": .1, "out": .2})]
    T += [clip(7.94, "rope-load", .017, 0, .78, 4500, 90, **{"in": .02, "out": .3}), clip(9.6, "rope-creak", .010, 0, .54, 4000, 90, **{"in": .03, "out": .2}), clip(10.6, "rope-creak", .006, .05, .45, 3500, 90, **{"in": .05, "out": .2})]
    return {"dur": 11.1, "tail": .3, "drive": 1., "abs": True, "gain": 1.35, "tracks": T}
def balance():
    # a drum out of balance and a trembling mug; a clasp snaps shut; the same kind of motor running smoothly, the mug silent
    T = [["room", 0, 13.0, {"g": .006, "in": .3, "out": .5}], clip(0, "washer-shakes", .032, 0, 4.62, 2200, 35, v=[[0, .55], [.3, .6], [.62, 1], [.97, 1], [1, .4]], **{"in": .15, "out": .08}), clip(.1, "mug-trembles", .016, 0, 3.5, 8000, 200, v=[[0, 1], [.35, 1], [.8, .35], [1, .3]], **{"in": .02, "out": .3})]
    T += [clip(4.62, "motor-smooth", .006, 0, 1.1, 1200, 50, v=[[0, 1], [1, 0]], **{"in": .05, "out": .5}), clip(5.66, "clasp", .034, 0, .38, 8000, 150, **{"in": .004, "out": .12})]
    T += [clip(7.1, "motor-smooth", .017, 0, 5.8, 2000, 45, v=[[0, .1], [.35, 1], [.6, .8], [.8, .35], [1, .25]], **{"in": .5, "out": .9})]
    return {"dur": 13.0, "tail": .3, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def iron():
    # somebody ironing with a steam iron, one piece for each stroke; steam close by; the iron set down and one last puff
    T = [["room", 0, 13.4, {"g": .006, "in": .3, "out": .5}], clip(.18, "iron-glide", .020, 0, 1.95, 8000, 130, v=[[0, .4], [.5, 1], [1, .3]], **{"in": .15, "out": .4}), clip(2.55, "iron-steam", .024, 0, 1.95, 8500, 130, v=[[0, .4], [.5, 1], [1, .5]], **{"in": .15, "out": .25})]
    T += [clip(4.52, "steam-iron", .017, .15, 4.1, 7000, 150, v=[[0, .5], [.3, 1], [.8, .8], [1, .4]], **{"in": .25, "out": .5}), clip(5.6, "cloth-glide", .010, 0, 1.6, 5000, 150, **{"in": .3, "out": .5})]
    T += [clip(8.72, "iron-steam", .022, .1, 1.75, 8000, 130, v=[[0, .6], [.4, 1], [1, .3]], **{"in": .1, "out": .4}), clip(11.60, "iron-down", .026, 0, .75, 6000, 60, **{"in": .01, "out": .3}), clip(11.8, "steam-iron", .013, .3, 1.5, 7000, 200, v=[[0, .3], [.3, 1], [1, .1]], **{"in": .1, "out": .6})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def pills():
    # a small electric shaver on cloth, softly; leather rubbing at the turns of the strap; the shaver lifted off and further away
    T = [["room", 0, 13.2, {"g": .006, "in": .3, "out": .5}], clip(0, "shaver-runs", .0125, 0, 4.72, 3800, 160, v=[[0, .7], [.08, 1], [.42, .9], [.5, .6], [.58, 1], [.95, .9], [1, .5]], **{"in": .08, "out": .1})]
    for i, n in enumerate(("leather-rub1", "leather-rub2", "leather-rub3", "leather-rub1")): T.append(clip(4.7 + .876 + .7353 * i - .17, n, (.018, .022, .022, .015)[i], 0, .35, 4200, 130, **{"in": .08, "out": .14}))
    T += [clip(5.3, "cloth-glide", .007, 0, 1.6, 4000, 150, **{"in": .4, "out": .5}), clip(9.1, "shaver-runs2", .0125, 0, 4.1, 3800, 160, v=[[0, .8], [.1, 1], [.45, 1], [.56, .7], [.72, .42], [1, .25]], **{"in": .06, "out": .6})]
    return {"dur": 13.2, "tail": .3, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def shampoo():
    # a soap pump pressed and let go; under water, bubbles as the drops float off; hair swinging
    T = [["room", 0, 13.4, {"g": .006, "in": .3, "out": .5}], clip(.40, "pump-press", .024, 0, .29, 6000, 90, **{"in": .01, "out": .1}), clip(.9, "paste-out", .012, 0, 1.3, 3500, 120, **{"in": .2, "out": .4}), clip(2.38, "pump-up", .020, 0, .29, 6000, 90, **{"in": .01, "out": .1})]
    T += [clip(3.9, "under-water", .013, 0, 6.2, 1500, 60, v=[[0, .5], [.2, 1], [.8, 1], [1, .5]], **{"in": .15, "out": .12}), clip(6.6, "bubbles-rise", .010, 0, 1.5, 3500, 90, **{"in": .15, "out": .4}), clip(7.25, "bubbles-rise", .015, 0, 1.55, 3500, 90, **{"in": .1, "out": .4}), clip(8.2, "bubbles-rise", .010, .2, 1.3, 3000, 90, **{"in": .15, "out": .4})]
    T += [clip(10.12, "cloth-twirl", .013, 0, 1.4, 4500, 150, **{"in": .1, "out": .5}), clip(10.95, "cloth-glide", .007, 0, 1.3, 4000, 150, **{"in": .3, "out": .6})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.8, "tracks": T}
def speaker():
    # a real hand drum plays through the loudspeaker; the pearls come down after every beat; from inside only the low part is left
    B = (.45, 1.05, 1.35, 1.95, 2.55, 2.85, 3.45, 3.75, 9.55, 10.15, 10.45, 11.05, 11.65, 11.95, 12.25); L = (1, 0, 0, 1, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 1); T = [["room", 0, 13.4, {"g": .006, "in": .3, "out": .5}]]
    for i, (b, l) in enumerate(zip(B, L)):
        d = min(.95, (B[i + 1] if i + 1 < len(B) else 13.4) - b + .1) if l else min(.56, (B[i + 1] if i + 1 < len(B) else 13.4) - b + .1); d = min(d, 4.2 - b) if b < 4.2 else d
        T += [clip(b - .004, "djembe-low" if l else "djembe-mid", .040 if l else .026, 0, d, 3800, 45, **{"in": .002, "out": min(.25, d * .4)}), clip(b + .20, "beads-a", .0075, (.05 + .29 * i) % 3.9, .32, 9000, 500, v=[[0, .3], [.35, 1], [1, .1]], **{"in": .05, "out": .15})]
    for b in (4.55, 5.85, 7.15, 8.45): T.append(clip(b - .004, "djembe-low", .034, 0, .84 if b > 8 else 1.02, 480, 35, **{"in": .004, "out": .3}))
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.05, "tracks": T}
def ladder():
    # every loop that slips out is one thread snapping; a small brush; the bottle set down on its stand
    import math
    O = (.952, 1.008, 1.094, 1.190); T = [["room", 0, 13.6, {"g": .006, "in": .3, "out": .5}]]; TOP, MID, END = 29, 9, 3
    for j in range(TOP, END, -1):
        n = TOP - j; b = .25 + (n * .17 if n < 5 else .85 + (n - 5) * .122) + .03 * math.sin(j * 2.7) if j > MID else 8.15 + (MID - j) * .15 + .02 * math.sin(j * 3.1); T.append(clip(b + .03, "thread-pops", (.011, .013, .008, .012)[(j * 7) % 4] * (1.15 if j <= MID else 1.), O[(j * 7) % 4] - .006, .055, 9000, 350, **{"in": .003, "out": .03}))
    T += [clip(9.06, "cloth-slide", .010, 0, .5, 3500, 150, **{"in": .05, "out": .3}), clip(5.15, "brush-coat1", .017, 0, 1.3, 7000, 150, **{"in": .15, "out": .4}), clip(11.97, "glass-tap", .015, 0, .5, 5000, 120, **{"in": .004, "out": .3})]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 3.9, "tracks": T}
def button():
    # thread drawn through cloth for every stitch, the match slides out, the winding, heavy cloth pulled over the button
    T = [["room", 0, 13.4, {"g": .006, "in": .3, "out": .5}]]; B = (.25, 1.35, 2.20, 2.95, 3.60)
    for i in range(4):
        d = B[i + 1] - B[i]; T += [clip(B[i] + .10 * d, "thread-part", .013, .02, .30, 8000, 250, **{"in": .06, "out": .12}), clip(B[i] + .62 * d, "thread-part", .024, 0, min(.55, .42 * d + .12), 9000, 220, **{"in": .05, "out": .15})]
    T += [clip(3.78, "rod-slides", .012, 0, .45, 6000, 250, **{"in": .06, "out": .2}), clip(4.62, "cloth-slide", .010, 0, .5, 3500, 150, **{"in": .1, "out": .25})]
    for i, t in enumerate((5.75, 6.2, 6.5, 6.78, 7.08, 7.45)): T.append(clip(t, "thread-part", .012 + .002 * (i % 3), .03 * (i % 3), .34, 8000, 220, **{"in": .08, "out": .14}))
    T += [clip(8.98, "cloth-lift", .018, 0, .8, 5000, 130, **{"in": .1, "out": .3}), clip(9.65, "cloth-settle", .024, 0, .8, 5000, 120, **{"in": .08, "out": .3}), clip(10.5, "wool-strokes", .014, 0, .8, 5000, 150, **{"in": .15, "out": .4})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.8, "tracks": T}
def pencil():
    # a zip pulled in vain four times, a pencil rubbed along its teeth, the zip running at last
    T = [["room", 0, 12.4, {"g": .008, "in": .3, "out": .5}]]
    for i, b in enumerate((.50, 1.07, 1.50, 2.16)): T += [clip(b, "zip-slow", (.016, .018, .017, .022)[i], .25 + .22 * i, .15, 5500, 250, **{"in": .02, "out": .08}), clip(b + .03, "cloth-slide", .010, .1 * i, .30, 3000, 150, **{"in": .03, "out": .2})]
    T += [clip(3.95, "pencil-rub", .017, 0, 1.38, 8500, 300, **{"in": .08, "out": .15}), clip(3.97, "comb-strum", .0055, 0, 1.35, 6000, 500, **{"in": .1, "out": .2}), clip(5.76, "pencil-rub2", .017, 0, 1.32, 8500, 300, **{"in": .08, "out": .15}), clip(5.78, "comb-strum", .0055, .3, 1.28, 6000, 500, **{"in": .1, "out": .2})]
    T += [clip(8.38, "zip", .040, 0, 1.55, 7000, 150, v=[[0, .3], [.5, 1], [1, .4]], **{"in": .1, "out": .2}), clip(10.72, "lid-click", .008, 0, .3, 5000, 200, **{"in": .004, "out": .15})]
    return {"dur": 12.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.35, "tracks": T}
def cold():
    # winter wind, frozen snow giving way under the tyre, rubber on glass, four strokes of a hand pump
    T = [["room", 0, 13.4, {"g": .006, "in": .3, "out": .5}], clip(0, "wind-winter", .020, 0, 4.7, 3000, 60, v=[[0, .6], [.5, 1], [1, .7]], **{"in": .5, "out": .25}), clip(2.0, "snow-press", .012, 0, 1.2, 5000, 100, **{"in": .2, "out": .5}), clip(5.5, "rubber-pulls", .012, 0, 1.2, 3500, 100, **{"in": .25, "out": .4}), clip(4.62, "wind-winter", .008, 0, 4.4, 1200, 60, **{"in": .3, "out": .4}), clip(9.0, "wind-winter", .012, .3, 4.2, 2800, 60, **{"in": .3, "out": .8})]
    for i, b in enumerate((9.55, 10.25, 10.95, 11.65)): T.append(clip(b - .06, f"pump-air{i + 1}", .017, 0, (.6, .6, .62, .5)[i], 6500, 150, **{"in": .03, "out": .1}))
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.7, "tracks": T}
def port():
    # the plug of a real phone cable; a wooden toothpick drawn over a metal edge, recorded once per stroke; the plug again
    T = [["room", 0, 13.0, {"g": .008, "in": .4, "out": .5}]]
    into = lambda b, r=.034, q=1.: T.append(clip(b - .105, "phone-plug", r, 0, .46, 12000, 90, rate=q))
    # stopped by the fluff: only the dull beginning of the sound, without the click
    for b in (.95, 2.10): T.append(clip(b - .105, "phone-plug", .017, 0, .13, 2600, 90, rate=.86))
    T += [clip(4.93, "pick-scrape1", .0105, 0, .82, 7500, 260), clip(7.62, "pick-scrape2", .0095, 0, .82, 6500, 260)]
    into(10.62)
    return {"dur": 13.0, "tail": .22, "drive": 1., "abs": True, "gain": 2.5, "tracks": T}
def static():
    # wool drawn off; small real sparks, very low, as the hair and later the fur rise; hands on hair, a sigh, two puffs of a water bottle, a giggle, the cat
    Z = lambda t, n, r, d, a=0.: clip(t, n, r, a, d, 8500, 700, **{"in": .02, "out": .2}); T = [["room", 0, 13.2, {"g": .007, "in": .4, "out": .5}], clip(.40, "sweater-d", .007, 0, .7, 7000), clip(1.05, "sweater-a", .014, 0, 1.15, 9000, 120, **{"in": .05, "out": .25}), Z(1.36, "static-a", .0085, 1.2), Z(2.62, "static-b", .0045, .55)]
    T += [Z(3.62, "static-b", .0060, 1.0), Z(4.72, "static-c", .0055, .8), clip(5.92, "soft-stroke", .014, 0, .62, 8000, 120), Z(6.56, "static-a", .0060, .5), clip(6.95, "soft-stroke2", .014, 0, .62, 8000, 120), Z(7.60, "static-c", .0050, .4, .3), clip(7.74, "woman-sigh", .013, 0, .62, 7000, 160, **{"in": .04, "out": .2})]
    T += [clip(8.47, "spray-hair1", .020, 0, .5, 11000, 200), clip(8.98, "spray-hair2", .020, 0, .5, 11000, 200), clip(9.60, "soft-stroke", .008, 0, .6, 7000, 120), clip(10.98, "sweater-b", .010, 0, .8, 9000, 120, **{"in": .04, "out": .25}), Z(11.12, "static-c", .0085, .75), clip(11.88, "woman-giggle", .014, 0, .52, 8000, 160), clip(12.44, "cat-meow", .022, 0, .7, 9000, 200)]
    return {"dur": 13.2, "tail": .3, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def robot():
    # one robot vacuum cleaner at work, recorded in a room: near, nearer, then from the ceiling; a chirp of the cat at the red dot, the dog panting
    H = lambda t, a, d, r, lp, i=.03, o=.03, n="robot-hum": clip(t, n, r, a, d, lp, 80, **{"in": i, "out": o})
    T = [["room", 0, 13.4, {"g": .006, "in": .4, "out": .5}], H(0., 0., 3.14, .0125, 6500, .5), H(3.10, 3.10, 2.92, .0150, 8000), H(5.98, 5.98, 3.88, .0080, 3600), H(9.82, 0., 3.55, .0100, 5500, .04, .5, "robot-hum2")]
    T += [clip(4.60, "cat-trill", .020, 0, .8, 8000, 200), clip(11.34, "dog-pant2", .014, 0, 1.55, 9000, 120, **{"in": .1, "out": .3})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def sock():
    # a sock in the hand, a hand in hair; the drum of a real washing machine; wet cloth, the rubber of the door; a sigh; a purring cat that is asked to share
    T = [["room", 0, 13.4, {"g": .007, "in": .4, "out": .5}], clip(.10, "sweater-d", .010, 0, .8, 8000), clip(2.02, "finger-strokes", .012, .1, .78, 8000, 200, **{"in": .05, "out": .1})]
    T += [clip(2.78, "washer", .024, .2, 3.56, 8000, 45, **{"in": .04, "out": .05}), clip(5.02, "squish", .016, 0, .9, 6000, 150), clip(6.72, "sweater-c", .010, 0, .6, 8000), clip(7.22, "squish", .020, 0, 1.0, 9000, 150)]
    T += [clip(8.52, "sweater-b", .009, 0, .8, 8000), clip(9.72, "man-sigh", .016, 0, 1.0, 5500), clip(10.70, "purr", .020, .2, 1.45, 5000, 50, **{"in": .06, "out": .35}), clip(11.92, "sweater-a", .010, 0, .6, 8000), clip(12.20, "cat-annoyed", .022, 0, 1.15, 7000, 200, **{"in": .03, "out": .3})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def coin2():
    # a winter street; coat cloth, a coin that lands on something soft, tsk tsk tsk, a small horn pressed twice
    T = [clip(0., "wind-winter", .010, 0, 3.24, 3500, 60, **{"in": .4, "out": .05}), ["room", 3.2, 6.26, {"g": .007, "in": .05, "out": .05}], clip(6.22, "wind-winter", .010, 1.2, 2.52, 3500, 60, **{"in": .05, "out": .05}), ["room", 8.7, 11.06, {"g": .007, "in": .05, "out": .05}], clip(11.02, "wind-winter", .010, .4, 2.38, 3500, 60, **{"in": .05, "out": .5})]
    T += [clip(1.10, "sweater-c", .010, 0, .9, 7000), clip(1.30, "snow-press", .012, 0, .8, 8000), clip(4.17, "coin-dull1", .030, 0, .4, 9000, 120), clip(4.62, "sweater-d", .006, 0, .5, 6000), clip(9.69, "coin-dull2", .024, 0, .36, 8000, 120), clip(10.14, "sweater-d", .006, 0, .5, 6000)]
    T += [clip(6.55, "tsk", .026, 0, .64, 9000, 180), clip(7.62, "humpf", .022, 0, .44, 6000, 120), clip(11.1, "sweater-b", .009, 0, .7, 7000), clip(12.24, "car-horn", .026, 0, .34, 5000, 150, **{"out": .10}), clip(12.56, "car-horn", .028, 0, .60, 5000, 150, **{"out": .30})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def cool():
    # one small hair dryer: switched on and off as recorded; the click of a dryer's switch, a sigh, a giggle, the dog
    H = lambda t, a, d, r, i, o, lp=8000: clip(t, "hairdryer", r, a, d, lp, 80, **{"in": i, "out": o}); T = [["room", 0, 13.4, {"g": .007, "in": .4, "out": .5}]]
    T += [H(.24, 0., 1.75, .0135, .01, .5), H(1.55, 6.06, 1.17, .0135, .5, .06), H(2.70, 5.72, 1.75, .0125, .03, .35, 6500), H(5.58, 3.86, 1.80, .0150, .03, .05), H(7.34, 5.62, 2.30, .0115, .04, .5, 6500)]
    T += [clip(6.33, "dryer-switch", .026, 0, .36, 11000, 200), clip(4.46, "soft-stroke", .010, 0, .55, 7000, 120), clip(4.98, "woman-sigh", .014, 0, .60, 7000, 160, **{"in": .04, "out": .2}), clip(9.62, "woman-giggle", .013, 0, .52, 8000, 160), clip(10.95, "dog-pant2", .016, 0, 2.0, 9000, 120, **{"in": .1, "out": .4})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def quiet():
    # one recording of a vacuum cleaner from beginning to end, and a dog; when the small lamp goes on they are still there, but far away and dull, as noise-cancelling headphones let them through; a sigh
    V = lambda t, d, r, lp, i=.03, o=.03: clip(t, "vacuum", r, t, d, lp, 60, **{"in": i, "out": o}); B = lambda t, n, r, lp: clip(t - .03, n, r, 0, .45, lp, 120); T = [["room", 0, 13.4, {"g": .0035, "in": .4, "out": .5}]]
    T += [V(0., 3.08, .0190, 7500, .35), V(3.04, 1.80, .0200, 6000), V(4.74, 3.32, .0030, 520, .25), V(8.0, 5.35, .0026, 480, .05, .6), clip(4.68, "lid-click", .010, 0, .3, 7000, 200)]
    T += [B(.30, "dog-bark", .030, 6000), B(.58, "dog-yip", .024, 6000), B(1.05, "dog-bark", .028, 6000), B(1.95, "dog-bark", .030, 6000), B(2.22, "dog-yip", .022, 6000), B(3.62, "dog-bark", .020, 2500), B(4.10, "dog-bark", .020, 2500), B(8.5, "dog-bark", .0045, 520), B(9.4, "dog-bark", .0045, 520), B(10.5, "dog-bark", .004, 520), B(11.6, "dog-bark", .004, 520), clip(8.30, "woman-sigh", .011, 0, 1.0, 6500, 160, **{"in": .06, "out": .3})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.1, "tracks": T}
def hang():
    # a hanger on a metal rail, a hand on wool; the wool creeps down, a cat arrives; sleeves on the floor, a sigh; folding, a cat landing on wool and purring
    T = [["room", 0, 13.4, {"g": .007, "in": .4, "out": .5}], clip(.30, "sweater-d", .010, 0, .8, 8000), clip(1.02, "hanger-slide", .016, 0, .55, 9000, 200), clip(1.42, "wool-strokes", .014, 0, .9, 8000, 150)]
    T += [clip(3.5, "sweater-c", .006, 0, 1.1, 6000, 120, **{"in": .2, "out": .4}), clip(5.16, "sweater-a", .014, 0, 1.0, 8000), clip(5.42, "cat-trill", .016, 0, .8, 8000, 200), clip(6.35, "sweater-c", .008, 0, 1.1, 6000, 120, **{"in": .2, "out": .4}), clip(7.55, "sweater-b", .012, 0, 1.2, 8000), clip(8.96, "woman-sigh", .014, 0, .62, 7000, 160, **{"in": .04, "out": .2})]
    T += [clip(9.72, "sweater-d", .012, 0, .6, 9000), clip(10.02, "sweater-a", .012, .1, .6, 9000), clip(10.56, "sweater-b", .015, 0, .95, 9000), clip(11.98, "duvet", .016, 0, .5, 6000, 60), clip(12.25, "purr", .020, .2, 1.1, 5000, 50, **{"in": .12, "out": .4})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.8, "tracks": T}
def black():
    # a small old car, recorded inside it, and an eraser on paper; rollers, powder out of a bag, soft dough; a tyre that rolls in, the cat, the car again and its horn
    T = [["room", 0, 13.4, {"g": .006, "in": .4, "out": .5}], clip(0., "small-car1", .0125, 0, 3.94, 3800, 50, **{"in": .3, "out": .03}), clip(.62, "eraser", .0150, 0, 3.28, 9000, 250, **{"in": .25, "out": .05})]
    T += [clip(3.90, "motor-smooth", .0085, 0, 3.56, 2600, 60, **{"in": .04, "out": .04}), clip(4.40, "powder-pours", .0140, 0, 1.45, 9000, 250, **{"in": .08, "out": .4}), clip(5.55, "squish", .0110, 0, 1.0, 5000, 120), clip(6.35, "squish", .0100, 0, 1.0, 4200, 120)]
    T += [clip(7.42, "tyre-rolls", .0160, 0, .95, 5000, 60, **{"in": .05, "out": .3}), clip(8.30, "tyre-hit2", .0140, 0, .6, 3500, 60), clip(8.84, "cat-trill", .0190, 0, .8, 8000, 200)]
    T += [clip(9.80, "small-car2", .0120, 0, 3.6, 3800, 50, **{"in": .04, "out": .5}), clip(12.24, "car-horn", .026, 0, .34, 5000, 150, **{"out": .10}), clip(12.56, "car-horn", .028, 0, .60, 5000, 150, **{"out": .30})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.4, "tracks": T}
def foot():
    # a woman's shoe put on and pulled off, recorded for this; heels on stone, one for every step; a sigh of relief, the shoe on the floor, a cat
    T = [["room", 0, 13.4, {"g": .007, "in": .4, "out": .5}], clip(.62, "shoe-on", .016, 0, 1.1, 9000, 150)]
    for i in range(8): T.append(clip(2.96 + .46 * i - .012, ("step-heel", "step-heel2")[i % 2], .030 if i % 2 else .034, 0, .14, 9000, 100))
    T += [clip(6.72, "shoe-tug", .014, 0, 1.1, 9000, 150), clip(7.80, "shoe-off", .024, 0, .6, 10000, 120), clip(8.40, "woman-sigh", .017, 0, 1.0, 7000, 160, **{"in": .04, "out": .3}), clip(9.10, "shoe-drops", .020, 0, .6, 7000, 80)]
    T += [clip(9.98, "shoe-on", .016, 0, 1.1, 9000, 150), clip(11.50, "shoe-tug", .006, .2, .6, 7000, 200), clip(12.30, "cat-trill", .018, 0, .8, 8000, 200)]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def frost():
    # winter wind outdoors, fingers tapping dead glass, a dog; ice growing in the liquid; the phone goes under the coat and comes back, a laugh; a cat lands on a woollen hat, the shutter, a pin
    W = lambda t, a, d, r, i=.1, o=.15: clip(t, "wind-winter", r, a, d, 2800, 60, **{"in": i, "out": o}); T = [["room", 0, 13.4, {"g": .006, "in": .4, "out": .5}], W(0, 0, 3.4, .017, .5), W(7.08, .4, 2.35, .014), W(9.34, 1.6, 2.4, .014)]
    T += [clip(b - .02, "glass-tap", .010, 0, .16, 6500, 200, **{"in": .004, "out": .06}) for b in (2.80, 3.00, 3.19)] + [clip(.55, "dog-pant", .007, 0, 1.6, 7500, 120, **{"in": .2, "out": .4}), clip(3.34, "under-water", .013, 0, 2.6, 1800, 60, **{"in": .08, "out": .9}), clip(4.40, "ice-ticks", .012, 0, 2.7, 9000, 200, v=[[0, .4], [.5, 1], [1, .7]], **{"in": .4, "out": .3}), clip(5.55, "ice-crack", .020, 0, .35, 8000, 200)]
    T += [clip(7.10, "jacket", .016, 0, .75, 8000, 100, **{"in": .05, "out": .2}), clip(7.86, "jacket", .009, 1.2, .5, 6000, 100, **{"in": .1, "out": .2}), clip(8.42, "jacket", .015, 2.2, .55, 8000, 100, **{"in": .05, "out": .2}), clip(8.86, "man-laugh", .013, 0, .75, 7000, 140, **{"in": .03, "out": .25})]
    T += [clip(9.42, "snow-step", .014, 0, .5, 6500, 80), clip(9.75, "dog-pant2", .010, 0, 1.5, 8000, 120, **{"in": .1, "out": .3}), clip(10.27, "down-press", .018, 0, .35, 4500, 80), clip(10.44, "cat-trill", .019, 0, .8, 8500, 200), clip(11.33, "cam-shutter", .022, 0, .4, 10000, 150), clip(11.66, "pin-cork", .015, 0, .28, 7000, 200, **{"in": .02, "out": .15}), clip(11.86, "paper-settle", .012, 0, 1.0, 7500, 150, **{"in": .05, "out": .4})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def salt():
    # two boots on a mat, snow falling off; salt trickling, very low, while the crystals grow; a rag wrung out over a bowl, four strokes over leather; dog, small boots on the mat, a giggle
    T = [["room", 0, 13.4, {"g": .007, "in": .4, "out": .5}], clip(.60, "boot-mat1", .030, 0, .38, 5000, 60), clip(.62, "snow-press", .013, 0, .7, 6500, 100, **{"in": .03, "out": .3}), clip(1.20, "boot-mat2", .030, 0, .38, 5000, 60), clip(1.24, "snow-press", .013, .6, .8, 6500, 100, **{"in": .03, "out": .4})]
    T += [clip(4.00, "salt-trickle", .0095, 0, 2.62, 9500, 400, v=[[0, .3], [.55, 1], [1, .6]], **{"in": .5, "out": .3}), clip(6.88, "rag-wring", .020, 0, .92, 9000, 120, **{"in": .04, "out": .2})]
    T += [clip(b - .03, f"rag-wipe{i + 1}", .022, 0, .46, 7500, 100, **{"in": .03, "out": .12}) for i, b in enumerate((7.92, 8.52, 9.25, 9.74))]
    T += [clip(10.42, "dog-pant2", .012, 0, 1.6, 8500, 120, **{"in": .1, "out": .3}), clip(11.88, "boot-mat1", .012, 0, .3, 6500, 160), clip(12.10, "woman-giggle", .014, 0, .52, 8000, 160), clip(12.52, "dog-yip", .016, 0, .4, 7000, 200), clip(12.84, "boot-mat2", .012, 0, .3, 6500, 160)]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.85, "tracks": T}
def tennis():
    # wet jacket dripping and shaken; a tennis ball knocks on a pillow of down; a dryer with washing in it, balls against the drum, a dog; hands on the soft jacket, the dog's tail on the floor
    T = [["room", 0, 13.4, {"g": .006, "in": .4, "out": .5}], clip(0, "drips", .013, 0, 2.85, 8000, 200, **{"in": .2, "out": .2}), clip(1.32, "down-jacket-pats", .017, 0, .50, 8000, 120), clip(3.0, "dryer", .0060, 0, 3.26, 1400, 60, **{"in": .3, "out": .1})]
    for i, b in enumerate((3.92, 4.56, 5.20)): T += [clip(b - .025, "pillow-hit", .030, 0, .40, 5000, 50), clip(b - .02, ("tball-1", "tball-2")[i % 2], .010, 0, .26, 6000, 90), clip(b + .06, "down-rise", .010, .1, .55, 6500, 80, **{"in": .1, "out": .25})]
    T += [clip(6.22, "dryer-tumble", .017, 0, 3.24, 7000, 50, **{"in": .05, "out": .08}), clip(6.4, "dog-pant", .009, 0, 2.9, 8000, 150, **{"in": .2, "out": .2})] + [clip(b, ("tball-1", "tball-2")[i % 2], .013, 0, .26, 5000, 90) for i, b in enumerate((6.52, 6.95, 7.36, 7.80, 8.18, 8.62, 9.02))]
    T += [clip(9.50, "jacket", .013, 0, .8, 8500, 120, **{"in": .05, "out": .25}), clip(10.33, "jacket-pat1", .020, 0, .17, 7000, 100), clip(10.36, "down-press", .012, .3, .45, 5500, 80), clip(10.83, "jacket-pat2", .020, 0, .18, 7000, 100), clip(10.40, "woman-giggle", .014, 0, .52, 8000, 160)] + [clip(b, "slippers", .010, 0, .16, 6000, 120) for b in (11.05, 11.31, 11.57)] + [clip(11.80, "dog-tail", .017, 0, 1.5, 6500, 60, **{"in": .03, "out": .3})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def micel():
    # a gasp at the mirror, a sigh; water on a cotton pad; quiet under water with a few bubbles; cotton over skin twice, content; a hand over the dog's fur, the dog, a short hm
    T = [["room", 0, 13.4, {"g": .007, "in": .4, "out": .5}], clip(.62, "woman-gasp", .016, 0, .36, 7000, 180), clip(1.45, "woman-sigh", .012, 0, .9, 6500, 180, **{"in": .05, "out": .3}), clip(2.50, "lid-click", .010, 0, .3, 8000, 250), clip(3.10, "thin-stream", .016, 0, .85, 7500, 250, **{"in": .04, "out": .15})]
    T += [clip(4.20, "under-water", .016, 0, 4.0, 2600, 60, **{"in": .12, "out": .25}), clip(5.0, "bubbles-rise", .010, 0, 1.5, 4200, 150, **{"in": .08, "out": .3}), clip(6.65, "bubbles-rise", .011, 0, 1.5, 4200, 150, **{"in": .08, "out": .3})]
    T += [clip(8.38, "soft-stroke", .017, 0, .66, 8000, 150, **{"in": .05, "out": .15}), clip(9.26, "soft-stroke2", .017, 0, .62, 8000, 150, **{"in": .05, "out": .15}), clip(10.02, "woman-giggle", .010, 0, .36, 7500, 180, **{"in": .02, "out": .12})]
    T += [clip(10.72 + i * .24, "soft-stroke", .012, .1 + .18 * i, .22, 7500, 150, **{"in": .04, "out": .08}) for i in range(4)] + [clip(10.9, "dog-sniff", .011, 0, .9, 8000, 200, **{"in": .05, "out": .2}), clip(12.15, "humpf", .015, 0, .46, 6500, 160), clip(12.62, "dog-pant", .011, 0, .75, 8000, 150, **{"in": .08, "out": .2})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.7, "tracks": T}
def layers():
    # winter wind, the cat; the same wind through wool; three layers set down one after another, each time the wind is further away; quiet snow, the cat lands on the sledge, a laugh
    W = lambda t, a, d, r, lp, i=.05, o=.05: clip(t, "wind-winter", r, a, d, lp, 60, **{"in": i, "out": o}); T = [["room", 0, 13.4, {"g": .006, "in": .3, "out": .5}], W(0, 0, 2.95, .024, 4500, .4), clip(1.45, "cat-annoyed", .012, 0, 1.2, 8000, 200, **{"in": .05, "out": .2}), W(2.86, .3, 3.5, .026, 2200), W(6.28, .4, .62, .020, 1300), W(6.84, 1.0, .60, .013, 800), W(7.40, .2, 2.3, .0060, 420, .05, .3)]
    T += [clip(1.20 + i * .55, "sweater-a", .007, .2 * i, .4, 7000, 150, **{"in": .1, "out": .15}) for i in range(2)] + [clip(3.1, "wool-strokes", .006, 0, .9, 6500, 200, **{"in": .2, "out": .3}), clip(4.7, "wool-strokes", .006, 0, .9, 6500, 200, **{"in": .2, "out": .3})]
    for b, n, r, lp in ((6.24, "cloth-settle", .020, 6500), (6.80, "duvet", .020, 5500), (7.36, "jacket-pat1", .026, 7500)): T.append(clip(b - .04, n, r, 0, .17 if n == "jacket-pat1" else .45, lp, 90, **{"in": .02, "out": .1 if n == "jacket-pat1" else .2}))
    T += [clip(7.37, "pillow-hit", .018, 0, .4, 3500, 50), W(9.5, 1.2, 3.2, .0065, 1600, .2, .5), clip(10.35, "rope-creak", .010, 0, .5, 5000, 120, **{"in": .05, "out": .15}), clip(11.0, "rope-creak", .010, .1, .45, 5000, 120, **{"in": .05, "out": .15}), clip(11.95, "pillow-hit", .030, 0, .4, 3800, 50), clip(11.97, "snow-press", .012, 0, .6, 6000, 100, **{"in": .02, "out": .3}), clip(12.12, "cat-trill", .019, 0, .8, 8500, 200), clip(12.45, "woman-giggle", .016, 0, .52, 8000, 160)]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.2, "tracks": T}
def fan():
    # a laptop at full speed and the cat purring next to it; the same fan close and dull; three puffs from an air can, after that the fan runs free and light; two puffs, the cat, a laugh, a sneeze
    H = lambda t, a, d, r, lp, i=.04, o=.04, rt=1.: clip(t, "laptop-fan", r, a, d, lp, 90, rate=rt, **{"in": i, "out": o}); P = lambda t, n, r, lp: clip(t - .02, f"air-puff{n}", r, 0, .36, lp, 300, **{"in": .01, "out": .08})
    T = [["room", 0, 13.4, {"g": .006, "in": .3, "out": .5}], H(0, 0, 2.94, .017, 6500, .35), clip(.2, "purr", .010, 0, 2.6, 2500, 50, **{"in": .3, "out": .2}), H(2.88, 2.9, 3.75, .019, 1500, .04, .1, .90), H(6.5, 1., 1.75, .015, 1500, .1, .2, .90), H(8.12, 3., 1.22, .012, 5000, .3, .08, 1.0), P(6.96, 1, .026, 5500), P(7.52, 2, .026, 5500), P(8.08, 3, .026, 5500)]
    T += [H(9.28, 5., .75, .012, 5000, .04, .25), H(9.95, 0., 3.4, .0035, 2200, .2, .5, .92), P(9.60, 1, .022, 8500), P(9.92, 3, .022, 8500), clip(10.50, "cat-trill", .017, 0, .8, 8500, 200), clip(11.38, "man-laugh", .016, 0, 1.0, 7000, 120, **{"in": .03, "out": .25}), clip(12.70, "cat-sneeze", .020, 0, .33, 9000, 180, **{"in": .01, "out": .06})]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.3, "tracks": T}
def soft():
    # a small car climbs, its wheels spin on ice; a tyre rolling over snow, the cold cracks, hard blocks scrape over the ice; the soft tyre rolls again; the car once more, a sledge over snow, the dog
    K = lambda t, n, r, a, d, lp, hp=60, i=.05, o=.1: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}); T = [["room", 0, 13.4, {"g": .006, "in": .3, "out": .5}], K(0, "small-car1", .016, .3, 1.75, 5000, 60, .25, .3), K(1.46, "wheel-spin", .020, 0, 1.64, 6000, 80, .08, .06), K(1.9, "cat-annoyed", .010, 0, .9, 7000, 200, .05, .2)]
    T += [K(3.04, "snow-roll", .018, .5, 1.55, 3800, 60, .06, .25), K(4.40, "ice-split", .016, 0, .6, 8000, 200, .01, .2), K(4.62, "ice-scrape", .020, 0, 1.90, 8000, 150, .08, .05), K(6.48, "snow-roll", .020, 3.0, 2.84, 3200, 60, .05, .1)] + [K(6.75 + i * .58, "rubber-pulls", .0055, .1, .3, 2500, 80, .08, .12) for i in range(4)]
    T += [K(9.26, "small-car2", .016, .2, 3.0, 5000, 60, .06, .9), K(10.3, "sled-snow", .016, 0, 3.05, 7000, 90, .6, .35), K(11.5, "dog-yip", .018, 0, .42, 7500, 200, .01, .1), K(12.1, "dog-pant", .011, 0, 1.25, 8000, 150, .1, .25)]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.45, "tracks": T}
def three():
    # running over snow three times, coins set down, a gasp, a rattling shutter; an armchair, a tap; cards and coins on the phone; the shutter goes up, steps, a zip, a laugh, coins in a hand, the cat
    K = lambda t, n, r, a, d, lp, hp=100, i=.02, o=.1: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}); T = [["room", 0, 13.8, {"g": .006, "in": .3, "out": .5}]]
    for j, b in enumerate((0., 1.36, 2.64)): T.append(K(b, "snow-run", .022, .9 * j, .52, 6500, 90, .03, .12))
    T += [K(.62, "woman-gasp", .013, 0, .36, 7000, 180), K(1.92, "woman-gasp2", .014, 0, .42, 7000, 180), K(2.62, "wind-winter", .012, .5, 1.66, 2600, 60, .1, .2), K(2.66, "shutter-run", .014, 0, .55, 6000, 100, .03, .25), K(3.28, "woman-sigh", .014, 0, .9, 6500, 180, .05, .3)]
    T += [K(4.45, "purr", .010, .5, 1.1, 2500, 50, .2, .2), K(5.05, "glass-tap", .011, 0, .2, 6500, 200, .005, .08)]
    for i in range(3): t1 = 5.72 + i * .34; T += [K(t1 + .22, "card-lands", .017, 0, .4, 7000, 100, .01, .15)] + [K(t1 + .30 + j * .105, "coin-dull1" if j % 2 else "coin-dull2", .0060, 0, .16, 9000, 400, .004, .08) for j in range((3, 4, 2)[i])]
    T += [K(7.0, "card-folds", .012, 0, .5, 7000, 120, .03, .15), K(7.42, "card-lands", .014, 0, .4, 7000, 100, .01, .15), K(8.33, "glass-tap", .018, 0, .3, 6500, 200, .005, .12), K(8.42, "snap-in2", .010, 0, .2, 7000, 250, .004, .08)]
    T += [K(9.30, "shutter-up", .020, 0, .66, 7000, 90, .03, .15), K(9.74, "snow-step", .014, 0, .3, 6500, 80), K(10.14, "snow-step", .014, 0, .3, 6000, 80), K(10.50, "zip", .015, 0, .62, 9000, 250, .03, .1), K(11.02, "jacket", .014, 0, .5, 8500, 120, .05, .2), K(11.15, "woman-giggle", .016, 0, .52, 8000, 160), K(12.28, "coin-in", .013, 0, .4, 10000, 350, .01, .12), K(13.02, "coin-in", .013, 0, .4, 9000, 350, .01, .12), K(12.5, "cat-trill", .015, 0, .8, 8500, 200)]
    return {"dur": 13.8, "tail": .3, "drive": 1., "abs": True, "gain": 1.7, "tracks": T}
def oled():
    # a quiet room, a lamp is switched off, the cat; blinds close in front of the lamp, a low hum of the room; small switches one after another until it is dark; the cat's paw on glass three times, its purring
    K = lambda t, n, r, a, d, lp, hp=100, i=.02, o=.1: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}); T = [["room", 0, 13.4, {"g": .009, "in": .4, "out": .6}], K(.2, "purr", .009, 0, 1.5, 2500, 50, .3, .3), K(1.72, "lamp-off", .022, 0, .31, 9000, 150, .004, .15), K(2.05, "cat-trill", .014, 0, .8, 8000, 200)]
    T += [K(3.98, "blinds-close", .018, 0, 1.03, 8500, 150, .05, .25)] + [K(6.74 + .135 * i, f"bulb-click{1 + i % 2}", .0105 * (1 - .035 * i), 0, .2, 8500 - 250 * i, 300, .003, .1) for i in range(11)]
    T += [K(b - .02, "glass-tap", .013, 0, .35, 5200, 150, .006, .15) for b in (10.50, 11.50, 12.40)] + [K(10.9, "cat-trill", .010, 0, .6, 7000, 200), K(11.7, "purr", .011, .8, 1.6, 2500, 50, .2, .5)]
    return {"dur": 13.4, "tail": .4, "drive": 1., "abs": True, "gain": 1.9, "tracks": T}
def gel():
    # three strokes of a soft brush; the thick liquid, a switch, links clicking together, slower and firmer; a spoon on the hard nail three times; a laugh, the cat is not amused
    K = lambda t, n, r, a, d, lp, hp=100, i=.02, o=.1: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}); T = [["room", 0, 13.4, {"g": .007, "in": .4, "out": .5}]] + [K(b, "makeup-brush", .014, 0, .5, 7500, 150, .05, .2) for b in (.42, 1.02, 1.62)]
    T += [K(2.60, "under-water", .012, 0, 5.3, 1500, 60, .15, .5), K(2.9, "squish", .007, 0, 1.0, 2500, 80, .1, .3), K(3.78, "lamp-off", .018, 0, .31, 9000, 150, .004, .15)]
    T += [K(4.42 + i * .28, ("snap-in2", "popper-close", "snap-in")[i % 3], .0070 + .0004 * i, 0, .2, 4200 + 250 * i, 250, .004, .08) for i in range(11)]
    T += [K(b - .01, f"spoon-tap{1 + i % 2}", (.018, .016, .020)[i], 0, .27, 9500, 180, .003, .12) for i, b in enumerate((8.62, 9.12, 9.50))] + [K(10.55, "woman-giggle", .016, 0, .52, 8000, 160), K(11.75, "cat-annoyed", .015, 0, 1.3, 8000, 200, .04, .3)]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.9, "tracks": T}
def fit():
    # recorded in a tyre garage: the room with its tools; a car lift's motor turning and stopping, rubber dragged, air rushing through a tyre valve, a rubber hammer on metal for the two jumps, a tyre hit and a tyre rolling
    T = [clip(0., "tyre-shop", .010, 0, 13.6, 6000, 60, **{"in": .3, "out": .6}), clip(1.32, "tyre-thud", .045, 0, 1.2, 2600, 40, **{"in": .003, "out": .5}), clip(1.62, "tyre-hit2", .016, 0, .4, 1600, 40, **{"in": .003, "out": .25})]
    T += [clip(2.92, "shop-lift", .017, 0, 4.0, 3800, 60, v=[[0, 0], [.06, .8], [.2, 1], [.84, 1], [.92, .9], [1, 0]], **{"in": .15, "out": .2}), clip(3.05, "rubber-drag", .012, 0, 3.4, 5000, 120, **{"in": .2, "out": .4})]
    T += [clip(6.90, "tyre-air", .017, 0, 3.32, 4800, 200, **{"in": .05, "out": .05}), clip(8.50, "bead-pop1", .075, 0, .8, 6000, 50, **{"in": .002, "out": .4}), clip(8.51, "tyre-thud", .030, 0, .8, 1200, 40, **{"in": .003, "out": .4}), clip(9.26, "bead-pop2", .085, 0, .8, 6500, 50, **{"in": .002, "out": .4}), clip(9.27, "tyre-thud", .034, 0, .8, 1200, 40, **{"in": .003, "out": .4})]
    T += [clip(10.72, "tyre-rolls", .026, 0, 1.3, 2200, 40, v=[[0, 1], [.6, .7], [1, 0]], **{"in": .02, "out": .3}), clip(12.66, "tyre-rolls2", .026, 0, .94, 2400, 40, v=[[0, 0], [.4, .6], [1, 1]], **{"in": .1, "out": .1})]
    return {"dur": 13.6, "tail": .25, "drive": 1., "abs": True, "gain": .92, "tracks": T}
def focus():
    # a real camera lens hunting for its focus, one recorded move for every move in the picture; a phone's own signal when it has found it and its shutter
    T = [["room", 0, 13.8, {"g": .009, "in": .4, "out": .5}]]; M = lambda t, i, g: clip(t, f"af-move{i}", g, 0, .36, 9000, 400, **{"in": .006, "out": .05})
    T += [M(.93, 1, .014), M(1.64, 3, .014), M(4.57, 2, .034), M(5.48, 4, .036), M(5.76, 1, .026), M(6.54, 2, .034), M(6.86, 3, .030)]
    T += [clip(11.06, "phone-pip", .014, 0, .38, 9000, 800, **{"in": .004, "out": .1}), clip(11.96, "phone-snap", .055, 0, .38, 10000, 400, **{"in": .003, "out": .12})]
    return {"dur": 13.8, "tail": .22, "drive": 1., "abs": True, "gain": .95, "tracks": T}
def indigo():
    # a cloth dipped into a bucket of water, a wet mop lifted out and dripping; a piece of pumice; a hand-sized thing rubbed over jeans, one recorded stroke for every stroke
    T = [["room", 0, 13.8, {"g": .009, "in": .4, "out": .5}], clip(.52, "cloth-dips", .026, 0, 1.75, 9000, 90, **{"in": .05, "out": .5}), clip(1.98, "mop-drips", .030, 0, 3.0, 9000, 90, v=[[0, .6], [.06, 1], [.35, .8], [1, .5]], **{"in": .12, "out": .25})]
    T += [clip(6.30, "pumice1", .026, 0, 1.0, 7000, 150, v=[[0, .2], [.3, 1], [.8, 1], [1, .2]], **{"in": .1, "out": .2}), clip(7.38, "pumice2", .028, 0, 1.0, 7000, 150, v=[[0, .2], [.3, 1], [.8, 1], [1, .2]], **{"in": .1, "out": .2})]
    T += [clip(a + .04, f"jeans-rub{i + 1}", .040, 0, .45, 9000, 70, **{"in": .03, "out": .08}) for i, a in enumerate((9.35, 9.9, 10.45, 11.0, 11.55))]
    return {"dur": 13.8, "tail": .25, "drive": 1., "abs": True, "gain": 1.2, "tracks": T}
def dye():
    # a loaded brush drawn twice over canvas; under water for the close-up, a shower for the rinse; fingers through thick hair for the two locks
    T = [["room", 0, 13.6, {"g": .008, "in": .3, "out": .5}], clip(.40, "cream-stroke1", .026, 0, 1.1, 5200, 120, **{"in": .08, "out": .2}), clip(1.72, "cream-stroke2", .026, 0, .95, 5200, 120, **{"in": .08, "out": .15})]
    T += [clip(3.3, "under-water", .012, 0, 5.6, 1500, 60, **{"in": .2, "out": .4}), clip(8.55, "shower-near", .012, 0, 1.8, 5000, 120, **{"in": .35, "out": .35})]
    T += [clip(10.28, "hair-swish1", .022, 0, .8, 8000, 150, **{"in": .05, "out": .3}), clip(11.15, "hair-swish2", .014, 0, .62, 8000, 150, **{"in": .05, "out": .3})]
    return {"dur": 13.6, "tail": .25, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def epaper():
    # fingers moving through glass beads while the grains change places; the plug of a real cable pulled out
    T = [["room", 0, 13.6, {"g": .009, "in": .4, "out": .5}], clip(4.95, "beads-shift", .020, 0, 2.5, 6500, 200, v=[[0, .1], [.15, .8], [.45, 1], [.8, .5], [1, 0]], **{"in": .15, "out": .5}), clip(11.16, "phone-unplug", .032, 0, .45, 9000, 90, **{"in": .005, "out": .12})]
    return {"dur": 13.6, "tail": .25, "drive": 1., "abs": True, "gain": 2.1, "tracks": T}
def silk():
    # a real spinning wheel, water swishing gently; for the scarf a satin dress moved by hand
    T = [["room", 0, 12.4, {"g": .008, "in": .4, "out": .5}], clip(0., "spinning-wheel", .016, 0, 3.7, 6000, 80, **{"in": .25, "out": .15}), clip(.1, "bowl-water", .014, 0, 3.5, 7000, 100, **{"in": .3, "out": .2})]
    T += [clip(7.92, "satin-moves1", .024, 0, 3.0, 8000, 120, **{"in": .15, "out": .4}), clip(10.8, "satin-moves2", .020, 0, 1.3, 8000, 120, **{"in": .2, "out": .5})]
    return {"dur": 12.4, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def navy():
    # the chain of a real lamp, pulled and let go
    T = [["room", 0, 13.4, {"g": .011, "in": .4, "out": .5}], clip(.50 - .15, "chain-light", .050, 0, .78, 10000, 120, **{"in": .01, "out": .2}), clip(6.38 - .15, "chain-light", .050, 0, .78, 10000, 120, **{"in": .01, "out": .2})]
    return {"dur": 13.4, "tail": .25, "drive": 1., "abs": True, "gain": .8, "tracks": T}
def swim():
    # inside a car that drives through rain; tyres on a very wet street for the new one; under water when the worn one swims
    T = [clip(0., "rain-drive", .016, 0, 13.8, 4200, 60, v=[[0, 1], [.46, 1], [.56, .45], [.76, .45], [.87, 1], [1, 1]], **{"in": .3, "out": .6}), clip(1.9, "wet-tyre", .019, 0, 4.4, 6500, 90, **{"in": .8, "out": .9}), clip(10.9, "wet-tyre2", .016, 0, 2.9, 6500, 90, **{"in": .8, "out": .7})]
    T += [clip(6.3, "under-water", .024, 0, 4.9, 1700, 60, **{"in": .7, "out": .8})]
    return {"dur": 13.8, "tail": .5, "drive": 1., "abs": True, "gain": 1.3, "tracks": T}
def charge():
    # a phone put down, pushed over a table, its own short buzz when the current comes
    T = [["room", 0, 13.6, {"g": .008, "in": .4, "out": .5}], clip(1.08, "phone-down", .050, 0, .33, 7000, 60, **{"in": .004, "out": .12}), clip(6.45, "mouse-slide2", .007, .1, .85, 2600, 120, **{"in": .2, "out": .3}), clip(7.42, "phone-buzz", .034, 0, .66, 6000, 60, **{"in": .02, "out": .25})]
    return {"dur": 13.6, "tail": .25, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def notes():
    # a real spray bottle; a wall clock in the room
    T = [["room", 0, 13.8, {"g": .007, "in": .4, "out": .5}], clip(0., "wall-clock", .006, 0, 13.8, 7000, 150, **{"in": .2, "out": .6}), hit(.93, "spray", .13, lp=9000)]
    return {"dur": 13.8, "tail": .4, "drive": 1., "abs": True, "gain": 2.4, "tracks": T}
def lint():
    # masking tape: unrolled once for every stroke, pulled and torn off for the sheet; sticky tape crackling near for the slow part; the cat
    T = [["room", 0, 13.8, {"g": .008, "in": .3, "out": .5}]] + [clip(a - .02, "sticky-rolls", .013, 0, 1.2, 5200, 150, v=[[0, .2], [.2, .8], [.85, 1], [1, .1]], **{"in": .1, "out": .12}) for a in (.35, 1.75, 3.15)]
    T += [clip(4.27, "sticky-crackles", .012, 0, 3.6, 6500, 150, **{"in": .1, "out": .15}), clip(7.79, "sheet-peels", .024, 0, 2.6, 9000, 120, **{"in": .05, "out": .2}), clip(11.05, "purr", .020, 0, 2.7, 2500, 40, **{"in": .5, "out": .8})]
    return {"dur": 13.8, "tail": .25, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def glass():
    # glass touching glass, glass pushed over a smooth table for the card, tape pulled off
    T = [["room", 0, 13.8, {"g": .009, "in": .4, "out": .5}], clip(.93, "glass-tap", .030, 0, .3, 7000, 120, **{"in": .004, "out": .14}), clip(4.10, "card-slides1", .024, 0, 1.1, 5000, 120, **{"in": .1, "out": .2}), clip(5.52, "card-slides2", .024, 0, 1.05, 5000, 120, **{"in": .1, "out": .2})]
    T += [clip(9.12, "phone-down", .010, 0, .25, 3500, 100, **{"in": .01, "out": .1}), clip(9.42, "tape-lifts", .030, 0, .32, 9000, 150, **{"in": .02, "out": .08})]
    return {"dur": 13.8, "tail": .25, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def sponge():
    # two dry sponges rubbed on each other, one recorded stroke for every stroke; the same again at half speed for the close-up
    T = [["room", 0, 13.8, {"g": .008, "in": .4, "out": .5}]] + [clip(a - .02, f"sponge-rub{i + 1}", .020, 0, b - a + .08, 5200, 90, v=[[0, .2], [.25, 1], [.75, 1], [1, .2]], **{"in": .06, "out": .12}) for i, (a, b) in enumerate(((.75, 1.75), (1.95, 2.85), (3.05, 4.1), (8.7, 9.6), (9.75, 10.6), (10.75, 11.7)))]
    T += [clip(4.75, "sponge-slow", .014, 0, 2.4, 3200, 70, rate=.72, **{"in": .3, "out": .4})]
    return {"dur": 13.8, "tail": .25, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def scan():
    # the luggage belt of an airport, a shop's barcode reader, a puff of air for the pusher, a cardboard box sliding
    T = [clip(0., "conveyor", .016, 0, 13.8, 1700, 60, v=[[0, 1], [.72, 1], [.8, .7], [1, .55]], **{"in": .3, "out": .6})] + [clip(t, "scan-beep", .016, 0, .18, 6000, 500, **{"in": .004, "out": .05}) for t in (2.33, 4.83, 7.33)]
    T += [clip(10.28, "air-puff1", .020, 0, .5, 5000, 120, **{"in": .01, "out": .2}), clip(10.45, "box-slides", .026, 0, 1.75, 5500, 80, v=[[0, .3], [.2, 1], [.6, .9], [1, 0]], **{"in": .1, "out": .3})]
    return {"dur": 13.8, "tail": .4, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def reflect():
    # inside a car at night, its tyres skid, a gasp, the dog; wind, a hand in a coat pocket, a small ring jingles, the dog; the car again, slowing down; only its hum for the corners; a small car rolls up, the cat, the dog
    K = lambda t, n, r, a, d, lp, hp=60, i=.05, o=.1, **k: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}, **k); T = [["room", 0, 13.6, {"g": .006, "in": .3, "out": .5}]]
    T += [K(0, "night-drive", .020, 0, 2.55, 5000, 40, .25, .35), K(2.20, "skid", .022, 0, 1.03, 6500, 150, .03, .06), K(3.00, "man-gasp", .016, 0, .6, 8000, 150, .01, .1), K(3.62, "dog-yip", .012, 0, .42, 7500, 200, .01, .1)]
    T += [K(3.24, "wind-winter", .011, .4, 2.9, 2800, 60, .1, .2), K(4.36, "jacket", .014, 0, .62, 8500, 120, .04, .2), K(4.90, "chain-jingle", .0075, 0, .70, 11000, 300, .01, .2), K(5.12, "dog-pant", .010, 0, .95, 8000, 150, .1, .2)]
    T += [K(6.05, "night-drive", .019, 4., 2.28, 5000, 40, .05, .15, v=[[0, 1], [.5, .8], [1, .45]]), K(8.28, "night-drive", .010, 8., 3.02, 420, 40, .15, .15)]
    T += [K(11.24, "small-car2", .016, .2, 1.9, 5000, 60, .08, .9), K(12.16, "cat-trill", .016, 0, .8, 8500, 200, .01, .15), K(12.55, "dog-pant2", .011, 0, 1.05, 8500, 150, .1, .3), K(11.9, "wind-winter", .010, 1.2, 1.7, 2800, 60, .4, .4)]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def barcode():
    # a cardboard box pushed over a counter, a shop's barcode reader; the same box from below, duller; small plastic things set down for the numbers; two boxes on a table, the reader again
    K = lambda t, n, r, a, d, lp, hp=70, i=.05, o=.1, **k: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}, **k); T = [["room", 0, 13.6, {"g": .008, "in": .3, "out": .5}]]
    T += [K(0, "carton-slide", .022, 0, 1.6, 6500, 80, .06, .25, v=[[0, 1], [.5, .7], [1, .9]]), K(1.06, "till-beep", .026, 0, .48, 9000, 400, .003, .15), K(1.86, "carton-slide", .018, .1, 1.45, 1500, 60, .1, .5), K(3.2, "carton-slide", .008, 0, 1.4, 1200, 60, .4, .5)]
    import numpy as np; X = np.linspace(4.72, 9.24, 1000); D = -3.5 + np.cumsum(np.interp(X, (4.72, 4.95, 6.4, 7.4, 8.9, 9.24), (11., 14., 16.5, 27., 34., 20.))) * (X[1] - X[0])
    for i in range(13): x1 = -.5 if i == 0 else (10 + 7 * (i - 1) if i < 7 else 57 + 7 * (i - 7)); t = float(np.interp(x1 + 3.2, D, X)); T.append(K(t - .01, ("pen-down", "snap-in2", "phone-down")[i % 3] if False else "pen-down", .0135 * (1 - .15 * (i % 2)), 0, .22, 7000, 150, .004, .10, rate=1 + .03 * ((i * 5) % 4 - 1.5)))
    T += [K(9.20, "box-slides", .022, .1, .95, 5500, 80, .05, .3, v=[[0, 1], [.6, .8], [1, .1]]), K(10.80, "box-thump", .026, 0, .5, 4500, 50, .004, .2), K(10.98, "carton-slide", .014, .3, .5, 6000, 80, .06, .2), K(12.58, "till-beep", .026, 0, .48, 9000, 400, .003, .15)]
    return {"dur": 13.6, "tail": .35, "drive": 1., "abs": True, "gain": 1.6, "tracks": T}
def stretch():
    # a hand pulling trousers tight, with the tug at the end; the small hiss of compressed air; denim rubbing; an elastic band let go
    K = lambda t, n, r, a, d, lp, hp=70, i=.03, o=.1, **k: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}, **k); T = [["room", 0, 13.6, {"g": .008, "in": .3, "out": .5}]]
    for a, m, c in ((.25, 1.10, 1.95), (10.05, 10.52, 10.75), (11.25, 11.67, 11.90)): T += [K(a - .02, "air-puff1", .010, 0, .42, 4500, 150, .02, .2), K(m - 1.05, "denim-pull", .019, .0 if m < 2 else 0, 1.28, 7500, 90, .1 if m < 2 else .5, .2), K(c + .02, "denim-rub", .013, 0, .5, 7000, 110, .03, .2), K(c + .36, "elastic-snap", .010, 0, .30, 6000, 120, .004, .15)]
    T += [K(5.18, "denim-pull", .020, 0, 1.28, 7000, 90, .1, .2), K(6.78, "denim-rub2", .015, 0, .48, 6500, 110, .03, .2), K(7.22, "elastic-snap", .014, 0, .30, 7000, 120, .004, .15), K(7.92, "denim-rub", .016, 0, .52, 6500, 110, .05, .2), K(8.84, "denim-rub2", .015, 0, .48, 6500, 110, .03, .2), K(9.24, "elastic-snap", .014, 0, .30, 7000, 120, .004, .15)]
    for c in T:
        if c[0] == "file" and c[1] > 4.3: c[1] = round(c[1] - .64, 3)
    T[0][2] = 12.96
    return {"dur": 12.96, "tail": .3, "drive": 1., "abs": True, "gain": 1.8, "tracks": T}
def shimmer():
    # a make-up brush over pressed powder, the case; a soft sponge pressed down, twice, duller
    K = lambda t, n, r, a, d, lp, hp=90, i=.05, o=.15, **k: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}, **k); T = [["room", 0, 13.6, {"g": .008, "in": .3, "out": .5}]]
    T += [K(1.32, "makeup-brush", .022, 0, 1.55, 8000, 120, .08, .25), K(5.95, "foam-press", .016, 0, .9, 3800, 70, .15, .3), K(6.55, "makeup-brush2", .014, 0, 1.15, 4200, 90, .25, .4)]
    return {"dur": 13.6, "tail": .35, "drive": 1., "abs": True, "gain": 1.9, "tracks": T}
def runflat():
    # a tyre set down in a garage, air leaving a real tyre valve, getting weaker; rubber dragged over metal; the thick one only creaks; a tyre hit for the rim that sits on the floor
    K = lambda t, n, r, a, d, lp, hp=60, i=.05, o=.1, **k: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}, **k); T = [["room", 0, 12.0, {"g": .007, "in": .3, "out": .5}], K(0, "tyre-shop", .006, 0, 12.0, 5000, 60, .3, .6)]
    T += [K(1.06, "tyre-thud", .034, 0, 1.0, 2600, 40, .003, .5), K(1.08, "tyre-air", .020, 0, 3.3, 6500, 250, .02, .6, v=[[0, 1], [.35, .8], [.7, .45], [1, .15]]), K(3.75, "rubber-pulls", .012, 0, 1.0, 3500, 80, .2, .4)]
    T += [K(4.76, "rubber-drag", .015, 0, 2.15, 5000, 100, .1, .3)]
    for b in (4.96, 5.56, 6.20, 9.56, 10.16, 10.80): T += [K(b + .32, "tyre-hit2", .026 if b < 9 else .022, 0, .4, 2200, 45, .003, .25)]
    for i, b in enumerate((7.16, 7.76, 8.40, 9.56, 10.16, 10.80)): T += [K(b - .04, "rubber-pulls", .015 if b < 9 else .008, (0, .1, .25)[i % 3], .55, 3700, 80, .05, .2)]
    return {"dur": 12.0, "tail": .35, "drive": 1., "abs": True, "gain": 1.25, "tracks": T}
def cable():
    # a paper cutter's blade, copper wire clipped twice, two plastic plugs falling; fine bristles for the wires that spread; a phone that buzzes once when its charger is plugged in
    K = lambda t, n, r, a, d, lp, hp=90, i=.01, o=.12, **k: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}, **k); T = [["room", 0, 13.6, {"g": .008, "in": .3, "out": .5}]]
    T += [K(.74, "blade-slice", .020, 0, .5, 8000, 150, .03, .12), K(1.02, "wire-clip", .019, 0, .5, 9000, 110, .003, .2), K(1.13, "wire-clip", .015, 0, .5, 7500, 100, .003, .2), K(1.62, "plastic-falls", .012, 0, .9, 5000, 120, .01, .4)]
    T += [K(2.45, "bristles-once", .010, 0, .9, 7500, 250, .2, .4), K(3.05, "bristles-back", .009, 0, .9, 7000, 250, .2, .4)]
    T += [K(7.62, "phone-pip", .010, 0, .35, 6000, 300, .004, .15), K(10.70, "phone-buzz", .020, 0, .5, 3000, 60, .01, .15)]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.9, "tracks": T}
def quilt():
    # a real jacket shaken by hand, down falling softly; the beep of a camera that is switched on; thread pulled through cloth, once for every seam
    K = lambda t, n, r, a, d, lp, hp=60, i=.03, o=.15, **k: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}, **k); T = [["room", 0, 12.2, {"g": .006, "in": .3, "out": .5}]]
    for i, t in enumerate((.55, 1.10, 1.65, 10.75, 11.25)): T += [K(t - .12, "shake-%d" % (i % 3 + 1), (.026, .024, .027)[i % 3], 0, .68, 8500, 90, .02, .2), K(t, "hanger-clink", .005, 0, .6, 7000, 500, .01, .3)]
    T += [K(.8, "down-rise", .010, 0, 1.7, 6000, 60, .2, .5), K(3.0, "cloth-glide", .007, 0, .6, 5000, 100, .1, .2), K(3.84, "screen-beep", .009, 0, .21, 6000, 400, .004, .05), K(5.0, "cloth-lift", .005, 0, .6, 4500, 100, .1, .2)]
    for i in range(6): T += [K(7.26 + i * .47, "thread-part", .013 + .002 * (i % 2), .02 + .03 * (i % 3), .44, 8000, 200, .05, .12)]
    return {"dur": 12.2, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def drift():
    # somebody sighs when the ball falls; fingers scratching metal for the brush on the track, the stick of a real controller springing back; the magnet makes no sound, only the stick knocks
    K = lambda t, n, r, a, d, lp, hp=60, i=.01, o=.1, **k: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}, **k); T = [["room", 0, 13.4, {"g": .007, "in": .3, "out": .5}], K(.15, "pad-hands", .004, 0, 1.3, 6000, 200, .2, .4), K(2.22, "woman-gasp", .014, 0, .8, 7000, 150, .01, .2)]
    import s_drift as M; q = [M.tilt(3.5 + i * .01) for i in range(320)]; n = 0
    for i in range(1, 320):
        if q[i - 1] * q[i] < 0 and 3.6 < 3.5 + i * .01 < 6.65: T.append(K(3.5 + i * .01 - .13, "metal-stroke%d" % (n % 4 + 1), .016 + .004 * (n % 2), 0, .22, 7500, 250, .05, .09)); n += 1
    T += [K(6.66, "stick-snap", .022, 0, .5, 7000, 80, .004, .2)]
    for i, t in enumerate((8.80, 9.30, 9.80)): T.append(K(t, "stick-knock%d" % (i % 2 + 1), .009, 0, .3, 5500, 80, .004, .12))
    T += [K(10.42, "stick-snap", .014, 0, .5, 6000, 80, .004, .2), K(11.70, "stick-knock1", .010, 0, .3, 6000, 80, .004, .12), K(12.50, "stick-snap", .014, 0, .5, 6500, 80, .004, .2)]
    return {"dur": 13.4, "tail": .3, "drive": 1., "abs": True, "gain": 2.7, "tracks": T}
def wifi():
    # a quiet evening room, a finger on glass, granny sighs; router and cat are picked up and set on wood, the cat protests, the dog barks twice; she laughs
    K = lambda t, n, r, a, d, lp, hp=60, i=.01, o=.1, **k: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}, **k); T = [["room", 0, 13.2, {"g": .007, "in": .3, "out": .5}], K(0, "purr", .006, 0, 3.2, 1500, 40, .2, .3)]
    T += [K(3.62 + .285 * i, "glass-tap", .010, 0, .16, 6000, 200, .003, .06) for i in range(3)] + [K(4.62, "woman-sigh", .018, 0, 1.0, 6000, 120, .03, .3)]
    T += [K(6.24, "phone-handling", .012, 0, .7, 6000, 100, .03, .2), K(6.72, "cat-annoyed", .016, 0, .8, 7000, 200, .02, .2), K(7.27, "dog-bark", .018, 0, .28, 6000, 120, .01, .08), K(7.52, "dog-bark", .015, 0, .28, 6000, 120, .01, .08), K(8.30, "frame-knock", .026, 0, .4, 4000, 60, .004, .2), K(8.75, "hanger-slide", .004, 0, .3, 4000, 100, .05, .1)]
    T += [K(9.85, "woman-giggle", .018, 0, 1.3, 7000, 150, .03, .4), K(10.27, "dog-bark", .012, 0, .28, 6000, 120, .01, .08), K(10.52, "dog-bark", .011, 0, .28, 6000, 120, .01, .08), K(11.3, "purr2", .009, 0, 1.9, 1600, 40, .3, .5), K(12.0, "cat-trill", .011, 0, .5, 7000, 200, .02, .15)]
    return {"dur": 13.2, "tail": .35, "drive": 1., "abs": True, "gain": 1.9, "tracks": T}
def mah():
    # a bottle that empties with glugs, the same bottle for the second, shorter pour; steam of an iron at the coil; a phone plug pulled out and pushed in; the last drops
    K = lambda t, n, r, a, d, lp, hp=60, i=.01, o=.1, **k: clip(t, n, r, a, d, lp, hp, **{"in": i, "out": o}, **k); T = [["room", 0, 13.2, {"g": .006, "in": .3, "out": .5}]]
    T += [K(.42, "bottle-glug1", .020, 0, 3.85, 6500, 80, .15, .35), K(1.9, "steam-iron", .004, .3, 2.7, 7000, 300, .6, .05), K(4.56, "steam-iron", .016, 1.0, 2.75, 8000, 200, .06, .08), K(4.6, "bubbles-rise", .010, 0, 1.5, 3500, 90, .1, .3), K(5.85, "bubbles-rise", .009, 0, 1.45, 3500, 90, .2, .2)]
    T += [K(7.42, "phone-unplug", .020, 0, .36, 7000, 80, .005, .12), K(8.06, "phone-plug", .024, 0, .44, 7000, 80, .005, .15), K(8.36, "bottle-glug2", .018, 0, 2.0, 6500, 80, .12, .4), K(10.35, "drips", .012, 0, 2.3, 7000, 100, .05, .5)]
    return {"dur": 13.2, "tail": .35, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def ink():
    # inkjet printers at work: every sweep of the head in the picture is a sweep in the recording; inside the head the same printer, lower
    T = [["room", 0, 13.6, {"g": .006, "in": .3, "out": .5}], clip(0., "inkjet-slow", .018, 0, 2.66, 11000, 90, **{"in": .06, "out": .04}), clip(2.62, "inkjet-slow", .011, 2.62, 4.78, 1700, 90, **{"in": .04, "out": .05}), clip(7.36, "inkjet-fast", .020, 0, 5.05, 11000, 90, **{"in": .04, "out": .12}), clip(12.38, "inkjet-end", .020, 0, 1.0, 9000, 90, **{"in": .05, "out": .3})]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.52, "tracks": T}
def sequin():
    # hundreds of small hard discs brushed by hand: strings of beads being parted, three whole pieces of one recording
    v = [[0, .25], [.12, .8], [.5, 1], [.85, .8], [1, .2]]; T = [["room", 0, 12.6, {"g": .008, "in": .4, "out": .5}], clip(.05, "beads-a", .017, 0, 4.38, 11000, 300, v=v, **{"in": .2, "out": .06}), clip(4.38, "beads-b", .012, 0, 4.24, 6500, 300, **{"in": .05, "out": .06}), clip(8.56, "beads-a", .017, .2, 4.0, 11000, 300, v=[[0, .5], [.4, 1], [.8, .8], [1, .1]], **{"in": .05, "out": .5})]
    return {"dur": 12.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def tilt():
    # a phone being turned in the hand, one recording: in the open when we see the phone, dull and far while we are inside it
    T = [["room", 0, 14., {"g": .007, "in": .4, "out": .5}], clip(.12, "phone-handling", .013, 0, 2.42, 11000, 120, **{"in": .12, "out": .08}), clip(2.5, "phone-handling", .007, 2.4, 6.9, 1700, 90, **{"in": .15, "out": .3}), clip(10.1, "phone-handling", .011, .3, 1.3, 11000, 120, **{"in": .1, "out": .2}), clip(11.75, "phone-handling", .014, 6.8, 2.2, 11000, 120, **{"in": .12, "out": .4})]
    return {"dur": 14., "tail": .3, "drive": 1., "abs": True, "gain": 4.29, "tracks": T}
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
def escalator():
    # one recording of a real escalator, uncut: outside it is quiet, under the steps it is close; the paper bag slides on the plate
    T = [["room", 0, 14., {"g": .008, "in": .2, "out": .3}], ["file", 0, Q + "escalator-ride.ogg", {"g": 1, "r": .026, "len": 14.0, "in": .5, "out": .9, "v": [[0, .45], [.2, .5], [.36, 1], [.9, 1], [1, .45]]}]]
    T += [clip(5.0, "bag-slide", .024, 0, .46, 8000)]
    return {"dur": 14., "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}
def velcro():
    # the strips are pressed together, then peeled in one slow pull; both from real strips
    T = [["room", 0, 13.6, {"g": .008, "in": .4, "out": .5}], clip(1.35, "velcro-press", .016, 0, 1.13, 9000, v=[[0, .3], [.6, 1], [1, .8]]), clip(6.80, "velcro-peel", .046, 0, 4.12, 10000, rate=.965, **{"in": .04, "out": .05})]
    return {"dur": 13.6, "tail": .25, "drive": 1., "abs": True, "gain": 0.8, "tracks": T}
def ice():
    # a car rolling slowly over ice, one recording without a cut: beside the tyre, then heard through the ice; a stud breaking the ice; the tyre leaves
    R_ = lambda t, a, d, r, lp, v, **k: clip(t, "ice-roll", r, a, d, lp, 50, v=v, **k)
    T = [["room", 0, 13.6, {"g": .008, "in": .4, "out": .5}], R_(0., 0., 2.92, .030, 12000, [[0, .35], [.7, .9], [1, 1]], **{"in": .3, "out": .03}), R_(2.9, 2.9, 3.78, .034, 1700, [[0, .7], [.3, 1], [.75, .9], [1, .15]], **{"in": .03, "out": .5})]
    T += [clip(7.75, "ice-bite", .030, 0, 2.3, 11000, 90), R_(11.7, 3.2, 1.85, .030, 11000, [[0, 1], [1, .3]], **{"in": .05, "out": .5})]
    return {"dur": 13.6, "tail": .3, "drive": 1., "abs": True, "gain": 1.4, "tracks": T}
def lock():
    # one front door lock and its key: in, does not turn, out; the right key goes in, turns, the bolt goes back, the door opens
    T = [["room", 0, 15., {"g": .008, "in": .4, "out": .5}], clip(1.50, "key-in-turn", .026, 0, 2.4, 12000, 120), clip(3.98, "key-stuck", .026, 0, 1.4, 11000, 150), clip(5.40, "key-draw", .020, 0, 1.08, 10000, 150)]
    T += [clip(6.76, "key-in-turn", .034, 0, 3.12, 12000, 120, rate=.9), clip(11.56, "bolt-back", .050, 0, .4, 11000, 70), clip(12.22, "door-opens", .032, 0, 1.55, 11000, 60)]
    return {"dur": 15., "tail": .3, "drive": 1., "abs": True, "gain": 1.15, "tracks": T}
def coin():
    # coin tray, the lock letting its chain go, a light chain in the hand, the key back in: a laundry's coin tray, a trolley at a shop, a chain
    T = [["room", 0, 13.2, {"g": .008, "in": .4, "out": .5}], clip(.62, "tray-push", .016, 0, .33, 9000), clip(1.52, "tray-a", .030, 0, .34, 11000, 80), clip(2.75, "tray-push2", .016, 0, .56, 9000), clip(4.57, "cart-lock", .046, 0, .82, 12000, 80)]
    T += [clip(5.12, "chain-hand", .020, 0, 1.78, 12000, 300), clip(7.1, "chain-hand2", .020, 0, 1.63, 12000, 300), clip(9.14, "key-box", .028, 0, .57, 11000, 120), clip(10.48, "tray-b", .040, 0, .47, 11000, 80), clip(10.98, "tray-c", .030, 0, .44, 11000, 80), clip(11.66, "tray-d", .024, 0, .34, 11000, 80)]
    return {"dur": 13.2, "tail": .3, "drive": 1., "abs": True, "gain": 1.2, "tracks": T}
def wash():
    # a jumper in the hands, the knob of a washing machine, its drum turning, a dog sniffing and panting; every one recorded from the thing itself
    T = [["room", 0, 13.2, {"g": .007, "in": .4, "out": .5}], clip(.05, "sweater-a", .018, 0, 1.15, 9000), clip(1.35, "sweater-b", .012, 0, .9, 9000)]
    T.append(clip(2.80, "dial-turn", .028, 0, 1.05, 10000, 100, rate=1.1))
    T += [clip(3.88, "washer-turn", .034, 0, 1.86, 9000, 45, **{"in": .05, "out": .08}), clip(5.72, "sweater-a", .014, 0, .6, 9000), clip(6.5, "sweater-a", .020, 0, 1.0, 9000), clip(8.34, "sweater-d", .012, 0, .7, 9000)]
    T += [clip(8.48, "dog-sniff", .018, 0, 1.15, 9000), clip(9.72, "dog-bark", .030, 0, .55, 6000), clip(10.3, "dog-pant2", .018, 0, 2.75, 9000, 120, **{"in": .1, "out": .3}), clip(10.5, "sweater-c", .010, .1, 1.1, 8000)]
    T += [clip(5.98, "man-gasp", .026, 0, .44, 6500), clip(7.5, "man-sigh", .013, 0, 1.15, 5000), clip(10.95, "man-laugh", .024, 0, 1.45, 5500)]
    return {"dur": 13.2, "tail": .3, "drive": 1., "abs": True, "gain": 1.35, "tracks": T}
def parcel():
    # hands on a cardboard box, its flaps, packing paper, a lipstick turned up, a cat; every one recorded from the thing itself
    T = [["room", 0, 13.2, {"g": .007, "in": .4, "out": .5}], clip(.20, "box-thump", .032, 0, .60, 1800, 35), clip(.52, "box-hands", .014, 0, .75, 9000, 60), clip(1.28, "box-flaps", .026, .2, 1.1, 10000, 60)]
    T += [clip(2.42, "paper-rummage", .024, 0, 2.55, 10000, 120, **{"in": .06, "out": .1})] + [clip(a, "box-knock", .020, 0, .4, 1100, 45) for a in (2.62, 3.46, 4.3)] + [clip(4.96, "paper-settle", .018, 0, 1.0, 9000, 120, v=[[0, 1], [1, .3]])]
    T += [clip(6.55, "sweater-a", .010, 0, .6, 8000), clip(8.02, "lipstick-twist", .016, 0, .74, 9000), clip(9.72, "sweater-c", .010, 0, .6, 8000)]
    T += [clip(10.62, "box-knock", .014, 0, .3, 1500, 45), clip(10.80, "box-hands", .012, .2, .5, 7000, 60), clip(10.75, "purr2", .024, 0, 2.4, 6000, 40, **{"in": .4, "out": .3})]
    T += [clip(1.98, "woman-gasp", .030, 0, .36, 7000), clip(6.18, "woman-sigh", .015, 0, 1.0, 6000), clip(10.42, "cat-trill", .026, 0, .82, 6000), clip(11.5, "girl-giggle", .024, 0, .9, 9000)]
    return {"dur": 13.2, "tail": .3, "drive": 1., "abs": True, "gain": 1.5, "tracks": T}

def trim(n, J):
    """a scene may leave out pieces of its time, TRIM = ((a, b), ...): the sounds move with the picture"""
    import re
    m = re.search(r"^TRIM = (\(.*?\)) *(?:#.*)?$", open(os.path.join(HERE, "s_" + n + ".py")).read(), re.M) if os.path.exists(os.path.join(HERE, "s_" + n + ".py")) else None
    if not m: return J
    C = eval(m[1]); at = lambda t: t - sum(max(0, min(t, b) - a) for a, b in C); J["dur"] = round(at(J["dur"]), 3); T = []
    for q in J["tracks"]:
        if q[0] in ("room", "grain"): q = [q[0], round(at(q[1]), 3), round(at(q[2]), 3), *q[3:]]
        else:
            o = dict(q[3]) if isinstance(q[-1], dict) else {}; t = q[1]; cut = next((b - t for a, b in C if a <= t < b), 0.); L = o.get("len")
            if L: e = at(t + L) - at(t); o["from"] = round(o.get("from", 0) + cut, 3); o["len"] = round(e, 3); o["out"] = min(o.get("out", .1), max(.02, e * .4)); o["in"] = min(o.get("in", .01), max(.003, e * .4))
            if L and o["len"] < .05: continue
            q = [q[0], round(at(t), 3), q[2], o]
        T.append(q)
    J["tracks"] = T; return J
if __name__ == "__main__":
    n = sys.argv[1]; json.dump(trim(n, globals()[n]()), open(os.path.join(HERE, "..", "data", n + "-sound.json"), "w")); print(n, "ok")
