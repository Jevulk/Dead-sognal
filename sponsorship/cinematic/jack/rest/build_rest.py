"""Append contact-focused technical Actions to the preserved Foundation 02 .blend."""
import bpy,sys,os,json,math,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rest_motion import CLIPS,pose,L,emotional_controls
from motion_library import CHANNELS
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(parents=True,exist_ok=True)
rig=bpy.data.objects['Jack_Motion_Proxy'];s=bpy.context.scene
def signature(a):
 return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
original={a.name:signature(a) for a in bpy.data.actions}
assert len(original)==38
for n,duration in CLIPS.items():
 action=bpy.data.actions.new('BODY_'+n);action.use_fake_user=True;rig.animation_data.action=action
 frames=round(duration*24)+1
 for f in range(1,frames+1):
  t=(f-1)/(frames-1);seg,info=pose(n,t)
  for name,(a,b) in seg.items():
   pb=rig.pose.bones[name];pb.rotation_mode='QUATERNION';rot=(b-a).to_track_quat('Y','Z').to_matrix().to_4x4()
   if name=='head':rot=Matrix.Rotation(info['head_turn'],4,'Z')@rot
   pb.matrix=Matrix.Translation(a)@rot
  for pb in rig.pose.bones:
   if pb.name=='root':continue
   for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=f,group=pb.name)
  for k in CHANNELS:
   rig[k]=emotional_controls(n,t,info['face']).get(k,0);rig.keyframe_insert(data_path=f'["{k}"]',frame=f,group='Face controls')
  for prop in ('rifle','pistol'):
   rig[prop+'_visible']=0.;rig.keyframe_insert(data_path=f'["{prop}_visible"]',frame=f,group='Prop markers')
 for fc in action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
# Optional stage fixture collections, hidden by default; enable one for visual contact review.
def fixture(name,boxes):
 col=bpy.data.collections.new('FIXTURE | '+name);s.collection.children.link(col)
 mat=bpy.data.materials.get('Interaction fixture') or bpy.data.materials.new('Interaction fixture');mat.diffuse_color=(.18,.27,.30,1)
 for label,loc,dim in boxes:
  bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name+' | '+label;o.scale=dim;o.data.materials.append(mat)
  for c in list(o.users_collection):c.objects.unlink(o)
  col.objects.link(o)
 col.hide_render=True;col.hide_viewport=True
for h in (.40,.46,.52):
 fixture('Seat %.2fm'%h,[('surface',(0,-.28,h-.05),(.90,.51,.10)),('base',(0,-.28,(h-.10)/2),(.78,.43,h-.10))])
fixture('Shoulder left',[('wall',(-.54,0,.95),(.08,1.60,1.90))])
fixture('Shoulder right',[('wall',(.54,0,.95),(.08,1.60,1.90))])
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
assert all(signature(bpy.data.actions[n])==v for n,v in original.items())
rig.animation_data.action=bpy.data.actions['BODY_Sit_Thighs_Rest'];s.frame_start=1;s.frame_end=85;s.frame_set(1)
(out/'baseline-action-sha256.json').write_text(json.dumps(original,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'DEAD-SIGNAL-Jack-Rest-Foundation-v3.blend'))
