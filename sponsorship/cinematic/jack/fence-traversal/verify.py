import bpy,sys,hashlib,json
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from vault import state,MODES
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old=json.loads((root/'baseline-signatures.json').read_text());assert len(bpy.data.actions)==73 and all(sig(bpy.data.actions[k])==v for k,v in old.items())
audit={};preview=[]
for mode,d in MODES.items():
 rig.animation_data.action=bpy.data.actions['BODY_Fence_'+mode+'_v16'];frames=round(d['duration']*25);N=frames*16
 maxpos=maxgap=maxdrift=0.;clearance=10.;first={};last={};prev=None;boot_clearance=10.;seen=set()
 for i in range(N+1):
  f=1+i/16;t=i/N;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();b,inf=state(t,mode);actual={k:[list(rig.pose.bones[k].head),list(rig.pose.bones[k].tail)] for k in b};markers={}
  maxpos=max(maxpos,max((V(actual[k][p])-b[k][p]).length for k in b for p in (0,1)))
  for k,(a,c) in actual.items():
   a,c=V(a),V(c)
   if k.startswith('hand'):continue
   if a.y*c.y<0:
    q=a+(c-a)*(-a.y/(c.y-a.y));clearance=min(clearance,q.z-d['H'])
  for k,kind in inf['contacts'].items():
   part,s=k.split('_');marker=V(actual[part+'.'+s][0])+V((0,.10,-.0775) if part=='foot' else (0,.10,-.035));markers[k]=list(marker)
   if part=='foot' and abs(marker.y)<.025:boot_clearance=min(boot_clearance,marker.z-d['H'])
   if kind!='none':
    first.setdefault(k+':'+kind,t);last[k+':'+kind]=t;seen.add(kind)
    maxgap=max(maxgap,(marker-V(inf['limbs'][k]['target'])).length)
    if prev and prev[0][k]==kind:maxdrift=max(maxdrift,(marker-V(prev[1][k])).length)
  if i%16==0:preview.append({'mode':mode,'H':d['H'],'t':t,'seconds':(f-1)/25,'bones':actual,'markers':markers,'contacts':inf['contacts']})
  prev=(inf['contacts'],markers)
 # Keep thresholds tight and independent of output. Fixed contact windows and plane crossings are checked from reopened animation.
 assert maxpos<.006 and maxgap<.004 and maxdrift<.004 and clearance>.015 and boot_clearance>-.01,(mode,maxpos,maxgap,maxdrift,clearance,boot_clearance)
 assert ('rail' in seen and 'ground' in seen and (mode!='Tall' or ('cap' in seen and 'foothold' in seen)))
 assert len([k for k in first if k.startswith('hand')])==len(d['hands'])
 assert all(inf['contacts']['foot_'+s]=='ground' and markers['foot_'+s][1]>.5 for s in 'LR')
 audit[mode]={'samples':N+1,'duration_seconds':frames/25,'fixture_height_m':d['H'],'max_pose_error_m':maxpos,'max_contact_error_m':maxgap,'max_planted_drift_m':maxdrift,'min_non_hand_centerline_plane_clearance_m':clearance,'min_sole_marker_near_plane_clearance_m':boot_clearance,'support_types':sorted(seen),'first_contact_normalized':first,'last_contact_normalized':last}
out={'status':'PASS: saved marker and centerline plane tests only','existing_actions_unchanged':70,'new_provisional_actions':3,'total_actions':73,'actions':audit,'limitations':['fixture dimensions and timing provisional','single ideal obstacle plane and marker checks, not physical or mesh collision or full body clearance','no skinned hand/boot, equipment, forces, cloth, locomotion blend, photoreal likeness or gameplay verification']}
(root/'vault-audit.json').write_text(json.dumps(out,indent=2)+'\n');(root/'saved-preview.json').write_text(json.dumps(preview));print(json.dumps(out))
