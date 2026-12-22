"""Chromatic trefoil made from animated optical fibres."""

import bpy
from math import sin, cos, tau
from mathutils import Vector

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


def path(t):
    return Vector(
        (1.26 * (sin(t) + 2 * sin(2 * t)), cos(t) - 2 * cos(2 * t), -sin(3 * t))
    )


def strand(k):
    curve = bpy.data.curves.new("Optic", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 0.007 if k % 5 else 0.021
    curve.bevel_resolution = 1
    poly = curve.splines.new("POLY")
    poly.points.add(479)
    poly.use_cyclic_u = True
    a = tau * k / 96
    for i, p in enumerate(poly.points):
        t = tau * i / 480
        tangent = (path(t + 0.001) - path(t - 0.001)).normalized()
        side = tangent.cross(Vector((0, 0, 1))).normalized()
        phi = a + 4 * t
        radius = 0.54 + 0.17 * cos(3 * t + a * 3) + 0.08 * cos(12 * t)
        center = path(t) + radius * (cos(phi) * side + sin(phi) * tangent.cross(side))
        p.co = (*center, 1)
    obj = bpy.data.objects.new("Filament", curve)
    scene.collection.objects.link(obj)
    obj.location.y = 0.35
    mat = bpy.data.materials.new("Spectral")
    mat.use_nodes = True
    n = mat.node_tree.nodes
    n.clear()
    link = mat.node_tree.links.new
    emission = n.new("ShaderNodeEmission")
    emission.inputs[1].default_value = (
        5 if k % 13 == 0 else 0.18 + 1.7 * (0.5 + 0.5 * sin(a * 5)) ** 3
    )
    link(emission.outputs[0], n.new("ShaderNodeOutputMaterial").inputs[0])
    ramp = n.new("ShaderNodeValToRGB")
    stops = ramp.color_ramp.elements
    stops[0].color = (0.005, 0.15, 1, 1)
    stops[1].color = (1, 0.44, 0.035, 1)
    for u, c in [
        (0.17, (0.01, 1, 1)),
        (0.4, (0.035, 0.06, 1)),
        (0.56, (0.42, 0.01, 1)),
        (0.76, (1, 0.009, 0.18)),
    ]:
        stops.new(u).color = (*c, 1)
    offset = n.new("ShaderNodeMath")
    offset.operation = "ADD"
    for f in range(1, 98, 4):
        offset.inputs[1].default_value = 0.17 * sin(
            tau * (f - 1) / 96 + a
        ) + 0.06 * sin(3 * a)
        offset.inputs[1].keyframe_insert(data_path="default_value", frame=f)
        obj.rotation_euler.y = 0.32 * sin(tau * (f - 1) / 96)
        obj.rotation_euler.x = 0.28 * cos(tau * (f - 1) / 96)
        obj.keyframe_insert(data_path="rotation_euler", frame=f)
    sep = n.new("ShaderNodeSeparateXYZ")
    link(n.new("ShaderNodeTexCoord").outputs["Generated"], sep.inputs[0])
    link(sep.outputs[0], offset.inputs[0])
    link(offset.outputs[0], ramp.inputs[0])
    link(ramp.outputs[0], emission.inputs[0])
    curve.materials.append(mat)


for k in range(96):
    strand(k)
