"""DEMLX - the home hero's data pipeline, in three dimensions.

Run headless from the web/ folder:
    blender -b --factory-startup --python design/blender/hero_pipeline.py -- <out-dir>

The same idea as the flat drawing it stands in for (the left wing of
features/home/HeroRig.tsx): three sources - a database, a document, a
JSON record - each piped into one transform step, a filter, and one line
from the filter on into the phone. Blender builds the solid parts and
the pipes; the browser (lib/three/heroPipeline.ts) lights them and runs
the packets of data through the pipes. The file holds:
    Db           the database: three bevelled discs, stacked
    Doc, Fold    a page with its corner folded over
    DocLines     the page's three lines of text, raised
    Json, Braces a rounded tile carrying a pair of braces
    Node         the transform step: a rounded block
    NodeRim      the red edge round its face (a thin tube)
    Bar_1..3     the filter mark on its face, three bars, each lit apart
    Ports        the collars where the pipes meet the block
    Pipe_*       the glass pipes: db, doc, json into the block, out of it
    Path_*       each pipe's centre line, left to right (lines, not drawn)
Blender's Z is up and -Y faces the viewer; the glTF export turns it into
the web's Y-up, with the faces towards +Z.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(ARGS[0]) if ARGS else os.path.abspath('.')
HERE = os.path.dirname(os.path.abspath(__file__))

SRC_X = -1.95           # the sources' column
ROWS = (1.25, 0.0, -1.25)  # database, document, JSON, top to bottom
DEPTH = (0.25, 0.0, -0.25)  # a little apart in depth, so the pipes converge in 3D
NODE = 0.46             # the transform block's face
NODE_D = 0.24           # and its depth
PORT_Z = (0.075, 0.0, -0.075)
EXIT_X = 1.25           # where the line meets the phone
PIPE_R = 0.011
SAMPLES = 48


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def material(name, color, metallic=0.0, roughness=0.4, emission=None, strength=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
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


def finish(name, bm, mat, axis=1):
    """bmesh -> object: smooth sides and bevels, flat caps (the faces square
    to `axis`), sharp edges round the caps."""
    bm.normal_update()
    for f in bm.faces:
        f.smooth = abs(f.normal[axis]) < 0.98
        if not f.smooth:
            for e in f.edges:
                e.smooth = False
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def rrect(w, h, r, n=6):
    """A rounded rectangle in the X/Z plane, anticlockwise seen from -Y."""
    pts = []
    for cx, cz, a0 in ((w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0),
                       (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def slab(name, profile, y0, y1, mat, at=(0, 0, 0), bevel=0.0, segs=2):
    """A flat profile in X/Z pushed back from y0 to y1, its rims bevelled."""
    bm = bmesh.new()
    vs = [bm.verts.new((x + at[0], y0 + at[1], z + at[2])) for x, z in profile]
    face = bm.faces.new(vs)
    res = bmesh.ops.extrude_face_region(bm, geom=[face])
    moved = [g for g in res['geom'] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=moved)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        bm.normal_update()
        caps = [f for f in bm.faces if abs(f.normal.y) > 0.98]
        rims = list({e for f in caps for e in f.edges})
        bmesh.ops.bevel(bm, geom=rims, offset=bevel, segments=segs, profile=0.5, affect='EDGES')
    return finish(name, bm, mat)


def tube(name, pts, mat, radius=PIPE_R, cyclic=False, sides=1):
    """A round tube along a polyline, through Blender's own curve bevel."""
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = radius
    cu.bevel_resolution = sides
    cu.use_fill_caps = not cyclic
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for p, v in zip(sp.points, pts):
        p.co = (v.x, v.y, v.z, 1)
    sp.use_cyclic_u = cyclic
    ob = link(bpy.data.objects.new(name + '_c', cu))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    bpy.data.objects.remove(ob)
    for f in me.polygons:
        f.use_smooth = True
    me.materials.clear()
    me.materials.append(mat)
    me.name = name
    return link(bpy.data.objects.new(name, me))


def polyline(name, pts, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts, [(i, i + 1) for i in range(len(pts) - 1)], [])
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def cubic(p0, p1, p2, p3, n=SAMPLES):
    out = []
    for i in range(n):
        t = i / (n - 1)
        u = 1 - t
        out.append(p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3)
    return out


bpy.ops.wm.read_factory_settings(use_empty=True)

body = material('DEMLX_Body', (0.42, 0.42, 0.46), metallic=0.5, roughness=0.3)
ink = material('DEMLX_Ink', (0.8, 0.8, 0.84), roughness=0.45)
core = material('DEMLX_Core', (0.06, 0.06, 0.07), metallic=0.5, roughness=0.2)
red = material('DEMLX_Signal', (1, 0.02, 0.02), emission=(1, 0.02, 0.02), strength=3.0)
glass = material('DEMLX_Pipe', (0.7, 0.7, 0.74), roughness=0.1, alpha=0.3)
path_m = material('DEMLX_Path', (1, 0, 0))

# ---------- the database: three discs with a little air between them ----------
bm = bmesh.new()
for k in range(3):
    disc = bmesh.new()
    bmesh.ops.create_cone(disc, cap_ends=True, cap_tris=False, segments=32, radius1=0.24, radius2=0.24, depth=0.13)
    caps = [f for f in disc.faces if len(f.verts) > 4]
    bmesh.ops.bevel(disc, geom=list({e for f in caps for e in f.edges}), offset=0.022, segments=2,
                    profile=0.5, affect='EDGES')
    bmesh.ops.translate(disc, vec=(SRC_X, DEPTH[0], ROWS[0] + (k - 1) * 0.152), verts=disc.verts)
    me = bpy.data.meshes.new('disc')
    disc.to_mesh(me)
    disc.free()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
finish('Db', bm, body, axis=2)

# ---------- the document: a page, a folded corner, three lines ----------
W, H, EAR, T = 0.4, 0.52, 0.13, 0.045
page = [(-W / 2, -H / 2), (W / 2, -H / 2), (W / 2, H / 2 - EAR), (W / 2 - EAR, H / 2), (-W / 2, H / 2)]
at = (SRC_X, DEPTH[1], ROWS[1])
slab('Doc', page, -T / 2, T / 2, body, at=at, bevel=0.01)
slab('Fold', [(W / 2 - EAR, H / 2 - EAR), (W / 2, H / 2 - EAR), (W / 2 - EAR, H / 2)],
     -T / 2 - 0.014, -T / 2 + 0.002, ink, at=at, bevel=0.004, segs=1)
bm = bmesh.new()
for z, w in ((0.03, 0.24), (-0.065, 0.24), (-0.16, 0.155)):
    bar = rrect(w, 0.026, 0.013, n=4)
    left = -0.12 + w / 2
    tmp = slab('line', [(x + left, zz + z) for x, zz in bar], -T / 2 - 0.012, -T / 2 + 0.002, ink, at=at)
    bm.from_mesh(tmp.data)
    bpy.data.objects.remove(tmp)
finish('DocLines', bm, ink)

# ---------- the JSON record: a rounded tile and a pair of braces ----------
at = (SRC_X, DEPTH[2], ROWS[2])
slab('Json', rrect(0.56, 0.4, 0.1), -0.045, 0.045, body, at=at, bevel=0.012)
cu = bpy.data.curves.new('Braces_t', 'FONT')
cu.body = '{ }'
cu.size = 0.3
cu.extrude = 0.009
cu.resolution_u = 3
cu.align_x = 'CENTER'
cu.align_y = 'CENTER'
txt = link(bpy.data.objects.new('Braces_t', cu))
txt.matrix_world = Matrix.Translation((at[0], at[1] - 0.045 - 0.008, at[2])) @ Matrix.Rotation(math.radians(90), 4, 'X')
dg = bpy.context.evaluated_depsgraph_get()
me = bpy.data.meshes.new_from_object(txt.evaluated_get(dg))
me.transform(txt.matrix_world)
bpy.data.objects.remove(txt)
me.materials.clear()
me.materials.append(ink)
me.name = 'Braces'
link(bpy.data.objects.new('Braces', me))

# ---------- the transform step: a rounded block, its red edge, the filter ----------
slab('Node', rrect(NODE, NODE, 0.11), -NODE_D / 2, NODE_D / 2, core, bevel=0.022, segs=3)
rim = [Vector((x, -NODE_D / 2 - 0.006, z)) for x, z in rrect(NODE - 0.03, NODE - 0.03, 0.095, n=8)]
tube('NodeRim', rim, red, radius=0.009, cyclic=True)
for i, (z, w) in enumerate(((0.075, 0.2), (0.0, 0.12), (-0.075, 0.042)), start=1):
    slab(f'Bar_{i}', [(x, zz + z) for x, zz in rrect(w, 0.03, 0.015, n=4)], -NODE_D / 2 - 0.016,
         -NODE_D / 2 + 0.002, red)

# the collars where the pipes meet it: three in on the left, one out on the right
bm = bmesh.new()
for x, z in [(-NODE / 2 - 0.012, pz) for pz in PORT_Z] + [(NODE / 2 + 0.012, 0.0)]:
    c = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=20, radius1=0.032, radius2=0.032, depth=0.04)
    bmesh.ops.rotate(bm, verts=c['verts'], cent=(0, 0, 0), matrix=Matrix.Rotation(math.radians(90), 3, 'Y'))
    bmesh.ops.translate(bm, vec=(x, 0, z), verts=c['verts'])
finish('Ports', bm, body, axis=0)

# ---------- the pipes, and their centre lines ----------
starts = (
    ('db', Vector((SRC_X + 0.22, DEPTH[0], ROWS[0]))),
    ('doc', Vector((SRC_X + 0.18, DEPTH[1], ROWS[1]))),
    ('json', Vector((SRC_X + 0.26, DEPTH[2], ROWS[2]))),
)
for (name, a), pz in zip(starts, PORT_Z):
    b = Vector((-NODE / 2 - 0.02, 0, pz))
    dx = b.x - a.x
    pts = cubic(a, Vector((a.x + dx * 0.52, a.y, a.z)), Vector((a.x + dx * 0.56, b.y, b.z)), b)
    tube(f'Pipe_{name}', pts, glass)
    polyline(f'Path_{name}', pts, path_m)
out = [Vector((NODE / 2 + 0.02 + (EXIT_X - NODE / 2 - 0.02) * i / (SAMPLES - 1), 0, 0)) for i in range(SAMPLES)]
tube('Pipe_out', out, glass, radius=PIPE_R * 1.2)
polyline('Path_out', out, path_m)

os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'hero-pipeline.blend'), compress=True)
props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
want = dict(filepath=os.path.join(OUT, 'hero-pipeline.raw.glb'), export_format='GLB', export_yup=True,
            export_apply=True, export_materials='EXPORT', export_cameras=False, export_lights=False,
            export_extras=False, export_texcoords=False, export_normals=True,
            export_loose_edges=True, export_loose_points=True, use_mesh_edges=True, use_mesh_vertices=True,
            export_animations=False)
bpy.ops.export_scene.gltf(**{k: v for k, v in want.items() if k in props})
tris = sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
print('EXPORTED', want['filepath'], 'faces', tris)
