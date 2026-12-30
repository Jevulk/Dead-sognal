"""Independent saved-file evidence. Run Blender on generated M19-token-contact-study.blend."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector as V
p=Path(__file__).resolve().parent
sc=bpy.data.scenes['M19 R12 token contact study'];bpy.context.window.scene=sc
r=bpy.data.objects['M19 V27-derived left hand'];token=bpy.data.objects['Token study 102mm']
prior=[a for a in bpy.data.actions if a.name not in ['HAND_M19_Left_TokenSeatTurn_R12','FIXTURE_M19_TokenSeatTurn_R12']]
assert len(prior)==89
positions=[];quats=[];errors=[];clear=[]
for fr in range(1,67):
 sc.frame_set(fr);bpy.context.view_layer.update()
 positions.append(token.matrix_world.translation.copy());quats.append(token.matrix_world.to_quaternion())
 if 20<=fr<=48:
  inv=token.matrix_world.inverted()
  for n,side in [('index',.017),('thumb',-.018)]:
   tip=inv@(r.matrix_world@r.pose.bones[n+'.3.L'].tail);errors.append((tip-V((0,side,-.012))).length)
  # conservative centerline check only for the other digits against front face
  for n in ['middle','ring','little']:
   for j in range(1,4):
    v=inv@(r.matrix_world@r.pose.bones[n+'.'+str(j)+'.L'].tail)
    if math.hypot(v.x,v.y)<.051:clear.append(-.006-v.z)
stationary=max((p-positions[0]).length for p in positions[:20])
seat=(positions[31]-positions[19]).length
rotate=quats[31].rotation_difference(quats[47]).angle;rotate=min(rotate,2*math.pi-rotate)
lock=max((p-positions[31]).length for p in positions[31:48])
print("MEASURED",stationary,seat,rotate,lock,max(errors),min(clear) if clear else None,flush=True)
assert stationary<1e-4 and abs(seat-.1)<1e-4 and abs(rotate-math.pi/2)<1e-4 and lock<1e-4 and max(errors)<.001
a={'source_actions':len(prior),'saved_frames':len(positions),'pregrip_motion_m':stationary,'seat_travel_m':seat,'rotation_degrees':math.degrees(rotate),'rotation_center_drift_m':lock,'max_grip_point_error_m':max(errors),'other_digit_centerline_min_face_clearance_m':min(clear) if clear else None,'limitation':'centerline only; actual mesh skin, wrist/forearm and collision not certified'}
(p/'saved-verification.json').write_text(json.dumps(a,indent=2)+'\n');print(a)
