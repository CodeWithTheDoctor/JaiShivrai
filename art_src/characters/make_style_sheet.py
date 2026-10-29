"""Character style options sheet + in-scene scale test.
python3 art_src/characters/make_style_sheet.py  ->  art_src/preview/char_styles_v1*.png"""
import os
from PIL import Image, ImageDraw, ImageFont
import style_a, style_b, style_c
from render import grid, to_image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'art_src', 'preview')
FONT = os.path.join(ROOT, 'assets', 'fonts', 'Eczar.ttf')

A = [to_image(grid(t), None) for t in (style_a.MAHARAJ, style_a.SCOUT, style_a.WOMAN)]
B = [to_image(grid(t), 'sel') for t in (style_b.MAHARAJ, style_b.SCOUT, style_b.WOMAN)]
C = [style_c.scout()]

# ---- 1) options sheet: every sprite at the same zoom, so sizes compare honestly
Z = 6
BG, PANEL = (40, 44, 40), (128, 150, 104)
panels = [('A  "Diorama"', '~24 px  ·  no outline  ·  3 tones', A),
          ('B  "Hi-bit"  (recommended)', '~40 px  ·  coloured outline  ·  5 tones', B),
          ('C  "Messenger"', '~80 px  ·  black outline  ·  your sprite, restyled', C)]
gap, pad, top = 4 * Z, 6 * Z, 110
widths = [max(sum(i.width * Z for i in ims) + gap * (len(ims) - 1) + 2 * pad, 470 if len(ims) == 1 else 0)
          for _, _, ims in panels]
H = top + 81 * Z + 2 * pad + 60
sheet = Image.new('RGBA', (sum(widths) + 20 * (len(panels) + 1), H), BG)
d = ImageDraw.Draw(sheet)
f1, f2 = ImageFont.truetype(FONT, 34), ImageFont.truetype(FONT, 22)
f1.set_variation_by_axes([600]); f2.set_variation_by_axes([500])
x0 = 20
for (title, sub, ims), w in zip(panels, widths):
    d.rounded_rectangle((x0, top - 10, x0 + w, H - 20), 10, fill=PANEL)
    d.text((x0 + 6, 18), title, font=f1, fill=(250, 226, 170))
    d.text((x0 + 6, 62), sub, font=f2, fill=(205, 205, 190))
    x = x0 + pad
    floor = H - 20 - pad
    for im in ims:
        big = im.resize((im.width * Z, im.height * Z), Image.NEAREST)
        sheet.alpha_composite(big, (x, floor - big.height))
        x += big.width + gap
    x0 += w + 20
os.makedirs(OUT, exist_ok=True)
sheet.save(os.path.join(OUT, 'char_styles_v1.png'))

# ---- 2) in-scene: 1 art pixel = 1 px on the 960x540 frame, shown at the real 2x screen size
frame = Image.open(os.path.join(OUT, 'v6_final_frame.png')).convert('RGBA')
art = frame.resize((960, 540), Image.NEAREST)
feet = 536
def place(ims, x):
    for im in ims:
        art.alpha_composite(im, (x, feet - im.height)); x += im.width + 4
place(A, 300); place(B, 400); place(C, 500)
art.resize((1920, 1080), Image.NEAREST).save(os.path.join(OUT, 'char_styles_v1_in_scene.png'))
art.crop((280, 420, 560, 540)).resize((280 * 6, 120 * 6), Image.NEAREST).save(
    os.path.join(OUT, 'char_styles_v1_in_scene_zoom.png'))
print('saved', sheet.size)
