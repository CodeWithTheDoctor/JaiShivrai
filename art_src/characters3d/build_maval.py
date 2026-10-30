"""Blender (bpy) script: build a simple jointed Maval figure from primitives, pose it,
and render three raw passes per frame (material ID, camera-space normal, depth) with
no anti-aliasing. shade.py turns the passes into pixel art.

Run:  Blender -b --factory-startup -P build_maval.py -- <out_dir> <mode> [maval|maharaj]
mode: walk  (16-frame walk cycle with cloth simulation, 3/4 view)  |  turn  (8-angle turnaround, standing)
"""
import bpy, math, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, MODE = argv[0], argv[1]
CHAR = argv[2] if len(argv) > 2 else 'maval'          # maval | maharaj
MH = CHAR == 'maharaj'
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- materials (ID colours)
MATS = ['skin', 'hair', 'pheta', 'angarkha', 'sash', 'dhoti', 'shield', 'steel', 'boss',
        'jama', 'pearl', 'churi', 'tilak', 'shela', 'armor', 'flag', 'kavdi', 'pagdi_red', 'stone']
ID = {m: (i + 1) / 32.0 for i, m in enumerate(MATS)}     # red channel encodes the material
LOOK = argv[3] if len(argv) > 3 else 'darbar'          # Maharaj looks: darbar | raja | rann

# Pattern channel (green of the ID pass): 1.0 = gold zari, 0.5 = trim border, 0 = plain.
# Drawn in each object's Generated coordinates, so it sticks to the cloth as it moves.
PATTERN = {'pheta': 'stripes', 'pagdi_red': 'stripes', 'sash': 'stripes', 'jama': 'buttis_gold', 'shela': 'buttis',
           'armor': 'edges', 'churi': 'none'}


def pattern_socket(nt, kind):
    N = nt.nodes.new; L = nt.links.new
    tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sx.inputs[0])
    def math(op, a, b=None, v=None):
        m = N('ShaderNodeMath'); m.operation = op
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): m.inputs[i].default_value = x
            else: L(x, m.inputs[i])
        return m.outputs[0]
    if kind == 'stripes':                       # diagonal zari bands
        d = math('ADD', math('ADD', sx.outputs['X'], sx.outputs['Z']), math('MULTIPLY', sx.outputs['Y'], 0.6))
        f = math('FRACT', math('MULTIPLY', d, 5.5))
        return math('LESS_THAN', f, 0.3)
    if kind in ('buttis', 'buttis_gold', 'edges'):
        trim = math('LESS_THAN', sx.outputs['Z'], 0.075 if kind == 'buttis_gold' else 0.045)   # hem / cuff border
        nt_ = N('ShaderNodeAttribute'); nt_.attribute_type = 'OBJECT'; nt_.attribute_name = 'notrim'
        trim = math('MULTIPLY', trim, math('SUBTRACT', 1.0, nt_.outputs['Fac']))
        if kind == 'edges':
            e = math('MAXIMUM', math('GREATER_THAN', sx.outputs['Z'], 0.95), trim)
            return math('MULTIPLY', e, 0.5)
        ab = N('ShaderNodeAttribute'); ab.attribute_type = 'OBJECT'; ab.attribute_name = 'border'
        side_b = math('MAXIMUM', math('LESS_THAN', sx.outputs['Y'], 0.12), math('GREATER_THAN', sx.outputs['Y'], 0.88))
        side_b = math('MULTIPLY', side_b, ab.outputs['Fac'])
        vo = N('ShaderNodeTexVoronoi'); vm = N('ShaderNodeVectorMath'); vm.operation = 'SCALE'
        vm.inputs['Scale'].default_value = 4.0; L(tc.outputs['Generated'], vm.inputs[0]); L(vm.outputs[0], vo.inputs['Vector'])
        dots = math('LESS_THAN', vo.outputs['Distance'], 0.18)
        # the angarkha's diagonal wrap opening (only on objects tagged wrap=1): a trim band
        aw = N('ShaderNodeAttribute'); aw.attribute_type = 'OBJECT'; aw.attribute_name = 'wrap'
        band = math('LESS_THAN', math('ABSOLUTE', math('SUBTRACT', sx.outputs['Y'],
                    math('ADD', math('MULTIPLY', sx.outputs['Z'], 0.85), 0.05))), 0.035)
        front = math('GREATER_THAN', sx.outputs['X'], 0.5)
        wrap = math('MULTIPLY', math('MULTIPLY', band, front), aw.outputs['Fac'])
        if kind == 'buttis_gold':                  # jama: hem, cuffs and wrap edged in GOLD zari, a wide hem band
            return math('MAXIMUM', dots, math('MAXIMUM', trim, wrap))
        return math('MAXIMUM', math('MULTIPLY', dots, math('SUBTRACT', 1.0, side_b)),
                    math('MULTIPLY', math('MAXIMUM', math('MAXIMUM', trim, wrap), side_b), 0.5))
    return None


def emission_mat(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1)
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


def pass_mat(name, idv, pattern=None):
    """One material that renders every pass, switched by the scene property 'pass_mode'.
    Swapping materials instead would reset the cloth simulation."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    e_id = N('ShaderNodeEmission'); e_id.inputs[0].default_value = (idv, 0, 0, 1)
    ps = pattern_socket(nt, pattern) if pattern and pattern != 'none' else None
    if ps is not None:
        cc = N('ShaderNodeCombineColor'); cc.inputs[0].default_value = idv
        L(ps, cc.inputs[1]); L(cc.outputs[0], e_id.inputs[0])
    g = N('ShaderNodeNewGeometry')
    vt = N('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'
    vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'
    ma = N('ShaderNodeVectorMath'); ma.operation = 'MULTIPLY_ADD'
    ma.inputs[1].default_value = (0.5, 0.5, 0.5); ma.inputs[2].default_value = (0.5, 0.5, 0.5)
    e_n = N('ShaderNodeEmission')
    L(g.outputs['Normal'], vt.inputs[0]); L(vt.outputs[0], ma.inputs[0]); L(ma.outputs[0], e_n.inputs[0])
    cd = N('ShaderNodeCameraData'); mr = N('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 2.0; mr.inputs['From Max'].default_value = 6.0
    e_d = N('ShaderNodeEmission')
    L(cd.outputs['View Distance'], mr.inputs['Value']); L(mr.outputs['Result'], e_d.inputs[0])
    dif = N('ShaderNodeBsdfDiffuse'); dif.inputs[0].default_value = (1, 1, 1, 1)
    at = N('ShaderNodeAttribute'); at.attribute_type = 'VIEW_LAYER'; at.attribute_name = 'pass_mode'
    ag = N('ShaderNodeAttribute'); ag.attribute_type = 'OBJECT'; ag.attribute_name = 'grp'
    gm = N('ShaderNodeMath'); gm.operation = 'DIVIDE'; gm.inputs[1].default_value = 64.0
    e_g = N('ShaderNodeEmission'); L(ag.outputs['Fac'], gm.inputs[0]); L(gm.outputs[0], e_g.inputs[0])
    cur = e_id.outputs[0]
    for thr, sh in ((0.5, e_n), (1.5, e_d), (2.5, dif), (3.5, e_g)):
        gt = N('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = thr
        L(at.outputs['Fac'], gt.inputs[0])
        mx = N('ShaderNodeMixShader'); L(gt.outputs[0], mx.inputs[0])
        L(cur, mx.inputs[1]); L(sh.outputs[0], mx.inputs[2]); cur = mx.outputs[0]
    o = N('ShaderNodeOutputMaterial'); L(cur, o.inputs[0])
    return m


ID_MATS = {k: pass_mat('id_' + k, v, PATTERN.get(k) if MH else None) for k, v in ID.items()}
scene['pass_mode'] = 0

# normal pass material: camera-space normal * 0.5 + 0.5
NM = bpy.data.materials.new('normal'); NM.use_nodes = True
nt = NM.node_tree; nt.nodes.clear()
g = nt.nodes.new('ShaderNodeNewGeometry')
vt = nt.nodes.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'
vt.convert_from = 'WORLD'; vt.convert_to = 'CAMERA'
ma = nt.nodes.new('ShaderNodeVectorMath'); ma.operation = 'MULTIPLY_ADD'
ma.inputs[1].default_value = (0.5, 0.5, 0.5); ma.inputs[2].default_value = (0.5, 0.5, 0.5)
e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(g.outputs['Normal'], vt.inputs[0]); nt.links.new(vt.outputs[0], ma.inputs[0])
nt.links.new(ma.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])

# depth pass material: camera distance mapped to 0..1 over 2..6 m
DM = bpy.data.materials.new('depth'); DM.use_nodes = True
nt = DM.node_tree; nt.nodes.clear()
cd = nt.nodes.new('ShaderNodeCameraData')
mr = nt.nodes.new('ShaderNodeMapRange')
mr.inputs['From Min'].default_value = 2.0; mr.inputs['From Max'].default_value = 6.0
e = nt.nodes.new('ShaderNodeEmission'); o = nt.nodes.new('ShaderNodeOutputMaterial')
nt.links.new(cd.outputs['View Distance'], mr.inputs['Value'])
nt.links.new(mr.outputs['Result'], e.inputs[0]); nt.links.new(e.outputs[0], o.inputs[0])

# ---------------------------------------------------------------- helpers
def joint(name, parent, loc):
    j = bpy.data.objects.new(name, None)
    scene.collection.objects.link(j)
    j.parent = parent
    j.location = loc
    j.rotation_mode = 'XYZ'
    return j


def part(kind, mat, parent, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), **kw):
    if kind == 'sphere':
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=1)
    elif kind == 'cone':          # kw: r1 (bottom), r2 (top), depth
        bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=kw['r1'], radius2=kw['r2'],
                                        depth=kw['depth'])
    elif kind == 'cyl':
        bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=kw['r'], depth=kw['depth'])
    elif kind == 'torus':
        bpy.ops.mesh.primitive_torus_add(major_radius=kw['R'], minor_radius=kw['r'],
                                         major_segments=24, minor_segments=8)
    elif kind == 'cube':
        bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.scale = scale
    ob.rotation_euler = rot
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    ob.location = loc
    ob.parent = parent
    ob.data.materials.append(ID_MATS[mat])
    ob['mat'] = mat
    bpy.ops.object.shade_smooth()
    return ob


def tube(mat, parent, rings, seg=28, pleats=0, amp=0.0, loc=(0, 0, 0), cap=True):
    """A lofted body/cloth shape. rings: (z, rx front-back, ry side[, cx forward shift]).
    pleats/amp add fold ridges that grow toward the last ring (the hem)."""
    import bmesh
    me = bpy.data.meshes.new('tube'); bm = bmesh.new(); vr = []
    for i, ring in enumerate(rings):
        z, rx, ry = ring[:3]; cx = ring[3] if len(ring) > 3 else 0.0
        t = i / (len(rings) - 1)
        row = []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            f = 1 + (amp * t * math.sin(pleats * a + 1.3 * math.sin(3 * a + i)) if pleats else 0)
            row.append(bm.verts.new((cx + rx * f * math.cos(a), ry * f * math.sin(a), z)))
        vr.append(row)
    for r0, r1 in zip(vr, vr[1:]):
        for k in range(seg):
            bm.faces.new((r0[k], r0[(k + 1) % seg], r1[(k + 1) % seg], r1[k]))
    if cap:
        bm.faces.new(vr[0]); bm.faces.new(list(reversed(vr[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free()
    me.shade_smooth()
    ob = bpy.data.objects.new('tube', me); scene.collection.objects.link(ob)
    ob.parent = parent; ob.location = loc
    me.materials.append(ID_MATS[mat]); ob['mat'] = mat
    return ob


def limb(mat, parent, length, r_top, r_bot):
    """A tapered segment hanging down from its joint (joint at the top)."""
    return part('cone', mat, parent, loc=(0, 0, -length / 2), r1=r_bot, r2=r_top, depth=length)


if MH:
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maharaj.py')).read())

# ---------------------------------------------------------------- the figure (faces +X, Z up)
# ~1.68 m, about 7.3 heads. Lean, wiry Maval build.
root = joint('root', None, (0, 0, 0.98))
pelvis = joint('pelvis', root, (0, 0, 0))
chest = joint('chest', pelvis, (0, 0, 0.12))
neck = joint('neck', chest, (0.015, 0, 0.365))
head = joint('head', neck, (0.0, 0, 0.08))

COAT = 'jama' if MH else 'angarkha'
# torso: angarkha over a lean V-shaped chest; skirt flares with folds to the upper thigh
TORSO = tube(COAT, chest, MH_TORSO if MH else [(0.42, 0.05, 0.075, 0.01), (0.395, 0.085, 0.16, 0.01), (0.34, 0.105, 0.185, 0.012),
                         (0.24, 0.112, 0.168, 0.015), (0.12, 0.097, 0.146, 0.008), (0.0, 0.09, 0.136),
                         (-0.12, 0.09, 0.136)])
if MH:
    TORSO['wrap'] = 1
    TORSO['notrim'] = 1
    SKIRT, SASH_ENDS = mh_skirt(pelvis)
else:
    SKIRT = tube('angarkha', pelvis, [(0.11, 0.092, 0.138), (0.05, 0.098, 0.146), (-0.01, 0.106, 0.154),
                                      (-0.06, 0.117, 0.163), (-0.11, 0.132, 0.174), (-0.16, 0.152, 0.186),
                                      (-0.21, 0.172, 0.2), (-0.26, 0.192, 0.212)],
                 seg=40, pleats=9, amp=0.05, cap=False)
    tube('sash', pelvis, [(0.085, 0.098, 0.146), (0.05, 0.104, 0.153), (0.015, 0.1, 0.149)], pleats=11, amp=0.04)
    SASH_END = tube('sash', pelvis, [(0.02, 0.018, 0.03), (-0.05, 0.017, 0.034), (-0.1, 0.016, 0.038),
                                     (-0.15, 0.015, 0.042), (-0.2, 0.014, 0.045)],
                    pleats=4, amp=0.3, loc=(0.075, 0.075, 0), seg=16, cap=False)        # sash end
    tube('dhoti', pelvis, [(-0.25, 0.02, 0.045), (-0.35, 0.025, 0.06), (-0.47, 0.03, 0.075)],
         pleats=5, amp=0.3, loc=(0.06, 0, 0))                                               # front pleats (kaccha)
    SASH_ENDS = [SASH_END]
NK = 1.3 if MH else 1.0                                  # a warrior's neck
tube('skin', neck, [(0.1, 0.045 * NK, 0.048 * NK), (0.0, 0.05 * NK, 0.055 * NK), (-0.04, 0.055 * NK, 0.06 * NK)])

# head: skull, jaw, nose, ears, eyes, brows, thick moustache, pheta with wraps and tail
if MH:      # Maharaj: a real anatomical head from the CC0 base mesh (maharaj.py, mh_anatomy_head)
    pass
else:
    part('sphere', 'skin', head, loc=(0.0, 0, 0.11), scale=(0.095, 0.082, 0.115))
    part('sphere', 'skin', head, loc=(0.045, 0, 0.055), scale=(0.055, 0.068, 0.06))        # jaw
if not MH:
    part('cone', 'skin', head, loc=(0.1, 0, 0.095), r1=0.024, r2=0.006, depth=0.05,
         rot=(0, math.radians(100), 0))                                                    # nose
    for y in (0.08, -0.08):
        part('sphere', 'skin', head, loc=(0.0, y, 0.10), scale=(0.016, 0.014, 0.026))      # ears
for y in ((0.033, -0.033) if not MH else ()):
    part('sphere', 'hair', head, loc=(0.086, y, 0.118), scale=(0.008, 0.011, 0.008))   # eyes
    part('sphere', 'hair', head, loc=(0.088, y, 0.145), scale=(0.01, 0.027, 0.007))    # brows
if MH:
    mh_head(head)
    mh_jewels(chest)
else:
    part('sphere', 'hair', head, loc=(0.093, 0, 0.066), scale=(0.022, 0.062, 0.014))       # moustache
    for y in (0.05, -0.05):
        part('sphere', 'hair', head, loc=(0.085, y, 0.06), scale=(0.016, 0.022, 0.012),
             rot=(math.radians(25 if y > 0 else -25), 0, 0))                               # curled ends
    part('sphere', 'hair', head, loc=(-0.03, 0, 0.13), scale=(0.08, 0.084, 0.09))          # back hair
    part('sphere', 'pheta', head, loc=(-0.005, 0, 0.20), scale=(0.11, 0.1, 0.085))
    for i, (z, rr) in enumerate([(0.165, 0.103), (0.195, 0.106), (0.225, 0.096)]):
        w = part('torus', 'pheta', head, loc=(0.008 * i, 0, z), R=rr, r=0.022,
                 rot=(0, math.radians(-8 + 6 * i), 0))
        w['soft'] = 1                       # wrap bands: a soft line (shadow tone), not a hard outline
    part('cube', 'pheta', head, loc=(-0.11, 0, 0.06), scale=(0.02, 0.05, 0.16),
         rot=(0, math.radians(-12), 0))                                                    # shemla tail

# arms: deltoid cap, loose bell sleeve to the elbow, muscled forearm, flat relaxed hand
arms = {}
AW = 1.3 if MH else 1.0                                   # arm thickness (Maharaj: a warrior's arms)
AY = 0.205 if MH else 0.168                              # shoulder width
for side, y in (('L', AY), ('R', -AY)):
    sgn = 1 if side == 'L' else -1
    sh = joint('shoulder_' + side, chest, (0, y, 0.345))
    part('sphere', COAT, sh, loc=(0, 0.005 * sgn, -0.01), scale=(0.058 * AW, 0.055 * AW, 0.06 * AW))
    tube(COAT, sh, [(z, rx * AW, ry * AW) for z, rx, ry in [(0.0, 0.052, 0.05), (-0.1, 0.05, 0.046), (-0.2, 0.054, 0.05),
                          (-0.27, 0.064, 0.058), (-0.29, 0.066, 0.06)]], pleats=4, amp=0.12)
    UPPER = [o for o in sh.children if o.type == 'MESH' and o['mat'] == COAT]
    el = joint('elbow_' + side, sh, (0, 0, -0.28))
    if MH:
        for o in UPPER:
            o['notrim'] = 1
        part('sphere', COAT, el, loc=(0, 0, 0.0), scale=(0.066, 0.064, 0.066))            # rounded elbow
        mh_forearm(el)
    else:
        tube('skin', el, [(0.0, 0.036, 0.034), (-0.05, 0.042, 0.037), (-0.12, 0.036, 0.032),
                          (-0.2, 0.026, 0.024), (-0.235, 0.024, 0.022)])
    wr = joint('wrist_' + side, el, (0, 0, -0.235))
    if MH:
        mh_anatomy_hand(wr, side)
    else:
        part('sphere', 'skin', wr, loc=(0.004, 0, -0.045), scale=(0.034, 0.016, 0.052))    # palm+fingers
        part('sphere', 'skin', wr, loc=(0.028, 0.01 * sgn, -0.028), scale=(0.011, 0.011, 0.028),
             rot=(0, math.radians(-20), 0))                                                # thumb
    arms[side] = (sh, el, wr)

# legs: dhoti (baggy, folded, just past the knee) + bare calves and feet
legs, feet = {}, []
HY = 0.1 if MH else 0.085                                 # hip width
for side, y in (('L', HY), ('R', -HY)):
    hp = joint('hip_' + side, pelvis, (0, y, -0.06))
    if MH:
        kn, an = mh_leg(side, hp, feet)
    else:
        tube('dhoti', hp, [(-0.17, 0.084, 0.084), (-0.23, 0.104, 0.1), (-0.36, 0.094, 0.09), (-0.49, 0.078, 0.075),
                           (-0.52, 0.07, 0.068)], pleats=7, amp=0.11)
        kn = joint('knee_' + side, hp, (0, 0, -0.44))
        tube('skin', kn, [(0.0, 0.052, 0.05), (-0.09, 0.06, 0.052, -0.01), (-0.22, 0.044, 0.042),
                          (-0.37, 0.03, 0.03), (-0.42, 0.03, 0.03)])
        an = joint('ankle_' + side, kn, (0, 0, -0.42))
        feet.append(part('sphere', 'skin', an, loc=(0.06, 0, -0.03), scale=(0.115, 0.042, 0.032)))
        feet.append(part('sphere', 'skin', an, loc=(-0.01, 0, -0.03), scale=(0.04, 0.035, 0.035)))  # heel
    legs[side] = (hp, kn, an)

# round dhal (shield) on the back; talwar at the left hip, hilt forward, tip down-back
# domed leather face, brass rim ring, four brass bosses: what makes a dhal read as a dhal
if not MH:
    part('sphere', 'shield', chest, loc=(-0.125, 0, 0.17), scale=(0.045, 0.2, 0.2))
    part('torus', 'boss', chest, loc=(-0.13, 0, 0.17), R=0.195, r=0.014, rot=(0, math.radians(90), 0))
    for dy, dz in ((0.06, 0.06), (-0.06, 0.06), (0.06, -0.06), (-0.06, -0.06)):
        part('sphere', 'boss', chest, loc=(-0.163, dy, 0.17 + dz), scale=(0.024, 0.024, 0.024))
FLAG = None
if MH:
    mh_sword(pelvis)
    if LOOK == 'darbar':
        mh_shela(chest)
        mh_shela_arm(arms['L'][1])
    if LOOK == 'rann':
        mh_armor(chest)
        FLAG = mh_flag(pelvis)
else:
    part('cube', 'steel', pelvis, loc=(-0.06, 0.15, -0.22), scale=(0.022, 0.018, 0.62),
         rot=(0, math.radians(35), 0))                                                 # scabbard
    part('cube', 'boss', pelvis, loc=(0.16, 0.15, 0.05), scale=(0.025, 0.025, 0.1),
         rot=(0, math.radians(35), 0))                                                 # hilt


# ---------------------------------------------------------------- part groups (for inner outlines)
# A line is drawn where one group overlaps another. Facial features share the head's group so the
# face stays clean; the pheta is its own group so the hat/skin border gets a line.
def group_of(o):
    if o.get('g'):
        return o['g']
    p = o.parent.name if o.parent else ''
    m = o['mat']
    if o.get('soft'):
        return 'soft_%s_%d_%d' % (p, round(o.location.z * 1000), round(o.location.y * 1000))
    if p in ('head', 'neck'):
        return 'pheta' if m == 'pheta' else 'head'
    if p in ('chest', 'pelvis'):
        if m in ('angarkha', 'jama'): return 'torso'
        if m in ('shield', 'boss') and p == 'chest': return 'shield'
        if m in ('steel', 'boss'): return 'sword'
        if m == 'skin': return 'head'
        return m                                           # sash, dhoti pleats
    for j in ('shoulder', 'elbow', 'wrist', 'hip', 'knee', 'ankle'):
        if p.startswith(j):
            side = p[-1]
            seg = {'shoulder': 'upperarm', 'elbow': 'forearm', 'wrist': 'forearm',
                   'hip': 'thigh', 'knee': 'shin', 'ankle': 'shin'}[j]
            return seg + side
    return 'misc'


GROUPS = {}
for o in [o for o in scene.objects if o.type == 'MESH']:
    o['grp'] = GROUPS.setdefault(group_of(o), len(GROUPS) + 1)
import json
with open(os.path.join(OUT, 'groups.json'), 'w') as fh:     # shade.py: which groups get soft lines
    json.dump({'soft': [v for k, v in GROUPS.items() if k.startswith('soft_')]}, fh)


# ---------------------------------------------------------------- poses
def deg(a): return math.radians(a)

# Normal walking, sagittal joint angles vs % of the gait cycle (0 = heel strike), after the
# standard clinical curves (Winter / Perry): hip flexion +, knee flexion +, ankle dorsiflexion +.
HIP = [(0, 30), (10, 28), (30, 12), (50, -8), (62, -2), (75, 20), (88, 32), (100, 30)]
KNEE = [(0, 5), (15, 18), (40, 4), (50, 8), (62, 40), (72, 60), (85, 35), (95, 6), (100, 5)]
ANKLE = [(0, 0), (8, -6), (30, 5), (45, 10), (55, 2), (62, -18), (72, -5), (85, 2), (100, 0)]


def curve(keys, pct):
    """periodic Catmull-Rom through (percent, value) keys"""
    pct %= 100
    xs = [k[0] for k in keys[:-1]]; vs = [k[1] for k in keys[:-1]]; n = len(xs)
    i = max(j for j in range(n) if xs[j] <= pct)
    x0, x1 = xs[i], xs[(i + 1) % n] + (100 if i + 1 >= n else 0)
    t = (pct - x0) / (x1 - x0)
    p0, p1, p2, p3 = vs[(i - 1) % n], vs[i], vs[(i + 1) % n], vs[(i + 2) % n]
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                  + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)


def leg_pose(pct, amp=0.85):
    hip = curve(HIP, pct) - 10                      # thigh angle vs vertical (pelvis tilts ~10 deg)
    thigh = -amp * hip                              # rig: negative = forward
    knee = amp * curve(KNEE, pct)
    ankle = -curve(ANKLE, pct)                      # rig: negative = toes up
    return thigh, knee, ankle


def set_walk(f, n=16, root_z=None):
    pct = 100.0 * f / n
    sw = {}
    for side, off in (('L', 0.0), ('R', 50.0)):
        t, k, a = leg_pose(pct + off)
        legs[side][0].rotation_euler = (0, deg(t), 0)
        legs[side][1].rotation_euler = (0, deg(k), 0)
        legs[side][2].rotation_euler = (0, deg(a), 0)
    for side, off in (('L', 50.0), ('R', 0.0)):    # each arm swings with the OPPOSITE leg
        lag = 7.0                                  # the arm trails the body (follow-through)
        h = curve(HIP, pct + off - lag) - 12       # -20..+20, forward when the opposite leg is
        fwd = max(-24 + (h + 20) / 40.0 * 38, 0) / 14.0
        sh, el, wr = arms[side]
        sgn = 1 if side == 'L' else -1
        # real arm swing: ~15 deg forward, ~25 deg back (Hip curve -8..32 mapped onto -24..+14)
        shoulder = -24 + (h + 20) / 40.0 * 38
        sh.rotation_euler = (deg(12 * sgn), deg(-shoulder), 0)
        el.rotation_euler = (0, deg(-(12 + 22 * fwd)), 0)        # bends on the forward swing
        wr.rotation_euler = (0, deg(-(4 + 10 * curve(HIP, pct + off - 2 * lag) / 32)), 0)  # hand drags
        sw[side] = h
    ph = 2 * math.pi * pct / 100
    pelvis.rotation_euler = (deg(-3 * math.sin(ph)), 0, deg(4 * math.cos(ph)))   # list + twist
    chest.rotation_euler = (deg(2 * math.sin(ph)), deg(-4), deg(-5 * math.cos(ph)))
    head.rotation_euler = (deg(-1 * math.sin(ph)), deg(3), deg(2 * math.cos(ph)))
    if root_z is None:
        plant()
    else:
        root.location.z = root_z
        bpy.context.view_layer.update()


def smooth_bob(n=16):
    """Planting each frame makes the root jump (the lowest point hops heel <-> toe).
    Plant every frame once, then keep only the step-rate harmonics: one smooth rise and fall per step."""
    raw = []
    for f in range(n):
        set_walk(f, n)
        raw.append(root.location.z)
    import cmath
    out = []
    for f in range(n):
        z = 0.0
        for h in (0, 2, 4):                        # mean, step frequency, its first overtone
            c = sum(raw[j] * cmath.exp(-2j * math.pi * h * j / n) for j in range(n)) / n
            z += (c * cmath.exp(2j * math.pi * h * f / n) * (1 if h == 0 else 2)).real
        out.append(z)
    return out


def plant():
    """drop the root so the lowest foot touches the ground (z = 0): the bob comes from the legs"""
    root.location.z = 0.98
    bpy.context.view_layer.update()
    lo = min((ob.matrix_world @ v.co).z for ob in feet for v in ob.data.vertices)
    root.location.z -= lo
    bpy.context.view_layer.update()


def set_stand():
    for s, sgn in (('L', 1), ('R', -1)):
        legs[s][0].rotation_euler = (deg(-3 * sgn), deg(-4 if s == 'L' else 6), 0)
        legs[s][1].rotation_euler = (0, deg(4), 0)
        arms[s][0].rotation_euler = (deg(7 * sgn), deg(4), 0)
        arms[s][1].rotation_euler = (0, deg(-14), 0)
        arms[s][2].rotation_euler = (0, deg(-6), 0)
    chest.rotation_euler = (0, deg(-3), 0)
    plant()


# ---------------------------------------------------------------- camera + render settings
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
scene.collection.objects.link(cam); scene.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.3
R = 4.0


def aim(azimuth_deg, elev_deg, target=(0, 0, 0.88)):
    a, e = deg(azimuth_deg), deg(elev_deg)
    t = Vector(target)
    cam.location = t + Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) * R
    cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()


scene.render.engine = 'CYCLES'
scene.cycles.samples = 1
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 0
scene.cycles.light_sampling_threshold = 0.0
scene.render.filter_size = 0.01            # no anti-aliasing: one sample, no filter
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 336 if MH else 168
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Raw'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.image_settings.color_depth = '16'

meshes = [o for o in scene.objects if o.type == 'MESH']


DIFF = bpy.data.materials.new('diffuse'); DIFF.use_nodes = True
nt = DIFF.node_tree; nt.nodes.clear()
bs = nt.nodes.new('ShaderNodeBsdfDiffuse'); bs.inputs[0].default_value = (1, 1, 1, 1)
o = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(bs.outputs[0], o.inputs[0])
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN'))
scene.collection.objects.link(sun); sun.data.angle = 0.0; sun.data.energy = 1.0
world = bpy.data.worlds.new('w'); scene.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[1].default_value = 0.0
KEYS = {'lit': (0.62, 0.38, 0.69), 'litT': (-0.7, -0.05, 0.7)}    # camera-space light directions


def point_sun(cam_dir):
    L = (cam.matrix_world.to_3x3() @ Vector(cam_dir)).normalized()
    sun.rotation_euler = L.to_track_quat('Z', 'Y').to_euler()


def face_json(tag):
    """Project Maharaj's face anchors to the screen (pixel x, y, normalised depth, facing) and the head yaw,
    so shade.py can stamp hand-designed eyes, brows and chandrakor exactly where they land."""
    from bpy_extras.object_utils import world_to_camera_view
    import json
    bpy.context.view_layer.update()
    R = scene.render.resolution_x
    cm = cam.matrix_world.to_3x3()
    fwd_cam = (cm @ Vector((0, 0, -1))).normalized(); right_cam = (cm @ Vector((1, 0, 0))).normalized()
    hc = head.matrix_world @ Vector((0, 0, 0.11))
    hf = (head.matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()
    yaw = math.degrees(math.atan2(hf.dot(right_cam), hf.dot(-fwd_cam)))
    out = {'yaw': yaw, 'scale': head.matrix_world.to_scale()[0], 'anchors': {}}
    for a in ANCHORS:
        w = a.matrix_world.translation
        u = world_to_camera_view(scene, cam, w)
        facing = (w - hc).normalized().dot(-fwd_cam)
        out['anchors'][a.name] = [u.x * R, (1 - u.y) * R, (u.z - 2.0) / 4.0, facing]
    with open(os.path.join(OUT, f'{tag}_face.json'), 'w') as fh:
        json.dump(out, fh)


def render_passes(tag):
    if MH:
        face_json(tag)
    for mode, kind in ((0, 'id'), (1, 'nrm'), (2, 'dep'), (4, 'grp')):
        scene['pass_mode'] = mode
        if kind in KEYS:
            point_sun(KEYS[kind])
        scene.render.filepath = os.path.join(OUT, f'{tag}_{kind}.png')
        bpy.ops.render.render(write_still=True)


def add_cloth(ob, pin_above, stiff=6.0, mass=0.15):
    if 'pin' not in ob.vertex_groups:
        vg = ob.vertex_groups.new(name='pin')
        vg.add([v.index for v in ob.data.vertices if v.co.z > pin_above], 1.0, 'REPLACE')
    m = ob.modifiers.new('cloth', 'CLOTH'); c = m.settings
    c.quality = 12; c.mass = mass; c.air_damping = 0.4
    c.tension_stiffness = c.compression_stiffness = stiff; c.shear_stiffness = stiff * 0.6
    c.bending_stiffness = 0.15; c.vertex_group_mass = 'pin'
    m.collision_settings.distance_min = 0.012
    m.collision_settings.use_self_collision = False
    return m


def add_colliders():
    for o in meshes:
        if MH and str(o.get('g', '')).startswith('hand'):
            continue                 # Maharaj's hands rest on cloth (the knee) without trapping it
        if o.get('g') in ('sword', 'hilt', 'mala', 'sun', 'jewel', 'tassel', 'turra', 'kada', 'pearls', 'plume', 'knot',
                          'hair', 'beard', 'moustache', 'head') or o['mat'] == 'pagdi_red':
            continue
        if o == SKIRT or o == FLAG or (MH and o in (SHELA, globals().get('SHELA_ARM'))) or o in SASH_ENDS or o['mat'] in ('pheta', 'hair', 'boss', 'steel', 'pearl',
                                                                     'tilak', 'kavdi', 'shield'):
            continue
        o.modifiers.new('col', 'COLLISION')
        o.collision.thickness_outer = 0.02 if o.parent and o.parent.name.startswith(('elbow', 'wrist', 'shoulder')) else (0.014 if MH else 0.008)
        o.collision.damping = 0.8


if MODE == 'probe':        # measure the anatomy head's landmarks in head space (for fitting hair, beard, jewels)
    import numpy as np
    bpy.context.view_layer.update()
    inv = head.matrix_world.inverted()
    for nm, o in _LOADED.items():
        if o.type != 'MESH' or o.parent != head:
            continue
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        P = np.array([tuple(inv @ (o.matrix_world @ v.co)) for v in me.vertices])
        print('LM %-34s x[%.3f,%.3f] y[%.3f,%.3f] z[%.3f,%.3f]' % (nm.replace('_male_primitive_realistic', ''),
              P[:, 0].min(), P[:, 0].max(), P[:, 1].min(), P[:, 1].max(), P[:, 2].min(), P[:, 2].max()))
        if nm.startswith('GEO-head'):
            for zz in (-0.02, 0.0, 0.03, 0.06, 0.1, 0.14, 0.18, 0.22):
                sl = P[np.abs(P[:, 2] - zz) < 0.006]
                if len(sl):
                    print('   slice z=%.2f  x[%.3f,%.3f] y[%.3f,%.3f]' % (zz, sl[:, 0].min(), sl[:, 0].max(), sl[:, 1].min(), sl[:, 1].max()))
    print('LM neck joint (head-local)', tuple(round(v, 3) for v in inv @ neck.matrix_world.translation))
elif MODE == 'walk':
    aim(-68, 5)                  # 3/4 front view from the figure's right, slightly low
    N, CYC = 16, 3
    zs = smooth_bob(N)
    joints = [o for o in scene.objects if o.type == 'EMPTY']
    scene.render.fps = 12
    scene.frame_start, scene.frame_end = 1, N * CYC
    for F in range(1, N * CYC + 1):              # keyframe the cycle three times over
        set_walk((F - 1) % N, N, zs[(F - 1) % N])
        for j in joints:
            j.keyframe_insert('rotation_euler', frame=F)
        root.keyframe_insert('location', frame=F)
    for m in [add_cloth(SKIRT, 0.03, stiff=4.0, mass=0.1)] + [add_cloth(e, -0.01, stiff=10.0, mass=0.12) for e in SASH_ENDS]:
        m.point_cache.frame_start, m.point_cache.frame_end = 1, N * CYC
    add_colliders()
    for F in range(1, N * CYC + 1):              # step the simulation in order; render the last cycle
        scene.frame_set(F)
        if F > N * (CYC - 1):
            f = F - 1 - N * (CYC - 1)
            render_passes(f'walk{f:02d}')
elif MODE == 'hero':
    joints = [o for o in scene.objects if o.type == 'EMPTY']
    scene.render.fps = 12
    scene.frame_start, scene.frame_end = 1, 70
    # frame 1: the rest pose the cloth was built around; frames 30-70: the stance (cloth pushed aside, settles)
    for j in joints:
        j.keyframe_insert('rotation_euler', frame=1)
    root.keyframe_insert('location', frame=1)
    set_hero()
    for F in (30, 70):
        for j in joints:
            j.keyframe_insert('rotation_euler', frame=F)
        root.keyframe_insert('location', frame=F)
    cl = [add_cloth(SKIRT, -0.17 if MH else 0.03, stiff=4.0, mass=0.2 if MH else 0.1)]   # Maharaj: held at the hips, under the patka + [add_cloth(e, -0.01, stiff=10.0, mass=0.12) for e in SASH_ENDS]
    if MH and SHELA is not None:
        cl.append(add_cloth(SHELA, 0, stiff=2.5, mass=0.14))
    if MH and globals().get('SHELA_ARM') is not None:
        cl.append(add_cloth(SHELA_ARM, 0, stiff=0.9, mass=0.12))
    if FLAG is not None:
        cl.append(add_cloth(FLAG, 0, stiff=2.0, mass=0.06))
        bpy.ops.object.effector_add(type='WIND', location=(1.0, -0.2, 2.0), rotation=(0, math.radians(-90), math.radians(-10)))
        w = bpy.context.active_object; w.field.strength = 160.0; w.field.noise = 3.0; w.field.flow = 0.6
    for m in cl:
        m.point_cache.frame_start, m.point_cache.frame_end = 1, 70
    add_colliders()
    for F in range(1, 71):
        scene.frame_set(F)
    if MH:
        freeze_cloth()                         # the cloth keeps its settled shape; now place the hand ON it
        place_hand_on_jama()
    CLIP = []                                  # every cloth/body overlap, with sample world positions (review.py)
    if MH:
        from mathutils.bvhtree import BVHTree
        dg = bpy.context.evaluated_depsgraph_get()
        allm = [o for o in scene.objects if o.type == 'MESH' and not o.hide_render]
        cloth = [o for o in allm if o in (SKIRT, SHELA, globals().get('SHELA_ARM')) or o in SASH_ENDS or o is FLAG]
        geo = {}
        def world_tree(o):          # BVHTree.FromObject is in OBJECT space: build it from world-space vertices
            me = o.evaluated_get(dg).to_mesh()
            mw = o.matrix_world
            V = [mw @ v.co for v in me.vertices]; F = [tuple(p.vertices) for p in me.polygons]
            o.evaluated_get(dg).to_mesh_clear()
            geo[o] = (V, F)
            return BVHTree.FromPolygons(V, F)
        trees = {o: world_tree(o) for o in allm}
        import json
        for c in cloth:
            V, F = geo[c]
            for o in allm:
                if o is c:
                    continue
                pairs = trees[c].overlap(trees[o])
                if not pairs:
                    continue
                pts = []
                for i, _ in pairs[:: max(1, len(pairs) // 12)][:12]:
                    poly = F[i]; cen = sum((V[k] for k in poly), Vector()) / len(poly)
                    pts.append(tuple(cen))
                CLIP.append({'cloth': c.get('g') or c['mat'], 'other': o.get('g') or o['mat'],
                             'other_parent': o.parent.name if o.parent else '', 'count': len(pairs), 'points': pts})
        for e in sorted(CLIP, key=lambda e: -e['count']):
            print('CLIPTEST %-10s x %-12s %5d' % (e['cloth'], e['other'] + ':' + e['other_parent'], e['count']))
        with open(os.path.join(OUT, 'clip.json'), 'w') as fh:
            json.dump(CLIP, fh)

    def clip_project(tag):
        """Project the overlap sample points into this view (pixel x, y, normalised depth) for review.py."""
        from bpy_extras.object_utils import world_to_camera_view
        import json
        R_ = scene.render.resolution_x
        out = []
        for e in CLIP:
            for pt in e['points']:
                u = world_to_camera_view(scene, cam, Vector(pt))
                out.append({'cloth': e['cloth'], 'other': e['other'], 'x': u.x * R_, 'y': (1 - u.y) * R_,
                            'd': (u.z - 2.0) / 4.0})
        with open(os.path.join(OUT, f'{tag}_clip.json'), 'w') as fh:
            json.dump(out, fh)
    for name, az, el in (('hero', 28, 5), ('front', -10, 4), ('side', -85, 2), ('tq', -40, 4)):   # about waist level, like the portrait
        aim(az, el, target=(0, 0, 1.0))
        bpy.context.view_layer.update()
        render_passes(name)
        clip_project(name)
elif MODE == 'headcam':
    set_stand()
    bpy.context.view_layer.update()
    hc = head.matrix_world @ Vector((0.02, 0, 0.12))
    cam.data.ortho_scale = 0.62
    for name, az in (('hfront', 0), ('htq', -40), ('hside', -88)):
        aim(az, 2, target=tuple(hc))
        bpy.context.view_layer.update()
        render_passes(name)
elif MODE == 'turn':
    set_stand()
    for o in [o for o in scene.objects if o.get('g') in ('flag', 'pole')]:
        o.hide_render = True                       # no flag in the plain turnaround
    joints = [o for o in scene.objects if o.type == 'EMPTY']
    scene.render.fps = 12
    scene.frame_start, scene.frame_end = 1, 30
    for F in (1, 30):
        for j in joints:
            j.keyframe_insert('rotation_euler', frame=F)
        root.keyframe_insert('location', frame=F)
    tcl = [add_cloth(SKIRT, -0.075 if MH else 0.03, stiff=4.0, mass=0.16 if MH else 0.1)] + [add_cloth(e, -0.01, stiff=10.0, mass=0.12) for e in SASH_ENDS]
    if MH and SHELA is not None:
        tcl.append(add_cloth(SHELA, 0, stiff=2.5, mass=0.14))
    if MH and globals().get('SHELA_ARM') is not None:
        tcl.append(add_cloth(SHELA_ARM, 0, stiff=0.9, mass=0.12))
    for m in tcl:
        m.point_cache.frame_start, m.point_cache.frame_end = 1, 30
    add_colliders()
    for F in range(1, 31):
        scene.frame_set(F)
    for i in range(8):
        aim(i * 45, 8)
        bpy.context.view_layer.update()
        render_passes(f'turn{i}')
