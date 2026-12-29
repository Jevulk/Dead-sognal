"""Blender worker for a validated shot. Never saves the source project."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
spec=json.loads(Path(sys.argv[sys.argv.index('--')+1]).read_text())
sc=bpy.data.scenes[spec['clip']['scene']];bpy.context.window.scene=sc
clip=spec['clip']
for name,action in clip['bindings'].items():
 o=sc.objects.get(name);a=bpy.data.actions.get(action)
 if o is None or a is None:raise RuntimeError(f'Missing bound asset {name}/{action}')
 if clip['start']<a.frame_range[0] or clip['end']>a.frame_range[1]:raise RuntimeError('Action range mismatch')
 o.animation_data_create();o.animation_data.action=a
 for track in o.animation_data.nla_tracks:track.mute=True
if clip['fixture']:
 for c in bpy.data.collections:
  if c.name.startswith('FIXTURE |') or 'interaction fixture' in c.name.lower():c.hide_render=c.name!=clip['fixture'];c.hide_viewport=c.hide_render
 if bpy.data.collections.get(clip['fixture']) is None:raise RuntimeError('Missing fixture')
cam=sc.camera
if isinstance(clip['camera'],dict):
 p=clip['camera'];cam.location=p['location'];cam.rotation_euler=(Vector(p['target'])-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=p['ortho_scale']
sc.render.engine='BLENDER_WORKBENCH';sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_cavity=True
sc.render.resolution_x=spec['width'];sc.render.resolution_y=spec['height'];sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
out=Path(spec['frame_dir']);out.mkdir(parents=True,exist_ok=True);n=spec['frame_count']
for i in range(n):
 f=min(clip['end'],clip['start']+i*clip['source_fps']/spec['fps']);sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 sc.render.filepath=str(out/f'{i:04d}.png');bpy.ops.render.render(write_still=True)
if len(list(out.glob('*.png')))!=n:raise RuntimeError('Frame count mismatch')
print('PIPELINE_RENDER_OK',n)
