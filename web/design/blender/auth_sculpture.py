"""DEMLX - the sign-in sculpture, "Refinery".

Run headless from the web/ folder:
    blender -b --factory-startup --python design/blender/auth_sculpture.py -- <out-dir> [--render]

It builds the sculpture from parameters (so every change is a re-run, and
the .blend it saves stays editable by hand), saves design/blender/
auth-sculpture.blend, exports <out-dir>/auth-sculpture.raw.glb for the
web (compressed afterwards by gltfpack) and, with --render, renders the
static artwork (dark and light) that phones, reduced motion and browsers
without WebGL get instead of the live scene.

The idea, in one object: raw data becomes knowledge.
    - eleven graphite-glass layers stacked on a vertical axis, widest at the
      middle, like a spindle. The end layers are broken into many short
      pieces (raw, unordered data); towards the middle the pieces grow
      longer and fewer until the middle layers are whole (structured).
    - a red core runs up the axis, and a faceted nucleus sits at its centre:
      what the data becomes.
    - each layer hangs on three thin spokes from the core, turned a little
      more on each layer, so the structure reads as one engineered piece.
    - the middle layers carry a hairline ring with tick marks, like a
      precision instrument.
    - four fine streams spiral in from outside, two from below and two
      from above, carrying small fragments that line up as they near the
      nucleus.
Blender's Z is up; the glTF export turns it into the web's Y-up.
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(ARGS[0]) if ARGS else os.path.abspath('.')
RENDER = '--render' in ARGS
HERE = os.path.dirname(os.path.abspath(__file__))

random.seed(20261225)
TAU = math.pi * 2

# ---------------------------------------------------------------- params
LAYERS = 11
HALF_H = 1.3            # layers run from -HALF_H to +HALF_H
R_MID, R_END = 1.30, 0.60
CORE_R, CORE_H = 0.012, 1.32
NUCLEUS_R = 0.11
STREAMS = 4
STREAM_R0, STREAM_Z0 = 1.85, 1.5
STEP_DEG = 5.0          # arc resolution


def lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------- helpers
def new_object(name, bm, material, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def band(bm, r_in, r_out, z, a0, a1, thick):
    """A piece of a flat ring: an arc with width and thickness."""
    steps = max(2, int(math.degrees(a1 - a0) / STEP_DEG) + 1)
    rings = []
    for s in range(steps + 1):
        a = lerp(a0, a1, s / steps)
        c, n = math.cos(a), math.sin(a)
        rings.append([
            bm.verts.new((r_in * c, r_in * n, z + thick / 2)),
            bm.verts.new((r_out * c, r_out * n, z + thick / 2)),
            bm.verts.new((r_out * c, r_out * n, z - thick / 2)),
            bm.verts.new((r_in * c, r_in * n, z - thick / 2)),
        ])
    for s in range(steps):
        p, q = rings[s], rings[s + 1]
        for k in range(4):
            bm.faces.new((p[k], q[k], q[(k + 1) % 4], p[(k + 1) % 4]))
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))


def box(bm, center, size, rot=Matrix.Identity(3)):
    sx, sy, sz = (v / 2 for v in size)
    corners = [Vector((x, y, z)) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    vs = [bm.verts.new(Vector(center) + rot @ c) for c in corners]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[i] for i in f])


def material(name, color, metallic=0.0, roughness=0.4, alpha=1.0, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:  # Blender 5 has nodes always on
        pass
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = roughness
    p.inputs['Alpha'].default_value = alpha
    if emission:
        key = 'Emission Color' if 'Emission Color' in p.inputs else 'Emission'
        p.inputs[key].default_value = (*emission, 1)
        p.inputs['Emission Strength'].default_value = strength
    return m


def stream_point(k, s):
    """Stream k at s in [0, 1]: from outside (s=0) to the nucleus (s=1)."""
    sign = -1 if k % 2 == 0 else 1
    a0 = math.radians(k * 90 + 18)
    r = lerp(STREAM_R0, 0.05, s ** 0.85)
    z = sign * STREAM_Z0 * (1 - s) ** 1.3
    a = a0 + TAU * 0.85 * s
    return Vector((r * math.cos(a), r * math.sin(a), z))


# --------------------------------------------------------------- build
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

M = {
    'graphite': material('DEMLX_Graphite', (0.035, 0.035, 0.04), metallic=0.55, roughness=0.22, alpha=0.9),
    'hairline': material('DEMLX_Hairline', (0.55, 0.55, 0.58), metallic=0.9, roughness=0.3),
    'fragment': material('DEMLX_Fragment', (0.16, 0.16, 0.18), metallic=0.4, roughness=0.35),
    'core': material('DEMLX_Core', (1.0, 0.0, 0.0), emission=(1.0, 0.004, 0.004), strength=6.0),
    'stream': material('DEMLX_Stream', (1.0, 0.05, 0.05), emission=(1.0, 0.02, 0.02), strength=0.9),
}

layer_objects = []
for i in range(LAYERS):
    z = lerp(-HALF_H, HALF_H, i / (LAYERS - 1))
    t = abs(z) / HALF_H                    # 0 at the middle, 1 at the ends
    order = 1 - t                          # how structured this layer is
    r_out = lerp(R_END, R_MID, 1 - t ** 1.6)
    width = lerp(0.085, 0.15, order)
    r_in = r_out - width
    bm = bmesh.new()

    # the ring, broken into pieces: many short ones at the ends, whole
    # (three long arcs with fine gaps) in the middle
    pieces = round(lerp(26, 3, order ** 0.75))
    fill = lerp(0.36, 0.94, order ** 1.2)
    slot = TAU / pieces
    turn = random.uniform(0, TAU)
    for p in range(pieces):
        jitter = lerp(0.45, 0.0, order)
        length = slot * fill * random.uniform(1 - jitter, 1.0)
        start = turn + p * slot + random.uniform(0, slot * (1 - fill) * jitter)
        band(bm, r_in, r_out, z, start, start + length, 0.022)

    # three spokes to the core, turned a little more on every layer
    for s in range(3):
        a = math.radians(i * 23 + s * 120)
        mid = (CORE_R + r_in) / 2
        rot = Matrix.Rotation(a, 3, 'Z')
        box(bm, (mid * math.cos(a), mid * math.sin(a), z), (r_in - CORE_R, 0.011, 0.009), rot)

    # the middle layers: a hairline ring with ticks, like an instrument
    if order > 0.55:
        rh = r_out + 0.075
        band(bm, rh - 0.005, rh, z, 0, TAU - 0.001, 0.006)
        for k in range(48):
            a = k * TAU / 48
            long_tick = k % 4 == 0
            ln = 0.05 if long_tick else 0.028
            rot = Matrix.Rotation(a, 3, 'Z')
            box(bm, ((rh + ln / 2) * math.cos(a), (rh + ln / 2) * math.sin(a), z), (ln, 0.004, 0.012 if long_tick else 0.008), rot)

    layer_objects.append(new_object(f'Layer_{i:02d}', bm, M['graphite']))

# the hairlines get their own material: split them off by face size is
# fiddly, so the ticks share the layer's object and the web picks the
# material per layer; here the layers stay one mesh each (one draw call)

# the core: a slim rod and a faceted nucleus
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=20, radius1=CORE_R, radius2=CORE_R, depth=CORE_H * 2)
core = new_object('Core', bm, M['core'], smooth=True)
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=NUCLEUS_R)
nucleus = new_object('Nucleus', bm, M['core'])

# the fragments along the streams: scattered and turned at random far out,
# smaller and lined up with the stream as they near the nucleus
bm = bmesh.new()
for k in range(STREAMS):
    for n in range(22):
        s = (n / 22) ** 1.1 * 0.64
        u = s / 0.64
        p = stream_point(k, s)
        ahead = stream_point(k, min(1, s + 0.01))
        tangent = (ahead - p).normalized()
        # a little loose far out, lined up near the core: never a cloud
        spread = lerp(0.07, 0.008, u)
        p = p + Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.4, 0.4))) * spread
        aligned = tangent.to_track_quat('X', 'Z').to_matrix()
        twist = Matrix.Rotation(lerp(random.uniform(-0.6, 0.6), 0, u), 3, tangent)
        rot = (twist @ aligned).to_quaternion().normalized().to_matrix()
        size = lerp(0.06, 0.024, u)
        box(bm, p, (size, size * 0.42, size * 0.09), rot)
fragments = new_object('Fragments', bm, M['fragment'])

# the streams themselves: polylines, exported as glTF lines
me = bpy.data.meshes.new('Streams')
verts, edges = [], []
for k in range(STREAMS):
    base = len(verts)
    for n in range(141):
        verts.append(stream_point(k, n / 140))
        if n:
            edges.append((base + n - 1, base + n))
me.from_pydata(verts, edges, [])
me.materials.append(M['stream'])
streams = bpy.data.objects.new('Streams', me)
scene.collection.objects.link(streams)

# ------------------------------------------------------------ save, export
os.makedirs(OUT, exist_ok=True)
blend = os.path.join(HERE, 'auth-sculpture.blend')
bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)

props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
want = dict(filepath=os.path.join(OUT, 'auth-sculpture.raw.glb'), export_format='GLB', export_yup=True,
            export_apply=True, export_materials='EXPORT', export_cameras=False, export_lights=False,
            export_extras=False, export_texcoords=False, export_normals=True,
            export_loose_edges=True, use_mesh_edges=True, export_animations=False)
bpy.ops.export_scene.gltf(**{k: v for k, v in want.items() if k in props})
print('EXPORTED', want['filepath'], 'faces', sum(len(o.data.polygons) for o in scene.objects if o.type == 'MESH'),
      'verts', sum(len(o.data.vertices) for o in scene.objects if o.type == 'MESH'))

# ---------------------------------------------------------------- render
if RENDER:
    # glass for the still: smoked, a little rough, lit from inside by the core
    g = next(n for n in M['graphite'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    for key, val in (('Transmission Weight', 0.45), ('Transmission', 0.45), ('Coat Weight', 0.6)):
        if key in g.inputs:
            g.inputs[key].default_value = val
    g.inputs['Base Color'].default_value = (0.05, 0.05, 0.056, 1)
    g.inputs['Roughness'].default_value = 0.24
    g.inputs['Metallic'].default_value = 0.35
    g.inputs['Alpha'].default_value = 1.0

    # the streams are lines in the web scene; in the still they become
    # hair-thin curves of light
    for k in range(STREAMS):
        cu = bpy.data.curves.new(f'StreamCurve_{k}', 'CURVE')
        cu.dimensions = '3D'
        cu.bevel_depth = 0.0022
        cu.bevel_resolution = 1
        sp = cu.splines.new('POLY')
        sp.points.add(140)
        for n in range(141):
            sp.points[n].co = (*stream_point(k, n / 140), 1)
        cu.materials.append(M['stream'])
        scene.collection.objects.link(bpy.data.objects.new(f'StreamCurve_{k}', cu))

    cam_data = bpy.data.cameras.new('Camera')
    cam_data.sensor_fit = 'VERTICAL'
    cam_data.angle_y = math.radians(30)
    cam = bpy.data.objects.new('Camera', cam_data)
    scene.collection.objects.link(cam)
    cam.location = (0, -7.4, 2.1)
    cam.rotation_euler = (Vector((0, 0, 0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam

    def light(name, kind, loc, energy, color=(1, 1, 1), size=1.0):
        d = bpy.data.lights.new(name, kind)
        d.energy = energy
        d.color = color
        if kind == 'AREA':
            d.size = size
        o = bpy.data.objects.new(name, d)
        o.location = loc
        o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        scene.collection.objects.link(o)

    light('Key', 'AREA', (-3.5, -4.0, 4.5), 520, size=3.0)
    light('Top', 'AREA', (0.5, 1.0, 5.5), 380, size=4.0)
    light('Rim', 'AREA', (3.8, 3.4, 1.2), 420, size=2.5)
    light('RimL', 'AREA', (-4.0, 3.0, -0.5), 220, size=2.5)
    light('Heart', 'POINT', (0, 0, 0), 60, color=(1, 0.05, 0.05))

    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 72
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 8
    scene.cycles.transmission_bounces = 8
    scene.render.resolution_x = scene.render.resolution_y = 1200
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_depth = '8'
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'

    world = bpy.data.worlds.new('World')
    scene.world = world
    try:
        world.use_nodes = True
    except Exception:
        pass
    bg = world.node_tree.nodes['Background']
    for theme, rgb in (('dark', 0x0A0A0B), ('light', 0xF6F6F7)):
        srgb = [((rgb >> s) & 255) / 255 for s in (16, 8, 0)]
        linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
        bg.inputs['Color'].default_value = (*linear, 1)
        bg.inputs['Strength'].default_value = 1.0
        scene.render.filepath = os.path.join(OUT, f'auth-sculpture-{theme}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED', scene.render.filepath)
