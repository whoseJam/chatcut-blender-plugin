"""A seamless three-second wave. Run with Blender 4.5 and the ChatCut plugin."""

import bpy
from math import sin, cos, tau
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x, scene.render.resolution_y = 1280, 720
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 72
scene.view_settings.view_transform = "Standard"
scene.world = bpy.data.worlds.new("Midnight")
scene.world.color = (0.009, 0.014, 0.032)
shade = scene.display.shading
shade.light, shade.color_type = "STUDIO", "OBJECT"
shade.show_cavity = True
shade.cavity_type = "WORLD"
shade.show_specular_highlight = True
scene.display.render_aa = "8"
bpy.ops.object.camera_add(location=(8, -14, 10))
camera = scene.camera = bpy.context.object
camera.data.type = "ORTHO"
camera.data.ortho_scale = 16
camera.rotation_euler = (
    (Vector((0, 0, 1.4)) - camera.location).to_track_quat("-Z", "Y").to_euler()
)

bpy.ops.mesh.primitive_cube_add(size=1)
tile = bpy.context.object
tile.dimensions = (0.41, 0.41, 2.8)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
edge = tile.modifiers.new("Rounded edges", "BEVEL")
edge.width, edge.segments = 0.095, 5
bpy.ops.object.modifier_apply(modifier=edge.name)
for i in range(25):
    for j in range(11):
        bar = tile.copy()
        scene.collection.objects.link(bar)
        x, y = (i - 12) * 0.46, (j - 5) * 0.46
        bar.location = (x, y, 0)
        t = i / 24
        bar.color = (
            (1, 0.26, 0.055, 1)
            if j == 5
            else (0.045 + 0.32 * t**3, 0.8 * (1 - t) + 0.1, 0.86, 1)
        )
        for frame in range(1, 74):
            phase = tau * (frame - 1) / 72
            bar.location.z = (
                0.28 + 0.88 * sin(x * 0.91 - phase) + 0.42 * cos(y * 1.45 + phase)
            )
            bar.keyframe_insert(data_path="location", index=2, frame=frame)
bpy.data.objects.remove(tile, do_unlink=True)
