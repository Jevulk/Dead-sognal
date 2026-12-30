import bpy,json
from pathlib import Path
from mathutils import Matrix,Vector as V
p=Path(__file__).resolve().parent;s=bpy.context.scene;cs=json.loads((p/'clips.json').read_text())['clips'];r=bpy.data.objects['Jack_Motion_Proxy'];h=bpy.data.objects['M19 V27-derived left hand'];token=bpy.data.objects['Token study 102mm'];toggle=bpy.data.objects['Power toggle']
for name,frame,label in [('R19_S01_place',26,'top-place'),('R19_S05_rotate',26,'mid-turn'),('R19_S09_remove',28,'bottom-remove'),('R19_POWER_on',14,'switch')]:
 c=next(x for x in cs if x['id']==name);r.matrix_world=Matrix(c['base']);t=bpy.data.objects[c['fixture']]
 for obj,n in zip([r,h,t],c['actions']):obj.animation_data.action=bpy.data.actions[n]
 token.hide_render=t!=token
 s.frame_set(frame);bpy.context.view_layer.update()
 s.camera.location=(221.2,-11.1,1.9);s.camera.rotation_euler=(V((223.03,-8.9,1.10))-s.camera.location).to_track_quat('-Z','Y').to_euler();s.camera.data.lens=33
 s.render.resolution_x=800;s.render.resolution_y=500;s.render.image_settings.file_format='JPEG';s.render.filepath=str(p/(label+'.jpg'));bpy.ops.render.render(write_still=True)
