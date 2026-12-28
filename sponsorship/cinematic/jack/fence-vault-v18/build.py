import bpy,sys,hashlib,json
from pathlib import Path
from mathutils import Matrix
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from vault import state,MODES
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old={a.name:sig(a) for a in bpy.data.actions};assert len(old)==75
for mode,d in MODES.items():
 if mode!='Running':continue
 name='BODY_Fence_'+mode+'_v18';act=bpy.data.actions.new(name);act.use_fake_user=True;rig.animation_data.action=act;frames=round(d['duration']*25);N=frames*8;previous={}
 for i in range(N+1):
  f=1+i/8;t=i/N;bones,info=state(t,mode);assert max(info['residuals'].values())<.002
  sc.frame_set(int(f),subframe=f-int(f))
  for k,(a,b) in bones.items():
   pb=rig.pose.bones[k];pb.rotation_mode='QUATERNION';pb.matrix=Matrix.Translation(a)@(b-a).to_track_quat('Y','Z').to_matrix().to_4x4()
   q=pb.rotation_quaternion.copy()
   if k in previous and q.dot(previous[k])<0:q.negate();pb.rotation_quaternion=q
   previous[k]=q.copy()
   for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=f,group=k)
 for fc in act.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
assert all(sig(bpy.data.actions[k])==v for k,v in old.items())
rig.animation_data.action=bpy.data.actions['BODY_Fence_Running_v18'];sc.render.fps=25;sc.frame_end=66;sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'DEAD-SIGNAL-Jack-Fence-Traversal-v18.blend'))
(root/'baseline-signatures.json').write_text(json.dumps(old,indent=2)+'\n')
