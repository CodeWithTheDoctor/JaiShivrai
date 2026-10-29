"""Divine treatments for Maharaj, composited over his shaded pixel render, plus the options board.
Glow, aura and halo use smooth alpha (allowed for light and haze by the STYLE_GUIDE); the figure
itself stays crisp pixels. Rays: few, soft, irregular (never a symmetric sunburst).

python3 divine.py <render_root> <out_png>     render_root holds mh_darbar/, mh_raja/, mh_rann/
"""
import os, sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from shade import shade, load, MH_LOOKS

KEY = (0.55, 0.5, 0.67)
GOLD = np.array([255, 226, 150], float)


def rim_light(fig, prefix, strength=0.75):
    """Gold rim on the edges that face the back light (upper left, behind him)."""
    a = np.asarray(fig).astype(float)
    alpha = a[..., 3] > 0
    n = load(prefix + '_nrm.png')[..., :3] * 2 - 1
    n[..., 2] *= -1
    er = alpha.copy()
    for _ in range(3):                                    # band = within 3 px of the silhouette
        er = er & np.roll(er, 1, 0) & np.roll(er, -1, 0) & np.roll(er, 1, 1) & np.roll(er, -1, 1)
    band = alpha & ~er
    facing = (n[..., 0] < -0.35) & (n[..., 1] > -0.2)      # only edges facing the back light (upper left)
    m = band & facing
    a[m, :3] = a[m, :3] * (1 - strength) + GOLD * strength
    return Image.fromarray(a.astype(np.uint8))


def aura(fig, radius=16, color=(255, 176, 80), opacity=0.42):
    # wide and soft: a glow of light, never a uniform outline
    al = fig.split()[3].filter(ImageFilter.GaussianBlur(radius / 2)).filter(ImageFilter.GaussianBlur(radius))
    al = al.point(lambda v: int(v * opacity))
    g = Image.new('RGBA', fig.size, color + (0,)); g.putalpha(al)
    return g


def halo(size, center, r, seed=3):
    """Prabhamandal: a soft filled disc of light behind the head (as behind a deity), brightest
    just inside its rim, with a few faint, uneven rays. Not a thin ring, not a sunburst."""
    W, H = size
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.hypot(xx - center[0], yy - center[1])
    disc = np.clip(1 - d / r, 0, 1) ** 0.6 * 0.55 + np.exp(-((d - r * 0.85) / (r * 0.22)) ** 2) * 0.35
    glow = np.exp(-(d / (r * 2.2)) ** 2) * 0.25
    ang = np.arctan2(yy - center[1], xx - center[0])
    rnd = random.Random(seed)
    rays = np.zeros_like(d)
    for _ in range(6):
        th = rnd.uniform(-math.pi, math.pi); w = rnd.uniform(0.06, 0.13); L = r * rnd.uniform(1.6, 2.6)
        dth = np.angle(np.exp(1j * (ang - th)))
        rays += np.exp(-(dth / w) ** 2) * np.clip(1 - d / L, 0, 1) * (d > r * 0.8) * rnd.uniform(0.12, 0.25)
    a = np.clip(disc + glow + rays, 0, 1)
    img = np.zeros((H, W, 4), np.uint8)
    img[..., 0], img[..., 1], img[..., 2] = 255, 210, 120
    img[..., 3] = (a * 230).astype(np.uint8)
    return Image.fromarray(img)


def backdrop(W, H, seed=1, embers=True):
    """Dusk sky gradient (smooth) with distant embers."""
    top, mid, low = np.array([24, 18, 44]), np.array([92, 38, 58]), np.array([222, 112, 52])
    t = np.linspace(0, 1, H)[:, None]
    col = np.where(t < 0.62, top + (mid - top) * (t / 0.62), mid + (low - mid) * ((t - 0.62) / 0.38))
    img = np.repeat(col[:, None, :], W, 1).reshape(H, W, 3)
    im = Image.fromarray(img.astype(np.uint8)).convert('RGBA')
    if embers:
        d = ImageDraw.Draw(im); rnd = random.Random(seed)
        for _ in range(40):
            x, y = rnd.randrange(W), rnd.randrange(int(H * 0.15), H)
            c = (255, rnd.randrange(150, 220), 80, rnd.randrange(120, 230))
            d.rectangle((x, y, x + rnd.choice((0, 0, 1)), y), fill=c)
    return im


def compose(prefix, look, treat, pad=28):
    full = shade(prefix, MH_LOOKS[look], key=KEY)
    if treat != 'plain':
        full = rim_light(full, prefix)
    bb = full.getbbox(); box = (bb[0] - pad, bb[1] - pad - 30, bb[2] + pad, bb[3] + 4)
    fig = full.crop(box); W, H = fig.size
    im = backdrop(W, H, seed=len(look) * 7 + len(treat), embers=treat != 'plain')
    if treat == 'halo':
        a = np.asarray(fig)[..., 3] > 0
        ys, xs = np.where(a[: H // 3])
        cx, cy = xs.mean(), ys.min() + 30                  # behind the pagdi / head
        im.alpha_composite(halo((W, H), (cx - 6, cy), 44))
    if treat in ('aura', 'halo'):
        im.alpha_composite(aura(fig))
    im.alpha_composite(fig)
    return im


if __name__ == '__main__':
    root, out = sys.argv[1], sys.argv[2]
    font = os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'fonts', 'Eczar.ttf')
    f1 = ImageFont.truetype(font, 30); f1.set_variation_by_axes([600])
    f2 = ImageFont.truetype(font, 20); f2.set_variation_by_axes([500])
    Z = 2
    rows = [
        ('LOOK', [('darbar', 'aura', '1  Darbar\nivory zari, saffron pagdi, red shela'),
                  ('raja', 'aura', '2  Raja\nivory with red-gold (your ref 9)'),
                  ('rann', 'aura', '3  Rann\nwar jama, char-aina, Bhagwa')]),
        ('DIVINE', [('darbar', 'plain', 'A  None\nlit like everyone else'),
                    ('darbar', 'aura', 'B  Golden rim + aura\nonly he glows'),
                    ('darbar', 'halo', 'C  + Prabhamandal\nhalo of light behind him, embers')]),
    ]
    tiles = []
    for _, items in rows:
        row = []
        for look, treat, label in items:
            p = compose(os.path.join(root, 'mh_' + look, 'hero'), look, treat)
            row.append((p.resize((p.width * Z, p.height * Z), Image.NEAREST), label))
        tiles.append(row)
    cw = max(t[0].width for r in tiles for t in r); ch = max(t[0].height for r in tiles for t in r)
    titles = ['Pick a look', 'Pick how divine']
    BW = 3 * cw + 4 * 24; BH = 2 * (ch + 150) + 40
    board = Image.new('RGBA', (BW, BH), (20, 16, 22, 255)); d = ImageDraw.Draw(board)
    y = 20
    for ri, r in enumerate(tiles):
        d.text((24, y), titles[ri], font=f1, fill=(250, 214, 140)); y += 46
        x = 24
        for img, label in r:
            board.alpha_composite(img, (x + (cw - img.width) // 2, y + ch - img.height))
            t1, t2 = label.split('\n')
            d.text((x, y + ch + 8), t1, font=f1, fill=(250, 214, 140))
            d.text((x, y + ch + 46), t2, font=f2, fill=(226, 220, 205))
            x += cw + 24
        y += ch + 100
    board.save(out)
    print(board.size)
