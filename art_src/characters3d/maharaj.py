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
from mathutils import Vector
FLAG_POLE = (-0.3, -0.3, 0.17)        # pole centre, pelvis space (bottom at the ground)
SHELA = None
SHELA_ARM = None
ROCK = None
# A warrior's torso: broad shoulders, a barrel chest, a thick waist (the Maval frame was far too lean)
MH_TORSO = [(0.42, 0.068, 0.095, 0.01), (0.395, 0.11, 0.205, 0.012), (0.34, 0.135, 0.228, 0.018),
            (0.24, 0.142, 0.21, 0.024), (0.12, 0.125, 0.185, 0.014), (0.03, 0.114, 0.168),
            (-0.04, 0.11, 0.162)]                       # ends INSIDE the patka band (it poked out when he leans)


def mh_skirt(pelvis):
    sk = tube('jama', pelvis, [(0.11, 0.118, 0.172), (0.0, 0.121, 0.175), (-0.08, 0.128, 0.18),
                               (-0.16, 0.152, 0.204), (-0.26, 0.182, 0.226), (-0.36, 0.206, 0.244),
                               (-0.46, 0.226, 0.254), (-0.56, 0.246, 0.27), (-0.66, 0.262, 0.282)],
              seg=56, pleats=15, amp=0.09, cap=False)
    # a wide patka, wrapped in two layers
    tube('sash', pelvis, [(0.16, 0.13, 0.184), (0.11, 0.142, 0.196), (0.05, 0.144, 0.2),
                          (-0.01, 0.143, 0.198), (-0.06, 0.142, 0.196), (-0.11, 0.144, 0.198)], pleats=15, amp=0.05)
    k1 = part('sphere', 'sash', pelvis, loc=(0.12, 0.165, 0.04), scale=(0.05, 0.05, 0.045)); k1['g'] = 'patka_knot'
    k2 = part('cone', 'sash', pelvis, loc=(0.145, 0.185, -0.015), r1=0.045, r2=0.02, depth=0.08,
              rot=(math.radians(-15), math.radians(10), 0)); k2['g'] = 'patka_knot'
    return sk, []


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
    """Everything on Maharaj's head, fitted to the measured landmarks of the real anatomical head
    (head space, before the 1.12 head scale): chin z -0.017, crown z 0.214, nose tip x 0.136 (bottom z 0.055),
    eyes centred z 0.10 / y +-0.03, ear lobes y +-0.085 z 0.055, face front at the brow x ~0.114.
    Target design: the user's portrait (art_src/refs/inspo_film/maharaj_target_portrait_34.png)."""
    head.scale = (1.12, 1.12, 1.12)          # a bigger head: a king crowned by the jire-top, not a man under a hat
    A = mh_anatomy_head(head)
    # face anchors measured from the real eyes: the pixel stamps go exactly there
    global ANCHORS
    ANCHORS = []
    bpy.context.view_layer.update()
    inv = head.matrix_world.inverted()
    eL = inv @ A['GEO-eye' + _SUF + '.L'].matrix_world.translation
    eR = inv @ A['GEO-eye' + _SUF + '.R'].matrix_world.translation
    mid = (eL + eR) / 2
    for name, loc in (('eyeL', eL + Vector((0.012, 0, 0))), ('eyeR', eR + Vector((0.012, 0, 0))),
                      ('browL', eL + Vector((0.016, 0.002, 0.026))), ('browR', eR + Vector((0.016, -0.002, 0.026))),
                      ('tilak', mid + Vector((0.026, 0, 0.044))), ('lip', mid + Vector((0.034, 0, -0.07)))):
        a = joint(name, head, tuple(loc)); ANCHORS.append(a)

    def hair(loc, sc, rot=(0, 0, 0)):
        o = part('sphere', 'hair', head, loc=loc, scale=sc, rot=rot); o['g'] = 'hair'; return o

    # --- hair: a cap over the back and sides (never bald at the temples), sideburns, curls to the shoulders
    hair((-0.012, 0, 0.125), (0.09, 0.086, 0.1))
    for y in (1, -1):
        hair((0.026, 0.078 * y, 0.065), (0.014, 0.008, 0.04))                        # sideburn, close to the ear
        hair((-0.035, 0.08 * y, 0.03), (0.034, 0.024, 0.07))                         # curls behind the ear
        hair((-0.06, 0.055 * y, -0.03), (0.045, 0.04, 0.08))                         # falling to the shoulders
    hair((-0.075, 0, -0.035), (0.045, 0.065, 0.085))
    # --- beard: full, dark, trimmed to the jaw and chin; the cheeks above the beard line stay bare
    b1 = part('sphere', 'hair', head, loc=(0.056, 0, 0.01), scale=(0.058, 0.066, 0.04)); b1['g'] = 'beard'
    b2 = part('sphere', 'hair', head, loc=(0.09, 0, -0.022), scale=(0.026, 0.04, 0.028)); b2['g'] = 'beard'
    # --- moustache: under the nose, dipping to the mouth corners, the tips curling up and out
    m0 = part('sphere', 'hair', head, loc=(0.128, 0, 0.046), scale=(0.011, 0.026, 0.008)); m0['g'] = 'moustache'
    for y in (1, -1):
        m = part('sphere', 'hair', head, loc=(0.12, 0.034 * y, 0.04), scale=(0.01, 0.022, 0.0075),
                 rot=(math.radians(-14 * y), 0, 0)); m['g'] = 'moustache'
        t = part('cone', 'hair', head, loc=(0.108, 0.058 * y, 0.05), r1=0.0055, r2=0.0, depth=0.024,
                 rot=(math.radians(-38 * y), 0, 0)); t['g'] = 'moustache'
    # --- gold hoop earrings from the real lobes, with a pearl drop
    for y in (1, -1):
        h = part('torus', 'boss', head, loc=(0.012, 0.09 * y, 0.04), R=0.013, r=0.0034,
                 rot=(math.radians(90), 0, 0)); h['g'] = 'jewel'
        p = part('sphere', 'pearl', head, loc=(0.012, 0.092 * y, 0.026), scale=(0.007, 0.007, 0.008)); p['g'] = 'jewel'

    # --- THE JIRE-TOP, from the portrait: compact and rounded, wrapped in alternating red and orange bands
    # with gold zari stripes; a gold fan on the top; a gold tassel with a pearl strand on the left side.
    jt = joint('jiretop', head, (-0.004, 0, 0.0))
    jt.rotation_euler = (0, math.radians(-8), 0)
    part('sphere', 'pheta', jt, loc=(-0.008, 0, 0.205), scale=(0.112, 0.098, 0.088))       # the crown under the wraps
    for i, (z, R, ty, tx) in enumerate([(0.152, 0.104, -8, 4), (0.178, 0.108, 10, -5), (0.204, 0.104, -9, 5),
                                        (0.228, 0.094, 8, -4), (0.25, 0.078, -6, 3)]):
        w = part('torus', 'pagdi_red' if i % 2 == 0 else 'pheta', jt, loc=(-0.004 * i, 0, z), R=R, r=0.021,
                 rot=(math.radians(tx), math.radians(ty), 0), scale=(1.0, 0.92, 1.0))
        w['soft'] = 1
    part('sphere', 'pagdi_red', jt, loc=(-0.02, 0, 0.268), scale=(0.07, 0.062, 0.03))      # the top
    for k in range(5):                                                            # a splayed gold fan (turra)
        f = part('cone', 'boss', jt, loc=(0.025, 0.02 + 0.006 * (k - 2), 0.292), r1=0.004, r2=0.011, depth=0.045,
                 rot=(math.radians(-22 * (k - 2)), math.radians(15), 0)); f['g'] = 'jewel'
    kn = part('sphere', 'boss', jt, loc=(0.025, 0.02, 0.272), scale=(0.014, 0.014, 0.012)); kn['g'] = 'jewel'
    cord = part('cyl', 'boss', jt, loc=(-0.005, 0.104, 0.2), r=0.0055, depth=0.1); cord['g'] = 'tassel'
    tb = part('cone', 'boss', jt, loc=(-0.005, 0.106, 0.14), r1=0.016, r2=0.006, depth=0.03); tb['g'] = 'tassel'
    for k in range(8):
        pe = part('sphere', 'pearl', jt, loc=(0.012, 0.106, 0.235 - 0.013 * k), scale=(0.0055, 0.0055, 0.0055))
        pe['g'] = 'tassel'


def mala(chest, z_bottom, width, bead_r, mat, n, sun=False, front_x=0.222):
    """One necklace strand: beads on a U from the back of the neck down the chest."""
    for k in range(n + 1):
        t = k / n
        y = 0.09 * width * math.cos(math.pi * t)
        s = math.sin(math.pi * t)
        z = 0.405 - (0.405 - z_bottom) * s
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
    mala(chest, 0.3, 0.85, 0.0105, 'pearl', 22)
    mala(chest, 0.24, 0.92, 0.008, 'boss', 30)
    mala(chest, 0.17, 1.0, 0.0095, 'pearl', 26)
    mala(chest, 0.1, 1.05, 0.008, 'boss', 34, sun=True)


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
    sc = part('cube', 'shela', pelvis, loc=(-0.07, y + 0.13, -0.24), scale=(0.026, 0.02, 0.66),
              rot=(math.radians(24), math.radians(38), 0)); sc['g'] = 'sword'      # clear of the flared jama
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
    ys = [0.118 + 0.1 * j / 6 for j in range(7)]                               # shoulder top / outer chest, outside the malas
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
    me.materials.append(ID_MATS['shela']); ob['mat'] = 'shela'; ob['g'] = 'shela'; ob['border'] = 1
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
    """The portrait's stance: weight on the left leg, the right foot up on a stone, the right hand resting on
    the raised knee, the left hand on the sword hilt, chest open, head turned to the horizon on his left."""
    global ROCK
    from mathutils import Vector, Matrix
    legs['L'][0].rotation_euler = (deg(-3), deg(2), 0)                # standing leg, straight, a little out
    legs['L'][1].rotation_euler = (0, deg(3), 0)
    chest.rotation_euler = (0, deg(-2), deg(-6))                        # UPRIGHT, chest open (he read as bent over)
    pelvis.rotation_euler = (0, deg(1), 0)
    head.rotation_euler = (0, deg(-6), deg(16))                         # chin level, eyes on the horizon to his left
    plant()
    bpy.context.view_layer.update()
    ground = 0.0
    R = root.matrix_world.translation
    # the right foot up on a stone ~40 cm high, a stride forward and a little out
    ank = Vector((R.x + 0.36, R.y - 0.3, ground + 0.45 + 0.06))            # a ~45 cm step, forward and OUT: the knee is beside the waist, not in front
    ik_leg('R', ank, Vector((R.x + 1.0, R.y - 0.7, R.z + 0.6)))
    an = legs['R'][2]
    an.rotation_euler = (an.parent.matrix_world.to_quaternion().inverted() @ Matrix.Identity(3).to_quaternion()).to_euler('XYZ')
    plant()
    bpy.context.view_layer.update()
    P = pelvis.matrix_world
    hilt = HILT.matrix_world.translation
    ik_arm('L', hilt + Vector((0.0, 0.0, 0.03)), P @ Vector((-0.25, 0.55, 0.25)))
    curl_fingers('L', 80, 35)                                         # gripping the hilt
    curl_fingers('R', 4, 4)                                           # flat, resting on the knee
    knee = legs['R'][1].matrix_world.translation
    ik_arm('R', knee + Vector((0.0, 0.0, 0.2)), P @ Vector((-0.1, -0.7, 0.2)))   # hovering; set on the cloth after the sim
    # the stone under the right foot
    bpy.context.view_layer.update()
    foot = legs['R'][2].matrix_world.translation
    import random
    rnd = random.Random(7)
    top = foot.z - 0.06
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
    ROCK = bpy.context.active_object
    for v in ROCK.data.vertices:                   # a rough basalt block: jittered, flat-topped, flat-bottomed
        v.co.x *= 0.3 + rnd.uniform(-0.03, 0.03); v.co.y *= 0.26 + rnd.uniform(-0.03, 0.03)
        v.co.z = min(max(v.co.z * 0.6, -0.5), 0.42) + rnd.uniform(-0.02, 0.02)
    ROCK.scale = (1.0, 1.0, top / 0.92); ROCK.location = (foot.x + 0.05, foot.y, top * 0.5)
    for f in ROCK.data.polygons:
        f.use_smooth = False
    ROCK.data.materials.append(ID_MATS['stone']); ROCK['mat'] = 'stone'; ROCK['g'] = 'rock'
    ROCK.rotation_euler = (0, 0, deg(8))
    ROCK['grp'] = 60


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


# ---------------------------------------------------------------- real anatomy (CC0 base mesh)
# Blender Studio Human Base Meshes (CC0): the segmented "male_primitive_realistic" figure. Its head (with
# eyes, eyelids, ears, nose) and hands (palm, four fingers, thumb) replace the sphere-built ones.
# The base figure faces -Y; ours faces +X, so every piece is rotated +90 deg about Z when it is placed.
HBM = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'refs', 'basemesh_dl', 'x',
                   'human-base-meshes-bundle-v1.4.1', 'human_base_meshes_bundle.blend')
_SUF = '_male_primitive_realistic'
_LOADED = {}


def _load(names):
    want = [n for n in names if n not in _LOADED]
    if want:
        with bpy.data.libraries.load(HBM, link=False) as (src, dst):
            dst.objects = [n for n in src.objects if n in want]
        for o in dst.objects:
            if o is None:
                continue
            scene.collection.objects.link(o)
            _LOADED[o.name] = o
        bpy.context.view_layer.update()            # world matrices of freshly appended objects
    return [_LOADED[n] for n in names]


def _place(objs, joint_, anchor, local):
    """Re-parent base-mesh pieces to one of our joints. `anchor` (base world) maps to `local` (joint space)."""
    from mathutils import Matrix, Vector
    bpy.context.view_layer.update()
    Rz = Matrix.Rotation(math.radians(90), 4, 'Z')
    base = {o: o.matrix_world.copy() for o in objs}
    for o in objs:
        o.parent = None
    for o in objs:
        o.parent = joint_
        o.matrix_parent_inverse.identity()
        o.matrix_world = joint_.matrix_world @ local @ Rz @ Matrix.Translation(-Vector(anchor)) @ base[o]
        for m in [m for m in o.modifiers if m.type == 'MULTIRES']:
            o.modifiers.remove(m)


def _skin(o, mat, g):
    o.data = o.data.copy()
    o.data.materials.clear(); o.data.materials.append(ID_MATS[mat])
    o['mat'] = mat; o['g'] = g


def mh_anatomy_head(head):
    from mathutils import Matrix
    names = ['GEO-head' + _SUF, 'GEO-nose' + _SUF, 'GEO-nose_bridge' + _SUF] + \
            [p + _SUF + '.' + s for p in ('GEO-eye', 'GEO-eyelid_upper', 'GEO-eyelid_lower', 'GEO-ear') for s in 'LR']
    objs = _load(names)
    hd = _LOADED['GEO-head' + _SUF]
    anchor = hd.matrix_world.translation.copy()
    _place(objs, head, anchor, Matrix.Translation((0.012, 0, 0.03)))
    for o in objs:
        _skin(o, 'pearl' if o.name.startswith('GEO-eye' + _SUF) else 'skin', 'head')
    return {o.name: o for o in objs}


def mh_anatomy_hand(wr, side):
    from mathutils import Matrix, Vector
    S = side
    names = ['GEO-hand' + _SUF + '.' + S] + ['GEO-finger_%s%s.%s' % (f, _SUF, S) for f in ('index', 'middle', 'ring', 'pinky')] + \
            ['GEO-thumb' + _SUF + '.' + S]
    objs = _load(names)
    hand = objs[0]
    lower = bpy.data.objects.get('GEO-arm_lower' + _SUF + '.' + S)
    hand_o = hand.matrix_world.translation.copy()
    # the base arm hangs in an A-pose: rotate the hand so the base forearm axis becomes our -Z
    if lower is None:
        with bpy.data.libraries.load(HBM, link=False) as (src, dst):
            dst.objects = ['GEO-arm_lower' + _SUF + '.' + S]
        lower = dst.objects[0]
        scene.collection.objects.link(lower); bpy.context.view_layer.update()
        lower_tmp = lower
    fdir = (hand_o - lower.matrix_world.translation).normalized()
    Rz = Matrix.Rotation(math.radians(90), 4, 'Z')
    fdir_ours = (Rz.to_3x3() @ fdir).normalized()
    align = fdir_ours.rotation_difference(Vector((0, 0, -1))).to_matrix().to_4x4()
    _place(objs, wr, hand_o, align)
    if 'lower_tmp' in locals():
        bpy.data.objects.remove(lower_tmp)
    for o in objs:
        _skin(o, 'skin', 'hand' + S)
        if 'finger' in o.name or 'thumb' in o.name:
            o['soft'] = 1
    HANDS[S] = objs
    return objs


HANDS = {}


def curl_fingers(side, deg_fingers, deg_thumb):
    """Curl the fingers toward the palm about their knuckles (the wrist frame; fingers hang along -Z
    at rest, and the palm faces the body), so the hand grips (hilt) or rests (knee)."""
    from mathutils import Matrix
    sgn = -1 if side == 'L' else 1
    for o in HANDS.get(side, []):
        a = deg_thumb if 'thumb' in o.name else (deg_fingers if 'finger' in o.name else 0)
        if not a:
            continue
        m = o.matrix_basis.copy(); loc = m.translation.copy()
        o.matrix_basis = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(a * sgn), 4, 'X') @ Matrix.Translation(-loc) @ m


def mh_shela_arm(el):
    """The shela's fall over the left forearm (portrait): it lies OVER the top of the forearm and falls down
    its outer side. Built in the elbow's frame: at rest the forearm hangs along -Z; once the arm swings
    forward into the pose, the elbow's -X side faces up, so the cloth starts on -X and wraps to the outer
    side (+Y), then hangs. Pinned where it lies on the arm; the rest is simulated."""
    global SHELA_ARM
    rows = []                                   # (x, y) around the forearm, then straight down the outer side
    for k in range(6):                          # over the top: from -X round to +Y (radius just outside the sleeve)
        t = k / 5 * math.pi / 2
        rows.append((-0.078 * math.cos(t), 0.078 * math.sin(t), 0.0))
    for k in range(1, 12):                      # the fall, beyond the sleeve on the outer side
        rows.append((0.0, 0.078 + 0.04 * k, 0.0))
    zs = [-0.06 - 0.13 * j / 5 for j in range(6)]          # the cloth's width runs along the forearm
    me = bpy.data.meshes.new('shela_arm'); bm = bmesh.new(); vs = {}
    for i, (x, y, _) in enumerate(rows):
        for j, z in enumerate(zs):
            vs[i, j] = bm.verts.new((x, y, z))
    for i in range(len(rows) - 1):
        for j in range(len(zs) - 1):
            bm.faces.new([vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]])
    bm.to_mesh(me); bm.free(); me.shade_smooth()
    r = bpy.data.objects.new('shela_arm', me); scene.collection.objects.link(r)
    r.parent = el
    me.materials.append(ID_MATS['shela']); r['mat'] = 'shela'; r['g'] = 'shela_arm'; r['border'] = 1
    vg = r.vertex_groups.new(name='pin')
    vg.add([v.index for v in me.vertices if v.co.y < 0.06], 1.0, 'REPLACE')      # the part lying on the arm
    SHELA_ARM = r
    return r


def ik_leg(side, target, pole):
    """Two-bone IK for a leg: thigh 0.44, shin 0.42 (to the ankle)."""
    sh, el, _ = arms[side]
    hp, kn, an = legs[side]
    saved = arms[side]
    arms[side] = (hp, kn, an)
    try:
        ik_arm(side, target, pole, a=0.44, b=0.42)
    finally:
        arms[side] = saved


def freeze_cloth():
    """After the simulation: bake every cloth object into a fixed mesh, so things can be placed ON the cloth."""
    dg = bpy.context.evaluated_depsgraph_get()
    for o in [o for o in scene.objects if o.type == 'MESH' and any(m.type == 'CLOTH' for m in o.modifiers)]:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        for m in [m for m in o.modifiers if m.type == 'CLOTH']:
            o.modifiers.remove(m)
        o.data = me
    bpy.context.view_layer.update()


def place_hand_on_jama():
    """Rest the right hand ON the jama over the knee: raycast down onto the (frozen) cloth, put the palm there,
    fingers forward over the knee."""
    from mathutils import Vector, Matrix
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get()
    me = SKIRT.evaluated_get(dg).to_mesh(); mw = SKIRT.matrix_world
    tree = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    SKIRT.evaluated_get(dg).to_mesh_clear()
    knee = legs['R'][1].matrix_world.translation
    hit = None
    nrm = Vector((0, 0, 1))
    for dx in (0.0, -0.03, -0.06):
        hit, n_, _, _ = tree.ray_cast(knee + Vector((dx, 0.0, 0.4)), Vector((0, 0, -1)))
        if hit is not None:
            nrm = n_ if n_.z > 0 else -n_
            break
    if hit is None:                                                        # the knee is out of the jama: rest on it
        hit = knee + Vector((0.0, 0.0, 0.075))
        print('HAND: resting directly on the knee')
    # the hand lies ALONG the cloth: its axis is 'forward' projected onto the surface at the contact point
    fwd = Vector((1.0, 0.0, 0.0)); along = (fwd - nrm * fwd.dot(nrm)).normalized()
    wrist_target = hit + nrm * 0.045 - along * 0.07                        # the palm sits on the surface
    sh, el, wr = arms['R']
    ik_arm('R', wrist_target, pelvis.matrix_world @ Vector((-0.2, -0.75, 0.25)), a=0.28, b=0.235)
    q = Vector((0, 0, -1)).rotation_difference(along)
    wr.rotation_euler = (wr.parent.matrix_world.to_quaternion().inverted() @ q).to_euler('XYZ')
    # KEY the placed arm: otherwise the render re-evaluates the animation and silently restores the old pose
    for j in (sh, el, wr):
        j.keyframe_insert('rotation_euler', frame=scene.frame_current)
    bpy.context.view_layer.update()
    print('HAND: placed on the jama at', tuple(round(v, 3) for v in hit), 'wrist now at',
          tuple(round(v, 3) for v in wr.matrix_world.translation))
