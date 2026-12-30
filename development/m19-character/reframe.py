"""Reframe existing R17 technical render without regenerating animation."""
import bpy
from pathlib import Path
p=Path(__file__).parent;s=bpy.context.scene;s.camera.data.lens=26
s.frame_set(1);s.render.filepath=str(p/'frames'/'frame-')
bpy.ops.wm.save_as_mainfile(filepath=str(p/'character-powerhouse-study.blend'));bpy.ops.render.render(animation=True)
