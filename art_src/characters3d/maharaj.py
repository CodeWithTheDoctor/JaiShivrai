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


def mh_skirt(pelvis):
    sk = tube('jama', pelvis, [(0.11, 0.094, 0.14), (0.04, 0.1, 0.148), (-0.04, 0.12, 0.162),
                               (-0.13, 0.142, 0.178), (-0.23, 0.17, 0.2), (-0.34, 0.195, 0.222),
                               (-0.45, 0.22, 0.242), (-0.56, 0.24, 0.258), (-0.66, 0.255, 0.27)],
              seg=56, pleats=15, amp=0.09, cap=False)
    # a wide patka, wrapped in two layers
    tube('sash', pelvis, [(0.13, 0.098, 0.148), (0.09, 0.11, 0.16), (0.04, 0.112, 0.162),
                          (-0.01, 0.108, 0.158), (-0.04, 0.1, 0.15)], pleats=15, amp=0.05)
    ends = [ribbon(pelvis, (0.112, dy, 0.0), 0.075, 0.44) for dy in (0.1, 0.045)]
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
    part('sphere', 'hair', head, loc=(0.095, 0, 0.068), scale=(0.022, 0.06, 0.015))
    for y in (1, -1):
        c = part('sphere', 'hair', head, loc=(0.088, 0.062 * y, 0.08), scale=(0.016, 0.03, 0.013),
                 rot=(math.radians(-42 * y), 0, 0)); c['g'] = 'head'
        part('sphere', 'hair', head, loc=(0.02, 0.083 * y, 0.075), scale=(0.03, 0.01, 0.055))   # sideburn
    # eyes: white sclera either side of the dark iris, so the gaze reads
    for y in (0.033, -0.033):
        e = part('sphere', 'pearl', head, loc=(0.083, y, 0.118), scale=(0.006, 0.019, 0.009)); e['g'] = 'head'
    # a full, broad beard down to the upper chest
    part('sphere', 'hair', head, loc=(0.045, 0, 0.018), scale=(0.05, 0.072, 0.04))
    part('sphere', 'hair', head, loc=(0.07, 0, -0.03), scale=(0.04, 0.052, 0.05))
    # hair: thick at the back, curling down to the shoulders
    part('sphere', 'hair', head, loc=(-0.035, 0, 0.12), scale=(0.08, 0.086, 0.09))
    for y in (1, -1):
        part('sphere', 'hair', head, loc=(-0.055, 0.06 * y, 0.02), scale=(0.05, 0.04, 0.085))
    part('sphere', 'hair', head, loc=(-0.075, 0, 0.0), scale=(0.045, 0.07, 0.09))
    # gold hoop earrings with a pearl drop (bhikbali)
    for y in (1, -1):
        h = part('torus', 'boss', head, loc=(0.0, 0.09 * y, 0.045), R=0.022, r=0.0045,
                 rot=(math.radians(90), 0, 0)); h['g'] = 'jewel'
        p = part('sphere', 'pearl', head, loc=(0.0, 0.092 * y, 0.02), scale=(0.011, 0.011, 0.013)); p['g'] = 'jewel'
    # chandrakor: a bold red crescent on the forehead
    t = part('torus', 'tilak', head, loc=(0.097, 0, 0.152), R=0.014, r=0.0055,
             rot=(0, math.radians(90), 0), scale=(1, 1, 0.75)); t['g'] = 'head'
    # the pagdi: a big crown, five crossing wrapped bands, a flattened top
    part('sphere', 'pheta', head, loc=(-0.01, 0, 0.225), scale=(0.135, 0.125, 0.115),
         rot=(0, math.radians(-8), 0))
    part('sphere', 'pheta', head, loc=(-0.02, 0, 0.29), scale=(0.115, 0.108, 0.05))
    for i, (z, rr, ty, tx) in enumerate([(0.168, 0.118, -16, 4), (0.188, 0.13, 12, -5), (0.218, 0.134, -10, 6),
                                         (0.25, 0.128, 15, -4), (0.278, 0.112, -6, 3)]):
        w = part('torus', 'pheta', head, loc=(0.006, 0, z), R=rr, r=0.026,
                 rot=(math.radians(tx), math.radians(ty), 0))
        w['soft'] = 1
    # red turra fan and a gold tassel at the back
    tu = part('cone', 'shela', head, loc=(-0.11, 0.07, 0.29), r1=0.06, r2=0.006, depth=0.13,
              rot=(math.radians(-20), math.radians(-35), 0), scale=(1, 0.35, 1)); tu['g'] = 'turra'
    ta = part('cyl', 'boss', head, loc=(-0.13, 0.08, 0.15), r=0.009, depth=0.13); ta['g'] = 'tassel'
    tb = part('cone', 'boss', head, loc=(-0.13, 0.08, 0.075), r1=0.02, r2=0.008, depth=0.04); tb['g'] = 'tassel'
    # sarpech: a jewelled gold ornament at the front, a ruby, a swept-back kalgi
    sp = part('sphere', 'boss', head, loc=(0.122, 0, 0.235), scale=(0.014, 0.026, 0.034)); sp['g'] = 'jewel'
    rb = part('sphere', 'tilak', head, loc=(0.134, 0, 0.235), scale=(0.008, 0.012, 0.012)); rb['g'] = 'jewel'


def mala(chest, z_bottom, width, bead_r, mat, n, sun=False, front_x=0.14):
    """One necklace strand: beads on a U from the back of the neck down the chest."""
    for k in range(n + 1):
        t = k / n
        y = 0.075 * width * math.cos(math.pi * t)
        s = math.sin(math.pi * t)
        z = 0.405 - (0.405 - z_bottom) * s
        x = 0.035 + (front_x - 0.035) * (s ** 0.45)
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
    tube('jama', el, [(0.02, 0.05, 0.048), (-0.08, 0.046, 0.043), (-0.17, 0.038, 0.035),
                      (-0.225, 0.034, 0.031), (-0.235, 0.034, 0.031)], pleats=5, amp=0.1)
    k = part('torus', 'boss', el, loc=(0, 0, -0.228), R=0.034, r=0.007); k['g'] = 'kada'   # gold kada


def mh_leg(side, hp, feet):
    tube('churi', hp, [(-0.1, 0.085, 0.085), (-0.25, 0.075, 0.072), (-0.44, 0.055, 0.052)])
    kn = joint('knee_' + side, hp, (0, 0, -0.44))
    tube('churi', kn, [(0.02, 0.054, 0.052), (-0.1, 0.056, 0.05, -0.008), (-0.25, 0.042, 0.04),
                       (-0.36, 0.038, 0.036), (-0.42, 0.04, 0.038)], pleats=7, amp=0.14)
    an = joint('ankle_' + side, kn, (0, 0, -0.42))
    feet.append(part('sphere', 'shela', an, loc=(0.06, 0, -0.028), scale=(0.12, 0.046, 0.036)))
    feet.append(part('sphere', 'shela', an, loc=(-0.01, 0, -0.03), scale=(0.042, 0.038, 0.038)))
    feet.append(part('cone', 'boss', an, loc=(0.18, 0, -0.008), r1=0.019, r2=0.003, depth=0.055,
                     rot=(0, math.radians(58), 0)))                         # curled gold mojari toe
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
    """Red brocade shela across the chest, over the left shoulder to the right hip."""
    s = part('torus', 'shela', chest, loc=(-0.005, 0.0, 0.2), R=0.165, r=0.026,
             rot=(math.radians(38), 0, 0), scale=(0.8, 1, 1)); s['g'] = 'shela'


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
