import bpy,sys,hashlib,json,math
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from vault import state,MODES
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old=json.loads((root/'baseline-signatures.json').read_text());assert len(bpy.data.actions)==76 and all(sig(bpy.data.actions[k])==v for k,v in old.items())
audit={};preview=[]
for mode,d in MODES.items():
 if mode!='Running':continue
 rig.animation_data.action=bpy.data.actions['BODY_Fence_'+mode+'_v18'];frames=round(d['duration']*25);N=frames*16
 maxpos=maxgap=maxdrift=0.;clearance=10.;first={};last={};prev=None;boot_clearance=10.;seen=set();air=[];crossings={s:[] for s in "LR"};pair_dist=[];prior_y={};pelvis_yaws=[];foot_pitches=[];knee_flex=[];envelope=10.
 for i in range(N+1):
  f=1+i/16;t=i/N;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();b,inf=state(t,mode);actual={k:[list(rig.pose.bones[k].head),list(rig.pose.bones[k].tail)] for k in b};markers={}
  maxpos=max(maxpos,max((V(actual[k][p])-b[k][p]).length for k in b for p in (0,1)))
  lateral=V(actual['thigh.R'][0])-V(actual['thigh.L'][0]);pelvis_yaws.append(math.degrees(math.atan2(lateral.y,lateral.x)))
  for ss in 'LR':
   v=(V(actual['foot.'+ss][1])-V(actual['foot.'+ss][0])).normalized();foot_pitches.append(math.degrees(math.asin(max(-1,min(1,v.z)))))
   if .76<=t<=.88:
    a,k=map(V,actual['thigh.'+ss]);_,ank=map(V,actual['shin.'+ss]);knee_flex.append(math.degrees((k-a).angle(ank-k)))
  for k,(a,c) in actual.items():
   a,c=V(a),V(c)
   if k.startswith('hand'):continue
   if a.y*c.y<0:
    q=a+(c-a)*(-a.y/(c.y-a.y));clearance=min(clearance,q.z-d['H']);radius=.045 if k.startswith('forearm') else .065 if k.startswith(('thigh','shin','upper_arm')) else .12 if k in ('spine','chest') else .05;envelope=min(envelope,q.z-d['H']-radius)
  for k,kind in inf['contacts'].items():
   part,s=k.split('_');bone=actual[part+'.'+s];direction=(V(bone[1])-V(bone[0])).normalized();offset=direction.to_track_quat('Y','Z')@V((0,.10,-.0775)) if part=='foot' else V((0,.10,-.035));marker=V(bone[0])+offset;markers[k]=list(marker)
   if part=='foot' and abs(marker.y)<.025:boot_clearance=min(boot_clearance,marker.z-d['H'])
   if kind!='none':
    first.setdefault(k+':'+kind,t);last[k+':'+kind]=t;seen.add(kind)
    maxgap=max(maxgap,(marker-V(inf['limbs'][k]['target'])).length)
    if prev and prev[0][k]==kind:maxdrift=max(maxdrift,(marker-V(prev[1][k])).length)
  if t>d['takeoff'] and t<min(d['land']) and all(inf['contacts']['foot_'+s]=='none' for s in 'LR'):
   air.append(t)
  for s in 'LR':
   y=markers['foot_'+s][1]
   if s in prior_y and prior_y[s]<0<=y:crossings[s].append(t)
   if s in prior_y and prior_y[s]>=0>y:raise AssertionError(('reverse crossing',mode,s,t))
   prior_y[s]=y
  if .48<=t<=.58:pair_dist.append((V(markers['foot_L'])-V(markers['foot_R'])).length)
  if i%16==0:preview.append({'mode':mode,'H':d['H'],'t':t,'seconds':(f-1)/25,'bones':actual,'markers':markers,'contacts':inf['contacts']})
  prev=(inf['contacts'],markers)
 # Keep thresholds tight and independent of output. Fixed contact windows and plane crossings are checked from reopened animation.
 assert maxpos<.006 and maxgap<.004 and maxdrift<.004 and clearance>.015 and boot_clearance>-.01,(mode,maxpos,maxgap,maxdrift,clearance,boot_clearance)
 assert min(pelvis_yaws)<-25 and min(foot_pitches)<-20 and max(foot_pitches)>5
 assert max(knee_flex)>25 and envelope>0
 assert len(crossings['L'])==len(crossings['R'])==1
 assert abs(crossings['L'][0]-crossings['R'][0])*frames/25<.08
 assert air and air[-1]-air[0]>.38 and all(abs(b-a-1/N)<1e-8 for a,b in zip(air,air[1:])) and max(pair_dist)<.39
 assert seen=={'rail','ground'}
 assert all(crossings[s][0] in air for s in 'LR')
 assert ('rail' in seen and 'ground' in seen and (mode!='Tall' or ('cap' in seen and 'foothold' in seen)))
 assert len([k for k in first if k.startswith('hand')])==len(d['hands'])
 assert all(inf['contacts']['foot_'+s]=='ground' and markers['foot_'+s][1]>.5 for s in 'LR')
 audit[mode]={'samples':N+1,'duration_seconds':frames/25,'fixture_height_m':d['H'],'max_pose_error_m':maxpos,'max_contact_error_m':maxgap,'max_planted_drift_m':maxdrift,'min_non_hand_centerline_plane_clearance_m':clearance,'min_sole_marker_near_plane_clearance_m':boot_clearance,'support_types':sorted(seen),'pelvis_yaw_min_deg':min(pelvis_yaws),'foot_pitch_range_deg':[min(foot_pitches),max(foot_pitches)],'max_landing_knee_flex_deg':max(knee_flex),'min_illustrative_radius_plane_margin_m':envelope,'both_boots_airborne_seconds':(air[-1]-air[0])*frames/25,'boot_crossing_delta_seconds':abs(crossings['L'][0]-crossings['R'][0])*frames/25,'max_boot_separation_near_crossing_m':max(pair_dist),'first_contact_normalized':first,'last_contact_normalized':last}
out={'status':'PASS: saved marker and centerline plane tests only','existing_actions_unchanged':75,'new_provisional_actions':1,'total_actions':76,'actions':audit,'limitations':['fixture dimensions and timing provisional','single ideal obstacle plane and marker checks, not physical or mesh collision or full body clearance','no skinned hand/boot, equipment, forces, cloth, locomotion blend, photoreal likeness or gameplay verification']}
(root/'vault-audit.json').write_text(json.dumps(out,indent=2)+'\n');(root/'saved-preview.json').write_text(json.dumps(preview));print(json.dumps(out))
