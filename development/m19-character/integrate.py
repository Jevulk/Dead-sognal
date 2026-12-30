"""R17: reuse V27 body motion in R16 scene; bake an independent character/camera study.
Run blender -b ../m19-powerhouse/powerhouse-study.blend -t 4 --python integrate.py.
No new likeness or gameplay release.
"""
import bpy,math,json,sys,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from camera_policy import camera,clear,g
cfg=json.loads((p/'camera.json').read_text());s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
source=p.parent/'jack-hand-v27/DEAD-SIGNAL-Jack-Anatomical-Left-Hand-v27.blend'
expected='f55408079127b9886a60c9fe73a1534539fae4ca461e3b3f4f9e7dc288244373';assert hashlib.sha256(source.read_bytes()).hexdigest()==expected
def sig(o):
 return tuple(round(v,6) for row in o.matrix_world for v in row),o.type
environment={o.name:sig(o) for o in bpy.data.objects}
# Exact previously used V27 body rig and its rigid-volume character meshes. Do not append weapon placeholders.
names=['Jack_Motion_Proxy','Brow L','Brow R','Cheek L','Cheek R','Eye L','Eye R','Gaze L','Gaze R','Head neutral geometry','Joint forearm.L','Joint forearm.R','Joint shin.L','Joint shin.R','Joint thigh.L','Joint thigh.R','Joint upper_arm.L','Joint upper_arm.R','Lower lip center','Mouth corner -1','Mouth corner 1','Proxy chest','Proxy foot.L','Proxy foot.R','Proxy forearm.L','Proxy forearm.R','Proxy hand.L','Proxy hand.R','Proxy neck','Proxy shin.L','Proxy shin.R','Proxy spine','Proxy thigh.L','Proxy thigh.R','Proxy upper_arm.L','Proxy upper_arm.R','Upper lip center']
with bpy.data.libraries.load(str(source),link=False) as (src,dst):
 assert all(n in src.objects for n in names);dst.objects=names;dst.actions=['BODY_Walk']
col=bpy.data.collections.new('R17 JACK TECHNICAL PROXY');s.collection.children.link(col)
for o in dst.objects:
 col.objects.link(o);o['status']='existing V27 rigid-volume technical proxy; no new facial likeness'
rig=bpy.data.objects['Jack_Motion_Proxy'];rig.animation_data_clear()
# Unbind stale per-object facial pose actions on appended rigid parts only.
for o in rig.children:
 if o.animation_data:o.animation_data_clear()
walk=bpy.data.actions['BODY_Walk'];walk.use_fake_user=True
def act_sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
original_action=act_sig(walk)
rig.animation_data_create();rig.animation_data.action=walk
s.frame_set(28);bpy.context.view_layer.update()
samples={}
for fr in range(2,28):
 s.frame_set(fr);bpy.context.view_layer.update();samples[fr]={b.name:b.matrix_basis.copy() for b in rig.pose.bones}
# The walk travels 1.04 m in its own bone coordinates. Preserve sampled pose and offsets.
rig.animation_data.action=None
new=bpy.data.actions.new('BODY_M19_PowerhouseWalk_R17');rig.animation_data.action=new
bpy.ops.object.empty_add(type='PLAIN_AXES');anchor=bpy.context.object;anchor.name='R17 cycle root'
for coll in list(anchor.users_collection):coll.objects.unlink(anchor)
col.objects.link(anchor);rig.parent=anchor;rig.matrix_parent_inverse.identity();anchor.rotation_euler.z=-math.pi/2
sx,sy=cfg['route']['start'];step=cfg['cycle_displacement_m'];cycles=cfg['cycles'];total=1+25*cycles
for fr in range(1,total+1):
 cycle=min((fr-1)//25,cycles-1);phase=(fr-1)-cycle*25+2
 anchor.location=(sx+cycle*step,sy,0);anchor.keyframe_insert(data_path='location',frame=fr)
 for b in rig.pose.bones:
  loc,rot,scale=samples[phase][b.name].decompose();b.rotation_mode='QUATERNION';b.location=loc;b.rotation_quaternion=rot;b.scale=scale
  for key in ['location','rotation_quaternion','scale']:b.keyframe_insert(data_path=key,frame=fr,group=b.name)
for action in [new,anchor.animation_data.action]:
 for f in action.fcurves:
  for k in f.keyframe_points:k.interpolation='CONSTANT' if action==anchor.animation_data.action else 'LINEAR'
# Camera and source collision check at every frame. Environment remains visible and unmodified.
bpy.ops.object.camera_add();cam=bpy.context.object;cam.name='R17 third-person review camera';s.camera=cam;cam.data.lens=26;cam.data.clip_start=.05
records=[];checks=0;slips=[];prev=None;bounds=[];eyes=[]
for fr in range(1,total+1):
 s.frame_set(fr);bpy.context.view_layer.update()
 center=rig.matrix_world@rig.pose.bones['spine'].head
 pos=(center.x,center.y);assert clear(*pos,g['player']['radius']),('root collision',fr,pos)
 c=camera(pos,(1,0));assert c['valid'],('camera obstruction',fr,c)
 cam.location=c['position'];cam.rotation_euler=(Vector(c['target'])-cam.location).to_track_quat('-Z','Y').to_euler();cam.keyframe_insert(data_path='location',frame=fr);cam.keyframe_insert(data_path='rotation_euler',frame=fr)
 feet=[rig.matrix_world@rig.pose.bones[n].head for n in ['foot.L','foot.R']]
 for v in feet:assert clear(v.x,v.y,.13),('foot collision',fr,list(v))
 if prev:
  for a,b in zip(prev,feet):
   if a.z<.095 and b.z<.095:slips.append((a-b).length)
 prev=feet
 children=[o for o in rig.children if o.type=='MESH'];vs=[o.matrix_world@Vector(v) for o in children for v in o.bound_box]
 bounds.append([min(v.z for v in vs),max(v.z for v in vs)])
 eyes.append(sum(bpy.data.objects[n].matrix_world.translation.z for n in ['Eye L','Eye R'])/2)
 records.append({'frame':fr,'actor_xy':[center.x,center.y],'camera_xyz':c['position'],'boom_m':c['boom'],'feet_z':[v.z for v in feet]})
 checks+=1
assert act_sig(walk)==original_action
assert checks==101 and len(slips)>50 and max(slips)<.025,('stance slip',len(slips),max(slips))
s.frame_set(1);bpy.context.view_layer.update()
assert all(sig(bpy.data.objects[n])==v for n,v in environment.items()),'source scene transforms changed'
# Study artifacts and reproducible low-cost workbench movement render.
s.frame_start=1;s.frame_end=total;s.render.fps=25;s.frame_step=2
s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH';s.display.shading.background_type='WORLD'
s.render.resolution_x=640;s.render.resolution_y=400;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=83
s.frame_set(1);s.render.filepath=str(p/'frames'/'frame-');(p/'frames').mkdir(exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(p/'character-powerhouse-study.blend'))
a={'status':'existing V27 technical body proxy; no likeness or production gameplay approval','source_body_sha256':expected,'source_action_preserved':True,'source_action_signature':original_action,'environment_objects_preserved':len(environment),'body_frames':total,'walk_cycles':cycles,'actor_distance_m':records[-1]['actor_xy'][0]-records[0]['actor_xy'][0],'camera_and_body_checks':checks,'camera_boom_m_range':[min(q['boom_m'] for q in records),max(q['boom_m'] for q in records)],'stance_intervals':len(slips),'max_planted_foot_drift_m':max(slips),'proxy_mesh_height_m_range':[min(b[1] for b in bounds),max(b[1] for b in bounds)],'proxy_floor_clearance_m_range':[min(b[0] for b in bounds),max(b[0] for b in bounds)],'proxy_walking_eye_height_m_range':[min(eyes),max(eyes)],'limitations':['no final approved facial/clothing art or full-body skin','eye height measured walking proxy only; no terminal mount change','no dynamic skin/capsule collision, combat or final gameplay camera','video technical workbench shading, not photorealism']}
(p/'audit.json').write_text(json.dumps(a,indent=2)+'\n');(p/'path-samples.json').write_text(json.dumps(records,indent=2)+'\n');print('R17 AUDIT',a,flush=True)
bpy.ops.render.render(animation=True)
