"""Knitted things out of clay: every stitch is a real bump, colours follow a chart."""
from kit import *
import numpy as np
def stitch(u, w):
    """height of a knitted V in its cell, u across, w up"""
    h = np.zeros_like(u)
    for k in (-1, 0, 1):
        for s in (-1, 1):
            x = u - (.5 + s * .245); y = w - .5 - k; a = math.radians(24) * -s; p, q = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a); d = (p / .235) ** 2 + (q / .70) ** 2; h = np.maximum(h, np.sqrt(np.clip(1 - d, 0, 1)))
    return h
def knit(c, a, b, side, front, na, nr, chart, mats, rib=lambda j: False, dep=.075, p=2.6, sub=5, name="knit", close=(False, False), seed=0.):
    """a knitted tube: centre c(v), half width a(v) along side(v), half depth b(v) along front(v), v 0..1 over nr rows of na stitches; chart(i, j) -> number in mats"""
    n, m = na * sub, nr * sub + 1; th = np.linspace(0, 2 * np.pi, 1441); X = np.sign(np.cos(th)) * np.abs(np.cos(th)) ** (2 / p); Y = np.sign(np.sin(th)) * np.abs(np.sin(th)) ** (2 / p); V = np.zeros((m, n, 3))
    for r in range(m):
        v = r / (m - 1); av, bv = a(v), b(v); s = np.concatenate([[0], np.cumsum(np.hypot(np.diff(X * av), np.diff(Y * bv)))]); q = np.interp(np.linspace(0, s[-1], n, endpoint=False), s, np.arange(1441)); x, y = np.interp(q, np.arange(1441), X) * av, np.interp(q, np.arange(1441), Y) * bv
        tx, ty = np.roll(x, -1) - np.roll(x, 1), np.roll(y, -1) - np.roll(y, 1); l = np.hypot(tx, ty) + 1e-9; nx, ny = ty / l, -tx / l; u = (np.arange(n) % sub + .5) / sub; j = min(nr - 1, r // sub); w = np.full(n, (r % sub) / sub if r < m - 1 else 1.)
        h = np.sqrt(np.clip(1 - ((u - .5) / .52) ** 2, 0, 1)) * (.9 + .1 * np.sin(np.arange(n) * 1.7 + r)) if rib(j) else stitch(u, w); h = h * dep; i = np.arange(n) // sub; h = h * (1 + .16 * np.sin(i * 12.9 + j * 7.3 + seed)); x, y = x + nx * h, y + ny * h
        C, S, F = (np.array(f(v), float) for f in (c, side, front)); V[r] = C + x[:, None] * S + y[:, None] * F
    G = np.arange(m * n).reshape(m, n); g2 = np.roll(G, -1, 1); F = np.stack([G[:-1], g2[:-1], g2[1:], G[1:]], -1).reshape(-1, 4); P = V.reshape(-1, 3); T = []
    me = D.meshes.new(name); caps = [tuple(int(k) for k in G[0][::-1])] * close[0] + [tuple(int(k) for k in G[-1])] * close[1]; me.from_pydata(P.tolist(), [], F.tolist() + caps); [me.materials.append(k) for k in mats]
    J, I = np.divmod(np.arange(len(F)), n); mi = np.array([chart(i // sub, j // sub) for j, i in zip(J, I)] + [0] * len(caps), "i4"); me.polygons.foreach_set("material_index", mi); me.polygons.foreach_set("use_smooth", np.ones(len(mi), bool)); me.update()
    b_ = bmesh.new(); b_.from_mesh(me); bmesh.ops.recalc_face_normals(b_, faces=b_.faces); b_.to_mesh(me); b_.free(); return me
def fair(i, j, top, per=8):
    """a small winter pattern below row `top`: dots, a zigzag, dots"""
    k = top - j; z = abs((i % per) - per // 2)
    if k in (0, 12): return 1 if i % 2 == 0 else 0
    if 2 <= k <= 10:
        if k - 2 == z or k - 2 == z + 1: return 1
        if k - 4 == z and z < 4: return 2
        if 10 - k == per // 2 - z and z >= 1 and k > 6: return 1
    return 0
