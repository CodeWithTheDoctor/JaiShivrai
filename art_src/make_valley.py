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


# ------------------------------------------------------------------ forest canopy painter (v4)
# Sahyadri slopes read as a carpet of tree crowns with bright grass clearings,
# not smooth shading. Each crown is a small rounded clump lit from the upper
# right (sunrise side); crowns are stamped top-to-bottom so nearer ones overlap.
from scipy import ndimage as _ndi


def noise2(h, w, cell, seed):
    """Smooth 2D value noise in [-1, 1]."""
    r = np.random.default_rng(seed)
    g = r.uniform(-1, 1, (h // cell + 3, w // cell + 3))
    z = _ndi.zoom(g, cell, order=3)
    return np.clip(z[:h, :w], -1, 1)


_TPL = {}


def crown_tpl(r):
    if r in _TPL:
        return _TPL[r]
    pts = []
    for dy in range(-r, r + 1):
        for dx in range(-r - 1, r + 2):
            e = (dx / (r + 0.6)) ** 2 + (dy / (r * 0.9 + 0.35)) ** 2
            if e <= 1.0:
                l = (dx * 0.55 - dy * 0.85) / max(r, 1)
                cls = 3 if (l > 0.75 and e > 0.3) else (2 if l > 0.1 else (1 if l > -0.55 else 0))
                pts.append((dx, dy, cls))
    _TPL[r] = pts
    return pts


def forest(arr, h, pal, r, seed, ymax=H, clear=None, clear_thr=0.45, grass=None, shade_fn=None,
           density=1.0, above=0.6):
    """Fill terrain below surface h with tree crowns.
    pal: [gap, dark, mid, lit, hi]  grass: (lit, mid) for clearings
    shade_fn(x, y) -> int offset added to the crown light class (spur shading)."""
    rr = random.Random(seed)
    gap = pal[0]
    for x in range(W):
        top = max(0, int(h[x]))
        if top < ymax:
            arr[top:ymax, x] = gap
            if clear is not None and grass is not None:
                col = clear[top:ymax, x] > clear_thr
                band = ((np.arange(top, ymax) + x // 7) % 5 == 0)
                arr[top:ymax, x][col] = grass[1]
                arr[top:ymax, x][col & ~band] = grass[0]
    tpl = crown_tpl(r)
    step_y = max(1, int(r * 1.15))
    step_x = max(2, int(r * 1.7 / density))
    y = int(max(0, h.min() - r))
    while y < ymax + r:
        x = rr.randint(0, step_x)
        while x < W:
            cx = x + rr.randint(-1, 1)
            cy = y + rr.randint(-1, 1)
            if 0 <= cx < W and cy >= h[cx] - r * above and cy < ymax:
                in_clear = clear is not None and 0 <= cy < H and clear[min(cy, H - 1), cx] > clear_thr
                if not in_clear or rr.random() < 0.06:              # a few lone trees in clearings
                    off = shade_fn(cx, cy) if shade_fn else 0
                    off += rr.choice([0, 0, 0, -1, 1])
                    for dx, dy, cls in tpl:
                        X, Y = cx + dx, cy + dy
                        if 0 <= X < W and 0 <= Y < ymax:
                            k = int(np.clip(cls + off, 0, 3))
                            arr[Y, X] = pal[1 + k]
            x += step_x + rr.randint(-1, 1)
        y += step_y


def haze(arr, h, col, dist=120, strength=0.75, ymax=H):
    """Aerial perspective: blend toward the valley haze the further below the ridge."""
    c = col.astype(float)
    for x in range(W):
        top = max(0, int(h[x]))
        if top >= ymax:
            continue
        seg = arr[top:ymax, x]
        a = seg[:, 3] > 0
        t = np.clip(np.arange(ymax - top) / dist, 0, 1)[:, None] * strength
        seg[a, :3] = (seg[a, :3] * (1 - t[a]) + c[:3] * t[a]).astype(np.uint8)


def tint(arr, col, k):
    """Blend a whole layer toward a colour (overall aerial perspective)."""
    a = arr[..., 3] > 0
    arr[a, :3] = (arr[a, :3] * (1 - k) + col[:3].astype(float) * k).astype(np.uint8)

# ------------------------------------------------------------------ palette (dawn, sun behind-right)
SKY_HAZE = C("e9a98c")

# ================================================================== far ranges (v4: forested, green-blue haze)
# Feedback: grey/lavender ranges clashed with the green hero. In the monsoon the
# distant Sahyadri are forest green fading to blue-grey haze, clouds on top.
ranges = []
HAZE = C("cfcabc")
FAR_DEFS = [
    # points, palette (gap, dark, mid, lit, hi), haze strength, crown r
    ([(0, 222), (140, 196), (260, 210), (420, 180), (520, 192), (700, 172), (860, 198), (1000, 178), (1200, 204)],
     ["6f8a92", "6c878f", "758f96", "84999c", "9eaaa6"], 0.55, 1),
    ([(0, 250), (120, 224), (200, 236), (330, 198), (380, 212), (520, 230), (640, 206), (760, 222), (900, 194),
      (980, 208), (1200, 230)],
     ["4f6e6c", "4e6c6a", "577870", "668876", "84a080"], 0.4, 1),
    ([(0, 284), (90, 256), (240, 270), (300, 246), (326, 230), (334, 208), (342, 228), (380, 258), (560, 268),
      (700, 248), (820, 264), (1000, 242), (1200, 268)],
     ["3c5c4c", "3d5e4c", "4a6e50", "5c8254", "7a9c5c"], 0.3, 2),
]
for i, (pts, pal, hz, cr) in enumerate(FAR_DEFS):
    arr = layer()
    h = ridge(pts, [(8 - i, 40), (3, 13)], seed=100 + i)
    h = np.round(h + 1.2 * value_noise(W, 3, 400 + i)).astype(int)        # soft treeline edge
    P = [C(c) for c in pal]
    f_ = np.convolve(facing(h, span=14), np.ones(15) / 15, mode="same")   # smoothed: no flickering columns
    for x in range(W):
        top = max(0, int(h[x]))
        plane = P[3] if f_[x] > 0.35 else (P[1] if f_[x] < -0.35 else P[2])   # broad lit / shaded planes
        arr[top:, x] = plane
    if cr >= 2:                                                       # nearest far range: very subtle crowns
        forest(arr, h, [P[0], P[1], P[2], P[2], P[3]], 2, seed=300 + i, above=0.4, density=0.7)
    haze(arr, h, HAZE, dist=110, strength=0.8)
    tint(arr, HAZE, hz)
    # warm rim of first light along the ridge on the sun side
    f = facing(h, span=6)
    for x in range(W):
        y = int(h[x]) - 1
        while 0 <= y < H and arr[y, x, 3]:
            y -= 1
        sxx = x - 200 * (0.04 + 0.05 * i)
        w_ = np.clip(1 - abs(sxx - 600) / 600.0, 0, 1) ** 1.4
        if 0 <= y + 1 < H and f[x] > -0.3 and w_ > 0.05 and (x // 3 + i) % 5 != 0:
            arr[y + 1, x] = mix(arr[y + 1, x], C("ffd8a8"), 0.6 * w_)
    save(arr, f"range{i}")
    ranges.append(h)

# ================================================================== clouds (smooth alpha)
def cloud_layer(name, banks, seed, h_=H, sun=(650, 196), alpha=0.55):
    """Streaky dawn stratus: soft elongated puffs, blue-grey-violet, with a warm
    glow only where they are near the sun. Smooth alpha, no dithering."""
    rng_ = np.random.default_rng(seed)
    a = np.zeros((h_, W))
    ys, xs = np.ogrid[0:h_, 0:W]
    for cx, cy, ln, th in banks:
        for _ in range(int(ln / 14)):
            bx = cx + rng_.uniform(-ln / 2, ln / 2)
            by = cy + rng_.normal(0, th * 0.3)
            rx = rng_.uniform(50, 130)
            ry = rng_.uniform(th * 0.18, th * 0.4)
            d = ((xs - bx) / rx) ** 2 + ((ys - by) / ry) ** 2
            a = a + np.clip(1 - d, 0, 1) ** 2 * 0.5
    a = np.clip(a, 0, 1)
    out = np.zeros((h_, W, 4), np.uint8)
    base = np.array([128, 120, 158], float)
    light = np.array([196, 178, 196], float)
    warm = np.array([255, 196, 140], float)
    dist = np.sqrt((xs - sun[0]) ** 2 + ((ys - sun[1]) * 1.6) ** 2)
    w = np.clip(1 - dist / 420, 0, 1)[..., None] ** 1.5
    col = base * (1 - a[..., None]) + light * a[..., None]
    col = col * (1 - w) + warm * w
    out[..., :3] = np.clip(col, 0, 255).astype(np.uint8)
    out[..., 3] = (a * 255 * alpha).astype(np.uint8)
    save(out, name)


cloud_layer("clouds_hi", [(280, 70, 500, 30), (900, 110, 560, 34), (600, 36, 360, 20)], seed=71, alpha=0.5)
cloud_layer("clouds_lo", [(160, 214, 380, 20), (760, 200, 420, 22), (1080, 216, 260, 16)], seed=72, alpha=0.6)

# ================================================================== hero: fort mountain in monsoon green
# Feedback: the striped grey crag looked like a beehive; the face needed the lush
# green + dark basalt bands + tiered waterfalls of the Jawali/Satara ghats.
hero = layer()
HERO_PTS = [(0, 300), (90, 296), (200, 286), (300, 258), (380, 244),         # left machi rising
            (440, 236), (466, 224), (478, 204), (494, 184), (516, 170),         # balekilla (irregular crown)
            (532, 172), (548, 162), (566, 166), (588, 174), (604, 192), (614, 216), (632, 232),
            (700, 238), (780, 246), (850, 240), (872, 252), (884, 262),         # right machi + spur
            (900, 290), (940, 300), (1000, 306), (1200, 300)]
hh = ridge(HERO_PTS, [(4, 30), (2, 9)], seed=7)
crag = ridge(HERO_PTS, [(2.5, 9), (1, 4)], seed=8)
hh[466:620] = crag[466:620]
LUSH_LIT, LUSH_MID, LUSH_SH, LUSH_DEEP = C("86b24e"), C("5f9346"), C("427446"), C("335e40")
HERO_PAL = [C("24482e"), C("2f5a34"), C("3f7238"), C("5a903e"), C("7fae4a")]


def spur_shade(x, y):
    """Ridges radiating from the summit: crowns on the shaded flank of a spur are darker."""
    ax, ay = 545, 150
    k = (x - ax) / (y - ay + 40.0) * 3.2
    idx = math.floor(k)
    ph = (k + 0.35 * math.sin(idx * 12.9898 + 9)) % 1.0
    return 1 if ph < 0.25 else (-1 if ph > 0.7 else 0)


clear_h = noise2(H, W, 34, 12)
forest(hero, hh, HERO_PAL, 2, seed=13, clear=clear_h, clear_thr=0.5, grass=(C("a2cc56"), C("8aba4a")),
       shade_fn=spur_shade, above=0.3)
haze(hero, hh, HAZE, dist=170, strength=0.45)
tint(hero, HAZE, 0.16)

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

# --- Balekilla, drawn with volume (feedback: it read as a flat elevation).
# Camera: a high vantage roughly level with the machis, so we look slightly UP at
# the crag (no top visible). On a rounded rock dome seen from below:
#   - horizontal ledges appear as gentle arcs bowing upward in the middle
#   - fractures run down the form and converge toward the top (meridians)
#   - the sun is behind it: the face toward us is in shadow, light only grazes
#     the rim (strongest on the sun side, the right)
CRAG_X0, CRAG_X1, CRAG_BASE = 466, 620, 238
rows = {}
for x in range(CRAG_X0, CRAG_X1):
    for y in range(hh[x] + 1, CRAG_BASE + int(6 * math.sin(x / 11.0))):
        rows.setdefault(y, []).append(x)
CR_DK, CR_MD, CR_LT, CR_RIM, CR_LINE = C("34323c"), C("45424c"), C("5a5560"), C("c49a78"), C("24222a")
cx_c = 545.0
for y, xs in rows.items():
    l, r = min(xs), max(xs)
    half = max(1.0, (r - l) / 2)
    mid = (l + r) / 2
    for x in xs:
        u = (x - mid) / half                                         # -1 left edge .. +1 right edge
        top = hh[x] + 1
        d = y - top
        # backlit dome: dark face, light wraps only around the silhouette, more on the sun side
        rim = max(0.0, abs(u) - 0.72) / 0.28
        rim *= 1.0 if u > 0 else 0.45
        rim *= float(np.clip((CRAG_BASE - 16 - y) / 10.0, 0, 1))      # lower flanks meet the mountain, not the sky
        rim = max(rim, max(0.0, 1 - d / 4.0) * (0.9 if u > -0.3 else 0.5))   # top edge catches light
        shade = 0.35 + 0.25 * u                                      # slightly lighter toward the sun side
        c = CR_DK if shade < 0.3 else (CR_MD if shade < 0.5 else CR_LT)
        if rim > 0.15:
            c = mix(c, CR_RIM, min(1.0, rim) * 0.8)
        hero[y, x] = c
# ledges: arcs bowing upward in the middle (horizontal rings seen from below eye level)
for k, frac_ in enumerate((0.34, 0.66)):
    ys_sorted = sorted(rows)
    y_top, y_bot = ys_sorted[0], ys_sorted[-1]
    y0 = y_top + frac_ * (y_bot - y_top)
    for x in range(CRAG_X0, CRAG_X1):
        # find the row span at the ledge height to get u
        yy = int(round(y0))
        if yy not in rows:
            continue
        l, r = min(rows[yy]), max(rows[yy])
        if not (l <= x <= r):
            continue
        u = (x - (l + r) / 2) / max(1.0, (r - l) / 2)
        yl = int(round(y0 - 4 * (1 - u * u) + 2 * math.sin(x / 9.0 + k)))   # gentle upward bow, uneven
        seg = math.sin(x / (13.0 + k * 5) + k * 2.1)                  # only some stretches form a ledge
        if yl in rows and x in rows[yl] and seg > 0.1:
            hero[yl, x] = CR_LINE
            if rng.random() < 0.55 and yl - 1 in rows and x in rows[yl - 1]:
                hero[yl - 1, x] = LUSH_SH if rng.random() < 0.7 else LUSH_MID     # moss on the ledge
# fractures: follow the form, converging toward the top like meridians
for u0 in (-0.6, -0.18, 0.27, 0.66):
    start = rng.uniform(0.05, 0.45)
    length = rng.uniform(0.15, 0.45)
    ys_sorted = sorted(rows)
    n = len(ys_sorted)
    for i in range(int(start * n), min(n, int((start + length) * n))):
        y = ys_sorted[i]
        l, r = min(rows[y]), max(rows[y])
        x = int(round((l + r) / 2 + u0 * (r - l) / 2 + 1.5 * math.sin(i / 6.0 + u0 * 9)))
        if x in rows[y]:
            hero[y, x] = CR_LINE
# weathered rain streaks (slightly lighter, short, vertical)
for _ in range(26):
    x = rng.randint(CRAG_X0 + 6, CRAG_X1 - 6)
    y0_ = hh[x] + rng.randint(4, 30)
    for k in range(rng.randint(4, 14)):
        y = y0_ + k
        if y in rows and x in rows[y]:
            hero[y, x] = mix(hero[y, x], C("6c6670"), 0.5)
# forest and scrub climbing up around the base, so the crag grows out of the mountain
crag_rows = sorted(rows)
for x in range(CRAG_X0 - 4, CRAG_X1 + 4):
    reach = int(10 + 14 * (0.5 + 0.5 * math.sin(x / 17.0)) + rng.randint(0, 8))
    for _ in range(2):
        cy = CRAG_BASE - rng.randint(0, reach)
        if rng.random() < 0.35:
            for dx, dy, cls in crown_tpl(2):
                X, Y = x + dx, cy + dy
                if 0 <= X < W and 0 <= Y < H and hero[Y, X, 3]:
                    hero[Y, X] = HERO_PAL[1 + max(0, cls - 1)]
# a little green on the top of the crown
for x in range(CRAG_X0 + 2, CRAG_X1 - 2):
    if rng.random() < 0.5:
        hero[hh[x] + 1, x] = mix(LUSH_MID, C("c49a78"), 0.25)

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

# ================================================================== side ridges: forested foothills framing the valley
# Feedback: the mountain tapering into a flat plain looked unreal. Real Sahyadri
# valleys are enclosed - forested ridges on both sides descend toward the viewer.
sides = layer()
SIDE_PAL = [C("1c3c24"), C("25502c"), C("336a32"), C("4c8a3a"), C("72aa46")]
GRASS_N = (C("9cca52"), C("86b848"))
sh_l = np.interp(np.arange(W), [0, 70, 160, 260, 340, 400, 440], [236, 246, 276, 318, 360, 400, 470], right=H)
sh_r = np.interp(np.arange(W), [800, 850, 930, 1020, 1110, 1200], [460, 392, 330, 280, 248, 232], left=H)
sh = np.minimum(sh_l, sh_r)
sh = np.round(sh + 3 * value_noise(W, 23, 81) + 1.5 * value_noise(W, 7, 82)).astype(int)
sh[(np.arange(W) > 444) & (np.arange(W) < 800)] = H
clear_s = noise2(H, W, 40, 83)
forest(sides, sh, SIDE_PAL, 3, seed=84, clear=clear_s, clear_thr=0.62, grass=GRASS_N)
# BACKLIGHT: the sun is behind the mountains, so these near foothills show us
# their shaded side - darker, cooler and more muted than the hazier fort mountain.
tint(sides, C("16302a"), 0.55)
# rim light: only where the crest is silhouetted against bright sky/haze (upper
# slopes), broken across individual treetops, and fading with distance from the sun
SUN_X = 600
rim_noise = value_noise(W, 5, 86)
for x in range(W):
    col = sides[:, x, 3] > 0
    if not col.any():
        continue
    y = int(np.argmax(col))
    if y > 330:                                                     # low edges sit against the valley: no backlight
        continue
    sx = x - 200 * 0.38                                              # where this column sits on screen at the end of the pan
    w_ = np.clip(1 - abs(sx - SUN_X) / 520.0, 0, 1) ** 1.6
    if w_ < 0.05 or rim_noise[x] < -0.2:
        continue
    sides[y, x] = mix(sides[y, x], C("f2c27a"), 0.7 * w_)
    if y + 1 < H and sides[y + 1, x, 3] and rim_noise[x] > 0.3:
        sides[y + 1, x] = mix(sides[y + 1, x], C("f2c27a"), 0.35 * w_)
save(sides, "sides")

# ================================================================== valley floor: terraces, river, groves, village
val = layer()
# valley basin top edge: low in the middle (far), rising at the sides where the ridges come down
vtop = np.round(352 + 130 * ((np.arange(W) - 620) / 640.0) ** 2 + 2 * value_noise(W, 31, 90)).astype(int)
VAL_PAL = [C("1f4226"), C("2a5a2e"), C("386e34"), C("4f8a3c"), C("76ac48")]
# base: grassland
for x in range(W):
    val[vtop[x]:, x] = C("6aa044")
# far tree line along the valley's top edge
band_mask_h = vtop.copy()
tmp = layer()
forest(tmp, band_mask_h, VAL_PAL, 2, seed=91, ymax=H)
for x in range(W):
    y0 = vtop[x]
    y1 = min(H, y0 + 12 + int(6 * math.sin(x / 37.0)))
    val[y0 - 2:y1, x] = np.where(tmp[y0 - 2:y1, x, 3:4] > 0, tmp[y0 - 2:y1, x], val[y0 - 2:y1, x])
TERRACE_TOP = vtop + 12

# contour terraces: bands follow the land; bands get taller toward us; plots curve
TER = [C("86b44a"), C("7aaa44"), C("92bc52"), C("70a040"), C("9ec258"), C("80b048")]
FLOOD = [C("c4b8cc"), C("b4acc4"), C("d0c0c8")]                      # flooded paddies mirror the dawn sky
BUND = C("4e7e34")
ys, xs = np.mgrid[0:H, 0:W]
depth = np.clip((ys - 360) / 180.0, 0.02, 1.2)
v = ys + 8 * np.sin(xs / 61.0 + ys / 90.0) + 4 * np.sin(xs / 23.0)
band_h = 6.0 + 18.0 * depth
band = np.floor((v - 360) / band_h + 20 * depth).astype(int)
frac = ((v - 360) / band_h + 20 * depth) % 1.0
plot_w = 70 + 120 * depth
plot = np.floor((xs + 25 * np.sin(band * 1.7) + 6 * np.sin(ys / 9.0)) / plot_w).astype(int)
pfrac = ((xs + 25 * np.sin(band * 1.7) + 6 * np.sin(ys / 9.0)) / plot_w) % 1.0
for y in range(H):
    for x in range(W):
        if y < TERRACE_TOP[x]:
            continue
        b, p = band[y, x], plot[y, x]
        if frac[y, x] < 1.2 / band_h[y, x] or pfrac[y, x] < 0.9 / plot_w[y, x]:
            val[y, x] = BUND
            continue
        hsh = (b * 73856093 ^ p * 19349663) & 0xffff
        if hsh % 23 == 0:
            val[y, x] = FLOOD[hsh % 3]
        else:
            val[y, x] = TER[hsh % len(TER)]

# river: rocky bed, grey-blue water catching the sky, white rapids
RIVER = []
bank_n = value_noise(H, 9, 95)
for y in range(362, H):
    t = (y - 362) / (H - 362)
    cx = 600 - 230 * math.sin(t * 2.3) - 40 * t + 6 * math.sin(y / 13.0)
    w = (3 + t * 34) * (1 + 0.25 * bank_n[y])                         # irregular width
    RIVER.append((y, cx, w))
for y, cx, w in RIVER:
    t = (y - 362) / (H - 362)
    for x in range(int(cx - w) - 4, int(cx + w) + 5):
        if not 0 <= x < W:
            continue
        d = abs(x - cx) / max(w, 1)
        if d > 1.0:
            if d < 1.0 + 2.5 / max(w, 1):
                val[y, x] = C("7a7464") if (x * 7 + y * 3) % 6 else C("5a5650")     # stones at the water's edge
            continue
        base = mix(C("ffe0b0"), C("8a7cb0"), min(1.0, t * 1.5))       # mirrors the sky: gold far, violet near
        if d > 0.72:
            base = mix(base, C("4e7a48"), 0.55)                      # reflection of the green banks
        elif d < 0.25 and t > 0.3:
            base = mix(base, C("fff4dc"), 0.35)                      # bright sheen down the middle
        val[y, x] = base
        if d < 0.6 and rng.random() < 0.006:
            val[y, x] = C("fffaf0")                                  # sparkle
        if d < 0.75 and rng.random() < 0.008:                        # elongated foam streaks along the flow
            for k in range(rng.randint(3, 8)):
                X = x + k
                if 0 <= X < W:
                    val[y, X] = C("eef2f0")
        continue
        val[y, x] = base

# groves: clusters of round crowns along the river and between fields
grove_pts = []
def crown(arr, cx, cy, r, pal):
    for dx, dy, cls in crown_tpl(r):
        X, Y = cx + dx, cy + dy
        if 0 <= X < W and 0 <= Y < H:
            arr[Y, X] = pal[1 + cls]


GROVE_PAL = [C("1c3c22"), C("234a2a"), C("2f6230"), C("468038"), C("6aa044")]
for i_, (y, cx, w) in enumerate(RIVER):
    if i_ % 5 == 0:
        for side in (-1, 1):
            if rng.random() < 0.75:
                grove_pts.append((int(cx + side * (w + 3 + rng.randint(0, 4))), y))
groves = [(430, 400, 40, 14), (720, 420, 50, 16), (300, 470, 60, 18), (900, 480, 70, 20), (160, 420, 40, 16),
          (1050, 410, 60, 18), (560, 500, 30, 10)]
for gx, gy, gw, gn in groves:
    for _ in range(gn):
        grove_pts.append((int(gx + rng.gauss(0, gw / 2)), int(gy + rng.gauss(0, gw / 6))))
for cx, cy in sorted(grove_pts, key=lambda p: p[1]):
    if cy > TERRACE_TOP[min(max(cx, 0), W - 1)]:
        crown(val, cx, cy, 3 + int((cy - 360) / 40), GROVE_PAL)
tint(val, HAZE, 0.12)
save(val, "valley")
VALLEY_H = vtop

# ================================================================== village (gaon): dense cluster against the right ridge
vil = layer()
WALLS = [C("e8e2d0"), C("d8c48a"), C("c89a60"), C("b0684a"), C("e0d0b0")]
ROOFS = [C("4e3c36"), C("5c463c"), C("6a4c3c"), C("3e3434"), C("5a4e3a")]
ROOF_LIT = C("8e7262")


def house(cx, by, w, wall_h, roof_h):
    """Seen from above at an angle: a short wall strip under a big dark hipped roof."""
    wall = rng.choice(WALLS)
    roof = rng.choice(ROOFS)
    x0 = cx - w // 2
    for y in range(by - wall_h, by):
        for x in range(x0, x0 + w):
            vil[y, x] = mix(wall, C("4a3a30"), 0.35) if x < x0 + 2 else wall
    if w > 9:
        vil[by - wall_h + 1:by, cx] = C("3a2a20")                  # doorway
    for k in range(roof_h):                                          # hipped roof: trapezoid narrowing upward
        y = by - wall_h - k
        inset = (k * (w // 2 - 2)) // max(1, roof_h)
        for x in range(x0 - 1 + inset, x0 + w + 1 - inset):
            c = roof
            if x >= x0 + w - inset - 2:
                c = ROOF_LIT                                         # sunlit hip (right)
            elif k == 0:
                c = mix(roof, C("1a1412"), 0.4)                      # eave shadow
            elif (x + k) % 4 == 0:
                c = mix(roof, C("1a1412"), 0.2)                      # tile courses
            vil[y, x] = c
    for x in range(x0 + (roof_h * (w // 2 - 2)) // max(1, roof_h), x0 + w - (roof_h * (w // 2 - 2)) // max(1, roof_h)):
        vil[by - wall_h - roof_h, x] = ROOF_LIT                      # ridge line


def palm(cx, by, ht):
    """Coconut palm: thin leaning trunk, radiating fronds."""
    lean = rng.choice([-1, 1])
    for k in range(ht):
        x = cx + int(lean * (k / ht) ** 2 * 4)
        vil[by - k, x] = C("6a5a48")
    tx, ty = cx + lean * 4, by - ht
    for ang in range(0, 360, 40):
        a_ = math.radians(ang + rng.randint(-10, 10))
        ln = rng.randint(6, 9)
        for s in range(ln):
            x = int(tx + math.cos(a_) * s)
            y = int(ty + math.sin(a_) * s * 0.6 + (s * s) / 14.0)    # fronds droop
            if 0 <= x < W and 0 <= y < H:
                vil[y, x] = C("4e8a3a") if s < ln - 2 else C("7ab04a")


# cluster: rows stepping up the slope at the foot of the right ridge
spots = []
for _ in range(400):
    cx = int(rng.gauss(820, 60))
    by = int(rng.gauss(420, 22))
    if not (690 < cx < 960 and 380 < by < 470):
        continue
    if any(abs(cx - sx) < 13 and abs(by - sy) < 7 for sx, sy in spots):
        continue
    spots.append((cx, by))
for cx, by in sorted(spots, key=lambda s: s[1]):
    r_ = rng.random()
    if r_ < 0.12:
        crown(vil, cx, by - 4, rng.randint(4, 6), GROVE_PAL)
    elif r_ < 0.2:
        palm(cx, by, rng.randint(14, 20))
    else:
        sc = 1 + (by - 380) / 160
        house(cx, by, int(rng.randint(12, 18) * sc), int(rng.randint(3, 4) * sc), int(rng.randint(5, 7) * sc))
SMOKE = [(spots[i][0], spots[i][1] - 12) for i in (3, 9, 15, 22) if i < len(spots)]

# temple in a walled stone courtyard by the river, with a deepmal
TS, TS_LT, TS_DK = C("5e5866"), C("e0b088"), C("3a3644")
tx, ty = 640, 404
for y in range(ty - 10, ty + 8):                                     # courtyard (paved, seen from above)
    for x in range(tx - 28, tx + 30):
        edge = y in (ty - 10, ty + 7) or x in (tx - 28, tx + 29)
        vil[y, x] = C("8a8090") if edge else C("b8a898")
for y in range(ty - 6, ty + 3):                                      # mandapa
    for x in range(tx - 16, tx + 2):
        vil[y, x] = TS_LT if y == ty - 6 else (TS_DK if (x - tx) % 4 == 0 else TS)
for k in range(26):                                                  # shikhara
    y = ty + 2 - k
    half = 9 - k // 3
    for x in range(tx + 8 - half, tx + 9 + half):
        vil[y, x] = TS_LT if x >= tx + 8 + half - 2 else (TS_DK if k % 3 == 0 else TS)
vil[ty - 25:ty - 23, tx + 8] = C("f0c050")
TEMPLE_FLAG = (tx + 8, ty - 25)
dm = tx - 22
for y in range(ty - 18, ty + 2):                                     # deepmal
    vil[y, dm:dm + 3] = TS
    vil[y, dm + 2] = TS_LT
    if (y - ty) % 4 == 0:
        vil[y, dm - 1] = TS_DK
        vil[y, dm + 3] = TS_LT
DEEPMAL = (dm + 1, ty - 18)
crown(vil, tx + 40, ty - 6, 7, GROVE_PAL)                            # temple's peepal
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
FACT = {"clouds_hi": 0.03, "range0": 0.04, "range1": 0.08, "clouds_lo": 0.12, "range2": 0.14, "hero": 0.25,
        "sides": 0.38, "valley": 0.5, "village": 0.5, "foreground": 1.0}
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
for name in ["clouds_hi", "range0", "range1", "clouds_lo", "range2", "hero"]:
    prev.alpha_composite(Image.open(OUT / f"{name}.png"), (-int(PAN * FACT[name]), 0))
fall0 = Image.open(OUT / "falls.png").crop((0, 0, FALLS_POS[2], 240))
prev.alpha_composite(fall0, (FALLS_POS[0] - int(PAN * FACT["hero"]), FALLS_POS[1]))
prev.alpha_composite(Image.open(OUT / "mist.png"), (-40, 300))
for name in ["sides", "valley", "village", "foreground"]:
    prev.alpha_composite(Image.open(OUT / f"{name}.png"), (-int(PAN * FACT[name]), 0))
prev.resize((SW * 2, SH * 2), Image.NEAREST).save(PREV / "valley_static.png")
prev.save(PREV / "valley_static_1x.png")
print("ok")
