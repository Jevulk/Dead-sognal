import bpy
from pathlib import Path
from mathutils import Vector as V
p=Path(__file__).resolve().parent;s=bpy.context.scene
s.camera.data.lens=30;s.camera.rotation_euler=(V((222.75,-8.9,1.00))-s.camera.location).to_track_quat('-Z','Y').to_euler()
s.frame_set(1);bpy.ops.wm.save_as_mainfile(filepath=str(p/'fullbody-study.blend'))
for fr in [1,26,62,74,90,124]:
 s.frame_set(fr);s.render.filepath=str(p/f'frame-{fr:03}.jpg');bpy.ops.render.render(write_still=True)
