"""V4 natural seated elbow/forearm adjustment. Preserve previously approved non-arm geometry."""
import math,sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent/'rest'))
from mathutils import Vector
from rest_motion import CLIPS as V3_CLIPS,pose as v3_pose,L,smooth,v,lerp
from motion_library import two_link
CLIPS={n:d for n,d in V3_CLIPS.items() if n.startswith('Sit')}
NEW='Sit_Palms_On_Thighs'
CLIPS[NEW]=3.5
def point_segment_gap(p,a,b):
 d=b-a;u=max(0,min(1,(p-a).dot(d)/d.length_squared));return (p-(a+d*u)).length
def pose(n,t):
 seg,m=v3_pose('Sit_Thighs_Rest' if n==NEW else n,t);amount=m['amount'];face=m['face'];arm={}
 for side,sign in [('L',-1),('R',1)]:
  shoulder,elbow=seg['upper_arm.'+side];_,old_wrist=seg['forearm.'+side]
  neck,head=seg['head'];head_dir=(head-neck).normalized()
  cheek=neck+head_dir*.11+v(sign*.064,.065,0)
  # Keep elbow support; do NOT fold wrist back toward hip. Forearms reach forward
  # and slightly inward over knees, with wrists relaxed and hands softly down.
  # A small outward bias avoids overlap between hands.
  forward=v(-sign*.18,.80,-.40).normalized()
  down=v(-sign*.08,.42,-.91).normalized()
  toward=(cheek-elbow).normalized()
  # Spherical interpolation avoids near-zero blended vector; arm transitions share endpoints.
  fore=forward.slerp(toward,face) if face>0 else forward
  hanging=v(sign*.06,.03,-.99).normalized()
  fore=hanging.slerp(fore,amount) if amount<1 else fore
  wrist=elbow+fore*L['forearm']
  face_dir=(cheek-wrist).normalized()
  handdir=down.slerp(face_dir,face) if face>0 else down
  handdir=hanging.slerp(handdir,amount) if amount<1 else handdir
  tip=wrist+handdir*L['hand']
  palm_gap=None
  if n==NEW:
   # Distinct palms-on-thighs rest: elbow is free/near the side rather than forcing a backward forearm while pinned to kneecap.
   ha,k=seg['thigh.'+side];thigh_direction=(k-ha).normalized()
   palm_target=ha.lerp(k,.86)+v(sign*.018,0,.068)
   wrist_target=palm_target-thigh_direction*.06
   elbow,wrist,reach=two_link(shoulder,wrist_target,L['upper_arm'],L['forearm'],v(sign*.40,-1,-.65))
   tip=wrist+thigh_direction*L['hand']
   palm_gap=point_segment_gap(palm_target,wrist,tip)
   seg['upper_arm.'+side]=(shoulder,elbow);m['contacts'].pop('elbow_'+side,None);m['contacts']['palm_'+side]=True
  seg['forearm.'+side]=(elbow,wrist);seg['hand.'+side]=(wrist,tip)
  old_angle=math.degrees((shoulder-elbow).angle(old_wrist-elbow))
  angle=math.degrees((shoulder-elbow).angle(wrist-elbow))
  arm[side]={'old_elbow_angle_deg':old_angle,'elbow_angle_deg':angle,'old_wrist_forward_offset_m':old_wrist.y-elbow.y,'wrist_forward_offset_m':wrist.y-elbow.y,'palm_thigh_gap_m':palm_gap,'face_marker_gap_m':point_segment_gap(cheek,wrist,tip) if face>.99 else None}
 return seg,m,arm
