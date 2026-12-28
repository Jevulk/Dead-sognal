import bpy,sys,hashlib,json
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from mount import pose,DURATION,EVENTS
from ladder_contact import calc
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old=json.loads((root/'baseline-signatures.json').read_text());assert len(bpy.data.actions)==66 and all(sig(bpy.data.actions[k])==v for k,v in old.items())
rig.animation_data.action=bpy.data.actions['BODY_Ladder_Purposeful_Mount_v13'];preview=[];prev=None;maxpos=maxgap=maxdrift=maxcenter=maxground=0;minposthand=4;minsupport=4;first={};maxgrounddrift=0
def sample(f,b,inf):
 sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 actual={k:[list(rig.pose.bones[k].head),list(rig.pose.bones[k].tail)] for k in b}
 markers={}
 for k in inf['limbs']:
  part,side=k.split('_');markers[k]=list(V(actual[part+'.'+side][0])+V((0,.10,-.0775) if part=='foot' else (0,.105,.015)))
 return actual,markers
for i in range(481):
 t=i/200;f=1+t*25;b,inf=pose(t);actual,markers=sample(f,b,inf)
 maxpos=max(maxpos,max((V(actual[k][p])-b[k][p]).length for k in actual for p in (0,1)));maxcenter=max(maxcenter,abs(actual['spine'][0][0]))
 supports=sum(inf['contacts'].values())+sum(inf['ground'].values());minsupport=min(minsupport,supports)
 if t>=EVENTS['right_hand']:minposthand=min(minposthand,sum(inf['contacts'].values()))
 for k,active in inf['contacts'].items():
  marker=V(markers[k])
  if active:
   first.setdefault(k,t);maxgap=max(maxgap,(marker-V(inf['limbs'][k]['target'])).length)
   if prev and prev[0]['contacts'][k]:maxdrift=max(maxdrift,(marker-V(prev[1][k])).length)
  if inf['ground'].get(k):
   maxground=max(maxground,abs(marker.z))
   if prev and prev[0]['ground'].get(k):maxgrounddrift=max(maxgrounddrift,(marker-V(prev[1][k])).length)
 if t>EVENTS['takeoff'] and t<EVENTS['left_boot']:assert not any(inf['ground'].values()) and all(inf['contacts'][k] for k in ['hand_L','hand_R'])
 if i%8==0:preview.append({'bones':actual,'markers':markers,'contacts':inf['contacts'],'ground':inf['ground'],'seconds':t,'phase':'mount'})
 prev=(inf,markers)
mount_end=actual
assert max(first['hand_L'],first['hand_R'])<EVENTS['takeoff']<min(first['foot_L'],first['foot_R'])
assert max(maxpos,maxgap,maxdrift,maxground,maxgrounddrift)<.005 and minposthand>=2 and minsupport>=1 and maxcenter<.001
rig.animation_data.action=bpy.data.actions['BODY_Ladder_Contact_Ascend_v12'];b,inf=calc(0);actual,_=sample(1,b,inf);join=max((V(actual[k][p])-V(mount_end[k][p])).length for k in b for p in (0,1));assert join<.001
# Preview continuation uses saved V12 action rather than recreating the ascent.
for i in range(1,89):
 t=i/88;b,inf=calc(t);actual,markers=sample(1+t*84,b,inf);preview.append({'bones':actual,'markers':markers,'contacts':inf['contacts'],'ground':{},'seconds':2.4+i/25,'phase':'climb'})
audit={'status':'PASS: saved rig marker geometry only','existing_actions_unchanged':65,'new_provisional_actions':1,'total_actions':66,'saved_file_samples':481,'event_times_seconds':EVENTS,'first_scheduled_contacts_seconds':first,'max_pose_error_m':maxpos,'max_ladder_marker_error_m':maxgap,'max_ladder_planted_drift_m':maxdrift,'max_ground_marker_error_m':maxground,'max_ground_planted_drift_m':maxgrounddrift,'max_center_offset_m':maxcenter,'min_support_markers_total':minsupport,'min_ladder_support_markers_after_both_hands':minposthand,'join_to_existing_ascent_error_m':join,'limitations':['point marker contacts; no collision, physical force, skinned hands, boots, equipment or likeness','timings provisional; no photoreal or runtime acceptance','dismount remains open']}
(root/'mount-audit.json').write_text(json.dumps(audit,indent=2)+'\n');(root/'saved-preview.json').write_text(json.dumps(preview));print(json.dumps(audit))
