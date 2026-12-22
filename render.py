import bpy, sys
s = bpy.context.scene
r = s.render
r.filepath = sys.argv[-1]
r.use_file_extension = False
r.image_settings.file_format = 'FFMPEG'
r.ffmpeg.format = 'MPEG4'
r.ffmpeg.codec = 'H264'
r.ffmpeg.audio_codec = 'AAC'
r.ffmpeg.constant_rate_factor = 'HIGH'
r.ffmpeg.use_autosplit = False
r.use_multiview = False
s.frame_step = 1
def progress(scene, *args):
    print('CCFRAME', scene.frame_current - scene.frame_start + 1, scene.frame_end - scene.frame_start + 1, flush=True)
bpy.app.handlers.render_write.append(progress)
if 'FINISHED' not in bpy.ops.render.render(animation=True):
    raise RuntimeError('Render cancelled')
