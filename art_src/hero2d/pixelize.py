"""Turn the portrait cut-out into game pixel art in our style.
python3 pixelize.py <cut_rgba.png> <out.png> [height_px]
 1. downsample with area averaging to the game size (alpha thresholded: crisp edge)
 2. k-means palette (~36 colours), then snap every pixel to it
 3. cleanup: a lone pixel that differs from all 4 neighbours (which agree) takes their colour
 4. drop small detached islands (stone flecks)
 5. 1 px outline in the darkest nearby shade (our selective outline)"""
import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1], sys.argv[2]
TH = int(sys.argv[3]) if len(sys.argv) > 3 else 300
im = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)
ys = np.where(im[..., 3].max(1) > 0)[0]; xs = np.where(im[..., 3].max(0) > 0)[0]
im = im[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
H, W = im.shape[:2]
# scale so that the FIGURE (head to feet, ~ rows 140..985 of the source) is TH px
s = TH / 845.0
nh, nw = max(1, round(H * s)), max(1, round(W * s))
a = im[..., 3:4] / 255.0
prem = cv2.resize(im[..., :3] * a, (nw, nh), interpolation=cv2.INTER_AREA)
aa = cv2.resize(a[..., 0], (nw, nh), interpolation=cv2.INTER_AREA)
rgb = prem / np.maximum(aa[..., None], 1e-3)
alpha = aa > 0.5
# palette
px = rgb[alpha].reshape(-1, 3).astype(np.float32)
K = 48
crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.5)
_, lab, cent = cv2.kmeans(px, K, None, crit, 4, cv2.KMEANS_PP_CENTERS)
# keep small but meaningful hues k-means drops (the shela's green border): add them, then re-snap every pixel
g = px[(px[:, 1] > px[:, 0] + 12) & (px[:, 1] > px[:, 2] + 12)]
if len(g) > 8:
    gk = min(3, len(g) // 4)
    _, _, gc = cv2.kmeans(g, gk, None, crit, 3, cv2.KMEANS_PP_CENTERS)
    cent = np.vstack([cent, gc])
d = ((px[:, None, :] - cent[None, :, :]) ** 2).sum(-1)
lab = d.argmin(1)[:, None]
print('green pixels', len(g))
idx = np.full(alpha.shape, -1, int); idx[alpha] = lab[:, 0]
# cleanup lone pixels (twice)
for _ in range(2):
    I = idx.copy()
    for y in range(1, nh - 1):
        for x in range(1, nw - 1):
            if idx[y, x] < 0:
                continue
            nb = [idx[y + 1, x], idx[y - 1, x], idx[y, x + 1], idx[y, x - 1]]
            if all(n == nb[0] for n in nb) and nb[0] >= 0 and nb[0] != idx[y, x]:
                I[y, x] = nb[0]
    idx = I
alpha = idx >= 0
# islands
n, comp, st, _ = cv2.connectedComponentsWithStats(alpha.astype(np.uint8), connectivity=4)
keep = np.zeros(n, bool); keep[1 + np.argmax(st[1:, cv2.CC_STAT_AREA])] = True
for k in range(1, n):
    if st[k, cv2.CC_STAT_AREA] >= 60:
        keep[k] = True
alpha &= keep[comp]
# compose
outimg = np.zeros((nh, nw, 4), np.uint8)
outimg[alpha, :3] = np.clip(cent[idx[alpha]], 0, 255).astype(np.uint8)
outimg[alpha, 3] = 255
# outline: silhouette pixels darkened to 35% of their own colour (dark, but hue-matched)
pad = np.pad(alpha, 1)
edge = alpha & ~(pad[:-2, 1:-1] & pad[2:, 1:-1] & pad[1:-1, :-2] & pad[1:-1, 2:])
outimg[edge, :3] = (outimg[edge, :3].astype(float) * 0.35).astype(np.uint8)
Image.fromarray(outimg).save(out)
print('size', (nw, nh), 'palette', K)
