import sys, os
from PIL import Image
from shade import shade, TORCH, TORCH_KEY, MH_A, MH_B, PAINT
CHAR = sys.argv[3] if len(sys.argv) > 3 else 'maval'
PAL = MH_A if CHAR == 'maharaj' else PAINT
R, OUT = sys.argv[1], sys.argv[2]
Z = 4
turn = [shade(f'{R}/turn{i}', PAL) for i in range(8)]
walk = [shade(f'{R}/walk{f:02d}', PAL, key=(0.62, 0.38, 0.69)) for f in range(16)] if os.path.exists(f'{R}/walk00_id.png') else []
def crop_all(ims):
    bb = [i.getbbox() for i in ims]
    box = (min(b[0] for b in bb) - 2, min(b[1] for b in bb) - 2, max(b[2] for b in bb) + 2, max(b[3] for b in bb) + 2)
    return [i.crop(box) for i in ims]
turn = crop_all(turn)
night = crop_all([shade(f'{R}/turn{i}', MH_B) for i in range(8)]) if CHAR == 'maharaj' else \
    crop_all([shade(f'{R}/turn{i}', TORCH, key=TORCH_KEY) for i in range(8)])
rows = [turn, night] + ([crop_all(walk)[:8], crop_all(walk)[8:]] if walk else [])
w = max(sum(i.width for i in r) for r in rows); h = sum(r[0].height for r in rows)
sheet = Image.new('RGBA', (w, h), (96, 110, 92, 255)); y = 0
for r in rows:
    x = 0
    for i in r: sheet.alpha_composite(i, (x, y)); x += i.width
    y += r[0].height
sheet.resize((w * Z, h * Z), Image.NEAREST).save(OUT + '/poc_sheet.png')
if walk:
    fr = []
    for i in crop_all(walk):
        bg = Image.new('RGBA', i.size, (96, 110, 92, 255)); bg.alpha_composite(i)
        fr.append(bg.resize((i.width * Z, i.height * Z), Image.NEAREST).convert('P', palette=Image.ADAPTIVE))
    fr[0].save(OUT + '/poc_walk.gif', save_all=True, append_images=fr[1:], duration=83, loop=0)
print(turn[0].size)
