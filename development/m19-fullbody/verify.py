"""Reopen and measure independent pose/fixture geometry from saved R18 file."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector as V
p=Path(__file__).resolve().parent;s=bpy.context.scene;r=bpy.data.objects['Jack_Motion_Proxy'];h=bpy.data.objects['M19 V27-derived left hand'];t=bpy.data.objects['Token study 102mm']
g=json.loads((p.parent/'m19-physical/geometry.json').read_text())
room=next(x['rect'] for x in g['rooms'] if x['id']=='D')
def clear(v,rad):
 x,y=v[:2]
 if not(room[0]+rad<=x<=room[2]-rad and room[1]+rad<=y<=room[3]-rad):return False
 for ob in g['collision_rects']:
  a,b,c,d=ob['rect'];dx=x-max(a,min(x,c));dy=y-max(b,min(y,d))
  if math.hypot(dx,dy)<rad:return False
 return True
positions=[];quats=[];grip=[];wrist=[];stance=[];lens=[];foot=[];frees=[];center=[];clearance=[]
for fr in range(1,125):
 s.frame_set(fr);bpy.context.view_layer.update()
 w=r.matrix_world@r.pose.bones['forearm.L'].tail;d=h.matrix_world@h.pose.bones['palm.L'].head
 wrist.append((w-d).length)
 for n in ['upper_arm.L','forearm.L']:lens.append(abs(r.pose.bones[n].length-r.data.bones[n].length))
 a=r.matrix_world@r.pose.bones['spine'].head;center.append(a.copy());assert clear(a,.3),(fr,a)
 fe=[r.matrix_world@r.pose.bones[n].head for n in ['foot.L','foot.R']]
 for v in fe:assert clear(v,.13),(fr,v)
 if foot:
  for x,y in zip(foot[-1],fe):
   if x.z<.095 and y.z<.095:stance.append((x-y).length)
 foot.append(fe)
 positions.append(t.matrix_world.translation.copy());quats.append(t.matrix_world.to_quaternion())
 if 62<=fr<=90:
  inv=t.matrix_world.inverted()
  for n,side in [('index',.017),('thumb',-.018)]:
   tip=inv@(h.matrix_world@h.pose.bones[n+'.3.L'].tail);grip.append((tip-V((0,side,-.012))).length)
 # Sleeve hidden; measure wrist and arm endpoints against physical front of casing (223.62).
 clearance.extend([223.62-v.x for v in [r.matrix_world@r.pose.bones[n].head for n in ['upper_arm.L','forearm.L','hand.L']]])
stationary=max((q-positions[0]).length for q in positions[:62]);seat=(positions[73]-positions[61]).length
rot=quats[73].rotation_difference(quats[89]).angle;rot=min(rot,2*math.pi-rot)
drift=max((q-positions[73]).length for q in positions[73:90])
out={'frames':124,'walk_m':center[25].x-center[0].x,'max_wrist_attachment_error_m':max(wrist),'max_arm_length_error_m':max(lens),'max_planted_foot_drift_m':max(stance),'planted_foot_intervals':len(stance),'max_grip_error_m':max(grip),'pregrip_motion_m':stationary,'seat_travel_m':seat,'rotation_degrees':math.degrees(rot),'rotation_center_drift_m':drift,'min_arm_centerline_cabinet_clearance_m':min(clearance),'scope':'rigid bone centerlines and static floor checks only; not mesh collision, actual skin or runtime'}
print(out,flush=True)
assert max(wrist)<.001 and max(lens)<.001 and max(stance)<.025 and max(grip)<.001
assert stationary<.0001 and abs(seat-.1)<.0001 and abs(rot-math.pi/2)<.0001 and drift<.0001
(p/'saved-verification.json').write_text(json.dumps(out,indent=2)+'\n')
