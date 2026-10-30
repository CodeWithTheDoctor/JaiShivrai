"""Cut Maharaj (and his flag) out of the user's target portrait with GrabCut, guided by hand-placed strokes.
python3 cutout.py <out_rgba.png>"""
import sys, cv2, numpy as np
from PIL import Image
SRC = '../refs/inspo_film/maharaj_target_portrait_34.png'
im = cv2.imread(SRC); H, W = im.shape[:2]
mask = np.full((H, W), cv2.GC_PR_BGD, np.uint8)
mask[60:1000, 60:580] = cv2.GC_PR_FGD
BG = [(0, 0, W, 60), (0, 0, 20, H), (575, 0, W, H), (0, 960, W, H),            # frame
      (20, 600, 120, 840), (470, 560, 575, 760), (480, 300, 575, 560),          # fort, mountains
      (160, 250, 220, 330), (362, 262, 470, 300),                               # the sun disc beside the head
      (120, 340, 180, 500), (262, 830, 310, 950), (60, 905, 300, 1000),         # left of the arm, between legs, stone
      (420, 168, 492, 240), (110, 262, 225, 300), (350, 60, 480, 72)]           # sky in the flag's notch, under the flag
FG = [(250, 200, 330, 300), (230, 330, 420, 700), (300, 700, 340, 900),         # head, body, legs
      (90, 75, 400, 180), (330, 820, 370, 980), (170, 860, 250, 900),           # flag, right leg, left foot
      (452, 692, 466, 716), (490, 728, 506, 752), (528, 758, 544, 774)]         # the scabbard down to its tip
for x0, y0, x1, y1 in BG: mask[y0:y1, x0:x1] = cv2.GC_BGD
for x0, y0, x1, y1 in FG: mask[y0:y1, x0:x1] = cv2.GC_FGD
bgd = np.zeros((1, 65)); fgd = np.zeros((1, 65))
cv2.grabCut(im, mask, None, bgd, fgd, 8, cv2.GC_INIT_WITH_MASK)
m = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m)
m = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
# pale sun/sky above the shoulders: a distinctive pale gold (skin is redder and darker, pearls bluer, the flag orange)
R, G, B = [im[..., 2].astype(int), im[..., 1].astype(int), im[..., 0].astype(int)]
sky = (R > 205) & (G > 168) & (B > 105) & (B < 205) & (R - B > 45) & (G - B > 25)
yy = np.arange(H)[:, None] * np.ones((1, W), int)
xx = np.arange(W)[None, :] * np.ones((H, 1), int)
face = (xx > 250) & (xx < 362) & (yy > 178) & (yy < 306)     # skin highlights share the sky's pale gold: protect the face
m[(yy < 305) & sky & ~face] = 0
# below the hem: keep ONLY the hand-traced legs and feet (the stone's tan top matches the mojari's colour,
# so no colour rule can separate them). Polygons in source pixels, traced from the portrait.
LEG_L = [(183, 780), (247, 780), (250, 800), (258, 860), (262, 872), (265, 895), (256, 906), (215, 919),
         (170, 916), (154, 905), (154, 889), (165, 881), (180, 887), (205, 879), (211, 862), (199, 820)]
LEG_R = [(330, 815), (393, 815), (393, 860), (388, 934), (390, 946), (388, 986), (371, 996), (345, 993),
         (335, 976), (333, 940), (332, 880)]
keepm = np.zeros((H, W), np.uint8)
cv2.fillPoly(keepm, [np.array(LEG_L), np.array(LEG_R)], 255)
below = (yy > 826) | ((yy > 792) & (xx < 250))
m[below & (keepm == 0)] = 0
m[(keepm > 0) & (yy > 792)] = 255                         # and everything inside them is foreground
m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
# restore thin parts that GrabCut drops: the flagpole (behind him) and the scabbard down to its tip
def band(p0, p1, width, test):
    band_m = np.zeros((H, W), np.uint8)
    cv2.line(band_m, p0, p1, 255, width)
    m[(band_m > 0) & test] = 255
brown = (R > 60) & (R < 200) & (G < 140) & (B < 110) & (R > B + 15)
pole = np.zeros((H, W), np.uint8)                            # the pole is straight: trace it as a solid line
cv2.line(pole, (73, 64), (190, 868), 255, 7)
m[(pole > 0) & (m == 0)] = 255
red_or_gold = ((R > 110) & (G < 95)) | ((R > 170) & (G > 120) & (B < 90))
band((425, 640), (560, 786), 13, red_or_gold)               # the scabbard
Image.fromarray(np.dstack([im[..., ::-1], m])).save(sys.argv[1])
vis = im.copy(); vis[m == 0] = (vis[m == 0] * 0.2).astype(np.uint8)
cv2.imwrite(sys.argv[1].replace('.png', '_vis.png'), vis)
print('foreground fraction', round((m > 0).mean(), 3))
