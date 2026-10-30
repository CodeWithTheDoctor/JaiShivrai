"""Maharaj master sprite from the user's pixel-art source (art_src/refs/user/maharaj_pixel_source.jpeg).
The source is pixel art on a 5 px grid, saved as JPEG on white. Steps:
 1. find the grid phase; sample each 5x5 cell by the median of its centre 3x3 (avoids JPEG edge blur)
 2. background: flood fill from the border over near-white, low-saturation cells (stops at the outline)
 3. palette: k-means on the figure's cells, every cell snapped to it (removes JPEG noise)
 4. lone-pixel cleanup; drop detached specks
python3 make_maharaj_sprite.py <out.png>"""
import sys, numpy as np, cv2
from PIL import Image
from collections import deque
SRC = '../refs/user/maharaj_pixel_source.jpeg'
P = 5
im = np.asarray(Image.open(SRC).convert('RGB')).astype(np.float32)
H, W = im.shape[:2]
# grid phase: the offset where cell-boundary gradients are strongest
g = np.abs(np.diff(im, axis=1)).sum(2).sum(0); ox = int(np.argmax([g[k::P].sum() for k in range(P)])) + 1
g = np.abs(np.diff(im, axis=0)).sum(2).sum(1); oy = int(np.argmax([g[k::P].sum() for k in range(P)])) + 1
ox %= P; oy %= P
nw, nh = (W - ox) // P, (H - oy) // P
cells = im[oy:oy + nh * P, ox:ox + nw * P].reshape(nh, P, nw, P, 3).transpose(0, 2, 1, 3, 4)
rgb = np.median(cells[:, :, 1:4, 1:4].reshape(nh, nw, 9, 3), axis=2)
# background flood fill
mx, mn = rgb.max(2), rgb.min(2)
bgish = (mn > 222) & (mx - mn < 26)
bg = np.zeros((nh, nw), bool); q = deque()
for y in range(nh):
    for x in (0, nw - 1):
        if bgish[y, x] and not bg[y, x]: bg[y, x] = True; q.append((y, x))
for x in range(nw):
    for y in (0, nh - 1):
        if bgish[y, x] and not bg[y, x]: bg[y, x] = True; q.append((y, x))
while q:
    y, x = q.popleft()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        yy, xx = y + dy, x + dx
        if 0 <= yy < nh and 0 <= xx < nw and not bg[yy, xx] and bgish[yy, xx]:
            bg[yy, xx] = True; q.append((yy, xx))
alpha = ~bg
# enclosed background pockets (between an arm and the body): pure neutral white, at least 50 cells.
# Smaller neutral-white spots are pearl highlights and stay.
pocket = alpha & (mn > 236) & (mx - mn < 14)
n, lab_, st_, _ = cv2.connectedComponentsWithStats(pocket.astype(np.uint8), connectivity=4)
for k in range(1, n):
    if st_[k, cv2.CC_STAT_AREA] >= 50:
        alpha[lab_ == k] = False
# defringe: light, near-neutral cells touching the background are JPEG blends of outline and white
for _ in range(2):
    pad = np.pad(alpha, 1)
    touch = alpha & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
    fringe = touch & (mn > 175) & (mx - mn < 34)
    alpha &= ~fringe
# palette
px = rgb[alpha].reshape(-1, 3).astype(np.float32)
K = 64
crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 60, 0.3)
_, lab, cent = cv2.kmeans(px, K, None, crit, 5, cv2.KMEANS_PP_CENTERS)
idx = np.full((nh, nw), -1, int); idx[alpha] = lab[:, 0]
for _ in range(2):
    I = idx.copy()
    for y in range(1, nh - 1):
        for x in range(1, nw - 1):
            if idx[y, x] < 0: continue
            nb = [idx[y + 1, x], idx[y - 1, x], idx[y, x + 1], idx[y, x - 1]]
            if nb[0] >= 0 and all(n == nb[0] for n in nb) and nb[0] != idx[y, x]:
                I[y, x] = nb[0]
    idx = I
alpha = idx >= 0
n, comp, st, _ = cv2.connectedComponentsWithStats(alpha.astype(np.uint8), connectivity=8)
keep = np.zeros(n, bool); keep[1:] = st[1:, cv2.CC_STAT_AREA] >= 12
alpha &= keep[comp]
out = np.zeros((nh, nw, 4), np.uint8)
out[alpha, :3] = np.clip(cent[idx[alpha]], 0, 255).astype(np.uint8); out[alpha, 3] = 255
ys, xs = np.where(alpha)
out = out[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
Image.fromarray(out).save(sys.argv[1])
print('grid offset', (ox, oy), 'native', (nw, nh), 'sprite', out.shape[1::-1], 'palette', K)
