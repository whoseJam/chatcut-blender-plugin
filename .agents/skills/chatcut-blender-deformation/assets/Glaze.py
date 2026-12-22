"""A strand of caramel folding onto a shortbread. Art-directed, no fluid cache."""

from math import cos, exp, pi, sin, sqrt
import bpy
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 16
s.cycles.use_denoising = True
s.cycles.transmission_bounces = 7
s.render.resolution_x, s.render.resolution_y = 1280, 720
s.render.resolution_percentage = 100
s.render.fps, s.frame_start, s.frame_end = 24, 1, 72
s.world = bpy.data.worlds.new("Honey")
s.world.color = (0.24, 0.114, 0.039)
s.view_settings.view_transform = "AgX"
TOP = 0.36


def material(name, rgb, rough, transmission=0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    p = mat.node_tree.nodes.get("Principled BSDF").inputs
    p["Base Color"].default_value = (*rgb, 1)
    p["Roughness"].default_value = rough
    p["Transmission Weight"].default_value = transmission
    p["IOR"].default_value = 1.47
    return mat


crumb = material("Biscuit", (0.503, 0.184, 0.039), 0.73)
nodes = crumb.node_tree.nodes
noise = nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value = 76
bump = nodes.new("ShaderNodeBump")
bump.inputs["Strength"].default_value = 0.56
bump.inputs["Distance"].default_value = 0.052
crumb.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
crumb.node_tree.links.new(
    bump.outputs["Normal"], nodes["Principled BSDF"].inputs["Normal"]
)
bpy.ops.mesh.primitive_cylinder_add(
    vertices=128, radius=1.6, depth=TOP, location=(0, 0, TOP / 2)
)
base = bpy.context.object
base.data.materials.append(crumb)
edge = base.modifiers.new("Baked lip", "BEVEL")
edge.width, edge.segments = 0.084, 6
base.modifiers.new("Flat top", "WEIGHTED_NORMAL")
bpy.ops.mesh.primitive_plane_add(size=45)
bpy.context.object.data.materials.append(
    material("Coffee", (0.092, 0.024, 0.013), 0.39)
)
syrup = material("Caramel", (1, 0.345, 0.026), 0.063, 0.83)


def pool(a, u, t):
    r = (
        (0.162 + 0.65 * sqrt(t))
        * (1 + 0.06 * sin(a * 5 + t) + 0.027 * cos(8 * a))
        * sin(pi * u) ** 0.73
    )
    return r * cos(a), r * sin(a), TOP + 0.056 - 0.109 * cos(pi * u)


def strand(a, u, t):
    h = 1.45 * u * u
    phase = 14 * t - 39 * h
    offset = 0.104 * exp(-5.3 * h)
    r = 0.047 + 0.041 * exp(-16 * h)
    return (
        r * cos(a) + offset * cos(phase),
        r * sin(a) + offset * sin(phase),
        TOP + 0.099 + h,
    )


def bake(name, shape, n, m):
    # All samples share the same ring connectivity and vertex order.
    def coords(f):
        t = (f - s.frame_start) / (s.frame_end - s.frame_start)
        return [shape(2 * pi * i / n, j / m, t) for j in range(m + 1) for i in range(n)]

    faces = []
    for j in range(m):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            faces.append((a, b, b + n, a + n))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(coords(s.frame_start), [], faces)
    mesh.materials.append(syrup)
    mesh.polygons.foreach_set("use_smooth", [True] * len(faces))
    obj = bpy.data.objects.new(name, mesh)
    s.collection.objects.link(obj)
    for f in range(s.frame_start, s.frame_end + 1):
        key = obj.shape_key_add(name=f"F{f}", from_mix=False)
        keys = mesh.shape_keys
        keys.use_relative = False
        key.data.foreach_set("co", [v for p in coords(f) for v in p])
        keys.eval_time = key.frame
        keys.keyframe_insert("eval_time", frame=f)


bake("Pool", pool, 80, 18)
bake("Strand", strand, 28, 64)
focus = Vector((0, 0, TOP + 0.26))
for pos, w, h, power in [
    ((-2, 2, 3), 2.6, 1.2, 205),
    ((2, -1, 2), 0.18, 2.3, 79),
    ((-2, -1, 1), 0.16, 1.6, 45),
]:
    bpy.ops.object.light_add(type="AREA", location=pos)
    light = bpy.context.object
    light.data.shape = "RECTANGLE"
    light.data.size, light.data.size_y, light.data.energy = w, h, power
    light.rotation_euler = (focus - light.location).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add(location=(0.45, -4.5, 1.88))
cam = s.camera = bpy.context.object
cam.rotation_euler = (focus - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.lens = 68
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = (cam.location - focus).length
cam.data.dof.aperture_fstop = 1.5
s.frame_set(s.frame_start)
