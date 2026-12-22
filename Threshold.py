"""Threshold — a signal at the edge of a flooded caldera. Blender 4.5 LTS."""

import bpy
import bmesh
import random
from math import sin, cos, tau
from mathutils import Vector, noise

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"
s.cycles.samples = 10
s.cycles.use_denoising = True
s.cycles.max_bounces = 3
s.cycles.diffuse_bounces = 1
s.cycles.glossy_bounces = 2
s.cycles.sample_clamp_indirect = 5
s.render.resolution_x, s.render.resolution_y = 1600, 900
s.render.resolution_percentage = 100
s.frame_end, s.render.fps = 96, 24
s.view_settings.exposure = -1.3
s.view_settings.look = "AgX - Medium High Contrast"
rng = random.Random(332)
R = rng.uniform
pick = rng.choice
noise.seed_set(9)


def link(tree, a, b):
    tree.links.new(a, b)


def node(tree, k):
    return tree.nodes.new("ShaderNode" + k)


def obj(name, data=None):
    o = bpy.data.objects.new(name, data)
    s.collection.objects.link(o)
    return o


def material(name, col, metal=0, rough=0.6, glow=0, bump=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    tr = m.node_tree
    bs = tr.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*col, 1)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if glow:
        bs.inputs["Emission Color"].default_value = (*col, 1)
        bs.inputs["Emission Strength"].default_value = glow
    if bump:
        tc = node(tr, "TexCoord")
        tex = node(tr, "TexNoise")
        tex.inputs["Scale"].default_value = bump[0]
        tex.inputs["Detail"].default_value = 6
        tex.inputs["Roughness"].default_value = 0.68
        link(tr, tc.outputs["Object"], tex.inputs["Vector"])
        b = node(tr, "Bump")
        b.inputs["Strength"].default_value = bump[1]
        b.inputs["Distance"].default_value = bump[2]
        link(tr, tex.outputs["Fac"], b.inputs["Height"])
        link(tr, b.outputs[0], bs.inputs["Normal"])
    return m


def mesh(name, v, f, mats, ids=None):
    data = bpy.data.meshes.new(name)
    data.from_pydata(v, [], f)
    for m in mats:
        data.materials.append(m)
    if ids is not None:
        data.polygons.foreach_set("material_index", ids)
    data.update()
    return obj(name, data)


def faces(w, h):
    return [
        (i, i + 1, i + w + 1, i + w)
        for j in range(h - 1)
        for i in range(j * w, (j + 1) * w - 1)
    ]


bpy.ops.object.camera_add(location=(0, -22, 2.85))
cam = s.camera = bpy.context.object
cam.data.lens = 29.7
cam.data.clip_end = 600
for frame, x, y in [(1, -0.45, -23), (97, 0.6, -20.5)]:
    cam.location = (x, y, 2.1)
    cam.rotation_euler = (
        (Vector((0.1, 40, 10.3)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.keyframe_insert(data_path="location", frame=frame)
    cam.keyframe_insert(data_path="rotation_euler", frame=frame)
# Cold atmospheric perspective and a backlit bank of clouds
s.world = bpy.data.worlds.new("North")
s.world.use_nodes = True
s.world.node_tree.nodes["Background"].inputs[0].default_value = (0.085, 0.18, 0.28, 1)
s.world.node_tree.nodes["Background"].inputs[1].default_value = 0.38
sky = material("Storm", (0.1, 0.2, 0.3))
tr = sky.node_tree
tex = node(tr, "TexNoise")
tex.inputs["Scale"].default_value = 3.6
tex.inputs["Detail"].default_value = 8
tex.inputs["Roughness"].default_value = 0.67
ramp = node(tr, "ValToRGB")
r = ramp.color_ramp
r.elements[0].position = 0.36
r.elements[0].color = (0.012, 0.028, 0.058, 1)
r.elements[1].position = 0.72
r.elements[1].color = (1.7, 2.45, 2.7, 1)
r.elements.new(0.49).color = (0.072, 0.157, 0.23, 1)
em = node(tr, "Emission")
link(tr, tex.outputs[0], ramp.inputs[0])
link(tr, ramp.outputs[0], em.inputs[0])
link(tr, em.outputs[0], tr.nodes["Material Output"].inputs[0])
sky.use_backface_culling = False
sky.cycles.emission_sampling = "NONE"
back = mesh(
    "Sky",
    [(-190, 240, -28), (190, 240, -28), (190, 240, 178), (-190, 240, 178)],
    [(0, 1, 2, 3)],
    [sky],
)
back.visible_shadow = False
back.visible_diffuse = False


def light(name, kind, pos, power, color, target, size):
    l = bpy.data.lights.new(name, kind)
    l.energy = power
    l.color = color
    if kind == "SUN":
        l.angle = size
    if kind == "AREA":
        l.shape = "DISK"
        l.size = size
    o = obj(name, l)
    o.location = pos
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


light("Skylight", "SUN", (-40, 36, 42), 1.9, (0.75, 0.88, 1), (0, 0, 0), 0.15)
light("Horizon", "AREA", (-8, 26, 17), 8500, (0.44, 0.74, 1), (0, 2, 1), 22)
light("Reflected fire", "AREA", (7, 33, 12), 8400, (1, 0.09, 0.009), (6, 22, 0), 16)
light("Rim", "AREA", (-1, -6, 4), 400, (1, 0.28, 0.1), (-2, -9, 1), 2)
rock = material("Basalt", (0.014, 0.023, 0.035), 0.08, 0.55, bump=(3, 0.8, 0.3))
water = material(
    "Glacial water", (0.004, 0.013, 0.023), 0.53, 0.125, bump=(2.45, 0.51, 0.16)
)
mesh(
    "Flood",
    [(-160, -40, 0), (160, -40, 0), (160, 160, 0), (-160, 160, 0)],
    [(0, 1, 2, 3)],
    [water],
)


def fbm(x, y, z=1):
    return noise.fractal(Vector((x, y, z)), 0.95, 2.12, 6)


for side in [-1, 1]:
    for layer in range(3):
        w, h = (315, 270) if layer == 0 else (148, 128)
        v = []
        for j in range(h):
            y = -5 + j / (h - 1) * 125 + layer * 32
            for i in range(w):
                a = i / (w - 1)
                x = side * (
                    5 + layer * 13 + a * 51 + 0.25 * y + 3 * fbm(y * 0.064, 3, layer)
                )
                base = (a * 48) ** 0.85 * (
                    1.4 + 0.61 * sin(0.18 * y + side) + 0.55 * fbm(x * 0.10, y * 0.09)
                )
                z = (
                    base * (1.12 - abs(fbm(x * 0.18, y * 0.18)) * 0.67)
                    + 1.85 * fbm(x * 0.31, y * 0.22)
                    + 0.21 * fbm(x * 2, y * 2)
                    - 1.25
                    - 3 * max(0, 1 - j / 8)
                )
                v.append((x, y, -6 if j == 0 or i == 0 else z))
        cliff = mesh("Rift", v, faces(w, h), [rock])
        cliff.data.polygons.foreach_set("use_smooth", [True] * len(cliff.data.polygons))
w, h = 180, 126
v = []


def shelf(x, y):
    return (
        1.05
        - 0.094 * (x + 3.2) ** 2
        - 0.49 * max(0, y + 9)
        + 0.28 * fbm(x * 0.8, y * 0.9)
        + 0.08 * fbm(5 * x, 5 * y)
    )


for j in range(h):
    y = -23 + j * 0.16
    for i in range(w):
        x = -13 + i * 0.135
        v.append((x, y, shelf(x, y)))
mesh("Headland", v, faces(w, h), [rock])
# Angular stone debris, batched in one mesh
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1)
bm.verts.index_update()
base = [v.co.copy() for v in bm.verts]
tri = [tuple(v.index for v in face.verts) for face in bm.faces]
bm.free()
v, f = [], []
for i in range(3100):
    x, y = R(-9, 6), R(-18, -5)
    z = shelf(x, y)
    size = 0.012 + 0.37 * rng.random() ** 6
    if i < 350:
        x, y = R(-20, 20), R(-8, 17)
        z = -0.16
        size = R(0.03, 0.47)
    if abs(x + 2) < 0.5 and abs(y + 9) < 0.5:
        continue
    start = len(v)
    for p in base:
        d = size * R(0.6, 1.4)
        v.append((x + d * p.x, y + d * p.y, z + 0.64 * d * p.z))
    f.extend(tuple(k + start for k in face) for face in tri)
mesh("Scree", v, f, [rock])

# A rotating machine assembled from concentric courses of machined segments
black = material("Carbon", (0.009, 0.012, 0.018), 0.8, 0.34, bump=(4, 0.28, 0.04))
steel = material("Titanium", (0.12, 0.133, 0.15), 0.81, 0.31, bump=(6, 0.19, 0.04))
silver = material("Edge", (0.33, 0.36, 0.39), 0.69, 0.25)
copper = material("Oxide", (0.18, 0.048, 0.023), 0.73, 0.43)
fire = material("Fusion", (1, 0.035, 0.002), glow=9)
core = material("Plasma", (1, 0.38, 0.04), glow=34)
ember = material("Embers", (1, 0.045, 0.002), glow=6)
mats = [black, steel, silver, copper, fire, core, ember]
pivot = obj("Axis")
pivot.location = (5.6, 42, 11.15)
pivot.rotation_euler = (0.09, 0, -0.38)


def segment(a, b, inner, outer, y, depth, idx):
    n = max(1, int((b - a) * 37))
    for j in range(n + 1):
        t = a + (b - a) * j / n
        k = len(v)
        for r, d in [(inner, y), (outer, y), (outer, y + depth), (inner, y + depth)]:
            v.append((r * cos(t), d, r * sin(t)))
        if j == 0:
            f.append((k, k + 1, k + 2, k + 3))
            ids.append(idx)
        else:
            for q in range(4):
                u = (q + 1) % 4
                f.append((k + q - 4, k + u - 4, k + u, k + q))
                ids.append(idx)
    f.append((k + 3, k + 2, k + 1, k))
    ids.append(idx)


for group in range(3):
    v, f, ids = [], [], []
    radius = [12.65, 14.29, 16.8][group]
    width = [1.47, 2.39, 0.61][group]
    segment(0, tau, radius, radius + width, 0, 2, 0)
    for j in range(80):
        a = tau * j / 80
        segment(
            a,
            a + 0.076,
            radius,
            radius + width,
            -R(0.08, 0.63),
            0.7,
            pick([0, 1, 1, 3]),
        )
    for j in range(1250):
        a = R(0, tau)
        r = R(radius, radius + width)
        segment(
            a,
            a + R(0.002, 0.061),
            r,
            r + R(0.015, 0.32),
            -R(0.18, 1.08),
            1.1,
            pick([0, 0, 1, 1, 2, 3]),
        )
    for j in range(160):
        t = R(0, tau)
        r = R(radius, radius + width)
        segment(t, t + R(0.002, 0.021), r, r + 0.021, -1.15, 0.18, pick([4, 6, 6]))
    for j in range(32):
        t = j * tau / 32
        segment(t, t + 0.003, radius, radius + width, -1.16, 0.16, 1)
        segment(t + 0.003, t + 0.004, radius, radius + width, -1.18, 0.16, 6)
    if group == 0:
        segment(0, tau, 12.37, 12.63, -0.64, 3.6, 4)
        segment(0, tau, 12.23, 12.3, -0.83, 3.6, 5)
        segment(0, tau, 11.82, 11.87, -0.31, 0.24, 4)
    if group == 1:
        for j in range(24):
            a = tau * j / 24
            segment(a, a + 0.17, radius + 0.21, radius + 0.37, -1.18, 0.21, 4)
            segment(a + 0.18, a + 0.24, radius + 0.21, radius + 0.37, -1.18, 0.21, 6)
    if group == 2:
        for j in range(93):
            a = tau * j / 93
            segment(
                a,
                a + 0.038,
                radius + 0.53,
                radius + R(0.6, 1.53),
                -0.7,
                2.2,
                pick([0, 1]),
            )
        segment(0, tau, 18.76, 18.793, 0, 0.13, 4)
    rotor = mesh("Rotor", v, f, mats, ids)
    rotor.parent = pivot
    for frame, t in [(1, 0), (97, [0.18, -0.13, 0.09][group])]:
        rotor.rotation_euler.y = t
        rotor.keyframe_insert(data_path="rotation_euler", frame=frame)
# Atmospheric depth via camera-distance mist
s.view_layers[0].use_pass_mist = True
s.world.mist_settings.start = 12
s.world.mist_settings.depth = 136
s.world.mist_settings.falloff = "LINEAR"
s.use_nodes = True
tr = s.node_tree
tr.nodes.clear()
layers = tr.nodes.new("CompositorNodeRLayers")
mist = tr.nodes.new("CompositorNodeMixRGB")
mist.inputs[2].default_value = (0.32, 0.62, 0.77, 1)
factor = tr.nodes.new("CompositorNodeMath")
factor.operation = "MULTIPLY"
factor.inputs[1].default_value = 0.36
link(tr, layers.outputs["Mist"], factor.inputs[0])
link(tr, factor.outputs[0], mist.inputs[0])
link(tr, layers.outputs[0], mist.inputs[1])
glow = tr.nodes.new("CompositorNodeGlare")
glow.glare_type = "FOG_GLOW"
glow.quality = "HIGH"
link(tr, mist.outputs[0], glow.inputs[0])
link(tr, glow.outputs[0], tr.nodes.new("CompositorNodeComposite").inputs[0])

# Beyond the portal
for j in range(3):
    w, h = 215, 53
    v = []
    for iy in range(h):
        for ix in range(w):
            x = (ix - w / 2) * 0.74
            y = 82 + j * 21 + 0.47 * iy
            z = (
                (12 + 7 * j) * (1 - abs(iy - 26) / 25)
                + 10 * fbm(0.055 * x, 0.082 * y)
                + 3 * fbm(0.21 * x, 0.16 * y)
            )
            v.append((x, y, z))
    mesh("Far shore", v, faces(w, h), [rock])

# A solitary traveller on the outcrop. Wind pulls the folds away from the gate.
coat = material("Vermilion", (0.56, 0.012, 0.002), 0.04, 0.49, bump=(42, 0.32, 0.016))
lining = material("Hem", (0.23, 0.003, 0.001), 0.03, 0.55)
leather = material("Leather", (0.027, 0.014, 0.009), 0.14, 0.51)
visor = material("Mask", (0.042, 0.08, 0.102), 0.72, 0.19)
traveller = obj("Wayfarer")
traveller.location = (-2.45, -8.83, shelf(-2.45, -8.83) - 0.04)
traveller.rotation_euler.z = -0.18


def oval(name, pos, size, m, tilt=0):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=pos)
    o = bpy.context.object
    o.name = name
    o.scale = size
    o.rotation_euler.y = tilt
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth = True
    o.parent = traveller
    return o


for side in (-1, 1):
    oval("Boot", (0.165 * side, 0.04, 0.08), (0.078, 0.15, 0.084), leather)
    oval("Shin", (0.16 * side, 0, 0.315), (0.079, 0.081, 0.293), black, -side * 0.065)
    oval("Leg", (0.125 * side, 0, 0.704), (0.116, 0.11, 0.303), black, -side * 0.096)
    oval(
        "Sleeve", (0.236 * side, 0, 1.21), (0.085, 0.115, 0.214), leather, -side * 0.24
    )
    oval(
        "Glove", (0.292 * side, 0.06, 0.93), (0.068, 0.077, 0.169), black, -side * 0.13
    )
oval("Torso", (0, 0, 1.16), (0.233, 0.146, 0.337), black)
oval("Cowl", (0, 0, 1.415), (0.247, 0.186, 0.104), coat)
oval("Helmet", (0, 0.02, 1.61), (0.153, 0.157, 0.186), visor)
oval("Hood", (0, -0.027, 1.627), (0.153, 0.146, 0.168), coat)
oval("Harness", (0, -0.165, 1.21), (0.13, 0.052, 0.166), leather)


def mantle(u, t, phase):
    wave = sin(9 * t + phase + 2 * u)
    x = (u - 0.5) * (0.46 + 0.61 * t) - 0.59 * t * t + 0.135 * wave * t
    y = (
        -0.131
        - (0.16 + 0.092 * cos(19 * u + wave)) * t
        - 0.44 * t * t
        + 0.038 * cos(23 * u + 4 * t + phase * t)
    )
    z = (
        1.442
        - 1.04 * t
        + 0.16 * sin(6 * u + phase) * t * t
        + 0.08 * t * wave
        + 0.25 * (1 - u) * t
    )
    return x, y, z


def ribbon(u, t, phase):
    return (
        -0.1 - 1.67 * t,
        -0.18 - 0.32 * t + 0.125 * sin(6 * t + phase) * t,
        1.46 + 0.21 * t + 0.123 * sin(9 * t + phase) * t + 0.115 * u * (1 - 0.7 * t),
    )


for name, fn in [("Cloak", mantle), ("Scarf", ribbon)]:
    w, h = 36, 52

    def shape(phase):
        return [fn(i / (w - 1), j / (h - 1), phase) for j in range(h) for i in range(w)]

    cloth = mesh(name, shape(0), faces(w, h), [coat, lining])
    cloth.parent = traveller
    for p in cloth.data.polygons:
        p.use_smooth = True
    cloth.shape_key_add(name="Rest")
    for frame in range(1, 103, 6):
        state = cloth.shape_key_add(name="Wind")
        for p, co in zip(state.data, shape(tau * (frame - 1) / 48)):
            p.co = co
        for f, val in [(frame - 6, 0), (frame, 1), (frame + 6, 0)]:
            state.value = val
            state.keyframe_insert(data_path="value", frame=f)
    solid = cloth.modifiers.new("Lining", "SOLIDIFY")
    solid.thickness = 0.009
    solid.material_offset = 1 if name == "Cloak" else 0
light("Silk", "AREA", (-4, -11, 4), 165, (1, 0.53, 0.36), (-2, -9, 1.8), 1.4)
# Windborne fragments, with clustered scale and a scattering of incandescent edges
v, f, ids = [], [], []
for i in range(940):
    a = R(0, tau)
    r = R(17, 24) if i < 540 else R(4, 12)
    x, z = 6 + r * cos(a), 11 + r * sin(a)
    y = R(25, 46)
    scale = 0.018 + 0.46 * rng.random() ** 6
    start = len(v)
    for p in base:
        d = scale * R(0.38, 1.0)
        v.append((x + d * p.x, y + d * p.y, z + d * p.z))
    f.extend(tuple(k + start for k in face) for face in tri)
    ids.extend([6 if rng.random() < 0.027 else 0] * len(tri))
debris = mesh("Suspended basalt", v, f, mats, ids)
for frame in (1, 97):
    debris.location = (0, 0, (frame - 1) * 0.012)
    debris.keyframe_insert(data_path="location", frame=frame)
# Seabirds crossing the ridge
for i in range(17):
    x = R(-17, -4)
    y = R(11, 28)
    z = R(6, 10) - 0.21 * x
    a = R(0.09, 0.31)
    wing = mesh(
        "Petrel",
        [
            (-a, 0, 0.31 * a),
            (-0.43 * a, 0, 0.2 * a),
            (0, 0, 0),
            (0.43 * a, 0, 0.21 * a),
            (a, 0, 0.3 * a),
            (0, -0.31 * a, -0.14 * a),
        ],
        [(0, 1, 2, 5), (2, 3, 4, 5)],
        [black],
    )
    wing.location = (x, y, z)
    wing.rotation_euler = (R(-0.4, 0.2), R(-0.48, 0.36), R(-0.65, 0.65))
    for frame in (1, 97):
        wing.location.x = x + frame * 0.041
        wing.location.z = z + 0.28 * sin(i + frame / 30)
        wing.keyframe_insert(data_path="location", frame=frame)


# Layered salt spray catches a cold backlight between the mountains.
def haze(y, high, color, density):
    m = bpy.data.materials.new("Salt spray")
    m.use_nodes = True
    tr = m.node_tree
    tex = node(tr, "TexNoise")
    tex.inputs["Scale"].default_value = 6
    tex.inputs["Detail"].default_value = 7
    tex.inputs["Roughness"].default_value = 0.62
    sep = node(tr, "SeparateXYZ")
    link(tr, node(tr, "TexCoord").outputs["Generated"], sep.inputs[0])
    sub = node(tr, "Math")
    sub.operation = "SUBTRACT"
    link(tr, tex.outputs[0], sub.inputs[0])
    link(tr, sep.outputs[2], sub.inputs[1])
    scale = node(tr, "Math")
    scale.operation = "MULTIPLY"
    scale.use_clamp = True
    scale.inputs[1].default_value = density
    link(tr, sub.outputs[0], scale.inputs[0])
    e = node(tr, "Emission")
    e.inputs[0].default_value = (*color, 1)
    mix = node(tr, "MixShader")
    link(tr, scale.outputs[0], mix.inputs[0])
    link(tr, node(tr, "BsdfTransparent").outputs[0], mix.inputs[1])
    link(tr, e.outputs[0], mix.inputs[2])
    link(tr, mix.outputs[0], tr.nodes["Material Output"].inputs[0])
    m.cycles.emission_sampling = "NONE"
    mist = mesh(
        "Spindrift",
        [(-81, y, -0.2), (81, y, -0.2), (81, y, high), (-81, y, high)],
        [(0, 1, 2, 3)],
        [m],
    )
    mist.visible_shadow = False
    mist.visible_diffuse = False
    for frame in (1, 97):
        mist.location.x = -0.038 * frame
        mist.keyframe_insert(data_path="location", frame=frame)


haze(71, 33, (0.51, 1.04, 1.43), 1.7)
haze(52, 13, (0.95, 1.46, 1.75), 0.85)
haze(25, 7, (0.23, 0.48, 0.62), 0.39)
haze(6, 4, (0.26, 0.44, 0.58), 0.51)
# Small glints of ash drift past the lens
v, f, ids = [], [], []
for i in range(410):
    x, y, z = R(-17, 17), R(-16, 16), R(0.03, 10)
    a = R(0.002, 0.019)
    k = len(v)
    v.extend(
        [
            (x, y, z),
            (x + a * 1.8, y, z + 0.7 * a),
            (x + a * 2.5, y, z + 1.4 * a),
            (x, y, z + a),
        ]
    )
    f.append((k, k + 1, k + 2, k + 3))
    ids.append(pick([4, 6, 6, 6, 6]))
sparks = mesh("Cinders", v, f, mats, ids)
for frame in (1, 97):
    sparks.location = (-frame * 0.026, 0, frame * 0.012)
    sparks.keyframe_insert(data_path="location", frame=frame)

# Use Apple Silicon when available. No changes to saved Blender preferences.
import sys

if sys.platform == "darwin":
    prefs = bpy.context.preferences.addons["cycles"].preferences
    if any(d.type == "METAL" and d.use for d in prefs.get_devices_for_type("METAL")):
        prefs.compute_device_type = "METAL"
        s.cycles.device = "GPU"
