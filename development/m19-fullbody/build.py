"""R18: compose existing body gait and R12 contact action in measured terminal room."""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector as V,Matrix
p=Path(__file__).resolve().parent; s=bpy.context.scene
g=json.loads((p.parent/'m19-physical/geometry.json').read_text()); f=g['fixture']
s.frame_set(1);bpy.context.view_layer.update()
def signature(o):return (o.type,tuple(round(v,5) for row in o.matrix_world for v in row))
env={o.name:signature(o) for o in bpy.data.objects}
def sig(a):return hashlib.sha256(repr([(fc.data_path,fc.array_index,[(tuple(k.co),k.interpolation) for k in fc.keyframe_points]) for fc in a.fcurves]).encode()).hexdigest()
src=p.parent/'jack-hand-v27/DEAD-SIGNAL-Jack-Anatomical-Left-Hand-v27.blend'
assert hashlib.sha256(src.read_bytes()).hexdigest()=='f55408079127b9886a60c9fe73a1534539fae4ca461e3b3f4f9e7dc288244373'
names=['Jack_Motion_Proxy','Brow L','Brow R','Cheek L','Cheek R','Eye L','Eye R','Gaze L','Gaze R','Head neutral geometry','Joint forearm.L','Joint forearm.R','Joint shin.L','Joint shin.R','Joint thigh.L','Joint thigh.R','Joint upper_arm.L','Joint upper_arm.R','Lower lip center','Mouth corner -1','Mouth corner 1','Proxy chest','Proxy foot.L','Proxy foot.R','Proxy forearm.L','Proxy forearm.R','Proxy hand.R','Proxy neck','Proxy shin.L','Proxy shin.R','Proxy spine','Proxy thigh.L','Proxy thigh.R','Proxy upper_arm.L','Proxy upper_arm.R','Upper lip center']
with bpy.data.libraries.load(str(src),link=False) as (a,b):b.objects=names;b.actions=['BODY_Walk','BODY_Idle']
col=bpy.data.collections.new('R18 reusable character contact');s.collection.children.link(col)
for o in b.objects:col.objects.link(o)
body=bpy.data.objects['Jack_Motion_Proxy'];body.animation_data_clear()
for o in body.children:
 if o.animation_data:o.animation_data_clear()
body.animation_data_create();walk=bpy.data.actions['BODY_Walk'];body.animation_data.action=walk
s.frame_set(28);bpy.context.view_layer.update()
poses={}
for fr in range(2,28):
 s.frame_set(fr);bpy.context.view_layer.update();poses[fr]={b.name:b.matrix.copy() for b in body.pose.bones}
body.animation_data.action=bpy.data.actions['BODY_Idle'];s.frame_set(24);bpy.context.view_layer.update()
idle_eye=sum(bpy.data.objects[k].matrix_world.translation.z for k in ['Eye L','Eye R'])/2
# Append only the R12 anatomical hand, token and candidate rib/notch.
cs=p.parent/'m19-contact/M19-token-contact-study.blend'
with bpy.data.libraries.load(str(cs),link=False) as (a,b):
 b.objects=[n for n in a.objects if n.startswith('M19 V27') or n in ['M19 V27-derived left hand','Token study 102mm','Orientation notch','Trial 18mm central grip rib']]
for o in b.objects:col.objects.link(o)
hand=bpy.data.objects['M19 V27-derived left hand'];token=bpy.data.objects['Token study 102mm']
bpy.data.objects['M19 V27 sleeve'].hide_render=True
# The R12 study had its own cutaway; align the token front of actual socket rather than copying cutaway.
offset=V((-.006,0,0))
ref={}
for fr in range(1,67):
 s.frame_set(fr);bpy.context.view_layer.update()
 ref[fr]=(hand.matrix_world.copy(),{b.name:b.matrix.copy() for b in hand.pose.bones},token.matrix_world.copy())
old={a.name:sig(a) for a in bpy.data.actions}
for obj,name in [(body,'BODY_M19_R18_ApproachContact'),(hand,'HAND_M19_R18_WholeBodyContact'),(token,'FIXTURE_M19_R18_Contact')]:
 obj.animation_data_clear();obj.animation_data_create();obj.animation_data.action=bpy.data.actions.new(name)
def key_obj(o,m,fr):
 o.matrix_world=m;o.rotation_mode='QUATERNION'
 for k in ['location','rotation_quaternion','scale']:o.keyframe_insert(data_path=k,frame=fr)
def key_pose(r,mat,fr):
 for b in r.pose.bones:
  pm=mat[b.name];kw={'parent_matrix':mat[b.parent.name],'parent_matrix_local':b.parent.bone.matrix_local} if b.parent else {}
  b.rotation_mode='QUATERNION';b.matrix_basis=b.bone.convert_local_to_pose(pm,b.bone.matrix_local,invert=True,**kw)
  for k in ['location','rotation_quaternion','scale']:b.keyframe_insert(data_path=k,frame=fr,group=b.name)
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def arm(a,w,pole,l1,l2):
 d=w-a;n=d.length;assert abs(l1-l2)<n<l1+l2, (n,l1,l2,a,w)
 v=d.normalized();x=(l1*l1-l2*l2+n*n)/(2*n);h=math.sqrt(max(0,l1*l1-x*x));u=pole-a;u=(u-v*u.dot(v)).normalized()
 return a+v*x+u*h
def orient(h,t):return Matrix.Translation(h)@(t-h).to_track_quat('Y','Z').to_matrix().to_4x4()
# End within local collision-free interaction space; existing mission use anchor not moved.
stance_x=223.01; base=Matrix.Translation(V((stance_x-1.04,-8.9,0)))@Matrix.Rotation(-math.pi/2,4,'Z')
body.matrix_world=base
# frame 1–26 original walk; 27–42 blend reach; 43–108 existing contact; 109–124 withdraw to body wrist.
records=[];minimum_margin=1
for fr in range(1,125):
 phase=min(27,fr+1);bm={k:v.copy() for k,v in poses[phase].items()}
 wrist0=base@bm['hand.L'].translation; palm0=ref[1][0]@ref[1][1]['palm.L']
 rfr=max(1,min(66,fr-42));hw,hp,tm=ref[rfr];hw=Matrix.Translation(offset)@hw;tm=Matrix.Translation(offset)@tm
 # Align detailed anatomy to the original mitten wrist while walking and during return.
 match=(base@bm['hand.L'])@hp['palm.L'].inverted()
 blend=smooth((fr-26)/16) if fr<=42 else (1-smooth((fr-108)/16) if fr>108 else 1)
 # Interpolate wrist transform, not dependent token positions.
 l=match.translation.lerp(hw.translation,blend);q=match.to_quaternion().slerp(hw.to_quaternion(),blend);xf=Matrix.Translation(l)@q.to_matrix().to_4x4()
 w=xf@hp['palm.L'].translation
 local=base.inverted()@w;a=bm['upper_arm.L'].translation
 l1=body.data.bones['upper_arm.L'].length;l2=body.data.bones['forearm.L'].length
 margin=l1+l2-(local-a).length;minimum_margin=min(minimum_margin,margin)
 elbow=arm(a,local,V((-.48,.94,.93)),l1,l2)
 bm['upper_arm.L']=orient(a,elbow);bm['forearm.L']=orient(elbow,local);bm['hand.L']=base.inverted()@xf@hp['palm.L']
 key_pose(body,bm,fr);key_obj(hand,xf,fr);key_pose(hand,hp,fr);key_obj(token,tm,fr)
 records.append({'frame':fr,'r12_frame':rfr,'grip_locked':62<=fr<=90,'control':'walk' if fr<=26 else 'interaction' if fr<124 else 'return','reach_margin_m':margin})
for o in [body,hand,token]:
 for fc in o.animation_data.action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
assert all(sig(bpy.data.actions[k])==v for k,v in old.items())
# Independent saved verifier will measure bones/fixture. Actual sample stills only.
s.frame_start=1;s.frame_end=124;s.render.fps=24
s.render.engine='BLENDER_WORKBENCH';sh=s.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD'
s.render.resolution_x=800;s.render.resolution_y=500;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG'
bpy.ops.object.camera_add(location=(220.55,-11.0,1.65));cam=bpy.context.object;cam.rotation_euler=(V((222.75,-8.9,1.00))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=30;s.camera=cam
s.frame_set(1);bpy.context.view_layer.update();assert all(signature(bpy.data.objects[k])==v for k,v in env.items())
(p/'build-audit.json').write_text(json.dumps({'source_actions_preserved':len(old),'environment_objects_preserved':len(env),'frames':len(records),'minimum_arm_reach_margin_m':minimum_margin,'idle_proxy_eye_height_m':idle_eye,'stance_x':stance_x,'records':records},indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(p/'fullbody-study.blend'))
for fr in [1,26,62,74,90,124]:
 s.frame_set(fr);s.render.filepath=str(p/f'frame-{fr:03}.jpg');bpy.ops.render.render(write_still=True)
