"""Title logo: JAI SHIVRAI as pixel-art gold metal.

Influences (not copied): the metallic bevelled lettering of Maratha film posters
(Sherr Shivraaj, Chhaava). Pixel treatment:
  - letters rendered without anti-aliasing, then filled with banded gold
    (bronze -> gold -> pale highlight band -> gold -> bronze), a bevel
    (light top edges, dark bottom edges), dark outline and drop shadow
  - a Devanagari-style shirorekha (headline bar) joins the letters at the top
  - "॥ जय शिवराय ॥" in Devanagari above; a curved talwar under the subtitle

Run: python3 art_src/make_title.py -> assets/ui/title.png
"""
from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets/fonts"
OUT = ROOT / "assets/ui"
OUT.mkdir(parents=True, exist_ok=True)

W, H = 640, 200


def text_mask(text, font, size):
    """Binary (aliased) mask of text."""
    img = Image.new("L", size, 0)
    d = ImageDraw.Draw(img)
    d.fontmode = "1"                     # no anti-aliasing: crisp pixel edges
    bbox = d.textbbox((0, 0), text, font=font)
    w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
    d.text(((size[0] - w) // 2 - bbox[0], (size[1] - h) // 2 - bbox[1]), text, font=font, fill=255)
    return np.array(img) > 127


def shift(m, dx, dy):
    out = np.zeros_like(m)
    h, w = m.shape
    ys = slice(max(dy, 0), h + min(dy, 0))
    xs = slice(max(dx, 0), w + min(dx, 0))
    ys2 = slice(max(-dy, 0), h + min(-dy, 0))
    xs2 = slice(max(-dx, 0), w + min(-dx, 0))
    out[ys, xs] = m[ys2, xs2]
    return out


def dilate(m, r=1):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if abs(dx) + abs(dy) <= r:
                out |= shift(m, dx, dy)
    return out


GOLD = [(70, 32, 14), (122, 64, 22), (176, 108, 34), (226, 160, 56), (250, 206, 110), (255, 238, 190)]


def metal(mask, top, bottom):
    """Banded gold fill with a bevel, by row position inside [top, bottom]."""
    h, w = mask.shape
    out = np.zeros((h, w, 4), np.uint8)
    span = max(1, bottom - top)
    for y in range(h):
        t = (y - top) / span
        # bright band just above the middle, darker toward the bottom: polished metal
        if t < 0.12:
            k = 4
        elif t < 0.36:
            k = 3
        elif t < 0.46:
            k = 5
        elif t < 0.58:
            k = 4
        elif t < 0.78:
            k = 2
        else:
            k = 1
        out[y, mask[y]] = (*GOLD[k], 255)
    # bevel: top edges catch light, bottom edges fall into shadow
    top_edge = mask & ~shift(mask, 0, 1)
    bot_edge = mask & ~shift(mask, 0, -1)
    left_edge = mask & ~shift(mask, 1, 0)
    out[top_edge] = (*GOLD[5], 255)
    out[left_edge & ~top_edge] = (*GOLD[4], 255)
    out[bot_edge] = (*GOLD[0], 255)
    return out


canvas = np.zeros((H, W, 4), np.uint8)

# --- main title
cinzel = ImageFont.truetype(str(FONTS / "Cinzel.ttf"), 62)
try:
    cinzel.set_variation_by_axes([900])
except Exception:
    pass
mask = text_mask("JAI SHIVRAI", cinzel, (W, 90))
ys, xs = np.nonzero(mask)
top, bottom = ys.min(), ys.max()
# shirorekha: headline bar across the cap line, joining the letters, with pointed ends
bar = np.zeros_like(mask)
x0, x1 = xs.min() - 10, xs.max() + 10
for x in range(x0, x1 + 1):
    tip = min(x - x0, x1 - x)
    th = 4 if tip > 6 else max(1, tip // 2 + 1)
    for k in range(th):
        bar[top - 1 + k - (th // 2), x] = True
mask = mask | bar
ys, xs = np.nonzero(mask)
top, bottom = ys.min(), ys.max()
title = metal(mask, top, bottom)
outline = dilate(mask, 2) & ~mask
shadow = shift(dilate(mask, 2), 3, 4) & ~dilate(mask, 2)
layer = np.zeros((90, W, 4), np.uint8)
layer[shadow] = (10, 4, 6, 170)
layer[outline] = (38, 12, 8, 255)
layer[mask] = title[mask]
canvas[52:142] = layer

# --- Devanagari above: ॥ जय शिवराय ॥ (saffron)
yatra = ImageFont.truetype(str(FONTS / "YatraOne-Regular.ttf"), 22, layout_engine=ImageFont.Layout.RAQM)
dmask = text_mask("॥ जय शिवराय ॥", yatra, (W, 40))
dl = np.zeros((40, W, 4), np.uint8)
dl[dilate(dmask, 1) & ~dmask] = (40, 10, 6, 255)
dl[dmask] = (255, 150, 50, 255)
dl[dmask & ~shift(dmask, 0, 1)] = (255, 206, 120, 255)
canvas[22:62] = np.where(dl[..., 3:4] > 0, dl, canvas[22:62])

# --- subtitle with ornaments
sub = ImageFont.truetype(str(FONTS / "Cinzel.ttf"), 18)
try:
    sub.set_variation_by_axes([700])
except Exception:
    pass
smask = text_mask("RETURN  OF  JAWALI", sub, (W, 30))
sys_, sxs = np.nonzero(smask)
sl = np.zeros((30, W, 4), np.uint8)
sl[dilate(smask, 1) & ~smask] = (38, 12, 8, 255)
sl[smask] = (246, 224, 176, 255)
sl[smask & ~shift(smask, 0, -1)] = (196, 150, 90, 255)
# Ornaments: a miniature Maratha dhal (round shield with four bosses) on each side,
# with a tapering gold rule that ends in a small curl - echoing the talwar's curve.
OUTL = (38, 12, 8, 255)
def put_sl(x, y, c):
    if 0 <= x < W and 0 <= y < 30:
        sl[y, x] = c
def dhal(cx, cy):
    r = 5
    for dy in range(-r - 1, r + 2):
        for dx in range(-r - 1, r + 2):
            d2 = dx * dx + dy * dy
            if d2 <= (r + 0.6) ** 2 + 1:
                put_sl(cx + dx, cy + dy, OUTL)
            if d2 <= r * r:
                c = GOLD[3] if dy < -1 else (GOLD[2] if dy < 2 else GOLD[1])
                if d2 > (r - 1) ** 2:
                    c = GOLD[4] if dy < 0 else GOLD[1]                # raised rim
                put_sl(cx + dx, cy + dy, (*c, 255))
    for bx, by in ((-2, -2), (2, -2), (-2, 2), (2, 2)):              # four bosses
        put_sl(cx + bx, cy + by, (255, 240, 200, 255))
    put_sl(cx, cy, (*GOLD[0], 255))
def rule(x0, cy, direction, length=58):
    for i in range(length):
        x = x0 + direction * i
        t = i / length
        thick = 2 if t < 0.45 else 1
        for k in range(thick):
            put_sl(x, cy + k, (*GOLD[4 if k == 0 else 2], 255))
        put_sl(x, cy - 1, OUTL)
        put_sl(x, cy + thick, OUTL)
    # curl at the end: a small hook turning upward, like a talwar tip
    xe = x0 + direction * length
    for (dx, dy) in ((0, 0), (1, 0), (2, -1), (3, -2), (3, -3), (2, -4), (1, -4)):
        put_sl(xe + direction * dx, cy + dy, (*GOLD[4], 255))
    put_sl(xe + direction * 1, cy - 3, (*GOLD[2], 255))             # the curl closes into a small loop
CY = 15
left_c, right_c = sxs.min() - 14, sxs.max() + 14
dhal(left_c, CY)
dhal(right_c, CY)
rule(left_c - 9, CY, -1)
rule(right_c + 9, CY, +1)
canvas[140:170] = np.where(sl[..., 3:4] > 0, sl, canvas[140:170])

# --- talwar (Maratha curved sword) under the subtitle: disc pommel, grip,
#     crossguard with rounded quillons, broad curved blade tapering to the tip
SW_H = 40
sw = np.zeros((SW_H, W, 4), np.uint8)
L = 340
x_start = W // 2 - L // 2
STEEL_DK, STEEL, STEEL_LT, EDGE = (52, 54, 70, 255), (150, 160, 182, 255), (214, 222, 236, 255), (255, 255, 255, 255)
G0, G1, G2, G3, G4 = ((*c, 255) for c in GOLD[:5])
def put(x, y, c):
    if 0 <= x < W and 0 <= y < SW_H:
        sw[y, x] = c
base_y = 24
hilt_end = x_start + 64
for x in range(x_start, x_start + L):
    i = x - x_start
    if x < hilt_end:
        yb = base_y
        if i < 12:                                                   # disc pommel
            r = 6
            for dy in range(-r, r + 1):
                if (i - 6) ** 2 + dy * dy <= r * r:
                    put(x, yb + dy, G3 if dy < 0 else G1)
            put(x, yb - 6, G0); put(x, yb + 6, G0)
        elif i < 52:                                                 # wrapped grip
            for dy in range(-3, 4):
                c = G0 if abs(dy) == 3 else ((G2 if (i + dy) % 4 < 2 else G1))
                put(x, yb + dy, c)
        else:                                                        # crossguard + langets
            for dy in range(-9, 10):
                c = G0 if abs(dy) == 9 or i in (52, 63) else (G4 if dy < 0 else G2)
                if abs(dy) <= 9 - max(0, (i - 57) ** 2 // 6):
                    put(x, yb + dy, c)
        continue
    t = (x - hilt_end) / (x_start + L - hilt_end)
    yb = base_y - int(round(17 * t ** 2.3))                          # talwar curve: strongest near the tip
    half = max(0, int(round(4.2 * (1 - t ** 1.6))))
    for dy in range(-half - 1, half + 2):
        if dy == -half - 1 or dy == half + 1:
            c = STEEL_DK
        elif dy == -half:
            c = EDGE                                                 # sharp edge catching light
        elif dy == 0 and half > 2:
            c = STEEL_DK if t < 0.7 else STEEL                       # fuller groove
        elif dy < 0:
            c = STEEL_LT
        else:
            c = STEEL
        put(x, yb + dy, c)
canvas[160:200] = np.where(sw[..., 3:4] > 0, sw, canvas[160:200])

Image.fromarray(canvas, "RGBA").save(OUT / "title_full.png")         # with talwar (menus)
Image.fromarray(canvas[:162], "RGBA").save(OUT / "title.png")        # no talwar (over the fort)
prev = Image.new("RGBA", (W, H), (60, 36, 70, 255))
prev.alpha_composite(Image.fromarray(canvas, "RGBA"))
prev.resize((W * 2, H * 2), Image.NEAREST).save(ROOT / "art_src/preview/title.png")
print("title ok")
