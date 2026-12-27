"""Append contact-focused technical Actions to the preserved Foundation 01 .blend."""
import bpy,sys,os,json,math,hashlib
from pathlib import Path
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from interaction_motion import CLIPS,pose,L
from motion_library import CHANNELS
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(parents=True,exist_ok=True)
rig=bpy.data.objects['Jack_Motion_Proxy'];s=bpy.context.scene
def signature(a):
 return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
original={a.name:signature(a) for a in bpy.data.actions}
assert len(original)==26
for n,duration in CLIPS.items():
 action=bpy.data.actions.new('BODY_'+n);action.use_fake_user=True;rig.animation_data.action=action
 frames=round(duration*24)+1
 for f in range(1,frames+1):
  t=(f-1)/(frames-1);seg,info=pose(n,t)
  for name,(a,b) in seg.items():
   pb=rig.pose.bones[name];pb.rotation_mode='QUATERNION';pb.matrix=Matrix.Translation(a)@(b-a).to_track_quat('Y','Z').to_matrix().to_4x4()
  pb=rig.pose.bones['head'];m=pb.matrix.copy();pb.matrix=Matrix.Translation(m.translation)@Matrix.Rotation(info['head_turn'],4,'Z')@m.to_3x3().to_4x4()
  for pb in rig.pose.bones:
   if pb.name=='root':continue
   for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=f,group=pb.name)
  for k in CHANNELS:
   rig[k]=.10+.04*math.sin(2*math.pi*t) if k=='breath' else max(0,1-abs(t-.55)/.06) if k=='blink' else 0
   rig.keyframe_insert(data_path=f'["{k}"]',frame=f,group='Face controls')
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
fixture('Fence',[('post L',(-.58,.45,.54),(.07,.07,1.08)),('post R',(.58,.45,.54),(.07,.07,1.08)),('top rail',(0,.45,1.08),(1.16,.07,.07)),('low rail',(0,.39,.18),(1.16,.07,.07))])
fixture('Wall',[('wall',(0,-.30,.95),(1.44,.08,1.90))])
for name,floor in [('Car',.16),('Truck',.42)]:
 seat=floor+.40
 fixture(name,[('floor',(.11,.60,floor-.04),(1.14,.79,.08)),('seat',(-.06,.685,seat-.06),(.48,.41,.12)),('seat back',(-.30,.685,seat+.25),(.08,.41,.50)),('door edge L',(-.44,.21,(floor+1.47+floor*.4)/2),(.06,.06,1.47-floor*.6)),('door edge R',(.63,.21,(floor+1.47+floor*.4)/2),(.06,.06,1.47-floor*.6))])
fixture('Ladder', [('rail L',(-.34,.36,1.22),(.06,.06,2.36)),('rail R',(.34,.36,1.22),(.06,.06,2.36))]+[('rung '+str(i),(0,.36,.17+.30*i),(.68,.055,.055)) for i in range(8)])
bpy.context.view_layer.objects.active=rig;rig.select_set(True)
assert all(signature(bpy.data.actions[n])==v for n,v in original.items())
rig.animation_data.action=bpy.data.actions['BODY_Fence_Lean_Idle'];s.frame_start=1;s.frame_end=73;s.frame_set(1)
(out/'baseline-action-sha256.json').write_text(json.dumps(original,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'DEAD-SIGNAL-Jack-Interactions-v2.blend'))
