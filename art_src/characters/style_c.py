"""Style C ("Messenger"): the user's own Messenger sprite (black outline, ~80 px tall),
restyled as a Maval scout: saffron pheta, olive angarkha, red waist sash, white dhoti,
bare calves. Source: ~/Desktop/Side_Projects/PixelGameExpriment/art_src/messenger_native.png"""
from PIL import Image
from palette import hx

SRC = '/Users/ashithape/Desktop/Side_Projects/PixelGameExpriment/art_src/messenger_native.png'
BLACK = (0, 0, 0)


def scout():
    im = Image.open(SRC).convert('RGBA')
    im = im.crop(im.getbbox())
    W, H = im.size
    px = im.load()
    rgb = lambda c: tuple(c[:3])
    skin = hx('c48a5c'); skin_d = hx('9e6842'); skin_z = hx('74462c')
    # 1) the wide tilted hat becomes a rounded saffron pheta, wraps running diagonally,
    #    shaded on the left (sun upper right), with the shemla tail hanging at the back.
    PH = {'0': (*BLACK, 255), 'O': hx('f6923a'), 'o': hx('d0661e'), 'n': hx('94420e'),
          'N': hx('5a2808'), '.': (0, 0, 0, 0)}
    top = [
        "..............................",
        "............00000.............",
        "..........00OOOOO00...........",
        "........00OOOoOOOOOO00........",
        ".......0oOOOOoOOOOOoOOO0......",
        "......0ooOOOOOoOOOOOoOOO0.....",
        "......0nooOOOOOoOOOOOoOOO0....",
        ".....0nnooOOOOOOoOOOOOoOO0....",
        ".....0nnnooOOOOOOoOOOOOoO0....",
        ".....0nnnnooOOOOOOoOOOOOo0....",
        ".....0nnnnnooOOOOOOoOOOOO0....",
        ".....0nnnnnnoooOOOOOoOOOO0....",
        ".....0nnnnnnnnooooooooooo0....",
        ".....0nnnnnnnnnnoooooooooo0...",
        ".....0nnnnnnnn................",
    ]
    for y, row in enumerate(top):
        for x, ch in enumerate(row):
            if y < 14 or ch != '.':
                px[x, y] = PH[ch]
    for x in range(0, 5):            # old brim remnants left of the pheta
        px[x, 14] = (0, 0, 0, 0)
    for y in range(15, 19):          # clear the old brim behind the head ...
        for x in range(0, 8 if y == 18 else 11):
            px[x, y] = (0, 0, 0, 0)
    for y in range(15, 18):          # ... and let the pheta cloth come down to the head outline
        x = 5
        while x < 16 and px[x, y][3] < 128:
            px[x, y] = PH['0'] if x == 5 or y == 17 else PH['n']
            x += 1
    for y in range(14, 27):          # shemla tail hanging at the back
        for i, ch in enumerate('0nN0' if y < 23 else '0n0'):
            x = 2 + i
            if px[x, y][3] < 128 or x == 5:
                px[x, y] = PH['0'] if y == 26 else PH[ch]
    # 2) coat -> olive angarkha (warmer, our palette); back cape/bag -> leather satchel
    remap = {(0x55, 0x41, 0x0c): hx('665a26'), (0x77, 0x5e, 0x1a): hx('8a7a3a'),
             (0x45, 0x2f, 0x1c): hx('8a5a34'), (0x31, 0x22, 0x14): hx('5e3a20'),
             (0x8c, 0x5c, 0x32): hx('9e6842')}
    for y in range(H):
        for x in range(W):
            c = px[x, y]
            if c[3] > 128 and rgb(c) in remap:
                px[x, y] = remap[rgb(c)]
    # 3) red waist sash across the coat, just above the hands
    for y in (49, 50):
        for x in range(W):
            if px[x, y][3] > 128 and rgb(px[x, y]) != BLACK:
                px[x, y] = hx('b23a2a') if y == 49 else hx('7c2418')
    # 4) trousers -> white dhoti to the knee (wider, kaccha fold), then bare calves
    leg_top, leg_bot = 59, 73
    for y in range(leg_top - 1, leg_bot + 1):
        for x in range(W):
            px[x, y] = (0, 0, 0, 0)
    for y in range(leg_top - 1, leg_bot + 1):
        if y <= 66:   # dhoti, flaring by 1 px, with a fold line
            x0, x1 = 13, 24
            for x in range(x0, x1 + 1):
                edge = x in (x0, x1) or y == 66
                px[x, y] = (*BLACK, 255) if edge else (hx('f2ead6') if x > 17 else hx('d2c8b0'))
            if 60 <= y <= 65:
                px[17 + (y - 60) // 3, y] = hx('a39a86')
        else:         # calf
            x0, x1 = 15, 21
            for x in range(x0, x1 + 1):
                edge = x in (x0, x1)
                px[x, y] = (*BLACK, 255) if edge else (skin if x > 17 else skin_d)
    return im
