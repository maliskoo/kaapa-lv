"""stitched nylon panel blown up from inside: gives data/puffer.npz (offsets of a grid), used by s_zipper.py"""
from kit import *
import numpy as np, time
s = reset(300, 300, 8); nx, ny = 121, 337; W, H = 21.8, 68.; Q = 9.5
me = grid(nx, ny, "p"); X = np.linspace(0, W, nx)[None].repeat(ny, 0).ravel(); Y = np.linspace(-34, 34, ny)[:, None].repeat(nx, 1).ravel(); rng = np.random.default_rng(5)
ph = ((Y + 3.1) / Q) % 1; near = np.minimum(ph, 1 - ph) * Q; Z = .5 * np.minimum(near, 2) + rng.normal(0, .012, X.size); setv(me, np.stack([X, Y, Z], 1)); o = obj("p", me)
vg = o.vertex_groups.new(name="pin"); row = np.round((np.round((Y + 3.1) / Q) * Q - 3.1 + 34) / 68 * (ny - 1)).astype(int); r = np.arange(X.size) // nx; pin = (r == row) | (X < .01) | (X > W - .01); vg.add([int(i) for i in np.where(pin)[0]], 1., "REPLACE")
c = o.modifiers.new("c", "CLOTH"); t = c.settings; t.quality = 6; t.mass = .15; t.tension_stiffness = 22; t.compression_stiffness = 22; t.shear_stiffness = 6; t.bending_stiffness = .35; t.tension_damping = 8; t.compression_damping = 8; t.air_damping = 2.; t.vertex_group_mass = "pin"; t.use_pressure = True; t.uniform_pressure_force = 5.; t.shrink_min = -.17; t.effector_weights.gravity = .15; c.collision_settings.use_self_collision = False
s.gravity = (0, -9.8, 0); s.frame_end = 70; c.point_cache.frame_end = 70; t0 = time.time()
for f in range(1, 71): s.frame_set(f)
ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; co = np.empty(X.size * 3, "f4"); ev.vertices.foreach_get("co", co); co = co.reshape(-1, 3); print(round(time.time() - t0, 1), "s", co.min(0), co.max(0)); np.savez_compressed(os.path.join(HERE, "..", "data", "puffer.npz"), co=co.astype("f2"), nx=nx, ny=ny)
