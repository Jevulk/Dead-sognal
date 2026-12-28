import bpy,sys,hashlib,json,math
from pathlib import Path
from mathutils import Matrix,Vector
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from ladder_contact import calc,R,Y,WIDTH,SPACING,BASE,SCHEDULE
out=root
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old={a.name:sig(a) for a in bpy.data.actions};assert len(old)==63
# Fail closed: no out-of-range IK or unsupported interval.
samples=[];maxerr=0.;maxgap=0.;mincontacts=4;maxcenter=0.;maxrad=0.;mindrift=0.;prior=None
for i in range(401):
 bones,info=calc(i/400);mincontacts=min(mincontacts,sum(info['contacts'].values()));maxerr=max(maxerr,max(info['residuals'].values()));maxcenter=max(maxcenter,abs(bones['spine'][0].x))
 for k,d in info['limbs'].items():
  m=Vector(d['marker']);assert abs(m.x)<WIDTH/2
  if info['contacts'][k]:
   gap=(m-Vector(d['target'])).length;maxgap=max(maxgap,gap)
   if prior and prior['contacts'][k]:mindrift=max(mindrift,(m-Vector(prior['limbs'][k]['marker'])).length)
   if k.startswith('hand'):
    for v in d['wrap']:
     p=Vector(v);rad=math.hypot(p.y-Y,p.z-d['rung_z']);maxrad=max(maxrad,abs(rad-(R+.008)))
 prior=info
 samples.append({'bones':{k:[list(a),list(b)] for k,(a,b) in bones.items()},**info})
print('analytic',maxerr,maxgap,mincontacts,maxcenter,maxrad,mindrift)
assert mincontacts>=3 and maxcenter<1e-5 and maxerr<.002 and maxgap<.002 and maxrad<.002 and mindrift<.002
frames=85
for name,reverse in [('BODY_Ladder_Contact_Ascend_v12',False),('BODY_Ladder_Contact_Descend_v12',True)]:
 act=bpy.data.actions.new(name);act.use_fake_user=True;rig.animation_data.action=act
 for i in range((frames-1)*4+1):
  frame=1+i/4;t=i/((frames-1)*4);bones,_=calc(1-t if reverse else t);sc.frame_set(int(frame),subframe=frame-int(frame))
  for k,(a,b) in bones.items():
   pb=rig.pose.bones[k];pb.rotation_mode='QUATERNION';pb.matrix=Matrix.Translation(a)@(b-a).to_track_quat('Y','Z').to_matrix().to_4x4()
   for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=frame,group=k)
 for fc in act.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
assert all(sig(bpy.data.actions[k])==v for k,v in old.items())
rig.animation_data.action=bpy.data.actions['BODY_Ladder_Contact_Ascend_v12'];sc.frame_set(1);sc.frame_end=frames
bpy.ops.wm.save_as_mainfile(filepath=str(out/'DEAD-SIGNAL-Jack-Ladder-Contact-v12.blend'))
(out/'contact-audit.json').write_text(json.dumps({'status':'analytic marker checks pass; physical mesh and grip not verified','legacy_signatures':old,'legacy_count':len(old),'new_actions':2,'total_actions':len(bpy.data.actions),'samples':401,'bake_subframes_per_frame':4,'min_support_points':mincontacts,'max_center_offset_m':maxcenter,'max_ik_residual_m':maxerr,'max_contact_marker_error_m':maxgap,'max_consecutive_planted_drift_m':mindrift,'max_wrap_radial_error_m':maxrad,'fixture':{'width_m':WIDTH,'rung_spacing_m':SPACING,'rung_radius_m':R},'schedule':SCHEDULE,'limitations':['rigid marker geometry not a skinned palm/fingers or boot','one-rung cycle only; mount/dismount and physics open','no photorealistic Jack mesh, actual grip forces, collision, cloth, or engine validation']},indent=2)+'\n')
(out/'samples.json').write_text(json.dumps(samples))
