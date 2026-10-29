"""Prologue look test v2: Sahyadri valley at dawn, 960x540 ("hi-bit" pixel art).

Drawn from scratch with reference photos as guides (art_src/refs/, refs_sheet2.jpg):
  - Rajgad / Torna: rocky balekilla crag on top, long machi ridges with walls
    snaking along them, round burujs (bastions)
  - Harishchandragad / Konkan Kada: sheer cliffs striped with basalt layers
  - Lingana: needle pinnacle; ranges layered into haze
  - Konkan village: clay-tile roofs, mango groves, haystacks; temple + deepmal

Style rules (after feedback that v1 was grainy):
  - clean clusters of flat colour, no random single-pixel speckle
  - no ordered dithering on large areas; soft things (mist, rays, sky) use
    smooth alpha instead
  - shape first: big readable silhouettes, detail concentrated where the eye goes

Run: python3 art_src/make_valley.py   -> assets/valley/*.png
"""
from pathlib import Path
import json
import math
import random
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/valley"
PREV = ROOT / "art_src/preview"
OUT.mkdir(parents=True, exist_ok=True)
PREV.mkdir(parents=True, exist_ok=True)

SW, SH = 960, 540          # screen (art pixels)
W, H = 1200, 540           # layer size (wider for the pan)
rng = random.Random(11)


def C(s, a=255):
    s = s.lstrip("#")
    return np.array([int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a], np.uint8)


def mix(a, b, t):
    return (a.astype(float) * (1 - t) + b.astype(float) * t).astype(np.uint8)


def layer():
    return np.zeros((H, W, 4), np.uint8)


def save(arr, name):
    Image.fromarray(arr, "RGBA").save(OUT / f"{name}.png")


# ------------------------------------------------------------------ noise + profiles

def value_noise(n, wavelength, seed):
    r = random.Random(seed)
    pts = [r.uniform(-1, 1) for _ in range(n // wavelength + 3)]
    out = np.zeros(n)
    for x in range(n):
        i, f = divmod(x / wavelength, 1)
        i = int(i)
        f = (1 - math.cos(f * math.pi)) / 2
        out[x] = pts[i] * (1 - f) + pts[i + 1] * f
    return out


def ridge(points, amps, seed):
    """Surface y per x: polyline through control points + layered smooth noise.
    amps: [(amplitude, wavelength), ...]"""
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    base = np.interp(np.arange(W), xs, ys)
    for k, (a, wl) in enumerate(amps):
        base = base + a * value_noise(W, wl, seed + k)
    return np.round(base).astype(int)


def facing(h, span=5):
    """+1 where the surface falls away to the right (faces the sun), -1 left, 0 flat."""
    f = np.zeros(W)
    for x in range(W):
        a = h[max(0, x - span)]
        b = h[min(W - 1, x + span)]
        f[x] = (b - a) / (2 * span)
    return f


def paint_range(arr, h, lit, mid, shade, deep, rim, depth=120, rock=None, rock_zones=(),
                strata=None, shrubs=None, gullies=0, seed=0, spurs=0, apex=None):
    """Fill a mountain range below surface h with flat planes:
    lit planes facing the sun (right), shaded planes facing away, darker with depth.
    rock_zones: list of (x0, x1, y_bottom) where the face is bare basalt down to y_bottom."""
    r = random.Random(seed)
    f = facing(h)
    for x in range(W):
        top = max(h[x], 0)
        if top >= H:
            continue
        fx = f[x]
        plane = lit if fx > 0.35 else (shade if fx < -0.35 else mid)
        col = np.empty((H - top, 4), np.uint8)
        for i, y in enumerate(range(top, H)):
            d = y - top
            c = plane if d < depth * 0.45 else (mid if plane is lit else shade) if d < depth else deep
            if spurs and d > 4:
                # spurs radiating down from the summit (apex): constant along rays,
                # so each ridge widens as it descends; sunlit on its right flank
                ax, ay = apex if apex else (x, y - 400)
                tt = (x - ax) / (y - ay + 40.0)
                k = tt * spurs
                idx = math.floor(k)
                jitter = 0.35 * math.sin(idx * 12.9898 + seed)
                ph = (k + jitter + 0.05 * math.sin(y / 9.0 + idx * 3.1)) % 1.0
                width = 0.16 + 0.12 * (0.5 + 0.5 * math.sin(idx * 7.31 + seed))   # uneven spur widths
                c = lit if ph < width else (shade if ph > 0.78 else mid)
                if d > depth:
                    c = mix(c, deep, 0.55)
            col[i] = c
        arr[top:, x] = col
        arr[top, x] = rim if fx > -0.2 else mix(rim, plane, 0.5)
    # bare rock faces with basalt strata and cracks
    if rock is not None:
        rlit, rmid, rshade, rline = rock
        for x0, x1, yb in rock_zones:
            for x in range(max(0, x0), min(W, x1)):
                top = h[x] + 1
                fx = f[x]
                base = rlit if fx > 0.3 else (rshade if fx < -0.3 else rmid)
                for y in range(top, min(yb, H)):
                    c = base
                    wav = int(round(1.5 * math.sin(x / 17.0 + y * 0.05)))
                    if strata and (y + wav) % strata == 0 and r.random() > 0.15:
                        c = rline
                    arr[y, x] = c
            # vertical cracks
            for _ in range(max(1, (x1 - x0) // 9)):
                cx = r.randint(x0, x1 - 1)
                if not 0 <= cx < W:
                    continue
                y0 = h[cx] + r.randint(2, 6)
                ln = r.randint(6, max(7, (yb - y0) // 2)) if yb > y0 + 7 else 0
                for k in range(ln):
                    yy = y0 + k
                    xx = cx + (k // 7) * r.choice([0, 0, 1, -1])
                    if 0 <= xx < W and yy < min(yb, H):
                        arr[yy, xx] = rline
    # gullies: dark creases running down from saddles in the ridgeline
    for _ in range(gullies):
        gx = r.randint(20, W - 20)
        # walk to the nearest local minimum of the surface (a saddle)
        for _ in range(40):
            if h[gx - 1] > h[gx]:
                gx -= 1
            elif h[gx + 1] > h[gx]:
                gx += 1
            else:
                break
        gx = min(max(gx, 3), W - 4)
        y0 = h[gx] + 3
        ln = r.randint(25, 70)
        for k in range(ln):
            yy = y0 + k
            if yy >= H:
                break
            wdt = 1 + k // 22
            off = int(round(3 * math.sin(k / 9.0 + gx)))
            for dx in range(-wdt + 1, wdt):
                xx = gx + off + dx
                if 0 <= xx < W and arr[yy, xx, 3]:
                    arr[yy, xx] = shade if dx <= 0 else mix(shade, deep, 0.5)
    # shrub clusters (small blobs, not speckle)
    if shrubs:
        sc_dark, sc_light, count = shrubs
        for _ in range(count):
            x = r.randint(2, W - 6)
            y = r.randint(int(h[x]) + 4, min(H - 3, int(h[x]) + depth))
            if not arr[y, x, 3]:
                continue
            w = r.randint(2, 4)
            for dx in range(w):
                arr[y, x + dx] = sc_dark
                if dx > 0 and dx < w - 1:
                    arr[y - 1, x + dx] = sc_light if r.random() < 0.7 else sc_dark


# ------------------------------------------------------------------ palette (dawn, sun behind-right)
SKY_HAZE = C("e9a98c")

# ================================================================== far ranges (aerial perspective)
# Feedback: flat purple bands with drawn gully lines looked artificial.
# Now: each range fades smoothly from its own tone at the ridge into the warm
# valley haze below (aerial perspective), with soft light on sun-facing slopes.
ranges = []
FAR_DEFS = [
    # points, (ridge tone, haze tone, lit tone, rim), noise
    ([(0, 236), (140, 206), (260, 222), (420, 186), (520, 198), (700, 176), (860, 204), (1000, 184), (1200, 211)],
     ("a7a9c8", "efcfc0", "e6c2bc", "fff0d8"), [(8, 40), (3, 13)]),
    ([(0, 262), (120, 232), (200, 242), (330, 200), (380, 214), (520, 232), (640, 208), (760, 224), (900, 194), (980, 210), (1200, 232)],
     ("8a92b8", "dcc0bc", "c8aab8", "ffe2c4"), [(10, 45), (4, 11)]),
    ([(0, 292), (90, 262), (240, 276), (300, 248), (326, 232), (334, 206), (342, 230), (380, 262), (560, 272), (700, 250),
      (820, 268), (1000, 244), (1200, 272)],
     ("6f7fa4", "c4b4bc", "a69cb4", "ffd8b0"), [(9, 50), (3, 9)]),
]
for i, (pts, cols, amps) in enumerate(FAR_DEFS):
    arr = layer()
    h = ridge(pts, amps, seed=100 + i)
    ridge_c, haze_c, lit_c, rim_c = (C(c).astype(float) for c in cols)
    f = facing(h, span=8)
    for x in range(W):
        top = max(h[x], 0)
        n = H - top
        t = np.clip(np.arange(n) / 120.0, 0, 1) ** 0.8          # fade into haze with depth
        col = ridge_c[None, :] * (1 - t[:, None]) + haze_c[None, :] * t[:, None]
        if f[x] > 0.25:                                          # sun-facing slope: warmer, lighter
            k = np.clip(1 - np.arange(n) / 40.0, 0, 1)[:, None] * min(1.0, f[x]) * 0.55
            col = col * (1 - k) + lit_c[None, :] * k
        arr[top:, x, :3] = col[:, :3].astype(np.uint8)
        arr[top:, x, 3] = 255
        arr[top, x, :3] = rim_c[:3].astype(np.uint8) if f[x] > -0.3 else ((rim_c[:3] + ridge_c[:3]) / 2).astype(np.uint8)
    save(arr, f"range{i}")
    ranges.append(h)

# ================================================================== hero: fort mountain in monsoon green
# Feedback: the striped grey crag looked like a beehive; the face needed the lush
# green + dark basalt bands + tiered waterfalls of the Jawali/Satara ghats.
hero = layer()
HERO_PTS = [(0, 372), (90, 330), (200, 286), (300, 258), (380, 244),         # left machi rising
            (440, 236), (466, 224), (478, 204), (494, 184), (516, 170),         # balekilla (irregular crown)
            (532, 172), (548, 162), (566, 166), (588, 174), (604, 192), (614, 216), (632, 232),
            (700, 238), (780, 246), (850, 240), (872, 252), (884, 262),         # right machi + spur
            (900, 300), (912, 340), (940, 372), (1000, 392), (1200, 410)]
hh = ridge(HERO_PTS, [(4, 30), (2, 9)], seed=7)
crag = ridge(HERO_PTS, [(2.5, 9), (1, 4)], seed=8)
hh[466:620] = crag[466:620]
LUSH_LIT, LUSH_MID, LUSH_SH, LUSH_DEEP = C("86b24e"), C("5f9346"), C("427446"), C("335e40")
paint_range(hero, hh, lit=LUSH_LIT, mid=LUSH_MID, shade=LUSH_SH, deep=LUSH_DEEP, rim=C("ffd890"),
            depth=150, shrubs=(C("2f5a3a"), C("7aa850"), 1400), gullies=8, seed=9, spurs=3.2, apex=(545, 150))

# --- basalt cliff bands across the face (Jawali ghats): dark rock with rain
#     streaks, green moss lip on top and a grass fringe hanging over the edge
ROCK_L, ROCK_M, ROCK_D, ROCK_XD = C("6c665e"), C("4e4c4c"), C("3a3a3e"), C("2a2a30")
streak = value_noise(W, 9, 51) + 0.5 * value_noise(W, 4, 52)
BANDS = [(34, 11, 0.85), (78, 14, 0.7), (122, 10, 0.55)]     # (offset below ridge, thickness, continuity)
band_rows = {}
for bi, (off, thick, cont) in enumerate(BANDS):
    gaps = value_noise(W, 37, 60 + bi)
    for x in range(250, 900):
        if gaps[x] < (cont - 1) * 2.2 + 0.05:                  # broken where gullies / vegetation take over
            continue
        y0 = int(hh[x] + off + 5 * math.sin(x / 41.0 + bi) + 2 * math.sin(x / 13.0))
        th = max(3, int(thick * (0.5 + 0.5 * (0.5 + 0.5 * gaps[x]))) + int(2 * math.sin(x / 19.0 + bi * 2)))
        f_ = (hh[min(W - 1, x + 6)] - hh[max(0, x - 6)]) / 12
        for k in range(th):
            y = y0 + k
            if not (0 <= y < H) or not hero[y, x, 3]:
                continue
            s_ = streak[x]
            c = ROCK_M
            if s_ > 0.75:
                c = ROCK_L if f_ > -0.2 else ROCK_M                  # pale rain streaks on lit faces
            elif s_ < -0.6:
                c = ROCK_D
            if k < 3 and rng.random() < 0.25:
                c = LUSH_SH                                          # vegetation creeping over the rock
            if k >= th - 2:
                c = ROCK_XD                                          # shadow under the overhang
            hero[y, x] = c
        band_rows[(bi, x)] = (y0, th)
        # moss lip + overhanging grass
        if 0 <= y0 - 1 < H:
            hero[y0 - 1, x] = LUSH_LIT if f_ > -0.2 else LUSH_MID
        if rng.random() < 0.35 and 0 <= y0 + 1 < H:
            hero[y0 + 1, x] = LUSH_MID
            if rng.random() < 0.4:
                hero[y0 + 2, x] = LUSH_SH

# --- Balekilla: an irregular crown of basalt blocks with vertical fractures,
#     green on the ledges; light from the sunrise side (right)
CRAG_BASE = 238
x = 466
cols = []
while x < 620:
    w_ = rng.randint(6, 16)
    cols.append((x, min(620, x + w_)))
    x += w_
for ci, (x0, x1) in enumerate(cols):
    u = ((x0 + x1) / 2 - 545) / 75.0
    tone = 0.5 + 0.45 * u + rng.uniform(-0.06, 0.06)
    crack_len = rng.randint(10, 45)
    for x in range(x0, x1):
        top = hh[x] + 1
        for y in range(top, CRAG_BASE + int(6 * math.sin(x / 11.0))):
            if not (0 <= y < H):
                continue
            d = y - top
            l = tone - d * 0.003
            if x == x0 and d < crack_len:
                c = ROCK_XD                                          # fracture, dies out downward
            elif l > 0.78:
                c = C("b09a86")
            elif l > 0.56:
                c = C("857a74")
            elif l > 0.36:
                c = C("625e64")
            else:
                c = C("484652")
            if x == x1 - 1 and l > 0.4:
                c = mix(c, C("d0b498"), 0.35)                        # lit block edge
            hero[y, x] = c
    # ledges: short horizontal breaks with moss, staggered per block
    for k in range(rng.randint(0, 2)):                               # mossy ledge patches, irregular
        ly = hh[x0] + 1 + rng.randint(10, 55)
        lx0 = x0 + rng.randint(0, 4)
        for x in range(lx0, min(x1 + rng.randint(0, 6), 618)):
            if ly < CRAG_BASE - 2:
                hero[ly, x] = mix(ROCK_XD, LUSH_SH, 0.3)
                if rng.random() < 0.7:
                    hero[ly - 1, x] = LUSH_MID
                if rng.random() < 0.3:
                    hero[ly - 2, x] = LUSH_LIT
# green crown on the very top of the balekilla
for x in range(468, 618):
    if rng.random() < 0.6:
        for k in range(rng.randint(1, 3)):
            hero[hh[x] + 1 + k, x] = LUSH_MID if k == 0 else LUSH_SH

# --- Fort walls along the machis and around the balekilla, with burujs
hp = hero
WALL, WALL_DK, WALL_LIT = C("3e3c48"), C("2a2932"), C("e0a878")
wall_spans = [(300, 466, 4), (620, 880, 4), (480, 608, 3)]
burujs = [300, 356, 412, 462, 624, 690, 750, 812, 876, 486, 602]
for x0, x1, wh in wall_spans:
    for x in range(x0, x1):
        base = hh[x]
        nb = min(abs(x - b) for b in burujs)
        is_b = nb <= 4
        hgt = wh + (3 if is_b else 0) + (1 if nb <= 2 else 0)
        for k in range(hgt):
            hp[base - k, x] = WALL_DK if k < 2 or (is_b and nb == 4) else WALL
        top = base - hgt
        if not is_b and x % 3 != 2:
            hp[top, x] = WALL
            hp[top - 1, x] = WALL_LIT if x % 3 == 0 else WALL
        else:
            hp[top, x] = WALL_LIT
gx = 720                                                             # Mahadarwaja
for y in range(hh[gx] - 6, hh[gx]):
    for x in range(gx - 2, gx + 3):
        if not (y == hh[gx] - 6 and abs(x - gx) == 2):
            hp[y, x] = C("14131a")
FORT_FLAG = (548, int(hh[548]) - 3 - 14)
save(hero, "hero")

# ================================================================== waterfalls (animated overlay on the hero)
# Tiered falls like the Satara ghats: plunge -> splash on a ledge -> short cascade -> plunge.
FX0, FY0, FW_, FH_ = 360, 200, 420, 240                              # overlay region in hero coords
NF = 6


def fall_path(x, y_start, tiers):
    """Return segments [(kind, x, y0, y1, w)], kind: 'fall' | 'cascade'."""
    segs, y = [], y_start
    for i, (drop, w) in enumerate(tiers):
        segs.append(("fall", x, y, y + drop, w))
        y += drop
        if i < len(tiers) - 1:
            shift_ = rng.choice([-6, -4, 4, 6])
            segs.append(("cascade", x, y, y + 6, shift_))
            x += shift_
            y += 6
    return segs


FALLS = [fall_path(500, int(hh[500]) + 40, [(30, 4), (26, 5), (34, 6)]),     # main fall below the balekilla
         fall_path(406, int(hh[406]) + 30, [(18, 2), (22, 3)]),             # thin threads on the machis
         fall_path(664, int(hh[664]) + 32, [(26, 2), (16, 2), (20, 3)]),
         fall_path(746, int(hh[746]) + 36, [(14, 2), (24, 2)])]
frames = np.zeros((FH_, FW_ * NF, 4), np.uint8)
spray_pts = []
for segs in FALLS:
    for kind, x, y0, y1, w in segs:
        if kind == "fall":
            spray_pts.append((x, y1, w))
for f in range(NF):
    fr = np.zeros((FH_, FW_, 4), np.uint8)
    for segs in FALLS:
        for kind, x, y0, y1, w in segs:
            if kind == "fall":
                for y in range(y0, y1):
                    t = (y - y0) / max(1, y1 - y0)
                    ww = w + int(t * 1.5)                            # widens slightly as it falls
                    for dx in range(-ww, ww + 1):
                        X, Y = x + dx - FX0, y - FY0
                        if not (0 <= X < FW_ and 0 <= Y < FH_):
                            continue
                        edge = abs(dx) / max(ww, 1)
                        flow = ((y - f * 4 + (dx * 7) % 5) % 9) / 9.0     # streaks moving down
                        if edge > 0.8:
                            c = (176, 196, 214, 170)
                        elif flow < 0.45:
                            c = (246, 250, 252, 240)
                        else:
                            c = (214, 228, 238, 230)
                        fr[Y, X] = c
            else:                                                    # little cascade over the ledge
                for k in range(y1 - y0):
                    xx = x + int(w * k / max(1, y1 - y0))
                    for dx in (-1, 0, 1):
                        X, Y = xx + dx - FX0, y0 + k - FY0
                        if 0 <= X < FW_ and 0 <= Y < FH_:
                            fr[Y, X] = (236, 244, 248, 230) if (k + f) % 2 else (200, 216, 228, 220)
    # splash + soft spray at each plunge (smooth alpha, breathing a little per frame)
    for x, y, w in spray_pts:
        rx, ry = w * 3 + 3, w + 2
        for yy in range(y - ry, y + ry + 1):
            for xx in range(x - rx, x + rx + 1):
                X, Y = xx - FX0, yy - FY0
                if not (0 <= X < FW_ and 0 <= Y < FH_):
                    continue
                d = ((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2
                if d < 1:
                    a = int((1 - d) ** 1.5 * (150 + 30 * math.sin(f / NF * math.tau + x)))
                    if a > fr[Y, X, 3]:
                        fr[Y, X] = (240, 246, 250, a)
    frames[:, f * FW_:(f + 1) * FW_] = fr
save(frames, "falls")
FALLS_POS = (FX0, FY0, FW_, NF)

# ================================================================== valley (near hills, fields, river, road)
val = layer()
vh = ridge([(0, 330), (140, 344), (300, 356), (500, 362), (700, 358), (900, 350), (1080, 336), (1200, 326)],
           [(3, 40), (1, 11)], seed=31)
paint_range(val, vh, lit=C("6c9a50"), mid=C("5a8a4a"), shade=C("4a7646"), deep=C("3e6640"),
            rim=C("ffd890"), depth=200, shrubs=(C("3c6a3e"), C("7aa85a"), 300), seed=32)

# terraced paddies: perspective bands with tree-lined bunds, muted harmonious greens
FIELD = [C("8ab45e"), C("7ea858"), C("98bc66"), C("a6b860"), C("74a052"), C("b0b868")]
y = 366
bands = []
while y < 530:
    hgt = 3 + (y - 366) // 22
    bands.append((y, hgt))
    y += hgt + 1
for bi, (by, hgt) in enumerate(bands):
    edges = []
    ex = rng.randint(-40, 0)
    while ex < W:
        edges.append(ex)
        ex += rng.randint(40, 90) + hgt * 6
    left = 40 + int(30 * math.sin(by / 11.0))
    right = W - 60 + int(30 * math.sin(by / 9.0))
    for yy in range(by, by + hgt):
        for x in range(left, right):
            if yy < vh[x] + 6:
                continue
            plot = sum(1 for e in edges if e + (yy - by) < x)
            key = (bi * 7 + plot * 13) % 17
            if key in (3, 11):
                continue                                             # leave as grassland
            if (yy - by) == 0 and x in edges:
                continue
            val[yy, x] = FIELD[(bi * 3 + plot * 2 + plot // 3) % len(FIELD)]
            if any(abs(x - e - (yy - by)) == 0 for e in edges):
                val[yy, x] = C("5e8a48")                             # plot boundary
    for x in range(left, right):                                     # bund line
        if by - 1 > vh[x] + 6:
            val[by - 1, x] = C("5e8a48")
    # a few trees along this bund
    for _ in range(rng.randint(0, 3)):
        tx = rng.randint(left + 10, right - 10)
        ty = by - 1
        r = 2 + hgt // 3
        for dy in range(-r * 2, 1):
            for dx in range(-r, r + 1):
                if dx * dx + (dy + r) * (dy + r) <= r * r:
                    val[ty + dy, tx + dx] = C("3c6a3e") if dx < 1 else C("5c8a4c")

# road: ochre dirt track from the village toward the right
for yy in range(372, 540):
    t = (yy - 372) / 168
    cx = 300 + 560 * t ** 1.3
    wdt = 1 + t * 7
    for x in range(int(cx - wdt), int(cx + wdt) + 1):
        if 0 <= x < W:
            val[yy, x] = C("c8a070") if abs(x - cx) < wdt - 1 else C("9a7454")
ROAD = lambda t: (330 + 520 * t ** 1.3, 408 + 132 * t)

# river: clearly water - sandbanks, sky reflection, glints
RIVER = []
for yy in range(362, 540):
    t = (yy - 362) / 178
    cx = 600 - 300 * math.sin(t * 2.0) + t * 30
    wdt = 4 + t * 54
    RIVER.append((yy, cx, wdt))
WATER = [C("f6d6b4"), C("b8b4d4"), C("8ea2d0"), C("6c86c0"), C("5470ac")]
for yy, cx, wdt in RIVER:
    t = (yy - 362) / 178
    for x in range(int(cx - wdt) - 3, int(cx + wdt) + 4):
        if not 0 <= x < W:
            continue
        d = abs(x - cx)
        if d > wdt + 1:
            val[yy, x] = C("d8c094")                                 # sandbank
        elif d > wdt:
            val[yy, x] = C("6a6070")                                 # wet edge
        else:
            k = min(len(WATER) - 1, int(t * 3.2 + (d / max(wdt, 1)) * 1.3))
            val[yy, x] = WATER[k]
glints = []
for _ in range(90):
    yy, cx, wdt = RIVER[rng.randint(4, len(RIVER) - 1)]
    gx = int(cx + rng.uniform(-0.7, 0.7) * wdt)
    ln = rng.randint(2, 6)
    for k in range(ln):
        if 0 <= gx + k < W:
            val[yy, gx + k] = C("fff4d6")
save(val, "valley")
VALLEY_H = vh

# ================================================================== village, temple, groves (same depth as valley)
vil = layer()
ROOF = [C("b24a30"), C("9c3e2a"), C("c4583a")]
ROOF_SH, ROOF_HI = C("6e2a1e"), C("e88a5a")
WALLS = [C("efdcb0"), C("e2c898"), C("d4b484")]


def house(x, by, w, h, rh, shade_side=True):
    wallc = rng.choice(WALLS)
    roofc = rng.choice(ROOF)
    for yy in range(by - h, by):
        for xx in range(x, x + w):
            vil[yy, xx] = mix(wallc, C("8a6a50"), 0.45) if xx < x + 2 else wallc
    vil[by - 3:by, x + w // 2] = C("3a281c")
    for k in range(rh):                                              # hipped tile roof
        yy = by - h - k
        for xx in range(x - 2 + k, x + w + 2 - k):
            if k == 0:
                c = ROOF_SH
            elif xx >= x + w + 1 - k - 2:
                c = ROOF_HI                                           # sunlit slope (right)
            else:
                c = roofc
            vil[yy, xx] = c


def mango(cx, by, r):
    """Round-crowned mango tree: dark core, lighter sunlit cap on the right."""
    for yy in range(by - 2 * r - 4, by):
        for xx in range(cx - r - 2, cx + r + 3):
            dy = (yy - (by - r - 4)) / r
            dx = (xx - cx) / (r + 2)
            if dx * dx + dy * dy <= 1:
                lit = dx > 0.1 and dy < 0.2
                vil[yy, xx] = C("6a9a4c") if lit else (C("2c5634") if dy > 0.3 else C("3e6c3e"))
    for yy in range(by - 4, by):
        vil[yy, cx] = C("3a2a1e")


def haystack(x, by):
    for k in range(7):
        for xx in range(x - (6 - k) // 2, x + (6 - k) // 2 + 1):
            vil[by - k, xx] = C("d8b860") if xx >= x else C("b09040")


# village cluster left of the river
spots = []
for _ in range(140):
    x = rng.randint(90, 470)
    by = rng.randint(372, 452)
    if any(abs(x - sx) < 22 and abs(by - sy) < 10 for sx, sy in spots):
        continue
    if any(abs(by - ry) < 3 and abs(x - rcx) < rw + 10 for ry, rcx, rw in RIVER):
        continue
    spots.append((x, by))
for x, by in sorted(spots, key=lambda s: s[1]):
    if rng.random() < 0.3:
        mango(x, by, rng.randint(6, 11))
    elif rng.random() < 0.15:
        haystack(x, by)
    else:
        sc = 1 + (by - 372) / 160                                     # nearer = bigger
        house(x, by, int(rng.randint(12, 18) * sc), int(rng.randint(5, 7) * sc), int(rng.randint(5, 6) * sc))
# a second small hamlet on the right bank
for x, by in [(860, 372), (888, 378), (912, 370), (940, 376), (966, 384), (900, 392)]:
    house(x, by, rng.randint(12, 16), 5, 5)
for x, by, r in [(842, 372, 9), (990, 380, 10), (1020, 368, 8), (60, 380, 11), (500, 376, 9), (1080, 400, 12)]:
    mango(x, by, r)
SMOKE = [(spots[i][0] + 5, spots[i][1] - 10) for i in (2, 7, 12, 18) if i < len(spots)]

# Hemadpanti temple on the river bank: shikhara, mandapa, deepmal, courtyard, ghat
TS, TS_LT, TS_DK = C("5e5866"), C("e0b088"), C("3a3644")
tx, ty = 690, 392
for yy in range(ty - 4, ty):                                         # courtyard wall
    for xx in range(tx - 34, tx + 30):
        vil[yy, xx] = TS_DK if yy == ty - 4 else C("807684")
for yy in range(ty - 15, ty - 4):                                    # mandapa
    for xx in range(tx - 18, tx + 2):
        c = TS
        if yy == ty - 15:
            c = TS_LT
        elif (xx - tx) % 4 == 0:
            c = TS_DK
        vil[yy, xx] = c
for k in range(34):                                                  # stepped shikhara
    yy = ty - 5 - k
    half = 11 - k // 3
    for xx in range(tx + 8 - half, tx + 9 + half):
        if xx >= tx + 8 + half - 2:
            c = TS_LT
        elif k % 3 == 0:
            c = TS_DK
        else:
            c = TS
        vil[yy, xx] = c
vil[ty - 40:ty - 38, tx + 8] = C("f0c050")                           # kalash
TEMPLE_FLAG = (tx + 8, ty - 40)
dm = tx - 28                                                          # deepmal (lamp tower)
for yy in range(ty - 26, ty - 4):
    vil[yy, dm:dm + 3] = TS
    vil[yy, dm + 2] = TS_LT
    if (yy - ty) % 4 == 0:
        vil[yy, dm - 1] = TS_DK
        vil[yy, dm + 3] = TS_LT
DEEPMAL = (dm + 1, ty - 26)
for i in range(4):                                                    # ghat steps to the water
    for xx in range(tx - 20 + i * 3, tx + 26 + i * 3):
        vil[ty + i * 2, xx] = TS_LT if i % 2 == 0 else TS
        vil[ty + i * 2 + 1, xx] = TS_DK
# big peepal tree by the temple
mango(tx + 44, ty - 2, 13)
# cattle grazing (small white zebu)
CATTLE = []
for _ in range(7):
    x = rng.randint(700, 1100)
    yy = rng.randint(420, 500)
    if any(abs(yy - ry) < 6 and abs(x - rcx) < rw + 12 for ry, rcx, rw in RIVER):
        continue
    for dx in range(4):
        vil[yy, x + dx] = C("f4ecdc")
    vil[yy + 1, x] = C("6a5a4a")
    vil[yy + 1, x + 3] = C("6a5a4a")
    vil[yy - 1, x + 1] = C("f4ecdc")                                  # hump
save(vil, "village")

# ================================================================== foreground: banyan (vad) + monsoon grass and flowers
# From the references (Satara roadside banyans): a trunk made of many fused,
# twisted root-columns (pale grey-tan, glowing where the low sun hits), dark
# gaps between them, branches reaching across, lush green canopy, and curtains
# of thin reddish-brown aerial roots hanging down.
fg = layer()
TRUNK_HI, TRUNK_L, TRUNK_M, TRUNK_D, TRUNK_GAP = C("e8c89a"), C("b8a48a"), C("8a7c6c"), C("5e544c"), C("2a2420")
ROOT_A, ROOT_B = C("5a3426"), C("744632")
CAN = [C("15301e"), C("214826"), C("32632e"), C("4f8838"), C("86b44c")]     # deep -> sunlit leaf


BARK = [rng.random() < 0.035 for _ in range(997)]


def strand(x_top, x_bot, y_top, y_bot, w_top, w_bot, phase, depth=0.0):
    """One twisted root-column of the trunk, shaded as a cylinder lit from the right."""
    for y in range(y_top, y_bot):
        t = (y - y_top) / max(1, y_bot - y_top)
        cx = x_top + (x_bot - x_top) * t + 3.5 * math.sin(y / (48.0 + phase * 6) + phase)
        w = w_top + (w_bot - w_top) * t ** 1.6                       # flares at the base
        for x in range(int(cx - w), int(cx + w) + 1):
            if not 0 <= x < W:
                continue
            u = (x - cx) / max(w, 1)                                 # -1 left .. +1 right
            if u > 0.55:
                c = TRUNK_HI if u > 0.8 else TRUNK_L
            elif u > -0.1:
                c = TRUNK_M
            elif u > -0.75:
                c = TRUNK_D
            else:
                c = TRUNK_GAP
            if depth:
                c = mix(c, TRUNK_GAP, depth)                         # strands further back are darker
            # bark: sparse short irregular marks (no regular rings - that read as bamboo)
            if BARK[(y * 31 + x * 17 + int(phase * 100)) % len(BARK)] and -0.6 < u < 0.6:
                c = mix(c, TRUNK_GAP, 0.4)
            fg[y, x] = c


# trunk: back strands first (darker), front strands over them; each strand starts
# at its own height and leans in toward the limb junction so the trunk converges upward
TRUNK = [  # x_top, x_bot, y_top, w_top, w_bot, phase, depth
    (64, 34, 170, 6, 14, 1.7, 0.55), (82, 112, 176, 5, 13, 2.9, 0.5), (70, 4, 186, 5, 12, 6.6, 0.5),
    (74, 50, 160, 12, 20, 0.3, 0.0), (80, 84, 172, 7, 13, 5.3, 0.1), (68, 18, 182, 6, 13, 4.1, 0.15),
    (86, 100, 190, 4, 9, 9.1, 0.0), (72, 62, 200, 3, 7, 8.4, 0.0)]
for xt, xb, yt, wt, wb, ph, dp in TRUNK:
    # dark crevice halo behind the strand so gaps read as depth, not a box
    for y in range(yt, H):
        t = (y - yt) / (H - yt)
        cx = xt + (xb - xt) * t + 3.5 * math.sin(y / (48.0 + ph * 6) + ph)
        w = wt + (wb - wt) * t ** 1.6 + 2
        fg[y, max(0, int(cx - w)):int(cx + w) + 1] = TRUNK_GAP
for xt, xb, yt, wt, wb, ph, dp in sorted(TRUNK, key=lambda r: -r[6]):
    strand(xt, xb, yt, H, wt, wb, ph, dp)


# branches reaching right, lit on top
def branch(a, b, r0, r1):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n + 1):
        t = i / n
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t - 10 * math.sin(t * math.pi) + 2 * math.sin(t * 17)
        r = r0 + (r1 - r0) * t
        for yy in range(int(y - r), int(y + r) + 1):
            for xx in range(int(x - r), int(x + r) + 1):
                if 0 <= xx < W and 0 <= yy < H and (xx - x) ** 2 + (yy - y) ** 2 <= r * r:
                    fg[yy, xx] = TRUNK_M if yy < y - r * 0.5 else (TRUNK_D if yy < y + r * 0.3 else TRUNK_GAP)


BRANCHES = [((80, 210), (330, 150), 9, 4), ((60, 230), (250, 236), 7, 3), ((90, 200), (200, 80), 7, 3),
            ((40, 200), (0, 120), 8, 5), ((200, 170), (380, 196), 4, 2)]
for a, b, r0, r1 in BRANCHES:
    branch(a, b, r0, r1)

# canopy: overlapping leaf clumps, darkest underneath, sunlit on top/right
CLUMP = ["...##...",
         ".######.",
         "########",
         ".######.",
         "..####.."]
clump_px = [(dx, dy) for dy, row in enumerate(CLUMP) for dx, ch in enumerate(row) if ch == "#"]
canopy = np.full((H, W), -1, np.int8)
masses = [(150, 70, 150, 72), (320, 130, 90, 44), (40, 120, 70, 50), (250, 30, 120, 40), (390, 186, 40, 22)]
pts = []
for cx, cy, rx, ry in masses:
    for _ in range(int(rx * ry * 0.33)):
        a_ = rng.uniform(0, math.tau)
        rr = math.sqrt(rng.random())
        pts.append((int(cx + math.cos(a_) * rx * rr), int(cy + math.sin(a_) * ry * rr), math.cos(a_), math.sin(a_), rr))
pts.sort(key=lambda p: p[1])                                         # paint top to bottom: lower clumps overlap
for px_, py_, ca, sa, rr in pts:
    # light: upper-right of each mass is brightest, underside deepest
    light = 0.5 + 0.35 * ca * rr - 0.45 * sa * rr + rng.uniform(-0.15, 0.15)
    lvl = int(np.clip(light * 4.2, 0, 3))
    for dx, dy in clump_px:
        X, Y = px_ + dx, py_ + dy
        if 0 <= X < W and 0 <= Y < H:
            canopy[Y, X] = lvl if dy > 0 else min(4, lvl + 1)         # each clump's top row catches light
for Y in range(H):
    row = canopy[Y]
    for X in np.nonzero(row >= 0)[0]:
        fg[Y, X] = CAN[row[X]]

# aerial roots: curtains of thin reddish-brown strands hanging from the branches
for cx, n in [(150, 14), (250, 10), (60, 8)]:                         # a few curtains, bunched
    for _ in range(n):
        rx_ = cx + int(rng.gauss(0, 7))
        top = 150 + rng.randint(-10, 50)
        while top < H and not fg[top, rx_ if 0 <= rx_ < W else 0, 3]:
            top += 1
        ln = int(rng.uniform(0.3, 1.0) ** 1.5 * 220) + 20
        col = ROOT_A if rng.random() < 0.6 else ROOT_B
        for k in range(ln):
            X = rx_ + int(round(1.0 * math.sin(k / 21.0 + rx_)))
            Y = top + k
            if 0 <= X < W and 0 <= Y < H and not (fg[Y, X] == TRUNK_L).all():
                fg[Y, X] = col if k < ln - 6 else mix(col, C("c88050"), 0.5)

# grass with monsoon flowers (Kaas-plateau purples) along the bottom
for x in range(W):
    gh = 14 + int(4 * math.sin(x / 9.0) + 3 * math.sin(x / 4.1))
    for yy in range(H - gh, H):
        fg[yy, x] = C("163020") if yy > H - gh + 3 else C("244a2a")
    if x % 2 == 0:
        bl = rng.randint(3, 11)
        lean = rng.choice([-1, 0, 1])
        for k in range(bl):
            yy = H - gh - k
            xx = x + (lean if k > bl // 2 else 0)
            if 0 <= xx < W:
                fg[yy, xx] = C("244a2a") if k < bl - 1 else C("5a8a3c")
for _ in range(70):
    x = rng.randint(140, W - 4)
    yy = H - rng.randint(10, 22)
    col = rng.choice([C("b06ad0"), C("9a5ac0"), C("d088d8")])
    fg[yy, x:x + 2] = col
    fg[yy - 1, x] = col
save(fg, "foreground")

# ================================================================== mist (smooth alpha, tileable)
MW, MH = W, 120
alpha = np.zeros((MH, MW))
for _ in range(55):
    bx, by = rng.uniform(0, MW), rng.uniform(30, 90)
    rx, ry = rng.uniform(50, 160), rng.uniform(10, 26)
    for off in (-MW, 0, MW):
        xs = np.arange(MW)
        ys = np.arange(MH)[:, None]
        d = ((xs - bx - off) / rx) ** 2 + ((ys - by) / ry) ** 2
        alpha = np.maximum(alpha, np.clip(1 - d, 0, 1))
alpha = np.clip(alpha * 1.2, 0, 1) ** 1.4
mist = np.zeros((MH, MW, 4), np.uint8)
mist[..., 0], mist[..., 1], mist[..., 2] = 240, 226, 232
mist[..., 3] = (alpha * 170).astype(np.uint8)
save(mist, "mist")

# ================================================================== sprites
# Bhagwa jhenda, 4 frames, 18x14 (bigger, for the balekilla)
FW_, FH_ = 18, 14
flag = np.zeros((FH_, FW_ * 4, 4), np.uint8)
SAF, SAF_DK, SAF_LT = C("f2861e"), C("c05e16"), C("ffb050")
for f in range(4):
    flag[:, f * FW_] = C("2a2020")
    for x in range(1, FW_ - 1):
        wave = int(round(1.2 * math.sin((x + f * 3.2) / 3.0)))
        top = 1 + wave
        hgt = max(2, 8 - (x * 5) // FW_)
        for yy in range(top, top + hgt):
            if 0 <= yy < FH_:
                flag[yy, f * FW_ + x] = SAF_LT if yy == top else (SAF_DK if yy == top + hgt - 1 else SAF)
        if x >= FW_ - 5:
            notch = top + hgt // 2
            if 0 <= notch < FH_:
                flag[notch, f * FW_ + x] = 0
save(flag, "flag")

bird = np.zeros((5, 18, 4), np.uint8)
B = C("2a2030")
for x, y in [(0, 0), (1, 1), (2, 1), (3, 2), (4, 2), (5, 1), (6, 1), (7, 0)]:
    bird[y, x] = B
for x, y in [(0, 4), (1, 3), (2, 3), (3, 3), (4, 3), (5, 3), (6, 3), (7, 4)]:
    bird[y, 9 + x] = B
save(bird, "bird")

json.dump({"flag": FORT_FLAG, "temple_flag": TEMPLE_FLAG, "smoke": SMOKE,
           "falls": FALLS_POS, "deepmal": DEEPMAL},
          open(OUT / "points.json", "w"), default=int)

# ================================================================== preview (end of the pan)
PAN = 200
FACT = {"range0": 0.04, "range1": 0.08, "range2": 0.14, "hero": 0.25, "valley": 0.5, "village": 0.5, "foreground": 1.0}
sky = np.zeros((SH, SW, 4), np.uint8)
top_c, mid_c, low_c, hor_c = (np.array(c, float) for c in ([40, 32, 78], [112, 64, 110], [226, 120, 104], [255, 214, 150]))
sun = (600, 196)
for yy in range(SH):
    t = min(1.0, yy / 330)
    c = top_c * (1 - t) ** 2 + mid_c * 2 * t * (1 - t) + low_c * t * t if t < 0.9 else low_c
    if yy > 260:
        c = c * (1 - (yy - 260) / 80) + hor_c * ((yy - 260) / 80) if yy < 340 else hor_c
    sky[yy, :, :3] = np.clip(c, 0, 255)
    sky[yy, :, 3] = 255
xs = np.arange(SW)
for yy in range(SH):
    d = np.sqrt((xs - sun[0]) ** 2 + ((yy - sun[1]) * 1.4) ** 2)
    g = np.clip(1 - d / 260, 0, 1) ** 2 * 0.6
    sky[yy, :, :3] = (sky[yy, :, :3] * (1 - g[:, None]) + np.array([255, 224, 160]) * g[:, None]).astype(np.uint8)
    disc = d < 13
    sky[yy, disc, :3] = [255, 244, 210]
prev = Image.fromarray(sky, "RGBA")
for name in ["range0", "range1", "range2", "hero"]:
    prev.alpha_composite(Image.open(OUT / f"{name}.png"), (-int(PAN * FACT[name]), 0))
fall0 = Image.open(OUT / "falls.png").crop((0, 0, FALLS_POS[2], 240))
prev.alpha_composite(fall0, (FALLS_POS[0] - int(PAN * FACT["hero"]), FALLS_POS[1]))
prev.alpha_composite(Image.open(OUT / "mist.png"), (-40, 300))
for name in ["valley", "village", "foreground"]:
    prev.alpha_composite(Image.open(OUT / f"{name}.png"), (-int(PAN * FACT[name]), 0))
prev.resize((SW * 2, SH * 2), Image.NEAREST).save(PREV / "valley_static.png")
prev.save(PREV / "valley_static_1x.png")
print("ok")
