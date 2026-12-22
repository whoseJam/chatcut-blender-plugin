"""Assembly, contact, release. One action and three cameras on the same clock."""

from math import cos, pi, sin
import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 10
s.cycles.use_denoising = True
s.render.resolution_x, s.render.resolution_y = 1280, 720
s.render.resolution_percentage = 100
s.render.fps, s.frame_start, s.frame_end = 24, 1, 96
s.world = bpy.data.worlds.new("Ink")
s.world.color = (0.008, 0.014, 0.041)


def finish(name, rgb, metal, glow=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    p = mat.node_tree.nodes.get("Principled BSDF").inputs
    p["Base Color"].default_value = (*rgb, 1)
    p["Metallic"].default_value = metal
    p["Roughness"].default_value = 0.29
    p["Emission Color"].default_value = (*rgb, 1)
    p["Emission Strength"].default_value = glow
    return mat


def aim(o, point):
    o.rotation_euler = (Vector(point) - o.location).to_track_quat("-Z", "Y").to_euler()


dark = finish("Slate", (0.02, 0.045, 0.09), 0.44)
bronze = finish("Copper", (0.86, 0.24, 0.059), 0.84)
teal = finish("Charged", (0.016, 0.81, 0.9), 0.14, 2.8)
bpy.ops.mesh.primitive_plane_add(size=300)
bpy.context.object.data.materials.append(dark)
for radius, tube, z, mat in [
    (1.16, 0.084, 0.091, bronze),
    (0.87, 0.014, 0.02, teal),
    (1.92, 0.012, 0.02, bronze),
]:
    bpy.ops.mesh.primitive_torus_add(
        major_segments=96, major_radius=radius, minor_radius=tube, location=(0, 0, z)
    )
    bpy.context.object.data.materials.append(mat)
for i in range(36):
    a = i * pi / 18
    bpy.ops.mesh.primitive_cube_add(
        size=1, location=(1.48 * cos(a), 1.48 * sin(a), 0.033)
    )
    tick = bpy.context.object
    tick.scale = (0.31 if i % 3 == 0 else 0.14, 0.035, 0.06)
    tick.rotation_euler.z = a
    tick.data.materials.append(teal if i % 9 == 0 else bronze)

bpy.ops.mesh.primitive_ico_sphere_add(
    radius=0.36, subdivisions=2, location=(0, 0, 1.06)
)
core = bpy.context.object
core.data.materials.append(teal)
for i in range(3):
    bpy.ops.mesh.primitive_torus_add(
        major_segments=96, major_radius=0.56 + i * 0.171, minor_radius=0.048
    )
    ring = bpy.context.object
    ring.data.materials.append(bronze)
    ring.data.polygons.foreach_set("use_smooth", [True] * len(ring.data.polygons))
    for f in range(s.frame_start, s.frame_end + 1):
        t = min(1, max(0, (f - 6 * i - 2) / 38))
        q = t * t * (3 - 2 * t)
        ring.location.z = 1.06 + (1 - q) * (0.64 + i * 0.44)
        ring.rotation_euler = (
            q * (i - 1) * 0.98,
            0.21 * sin(f * 0.067 + i),
            f * 0.042 + i * 0.72,
        )
        ring.keyframe_insert("location", frame=f)
        ring.keyframe_insert("rotation_euler", frame=f)

for pos, rgb, energy in [
    ((-3, -3, 5), (0.54, 0.75, 1), 500),
    ((3, 1, 4), (1, 0.52, 0.29), 430),
]:
    bpy.ops.object.light_add(type="AREA", location=pos)
    panel = bpy.context.object
    panel.data.size, panel.data.color, panel.data.energy = 3, rgb, energy
    aim(panel, (0, 0, 1))

# The marker frame belongs to the new camera. Leave object keys uninterrupted.
shots = [
    (1, "Assemble", (4, -7, 4.1), (0, 0, 1.39), 42),
    (33, "Engage", (1, -4, 1.9), (0, 0, 1.06), 53),
    (61, "Reveal", (2.2, -4.1, 6.9), (0, 0, 0.74), 48),
]
for start, name, pos, target, lens in shots:
    bpy.ops.object.camera_add(location=pos)
    cam = bpy.context.object
    cam.name, cam.data.lens = name, lens
    aim(cam, target)
    s.timeline_markers.new(name, frame=start).camera = cam
    if start == s.frame_start:
        s.camera = cam
s.frame_set(s.frame_start)
