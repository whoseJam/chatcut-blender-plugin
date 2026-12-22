"""Called after the scene is ready, with an explicit output path."""

import bpy
import sys

s = bpy.context.scene
r = s.render
r.filepath = sys.argv[-1]
r.use_file_extension = False
r.use_multiview = False
r.use_border = False
s.frame_step = 1
preview = r.filepath.endswith(".jpg")
if preview:
    s.frame_set((s.frame_start + s.frame_end) // 2)
    r.resolution_percentage = 100
    scale = min(1, 800 / max(r.resolution_x, r.resolution_y))
    r.resolution_x = round(r.resolution_x * scale)
    r.resolution_y = round(r.resolution_y * scale)
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 88
    if r.engine == "CYCLES":
        s.cycles.samples = min(s.cycles.samples, 8)
else:
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format = "MPEG4"
    r.ffmpeg.codec = "H264"
    r.ffmpeg.audio_codec = "AAC"
    r.ffmpeg.constant_rate_factor = "HIGH"
    r.ffmpeg.use_autosplit = False


def progress(scene, *args):
    if not preview:
        print(
            "CCFRAME",
            scene.frame_current - scene.frame_start + 1,
            scene.frame_end - scene.frame_start + 1,
            flush=True,
        )


bpy.app.handlers.render_write.append(progress)
if "FINISHED" not in bpy.ops.render.render(animation=not preview, write_still=preview):
    raise RuntimeError("Render cancelled")
