"""DEMLX - the sign-in sculpture, "Refinery": raw data becoming intelligence.

Run headless from the web/ folder:
    blender -b --factory-startup --python design/blender/auth_sculpture.py -- <out-dir> [--render]

It builds the sculpture from parameters (so every change is a re-run, and
the .blend it saves stays editable by hand), saves design/blender/
auth-sculpture.blend, exports <out-dir>/auth-sculpture.raw.glb for the
web (compressed afterwards by gltfpack) and, with --render, renders the
static artwork (dark and light) that phones, reduced motion and browsers
without WebGL get instead of the live scene.

One vertical piece of square layers, floating apart, read top to bottom
as the four stages of a data pipeline. Square, not round: these are
tables, grids and matrices, not rings.

    1  raw          an open intake frame; above it, loose fragments of
                    every shape (the browser moves them; the still shows
                    them caught mid-fall)
    2  cleaning     two thin glass filters, a coarse mesh then a fine
                    one, each in a hairline metal rim: some fragments stop
                    on them and are removed, the rest pass
    3  transforming a graphite lattice of 4 x 4 openings, ticked like an
                    instrument: what passes leaves it as aligned cubes in
                    ordered columns
    4  intelligence a red core of 3 x 3 x 3 cells in a precise metal cage;
                    under it, a plate where each processed item grows
                    one bar of a smooth 5 x 5 surface: the result

The file holds the parts once; the browser instances the repeated ones:
    Intake, FilterA(+Grid, Rim), FilterB(+Grid, Rim), Lattice, Ticks,
    Cage, Base, BaseGrid             the structure, placed
    Fragment, CoreCell, Bar, Cap     templates, unit size, at the origin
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

random.seed(20261227)

# ---------------------------------------------------------------- params
# heights of each layer (Blender Z), top to bottom
Z_INTAKE, Z_FILTER_A, Z_FILTER_B, Z_LATTICE = 1.42, 1.12, 0.86, 0.58
Z_CORE, Z_BASE = 0.12, -0.5
INTAKE_W, FILTER_A_W, FILTER_B_W, LATTICE_W = 1.74, 1.62, 1.36, 1.12
CAGE_W, CELL, CELL_GAP = 0.56, 0.1, 0.045
BASE_W, BARS = 0.94, 5
PLATE_T = 0.018


# ------------------------------------------------------------- helpers
def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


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


def finish(name, bm, mat, flat=True):
    """bmesh -> object. Flat faces stay flat; bevels shade smooth."""
    bm.normal_update()
    for f in bm.faces:
        f.smooth = not flat or not any(abs(f.normal[i]) > 0.98 for i in range(3))
        if not f.smooth:
            for e in f.edges:
                e.smooth = False
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def rrect(w, h, r, n=4):
    """A rounded rectangle in the X/Y plane, anticlockwise from above."""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0),
                       (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def box(bm, center, size, rot=None):
    sx, sy, sz = (v / 2 for v in size)
    corners = [Vector((x, y, z)) for x in (-sx, sx) for y in (-sy, sy) for z in (-sz, sz)]
    rot = rot or Matrix.Identity(3)
    vs = [bm.verts.new(Vector(center) + rot @ c) for c in corners]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([vs[i] for i in f])


def plate(name, w, r, z, t, mat, bevel=0.006):
    """A square plate with rounded corners, its rims bevelled."""
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((x, y, z - t / 2)) for x, y in rrect(w, w, r)])
    res = bmesh.ops.extrude_face_region(bm, geom=[face])
    bmesh.ops.translate(bm, vec=(0, 0, t), verts=[g for g in res['geom'] if isinstance(g, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        bm.normal_update()
        caps = [f for f in bm.faces if abs(f.normal.z) > 0.98]
        bmesh.ops.bevel(bm, geom=list({e for f in caps for e in f.edges}), offset=bevel, segments=2,
                        profile=0.5, affect='EDGES')
    return finish(name, bm, mat)


def ring(bm, w_out, w_in, r_out, r_in, z0, z1):
    """A square frame with rounded corners: the band between two outlines."""
    outer = rrect(w_out, w_out, r_out)
    inner = rrect(w_in, w_in, r_in)
    loops = []
    for z in (z0, z1):
        loops.append(([bm.verts.new((x, y, z)) for x, y in outer], [bm.verts.new((x, y, z)) for x, y in inner]))
    n = len(outer)
    (ob, ib), (ot, it) = loops
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ot[i], ot[j], it[j], it[i]))      # top
        bm.faces.new((ob[j], ob[i], ib[i], ib[j]))      # bottom
        bm.faces.new((ob[i], ob[j], ot[j], ot[i]))      # outside
        bm.faces.new((ib[j], ib[i], it[i], it[j]))      # inside


def lines(name, segments, mat):
    verts, edges = [], []
    for a, b in segments:
        verts += [a, b]
        edges.append((len(verts) - 2, len(verts) - 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, edges, [])
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def mesh_grid(w, count, z):
    """A filter's mesh: `count` hairlines each way, inside the plate."""
    half = w / 2 - 0.05
    segs = []
    for i in range(count):
        o = -half + (2 * half) * (i + 0.5) / count
        segs.append((Vector((o, -half, z)), Vector((o, half, z))))
        segs.append((Vector((-half, o, z)), Vector((half, o, z))))
    return segs


def template(name, mat, size=1.0, bevel=0.08, base=False):
    """A unit block with softened edges, at the origin, for instancing."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=size)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel * size, segments=2, profile=0.5, affect='EDGES')
    if base:  # from z = 0 to z = 1: grows upwards when scaled
        bmesh.ops.translate(bm, vec=(0, 0, size / 2), verts=bm.verts)
    ob = finish(name, bm, mat)
    ob.location = (0, 0, -6)  # out of the way of the structure
    return ob


# --------------------------------------------------------------- build
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

M = {
    'metal': material('DEMLX_Metal', (0.32, 0.32, 0.35), metallic=0.9, roughness=0.28),
    'graphite': material('DEMLX_Graphite', (0.05, 0.05, 0.056), metallic=0.5, roughness=0.24, alpha=0.88),
    'glass': material('DEMLX_Glass', (0.6, 0.62, 0.66), roughness=0.06, alpha=0.16),
    'hairline': material('DEMLX_Hairline', (0.62, 0.62, 0.66)),
    'fragment': material('DEMLX_Fragment', (0.2, 0.2, 0.22), metallic=0.45, roughness=0.32),
    'core': material('DEMLX_Core', (1.0, 0.0, 0.0), emission=(1.0, 0.01, 0.01), strength=5.0),
    'bar': material('DEMLX_Bar', (0.1, 0.1, 0.11), metallic=0.55, roughness=0.3),
}

# 1 - the intake: an open frame with a bracket at each corner
bm = bmesh.new()
ring(bm, INTAKE_W, INTAKE_W - 0.03, 0.05, 0.035, Z_INTAKE - 0.005, Z_INTAKE + 0.005)
for sx in (-1, 1):
    for sy in (-1, 1):
        c = Vector((sx * (INTAKE_W / 2 - 0.07), sy * (INTAKE_W / 2 - 0.07), Z_INTAKE))
        box(bm, c + Vector((-sx * 0.0, sy * 0.05, 0)), (0.022, 0.13, 0.022))
        box(bm, c + Vector((sx * 0.05, sy * 0.0, 0)), (0.13, 0.022, 0.022))
finish('Intake', bm, M['metal'])

# 2 - the filters: thin glass, a coarse mesh then a fine one, a metal rim
for name, w, z, count in (('FilterA', FILTER_A_W, Z_FILTER_A, 14), ('FilterB', FILTER_B_W, Z_FILTER_B, 26)):
    plate(name, w, 0.05, z, PLATE_T, M['glass'], bevel=0.004)
    lines(f'{name}Grid', mesh_grid(w, count, z + PLATE_T / 2 + 0.002), M['hairline'])
    bm = bmesh.new()
    ring(bm, w + 0.02, w - 0.03, 0.06, 0.04, z - PLATE_T / 2 - 0.004, z + PLATE_T / 2 + 0.004)
    finish(f'{name}Rim', bm, M['metal'])

# 3 - the lattice: a graphite frame of 4 x 4 openings, ticked along its edges
bm = bmesh.new()
T_L = 0.06
ring(bm, LATTICE_W, LATTICE_W - 0.1, 0.05, 0.02, Z_LATTICE - T_L / 2, Z_LATTICE + T_L / 2)
inner = LATTICE_W - 0.1
for k in (1, 2, 3):
    o = -inner / 2 + inner * k / 4
    box(bm, (o, 0, Z_LATTICE), (0.034, inner, T_L * 0.86))
    box(bm, (0, o, Z_LATTICE), (inner, 0.034, T_L * 0.86))
finish('Lattice', bm, M['graphite'])
bm = bmesh.new()
for side in range(4):
    rot = Matrix.Rotation(side * math.pi / 2, 3, 'Z')
    for k in range(25):
        o = -LATTICE_W / 2 + 0.1 + (LATTICE_W - 0.2) * k / 24
        long = k % 6 == 0
        ln = 0.06 if long else 0.032
        p = rot @ Vector((o, LATTICE_W / 2 + ln / 2 + 0.012, Z_LATTICE + T_L / 2 - 0.004))
        box(bm, p, (0.006, ln, 0.006), rot)
finish('Ticks', bm, M['metal'])

# 4 - the core's cage: twelve slim edges, a small block at each corner
bm = bmesh.new()
h = CAGE_W / 2
for axis in range(3):
    for a in (-h, h):
        for b in (-h, h):
            c = [a, b]
            c.insert(axis, 0)
            size = [0.016, 0.016]
            size.insert(axis, CAGE_W)
            box(bm, (c[0], c[1], c[2] + Z_CORE), size)
for x in (-h, h):
    for y in (-h, h):
        for z in (-h, h):
            box(bm, (x, y, z + Z_CORE), (0.04, 0.04, 0.04))
finish('Cage', bm, M['metal'])

# ... and the plate under it where the result grows
plate('Base', BASE_W, 0.05, Z_BASE, 0.03, M['graphite'], bevel=0.008)
half = BASE_W / 2 - 0.06
pitch = 2 * half / BARS
segs = []
for i in range(BARS + 1):
    o = -half + i * pitch
    segs.append((Vector((o, -half, Z_BASE + 0.017)), Vector((o, half, Z_BASE + 0.017))))
    segs.append((Vector((-half, o, Z_BASE + 0.017)), Vector((half, o, Z_BASE + 0.017))))
lines('BaseGrid', segs, M['hairline'])

# the templates the browser instances
template('Fragment', M['fragment'], bevel=0.1)
template('CoreCell', M['core'], bevel=0.1)
template('Bar', M['bar'], bevel=0.06, base=True)
template('Cap', M['core'], bevel=0.0)

# ------------------------------------------------------------ save, export
os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'auth-sculpture.blend'), compress=True)

props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
want = dict(filepath=os.path.join(OUT, 'auth-sculpture.raw.glb'), export_format='GLB', export_yup=True,
            export_apply=True, export_materials='EXPORT', export_cameras=False, export_lights=False,
            export_extras=False, export_texcoords=False, export_normals=True,
            export_loose_edges=True, use_mesh_edges=True, export_animations=False)
bpy.ops.export_scene.gltf(**{k: v for k, v in want.items() if k in props})
print('EXPORTED', want['filepath'], 'faces', sum(len(o.data.polygons) for o in scene.objects if o.type == 'MESH'),
      'verts', sum(len(o.data.vertices) for o in scene.objects if o.type == 'MESH'))

# ---------------------------------------------------------------- render
# The still: the same piece caught mid-flow, for phones, reduced motion
# and browsers without WebGL. Cycles on the CPU at a modest sample count
# with denoising: light enough for a laptop, and it is made once.
if RENDER:
    TAU = math.pi * 2
    SHAPES = [(0.085, 0.05, 0.016), (0.11, 0.02, 0.02), (0.05, 0.045, 0.04), (0.075, 0.03, 0.012)]
    HEIGHTS = [0.035 + 0.17 * math.exp(-((k % 5 - 3.1) ** 2 + (k // 5 - 1.3) ** 2) / 4.2) + 0.035 * ((k // 5) / 4)
               for k in range(25)]

    def bsdf(m):
        return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')

    def set_input(m, name, value):
        p = bsdf(m)
        if name in p.inputs:
            p.inputs[name].default_value = value

    def copy_at(src, loc, rot=None, scale=(1, 1, 1), mat=None):
        ob = bpy.data.objects.new(src.name + '_s', src.data)
        ob.location = loc
        if rot is not None:
            ob.rotation_mode = 'QUATERNION'
            ob.rotation_quaternion = rot
        ob.scale = scale
        if mat is not None:
            ob.data = src.data.copy()
            ob.data.materials.clear()
            ob.data.materials.append(mat)
        return link(ob)

    frag = bpy.data.objects['Fragment']
    cell = bpy.data.objects['CoreCell']
    bar = bpy.data.objects['Bar']
    cap = bpy.data.objects['Cap']
    for o in (frag, cell, bar, cap):
        o.hide_render = True

    warm = [material(f'DEMLX_Warm{i}', (0.35 + 0.2 * i, 0.04, 0.04), metallic=0.3, roughness=0.3,
                     emission=(1, 0.02, 0.02), strength=0.4 * i) for i in range(1, 4)]
    removed = material('DEMLX_Removed', (0.08, 0.08, 0.09), metallic=0.3, roughness=0.5)
    lit = material('DEMLX_CoreLit', (1, 0.05, 0.05), emission=(1, 0.03, 0.03), strength=7.0)
    cap_red = material('DEMLX_CapRed', (0.6, 0.02, 0.02), emission=(1, 0.02, 0.02), strength=1.1)

    def rand_quat():
        from mathutils import Quaternion
        axis = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
        return Quaternion(axis, random.uniform(0, math.pi))

    def shape(j=1.0):
        s = random.choice(SHAPES)
        return tuple(v * j for v in s)

    # 1 raw: loose fragments above the intake, and falling to the first filter
    for _ in range(22):
        a, r = random.uniform(0, TAU), random.uniform(0.22, 0.92) * INTAKE_W / 2
        z = random.uniform(Z_FILTER_A + 0.06, Z_INTAKE + 0.62)
        copy_at(frag, (math.cos(a) * r, math.sin(a) * r, z), rand_quat(), shape(random.uniform(0.85, 1.15)))
    # 2 cleaning: some removed, resting grey on the glass; the rest between the filters
    for z, n in ((Z_FILTER_A + PLATE_T / 2 + 0.01, 4), (Z_FILTER_B + PLATE_T / 2 + 0.01, 2)):
        for _ in range(n):
            a, r = random.uniform(0, TAU), random.uniform(0.2, 0.75) * FILTER_B_W / 2
            s = shape(0.8)
            copy_at(frag, (math.cos(a) * r, math.sin(a) * r, z + s[2] / 2), None, s, removed)
    for _ in range(5):
        a, r = random.uniform(0, TAU), random.uniform(0.2, 0.7) * FILTER_B_W / 2
        copy_at(frag, (math.cos(a) * r, math.sin(a) * r, random.uniform(Z_FILTER_B + 0.04, Z_FILTER_A - 0.04)),
                rand_quat(), shape(0.9))
    # 3 transforming: upright cubes over and in the lattice's openings, then in columns
    inner = LATTICE_W - 0.1

    def opening(c):
        return Vector((-inner / 2 + inner * ((c % 4) + 0.5) / 4, -inner / 2 + inner * ((c // 4) + 0.5) / 4, 0))
    for c in (1, 6, 11, 12, 3):
        o = opening(c)
        copy_at(frag, (o.x, o.y, Z_LATTICE + 0.02), None, (0.04, 0.04, 0.04), warm[0])
    for c in (2, 9, 4, 13, 7):
        o = opening(c)
        f = random.uniform(0.2, 0.85)
        p = o.lerp(o * 0.36, f)
        z = (Z_LATTICE - 0.05) + ((Z_CORE + CAGE_W / 2) - (Z_LATTICE - 0.05)) * f
        copy_at(frag, (p.x, p.y, z), None, (0.034, 0.034, 0.034), warm[min(2, int(f * 3))])
    # 4 intelligence: the core's cells, a few lit; the result mostly built
    for k in range(27):
        p = Vector(((k % 3) - 1, (k // 3) % 3 - 1, k // 9 - 1)) * 0.122 + Vector((0, 0, Z_CORE))
        copy_at(cell, p, None, (0.074,) * 3, lit if k in (4, 13, 21) else None)
    half = BASE_W / 2 - 0.06
    pitch = 2 * half / 5
    built = 19
    for k in range(25):
        x = -half + pitch * (k % 5 + 0.5)
        y = -half + pitch * (k // 5 + 0.5)
        h = HEIGHTS[k] if k < built else 0.012
        top = Z_BASE + 0.015
        copy_at(bar, (x, y, top), None, (pitch * 0.54, pitch * 0.54, h))
        copy_at(cap, (x, y, top + h + 0.002), None, (pitch * 0.54, pitch * 0.54, 0.004),
                cap_red if k < built else M['bar'])

    # the filters' meshes and the plate's grid as hair-thin bars (lines do not render)
    def hair_grid(name, segs, width=0.0028):
        bm = bmesh.new()
        for a, b in segs:
            mid, d = (a + b) / 2, b - a
            size = (abs(d.x) + width, abs(d.y) + width, width)
            box(bm, mid, size)
        finish(name, bm, M['hairline'])
    for name, w, z, count in (('FilterA', FILTER_A_W, Z_FILTER_A, 14), ('FilterB', FILTER_B_W, Z_FILTER_B, 26)):
        hair_grid(name + 'GridR', mesh_grid(w, count, z + PLATE_T / 2 + 0.002))
        bpy.data.objects[name + 'Grid'].hide_render = True
    bgrid = []
    for i in range(6):
        o = -half + i * pitch
        bgrid.append((Vector((o, -half, Z_BASE + 0.017)), Vector((o, half, Z_BASE + 0.017))))
        bgrid.append((Vector((-half, o, Z_BASE + 0.017)), Vector((half, o, Z_BASE + 0.017))))
    hair_grid('BaseGridR', bgrid, 0.0024)
    bpy.data.objects['BaseGrid'].hide_render = True

    # glass for the still: real transmission; the core's red light inside the cage
    g = M['glass']
    for key, val in (('Transmission Weight', 0.92), ('Transmission', 0.92), ('Roughness', 0.05), ('IOR', 1.45),
                     ('Alpha', 1.0)):
        set_input(g, key, val)
    set_input(M['core'], 'Emission Strength', 1.8)

    # camera: a little above, turned a third of the way round, as on the page
    top_z, bottom_z = Z_INTAKE + 0.72, Z_BASE - 0.03
    target = Vector((0, 0, (top_z + bottom_z) / 2))
    yaw, pitch_a, dist = 0.55, 0.3, 6.7
    cam_data = bpy.data.cameras.new('Camera')
    cam_data.sensor_fit = 'VERTICAL'
    cam_data.angle_y = math.radians(30)
    cam = bpy.data.objects.new('Camera', cam_data)
    link(cam)
    cam.location = target + dist * Vector((math.sin(yaw) * math.cos(pitch_a), -math.cos(yaw) * math.cos(pitch_a),
                                           math.sin(pitch_a)))
    cam.rotation_euler = (target - cam.location).to_track_quat('-Z', 'Y').to_euler()
    scene.camera = cam

    def light(name, kind, loc, energy, color=(1, 1, 1), size=1.0, radius=None):
        d = bpy.data.lights.new(name, kind)
        d.energy = energy
        d.color = color
        if kind == 'AREA':
            d.size = size
        if radius is not None:
            d.shadow_soft_size = radius
        o = bpy.data.objects.new(name, d)
        o.location = loc
        o.rotation_euler = (target - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        return link(o)

    light('Key', 'AREA', (-3.5, -4.0, 4.8), 650, size=3.0)
    light('Top', 'AREA', (0.5, 1.0, 5.5), 420, size=4.0)
    light('Rim', 'AREA', (3.8, 3.4, 1.4), 520, size=2.5)
    light('Fill', 'AREA', (4.5, -3.5, 0.5), 160, size=3.0)
    heart = light('Heart', 'POINT', (0, 0, Z_CORE), 30, color=(1, 0.06, 0.05), radius=0.1)

    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = 40
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.transmission_bounces = 6
    scene.render.resolution_x = scene.render.resolution_y = 400 if '--quick' in ARGS else 1200
    if '--quick' in ARGS:
        scene.cycles.samples = 12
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

    def lin(rgb):
        srgb = [((rgb >> s) & 255) / 255 for s in (16, 8, 0)]
        return [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]

    # per theme: the page's background, and the web scene's palette
    THEMES = {
        'dark': dict(bg=0x0A0A0B, metal=0x3C3C43, graphite=0x1B1B20, glass=0xA6ABB4, hair=0x55555C, bar=0x2C2C33,
                     frag=0x46464E, removed=0x222227, heart=16),
        'light': dict(bg=0xF6F6F7, metal=0x8F9199, graphite=0x6F7179, glass=0xC4C9D0, hair=0x6A6A72, bar=0x6C6E76,
                      frag=0x5C5E66, removed=0xC4C6CC, heart=8),
    }
    only = [a for a in ARGS if a in THEMES]
    for theme, t in THEMES.items():
        if only and theme not in only:
            continue
        bg.inputs['Color'].default_value = (*lin(t['bg']), 1)
        bg.inputs['Strength'].default_value = 1.0
        for m, key in ((M['metal'], 'metal'), (M['graphite'], 'graphite'), (M['glass'], 'glass'),
                       (M['hairline'], 'hair'), (M['bar'], 'bar'), (M['fragment'], 'frag'), (removed, 'removed')):
            set_input(m, 'Base Color', (*lin(t[key]), 1))
        heart.data.energy = t['heart']
        scene.render.filepath = os.path.join(OUT, f'auth-sculpture-{theme}.png')
        bpy.ops.render.render(write_still=True)
        print('RENDERED', scene.render.filepath)
