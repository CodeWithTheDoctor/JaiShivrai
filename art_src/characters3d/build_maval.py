"""Blender (bpy) script: build a simple jointed Maval figure from primitives, pose it,
and render three raw passes per frame (material ID, camera-space normal, depth) with
no anti-aliasing. shade.py turns the passes into pixel art.

Run:  Blender -b --factory-startup -P build_maval.py -- <out_dir> <mode>
mode: walk  (12-frame walk cycle, 3/4 view)  |  turn  (8-angle turnaround, standing)
"""
import bpy, math, sys, os
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
OUT, MODE = argv[0], argv[1]
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- materials (ID colours)
MATS = ['skin', 'hair', 'pheta', 'angarkha', 'sash', 'dhoti', 'shield', 'steel', 'boss']
ID = {m: (i + 1) / 16.0 for i, m in enumerate(MATS)}     # red channel encodes the material


def emission_mat(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*color, 1)
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(e.outputs[0], o.inputs[0])
    return m


ID_MATS = {k: emission_mat('id_' + k, (v, 0, 0)) for k, v in ID.items()}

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


def tube(mat, parent, rings, seg=28, pleats=0, amp=0.0, loc=(0, 0, 0)):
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


# ---------------------------------------------------------------- the figure (faces +X, Z up)
# ~1.68 m, about 7.3 heads. Lean, wiry Maval build.
root = joint('root', None, (0, 0, 0.98))
pelvis = joint('pelvis', root, (0, 0, 0))
chest = joint('chest', pelvis, (0, 0, 0.12))
neck = joint('neck', chest, (0.015, 0, 0.365))
head = joint('head', neck, (0.0, 0, 0.08))

# torso: angarkha over a lean V-shaped chest; skirt flares with folds to the upper thigh
tube('angarkha', chest, [(0.42, 0.05, 0.075, 0.01), (0.395, 0.085, 0.16, 0.01), (0.34, 0.105, 0.185, 0.012),
                         (0.24, 0.112, 0.168, 0.015), (0.12, 0.097, 0.146, 0.008), (0.0, 0.09, 0.136)])
tube('angarkha', pelvis, [(0.06, 0.092, 0.138), (-0.04, 0.112, 0.158), (-0.13, 0.152, 0.182),
                          (-0.22, 0.19, 0.208)], pleats=9, amp=0.05)
tube('sash', pelvis, [(0.085, 0.098, 0.146), (0.05, 0.104, 0.153), (0.015, 0.1, 0.149)], pleats=11, amp=0.04)
tube('sash', pelvis, [(0.02, 0.018, 0.03), (-0.1, 0.016, 0.038), (-0.2, 0.014, 0.045)],
     pleats=4, amp=0.3, loc=(0.075, 0.075, 0))                                           # sash end
tube('dhoti', pelvis, [(-0.2, 0.02, 0.045), (-0.32, 0.025, 0.06), (-0.46, 0.03, 0.075)],
     pleats=5, amp=0.3, loc=(0.075, 0, 0))                                               # front pleats (kaccha)
tube('skin', neck, [(0.1, 0.045, 0.048), (0.0, 0.05, 0.055), (-0.04, 0.055, 0.06)])

# head: skull, jaw, nose, ears, eyes, brows, thick moustache, pheta with wraps and tail
part('sphere', 'skin', head, loc=(0.0, 0, 0.11), scale=(0.095, 0.082, 0.115))
part('sphere', 'skin', head, loc=(0.045, 0, 0.055), scale=(0.055, 0.068, 0.06))        # jaw
part('cone', 'skin', head, loc=(0.1, 0, 0.095), r1=0.024, r2=0.006, depth=0.05,
     rot=(0, math.radians(100), 0))                                                    # nose
for y in (0.08, -0.08):
    part('sphere', 'skin', head, loc=(0.0, y, 0.10), scale=(0.016, 0.014, 0.026))      # ears
for y in (0.033, -0.033):
    part('sphere', 'hair', head, loc=(0.084, y, 0.118), scale=(0.012, 0.016, 0.011))   # eyes
    part('sphere', 'hair', head, loc=(0.088, y, 0.145), scale=(0.01, 0.027, 0.007))    # brows
part('sphere', 'hair', head, loc=(0.093, 0, 0.066), scale=(0.022, 0.062, 0.014))       # moustache
for y in (0.05, -0.05):
    part('sphere', 'hair', head, loc=(0.085, y, 0.06), scale=(0.016, 0.022, 0.012),
         rot=(math.radians(25 if y > 0 else -25), 0, 0))                               # curled ends
part('sphere', 'hair', head, loc=(-0.03, 0, 0.13), scale=(0.08, 0.084, 0.09))          # back hair
part('sphere', 'pheta', head, loc=(-0.005, 0, 0.20), scale=(0.11, 0.1, 0.085))
for i, (z, rr) in enumerate([(0.165, 0.103), (0.195, 0.106), (0.225, 0.096)]):
    part('torus', 'pheta', head, loc=(0.008 * i, 0, z), R=rr, r=0.022,
         rot=(0, math.radians(-8 + 6 * i), 0))
part('cube', 'pheta', head, loc=(-0.11, 0, 0.06), scale=(0.02, 0.05, 0.16),
     rot=(0, math.radians(-12), 0))                                                    # shemla tail

# arms: loose sleeve to the elbow, bare forearm, hand with thumb
arms = {}
for side, y in (('L', 0.17), ('R', -0.17)):
    sh = joint('shoulder_' + side, chest, (0, y, 0.35))
    part('sphere', 'angarkha', sh, scale=(0.055, 0.055, 0.055))
    tube('angarkha', sh, [(0.0, 0.056, 0.056), (-0.15, 0.054, 0.05), (-0.29, 0.05, 0.046)], pleats=5, amp=0.08)
    el = joint('elbow_' + side, sh, (0, 0, -0.29))
    tube('skin', el, [(0.0, 0.038, 0.037), (-0.07, 0.04, 0.036), (-0.2, 0.03, 0.028), (-0.25, 0.027, 0.024)])
    part('sphere', 'skin', el, loc=(0.008, 0, -0.29), scale=(0.03, 0.022, 0.052))     # hand
    part('sphere', 'skin', el, loc=(0.03, 0.012 if side == 'L' else -0.012, -0.27),
         scale=(0.012, 0.012, 0.03))                                                   # thumb
    arms[side] = (sh, el)

# legs: dhoti (baggy, folded, just past the knee) + bare calves and feet
legs, feet = {}, []
for side, y in (('L', 0.085), ('R', -0.085)):
    hp = joint('hip_' + side, pelvis, (0, y, -0.06))
    tube('dhoti', hp, [(-0.11, 0.094, 0.094), (-0.2, 0.106, 0.102), (-0.36, 0.094, 0.09), (-0.49, 0.078, 0.075),
                       (-0.52, 0.07, 0.068)], pleats=7, amp=0.11)
    kn = joint('knee_' + side, hp, (0, 0, -0.44))
    tube('skin', kn, [(0.0, 0.052, 0.05), (-0.09, 0.06, 0.052, -0.01), (-0.22, 0.044, 0.042),
                      (-0.37, 0.03, 0.03), (-0.42, 0.03, 0.03)])
    an = joint('ankle_' + side, kn, (0, 0, -0.42))
    feet.append(part('sphere', 'skin', an, loc=(0.06, 0, -0.03), scale=(0.115, 0.042, 0.032)))
    feet.append(part('sphere', 'skin', an, loc=(-0.01, 0, -0.03), scale=(0.04, 0.035, 0.035)))  # heel
    legs[side] = (hp, kn, an)

# round dhal (shield) on the back; talwar at the left hip, hilt forward, tip down-back
part('cyl', 'shield', chest, loc=(-0.12, 0, 0.17), r=0.2, depth=0.03, rot=(0, math.radians(90), 0))
for dy, dz in ((0.06, 0.06), (-0.06, 0.06), (0.06, -0.06), (-0.06, -0.06)):
    part('sphere', 'boss', chest, loc=(-0.14, dy, 0.17 + dz), scale=(0.018, 0.018, 0.018))
part('cube', 'steel', pelvis, loc=(-0.06, 0.15, -0.22), scale=(0.022, 0.018, 0.62),
     rot=(0, math.radians(35), 0))                                                     # scabbard
part('cube', 'boss', pelvis, loc=(0.16, 0.15, 0.05), scale=(0.025, 0.025, 0.1),
     rot=(0, math.radians(35), 0))                                                     # hilt


# ---------------------------------------------------------------- poses
def deg(a): return math.radians(a)

def bump(x, c, w):
    """smooth periodic bump centred at phase c (radians), width w"""
    d = (x - c + math.pi) % (2 * math.pi) - math.pi
    return math.exp(-(d / w) ** 2)


def leg_pose(ph):
    """thigh, knee, ankle angles (deg) for gait phase ph; 0 = heel strike with this leg forward.
    Negative thigh = forward (figure faces +X)."""
    thigh = -21 * math.cos(ph + 0.5) + 3                # hip flexion leads the swing
    knee = 5 + 12 * bump(ph, 0.5, 0.45) + 42 * bump(ph, 4.4, 0.6)      # loading + mid-swing flexion
    ankle = -(thigh + knee) + 22 * bump(ph, 3.4, 0.4) - 10 * bump(ph, 5.9, 0.4)  # flat foot, push-off, toe-up before strike
    return thigh, knee, ankle


def set_walk(f, n=12):
    ph = 2 * math.pi * f / n
    for side, off in (('L', 0.0), ('R', math.pi)):
        t, k, a = leg_pose(ph + off)
        legs[side][0].rotation_euler = (0, deg(t), 0)
        legs[side][1].rotation_euler = (0, deg(k), 0)
        legs[side][2].rotation_euler = (0, deg(a), 0)
    sw = math.cos(ph)                                   # +1 when the left leg is forward
    arms['L'][0].rotation_euler = (deg(-5), deg(20 * sw), 0)
    arms['R'][0].rotation_euler = (deg(5), deg(-20 * sw), 0)
    arms['L'][1].rotation_euler = (0, deg(-14 - 10 * max(-sw, 0)), 0)
    arms['R'][1].rotation_euler = (0, deg(-14 - 10 * max(sw, 0)), 0)
    pelvis.rotation_euler = (deg(2.5 * math.sin(ph)), 0, deg(7 * sw))
    chest.rotation_euler = (deg(-2 * math.sin(ph)), deg(-5), deg(-11 * sw))
    head.rotation_euler = (0, deg(3), deg(5 * sw))
    plant()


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
        arms[s][0].rotation_euler = (deg(-6 * sgn), deg(4), 0)
        arms[s][1].rotation_euler = (0, deg(-14), 0)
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
scene.render.resolution_x = scene.render.resolution_y = 168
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
KEYS = {'lit': (0.55, 0.6, 0.58), 'litT': (-0.7, -0.05, 0.7)}    # camera-space light directions


def point_sun(cam_dir):
    L = (cam.matrix_world.to_3x3() @ Vector(cam_dir)).normalized()
    sun.rotation_euler = L.to_track_quat('Z', 'Y').to_euler()


def render_passes(tag):
    for kind, mat in (('id', None), ('nrm', NM), ('dep', DM), ('lit', DIFF), ('litT', DIFF)):
        for o in meshes:
            o.data.materials[0] = ID_MATS[o['mat']] if mat is None else mat
        if kind in KEYS:
            point_sun(KEYS[kind])
        scene.render.filepath = os.path.join(OUT, f'{tag}_{kind}.png')
        bpy.ops.render.render(write_still=True)


if MODE == 'walk':
    aim(-58, 6)                  # 3/4 front view from the figure's right, slightly low
    for f in range(12):
        set_walk(f)
        render_passes(f'walk{f:02d}')
elif MODE == 'turn':
    set_stand()
    for i in range(8):
        aim(i * 45, 8)
        bpy.context.view_layer.update()
        render_passes(f'turn{i}')
