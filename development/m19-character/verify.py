"""Reopen R17 saved scene and verify body source action, feet and camera clearance."""
import bpy,math,json,hashlib,sys
from pathlib import Path
p=Path(__file__).parent;sys.path.insert(0,str(p));from camera_policy import clear,camera,g
s=bpy.context.scene;rig=bpy.data.objects['Jack_Motion_Proxy'];cam=s.camera
old=bpy.data.actions['BODY_Walk'];sig=hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in old.fcurves]).encode()).hexdigest()
a=json.loads((p/'audit.json').read_text());assert sig==a['source_action_signature']
last=None;slips=[];camera_error=[];actor=[]
for f in range(1,102):
 s.frame_set(f);bpy.context.view_layer.update()
 center=rig.matrix_world@rig.pose.bones['spine'].head;pos=(center.x,center.y);actor.append(pos)
 assert clear(*pos,g['player']['radius']);expected=camera(pos,(1,0));assert expected['valid']
 assert clear(cam.location.x,cam.location.y,.15);camera_error.append(math.dist(cam.location,expected['position']))
 feet=[rig.matrix_world@rig.pose.bones[n].head for n in ['foot.L','foot.R']]
 if last:
  for x,y in zip(last,feet):
   if x.z<.095 and y.z<.095:slips.append((x-y).length)
 last=feet
assert max(camera_error)<1e-4 and max(slips)<.025
assert abs(cam.data.lens-26)<1e-6
out={'frames_reopened':len(actor),'preserved_walk_signature':sig,'max_camera_position_error_m':max(camera_error),'planted_intervals':len(slips),'max_planted_foot_drift_m':max(slips),'actor_displacement_m':actor[-1][0]-actor[0][0],'lens_mm':cam.data.lens,'status':'saved technical proxy checks passed; not production model, skinned mesh or live gameplay'}
(p/'saved-verification.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
