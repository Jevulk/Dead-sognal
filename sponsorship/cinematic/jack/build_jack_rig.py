"""Build an original geometric animation mannequin and reusable actions in Blender. No exact likeness or production asset."""
import bpy,sys,math,json
from pathlib import Path
from mathutils import Vector,Matrix
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root));from motion_library import *
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];out=Path(args[0]).resolve() if args else Path.cwd();out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.render.fps=24
rest,_=pose('Idle',0);arm=bpy.data.armatures.new('Jack movement foundation — provisional skeleton');rig=bpy.data.objects.new('Jack_Motion_Proxy',arm);s.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT');base=arm.edit_bones.new('root');base.head=(0,0,0);base.tail=(0,0,.15)
for name,(a,b) in rest.items():
 bone=arm.edit_bones.new(name);bone.head=a;bone.tail=b;bone.parent=base;bone.use_connect=False
bpy.ops.object.mode_set(mode='OBJECT');rig.show_in_front=True;arm.display_type='STICK';rig['notice']='Geometric proxy only; not approved Jack likeness, production skin, collision or gameplay.'
for k in CHANNELS:rig[k]=0.0
for k in ['rifle_visible','pistol_visible','climb_visible']:rig[k]=0.0

def material(n,c):m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);return m
skin=material('Face proxy – NOT likeness',(.51,.39,.29));suit=material('Dark neutral motion suit',(.105,.15,.20));joint=material('Joint tracking marker',(.70,.47,.14));black=material('Boot and cap proxy',(.035,.042,.049));white=material('Eye whites',(.8,.83,.81));iris=material('Eye markers',(.08,.13,.17));lips=material('Lip marker',(.26,.085,.065));grey=material('Inert prop geometry',(.15,.16,.16));ground=material('Neutral calibration ground',(.19,.22,.25));blockmat=material('Climb object proxy',(.38,.42,.43))
def attach(o,bone):
 world=o.matrix_world.copy();o.parent=rig;o.parent_type='BONE';o.parent_bone=bone;o.matrix_world=world;return o

def sphere(n,loc,scale,mat,bone=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,location=loc);o=bpy.context.object;o.name=n;o.scale=scale;o.data.materials.append(mat);bpy.context.view_layer.update();return attach(o,bone) if bone else o

def cube(n,loc,dim,mat,bone=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.scale=dim;o.data.materials.append(mat);bpy.context.view_layer.update();return attach(o,bone) if bone else o

def segment(n,a,b,r,mat,bone):
 o=sphere(n,(a+b)/2,(r,r,(b-a).length*.55),mat);o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler();bpy.context.view_layer.update();attach(o,bone);return o
for name,(a,b) in rest.items():
 if name=='head':continue
 r=.065 if 'arm' in name else .095 if 'thigh' in name else .072 if 'shin' in name else .05 if 'hand' in name or 'neck' in name else .08
 if name in ['spine','chest']:r=.145 if name=='spine' else .18
 segment('Proxy '+name,a,b,r,black if 'foot' in name else suit,name)
 if name.startswith(('thigh','shin','upper_arm','forearm')):sphere('Joint '+name,a,(.055,.055,.055),joint,name)
# Proportional stylized face, separate geometric control markers. Front +Y.
head_mid=(rest['head'][0]+rest['head'][1])/2;hx,hy,hz=head_mid
sphere('Head neutral geometry',head_mid,(.105,.090,.128),skin,'head')
# Driver offsets use parent-local coordinates captured from actual attachment; face control is a technical proxy, not a skin/muscle model.
def drive(o,path,index,expr,variables):
 f=o.driver_add(path,index);d=f.driver;d.type='SCRIPTED';d.expression=expr
 for vname,prop in variables.items():v=d.variables.new();v.name=vname;v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='["'+prop+'"]'
 return f
for sign,side in [(-1,'L'),(1,'R')]:
 eye=sphere('Eye '+side,(hx+sign*.044,hy+.083,hz+.035),(.025,.012,.014),white,'head');pupil=sphere('Gaze '+side,(hx+sign*.044,hy+.095,hz+.035),(.010,.006,.010),iris,'head');brow=cube('Brow '+side,(hx+sign*.044,hy+.090,hz+.064),(.041,.008,.009),black,'head');cheek=sphere('Cheek '+side,(hx+sign*.066,hy+.071,hz-.006),(.018,.008,.015),skin,'head')
 # Bone local offsets: head rests along local Y (world Z), so local Y is elevation; actual axis verified through initial matrix.
 for o in [eye,pupil]:drive(o,'scale',2,f'{o.scale.z}*(1-.88*min(1,b+.65*q))',{'b':'blink','q':'eye_squint'})
 drive(pupil,'location',0,f'{pupil.location.x}+.008*x',{'x':'gaze_x'});drive(pupil,'location',1,f'{pupil.location.y}+.008*z',{'z':'gaze_z'})
 drive(brow,'location',1,f'{brow.location.y}+.018*r-.009*k',{'r':'brow_raise','k':'brow_knit'});drive(brow,'rotation_euler',2,f'{brow.rotation_euler.z}+({sign})*.24*k',{'k':'brow_knit'});drive(cheek,'location',1,f'{cheek.location.y}+.010*c',{'c':'cheek_raise'})
corner=[]
for sign in (-1,1):
 o=sphere('Mouth corner '+str(sign),(hx+sign*.035,hy+.086,hz-.052),(.016,.008,.007),lips,'head');drive(o,'location',1,f'{o.location.y}+.020*s-.018*f',{'s':'smile','f':'frown'});corner.append(o)
upper=sphere('Upper lip center',(hx,hy+.095,hz-.054),(.028,.008,.006),lips,'head');lower=sphere('Lower lip center',(hx,hy+.093,hz-.063),(.028,.008,.007),lips,'head');drive(lower,'location',1,f'{lower.location.y}-.024*j+.004*p',{'j':'jaw_open','p':'lip_press'});drive(upper,'scale',2,f'{upper.scale.z}*(1-.42*p)',{'p':'lip_press'});drive(lower,'scale',2,f'{lower.scale.z}*(1-.42*p)',{'p':'lip_press'})
# Inert block placeholders communicate a pose only, do not model weapon operation or firing.
for prop,length in [('rifle',.68),('pistol',.20)]:
 a,b=rest['hand.R'];o=cube(prop+' inert silhouette placeholder',a+Vector((0,length*.35,.015)),(.055,length,.070),grey,'hand.R');
 # hide_render driver (0/1); no firing or mechanics.
 f=o.driver_add('hide_render');d=f.driver;d.type='SCRIPTED';d.expression='v<.5';v=d.variables.new();v.name='v';v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path=f'["{prop}_visible"]'
# animation actions, every authored sample keys exact fixed-length segments
rig.animation_data_create();actions={};audit={}
def set_body(segments,info):
 for name,(a,b) in segments.items():
  pb=rig.pose.bones[name];pb.rotation_mode='QUATERNION';pb.matrix=Matrix.Translation(a)@(b-a).to_track_quat('Y','Z').to_matrix().to_4x4()
 # independently turn head, using body coordinate Z viewing direction; no translate.
 if info['head_turn']:
  pb=rig.pose.bones['head'];m=pb.matrix.copy();pb.matrix=Matrix.Translation(m.translation)@Matrix.Rotation(info['head_turn'],4,'Z')@m.to_3x3().to_4x4()

def key(frame,segments,info,face):
 set_body(segments,info)
 for pb in rig.pose.bones:
  if pb.name=='root':continue
  for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=frame,group=pb.name)
 for k in CHANNELS:rig[k]=face.get(k,0);rig.keyframe_insert(data_path=f'["{k}"]',frame=frame,group='Face controls')
 for prop in ('rifle','pistol'):rig[prop+'_visible']=float(info['prop']==prop);rig.keyframe_insert(data_path=f'["{prop}_visible"]',frame=frame,group='Prop markers')
for name,duration in CLIPS.items():
 action=bpy.data.actions.new('BODY_'+name);rig.animation_data.action=action;action.use_fake_user=True;frames=max(2,round(duration*24)+1);worst=0;maxbone=0;contacterr=0;prev=None
 for f in range(1,frames+1):
  t=(f-1)/(frames-1);segments,info=pose(name,t);key(f,segments,info,{'breath':.10+.05*math.sin(2*math.pi*t)});worst=max(worst,max(info['residuals'].values()));
  if prev:
   for c,on in info['contacts'].items():
    if on and prev['contacts'].get(c):contacterr=max(contacterr,(Vector(info['endpoints'][c])-Vector(prev['endpoints'][c])).length)
  prev=info
 for fc in action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 actions[name]=action;audit[name]={'frames':frames,'duration_s':duration,'max_target_residual_m':round(worst,4),'max_stance_slide_sample_m':round(contacterr,4),'status':'keyframed proxy; contact residual review required' if worst>.025 else 'keyframed proxy; visual/engine review required'}
for name in STATES:
 action=bpy.data.actions.new('FACE_'+name);rig.animation_data.action=action;action.use_fake_user=True
 for f in range(1,73):
  t=(f-1)/71;seg,info=pose('Idle',t);key(f,seg,info,expression(name,t))
 for fc in action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 actions['face_'+name]=action
# stage and two camera angles. No native 4K, no gameplay, no photo-realism claim.
cube('Ground',(0,0,-.035),(9,9,.07),ground);block=cube('Generic climb object',(0,.59,.275),(.9,1.06,.55),blockmat);block.hide_render=True
for pos,energy,size in [((3,4,5),420,4),((-3,-2,4),260,3)]:
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=energy;o.data.size=size;o.rotation_euler=(Vector((0,0,1))-o.location).to_track_quat('-Z','Y').to_euler()
s.world=bpy.data.worlds.new('Neutral stage');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.28,.30,.33,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.5
bpy.ops.object.camera_add(location=(3.4,5.8,2.7));cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=3.1;cam.rotation_euler=(Vector((0,.35,.90))-cam.location).to_track_quat('-Z','Y').to_euler();s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.threads_mode='FIXED';s.render.threads=4;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.frame_start=1;s.frame_end=49
# Actual evaluated bone lengths verified at representative frames per action.
maxerr=0
for name,act in actions.items():
 rig.animation_data.action=act;end=int(act.frame_range[1]);
 for f in (1,max(1,end//2),end):
  s.frame_set(f);bpy.context.view_layer.update()
  for pb in rig.pose.bones:
   if pb.name!='root':maxerr=max(maxerr,abs((pb.tail-pb.head).length-pb.bone.length))
assert maxerr<.002,maxerr
report={'actions':len(actions),'body_actions':len(CLIPS),'face_actions':len(STATES),'segment_bones':len(rest),'max_evaluated_bone_length_error_m':round(maxerr,7),'body_audit':audit,'status':'technical proxy; no human visual approval or final game integration','face_controls':CHANNELS,'missing':['approved likeness mesh and skin deformation','full hand/finger contact and collision','terrain and physics integration','lip sync, tears, swallowing and facial muscle deformation','engine retargeting, performance and user acceptance']}
(out/'rig-audit.json').write_text(json.dumps(report,indent=2)+'\n')
rig.animation_data.action=actions['Idle'];s.frame_set(1);s.render.filepath=str(out/'idle.png');bpy.ops.wm.save_as_mainfile(filepath=str(out/'DEAD-SIGNAL-Jack-Movement-Foundation.blend'))
# Compact stills only; retained frames are visual diagnostics, not finished cinematics.
for name,f in [('Walk',11),('Run',9),('Crouch_Idle',18),('Cover_Lean',18),('Step_Up',25),('Mantle_Up',30),('Rifle_Raise',21),('Pistol_Raise',17)]:
 rig.animation_data.action=actions[name];block.hide_render=name in ('Step_Up','Mantle_Up') and False or True
 if name in ('Step_Up','Mantle_Up'):block.hide_render=False;block.scale.z=.4 if name=='Step_Up' else .55;block.location.z=block.scale.z/2
 s.frame_set(f);s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
block.hide_render=True;cam.location=(0,3.4,1.55);cam.data.ortho_scale=.42;cam.rotation_euler=(Vector((0,0,1.56))-cam.location).to_track_quat('-Z','Y').to_euler()
for name in ('Neutral','Fear','Grief','Joy','Anger','Relief','Concealed_Mixed'):
 rig.animation_data.action=actions['face_'+name];s.frame_set(31);s.render.filepath=str(out/('Face_'+name+'.png'));bpy.ops.render.render(write_still=True)
