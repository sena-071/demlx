"""DEMLX - the home hero's deep network, in three dimensions.

Run headless from the web/ folder:
    blender -b --factory-startup --python design/blender/hero_network.py -- <out-dir>

The same idea as the flat drawing it replaces (features/home/DeepNet.tsx):
data arrives from the phone onto a stack of feature maps where a kernel
steps across the front map, runs forward through two hidden layers, and
ends in two classes. In 3D each layer is a plane of neurons, so the
layers recede in depth instead of sitting in a row.

Blender builds the parts and the layout; the browser (lib/three/
heroNetwork.ts) instances the neuron, lights the layers and runs the
pulses. The file holds:
    MapTile      one feature map: a thin bevelled glass tile (used x3)
    MapGrid      the front map's 6 x 6 grid (lines)
    Kernel       the 3 x 3 kernel's frame (lines)
    Neuron       one neuron: a smooth low-poly sphere, radius 1 (instanced)
    Layer_1..3   where the neurons sit (points only)
    Links_0..3   the connections into each layer, as gentle curves (lines)
    Feed         the line from the phone onto the maps (lines)
Blender's Z is up; the glTF export turns it into the web's Y-up.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(ARGS[0]) if ARGS else os.path.abspath('.')
HERE = os.path.dirname(os.path.abspath(__file__))

MAP_X, MAP_SIZE, MAP_DEPTH = -1.45, 0.95, 0.12
LAYERS = [  # x, columns (depth, along Y), rows (height, along Z), spacing y, spacing z
    (-0.25, 4, 4, 0.36, 0.42),
    (0.75, 3, 3, 0.36, 0.42),
    (1.6, 1, 2, 0.0, 0.62),
]
SAMPLES = 18  # points per connection curve


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def material(name, color, metallic=0.0, roughness=0.4, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    p = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Metallic'].default_value = metallic
    p.inputs['Roughness'].default_value = roughness
    if emission:
        key = 'Emission Color' if 'Emission Color' in p.inputs else 'Emission'
        p.inputs[key].default_value = (*emission, 1)
        p.inputs['Emission Strength'].default_value = strength
    return m


def lines(name, polylines, mat):
    verts, edges = [], []
    for pl in polylines:
        base = len(verts)
        verts.extend(pl)
        edges.extend((base + i, base + i + 1) for i in range(len(pl) - 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, edges, [])
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def points(name, pts, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata(pts, [], [])
    me.materials.append(mat)
    return link(bpy.data.objects.new(name, me))


def curve(a, b, lift=0.0):
    """A soft S from a to b, flattening at both ends, as SAMPLES points."""
    out = []
    for i in range(SAMPLES):
        t = i / (SAMPLES - 1)
        e = t * t * (3 - 2 * t)  # ease the cross-axis move
        p = Vector((a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * e, a.z + (b.z - a.z) * e))
        p.z += math.sin(t * math.pi) * lift
        out.append(p)
    return out


bpy.ops.wm.read_factory_settings(use_empty=True)

glass = material('DEMLX_MapGlass', (0.08, 0.08, 0.09), metallic=0.3, roughness=0.15)
grid_m = material('DEMLX_Grid', (0.6, 0.6, 0.64))
red = material('DEMLX_Signal', (1, 0.02, 0.02), emission=(1, 0.02, 0.02), strength=3.0)
neuron_m = material('DEMLX_Neuron', (0.85, 0.85, 0.88), metallic=0.2, roughness=0.35)
edge_m = material('DEMLX_Edge', (0.5, 0.5, 0.54))

# one feature map: a thin tile with bevelled edges, facing the phone (-X)
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(0.03, MAP_SIZE, MAP_SIZE), verts=bm.verts)
bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.012, segments=2, affect='EDGES')
me = bpy.data.meshes.new('MapTile')
bm.to_mesh(me)
bm.free()
me.materials.append(glass)
link(bpy.data.objects.new('MapTile', me)).location = (MAP_X, 0, 0)

# the front map's grid, and the 3 x 3 kernel's frame (at its first cell)
half, cell = MAP_SIZE / 2, MAP_SIZE / 6
grid = []
for i in range(1, 6):
    o = -half + i * cell
    grid.append([Vector((MAP_X - 0.018, o, -half)), Vector((MAP_X - 0.018, o, half))])
    grid.append([Vector((MAP_X - 0.018, -half, o)), Vector((MAP_X - 0.018, half, o))])
lines('MapGrid', grid, grid_m)
k0, k1 = -half, -half + cell * 3
lines('Kernel', [[Vector((MAP_X - 0.024, y, z)) for y, z in ((k0, k1), (k1, k1), (k1, k0), (k0, k0), (k0, k1))]], red)

# the neuron: a smooth sphere of radius 1, instanced by the browser
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
me = bpy.data.meshes.new('Neuron')
bm.to_mesh(me)
bm.free()
for p in me.polygons:
    p.use_smooth = True
me.materials.append(neuron_m)
link(bpy.data.objects.new('Neuron', me)).location = (0, 0, -5)

# where the neurons sit
layers = []
for n, (x, cols, rows, sy, sz) in enumerate(LAYERS, start=1):
    pts = []
    for c in range(cols):
        for r in range(rows):
            y = (c - (cols - 1) / 2) * sy
            z = (r - (rows - 1) / 2) * sz
            pts.append(Vector((x, y, z)))
    layers.append(pts)
    points(f'Layer_{n}', pts, neuron_m)

# the connections: from the back face of the maps into layer 1, then every
# neuron to every neuron of the next layer, as soft curves
exit_point = Vector((MAP_X + MAP_DEPTH * 2 + 0.05, 0, 0))
lines('Links_0', [curve(exit_point, p) for p in layers[0]], edge_m)
for n in range(len(layers) - 1):
    lines(f'Links_{n + 1}', [curve(a, b, lift=0.0) for a in layers[n] for b in layers[n + 1]], edge_m)

# the feed from the phone (the scene's left edge) onto the maps
lines('Feed', [curve(Vector((-2.55, 0, -0.05)), Vector((MAP_X - 0.03, 0, 0)))], red)

os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'hero-network.blend'), compress=True)
props = bpy.ops.export_scene.gltf.get_rna_type().properties.keys()
want = dict(filepath=os.path.join(OUT, 'hero-network.raw.glb'), export_format='GLB', export_yup=True,
            export_apply=True, export_materials='EXPORT', export_cameras=False, export_lights=False,
            export_extras=False, export_texcoords=False, export_normals=True,
            export_loose_edges=True, export_loose_points=True, use_mesh_edges=True, use_mesh_vertices=True,
            export_animations=False)
bpy.ops.export_scene.gltf(**{k: v for k, v in want.items() if k in props})
print('EXPORTED', want['filepath'])
