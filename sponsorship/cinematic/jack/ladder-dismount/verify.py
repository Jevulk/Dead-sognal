import bpy,sys,hashlib,json
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from exits import pose,D,TOP,BOTTOM,SHIFT,PLATFORM
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old=json.loads((root/'baseline-signatures.json').read_text());assert len(bpy.data.actions)==68 and all(sig(bpy.data.actions[k])==v for k,v in old.items())
def snap(f):
 sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
 return {k.name:[list(k.head),list(k.tail)] for k in rig.pose.bones}
audit={};preview=[]
for top,name in [(True,'BODY_Ladder_Top_Dismount_v14'),(False,'BODY_Ladder_Bottom_Dismount_v14')]:
 ev=TOP if top else BOTTOM
 rig.animation_data.action=bpy.data.actions['BODY_Ladder_Contact_Ascend_v12' if top else 'BODY_Ladder_Contact_Descend_v12'];oldend=snap(85)
 rig.animation_data.action=bpy.data.actions[name]
 maxpos=maxgap=maxdrift=maxcenter=maxsurface=0;minsupport=4;prev=None;minimum_clearance=10;first={};last={}
 for i in range(1121):
  t=i/400;f=1+t*25;b,inf=pose(t,top);a=snap(f);actual={k:a[k] for k in b};markers={}
  maxpos=max(maxpos,max((V(actual[k][p])-b[k][p]).length for k in b for p in (0,1)));maxcenter=max(maxcenter,abs(actual['spine'][0][0]))
  if i==0:
   shift=V((0,0,SHIFT if top else 0));join=max((V(actual[k][p])-V(oldend[k][p])-shift).length for k in b for p in (0,1));assert join<.001
  supports=sum(inf['contacts'].values())+sum(inf['ground'].values());minsupport=min(minsupport,supports)
  for k in inf['limbs']:
   part,side=k.split('_');marker=V(actual[part+'.'+side][0])+V((0,.10,-.0775) if part=='foot' else (0,.105,.015));markers[k]=list(marker)
   ground=inf['ground'].get(k,False);rung=inf['contacts'][k]
   if rung:last[k]=t
   if ground:
    first.setdefault(k,t);maxsurface=max(maxsurface,abs(marker.z-(PLATFORM if top else 0)))
   if rung or ground:
    maxgap=max(maxgap,(marker-V(inf['limbs'][k]['target'])).length)
    if prev and ((rung and prev[0]['contacts'][k]) or (ground and prev[0]['ground'].get(k))):maxdrift=max(maxdrift,(marker-V(prev[1][k])).length)
   if part=='foot' and top and marker.y>=.55:minimum_clearance=min(minimum_clearance,marker.z-PLATFORM)
  if i%16==0:preview.append({'bones':actual,'markers':markers,'contacts':inf['contacts'],'ground':inf['ground'],'seconds':t,'top':top})
  prev=(inf,markers)
 assert max(maxpos,maxgap,maxdrift,maxsurface)<.005 and maxcenter<.001 and minsupport>=2 and max(first.values())<min(last['hand_L'],last['hand_R'])
 if top:assert minimum_clearance>-.005
 audit[name]={'samples':1121,'max_pose_error_m':maxpos,'max_contact_error_m':maxgap,'max_planted_drift_m':maxdrift,'max_surface_error_m':maxsurface,'max_center_offset_m':maxcenter,'min_support_markers':minsupport,'join_error_m':join,'first_surface_contact_seconds':first,'last_ladder_contact_seconds':last,'platform_marker_min_clearance_m':minimum_clearance if top else None}
d={'status':'PASS: saved rig geometry only','existing_actions_unchanged':66,'new_provisional_actions':2,'total_actions':68,'fixture':{'top_platform_height_m':PLATFORM,'top_platform_edge_y_m':.55,'top_climb_fixture_offset_m':SHIFT},'actions':audit,'limitations':['marker support is not physical weight transfer; collisions, skin, finger wrap, cloth, equipment, likeness, engine and ground locomotion blend unverified','fixture size and timing illustrative only; no new creative approval']}
(root/'dismount-audit.json').write_text(json.dumps(d,indent=2)+'\n');(root/'saved-preview.json').write_text(json.dumps(preview));print(json.dumps(d))
