"""Render character style options: selective outline, sheets and in-scene composites."""
import sys
from PIL import Image
from palette import P

# material -> (outline on shadow side, outline on lit side)
OUT = {}
for keys, dark, lit in [('Sszj', 'Z', 'z'), ('hHe', '0', 'h'), ('WwvVp', 'V', 'v'),
                        ('TtuU', 'U', 'u'), ('kdD', 'D', 'D'), ('GgbB', 'b', 'b'),
                        ('Rrq', 'q', 'r'), ('OonN', 'N', 'n'), ('AaxX', 'X', 'x'),
                        ('MmlL', 'L', 'l'), ('Ccy', 'y', 'c'), ('Ii', 'i', 'i'),
                        ('EfF', 'F', 'f')]:
    for k in keys:
        OUT[k] = (dark, lit)


def grid(txt):
    rows = [r for r in txt.strip('\n').split('\n')]
    w = max(len(r) for r in rows)
    return [r.ljust(w, '.') for r in rows]


def to_image(rows, outline=None, pad=1):
    """outline: None, 'sel' (coloured, lighter on the lit top/right) or 'black'."""
    h, w = len(rows), len(rows[0])
    g = [['.'] * (w + 2 * pad) for _ in range(h + 2 * pad)]
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            g[y + pad][x + pad] = c
    if outline:
        src = [row[:] for row in g]
        H, W = len(g), len(g[0])
        for y in range(H):
            for x in range(W):
                if src[y][x] != '.':
                    continue
                # neighbours: prefer the one whose side is in shadow (left / below)
                cand = []
                for dx, dy, lit in [(1, 0, False), (0, -1, False), (-1, 0, True), (0, 1, True)]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < W and 0 <= ny < H and src[ny][nx] != '.':
                        cand.append((src[ny][nx], lit))
                if not cand:
                    continue
                c, lit = cand[0]
                if outline == 'black':
                    g[y][x] = '0'
                else:
                    d, l = OUT.get(c, ('0', '0'))
                    g[y][x] = l if lit else d
    im = Image.new('RGBA', (len(g[0]), len(g)))
    for y, row in enumerate(g):
        for x, c in enumerate(row):
            im.putpixel((x, y), P[c])
    return im


if __name__ == '__main__':
    import style_b
    S = sys.argv[1]
    ims = [to_image(grid(t), 'sel') for t in (style_b.MAHARAJ, style_b.SCOUT, style_b.WOMAN)]
    W = sum(i.width for i in ims) + 6 * len(ims)
    H = max(i.height for i in ims) + 4
    sheet = Image.new('RGBA', (W, H), (150, 170, 120, 255))
    x = 3
    for i in ims:
        sheet.alpha_composite(i, (x, H - 2 - i.height)); x += i.width + 6
    sheet.resize((W * 8, H * 8), Image.NEAREST).save(S + '/b_test.png')
    print(sheet.size, [i.size for i in ims])
