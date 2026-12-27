"""CPS-001: original contact-aware seated and shoulder-rest pose studies, metre units."""
import math,sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from mathutils import Vector
from motion_library import L,two_link,smooth,blend,expression,STATES
V=Vector
CLIPS={'Sit_Down':2.1,'Sit_Thighs_Rest':3.5,'Sit_Face_Cover_Enter':1.5,'Sit_Face_Cover_Hold':3.5,'Sit_Face_Cover_Release':1.5,'Sit_Stand':2.1,
'Shoulder_Rest_Enter':1.9,'Shoulder_Rest_Idle':3.5,'Shoulder_Rest_Exit':1.9,
'Sit_Thighs_Low':3.0,'Sit_Thighs_High':3.0,
'Shoulder_Right_Enter':1.9,'Shoulder_Right_Idle':3.5,'Shoulder_Right_Exit':1.9}
HEIGHTS=(.40,.46,.52)
def v(x,y,z):return V((x,y,z))
def lerp(a,b,t):return a.lerp(b,t)
def leg(hip,foot,sign):
 a=hip+v(sign*.11,0,0);k,b,e=two_link(a,foot,L['thigh'],L['shin'],v(0,1,0))
 return a,k,b,e
def seat_pose(height=.46,amount=1.,face=0.,idle=0.):
 # Sit on a calibrated horizontal seat with feet fixed on the floor. Upright-to-seated hips lower and shift rearwards.
 hip=v(0,-.04-.12*amount,.85*(1-amount)+(height+.075)*amount)
 feet={s:v(sign*.16,.34,.09) for s,sign in [('L',-1),('R',1)]}
 legs={s:leg(hip,feet[s],sign) for s,sign in [('L',-1),('R',1)]}
 # Explicit elbow-on-knee target. Find torso forward angle where shoulder–elbow has exact upper-arm length.
 # At full sit, palms rest rearward on thighs; raising to face rotates forearms around supported elbows.
 target=legs['R'][1]+v(0,.0,.045)
 def shoulder(theta):
  return hip+v(.19,.50*math.sin(theta),.50*math.cos(theta)-.05)
 a,b=0.05,1.52
 for _ in range(40):
  m=(a+b)/2
  if (shoulder(m)-target).length>L['upper_arm']:a=m
  else:b=m
 theta=(a+b)/2
 theta=blend(.08,theta,amount)
 # Intermediate descents need not keep elbows supported: that is the hold acceptance criterion.
 # Subtle breathing changes the head independently rather than breaking elbow support.
 torso=v(0,math.sin(theta),math.cos(theta));sp=hip+torso*L['spine'];ch=sp+torso*L['chest']
 neck_dir=v(0,math.sin(.28+1.30*face),math.cos(.28+1.30*face))
 neck=ch+neck_dir*L['neck'];head_dir=v(0,math.sin(.45+1.60*face+.025*idle),math.cos(.45+1.60*face+.025*idle))
 head=neck+head_dir*L['head']
 seg={'spine':(hip,sp),'chest':(sp,ch),'neck':(ch,neck),'head':(neck,head)}
 res={};contacts={'foot_L':True,'foot_R':True};elbow_gap={};face_gap={}
 for s,sign in [('L',-1),('R',1)]:
  ha,k,ank,e=legs[s];seg['thigh.'+s]=(ha,k);seg['shin.'+s]=(k,ank);seg['foot.'+s]=(ank,ank+v(0,L['foot'],0));res['foot_'+s]=e
  sh=ch+v(sign*.19,0,-.05);desired=k+v(0,0,.045)
  e_target=lerp(sh+v(sign*.045,0,-.28),desired,amount)
  # Fixed upper arm to knee support; use explicit joint instead of wrist IK to avoid elbow drift.
  elbow=sh+(e_target-sh).normalized()*L['upper_arm']
  elbow_gap[s]=(elbow-desired).length
  thigh_dir=(ha-k).normalized()
  relaxed=(thigh_dir+v(0,0,.08)).normalized()
  # Face target uses a provisional cheek position in front of the angled head; palm approximated by 0.12 m hand.
  cheek=neck+head_dir*.11+v(sign*.064,.065,0)
  toward=(cheek-elbow).normalized()
  direction=lerp(relaxed,toward,face).normalized()
  hanging=v(sign*.06,.03,-.99).normalized()
  direction=lerp(hanging,direction,amount).normalized()
  wrist=elbow+direction*L['forearm']
  palm_dir=lerp(relaxed,(cheek-wrist).normalized(),face).normalized() if amount>.99 else direction
  tip=wrist+palm_dir*L['hand']
  seg['upper_arm.'+s]=(sh,elbow);seg['forearm.'+s]=(elbow,wrist);seg['hand.'+s]=(wrist,tip)
  if face>.99:
   d=tip-wrist;u=max(0,min(1,(cheek-wrist).dot(d)/d.length_squared));face_gap[s]=(cheek-(wrist+d*u)).length
  if amount>.999:contacts['elbow_'+s]=True
 return seg,{'contacts':contacts,'elbow_gap':elbow_gap,'face_gap':face_gap,'residuals':res,'seat_height':height,'head_turn':.035*idle*(1-face),'face':face,'amount':amount}
def shoulder_pose(amount,idle=0):
 # Left shoulder near surface x=-.49; crossed ankles with modestly flexed knees, weight on trailing leg.
 hip=v(-.07*amount,0,.88+.015*amount);torso=v(-math.sin(.36*amount),.018*idle*amount,math.cos(.36*amount)).normalized()
 sp=hip+torso*L['spine'];ch=sp+torso*L['chest'];neck=ch+v(.03,0,.095).normalized()*L['neck'];head=neck+v(.01,0,.2).normalized()*L['head']
 seg={'spine':(hip,sp),'chest':(sp,ch),'neck':(ch,neck),'head':(neck,head)}
 contacts={};res={};feet={'L':v(-.13,0,.09),'R':v(.13,0,.09)}
 # Shift support right foot first, then cross left in front. Place both in final stance.
 a=smooth(amount/.48);b=smooth((amount-.50)/.50)
 feet['R']=lerp(feet['R'],v(-.08,-.09,.09),a);feet['L']=lerp(feet['L'],v(.045,.16,.09),b)
 if 0<a<1:feet['R'].z+=.045*math.sin(math.pi*a)
 if 0<b<1:feet['L'].z+=.045*math.sin(math.pi*b)
 contacts['foot_R']=a>=1 or a<=0;contacts['foot_L']=b>=1 or b<=0
 for s,sign in [('L',-1),('R',1)]:
  ha,k,ank,e=leg(hip,feet[s],sign);seg['thigh.'+s]=(ha,k);seg['shin.'+s]=(k,ank);seg['foot.'+s]=(ank,ank+v(0,L['foot'],0));res['foot_'+s]=e
  sh=ch+v(sign*.19,0,-.05);hand=sh+v((.085 if s=='L' else .035)*amount+sign*.055*(1-amount),.06+.02*idle*amount,-.47);el,w,e=two_link(sh,hand,L['upper_arm'],L['forearm'],v(.25 if s=='L' else 1,.8,-.25));seg['upper_arm.'+s]=(sh,el);seg['forearm.'+s]=(el,w);seg['hand.'+s]=(w,w+(w-el).normalized()*L['hand']);res['hand_'+s]=e
 contacts['shoulder_L']=amount>=.999
 return seg,{'contacts':contacts,'residuals':res,'elbow_gap':{},'face_gap':{},'seat_height':None,'head_turn':.13*idle,'face':0.,'amount':amount,'shoulder_surface_gap':abs(seg['upper_arm.L'][0].x-.065-(-.50))}
def pose(n,t):
 t=max(0,min(1,t));idle=math.sin(2*math.pi*t)
 if n.startswith('Shoulder'):
  seg,info=shoulder_pose(1 if n.endswith('Idle') else smooth(1-t if n.endswith('Exit') else t),idle if n.endswith('Idle') else 0)
  if 'Right' in n:
   swap=lambda k: k[:-1]+('R' if k[-1]=='L' else 'L') if k.endswith(('.L','.R','_L','_R')) else k
   seg={swap(k):tuple(v(-p.x,p.y,p.z) for p in pair) for k,pair in seg.items()}
   info['contacts']={swap(k):w for k,w in info['contacts'].items()};info['residuals']={swap(k):w for k,w in info['residuals'].items()};info['head_turn']*=-1
  return seg,info
 height=.40 if n.endswith('Low') else .52 if n.endswith('High') else .46
 amount=smooth(t) if n=='Sit_Down' else smooth(1-t) if n=='Sit_Stand' else 1
 face=smooth(t) if n.endswith('Cover_Enter') else smooth(1-t) if n.endswith('Cover_Release') else 1 if n.endswith('Cover_Hold') else 0
 return seat_pose(height,amount,face,idle if ('Rest' in n or 'Hold' in n or n.endswith(('Low','High'))) else 0)
def emotional_controls(n,t,face):
 # Quiet fatigue/grief proxy, not a new canon story scene. Keep existing 10 emotions untouched.
 d=expression('Neutral',t)
 for k in d:
  if k not in ('blink','breath'):d[k]=STATES['Grief'].get(k,0)*face
 d['breath']=.1+.06*math.sin(2*math.pi*t)+.14*face
 return d
