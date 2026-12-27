"""Reopen saved model and check 201 analytic samples, every animation key, and legacy preservation."""
import bpy,sys,json,math,hashlib
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from seat_correction import CLIPS,NEW,pose,L
out=Path(sys.argv[sys.argv.index('--')+1]);base=json.loads((out/'baseline-hashes.json').read_text())
def sig(a,skip=()):
 return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves if not any(f.data_path.startswith('pose.bones["'+b+'"]') for b in skip)]).encode()).hexdigest()
assert len(bpy.data.actions)==53
assert all(sig(bpy.data.actions[n],base['skip'] if n in base['changed'] else ())==h['non_corrected'] for n,h in base['actions'].items())
rig=bpy.data.objects['Jack_Motion_Proxy'];s=bpy.context.scene;preview={};audit={}
for n in CLIPS:
 maxerr=maxface=maxpalm=0.;minangle=180.;maxangle=0.;minforward=1.;before=None
 for i in range(201):
  seg,m,arms=pose(n,i/200)
  for k,(a,b) in seg.items():assert abs((b-a).length-L[k.split('.')[0]])<1e-5
  for side,d in arms.items():
   minangle=min(minangle,d['elbow_angle_deg']);maxangle=max(maxangle,d['elbow_angle_deg'])
   if m['amount']>.999 and m['face']<.001:
    minforward=min(minforward,d['wrist_forward_offset_m'])
    if n!='Sit_Palms_On_Thighs':assert d['elbow_angle_deg']>90 and d['wrist_forward_offset_m']>.15
   if d['face_marker_gap_m'] is not None:maxface=max(maxface,d['face_marker_gap_m'])
   if d['palm_thigh_gap_m'] is not None:maxpalm=max(maxpalm,d['palm_thigh_gap_m'])
   assert abs(seg['foot.'+side][0].z-.09)<.001 and abs(seg['foot.'+side][1].z-.09)<.001
  if i==100:before=arms['R']
 assert minangle>35 and maxangle<=180 and maxface<.015 and maxpalm<.015,(n,minangle,maxface,maxpalm)
 a=bpy.data.actions['BODY_'+n];rig.animation_data.action=a;end=int(a.frame_range[1]);samples=[]
 for f in range(1,end+1):
  s.frame_set(f);bpy.context.view_layer.update();actual={b.name:[list(b.head),list(b.tail)] for b in rig.pose.bones if b.name!='root'}
  expected,m,arms=pose(n,(f-1)/(end-1))
  for side in ('L','R'):
   for part in ('upper_arm','forearm','hand','foot'):
    k=part+'.'+side
    for point in (0,1):maxerr=max(maxerr,(Vector(actual[k][point])-expected[k][point]).length)
  assert (Vector(actual['head'][0])-Vector(actual['neck'][1])).length<.002
  samples.append({'bones':actual,'contacts':m['contacts'],'seat_height':m['seat_height']})
 assert maxerr<.002,(n,maxerr)
 audit[n]={'min_elbow_angle_deg':round(minangle,2),'max_elbow_angle_deg':round(maxangle,2),'min_forward_wrist_offset_at_rest_m':round(minforward,6) if minforward<1 else None,'max_cheek_marker_gap_m':round(maxface,6),'max_palm_marker_gap_m':round(maxpalm,6),'max_saved_arm_or_foot_marker_error_m':round(maxerr,7),'sample_mid_right_arm':{k:round(v,5) if v is not None else None for k,v in before.items()}};preview[n]=samples
# Keep unaffected legacy Actions intact; check head anchor in each Action at start/mid/end
for a in bpy.data.actions:
 rig.animation_data.action=a;end=int(a.frame_range[1])
 for f in (1,max(1,end//2),end):
  s.frame_set(f);bpy.context.view_layer.update();assert (rig.pose.bones['head'].head-rig.pose.bones['neck'].tail).length<.002
(out/'preview-joints.json').write_text(json.dumps(preview));(out/'seat-correction-tests.json').write_text(json.dumps({'result':'PASS','old_action_count':52,'corrected_existing_body_actions':len(base['changed']),'new_body_actions':1,'total_actions':53,'unchanged_entire_legacy_actions':52-len(base['changed']),'all_non_seated_arm_curves_unchanged':True,'samples_per_clip':201,'actions':audit,'limitations':'Geometric joint and contact marker checks, not skin, real collision, full finger pose or human photorealism.'},indent=2)+'\n')
print('PASS: 8 existing seated actions corrected, 1 new palms variant, 44 others unchanged.')
