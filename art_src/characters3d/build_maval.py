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

# torso: fitted angarkha (V-taper, elliptical section), skirt flaring to mid-thigh
part('cone', 'angarkha', chest, loc=(0, 0, 0.19), r1=0.125, r2=0.17, depth=0.40, scale=(0.62, 1, 1))
part('sphere', 'angarkha', chest, loc=(0.01, 0, 0.33), scale=(0.11, 0.17, 0.08))        # shoulder line
part('cone', 'angarkha', pelvis, loc=(0, 0, -0.07), r1=0.19, r2=0.13, depth=0.26, scale=(0.8, 1, 1))
part('cyl', 'sash', pelvis, loc=(0, 0, 0.05), r=0.14, depth=0.075, scale=(0.75, 1, 1))
part('cube', 'sash', pelvis, loc=(0.09, 0.07, -0.07), scale=(0.02, 0.05, 0.17))         # sash end
part('cyl', 'skin', neck, loc=(0, 0, 0.03), r=0.05, depth=0.10)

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

# arms
arms = {}
for side, y in (('L', 0.175), ('R', -0.175)):
    sh = joint('shoulder_' + side, chest, (0, y, 0.35))
    part('sphere', 'angarkha', sh, scale=(0.05, 0.05, 0.05))
    limb('angarkha', sh, 0.29, 0.048, 0.04)
    el = joint('elbow_' + side, sh, (0, 0, -0.29))
    limb('skin', el, 0.25, 0.037, 0.028)
    part('sphere', 'skin', el, loc=(0.005, 0, -0.29), scale=(0.032, 0.024, 0.05))      # hand
    arms[side] = (sh, el)

# legs: dhoti (baggy over the thigh, kaccha, to just below the knee) + bare calves and feet
legs = {}
for side, y in (('L', 0.085), ('R', -0.085)):
    hp = joint('hip_' + side, pelvis, (0, y, -0.06))
    part('cone', 'dhoti', hp, loc=(0, 0, -0.30), r1=0.075, r2=0.095, depth=0.40)   # top hidden under the skirt
    kn = joint('knee_' + side, hp, (0, 0, -0.44))
    limb('skin', kn, 0.40, 0.055, 0.033)
    part('sphere', 'skin', kn, loc=(-0.012, 0, -0.13), scale=(0.05, 0.05, 0.1))        # calf
    an = joint('ankle_' + side, kn, (0, 0, -0.42))
    part('sphere', 'skin', an, loc=(0.055, 0, -0.025), scale=(0.12, 0.045, 0.035))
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

# walk cycle keys (12 frames, contact at 0 and 6). values: hip, knee, ankle (pitch, +Y axis
# rotation swings the foot forward = negative here because the figure faces +X)
WALK = [  # (L hip, L knee, R hip, R knee, root dz, arm swing)
    (-26, 4, 20, 8, -0.02, 1.0),     # 0 contact (L forward)
    (-18, 18, 10, 6, -0.04, 0.7),    # 1 down
    (-6, 10, -2, 30, -0.01, 0.3),    # 2
    (6, 4, -14, 56, 0.015, -0.1),    # 3 passing
    (14, 6, -24, 40, 0.02, -0.5),    # 4 up
    (20, 8, -28, 12, 0.0, -0.85),    # 5
]


def set_walk(f):
    i = f % 12
    k = WALK[i % 6]
    if i >= 6:                                   # second half mirrors the first
        k = (k[2], k[3], k[0], k[1], k[4], -k[5])
    lh, lk, rh, rk, dz, sw = k
    legs['L'][0].rotation_euler = (0, deg(lh), 0); legs['L'][1].rotation_euler = (0, deg(lk), 0)
    legs['R'][0].rotation_euler = (0, deg(rh), 0); legs['R'][1].rotation_euler = (0, deg(rk), 0)
    legs['L'][2].rotation_euler = (0, deg(-lh * 0.3 - lk * 0.5), 0)
    legs['R'][2].rotation_euler = (0, deg(-rh * 0.3 - rk * 0.5), 0)
    root.location.z = 0.98 + dz
    arms['L'][0].rotation_euler = (deg(-4), deg(-22 * sw), 0)
    arms['R'][0].rotation_euler = (deg(4), deg(22 * sw), 0)
    arms['L'][1].rotation_euler = (0, deg(-12 - 10 * max(sw, 0)), 0)
    arms['R'][1].rotation_euler = (0, deg(-12 - 10 * max(-sw, 0)), 0)
    pelvis.rotation_euler = (0, 0, deg(6 * sw))   # hips counter-rotate the arms
    chest.rotation_euler = (0, deg(-4), deg(-10 * sw))
    head.rotation_euler = (0, deg(4), deg(4 * sw))


def set_stand():
    for s, sgn in (('L', 1), ('R', -1)):
        legs[s][0].rotation_euler = (deg(-3 * sgn), deg(-4 if s == 'L' else 6), 0)
        legs[s][1].rotation_euler = (0, deg(4), 0)
        arms[s][0].rotation_euler = (deg(-6 * sgn), deg(4), 0)
        arms[s][1].rotation_euler = (0, deg(-14), 0)
    chest.rotation_euler = (0, deg(-3), 0)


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
scene.render.filter_size = 0.01            # no anti-aliasing: one sample, no filter
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = 168
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = 'Raw'
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.image_settings.color_depth = '16'

meshes = [o for o in scene.objects if o.type == 'MESH']


def render_passes(tag):
    for kind, mat in (('id', None), ('nrm', NM), ('dep', DM)):
        for o in meshes:
            o.data.materials[0] = ID_MATS[o['mat']] if mat is None else mat
        scene.render.filepath = os.path.join(OUT, f'{tag}_{kind}.png')
        bpy.ops.render.render(write_still=True)


if MODE == 'walk':
    aim(-58, 6)                  # 3/4 front view from the figure's right, slightly low
    for f in range(12):
        set_walk(f)
        bpy.context.view_layer.update()
        render_passes(f'walk{f:02d}')
elif MODE == 'turn':
    set_stand()
    for i in range(8):
        aim(i * 45, 8)
        bpy.context.view_layer.update()
        render_passes(f'turn{i}')
