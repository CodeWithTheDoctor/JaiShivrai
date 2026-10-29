"""Chhatrapati Shivaji Maharaj: the grand build. exec()'d inside build_maval.py (shares its helpers:
part, tube, joint, deg, scene, LOOK). Drawn from the user's reference set (art_src/refs/inspo_film,
discussion only) and Dhurandhar's paintings (art_src/refs/set5_maharaj). Visual facts:
  - a pagdi much bigger than the head, crossing wrapped bands with gold zari stripes, a red turra fan
    and a gold tassel at the back;
  - a full broad beard, a big curled moustache, curly hair to the shoulders, gold hoop earrings with
    pearl drops, a red chandrakor;
  - many layered malas to the waist (pearls, gold beads, kavdi), a gold sun pendant;
  - an ivory angarkha covered in zari buttis, the diagonal wrap opening edged in trim, a flared skirt
    with a border at the hem;
  - a wide striped patka with hanging ends, a red brocade shela over the shoulder;
  - an ornate gold-hilted talwar in a red scabbard.
LOOK: darbar (ivory + saffron, shela) | raja (ivory + red) | rann (war: char-aina, Bhagwa flag).
"""
import math, bmesh
FLAG_POLE = (0.02, -0.4, 0.17)        # pole centre, pelvis space (bottom at the ground)
SHELA = None
# A warrior's torso: broad shoulders, a barrel chest, a thick waist (the Maval frame was far too lean)
MH_TORSO = [(0.42, 0.068, 0.095, 0.01), (0.395, 0.11, 0.205, 0.012), (0.34, 0.135, 0.228, 0.018),
            (0.24, 0.142, 0.21, 0.024), (0.12, 0.125, 0.185, 0.014), (0.0, 0.116, 0.17),
            (-0.12, 0.116, 0.17)]


def mh_skirt(pelvis):
    sk = tube('jama', pelvis, [(0.11, 0.118, 0.172), (0.0, 0.121, 0.175), (-0.08, 0.128, 0.18),
                               (-0.16, 0.152, 0.204), (-0.26, 0.182, 0.226), (-0.36, 0.206, 0.244),
                               (-0.46, 0.226, 0.254), (-0.56, 0.246, 0.27), (-0.66, 0.262, 0.282)],
              seg=56, pleats=15, amp=0.09, cap=False)
    # a wide patka, wrapped in two layers
    tube('sash', pelvis, [(0.16, 0.124, 0.178), (0.11, 0.136, 0.19), (0.05, 0.138, 0.193),
                          (-0.01, 0.136, 0.19), (-0.06, 0.132, 0.186), (-0.085, 0.126, 0.18)], pleats=15, amp=0.05)
    ends = [ribbon(pelvis, (0.17, dy, -0.03), 0.08, 0.44) for dy in (0.115, 0.055)]
    return sk, ends


def ribbon(parent, loc, width, length, mat='sash', nx=4, nz=14):
    """A flat cloth strip (a patka end) hanging down from `loc`; pinned along its top edge.
    Flat grids drape cleanly; thin tubes twist into shreds under simulation."""
    me = bpy.data.meshes.new('ribbon'); bm = bmesh.new(); vs = {}
    for i in range(nx + 1):
        for j in range(nz + 1):
            vs[i, j] = bm.verts.new((0.004 * math.sin(i), (i / nx - 0.5) * width, -j / nz * length))
    for i in range(nx):
        for j in range(nz):
            bm.faces.new([vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]])
    bm.to_mesh(me); bm.free(); me.shade_smooth()
    ob = bpy.data.objects.new('ribbon', me); scene.collection.objects.link(ob)
    ob.parent = parent; ob.location = loc
    me.materials.append(ID_MATS[mat]); ob['mat'] = mat; ob['g'] = 'patka_end'
    vg = ob.vertex_groups.new(name='pin')
    vg.add([v.index for v in me.vertices if v.co.z > -0.02], 1.0, 'REPLACE')
    return ob


def mh_head(head):
    # moustache: a thick bar with big upturned curls
    part('sphere', 'hair', head, loc=(0.096, 0, 0.068), scale=(0.02, 0.048, 0.013))
    for y in (1, -1):
        c = part('sphere', 'hair', head, loc=(0.091, 0.05 * y, 0.068), scale=(0.012, 0.022, 0.01),
                 rot=(math.radians(-12 * y), 0, 0)); c['g'] = 'head'                  # flat, full moustache
        tip = part('cone', 'hair', head, loc=(0.086, 0.071 * y, 0.083), r1=0.006, r2=0.0, depth=0.026,
                   rot=(math.radians(-14 * y), 0, 0)); tip['g'] = 'head'                # only the tips curl up
        part('sphere', 'hair', head, loc=(0.012, 0.08 * y, 0.07), scale=(0.022, 0.009, 0.05))   # sideburn
    # a bigger head (a king crowned by the jire-top, not a man under a big hat)
    head.scale = (1.15, 1.15, 1.15)
    # face anchors: the eyes, brows and chandrakor are hand-designed pixel stamps placed here (shade.py)
    global ANCHORS
    ANCHORS = []
    for name, loc in (('eyeL', (0.09, 0.031, 0.122)), ('eyeR', (0.09, -0.031, 0.122)),
                      ('browL', (0.095, 0.036, 0.134)), ('browR', (0.095, -0.036, 0.134)),
                      ('tilak', (0.099, 0.0, 0.152)), ('lip', (0.104, 0.0, 0.056))):
        a = joint(name, head, loc); ANCHORS.append(a)
    # a full, broad beard down to the upper chest
    # the beard follows the jaw and chin; the cheeks above it stay visible
    part('sphere', 'hair', head, loc=(0.045, 0, 0.02), scale=(0.052, 0.064, 0.046))
    part('sphere', 'hair', head, loc=(0.07, 0, -0.03), scale=(0.036, 0.048, 0.048))
    # hair over the temples and sides, up under the jire-top (the sides read bald without it)
    part('sphere', 'hair', head, loc=(-0.018, 0, 0.13), scale=(0.088, 0.083, 0.1))
    for y in (1, -1):
        part('sphere', 'hair', head, loc=(0.035, 0.066 * y, 0.15), scale=(0.035, 0.016, 0.03))   # temples
    # hair: thick at the back, curling down to the shoulders
    part('sphere', 'hair', head, loc=(-0.035, 0, 0.12), scale=(0.08, 0.086, 0.09))
    for y in (1, -1):
        part('sphere', 'hair', head, loc=(-0.055, 0.06 * y, 0.02), scale=(0.05, 0.04, 0.085))
    part('sphere', 'hair', head, loc=(-0.075, 0, 0.0), scale=(0.045, 0.07, 0.09))
    for y in (1, -1):                                   # locks falling behind the ears to the shoulders
        part('sphere', 'hair', head, loc=(-0.035, 0.078 * y, 0.04), scale=(0.035, 0.03, 0.075))
        part('sphere', 'hair', head, loc=(-0.06, 0.07 * y, -0.05), scale=(0.04, 0.04, 0.07))
    part('sphere', 'hair', head, loc=(-0.08, 0, -0.06), scale=(0.045, 0.075, 0.075))
    # gold hoop earrings with a pearl drop (bhikbali)
    for y in (1, -1):
        h = part('torus', 'boss', head, loc=(0.0, 0.09 * y, 0.045), R=0.022, r=0.0045,
                 rot=(math.radians(90), 0, 0)); h['g'] = 'jewel'
        p = part('sphere', 'pearl', head, loc=(0.0, 0.092 * y, 0.02), scale=(0.011, 0.011, 0.013)); p['g'] = 'jewel'
    # chandrakor: a bold red crescent on the forehead
    for k in range(7):                                    # a slim crescent: an arc of tiny beads, tips up
        a = math.radians(-60 + 20 * k)
        t = part('sphere', 'tilak', head, loc=(0.097, 0.012 * math.sin(a), 0.147 + 0.006 * (1 - math.cos(a)) * 2.2),
                 scale=(0.003, 0.0034, 0.0034)); t['g'] = 'head'
    # THE JIRE-TOP (user refs 10-12): a tall cone of spiral wraps leaning BACK, each wrap smaller than the
    # one below, gold zari bands running diagonally across them; a gathered fabric knot sticking out at
    # the back of the top; a jewelled sarpech with a plume at the front; pearl strings swagged across.
    jt = joint('jiretop', head, (-0.006, 0, 0.172))
    jt.rotation_euler = (0, math.radians(-14), 0)                      # the whole cone leans back
    jt.scale = (0.84, 0.84, 0.84)                                      # hugs the head (it dwarfed it)
    part('cone', 'pheta', jt, loc=(0.0, 0, 0.12), r1=0.118, r2=0.035, depth=0.24)   # core (no gaps)
    for i in range(8):                                                  # spiral wraps, stacked and narrowing
        z = 0.012 + i * 0.03
        R = 0.122 - i * 0.0115
        w = part('torus', 'pheta', jt, loc=(-0.004 * i, 0, z), R=R, r=0.026 - 0.0012 * i,
                 rot=(math.radians(6 if i % 2 else -6), math.radians(10 if i % 2 else -4), 0))
        w['soft'] = 1
    # the gathered knot at the back of the top: a short neck and a fan of fabric pointing back
    kn = part('sphere', 'pheta', jt, loc=(-0.03, 0, 0.265), scale=(0.03, 0.03, 0.028)); kn['g'] = 'knot'
    fan = part('cone', 'pheta', jt, loc=(-0.085, 0, 0.285), r1=0.052, r2=0.01, depth=0.09,
               rot=(0, math.radians(-100), 0), scale=(1, 0.75, 1)); fan['g'] = 'knot'
    # a gold tassel hanging from the knot (ref 12)
    ta = part('cyl', 'boss', jt, loc=(-0.1, 0.0, 0.2), r=0.008, depth=0.11); ta['g'] = 'tassel'
    tb = part('cone', 'boss', jt, loc=(-0.1, 0.0, 0.135), r1=0.02, r2=0.008, depth=0.04); tb['g'] = 'tassel'
    # sarpech: a gold leaf-shaped ornament with a ruby, low on the front of the cone
    sp = part('sphere', 'boss', jt, loc=(0.125, 0, 0.075), scale=(0.012, 0.034, 0.046)); sp['g'] = 'jewel'
    rb = part('sphere', 'tilak', jt, loc=(0.134, 0, 0.072), scale=(0.008, 0.016, 0.018)); rb['g'] = 'jewel'
    # a plume of white feathers rising from the sarpech, fanning back
    for k in range(5):
        f = part('cone', 'pearl', jt, loc=(0.11 - 0.008 * k, (k - 2) * 0.012, 0.15),
                 r1=0.005, r2=0.0015, depth=0.11,
                 rot=(math.radians((k - 2) * 9), math.radians(-18 - 6 * k), 0)); f['g'] = 'plume'
    # pearl strings swagged across the front, from the sarpech round to the sides
    for strand, sag in ((0, 0.035), (1, 0.06)):
        for side in (1, -1):
            for k in range(14):
                t = k / 13
                ang = side * t * math.radians(80)
                rr = 0.128 - 0.004 * strand
                pz = 0.085 - sag * math.sin(math.pi * t) * 0.9 - 0.012 * strand
                pe = part('sphere', 'pearl', jt, loc=(rr * math.cos(ang) + 0.004, rr * math.sin(ang), pz),
                          scale=(0.0062, 0.0062, 0.0062)); pe['g'] = 'pearls'


def mala(chest, z_bottom, width, bead_r, mat, n, sun=False, front_x=0.222):
    """One necklace strand: beads on a U from the back of the neck down the chest."""
    for k in range(n + 1):
        t = k / n
        y = 0.09 * width * math.cos(math.pi * t)
        s = math.sin(math.pi * t)
        z = 0.48 - (0.48 - z_bottom) * s
        x = 0.07 + (front_x - 0.07) * (s ** 0.45)
        b = part('sphere', mat, chest, loc=(x, y, z), scale=(bead_r, bead_r, bead_r * (1.5 if mat == 'kavdi' else 1)))
        b['g'] = 'mala'
    if sun:                                             # the Surya pendant: a disc with short rays
        cz = z_bottom - 0.035
        d = part('cyl', 'boss', chest, loc=(front_x + 0.012, 0, cz), r=0.03, depth=0.012,
                 rot=(0, math.radians(90), 0)); d['g'] = 'sun'
        for k in range(12):
            a = 2 * math.pi * k / 12
            r = part('cone', 'boss', chest, loc=(front_x + 0.012, 0.042 * math.cos(a), cz + 0.042 * math.sin(a)),
                     r1=0.009, r2=0.0, depth=0.022, rot=(a - math.pi / 2, 0, 0)); r['g'] = 'sun'
        f = part('sphere', 'tilak', chest, loc=(front_x + 0.02, 0, cz), scale=(0.006, 0.012, 0.012)); f['g'] = 'sun'


def mh_jewels(chest):
    mala(chest, 0.31, 0.9, 0.0115, 'pearl', 22)
    mala(chest, 0.25, 1.0, 0.0085, 'boss', 30)
    mala(chest, 0.18, 1.1, 0.0105, 'kavdi', 24)
    mala(chest, 0.11, 1.2, 0.0115, 'pearl', 30)
    mala(chest, 0.05, 1.3, 0.0085, 'boss', 36, sun=True)


def mh_forearm(el):
    tube('jama', el, [(0.02, 0.064, 0.06), (-0.08, 0.06, 0.055), (-0.16, 0.05, 0.046),
                      (-0.21, 0.04, 0.037), (-0.232, 0.033, 0.03)], pleats=5, amp=0.1)
    k = part('torus', 'boss', el, loc=(0, 0, -0.228), R=0.044, r=0.008); k['g'] = 'kada'   # gold kada


def mh_leg(side, hp, feet):
    tube('churi', hp, [(-0.1, 0.098, 0.096), (-0.25, 0.09, 0.086), (-0.44, 0.07, 0.066)])
    kn = joint('knee_' + side, hp, (0, 0, -0.44))
    tube('churi', kn, [(0.02, 0.068, 0.064), (-0.1, 0.076, 0.068, -0.012), (-0.25, 0.056, 0.052),
                       (-0.36, 0.038, 0.036), (-0.42, 0.04, 0.038)], pleats=7, amp=0.14)
    an = joint('ankle_' + side, kn, (0, 0, -0.42))
    shoe = joint('shoe_' + side, an, (0.0, 0, -0.03))
    shoe.rotation_euler = (0, math.radians(90), 0)                 # tube axis (local Z) along the foot (+X)
    # rings: (along the foot, vertical half-height, half-width): heel, instep, a long pointed toe
    sh_ = tube('boss', shoe, [(-0.05, 0.03, 0.036), (-0.01, 0.036, 0.046), (0.05, 0.03, 0.05),
                              (0.11, 0.022, 0.042), (0.16, 0.013, 0.026), (0.195, 0.006, 0.012)])
    sh_['g'] = 'mojari'; feet.append(sh_)
    for k in range(9):                                             # the curl: up from the toe and back
        a = math.radians(-20 + 25 * k)
        x, z, r = 0.19 + 0.03 * math.cos(a), -0.03 - 0.03 * math.sin(a), 0.011 - 0.0007 * k
        hk = part('sphere', 'boss', shoe, loc=(z, 0, x), scale=(r, r, r)); hk['g'] = 'mojari'
        feet.append(hk)
    return kn, an


def mh_sword(pelvis):
    """Talwar tucked in the patka on the left hip: red velvet scabbard with gold fittings, gold hilt."""
    y = 0.2
    sc = part('cube', 'shela', pelvis, loc=(-0.07, y + 0.07, -0.25), scale=(0.026, 0.02, 0.66),
              rot=(math.radians(16), math.radians(38), 0)); sc['g'] = 'sword'
    hg = part('cube', 'boss', pelvis, loc=(0.17, y - 0.01, 0.06), scale=(0.022, 0.022, 0.09),
              rot=(0, math.radians(38), 0)); hg['g'] = 'hilt'
    kg = part('torus', 'boss', pelvis, loc=(0.2, y - 0.01, 0.08), R=0.04, r=0.006,
              rot=(math.radians(90), 0, 0)); kg['g'] = 'hilt'                # knuckle guard
    pm = part('sphere', 'boss', pelvis, loc=(0.23, y - 0.01, 0.12), scale=(0.022, 0.022, 0.022)); pm['g'] = 'hilt'
    global HILT
    HILT = hg


def mh_shela(chest):
    """A red brocade shela draped over the LEFT shoulder: it lies across the shoulder top and falls down
    the chest in front and down the back. Built as a flat cloth draped along that path, pinned on the
    shoulder, and simulated (see hero mode) so it settles over the body."""
    global SHELA
    path = [(0.186, 0.05), (0.192, 0.12), (0.186, 0.26), (0.14, 0.4), (0.045, 0.465), (-0.05, 0.465),
            (-0.14, 0.39), (-0.185, 0.24), (-0.192, 0.1), (-0.188, 0.05)]     # (x, z): tucked into the patka at both ends
    ys = [0.1 + 0.11 * j / 6 for j in range(7)]                                # shoulder top / outer chest
    me = bpy.data.meshes.new('shela'); bm = bmesh.new(); vs = {}
    # resample the path densely so the cloth has enough vertices to drape
    pts = []
    for (x0, z0), (x1, z1) in zip(path, path[1:]):
        for k in range(4):
            t = k / 4; pts.append((x0 + (x1 - x0) * t, z0 + (z1 - z0) * t))
    pts.append(path[-1])
    for i, (x, z) in enumerate(pts):
        for j, y in enumerate(ys):
            vs[i, j] = bm.verts.new((x, y, z))
    for i in range(len(pts) - 1):
        for j in range(len(ys) - 1):
            bm.faces.new([vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]])
    bm.to_mesh(me); bm.free(); me.shade_smooth()
    ob = bpy.data.objects.new('shela', me); scene.collection.objects.link(ob)
    ob.parent = chest
    me.materials.append(ID_MATS['shela']); ob['mat'] = 'shela'; ob['g'] = 'shela'
    vg = ob.vertex_groups.new(name='pin')
    vg.add([v.index for v in me.vertices if v.co.z > 0.43], 1.0, 'REPLACE')   # held on the shoulder top
    SHELA = ob
    return ob


def mh_armor(chest):
    """Char-aina: four steel plates (front, back, two sides) with gold edges, over the jama."""
    for loc, sc in (((0.105, 0, 0.2), (0.012, 0.13, 0.15)), ((-0.1, 0, 0.2), (0.012, 0.13, 0.15)),
                    ((0, 0.15, 0.17), (0.08, 0.012, 0.11)), ((0, -0.15, 0.17), (0.08, 0.012, 0.11))):
        a = part('cube', 'armor', chest, loc=loc, scale=(sc[0] * 2, sc[1] * 2, sc[2] * 2)); a['g'] = 'armor%d' % int(loc[1] * 100)
        a.modifiers.new('bev', 'BEVEL').width = 0.008


def mh_flag(pelvis):
    """A Bhagwa jari-patka: a tall pole planted beside him (his right hand grips it, see set_hero)
    and a swallow-tailed saffron flag, simulated as cloth streaming behind him in the wind."""
    pole = part('cyl', 'shield', pelvis, loc=FLAG_POLE, r=0.016, depth=2.3); pole['g'] = 'pole'
    me = bpy.data.meshes.new('flag'); bm = bmesh.new()
    W, H, nx, nz = 0.95, 0.62, 24, 14
    vs = {}
    for i in range(nx + 1):
        for j in range(nz + 1):
            u, v = i / nx, j / nz
            notch = u > 0.62 and abs(v - 0.5) < (u - 0.62) / 0.38 * 0.32       # swallow-tail cut
            if not notch:
                vs[i, j] = bm.verts.new((0, u * W, (v - 0.5) * H))
    for i in range(nx):
        for j in range(nz):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if all(k in vs for k in q):
                bm.faces.new([vs[k] for k in q])
    bm.to_mesh(me); bm.free(); me.shade_smooth()
    fl = bpy.data.objects.new('flag', me); scene.collection.objects.link(fl)
    fl.parent = pelvis
    fl.location = (FLAG_POLE[0], FLAG_POLE[1], FLAG_POLE[2] + 1.15 - H / 2 - 0.02)
    fl.rotation_euler = (0, 0, math.radians(90))          # the flag streams backward (-X)
    me.materials.append(ID_MATS['flag']); fl['mat'] = 'flag'; fl['g'] = 'flag'
    vg = fl.vertex_groups.new(name='pin')
    vg.add([v.index for v in me.vertices if v.co.y < 0.02], 1.0, 'REPLACE')
    return fl


def ik_arm(side, target, pole, a=0.28, b=0.28):
    """Analytic two-bone IK: point the upper arm and forearm so the hand centre reaches `target`
    (world space), with the elbow bending toward `pole`. Limbs hang along their joint's local -Z."""
    from mathutils import Vector
    sh, el, wr = arms[side]
    bpy.context.view_layer.update()
    S = sh.matrix_world.translation.copy()
    T = Vector(target); P = Vector(pole)
    d = min((T - S).length, a + b - 1e-3)
    u = (T - S).normalized()
    along = (a * a - b * b + d * d) / (2 * d)
    h = math.sqrt(max(a * a - along * along, 0.0))
    pp = (P - S) - u * (P - S).dot(u)
    pp = pp.normalized() if pp.length > 1e-6 else Vector((0, 0, -1))
    E = S + u * along + pp * h
    for j, frm, to in ((sh, S, E), (el, E, S + u * d)):
        bpy.context.view_layer.update()
        q_world = (to - frm).normalized().to_track_quat('-Z', 'X')
        q_parent = j.parent.matrix_world.to_quaternion()
        j.rotation_euler = (q_parent.inverted() @ q_world).to_euler('XYZ')
    wr.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()


def set_hero():
    """Standing tall: chest open, chin up, left hand on the hilt, right fist on the hip (akimbo),
    or (rann) the right hand gripping the flagpole."""
    for s in ('L', 'R'):
        legs[s][1].rotation_euler = (0, deg(5), 0)
    legs['L'][0].rotation_euler = (deg(-5), deg(-8), 0)            # weight on the back leg, front leg out
    legs['R'][0].rotation_euler = (deg(4), deg(10), 0)
    legs['L'][2].rotation_euler = (0, deg(3), 0)
    legs['R'][2].rotation_euler = (0, deg(-10), 0)
    chest.rotation_euler = (0, deg(-6), deg(-6))
    head.rotation_euler = (0, deg(-6), deg(10))                     # chin up, looking out
    plant()
    from mathutils import Vector
    bpy.context.view_layer.update()
    P = pelvis.matrix_world
    # left hand on the sword hilt, elbow out and slightly back
    hilt = HILT.matrix_world.translation
    ik_arm('L', hilt + Vector((0.0, 0.0, 0.03)), P @ Vector((-0.25, 0.55, 0.25)))
    if LOOK == 'rann':                                   # right hand grips the flagpole at chest height
        ik_arm('R', P @ Vector((FLAG_POLE[0] - 0.02, FLAG_POLE[1] + 0.02, 0.36)), P @ Vector((-0.1, -0.7, -0.1)))
    else:                                                # right fist on the hip, elbow flared out-back
        ik_arm('R', P @ Vector((0.0, -0.185, 0.04)), P @ Vector((-0.3, -0.7, 0.3)))


def mh_hand(wr, side, ring=False):
    """A real hand, curled into a grip: palm, four two-segment fingers, a thumb across them.
    Each finger is its own soft-line group, so the fingers read as fingers. A gold ring on one."""
    sgn = 1 if side == 'L' else -1
    part('sphere', 'skin', wr, loc=(0.004, 0, -0.042), scale=(0.022, 0.036, 0.046))      # palm
    for k in range(4):
        y = (k - 1.5) * 0.0165
        ln = 1.0 - 0.12 * abs(k - 1.2)
        f1 = part('cyl', 'skin', wr, loc=(0.016, y, -0.09), r=0.0092, depth=0.03 * ln,
                  rot=(0, math.radians(70), 0)); f1['soft'] = 1                        # proximal, curling forward
        f2 = part('cyl', 'skin', wr, loc=(0.034, y, -0.076), r=0.0085, depth=0.024 * ln,
                  rot=(0, math.radians(-15), 0)); f2['soft'] = 1                       # tip, folded back up
        part('sphere', 'skin', wr, loc=(0.03, y, -0.091), scale=(0.0098, 0.0095, 0.0098))  # knuckle
        if ring and k == 2:
            rg = part('torus', 'boss', wr, loc=(0.02, y, -0.088), R=0.0105, r=0.0028,
                      rot=(0, math.radians(70), 0)); rg['g'] = 'ring'
    th = part('cyl', 'skin', wr, loc=(0.03, -0.024 * sgn, -0.06), r=0.0095, depth=0.04,
              rot=(math.radians(-50 * sgn), math.radians(35), 0)); th['soft'] = 1     # thumb across the fingers
