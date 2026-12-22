"""Last boat home. A miniature coast at blue hour."""

import bpy
from math import sin, cos, tau
import bmesh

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
from math import atan, pi
from functools import lru_cache

rng = random.Random(371)
rand = rng.uniform
scene.view_settings.view_transform = "Standard"
scene.camera.location = (0, -40, 8)
scene.camera.rotation_euler = (pi / 2 - atan(0.15), 0, 0)
scene.camera.data.ortho_scale = 16
scene.cycles.samples = 5


@lru_cache(None)
def mat(hexcode, strength=1):
    color = tuple((int(hexcode[i : i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4))
    m = bpy.data.materials.new(hexcode)
    m.use_nodes = True
    e = m.node_tree.nodes.new("ShaderNodeEmission")
    e.inputs[0].default_value = (*color, 1)
    e.inputs[1].default_value = strength
    m.node_tree.links.new(e.outputs[0], m.node_tree.nodes["Material Output"].inputs[0])
    return m


def mesh(name, verts, faces, colors):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    obj = bpy.data.objects.new(name, data)
    scene.collection.objects.link(obj)
    lookup = {}
    for face, c in zip(data.polygons, colors):
        if isinstance(c, str):
            c = mat(c)
        if c not in lookup:
            lookup[c] = len(lookup)
            data.materials.append(c)
        face.material_index = lookup[c]
    return obj


def poly(points, y, color):
    return mesh(
        "Silhouette",
        [(x, y, z) for x, z in points],
        [list(range(len(points)))],
        [color],
    )


def box(x, y, z, w, h, c):
    return poly(
        [(x - w / 2, z), (x + w / 2, z), (x + w / 2, z + h), (x - w / 2, z + h)], y, c
    )


def disk(x, y, z, r, c):
    return poly(
        [(x + r * cos(t * tau / 96), z + r * sin(t * tau / 96)) for t in range(96)],
        y,
        c,
    )


dark = "09152c"
warm = mat("ff9f41", 5)
fire = mat("ffb446", 22)
ice = mat("ffe9bb", 1.08)
# Horizon and thin banks of cloud
for i in range(240):
    t = i / 239
    stops = [(255, 151, 93), (166, 93, 133), (74, 75, 146), (33, 53, 117), (10, 23, 66)]
    k = min(3, int(t * 4))
    c = "".join(
        "%02x" % round(a + (b - a) * (t * 4 - k))
        for a, b in zip(stops[k], stops[k + 1])
    )
    box(0, 22, -1.9 + i * 0.025, 18, 0.026, c)
disk(-3.32, 20, 1.58, 1.24, ice)
for i in range(190):
    x, z = rand(-8, 8), rand(0.15, 3.8)
    if (x + 3.32) ** 2 + (z - 1.58) ** 2 > 1.7:
        disk(x, 20, z, rand(0.004, 0.017), rng.choice(["98afd6", "8191c8", ice]))
for x, z, w in [
    (-5.6, 1.1, 3),
    (-1.3, 0.68, 2.6),
    (6, 1.7, 2.9),
    (-7, 2.35, 2.6),
    (0.9, 2.27, 1.7),
]:
    for i in range(14):
        xx = x + rand(-w, w)
        box(
            xx,
            19,
            z + rand(-0.14, 0.14),
            rand(0.16, 1.75),
            rand(0.008, 0.045),
            rng.choice(
                ["a27ca5", "ab83a6", "dc94a4"] if z < 1.4 else ["57588e", "4a528c"]
            ),
        )
for j, (y, c) in enumerate(
    [(16, "815182"), (14, "514478"), (11, "282f5c"), (9, "19294c")]
):
    ridge = []
    for i in range(201):
        x = -9 + i * 0.09
        z = 0.06 + (
            0.5 + 0.45 * sin(x * 1.5 + j * 2) + 0.16 * sin(3 * x + j) + rand(0, 0.1)
        ) * (0.14 + abs(x + 1) * 0.13)
        ridge.append((x, z))
    poly([(-9, -2)] + ridge + [(9, -2)], y, c)
for i in range(55):
    box(rand(-8, 8), 8.9, rand(0.01, 0.17), rand(0.01, 0.04), rand(0.01, 0.03), warm)
# Faceted sea and two paths of light
verts, faces, colors = [], [], []
nx = 85
for j in range(162):
    y = -20 + 0.195 * j
    for i in range(nx):
        x = -10 + 0.245 * i + rand(-0.09, 0.09)
        verts.append((x, y, rand(-0.034, 0.034) + 0.031 * sin(3 * y + 2 * x)))
        n = len(verts) - 1
        if i == 0 or j == 0:
            continue
        for f in [(n - nx - 1, n - nx, n), (n - nx - 1, n, n - 1)]:
            faces.append(f)
            c = rng.choice(
                ["142952", "122447", "173762", "1b426d", "275281"]
                if y < rand(-10, 0)
                else ["295781", "3a648d", "3b6286", "44668d", "315079"]
            )
            if abs(x + 3.25) < abs(rng.gauss(0, 1.16)) and rand(0, 1) < 0.69:
                c = (
                    rng.choice(["ffbf87", "fd997f", "e98e91", "9c739a", "ffdc9b"])
                    if y > rand(-13, -6)
                    else rng.choice(["996185", "5f5586", "374679"])
                )
            if abs(x - 4.1) < abs(rng.gauss(0, 0.56)) and rand(0, 1) < 0.41:
                c = rng.choice(["f47740", "ffb534", "dc5d39", "9e4944"])
            colors.append(c)
sea = mesh("Water", verts, faces, colors)
sea.shape_key_add(name="Still")
swell = sea.shape_key_add(name="Swell")
for p in swell.data:
    p.co.z += 0.065 * sin(p.co.x * 2 + p.co.y * 5)
for frame in range(1, 98, 8):
    swell.value = 0.5 + 0.5 * cos(tau * (frame - 1) / 32)
    swell.keyframe_insert(data_path="value", frame=frame)


def tower(x, y, z, r, top, h, colors, n=12):
    v = [
        (x + d * cos(tau * i / n), y + d * sin(tau * i / n), b)
        for d, b in [(r, z), (top, z + h)]
        for i in range(n)
    ]
    f = [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)] + [
        tuple(range(n, 2 * n))
    ]
    return mesh(
        "Facet",
        v,
        f,
        [
            colors[
                min(
                    len(colors) - 1,
                    int((1 + cos(tau * (i + 0.5) / n)) * len(colors) / 2),
                )
            ]
            for i in range(n)
        ]
        + [colors[0]],
    )


def rock(x, y, z, r, h):
    data = bpy.data.meshes.new("Basalt")
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
    bm.to_mesh(data)
    bm.free()
    data.update()
    o = bpy.data.objects.new("Basalt", data)
    scene.collection.objects.link(o)
    o.location = (x, y, z)
    o.scale = (r, r * 0.88, h)
    o.rotation_euler.z = rand(0, 6)
    for c in ["060e20", "0e1936", "1b2b4b", "38436a"]:
        o.data.materials.append(mat(c))
    for p in o.data.polygons:
        p.material_index = round(max(0, p.normal.z) * rand(1, 3))


for i in range(125):
    x, y = rand(2, 9), rand(-3, 4)
    h = max(0.08, min(1.75, (x - 2) * 0.67, 1.9 - abs(y - 1) * 0.5))
    rock(x, y, 0, rand(0.38, 1.12), h)
for i in range(32):
    rock(rand(-9, -5.4), rand(-15, -10), 0, rand(0.22, 1.36), rand(0.1, 0.85))
for i in range(22):
    x = rand(5.7, 8.8)
    h = rand(1.1, 3.7)
    for j in range(4):
        tower(
            x,
            2.8,
            1.05 + j * h * 0.17,
            h * (0.17 - j * 0.023),
            0,
            h * 0.49,
            [dark, "0b182b"],
            7,
        )
x = 4.17
y = 0.85
tower(x, y, 1.15, 0.66, 0.53, 0.66, [dark])
white = ["ffdab0", "de9c80", "82617a", "423d63", "2a2851"]
red = ["ff6738", "c13b36", "812536", "4b223e", "311e3d"]
for j in range(5):
    tower(
        x,
        y,
        1.8 + j * 0.54,
        0.5 - j * 0.047,
        0.453 - j * 0.047,
        0.54,
        white if j % 2 == 0 else red,
    )
for z in (2.1, 3.22, 4.24):
    box(x - 0.13, 0.32, z, 0.082, 0.175, warm)
tower(x, y, 4.5, 0.49, 0.49, 0.13, [dark])
tower(x, y, 4.63, 0.303, 0.303, 0.53, [fire])
for i in range(6):
    tower(
        x + 0.31 * cos(tau * i / 6),
        y + 0.31 * sin(tau * i / 6),
        4.63,
        0.024,
        0.024,
        0.54,
        [dark],
    )
tower(x, y, 5.16, 0.51, 0.04, 0.39, red)
tower(x, y, 5.53, 0.029, 0.014, 0.33, [dark])
disk(x, 0.82, 5.86, 0.045, warm)
for i in range(10):
    tower(
        x + 0.45 * cos(tau * i / 10),
        y + 0.45 * sin(tau * i / 10),
        4.6,
        0.014,
        0.014,
        0.2,
        [dark],
    )
tower(x, y, 4.79, 0.47, 0.47, 0.025, [dark])
# Keeper's cottage
box(5.44, -0.32, 1.18, 1.49, 0.89, "52273d")
poly([(4.56, 2.02), (4.98, 2.55), (5.91, 2.55), (6.32, 2.02)], -0.36, "bc3b32")
for i in range(4):
    box(4.93 + 0.32 * i, -0.38, 1.54, 0.17, 0.28, warm)
# Sweeping beam, fading with distance
beam = bpy.data.materials.new("Beacon")
beam.use_nodes = True
nodes = beam.node_tree.nodes
nodes.clear()
link = beam.node_tree.links.new
mix = nodes.new("ShaderNodeMixShader")
em = nodes.new("ShaderNodeEmission")
em.inputs[0].default_value = (1, 0.48, 0.12, 1)
sep = nodes.new("ShaderNodeSeparateXYZ")
link(nodes.new("ShaderNodeTexCoord").outputs["Generated"], sep.inputs[0])
power = nodes.new("ShaderNodeMath")
power.operation = "MULTIPLY"
power.inputs[1].default_value = 0.49
link(sep.outputs[0], power.inputs[0])
link(power.outputs[0], mix.inputs[0])
link(nodes.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
link(em.outputs[0], mix.inputs[2])
link(mix.outputs[0], nodes.new("ShaderNodeOutputMaterial").inputs[0])
ray = poly([(0, 0.05), (-10, -4.0), (-10, -5.84), (0, -0.05)], 0, beam)
ray.location = (x, 0.12, 4.9)
# Rigged skiff
boat = bpy.data.objects.new("Homeward", None)
scene.collection.objects.link(boat)


def sail(o):
    o.parent = boat


sail(
    poly(
        [(-1.09, 0.32), (0.96, 0.32), (1.24, 0.44), (0.87, 0.03), (-0.83, 0.03)],
        0,
        dark,
    )
)
sail(box(0.04, 0, 0.2, 0.044, 2.36, dark))
sail(poly([(0.08, 2.42), (0.08, 0.52), (1.02, 0.46), (0.65, 1.12)], -0.02, "ffd38d"))
sail(
    poly(
        [(-0.02, 2.35), (-0.26, 1.93), (-0.7, 1.31), (-0.99, 0.56), (-0.05, 0.46)],
        -0.02,
        "ef633b",
    )
)
sail(
    poly(
        [(-0.02, 2.35), (-0.26, 1.93), (-0.7, 1.31), (-0.99, 0.56), (-0.74, 0.59)],
        -0.04,
        "ff993e",
    )
)
sail(poly([(0.04, 2.55), (-0.65, 2.46), (0.04, 2.34)], -0.05, "fa4231"))
sail(box(-0.56, -0.1, 0.31, 0.42, 0.18, dark))
sail(disk(-0.6, -0.12, 0.42, 0.061, fire))
sail(box(0.81, -0.1, 0.27, 0.02, 0.34, dark))
sail(disk(0.82, -0.12, 0.59, 0.049, fire))
for f in range(1, 98, 4):
    phase = tau * (f - 1) / 96
    boat.location = (-2.58 + 0.94 * (f - 1) / 96, -8, 0.05 + 0.052 * sin(phase * 3))
    boat.rotation_euler.y = 0.047 * cos(phase * 3)
    boat.keyframe_insert(data_path="location", frame=f)
    boat.keyframe_insert(data_path="rotation_euler", frame=f)
    ray.rotation_euler.y = 0.19 * sin(phase)
    ray.keyframe_insert(data_path="rotation_euler", frame=f)
for i in range(8):
    x, z = rand(-1.8, 1.2), rand(1.7, 2.82)
    w = rand(0.06, 0.18)
    poly(
        [
            (x - w, z),
            (x - 0.3 * w, z - 0.18 * w),
            (x, z - 0.5 * w),
            (x + w * 0.4, z - 0.13 * w),
            (x + w, z),
            (x, z - 0.74 * w),
        ],
        14,
        dark,
    )
