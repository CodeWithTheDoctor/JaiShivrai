"""Turn Blender's raw passes (id / nrm / dep) into pixel art:
palette-locked cel shading, a rim light, speckle cleanup, silhouette and depth outlines."""
import os
import numpy as np
from PIL import Image

MATS = ['skin', 'hair', 'pheta', 'angarkha', 'sash', 'dhoti', 'shield', 'steel', 'boss',
        'jama', 'pearl', 'churi', 'tilak', 'shela', 'armor', 'flag', 'kavdi', 'pagdi_red', 'stone']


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
    'jama': WHITE,
    'pearl': ramp('5e584c', '9a9282', 'dcd4c2', 'f4eee0', 'ffffff'),
    'churi': ramp('2a0808', '581414', '8a2020', 'b03228', 'd04a34'),
    'tilak': ramp('5a0a08', 'a01810', 'd8301c', 'f04a28', 'ff7040'),
}
GOLD_SASH = ramp('4a2806', '8a500e', 'c8861c', 'eeb03a', 'ffd870')
SAFFRON_COAT = ramp('4e1c06', '9a420c', 'dc7420', 'f8a040', 'ffcc78')


def load(path, n=None):
    a = np.asarray(Image.open(path)).astype(np.float32)
    return a / (65535.0 if a.max() > 255 else 255.0)


def shade(prefix, pal=None, key=(0.55, 0.6, 0.58), rim=None, lit=None, tones=(0.12, 0.6)):
    """Simple, readable cel shading (the user's call: characters don't need realistic shadows).
    Form shading only from the surface normal: three tones per material (shadow, base, light).
    Tone 0, the darkest, is reserved for outlines. No cast shadows, no rim light.
    rim / lit are accepted and ignored, for old callers."""
    pal = PAINT if pal is None else pal
    idp, nrm, dep = load(prefix + '_id.png'), load(prefix + '_nrm.png'), load(prefix + '_dep.png')
    alpha = idp[..., 3] > 0.5
    mid = np.clip(np.rint(idp[..., 0] * 32).astype(int) - 1, 0, len(MATS) - 1)
    patt = idp[..., 1]                    # 1 = gold zari, 0.5 = trim border
    n = nrm[..., :3] * 2 - 1
    n[..., 2] *= -1                      # Blender camera space: +z points away from the camera
    n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
    k = np.array(key, float); k /= np.linalg.norm(k)
    tone = 1 + np.digitize((n * k).sum(-1), tones)       # 1 shadow, 2 base, 3 light
    depth = dep[..., 0]
    H, W = alpha.shape

    # cleanup: majority vote among same-material neighbours (3x3), twice -> clean clusters
    for _ in range(2):
        t2 = tone.copy()
        for y in range(1, H - 1):
            for x in range(1, W - 1):
                if not alpha[y, x]:
                    continue
                win = [(tone[yy, xx]) for yy in (y - 1, y, y + 1) for xx in (x - 1, x, x + 1)
                       if alpha[yy, xx] and mid[yy, xx] == mid[y, x]]
                if len(win) >= 5:
                    vals, cnt = np.unique(win, return_counts=True)
                    if cnt.max() >= 5 and vals[cnt.argmax()] != tone[y, x]:
                        t2[y, x] = vals[cnt.argmax()]
        tone = t2

    out = np.zeros((H, W, 4), np.uint8)
    for i, m in enumerate(MATS):
        sel = alpha & (mid == i)
        idx = np.clip(tone[sel] + (1 if m in ('steel', 'boss') else 0), 0, 4)   # metal: one step brighter
        out[sel, :3] = pal[m][idx]
    if 'zari' in pal:                     # woven gold and trim borders (Maharaj only)
        # drop lone single pattern pixels (they read as glitter, not motifs)
        pz = (patt > 0.75)
        nbz = np.zeros_like(pz, dtype=int)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nbz += np.roll(np.roll(pz, dy, 0), dx, 1)
        patt = np.where(pz & (nbz == 0), 0.0, patt)
        z = alpha & (patt > 0.75)
        out[z, :3] = pal['zari'][np.clip(tone[z] + 1, 0, 4)]
        tr = alpha & (patt > 0.25) & (patt <= 0.75)
        for i, m in enumerate(MATS):                  # trim colour per material (the shela's border is green)
            sel = tr & (mid == i)
            out[sel, :3] = pal.get('trim_' + m, pal['trim'])[tone[sel]]
    out[alpha, 3] = 255

    # outlines: the silhouette, and only big depth steps (a limb crossing in front of the body)
    pad_a = np.pad(alpha, 1)
    pad_d = np.pad(depth, 1, constant_values=1.0)
    edge = np.zeros_like(alpha); behind = np.zeros_like(alpha)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        na = pad_a[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
        nd = pad_d[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
        edge |= alpha & ~na
        behind |= alpha & na & (depth - nd > 0.03)
    # inner outlines: where another part group is in front (the farther pixel gets the line)
    import os
    soft_line = np.zeros_like(alpha)
    if os.path.exists(prefix + '_grp.png'):
        import json
        gj = os.path.join(os.path.dirname(prefix), 'groups.json')
        soft = json.load(open(gj))['soft'] if os.path.exists(gj) else []
        grp = np.rint(load(prefix + '_grp.png')[..., 0] * 64).astype(int)
        pad_g = np.pad(grp, 1)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            na = pad_a[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
            nd = pad_d[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
            ng = pad_g[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
            hit = alpha & na & (ng != grp) & (nd < depth - 0.0015)
            # soft parts (wrap bands, fingers) over the same material: a soft fold line in the shadow tone
            is_soft = (np.isin(ng, soft) | np.isin(grp, soft))
            nm = np.pad(mid, 1)[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
            is_soft &= (nm == mid)
            soft_line |= hit & is_soft
            behind |= hit & ~is_soft
    sel = soft_line & ~(edge | behind)
    for i, m in enumerate(MATS):
        ss = sel & (mid == i)
        out[ss, :3] = pal[m][1]
    line = edge | behind
    for i, m in enumerate(MATS):
        sel = line & (mid == i)
        out[sel, :3] = pal[m][0]
    if os.path.exists(prefix + '_face.json'):
        stamp_face(out, prefix, depth)
    return Image.fromarray(out)


# ---- Maharaj's face: hand-designed pixel stamps placed at the projected face anchors.
# l = upper lid / lash line, w = eye white, i = iris, b = brow, r = chandrakor, p = lower lip
FACE_COL = {'l': (26, 16, 12), 'w': (232, 222, 204), 'i': (34, 20, 12), 'b': (22, 14, 10),
            'r': (214, 40, 22), 'p': (150, 78, 60), 'm': (40, 22, 16)}
STAMPS = {   # drawn for a face turned to screen-RIGHT (mirrored otherwise); 'near'/'far' eye in 3/4
    # Calm, steady, resolute. Heavy brows sit right on the eyes and dip toward the nose (deep-set gaze);
    # heavy upper lids; dark irises; a firm straight mouth under the moustache (m) with a lower lip (p).
    'front': {'eye': ['.lll.', 'lwiiw', '.....'], 'brow': ['bbbb.', '.....'], 'tilak': ['r.r', '.r.'],
              'lip': []},
    # 3/4 and profile: OPEN eyes looking where the face points: lid line, the white, then the iris
    'tq': {'eye_near': ['.lll', 'lwii'], 'eye_far': ['ll', 'wi'], 'brow_near': ['bbbb'],
           'brow_far': ['bbb'], 'tilak': ['r.r', '.r.'], 'lip': []},
    'profile': {'eye_near': ['ll', 'wi'], 'brow_near': ['bbb'], 'tilak': ['r', 'r'], 'lip': []},
}


def _put(out, stamp, cx, cy, mirror=False):
    H, W = out.shape[:2]
    rows = [r[::-1] for r in stamp] if mirror else stamp
    h, w = len(rows), len(rows[0])
    x0, y0 = int(round(cx - (w - 1) / 2)), int(round(cy - (h - 1) / 2))
    for dy, row in enumerate(rows):
        for dx, c in enumerate(row):
            x, y = x0 + dx, y0 + dy
            if c != '.' and 0 <= x < W and 0 <= y < H and out[y, x, 3]:
                out[y, x, :3] = FACE_COL[c]


def stamp_face(out, prefix, depth):
    import json
    f = json.load(open(prefix + '_face.json'))
    yaw, A = f['yaw'], f['anchors']
    view = 'front' if abs(yaw) < 22 else ('tq' if abs(yaw) < 62 else 'profile')
    right = yaw > 0                                     # face turned to screen-right
    H, W = depth.shape

    alpha = out[..., 3] > 0
    back = -1 if right else 1                           # toward the back of the head, on screen

    def visible(name):
        x, y, d, facing = A[name]
        if facing < 0.12:
            return False
        for step in range(4):                           # in profile the forehead curves away: nudge onto the face
            xi, yi = int(round(x + back * step)), int(round(y))
            if 0 <= xi < W and 0 <= yi < H and alpha[yi, xi]:
                A[name] = [x + back * step, y, d, facing]
                return d <= depth[yi, xi] + 0.012      # nothing closer in front of it
        return False

    S = STAMPS[view]
    if view == 'front':
        for side in ('L', 'R'):
            mir = A['eye' + side][0] > A['tilak'][0]    # the eye on screen-right mirrors the stamp
            if visible('eye' + side):
                _put(out, S['eye'], *A['eye' + side][:2], mirror=not mir)
            if visible('brow' + side):
                _put(out, S['brow'], *A['brow' + side][:2], mirror=mir)
    else:
        near, far = sorted(('L', 'R'), key=lambda k: -A['eye' + k][3])
        for which, k in (('near', near), ('far', far)):
            if 'eye_' + which in S and visible('eye' + k):
                _put(out, S['eye_' + which], *A['eye' + k][:2], mirror=not right)
            if 'brow_' + which in S and visible('brow' + k):
                _put(out, S['brow_' + which], *A['brow' + k][:2], mirror=not right)
    if visible('tilak'):
        _put(out, S['tilak'], *A['tilak'][:2])
    if S.get('lip') and visible('lip'):
        _put(out, S['lip'], A['lip'][0], A['lip'][1], mirror=not right)


def relight(pal, shadow, light):
    """Re-tint every ramp for another light: tone 0 takes the shadow tint, tone 4 the light tint."""
    out = {}
    for m, r in pal.items():
        t = np.linspace(0, 1, len(r))[:, None]
        tint = np.array(shadow) * (1 - t) + np.array(light) * t
        out[m] = np.clip(r.astype(float) * tint, 0, 255).astype(np.uint8)
    return out


TORCH = relight(DAY, shadow=(0.2, 0.22, 0.4), light=(1.0, 0.72, 0.5))
TORCH_KEY = (-0.7, -0.05, 0.7)      # a torch held low, front-left


# painterly default: shadows lean cool, lights lean warm
PAINT = relight(DAY, shadow=(0.82, 0.88, 1.12), light=(1.05, 1.0, 0.93))

# whites under torchlight: lit side warm cream, shadow side cool blue (not flat peach)
_W = DAY['dhoti'].astype(float)
_tw = np.array([[0.22, 0.24, 0.42], [0.36, 0.38, 0.6], [0.66, 0.56, 0.52], [0.95, 0.74, 0.52], [1.0, 0.82, 0.6]])
TORCH['dhoti'] = np.clip(_W * _tw, 0, 255).astype(np.uint8)

# Maharaj (film look): A = ivory jama, B = full saffron jama. Saffron jire-top and gold-saffron patka in both.
MH_A = relight(dict(DAY, sash=GOLD_SASH), shadow=(0.82, 0.88, 1.12), light=(1.05, 1.0, 0.93))
MH_B = relight(dict(DAY, sash=GOLD_SASH, jama=SAFFRON_COAT), shadow=(0.82, 0.88, 1.12), light=(1.05, 1.0, 0.93))

# ---- Maharaj (grand) looks: extra materials, woven gold (zari) and trim borders
ZARI = ramp('5a3a08', '9a6a14', 'd6a232', 'f4cc5c', 'fff0b0')
_EXTRA = {
    'shela': ramp('2c0606', '5e0e0c', '96181a', 'c02a24', 'e04a38'),     # red brocade
    'kavdi': ramp('6a5a42', 'a8967a', 'dccbaa', 'f2e6cc', 'fffaee'),     # cowrie shells
    'armor': ramp('16161c', '2e3038', '565a66', '8a909c', 'c8ced8'),     # dark steel
    'flag': ramp('5a1e04', 'a8400a', 'e8701a', 'ff9a34', 'ffc46a'),      # bhagwa
    'pearl': ramp('6e685c', 'aaa292', 'e6dece', 'f8f4ea', 'ffffff'),
    'boss': ramp('4a2c06', '8a5c12', 'c8922a', 'f0c454', 'fff2b4'),      # bright gold
    'pagdi_red': ramp('3a0808', '781210', 'b02418', 'd83c24', 'f0603a'),  # red pagdi wraps
    'stone': ramp('24222a', '3a3740', '524e58', '6c6670', '8a8490'),      # Sahyadri basalt
}
_SAFF_PAGDI = ramp('5a1c04', 'a83c0a', 'e86818', 'fc8e2c', 'ffb864')
_RED_PAGDI = ramp('3a0606', '780e0e', 'b01c18', 'd8342a', 'f05a40')
_IVORY = ramp('5e5850', '9c9488', 'd8d0c0', 'f2ecdc', 'fffcf4')
_SAFF_PATKA = ramp('5a1a04', 'a8380a', 'e66218', 'fa8a2a', 'ffb058')
_RED_PATKA = ramp('3a0606', '7a1010', 'b42018', 'dc3a26', 'f86040')


_SKIN_MH = ramp('3e2218', '74442a', 'a86e48', 'd0946a', 'eebc8c')     # warmer, glowing skin


def _look(**kw):
    d = dict(DAY); d.update(_EXTRA); d['skin'] = _SKIN_MH; d.update(kw); d['zari'] = ZARI
    return relight(d, shadow=(0.84, 0.88, 1.1), light=(1.04, 1.0, 0.95))


MH_LOOKS = {
    'darbar': _look(pheta=_SAFF_PAGDI, jama=_IVORY, sash=_SAFF_PATKA, churi=_IVORY, trim=_SAFF_PATKA),
    'raja': _look(pheta=_RED_PAGDI, jama=_IVORY, sash=_RED_PATKA, churi=_IVORY, trim=_RED_PATKA),
    'rann': _look(pheta=_SAFF_PAGDI, jama=_SAFF_PATKA, sash=_RED_PATKA, churi=_IVORY, trim=_RED_PATKA),
}
_GREEN = relight({'g': ramp('0c2414', '164a24', '23743a', '3c9c52', '68c47a')}, (0.84, 0.88, 1.1), (1.04, 1.0, 0.95))['g']
for _k in MH_LOOKS:
    MH_LOOKS[_k]['trim_shela'] = _GREEN                 # the shela's brocade border (the portrait)
