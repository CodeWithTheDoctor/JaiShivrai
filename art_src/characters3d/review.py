"""Sprite review: locate problems deterministically, then judge them on zoomed crops.

Why: vision models (me included) catch big changes but miss small ones. So the machine finds the
candidates and every candidate gets a marked 6x crop that must be looked at. Nothing is "explained away".

  python3 review.py <render_dir> <look> <out_dir> [views...]

1. CLIPPING GATE: for every cloth overlap recorded by the build (clip.json + <view>_clip.json), test whether
   the overlap point is visible in the view (it lies on the visible surface, nothing closer in front of it).
   Visible = FAIL, unless the pair is in ALLOW with a written reason.
2. CLIP CROPS: review_clip.png, one marked 6x crop per visible overlap.
3. TILES: review_tiles_<view>.png, the sprite cut into labelled 4x tiles to inspect one by one.
4. CHECKLIST: the questions to answer for every tile (printed, and in REVIEW_CHECKLIST.md).
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shade import shade, load, MH_LOOKS, PAINT

ALLOW = {   # (cloth, other): reason. Keep this list short and honest.
    ('flag', 'pole'): 'the flag is sewn to its pole',
}
KEY = (0.55, 0.5, 0.67)
CHECKLIST = """For EVERY tile, answer out loud:
 1. Clipping: does any cloth, jewellery, hair or limb pass through another part?
 2. Colour logic: does every colour change mean something (a different garment/material), or can it be misread?
 3. Silhouette and posture: does the body read upright and intentional, as the reference intends?
 4. Shapes: any stray pixels, broken lines, holes, floating bits, flat 'missing texture' areas?
 5. Anatomy: hands, feet, face, neck: plausible and attached?
 6. Reference match: does this region match the target design (shape, colour, ornament)?"""


def font(sz):
    try:
        f = ImageFont.truetype(os.path.join(os.path.dirname(__file__), '..', '..', 'assets', 'fonts', 'Eczar.ttf'), sz)
        f.set_variation_by_axes([600]); return f
    except Exception:
        return ImageFont.load_default()


def review(rdir, look, odir, views):
    pal = MH_LOOKS.get(look, PAINT)
    os.makedirs(odir, exist_ok=True)
    fails, crops = [], []
    for v in views:
        img = shade(os.path.join(rdir, v), pal, key=KEY)
        a = np.asarray(img)
        dep = load(os.path.join(rdir, v + '_dep.png'))[..., 0]
        H, W = dep.shape
        cj = os.path.join(rdir, v + '_clip.json')
        pts = json.load(open(cj)) if os.path.exists(cj) else []
        seen = set()
        for p in pts:
            xi, yi = int(round(p['x'])), int(round(p['y']))
            if not (0 <= xi < W and 0 <= yi < H) or a[yi, xi, 3] == 0:
                continue
            visible = p['d'] <= dep[yi, xi] + 0.006          # on the visible surface, not hidden behind
            if not visible or (p['cloth'], p['other']) in ALLOW:
                continue
            k = (p['cloth'], p['other'], xi // 8, yi // 8)
            if k in seen:
                continue
            seen.add(k)
            fails.append((v, p['cloth'], p['other'], xi, yi))
            c = img.crop((xi - 16, yi - 16, xi + 16, yi + 16)).resize((192, 192), Image.NEAREST)
            d = ImageDraw.Draw(c); d.ellipse((84, 84, 108, 108), outline=(255, 0, 255), width=2)
            crops.append((c, f'{v}: {p["cloth"]} x {p["other"]} @({xi},{yi})'))
        # tiles
        bb = img.getbbox()
        fig = img.crop(bb)
        T, Z = 48, 4
        nx, ny = -(-fig.width // T), -(-fig.height // T)
        sheet = Image.new('RGBA', (nx * (T * Z + 6), ny * (T * Z + 26)), (40, 36, 42, 255))
        dd = ImageDraw.Draw(sheet); f = font(18)
        for j in range(ny):
            for i in range(nx):
                tile = Image.new('RGBA', (T, T), (90, 84, 92, 255))
                tile.alpha_composite(fig.crop((i * T, j * T, i * T + T, j * T + T)))
                x0, y0 = i * (T * Z + 6), j * (T * Z + 26)
                sheet.paste(tile.resize((T * Z, T * Z), Image.NEAREST), (x0, y0 + 22))
                dd.text((x0 + 4, y0), f'{chr(65 + j)}{i + 1}', font=f, fill=(250, 214, 140))
        sheet.save(os.path.join(odir, f'review_tiles_{v}.png'))
    # clip crops sheet
    if crops:
        n = len(crops); cols = 6; rows = -(-n // cols)
        sh = Image.new('RGBA', (cols * 200, rows * 226), (40, 36, 42, 255)); d = ImageDraw.Draw(sh); f = font(14)
        for k, (c, lab) in enumerate(crops):
            x, y = (k % cols) * 200, (k // cols) * 226
            sh.paste(c, (x + 4, y + 26)); d.text((x + 4, y + 4), lab[:30], font=f, fill=(255, 200, 200))
        sh.save(os.path.join(odir, 'review_clip.png'))
    with open(os.path.join(odir, 'REVIEW_CHECKLIST.md'), 'w') as fh:
        fh.write(CHECKLIST + '\n')
    by = {}
    for v, c, o, x, y in fails:
        by.setdefault((c, o), []).append(v)
    print('CLIPPING GATE:', 'PASS' if not fails else f'FAIL ({len(fails)} visible overlap spots)')
    for (c, o), vs in sorted(by.items(), key=lambda kv: -len(kv[1])):
        print(f'   {c} through {o}: {len(vs)} spots, views {sorted(set(vs))}')
    print(CHECKLIST)
    return not fails


if __name__ == '__main__':
    rd, look, od = sys.argv[1:4]
    views = sys.argv[4:] or ['hero', 'front', 'side', 'tq']
    ok = review(rd, look, od, views)
    sys.exit(0 if ok else 1)
