"""Independent saved action verification: 29 clips, no production skin/mesh certification."""
import bpy,json,math,hashlib
from pathlib import Path
from mathutils import Matrix,Vector as V
p=Path(__file__).resolve().parent;s=bpy.context.scene;d=json.loads((p/'clips.json').read_text())
r=bpy.data.objects['Jack_Motion_Proxy'];h=bpy.data.objects['M19 V27-derived left hand'];g=json.loads((p.parent/'m19-physical/geometry.json').read_text())
def clear(v,rad):
 x,y=v[:2]
 if not(213+rad<=x<=224-rad and -18+rad<=y<=-6-rad):return False
 for o in g['collision_rects']:
  a,b,c,e=o['rect'];dx=x-max(a,min(x,c));dy=y-max(b,min(y,e))
  if math.hypot(dx,dy)<rad:return False
 return True
def sig(a):return hashlib.sha256(repr([(fc.data_path,fc.array_index,[(tuple(k.co),k.interpolation) for k in fc.keyframe_points]) for fc in a.fcurves]).encode()).hexdigest()
assert len(d['clips'])==29
out=[]
for c in d['clips']:
 r.matrix_world=Matrix(c['base']);t=bpy.data.objects[c['fixture']]
 for obj,n in zip([r,h,t],c['actions']):obj.animation_data.action=bpy.data.actions[n]
 pos=[];quat=[];wrist=[];arm=[];grip=[];feet=[];switch=[]
 kind=c['id'].split('_')[-1];power='POWER' in c['id']
 for fr in range(1,c['frames']+1):
  s.frame_set(fr);bpy.context.view_layer.update();w=r.matrix_world@r.pose.bones['forearm.L'].tail;wrist.append((w-h.matrix_world@h.pose.bones['palm.L'].head).length)
  for n in ['upper_arm.L','forearm.L']:arm.append(abs(r.pose.bones[n].length-r.data.bones[n].length))
  assert clear(r.matrix_world@r.pose.bones['spine'].head,.3),(c['id'],fr)
  fp=[r.matrix_world@r.pose.bones[n].head for n in ['foot.L','foot.R']]
  assert all(clear(q,.13) for q in fp);feet.append(fp)
  pos.append(t.matrix_world.translation.copy());quat.append(t.matrix_world.to_quaternion())
  if not power and (10<=fr<=26 if kind!='remove' else 12<=fr<=28):
   inv=t.matrix_world.inverted()
   for n,side in [('index',.017),('thumb',-.018)]:
    tip=inv@(h.matrix_world@h.pose.bones[n+'.3.L'].tail);grip.append((tip-V((0,side,-.012))).length)
  if power and 7<=fr<=14:
   inv=t.matrix_world.inverted()
   # Grip pad center is 8–9 mm out from the +/-9 mm side faces; front x=-24 mm.
   for n,side in [('index',-.017),('thumb',.018)]:
    tip=inv@(h.matrix_world@h.pose.bones[n+'.3.L'].tail);switch.append((tip-V((-.024,side,0))).length)
 dist=(pos[-1]-pos[0]).length;angle=quat[0].rotation_difference(quat[-1]).angle;angle=min(angle,2*math.pi-angle)
 pre=10 if kind!='remove' else 12
 if power:pre=10
 stationary=max((q-pos[0]).length for q in pos[:pre]);before=quat[0].rotation_difference(quat[pre-1]).angle;before=min(before,2*math.pi-before)
 drift=max((a-b).length for pair in feet for a,b in zip(pair,feet[0]))
 rec={'clip':c['id'],'frames':len(pos),'max_wrist_m':max(wrist),'max_limb_length_error_m':max(arm),'max_stationary_foot_drift_m':drift,'pregrip_fixture_translation_m':stationary,'pregrip_fixture_rotation_rad':before,'translation_m':dist,'rotation_degrees':math.degrees(angle),'max_locked_grip_error_m':max(grip) if grip else None,'max_switch_pad_center_error_m':max(switch) if switch else None}
 print(rec,flush=True)
 assert max(wrist)<.001 and max(arm)<.001 and drift<.001 and stationary<.0001 and before<.001,(c['id'],rec)
 if power:assert abs(angle-.5)<.001 and max(switch)<.001,(c['id'],rec)
 elif kind=='rotate':assert dist<.0001 and abs(angle-math.pi/2)<.0001 and max(grip)<.001,(c['id'],rec)
 else:assert abs(dist-.1)<.0001 and angle<.0001 and max(grip)<.001,(c['id'],rec)
 out.append(rec)
(p/'saved-verification.json').write_text(json.dumps({'clips':len(out),'frames':sum(x['frames'] for x in out),'max_wrist_m':max(x['max_wrist_m'] for x in out),'max_grip_m':max(x['max_locked_grip_error_m'] or 0 for x in out),'max_switch_pad_error_m':max(x['max_switch_pad_center_error_m'] or 0 for x in out),'min_reach_margin_m':min(c['reach_margin_m'] for c in d['clips']),'source_actions_present':len([a for a in bpy.data.actions if not a.name.startswith('R19_')]),'results':out,'scope':'static stance, rigid skeletal endpoints, staged token and reference starting angle; no mesh collision or dynamic runtime'},indent=2)+'\n')
