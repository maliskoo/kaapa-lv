"""python3 blend/grade.py dot|pile|jeans|adapter: finishing touch on a still (transparent PNG in, transparent PNG out)"""
import sys, numpy as np; from PIL import Image
n = sys.argv[1]; a = np.asarray(Image.open(f"out/{n}-0.png").convert("RGBA")).astype(float) / 255; rgb, al = a[..., :3], a[..., 3:]
if n == "dot":                                    # marker colour back to the section's yellow, blacks a little deeper
    m = np.clip((rgb[..., 0] - rgb[..., 2] - .10) / .12, 0, 1)[..., None]; lum = (rgb @ [.3, .59, .11])[..., None]; k = np.clip((rgb - .035) / .965, 0, 1) ** 1.12; rgb = k * (1 - m) + np.clip(np.array([1., .785, .08]) * np.clip(lum / .72, 0, 1.25), 0, 1) * m
if n in ("fibres", "puffer"):                                 # lighter shadow on the red, objects untouched
    k = np.clip(rgb.max(2, keepdims=True) * al / .35, 0, 1); al = al * (.55 + .45 * k)
if n == "jack": al = np.where((al < .985) & (rgb.max(2, keepdims=True) < .10), al * .52, al)          # softer double shadow
if n == "pile": rgb = np.clip((rgb - .02) / .93, 0, 1)
Image.fromarray((np.concatenate([rgb, al], 2) * 255).round().astype("u1")).save(f"out/{n}-final.png")
