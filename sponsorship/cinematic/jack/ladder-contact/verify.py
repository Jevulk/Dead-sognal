import bpy,sys,hashlib,json,math
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from ladder_contact import calc,R,Y,WIDTH
d=json.loads((root/'contact-audit.json').read_text());rig=bpy.data.objects['Jack_Motion_Proxy'];s=bpy.context.scene
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
assert len(bpy.data.actions)==65 and all(sig(bpy.data.actions[k])==v for k,v in d['legacy_signatures'].items())
audit={};preview=[]
for n,reverse in [('BODY_Ladder_Contact_Ascend_v12',False),('BODY_Ladder_Contact_Descend_v12',True)]:
 rig.animation_data.action=bpy.data.actions[n];maxbone=maxgap=maxdrift=maxcenter=0.;mincontacts=4;prev=None
 for i in range(673):
  f=1+i/8;s.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update();t=(f-1)/84;b,inf=calc(1-t if reverse else t)
  actual={k:[list(rig.pose.bones[k].head),list(rig.pose.bones[k].tail)] for k in b}
  maxbone=max(maxbone,max((V(actual[k][p])-b[k][p]).length for k in actual for p in [0,1]))
  maxcenter=max(maxcenter,abs(actual['spine'][0][0]));mincontacts=min(mincontacts,sum(inf['contacts'].values()));markers={}
  for k,row in inf['limbs'].items():
   part,side=k.split('_');end=V(actual[part+'.'+side][0]);marker=end+V((0,.10,-.0775) if part=='foot' else (0,.105,.015));markers[k]=list(marker)
   if inf['contacts'][k]:
    maxgap=max(maxgap,(marker-V(row['target'])).length)
    if prev and prev[0][k]:maxdrift=max(maxdrift,(marker-V(prev[1][k])).length)
  if i%8==0 and not reverse:preview.append({'bones':actual,'contacts':inf['contacts'],'limbs':inf['limbs'],'markers':markers})
  prev=(inf['contacts'],markers)
 print(n,maxbone,maxgap,maxdrift,mincontacts,maxcenter)
 assert maxbone<.005 and maxgap<.005 and maxdrift<.005 and mincontacts>=3 and maxcenter<.001
 audit[n]={'subframe_samples':673,'max_position_error_m':maxbone,'max_planted_contact_error_m':maxgap,'max_consecutive_planted_drift_m':maxdrift,'min_support_points':mincontacts,'max_lateral_spine_offset_m':maxcenter}
d['saved_file_verification']={'status':'PASS: legacy signatures and subframe endpoint/marker diagnostics only','actions':audit}
(root/'contact-audit.json').write_text(json.dumps(d,indent=2)+'\n');(root/'saved-preview.json').write_text(json.dumps(preview))
