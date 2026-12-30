"""Still: the same external drive on three plinths, each as tall as its price. Prices with date in ROWS."""
from kit import *
import numpy as np
DUR = 1; SPP = 96; SIZE = (1080, 1350); S = {}
ROWS = [("Multicore", 301.50), ("M79", 421.00), ("Euronics", 494.99)]          # Samsung T9 2 TB, MU-PG2T0B/EU, 29 Dec 2026
W, G, K = 3.35, .16, 1 / 58.
def ssd(m, dark, metal):
    E = link(D.objects.new("ssd", None)); b = obj("body", prism(rrect(5.8, 8.8, .75, 16), 0, 1.35, "b", .30, 8), m, 40, E)
    for i in range(27): y = -3.9 + i * .30; g = obj("g", box(4.9, .085, .06, .02, 2), dark, None, E); g.location = (0, y, 1.35)      # moulded grip lines
    p = obj("port", prism(rrect(.95, .34, .165, 10), -.02, .3, "p", 0), mat("hole", (.004, .004, .005), .6), None, E); p.rotation_euler = (math.pi / 2, 0, 0); p.location = (0, -4.38, .66); r = obj("rim", prism(rrect(1.08, .47, .23, 10), 0, .035, "r", .012, 2), metal, 40, E); r.rotation_euler = (math.pi / 2, 0, 0); r.location = (0, -4.385, .66)
    l = obj("led", lathe([(0, .02), (.05, .015), (.055, -.05)], 24), mat("led", (1, 1, 1), .3, 0, Emission_Color=hexc("#9cc8ff"), Emission_Strength=8.), 60, E); l.rotation_euler = (math.pi / 2, 0, 0); l.location = (1.15, -4.40, .66); return E
def scene():
    world("studio", .55, rot=2.6, tint=(1., .99, .97)); bpy.context.scene.render.film_transparent = True; vs = bpy.context.scene.view_settings; vs.view_transform = "Khronos PBR Neutral"; vs.look = "None"
    blue = grime(mat("paint", "#1f6bdb", .42, 0, Specular_IOR_Level=.5), 1.6, .06, .05); deep = grime(mat("paint2", "#0f2a5c", .42, 0), 1.6, .06, .05); wh = mat("white", "#f7f9fd", .45); rb = grime(mat("rubber", "#16181c", .62), 3., .06, .06); gr = mat("grip", "#0b0c0e", .7); st = mat("steel", (.7, .71, .74), .25, 1.)
    for i, (shop, p) in enumerate(ROWS):
        x = (i - 1) * (W + G); h = p * K; o = obj("plinth", prism(rrect(W, 4.4, .10, 6), 0, h, "p", .05, 3), blue if i else deep, 40); o.location.x = x
        t = f"{p:.2f}".replace(".", ",") + " €"; me = text(t, .50, "kaapa-pdf-display.ttf", .035, .003, .96); w = max(v.co.x for v in me.vertices) - min(v.co.x for v in me.vertices); k = min(1.2, 2.66 / w)
        for me_, z, s_ in ((me, h - .88, k), (text(shop, .27, "kaapa-pdf-bold.ttf", .03, .002, 1.02), h - .36, 1.)): q = obj("t", me_, wh, 40); q.rotation_euler = (math.pi / 2, 0, 0); q.scale = (s_, s_, 1); q.location = (x, -2.2, z)
        e = ssd(rb, gr, st); e.scale = (.335,) * 3; e.location = (x + (.05, -.06, .04)[i], .0, h); e.rotation_euler = (0, 0, (-.30, .16, -.12)[i])
    f = obj("floor", box(160, 160, .1), mat("floor", (.8, .8, .8), .9)); f.location.z = -.05; f.is_shadow_catcher = True
    area((-13, -11, 15), (0, 0, 5), 4, 1500, (1, .97, .92)); area((14, -10, 8), (0, 0, 4), 9, 260, (.88, .94, 1)); area((0, 9, 16), (0, 0, 7), 8, 420, (1, 1, 1)); S["cam"] = Cam(30)
def frame(t): S["cam"].at((-3.2, -27, 12.2), (.12, 0, 5.95), 30., focus=(0, -2, 6), fstop=2.2)
