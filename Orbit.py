"""An eclipse inside an animated brass astrolabe."""

import bpy
from math import sin, cos, tau

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 4
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 0
scene.render.resolution_x, scene.render.resolution_y = 1600, 900
scene.render.resolution_percentage = 100
scene.frame_end, scene.render.fps = 96, 24
scene.world = bpy.data.worlds.new("Ink")
scene.world.color = (0.002, 0.004, 0.018)
bpy.ops.object.camera_add(location=(0, 0, 11))
scene.camera = bpy.context.object
scene.camera.data.type = "ORTHO"
scene.camera.data.ortho_scale = 13.5
scene.use_nodes = True
nodes = scene.node_tree.nodes
nodes.clear()
glow = nodes.new("CompositorNodeGlare")
glow.glare_type = "FOG_GLOW"
glow.quality = "HIGH"
scene.node_tree.links.new(nodes.new("CompositorNodeRLayers").outputs[0], glow.inputs[0])
scene.node_tree.links.new(
    glow.outputs[0], nodes.new("CompositorNodeComposite").inputs[0]
)

import random

rng = random.Random(24)
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.frame_end = 72
scene.camera.data.ortho_scale = 12.8
scene.world.color = (0.003, 0.004, 0.008)
scene.cycles.samples = 6


def light(name, rgb, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    shader = m.node_tree.nodes.new("ShaderNodeEmission")
    shader.inputs[0].default_value = (*rgb, 1)
    shader.inputs[1].default_value = strength
    m.node_tree.links.new(
        shader.outputs[0], m.node_tree.nodes.get("Material Output").inputs[0]
    )
    return m


gold = light("Solar", (1, 0.26, 0.025), 7)
ivory = light("Lunar", (1, 0.79, 0.45), 4)
bronze = light("Patina", (0.42, 0.12, 0.035), 1)
ink = light("Eclipse", (0.003, 0.004, 0.008), 1)
bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1.38)
bpy.context.object.data.materials.append(ink)


def ring(radius, width, material, tilt=0, roll=0, turns=0, count=1, fill=1):
    curve = bpy.data.curves.new("Orbit", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = width
    curve.bevel_resolution = 1
    for j in range(count):
        line = curve.splines.new("POLY")
        steps = max(2, 360 // count)
        line.points.add(steps)
        for i, point in enumerate(line.points):
            t = tau * (j + i / steps * fill) / count
            point.co = (radius * cos(t), radius * sin(t), 0, 1)
    curve.materials.append(material)
    obj = bpy.data.objects.new("Orbit", curve)
    scene.collection.objects.link(obj)
    obj.rotation_mode = "ZXY"
    obj.rotation_euler = (tilt, 0, roll)
    if turns:
        obj.rotation_euler.z = roll
        for f in range(1, 74, 3):
            obj.rotation_euler.z = roll + turns * tau * (f - 1) / 72
            obj.keyframe_insert(data_path="rotation_euler", frame=f)
    return obj


ring(1.38, 0.048, gold)
ring(1.44, 0.009, ivory)
for i in range(22):
    ring(
        rng.uniform(1.46, 1.79),
        0.004,
        bronze,
        0,
        rng.random() * 6,
        0,
        rng.randint(4, 19),
        rng.random(),
    )
for i in range(3):
    for offset, width, mat, count, fill in [
        (0, 0.008, ivory, 1, 1),
        (0.08, 0.018, gold, 70, 0.34),
        (0.17, 0.01, bronze, 1, 1),
    ]:
        ring(
            3.8 + i * 0.54 + offset,
            width,
            mat,
            1.24 + i * 0.07,
            0.47 - i * 0.45,
            0,
            count,
            fill,
        )
for radius, count, turns in [(2.2, 84, 1), (2.7, 4, -1), (2.78, 160, 1), (3.25, 8, 1)]:
    ring(
        radius,
        0.012 if count < 10 else 0.022,
        bronze if count > 10 else gold,
        0,
        0,
        turns / count,
        count,
        0.6,
    )
for i in range(3):
    r = 1.92 + i * 0.52
    parent = ring(r, 0.005, bronze, 0, i * 2.1, 1 if i == 1 else -1)
    bpy.ops.mesh.primitive_ico_sphere_add(
        subdivisions=3, radius=0.075, location=(r, 0, 0)
    )
    moon = bpy.context.object
    moon.parent = parent
    moon.data.materials.append(ivory)
for size, mat in [(0.006, ivory), (0.014, bronze)]:
    dust = bpy.data.curves.new("Dust", "CURVE")
    dust.dimensions = "3D"
    dust.bevel_depth = size
    for i in range(900):
        x, y = rng.uniform(-6.5, 6.5), rng.uniform(-3.6, 3.6)
        line = dust.splines.new("POLY")
        line.points.add(1)
        line.points[0].co = (x, y, -6, 1)
        line.points[1].co = (x + 0.008, y + 0.008, -6, 1)
    dust.materials.append(mat)
    scene.collection.objects.link(bpy.data.objects.new("Dust", dust))
