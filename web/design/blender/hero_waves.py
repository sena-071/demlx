"""DEMLX - the home hero's picture on phones: red data waves.

Run headless from the web/ folder:
    blender -b --factory-startup --python design/blender/hero_waves.py -- <out-dir>

A phone gets no 3D scene in the hero (it would cost battery and a large
download for a few seconds of looking). Instead it gets this still,
rendered once here: a field of fine red lines rising and falling like a
signal, receding into the distance, with a few packets of data riding
along every sixth line. The page adds only a slow drift on top.

Renders <out-dir>/hero-waves-dark.png and -light.png at 1080 x 1500;
tools/post.py adds the glow and writes the WebP the site serves.
Saves design/blender/hero-waves.blend, editable by hand.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = os.path.abspath(ARGS[0]) if ARGS else os.path.abspath('.')
HERE = os.path.dirname(os.path.abspath(__file__))

LINES, POINTS = 46, 150
WIDTH, DEPTH = 9.0, 10.0


def height(x, y):
    """The signal: three waves at different scales, calmer far away."""
    calm = 1 - 0.45 * (y / DEPTH)
    return calm * (0.42 * math.sin(0.85 * x + 0.62 * y)
                   + 0.22 * math.sin(1.7 * x - 0.45 * y + 1.3)
                   + 0.09 * math.sin(3.3 * x + 1.7 * y + 0.4))


def emission(name, strength):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (1.0, 0.004, 0.004, 1)
    em.inputs['Strength'].default_value = strength
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(em.outputs['Emission'], out.inputs['Surface'])
    return m


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

for i in range(LINES):
    y = DEPTH * (i / (LINES - 1)) ** 1.35          # closer together far away
    near = 1 - y / DEPTH
    cu = bpy.data.curves.new(f'Wave_{i:02d}', 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = 0.0024 + 0.0024 * near
    cu.bevel_resolution = 1
    sp = cu.splines.new('POLY')
    sp.points.add(POINTS - 1)
    for k in range(POINTS):
        x = -WIDTH / 2 + WIDTH * k / (POINTS - 1)
        sp.points[k].co = (x, y, height(x, y), 1)
    cu.materials.append(emission(f'Wave_{i:02d}', 0.22 + 1.25 * near ** 1.8))
    scene.collection.objects.link(bpy.data.objects.new(f'Wave_{i:02d}', cu))

    # packets of data riding every sixth line
    if i % 6 == 2:
        packet = emission(f'Packet_{i:02d}', 3.0 + 2.5 * near)
        for k in range(5):
            x = -WIDTH / 2 + WIDTH * ((k + 0.37 * i) % 5 + 0.5) / 5
            bpy.ops.mesh.primitive_uv_sphere_add(segments=10, ring_count=6, radius=0.012 + 0.012 * near,
                                                 location=(x, y, height(x, y)))
            bpy.context.object.data.materials.append(packet)

cam_data = bpy.data.cameras.new('Camera')
cam_data.sensor_fit = 'VERTICAL'
cam_data.angle_y = math.radians(46)
cam = bpy.data.objects.new('Camera', cam_data)
scene.collection.objects.link(cam)
cam.location = (0.0, -2.4, 1.35)
cam.rotation_euler = (Vector((0, 4.2, -0.35)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 1080, 1500
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'

world = bpy.data.worlds.new('World')
scene.world = world
try:
    world.use_nodes = True
except Exception:
    pass
bg = world.node_tree.nodes['Background']

os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'hero-waves.blend'), compress=True)
for theme, rgb in (('dark', 0x0A0A0B), ('light', 0xF6F6F7)):
    srgb = [((rgb >> s) & 255) / 255 for s in (16, 8, 0)]
    bg.inputs['Color'].default_value = (*[c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb], 1)
    scene.render.filepath = os.path.join(OUT, f'hero-waves-{theme}.png')
    bpy.ops.render.render(write_still=True)
    print('RENDERED', scene.render.filepath)
