import bpy,sys,hashlib,json
from pathlib import Path
from mathutils import Matrix
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from mount import pose,DURATION,EVENTS
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old={a.name:sig(a) for a in bpy.data.actions};assert len(old)==65
act=bpy.data.actions.new('BODY_Ladder_Purposeful_Mount_v13');act.use_fake_user=True;rig.animation_data.action=act
# 60 frames of motion at 25 fps, quarter-frame keys; includes all event frames exactly.
for i in range(241):
 frame=1+i/4;t=i/100;bones,info=pose(t)
 assert max(info['residuals'].values())<.002
 sc.frame_set(int(frame),subframe=frame-int(frame))
 for k,(a,b) in bones.items():
  pb=rig.pose.bones[k];pb.rotation_mode='QUATERNION';pb.matrix=Matrix.Translation(a)@(b-a).to_track_quat('Y','Z').to_matrix().to_4x4()
  for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=frame,group=k)
for fc in act.fcurves:
 for k in fc.keyframe_points:k.interpolation='LINEAR'
assert all(sig(bpy.data.actions[k])==v for k,v in old.items())
sc.render.fps=25;sc.frame_end=61;sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'DEAD-SIGNAL-Jack-Purposeful-Ladder-Mount-v13.blend'))
(root/'baseline-signatures.json').write_text(json.dumps(old,indent=2)+'\n')
