"""Prologue look test: a Sahyadri valley at dawn after the monsoon rain.

Every layer is drawn here from scratch (no generated or traced images), using
reference photos of the Sahyadri, Pratapgad, Konkan villages and Hemadpanti
temples as guides (art_src/refs/).

Visual notes from the references:
  - flat-topped plateaus with steep, stepped basalt scarps and visible strata
  - monsoon greens; lime terraced paddies in the valleys
  - dark basalt fort walls following the ridgeline, rounded bastions (buruj)
  - Konkan houses: low, red clay-tile roofs, ochre/white walls
  - mist draped across the hills, waterfalls on cliff faces

Run: python3 art_src/make_valley.py   -> assets/valley/*.png
"""
from pathlib import Path
import random
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets/valley"
PREV = ROOT / "art_src/preview"
OUT.mkdir(parents=True, exist_ok=True)
PREV.mkdir(parents=True, exist_ok=True)

W, H = 800, 360          # layers are wider than the 640px screen for the camera pan
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16.0


def hexc(s, a=255):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)


def dither_pick(x, y, t, c0, c1):
    """Ordered dither between two colours: t=0 -> c0, t=1 -> c1."""
    return c1 if t > BAYER[y % 4, x % 4] else c0


def ramp_pick(x, y, t, ramp, band=0.35):
    """Colour bands along a ramp; dither only in the last `band` of each step."""
    t = min(max(t, 0.0), 0.9999)
    f = t * (len(ramp) - 1)
    i = int(f)
    k = f - i
    k = 0.0 if k < 1 - band else (k - (1 - band)) / band
    return dither_pick(x, y, k, ramp[i], ramp[min(i + 1, len(ramp) - 1)])


# ---------------------------------------------------------------- terrain

def mesa_profile(mesas, base, rng, jitter=1):
    """Surface y per x for flat-topped Sahyadri plateaus.

    mesas: (x0, x1, top_y, cliff_h, spread). Each side drops `cliff_h` px almost
    vertically (the basalt scarp, with small ledges), then the slope flares out
    over roughly `spread` px down to `base` - steep near the top, gentle below.
    """
    h = np.full(W, float(base))
    for x0, x1, top, cliff, spread in mesas:
        slope_drop = base - top - cliff
        for x in range(W):
            if x0 <= x <= x1:
                y = top
            else:
                d = x0 - x if x < x0 else x - x1
                cliff_part = min(1.0, d / max(1.0, cliff / 7.0))
                ledge = 2 if (d // 3) % 2 == 0 and cliff_part < 1 else 0
                y = top + cliff * cliff_part + ledge
                if d > cliff / 7.0:
                    e = d - cliff / 7.0
                    f = min(1.0, e / spread)
                    g = 1 - (1 - f) ** 1.4
                    # Deccan-trap benches: the slope pauses on ledges partway down
                    for b_at, b_w in ((0.35, 0.06), (0.68, 0.05)):
                        if g > b_at:
                            g = max(b_at, g - b_w)
                    bumps = (7 * np.sin(x / 11.0 + top) + 4 * np.sin(x / 5.3 + x0) + 2 * np.sin(x / 2.1)) \
                        * min(1.0, e / 10) * (1 - f) ** 0.5
                    y = top + cliff + slope_drop * g + bumps
            h[x] = min(h[x], y)
    noise = np.zeros(W)
    v = 0.0
    for x in range(W):
        if rng.random() < 0.15:
            v = rng.choice([-1, 0, 0, 1]) * jitter
        noise[x] = v
    return np.round(h + noise).astype(int)


def mesa_tops(mesas):
    """Per x: (top_y, cliff_h) of the plateau that owns this column, for cliff-band shading."""
    info = {}
    for x0, x1, top, cliff, spread in mesas:
        for x in range(max(0, x0 - 40), min(W, x1 + 41)):
            if x not in info or top < info[x][0]:
                info[x] = (top, cliff)
    return info


def paint_terrain(img, h, ramp, rim, lit, rock, rock_dk, mesas=None, veg=None, rng=None,
                  depth=70, ravines=0.0):
    """Backlit dawn shading (sun behind the hills, to the right):
       - warm rim on the top edge, brighter on slopes facing the sun (right side)
       - a dark basalt cliff band under each plateau top, with rain streaks
       - optional ravines (vertical dark creases) and forest speckle on the slopes
    """
    px = img.load()
    tops = mesa_tops(mesas) if mesas else {}
    rav = {}
    if ravines and rng:
        for x in range(W):
            if rng.random() < ravines:
                ln = rng.randint(8, 30)
                for k in range(ln):
                    rav[(x + (k // 6) * rng.choice([-1, 0, 1]), k)] = True
    for x in range(W):
        top = h[x]
        left = h[max(x - 1, 0)]
        right = h[min(x + 1, W - 1)]
        sun_face = right - left > 1          # ground falls toward the sun side -> catches light
        mtop, mcliff = tops.get(x, (None, 0))
        for y in range(max(top, 0), H):
            s = y - top
            c = ramp_pick(x, y, s / depth, ramp)
            # basalt scarp band just under the plateau top
            if mtop is not None and mtop <= y < mtop + mcliff and y >= top:
                c = rock_dk if (y - mtop) % 4 == 3 else rock     # horizontal basalt strata
                if (x * 7) % 11 == 0 and y > mtop + 2:
                    c = rock_dk                          # occasional rain streak
            elif veg and rng and s > 2 and rng.random() < veg[2]:
                c = veg[0] if rng.random() < 0.55 else veg[1]
            below = y - (mtop + mcliff if mtop is not None else top) - 1
            if below >= 0 and (x, below) in rav:
                c = dither_pick(x, y, 0.75, c, rock_dk)
            if sun_face and s < 6:
                c = dither_pick(x, y, 0.75 - s / 8, c, lit)
            px[x, y] = c
        if 0 <= top < H:
            px[x, top] = rim
            if sun_face and top + 1 < H:
                px[x, top + 1] = rim


def new_layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


rng = random.Random(7)

# ---------------------------------------------------------------- far plateaus (hazy)
far = new_layer()
FAR_M = [(0, 120, 132, 8, 70), (210, 330, 140, 6, 60), (430, 560, 122, 9, 75), (650, 800, 136, 8, 70)]
far_h = mesa_profile(FAR_M, base=250, rng=rng)
paint_terrain(far, far_h,
              ramp=[hexc("8f88b0"), hexc("8079a6"), hexc("736d9c")],
              rim=hexc("f0c0a0"), lit=hexc("c8a6b4"), rock=hexc("7a7098"), rock_dk=hexc("6c6490"),
              mesas=FAR_M, depth=110)
far.save(OUT / "far_ridge.png")

# ---------------------------------------------------------------- mid ridge + fort (the hero)
mid = new_layer()
MID_M = [(0, 80, 182, 10, 55), (360, 500, 152, 12, 80), (640, 760, 172, 10, 60)]
mid_h = mesa_profile(MID_M, base=300, rng=rng)
paint_terrain(mid, mid_h,
              ramp=[hexc("4e7468"), hexc("42665e"), hexc("385a56"), hexc("2f4e4e")],
              rim=hexc("ffc27a"), lit=hexc("9aa06a"), rock=hexc("4a5258"), rock_dk=hexc("3a4048"),
              mesas=MID_M, veg=(hexc("3c6458"), hexc("54806a"), 0.16), rng=rng, depth=90, ravines=0.03)

# Fort: basalt curtain wall with rounded bastions along the hero plateau.
mp = mid.load()
WALL, WALL_LIT, WALL_DK = hexc("343844"), hexc("c89a7a"), hexc("22242e")
x0, x1 = 366, 494
bastions = [366, 398, 430, 462, 494]
for x in range(x0, x1 + 1):
    base_y = int(mid_h[x])
    near_b = min(abs(x - b) for b in bastions)
    wall_h = 6 if near_b > 3 else (9 if near_b <= 1 else 8)
    for k in range(wall_h):
        y = base_y - k
        c = WALL_DK if (k < 2 or x % 6 == 0) else WALL
        mp[x, y] = c
    top_y = base_y - wall_h
    if near_b > 3:
        if x % 3 != 2:                               # merlons
            mp[x, top_y] = WALL
            mp[x, top_y - 1] = WALL_LIT if x % 3 == 0 else WALL
    else:
        mp[x, top_y] = WALL_LIT                       # bastion cap catches the sunrise
# gateway
for y in range(int(mid_h[446]) - 5, int(mid_h[446])):
    for x in range(444, 449):
        mp[x, y] = hexc("12131a")
mid.save(OUT / "mid_ridge.png")
FLAG_POS = (430, int(mid_h[430]) - 18)

# ---------------------------------------------------------------- near hills + valley floor
near = new_layer()
NEAR_M = [(-200, -40, 196, 6, 110), (860, 1000, 190, 6, 130)]
near_h = mesa_profile(NEAR_M, base=264, rng=rng)
for x in range(W):
    near_h[x] = min(near_h[x], 262 + int(2 * np.sin(x / 41.0)))
paint_terrain(near, near_h,
              ramp=[hexc("4a8040"), hexc("3e7038"), hexc("336034"), hexc("2a522e")],
              rim=hexc("f2d080"), lit=hexc("8ab050"), rock=hexc("39443a"), rock_dk=hexc("2a3430"),
              mesas=NEAR_M, veg=(hexc("2f5c32"), hexc("5a9446"), 0.20), rng=rng, depth=70, ravines=0.02)
np_ = near.load()

# Terraced paddies: bands get taller toward us (perspective); each band has its
# own staggered plot boundaries; the field area has an irregular outline.
TER = [hexc("b8d46c"), hexc("a2c660"), hexc("8ebb56"), hexc("7aa94e"),
       hexc("d8c86a"), hexc("6e9a48"), hexc("a89a5a"), hexc("c4d878")]   # ripe gold, young, fallow
bands = []
y = 268
while y < 345:
    hgt = 2 + int((y - 268) / 14)
    edges, ex = [], rng.randint(90, 130)
    while ex < 700:
        edges.append(ex)
        ex += rng.randint(18, 30) + hgt * 4
    bands.append((y, hgt, edges))
    y += hgt + 1
field_l = lambda yy: 120 + 30 * np.sin(yy / 9.0) - (yy - 268) * 0.6
field_r = lambda yy: 600 + 25 * np.sin(yy / 7.0 + 1) + (yy - 268) * 0.4
for bi, (by, hgt, edges) in enumerate(bands):
    for yy in range(by - 1, by + hgt):
        for x in range(W):
            if np_[x, yy][3] == 0 or yy < near_h[x] + 3:
                continue
            if not field_l(yy) < x < field_r(yy):
                continue
            if yy == by - 1:
                np_[x, yy] = hexc("5c8a42")             # bund
                continue
            slant = (yy - by)                           # plot boundaries lean a little
            if any(abs(x - e - slant) == 0 for e in edges):
                np_[x, yy] = hexc("6a9848")
                continue
            plot = sum(1 for e in edges if e + slant < x)
            c = TER[(bi * 5 + plot * 3 + (plot * plot + bi) % 3) % len(TER)]
            if yy < 285 and BAYER[yy % 4, x % 4] < (285 - yy) / 40:
                c = hexc("9ab878")                      # morning haze on the far fields
            if rng.random() < 0.012:
                c = hexc("e2f0a0")                      # light catching flooded paddy
            np_[x, yy] = c
# hedges / tree clumps scattered along some bunds
for _ in range(60):
    bi = rng.randrange(len(bands))
    by, hgt, edges = bands[bi]
    hx = rng.randint(130, 600)
    if field_l(by) < hx < field_r(by):
        for k in range(rng.randint(3, 9)):
            for dy in range(min(3, hgt + 1)):
                np_[hx + k, by - 1 - dy] = hexc("2f6034") if dy else hexc("3c7038")

# River: emerges from between the hills, widens as it nears us; mirrors the dawn sky.
RIVER = []
for y in range(264, H):
    t = (y - 264) / (H - 264)
    cx = 210 + 120 * np.sin(t * 2.4 + 0.2) + t * 230
    w = 3 + t * 40
    RIVER.append((y, cx, w))
WATER = [hexc("ffe4a8"), hexc("f6b070"), hexc("d27a6c"), hexc("8a5c86"), hexc("4a3e72"), hexc("2e2a58")]
RIPPLES = set()
for _ in range(220):
    ry = rng.randint(266, H - 1)
    rx = rng.randint(-30, 30)
    ln = rng.randint(2, 7)
    for k in range(ln):
        RIPPLES.add((ry, rx + k))
for y, cx, w in RIVER:
    t = (y - 264) / (H - 264)
    for x in range(int(cx - w) - 1, int(cx + w) + 2):
        if not 0 <= x < W:
            continue
        d = abs(x - cx) / max(w, 1)
        if d > 1.0:
            np_[x, y] = hexc("2c4a30")                 # dark muddy bank
            continue
        # brighter down the middle (sky reflection), darker towards the banks
        c = ramp_pick(x, y, min(0.95, t * 0.75 + d * 0.5), WATER)
        rel = int(round((x - cx) / max(w, 1) * 30))
        if d < 0.85 and (y, rel) in RIPPLES:
            c = hexc("fff2c8") if t < 0.5 else hexc("f0a878")   # ripples catch the sunrise
        np_[x, y] = c
near.save(OUT / "near_valley.png")

# ---------------------------------------------------------------- village, temple ghat, trees
vil = new_layer()
vp = vil.load()
ROOF, ROOF_DK, ROOF_LT = hexc("b4482c"), hexc("7a2e20"), hexc("e07c4c")
WALLC, WALLC_DK = hexc("e8d2a0"), hexc("a08060")


def house(x, y, w, h, roof_h):
    """Konkan house: low ochre walls under a deep hipped clay-tile roof. (x, y) = bottom-left."""
    for yy in range(y - h, y):
        for xx in range(x + 1, x + w - 1):
            vp[xx, yy] = WALLC_DK if (xx == x + 1 or yy == y - h) else WALLC
    for yy in range(y - 3, y):
        vp[x + w // 2, yy] = hexc("3a2a20")
    for k in range(roof_h):
        yy = y - h - k
        for xx in range(x - 1 + k, x + w + 1 - k):
            c = ROOF_DK if k == 0 else (ROOF_LT if xx >= x + w - k - 1 else ROOF)
            if k > 0 and (xx + k) % 3 == 0 and c == ROOF:
                c = hexc("9c3e26")                      # tile courses
            vp[xx, yy] = c


def round_tree(cx, cy, r, trunk=6):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r - 2, cx + r + 3):
            d = ((xx - cx) / (r + 2)) ** 2 + ((yy - cy) / r) ** 2
            if d <= 1.0 and not (d > 0.8 and rng.random() < 0.4):
                lit = (xx - cx) > 0 and (yy - cy) < r * 0.3 and d > 0.45
                vp[xx, yy] = hexc("6aa048") if lit else (hexc("2e6634") if d < 0.6 else hexc("21502a"))
    for yy in range(cy + r - 1, cy + r + trunk):
        vp[cx, yy] = hexc("3a2a1e")


for tx_, ty_, r_ in [(118, 258, 11), (262, 262, 6), (300, 266, 7), (560, 258, 9), (604, 262, 6)]:
    round_tree(tx_, ty_, r_)
for hx, hy, hw, hh, rh in [(132, 276, 16, 5, 5), (152, 280, 14, 5, 5), (170, 274, 18, 6, 6),
                           (192, 279, 13, 5, 4), (210, 276, 16, 5, 5), (520, 272, 15, 5, 5), (540, 276, 12, 4, 4)]:
    house(hx, hy, hw, hh, rh)

# Hemadpanti stone temple on the river bank, with ghat steps down to the water.
TS, TS_LT, TS_DK = hexc("5c5664"), hexc("d0a080"), hexc("3a3642")
tx, ty = 246, 286
for yy in range(ty - 9, ty):                            # mandapa with pillars
    for xx in range(tx - 10, tx + 8):
        c = TS
        if yy == ty - 9:
            c = TS_LT
        elif (xx - tx) % 3 == 0 and yy > ty - 8:
            c = TS_DK
        vp[xx, yy] = c
for k in range(20):                                     # stepped shikhara
    yy = ty - 10 - k
    half = 7 - k // 3
    for xx in range(tx + 2 - half, tx + 3 + half):
        c = TS_LT if xx >= tx + 2 + half - 1 else (TS_DK if k % 3 == 0 else TS)
        vp[xx, yy] = c
for yy in (ty - 30, ty - 31):
    vp[tx + 2, yy] = hexc("f0c050")                     # kalash
TEMPLE_FLAG = (tx + 2, ty - 32)
for i in range(4):                                      # ghat steps toward the river
    for xx in range(tx - 12 + i * 2, tx + 12 + i * 2):
        vp[xx, ty + i * 2] = TS_LT if i % 2 == 0 else TS
        vp[xx, ty + i * 2 + 1] = TS_DK
vil.save(OUT / "village.png")
SMOKE = [(178, 266), (139, 269), (216, 269), (526, 265)]

# ---------------------------------------------------------------- foreground framing tree (backlit) + grass
fg = new_layer()
fp = fg.load()
FG0, FG1, FG_RIM, FG_RIM2 = hexc("0e1712"), hexc("18281e"), hexc("f0a050"), hexc("b0602c")
mask = np.zeros((H, W), bool)


def stroke(a, b, r0, r1):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n + 1):
        t = i / n
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t
        r = r0 + (r1 - r0) * t
        for yy in range(int(y - r), int(y + r) + 1):
            for xx in range(int(x - r), int(x + r) + 1):
                if 0 <= xx < W and 0 <= yy < H and (xx - x) ** 2 + (yy - y) ** 2 <= r * r:
                    mask[yy, xx] = True


# trunk and branches (mango tree leaning in from the left)
stroke((34, 362), (52, 200), 17, 11)
stroke((52, 200), (68, 96), 11, 7)
for start, end in [((64, 120), (170, 46)), ((60, 140), (240, 78)), ((66, 104), (120, 18)), ((60, 110), (20, 40)), ((120, 80), (205, 30))]:
    stroke(start, end, 5, 2)
# leaf clusters: many small blobs around the branch ends, ragged edge
for cx_, cy_, n in [(170, 46, 70), (240, 78, 55), (120, 18, 70), (30, 40, 60), (80, 70, 50), (205, 30, 45)]:
    for _ in range(n * 2):
        bx = cx_ + rng.gauss(0, 16)
        by = cy_ + rng.gauss(0, 10)
        rx = rng.randint(3, 7)
        for yy in range(int(by - rx), int(by + rx) + 1):
            for xx in range(int(bx - rx - 1), int(bx + rx + 2)):
                if 0 <= xx < W and 0 <= yy < H and ((xx - bx) / (rx + 1)) ** 2 + ((yy - by) / rx) ** 2 <= 1:
                    mask[yy, xx] = True
edge_leaves = []
for y in range(1, H - 1):
    for x in range(1, W - 1):
        if mask[y, x] and not mask[y - 1, x] and rng.random() < 0.3:
            edge_leaves.append((x + rng.choice([-1, 0, 1]), y - 1))
        if mask[y, x] and not mask[y, x + 1] and rng.random() < 0.3:
            edge_leaves.append((x + 1, y + rng.choice([-1, 0, 1])))
for x, y in edge_leaves:
    if 0 <= x < W and 0 <= y < H:
        mask[y, x] = True
for y in range(H):
    for x in range(W):
        if not mask[y, x]:
            continue
        right_open = x + 1 < W and not mask[y, x + 1]
        down_open = y + 1 < H and not mask[y + 1, x]
        c = FG1 if rng.random() < 0.25 else FG0
        if right_open:
            c = FG_RIM                                  # sun is to the right: rim light
        elif down_open and rng.random() < 0.5:
            c = FG_RIM2
        fp[x, y] = c
# grass along the bottom, tips catching the light
for x in range(W):
    gh = 9 + int(3 * np.sin(x / 7.0) + 2 * np.sin(x / 3.1))
    for y in range(H - gh, H):
        fp[x, y] = FG0 if y > H - gh + 2 else FG1
    if x % 2 == 0:
        blade = rng.randint(2, 8)
        lean = rng.choice([-1, 0, 1])
        for k in range(blade):
            yy = H - gh - k
            xx = x + (lean if k > blade // 2 else 0)
            if 0 <= yy < H and 0 <= xx < W:
                fp[xx, yy] = FG_RIM if k == blade - 1 else FG1
fg.save(OUT / "foreground.png")

# ---------------------------------------------------------------- mist band (tileable)
mist = Image.new("RGBA", (W, 80), (0, 0, 0, 0))
mpx = mist.load()
blobs = [(rng.randint(0, W), rng.randint(20, 60), rng.randint(30, 90), rng.randint(8, 18)) for _ in range(40)]
for x in range(W):
    for y in range(80):
        v = 0.0
        for bx, by, rx, ry in blobs:
            for off in (-W, 0, W):                      # wrap so it tiles horizontally
                d = ((x - bx - off) / rx) ** 2 + ((y - by) / ry) ** 2
                if d < 1:
                    v = max(v, 1 - d)
        if v > BAYER[y % 4, x % 4] * 0.9:
            a = 120 if v < 0.5 else 170
            mpx[x, y] = (236, 226, 232, a)
mist.save(OUT / "mist.png")

# ---------------------------------------------------------------- small animated sprites
# Bhagwa jhenda: saffron swallow-tailed flag, 4 frames, 12x8
flag = Image.new("RGBA", (12 * 4, 10), (0, 0, 0, 0))
fpx = flag.load()
SAF, SAF_DK = hexc("f08a24"), hexc("c0601a")
for f in range(4):
    for y in range(10):
        fpx[f * 12, y] = hexc("2a2020")                 # pole
    for x in range(1, 11):
        wave = int(round(np.sin((x + f * 2.5) / 2.2)))
        top = 1 + wave
        length = 7 - abs(x - 5) // 4
        for y in range(top, top + max(2, 5 - x // 3)):
            fpx[f * 12 + x, y] = SAF if (x + y) % 5 else SAF_DK
        # swallow-tail notch
        if x >= 9:
            fpx[f * 12 + x, top + 2] = (0, 0, 0, 0)
flag.save(OUT / "flag.png")

# Bird (black kite) silhouette, 2 frames 7x4
bird = Image.new("RGBA", (14, 4), (0, 0, 0, 0))
bpx = bird.load()
B = hexc("2a2030")
for x, y in [(0, 0), (1, 1), (2, 1), (3, 2), (4, 1), (5, 1), (6, 0)]:
    bpx[x, y] = B
for x, y in [(0, 3), (1, 2), (2, 2), (3, 2), (4, 2), (5, 2), (6, 3)]:
    bpx[7 + x, y] = B
bird.save(OUT / "bird.png")

# Waterfall on the mid ridge's left cliff (x ~ 140, falls ~60px). 4 frames, 5 wide.
wf_x, wf_top = 356, int(mid_h[356])
wf_len = 70
wfall = Image.new("RGBA", (5 * 4, wf_len), (0, 0, 0, 0))
wpx = wfall.load()
for f in range(4):
    for y in range(wf_len):
        for x in range(5):
            if x in (0, 4) and y < 6:
                continue
            ph = (y + f * 3 + x * 2) % 7
            c = (230, 236, 240, 230) if ph < 4 else (180, 196, 210, 200)
            if y > wf_len - 6:
                c = (240, 240, 245, 160 - (y - (wf_len - 6)) * 20)     # spray
            wpx[f * 5 + x, y] = c
wfall.save(OUT / "waterfall.png")

# Positions the Godot scene needs (layer-local pixels)
import json
json.dump({"flag": FLAG_POS, "temple_flag": TEMPLE_FLAG, "smoke": SMOKE,
           "waterfall": [wf_x - 2, wf_top + 2]}, open(OUT / "points.json", "w"))

# ---------------------------------------------------------------- static preview (end of the pan)
PAN = 160
FACT = {"far_ridge": 0.15, "mid_ridge": 0.35, "mist": 0.45, "near_valley": 0.6, "village": 0.6, "foreground": 1.0}
SKY = [hexc("231e48"), hexc("3a2c5e"), hexc("6a3c6a"), hexc("a8506a"), hexc("dc7458"), hexc("f4a456"), hexc("ffd486")]
sky = Image.new("RGBA", (640, H))
sp = sky.load()
sun = (400, 132)
for y in range(H):
    for x in range(640):
        t = (y / 210) ** 1.1
        d = ((x - sun[0]) ** 2 + ((y - sun[1]) * 1.6) ** 2) ** 0.5
        t = t + max(0.0, 0.35 - d / 400)                # warm glow around the sun
        sp[x, y] = ramp_pick(x, y, t, SKY)
for y in range(H):
    for x in range(640):
        d = ((x - sun[0]) ** 2 + (y - sun[1]) ** 2) ** 0.5
        if d < 9:
            sp[x, y] = hexc("fff2c8")
        elif d < 11 and BAYER[y % 4, x % 4] > 0.5:
            sp[x, y] = hexc("ffe4a0")
prev = sky.copy()


def put(name, y=0):
    im = Image.open(OUT / f"{name}.png")
    prev.alpha_composite(im, (-int(PAN * FACT[name]), y))


put("far_ridge")
put("mid_ridge")
put("mist", 196)
put("near_valley")
put("village")
put("foreground")
prev.resize((1280, 720), Image.NEAREST).save(PREV / "valley_static.png")
print("ok")
