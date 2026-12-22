"""Amber flacon. Move the softbox across the bevel before the camera settles."""

import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 16
s.cycles.use_denoising = True
s.cycles.transmission_bounces = 8
s.render.resolution_x, s.render.resolution_y = 1280, 720
s.render.resolution_percentage = 100
s.render.fps, s.frame_start, s.frame_end = 24, 1, 72
s.world = bpy.data.worlds.new("Aubergine")
s.world.color = (0.078, 0.035, 0.027)
s.view_settings.view_transform = "AgX"


def finish(name, rgb, roughness, metal=0, transmission=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    p = mat.node_tree.nodes.get("Principled BSDF").inputs
    p["Base Color"].default_value = (*rgb, 1)
    p["Metallic"].default_value = metal
    p["Roughness"].default_value = roughness
    p["Transmission Weight"].default_value = transmission
    p["IOR"].default_value = 1.48
    return mat


def dress(obj, mat, radius):
    obj.data.materials.append(mat)
    edge = obj.modifiers.new("Catch the strip light", "BEVEL")
    edge.width, edge.segments = radius, 8
    obj.modifiers.new("Flat panels", "WEIGHTED_NORMAL")


def cylinder(r, h, base, mat, bevel=0.02):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=96, radius=r, depth=h, location=(0, 0, base + h / 2)
    )
    dress(bpy.context.object, mat, bevel)


def aim(obj, target):
    obj.rotation_euler = (
        (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()
    )


def softbox(pos, w, h, power, tint):
    bpy.ops.object.light_add(type="AREA", location=pos)
    lamp = bpy.context.object
    lamp.data.shape = "RECTANGLE"
    lamp.data.size, lamp.data.size_y = w, h
    lamp.data.energy, lamp.data.color = power, tint
    aim(lamp, (0, 0, 1.3))
    return lamp


gold = finish("Brushed champagne", (0.89, 0.55, 0.19), 0.23, 1)
ebony = finish("Lacquer", (0.015, 0.007, 0.009), 0.18)
glass = finish("Amber", (1, 0.434, 0.075), 0.087, transmission=0.96)
clay = finish("Rose travertine", (0.34, 0.117, 0.082), 0.59)
bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -0.24))
bpy.context.object.data.materials.append(clay)
cylinder(1.67, 0.23, -0.24, clay, 0.045)
cylinder(1.63, 0.01, -0.01, gold, 0.003)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0.93))
bpy.context.object.dimensions = (1.64, 0.82, 1.86)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
dress(bpy.context.object, glass, 0.195)
cylinder(0.308, 0.13, 1.86, gold)
cylinder(0.43, 0.51, 1.99, ebony, 0.047)
cylinder(0.43, 0.021, 2.058, gold, 0.004)
cylinder(0.382, 0.014, 2.5, gold, 0.005)
softbox((-3, -2, 5), 2.6, 4, 490, (1, 0.91, 0.82))
softbox((-0.9, 2.8, 2.5), 2, 2.2, 375, (1, 0.66, 0.32))
strip = softbox((3, 1.5, 2.4), 0.39, 4, 295, (1, 0.91, 0.78))
bpy.ops.object.camera_add()
cam = s.camera = bpy.context.object
cam.data.lens = 65
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 2.8
for f in range(s.frame_start, s.frame_end + 1):
    t = (f - s.frame_start) / (s.frame_end - s.frame_start)
    q = t * t * (3 - 2 * t)
    cam.location = (3.24 - 2.28 * q, -10.44 + 0.74 * q, 3.6 - 1.08 * q)
    aim(cam, (0, 0, 1.22))
    cam.data.dof.focus_distance = (cam.location - Vector((0, -0.38, 1.4))).length
    cam.data.dof.keyframe_insert("focus_distance", frame=f)
    strip.location.y = 1.8 - 4.6 * q
    aim(strip, (0, 0, 1.35))
    for obj in (cam, strip):
        obj.keyframe_insert("location", frame=f)
        obj.keyframe_insert("rotation_euler", frame=f)
s.frame_set(s.frame_start)
