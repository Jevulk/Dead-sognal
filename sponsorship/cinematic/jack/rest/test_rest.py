"""Independent saved-file signature/pose validation; no real mesh or collision claim."""
import bpy,sys,os,json,hashlib,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rest_motion import CLIPS,pose,L
out=Path(sys.argv[sys.argv.index('--')+1]);baseline=json.loads((out/'baseline-action-sha256.json').read_text())
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
assert len(bpy.data.actions)==38+len(CLIPS)
assert all(sig(bpy.data.actions[n])==v for n,v in baseline.items())
rig=bpy.data.objects['Jack_Motion_Proxy'];s=bpy.context.scene;preview={};audit={}
def knee_angle(seg,side):
 a,k=seg['thigh.'+side];_,b=seg['shin.'+side];return math.degrees((a-k).angle(b-k))
def endpoint(seg,k):
 tag,side=k.split('_');return seg[{'foot':'shin','elbow':'upper_arm','shoulder':'upper_arm'}[tag]+'.'+side][0 if tag=='shoulder' else 1]
for n in CLIPS:
 prev=None;maxres=0;maxslide=0;maxbone=0;maxelbow=0;maxface=0;maxshoulder=0;minangle=180;maxfootpitch=0;support_count=2
 for i in range(201):
  seg,m=pose(n,i/200);maxres=max(maxres,max(m['residuals'].values()))
  for name,(a,b) in seg.items():assert abs((b-a).length-L[name.split('.')[0]])<1e-5
  if prev:
   for k,on in m['contacts'].items():
    if k.startswith('foot') and on and prev[1]['contacts'].get(k):maxslide=max(maxslide,(endpoint(seg,k)-endpoint(prev[0],k)).length)
  if m['amount']>.999 and n.startswith('Sit'):maxelbow=max(maxelbow,max(m['elbow_gap'].values()))
  if m['face']>.99:maxface=max(maxface,max(m['face_gap'].values()))
  if m.get('shoulder_surface_gap') is not None and m['amount']>.999:maxshoulder=max(maxshoulder,m['shoulder_surface_gap']);minangle=min(minangle,*[knee_angle(seg,side) for side in ('L','R')])
  for side in ('L','R'):
   a,b=seg['foot.'+side];maxfootpitch=max(maxfootpitch,abs(b.z-a.z))
   if n.startswith('Sit'):assert abs(a.z-.09)<.001
  support_count=min(support_count,sum(v for k,v in m['contacts'].items() if k.startswith('foot')))
  prev=(seg,m)
 assert maxres<.002 and maxslide<.001 and maxelbow<.005 and maxface<.012 and maxshoulder<.005 and support_count>=1,(n,maxres,maxslide,maxelbow,maxface,maxshoulder,support_count)
 if 'Shoulder' in n:assert minangle>135,(n,minangle)
 action=bpy.data.actions['BODY_'+n];rig.animation_data.action=action;end=int(action.frame_range[1]);samples=[];evaluated_contact_error=0
 for f in range(1,end+1):
  s.frame_set(f);bpy.context.view_layer.update();actual={b.name:[list(b.head),list(b.tail)] for b in rig.pose.bones if b.name!='root'}
  assert (Vector(actual["head"][0])-Vector(actual["neck"][1])).length<.002,(n,f,"head must remain connected to neck")
  for b in rig.pose.bones:
   if b.name!='root':maxbone=max(maxbone,abs((b.tail-b.head).length-b.bone.length))
  expected,m=pose(n,(f-1)/(end-1))
  for k,on in m['contacts'].items():
   if on:
    tag,side=k.split('_');bone={'foot':'shin','elbow':'upper_arm','shoulder':'upper_arm'}[tag]+'.'+side
    actual_end=Vector(actual[bone][0 if tag=='shoulder' else 1]);target=endpoint(expected,k);evaluated_contact_error=max(evaluated_contact_error,(actual_end-target).length)
  samples.append({'bones':actual,'contacts':m['contacts'],'seat_height':m['seat_height']})
 assert maxbone<.002 and evaluated_contact_error<.002
 if n=='Sit_Face_Cover_Hold':
  assert float(rig['brow_knit'])>.5
 if n.startswith('Shoulder') and n.endswith('Idle'):
  a=samples[0]['bones']['shin.L'][1];b=samples[0]['bones']['shin.R'][1]
  assert a[0]>b[0] and abs(a[1]-b[1])>.18
 preview[n]=samples;audit[n]={'frames':end,'max_target_residual_m':round(maxres,7),'max_analytic_planted_foot_drift_m':round(maxslide,7),'max_elbow_to_knee_marker_error_m':round(maxelbow,7),'max_cheek_to_hand_segment_error_m':round(maxface,7),'max_shoulder_surface_marker_error_m':round(maxshoulder,7),'min_supported_knee_angle_deg':round(minangle,2) if 'Shoulder' in n else None,'max_foot_pitch_vertical_delta_m':round(maxfootpitch,7),'max_evaluated_bone_length_error_m':round(maxbone,7),'max_evaluated_supported_marker_error_m':round(evaluated_contact_error,7)}
(out/'preview-joints.json').write_text(json.dumps(preview));(out/'rest-test-result.json').write_text(json.dumps({'result':'PASS','previous_action_hashes_verified':len(baseline),'new_actions':len(CLIPS),'total_actions':len(bpy.data.actions),'samples_per_clip':201,'tested_seat_heights_m':[.40,.46,.52],'clips':audit,'limitations':'Analytic marker and evaluated transform validation only; no actual skin/surface collision, balance/physics, full hand or approved likeness verification.'},indent=2)+'\n')
print('PASS',len(baseline),'preserved actions,',len(CLIPS),'new actions.')
