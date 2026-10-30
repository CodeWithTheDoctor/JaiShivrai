"""Maharaj idle animation from the hero sprite: whole-pixel moves only, the drawing stays pixel-exact.
 - breath: the upper body rises 1 px (one chest row duplicated, chosen where the drawing is most vertical)
 - sway: the jire-top tassel and the shela's free tip swing 1 px out and back, lagging the breath
 - blink: once per loop, one frame
24 frames at 8 fps (3 s). Every frame is built from the untouched original by the same function.
python3 make_maharaj_idle.py <out_strip.png> <out_preview.gif> [source.png]"""
import sys, math
import numpy as np
from PIL import Image

SRC = sys.argv[3] if len(sys.argv) > 3 else '../../assets/characters/maharaj_standing.png'
N, FPS, PAD = 24, 8, 2
base = np.asarray(Image.open(SRC).convert('RGBA'))
H0, W0 = base.shape[:2]
img0 = np.zeros((H0 + PAD, W0, 4), np.uint8); img0[PAD:] = base       # headroom for the rise
TASSEL = dict(x0=114, x1=127, y0=46 + PAD, y1=64 + PAD)               # x1: the column duplicated
SHELA = dict(x0=0, x1=24, y0=390 + PAD, y1=417 + PAD)
EYES = [dict(x0=152, x1=159, top=49 + PAD, lash=51 + PAD),
        dict(x0=170, x1=177, top=48 + PAD, lash=50 + PAD)]
BLINK = 20                                                            # a rest frame


def chest_row():
    """The chest row whose duplication is least visible: fewest differences with the row below."""
    best, br = None, None
    for r in range(120 + PAD, 170 + PAD):
        a, b = img0[r].astype(int), img0[r + 1].astype(int)
        on = (a[:, 3] > 0) | (b[:, 3] > 0)
        cost = np.abs(a - b)[on].sum()
        if best is None or cost < best:
            best, br = cost, r
    return br


R = chest_row()


def shift_left_dup(im, x0, x1, y0, y1, n=1):
    """Within rows y0..y1, move columns x0..x1-1 left by n, duplicating column x1 (no gaps, no seams)."""
    for _ in range(n):
        im[y0:y1, x0:x1 - 1] = im[y0:y1, x0 + 1:x1].copy()
        im[y0:y1, x1 - 1] = im[y0:y1, x1]


def frame(f):
    im = img0.copy()
    ph = 2 * math.pi * f / N
    breath = 1 if math.sin(ph - math.pi / 2) > 0.0 else 0            # up for half the loop, frames 6..17
    sway = 1 if math.sin(ph - math.pi / 2 - 0.9) > 0.15 else 0       # lags the breath, a little shorter
    if breath:
        im[:R] = img0[1:R + 1]                                       # everything above the chest row rises 1 px
    shift_left_dup(im, **TASSEL, n=sway) if sway else None
    if sway:                                                          # the tip sits at the canvas edge: it sways IN
        sh = SHELA
        im[sh['y0']:sh['y1'], sh['x0'] + 1:sh['x1'] + 1] = img0[sh['y0']:sh['y1'], sh['x0']:sh['x1']]
        im[sh['y0']:sh['y1'], sh['x0']] = 0
    if f == BLINK:
        dy = 1 if breath else 0
        for e in EYES:
            xs = slice(e['x0'], e['x1'] + 1)
            lid = im[e['lash'] + 2 - dy, xs].copy()               # skin from the cheek just below the eye
            dark = np.array([30, 18, 14, 255], np.uint8)          # the lash line
            for yy in range(e['top'] - dy, e['lash'] - dy):
                row = im[yy, xs]
                row[row[:, 3] > 0] = lid[row[:, 3] > 0]
            lash = im[e['lash'] - dy, xs]
            lash[lash[:, 3] > 0] = dark
    return im


if __name__ == '__main__':
    frames = [frame(f) for f in range(N)]
    strip = np.concatenate(frames, axis=1)
    Image.fromarray(strip).save(sys.argv[1])
    big = []
    for fr in frames:
        bg = Image.new('RGBA', (W0, H0 + PAD), (36, 32, 40, 255)); bg.alpha_composite(Image.fromarray(fr))
        big.append(bg.resize((W0 * 2, (H0 + PAD) * 2), Image.NEAREST).convert('P', palette=Image.ADAPTIVE, colors=255))
    big[0].save(sys.argv[2], save_all=True, append_images=big[1:], duration=int(1000 / FPS), loop=0)
    print('chest row', R - PAD, 'frames', N, 'strip', strip.shape[1::-1])
