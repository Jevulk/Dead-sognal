"""Independent reopen: verify baked joints, planted soles, actual hinge and handle, sampled clearance."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from door import state,MODES,HINGE,DOOR_LENGTH
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene;door=bpy.data.objects['V21_Door_Hinge'];knob=bpy.data.objects['V21_Handle_Marker']
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old=json.loads((root/'baseline-signatures.json').read_text());assert len(bpy.data.actions)==82 and all(sig(bpy.data.actions[k])==v for k,v in old.items())
audit={};preview=[]
for mode,d in MODES.items():
 rig.animation_data.action=bpy.data.actions['BODY_BuildingDoor_'+mode+'_v21'];frames=round(d['duration']*25);N=frames*8
 pose=contact=angleerr=drift=0.;clear=10.;jamb=10.;prev=None;events={};counts={}
 for i in range(N+1):
  f=1+i/8;t=i/N;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
  b,inf=state(t,mode);actual={k:[list(rig.pose.bones[k].head),list(rig.pose.bones[k].tail)] for k in b}
  dg=bpy.context.evaluated_depsgraph_get();a=door.evaluated_get(dg).rotation_euler.z;hp=knob.evaluated_get(dg).matrix_world.translation
  angleerr=max(angleerr,abs(a-inf['angle']));pose=max(pose,max((V(actual[k][j])-b[k][j]).length for k in b for j in (0,1)))
  markers={}
  for k,kind in inf['contacts'].items():
   part,s=k.split('_');p,q=map(V,actual[part+'.'+s]);m=p+(q-p).normalized()*.10+(V((0,0,-.0775)) if part=='foot' else V((0,0,0)));markers[k]=list(m)
   if kind!='none':
    counts[k+':'+kind]=counts.get(k+':'+kind,0)+1
    contact=max(contact,(m-(hp if kind=='handle' else V(inf['targets'][k]))).length)
    if prev and kind=='ground' and prev[0][k]=='ground':drift=max(drift,(m-V(prev[1][k])).length)
  dv=V((math.cos(a),math.sin(a),0))
  for k,(p,q) in actual.items():
   p,q=V(p),V(q)
   if not k.startswith(('hand','forearm')):
    for j in range(11):
     v=p+(q-p)*j/10-HINGE;r=v.dot(dv)
     if 0<r<DOOR_LENGTH and 0<v.z<2.05:clear=min(clear,abs(v.x*dv.y-v.y*dv.x))
   if (p.y*q.y<0):
    z=p+(q-p)*(-p.y/(q.y-p.y));jamb=min(jamb,.60-abs(z.x))
  if i%8==0:preview.append({'mode':mode,'t':t,'seconds':(f-1)/25,'bones':actual,'markers':markers,'contacts':inf['contacts'],'angle':a,'handle':list(hp)})
  prev=(inf['contacts'],markers)
 audit[mode]={'samples':N+1,'max_pose_error_m':pose,'max_contact_error_m':contact,'max_planted_foot_drift_m':drift,'max_hinge_error_rad':angleerr,'non_hand_forearm_sampled_leaf_centerline_margin_m':clear,'sampled_aperture_crossing_margin_m':jamb,'contact_sample_counts':counts}
 print(mode,audit[mode],flush=True)
 assert pose<.006 and contact<.005 and drift<.005 and angleerr<.001 and clear>.025 and jamb>.025
out={'status':'PASS: reopened joint, markers, hinge and sampled centerline checks','existing_actions_unchanged':80,'new_provisional_actions':2,'total_actions':82,'actions':audit,'limitations':['proxy only; no final skin, gripping fingers, physical forces, mesh collision, production locomotion blend or photoreal likeness','push/casual and pull/cautious are paired studies, not independently blended acting controls']}
(root/'door-audit.json').write_text(json.dumps(out,indent=2)+'\n');(root/'saved-preview.json').write_text(json.dumps(preview))
