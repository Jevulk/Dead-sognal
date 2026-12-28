"""Read-only Foundation 04 audit and provisional pose interpolation bridge.
Does not solve contact, physics, root-motion alignment or production retargeting."""
import bpy, sys, json, hashlib, math
from pathlib import Path
from mathutils import Vector, Matrix
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
rig=bpy.data.objects['Jack_Motion_Proxy']; scene=bpy.context.scene; fps=24
def sig(a):
 return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
before={a.name:sig(a) for a in bpy.data.actions}; assert len(before)==53
def sample(name,last):
 a=bpy.data.actions['BODY_'+name];rig.animation_data.action=a
 scene.frame_set(int(a.frame_range[1 if last else 0]));bpy.context.view_layer.update()
 return {b.name:b.matrix.copy() for b in rig.pose.bones if b.name!='root'}
# These are intentionally local pose bridges, not an arbitrary teleport across world coordinates.
pairs=[('Walk','Step_Up'),('Walk','Mantle_Up'),('Idle','Ladder_Ascend'),('Ladder_Descend','Idle'),
 ('Idle','Car_Enter'),('Car_Exit','Idle'),('Idle','Truck_Enter'),('Truck_Exit','Idle'),
 ('Walk','Fence_Lean_Enter'),('Fence_Lean_Exit','Idle')]
rows=[]
for old,new in pairs:
 a=sample(old,True);b=sample(new,False)
 # Match horizontal spine anchor only. Destination interaction surface must be placed by a future contact solver.
 delta=a['spine'].translation-b['spine'].translation;delta.z=0
 b={k:Matrix.Translation(delta)@m for k,m in b.items()}
 name='BRIDGE_'+old+'_to_'+new
 action=bpy.data.actions.new(name);action.use_fake_user=True;rig.animation_data.action=action
 n=17; maxstep=0;prior=None
 for i in range(n):
  t=i/(n-1);w=t*t*(3-2*t);frame=i+1
  scene.frame_set(frame)
  for k in a:
   loc=a[k].translation.lerp(b[k].translation,w)
   rot=a[k].to_quaternion().slerp(b[k].to_quaternion(),w)
   pb=rig.pose.bones[k];pb.rotation_mode='QUATERNION';pb.matrix=Matrix.Translation(loc)@rot.to_matrix().to_4x4()
   for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=frame,group=k)
  bpy.context.view_layer.update()
  marks={k:rig.pose.bones[k].head.copy() for k in a}
  if prior:maxstep=max(maxstep,max((marks[k]-prior[k]).length for k in marks))
  prior=marks
 for fc in action.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
 # Verify written action endpoint matrices, including saved bone positions.
 errs=[]
 for frame,target in [(1,a),(n,b)]:
  scene.frame_set(frame);bpy.context.view_layer.update()
  errs.append(max((rig.pose.bones[k].head-target[k].translation).length for k in target))
 assert max(errs)<0.002,(name,errs)
 rows.append(dict(action=name,source=old,destination=new,frame_count=n,duration_s=(n-1)/fps,
  horizontal_alignment_m=[round(delta.x,6),round(delta.y,6)],
  max_unblended_marker_displacement_m=round(max((a[k].translation-b[k].translation).length for k in a),6),
  max_blended_frame_marker_step_m=round(maxstep,6),max_endpoint_position_error_m=round(max(errs),8),
  status='proxy endpoint continuity only; contact/velocity/mesh/collision unverified'))
after={a.name:sig(a) for a in bpy.data.actions if a.name in before};assert before==after
rig.animation_data.action=bpy.data.actions['BRIDGE_Walk_to_Step_Up'];scene.frame_set(1);scene.frame_end=17
bpy.ops.wm.save_as_mainfile(filepath=str(out/'DEAD-SIGNAL-Jack-Interaction-Transitions-v10.blend'))
(out/'interaction-transition-audit.json').write_text(json.dumps(dict(status='PASS: endpoint position continuity and legacy signatures only',legacy_action_count=len(before),legacy_signatures=before,new_bridge_count=len(rows),total_actions=len(bpy.data.actions),bridges=rows,
 missing=['full ladder mount/dismount and cycle assembly','fence vault (mantle is not vault)','door open/close handle + hinge','vehicle door actuation/clearance and seat occupancy','physical hand/foot, velocity and collider validation','skinned photoreal rig and living environment']),indent=2)+'\n')
print('PASS',len(before),len(rows),len(bpy.data.actions))
