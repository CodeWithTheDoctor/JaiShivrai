"""Turn Blender's raw passes (id / nrm / dep) into pixel art:
palette-locked cel shading, a rim light, speckle cleanup, silhouette and depth outlines."""
import numpy as np
from PIL import Image

MATS = ['skin', 'hair', 'pheta', 'angarkha', 'sash', 'dhoti', 'shield', 'steel', 'boss']


def ramp(*hexes):
    return np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in hexes], np.uint8)


WHITE = ramp('3c3638', '7a7270', 'b8b0a4', 'e2d8c6', 'faf2e2')
DAY = {   # 5 tones each, dark -> light
    'skin': ramp('2e1a14', '5c3422', '8c5636', 'b47a50', 'd8a070'),
    'hair': ramp('0c0808', '1a1210', '2a201c', '3a2c26', '4a3a32'),
    'pheta': ramp('4a1a08', '8c380c', 'c8621a', 'f08a2c', 'ffb85e'),
    'angarkha': ramp('201c0a', '3e3816', '5e5626', '807636', 'a49a4e'),
    'sash': ramp('2c0a0a', '5a1410', '8c2418', 'b63a24', 'd85a34'),
    'dhoti': WHITE,
    'shield': ramp('1a100a', '382214', '583820', '78522e', '946c3c'),
    'steel': ramp('1a1c24', '383e4a', '687080', 'a0a8b4', 'dce2ea'),
    'boss': ramp('382208', '6c4814', 'a6762a', 'd6a848', 'f6d67e'),
}


def load(path, n=None):
    a = np.asarray(Image.open(path)).astype(np.float32)
    return a / (65535.0 if a.max() > 255 else 255.0)


def shade(prefix, pal=None, key=(0.55, 0.6, 0.58), rim=(-0.75, 0.35, -0.55), lit='lit'):
    pal = PAINT if pal is None else pal
    idp, nrm, dep = load(prefix + '_id.png'), load(prefix + '_nrm.png'), load(prefix + '_dep.png')
    alpha = idp[..., 3] > 0.5
    mid = np.clip(np.rint(idp[..., 0] * 16).astype(int) - 1, 0, len(MATS) - 1)
    n = nrm[..., :3] * 2 - 1
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
    k = np.array(key) / np.linalg.norm(key)
    r = np.array(rim) / np.linalg.norm(rim)
    import os
    if os.path.exists(f'{prefix}_{lit}.png'):            # Blender's lit pass: N.L with cast shadows
        L = load(f'{prefix}_{lit}.png')[..., 0]
        L = L / max(np.percentile(L[alpha], 99), 1e-3)
        tone = np.digitize(L, [0.03, 0.3, 0.6, 0.86])
    else:
        d = (n * k).sum(-1)
        tone = np.digitize(d, [-0.05, 0.28, 0.6, 0.86])      # 0..4
    tone = np.where((n * r).sum(-1) > 0.55, np.minimum(tone + 2, 4), tone)   # rim light
    depth = dep[..., 0]
    H, W = alpha.shape

    # speckle cleanup: a tone that differs from all 4 same-material neighbours, which agree
    t2 = tone.copy()
    for y in range(1, H - 1):
        for x in range(1, W - 1):
            if not alpha[y, x]:
                continue
            nb = [(y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)]
            vals = [tone[p] for p in nb if alpha[p] and mid[p] == mid[y, x]]
            if len(vals) >= 3 and all(v == vals[0] for v in vals) and vals[0] != tone[y, x]:
                t2[y, x] = vals[0]
    tone = t2

    out = np.zeros((H, W, 4), np.uint8)
    for i, m in enumerate(MATS):
        sel = alpha & (mid == i)
        out[sel, :3] = pal[m][tone[sel]]
    out[alpha, 3] = 255

    # outlines: silhouette edge, and pixels just behind a closer surface (depth step)
    pad_a = np.pad(alpha, 1)
    pad_d = np.pad(depth, 1, constant_values=1.0)
    edge = np.zeros_like(alpha)
    behind = np.zeros_like(alpha)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        na = pad_a[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
        nd = pad_d[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
        edge |= alpha & ~na
        behind |= alpha & na & (depth - nd > 0.012)
    line = edge | behind
    for i, m in enumerate(MATS):
        sel = line & (mid == i)
        out[sel, :3] = pal[m][0]
    return Image.fromarray(out)


def relight(pal, shadow, light):
    """Re-tint every ramp for another light: tone 0 takes the shadow tint, tone 4 the light tint."""
    out = {}
    for m, r in pal.items():
        t = np.linspace(0, 1, len(r))[:, None]
        tint = np.array(shadow) * (1 - t) + np.array(light) * t
        out[m] = np.clip(r.astype(float) * tint, 0, 255).astype(np.uint8)
    return out


TORCH = relight(DAY, shadow=(0.22, 0.24, 0.42), light=(1.15, 0.78, 0.52))
TORCH_KEY = (-0.7, -0.05, 0.7)      # a torch held low, front-left


# painterly default: shadows lean cool, lights lean warm
PAINT = relight(DAY, shadow=(0.82, 0.88, 1.12), light=(1.05, 1.0, 0.93))
