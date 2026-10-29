"""Soft crepuscular rays (smooth alpha, additive). 960x520, sun at (480, 260)."""
from pathlib import Path
import math, random
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
W, H, SX, SY = 960, 520, 480, 260
rng = random.Random(3)
# few, irregular, soft beams (a symmetric sunburst reads like a rising-sun flag - avoid)
rays = [(math.radians(a), rng.uniform(0.03, 0.09), rng.uniform(0.25, 0.9)) for a in (-168, -151, -139, -118, -97, -84, -62, -41, -27, -12)]
ys, xs = np.mgrid[0:H, 0:W]
dx, dy = xs - SX, ys - SY
ang = np.arctan2(dy, dx)
dist = np.hypot(dx, dy)
v = np.zeros((H, W))
for a, wdt, st in rays:
    d = np.abs(np.angle(np.exp(1j * (ang - a))))
    v = np.maximum(v, st * np.clip(1 - d / wdt, 0, 1) ** 1.5)
length = 260 + 200 * np.abs(np.sin(ang * 3.7))                     # uneven beam lengths
v *= np.clip(1 - dist / length, 0, 1) ** 1.4 * np.clip(dist / 20, 0, 1)
img = np.zeros((H, W, 4), np.uint8)
img[..., 0], img[..., 1], img[..., 2] = 255, 200, 140
img[..., 3] = (v * 55).astype(np.uint8)
Image.fromarray(img, "RGBA").save(ROOT / "assets/valley/rays.png")
print("rays ok")
