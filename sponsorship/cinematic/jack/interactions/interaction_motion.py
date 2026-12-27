"""Original provisional contact-driven interaction actions, metres; no gameplay or likeness claim."""
import math
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from mathutils import Vector
from motion_library import L,two_link,smooth,blend
V=Vector
CLIPS={'Fence_Lean_Enter':1.7,'Fence_Lean_Idle':3.0,'Fence_Lean_Exit':1.7,
       'Wall_Lean_Enter':1.5,'Wall_Lean_Idle':3.0,'Wall_Lean_Exit':1.5,
       'Car_Enter':2.8,'Car_Exit':2.8,'Truck_Enter':3.4,'Truck_Exit':3.4,
       'Ladder_Ascend':2.8,'Ladder_Descend':2.8}
def vec(*a):return V(a)
def sample(keys,t):
 for (a,v),(b,w) in zip(keys,keys[1:]):
  if t<=b+1e-8:return [blend(x,y,smooth((t-a)/(b-a))) for x,y in zip(v,w)]
 return keys[-1][1]
def moving(a,b,t,start,end):
 u=smooth((t-start)/(end-start));return a.lerp(b,u)
def pose(name,t):
 t=max(0,min(1,t)); reverse=name.endswith('Exit') or name=='Ladder_Descend'
 if reverse:t=1-t
 contacts={};targets={};yaw=0;lean=0;sidelean=0;head_turn=0
 feet={s:vec(-.12 if s=='L' else .12,0,.09) for s in ('L','R')}
 hands={}
 if name.startswith('Fence'):
  # Grounded left leg; right boot on low rail. Both forearm/wrist markers at top rail during hold.
  idle=name.endswith('Idle');u=1 if idle else smooth(t);q=2*math.pi*t
  hip=vec(-.05*u,.08*u,.84-.035*u+(.005*math.sin(q) if idle else 0))
  lean=.40*u+(.012*math.sin(q) if idle else 0);head_turn=.10*math.sin(q) if idle else .04*u
  feet['R']=moving(feet['R'],vec(.13,.34,.25),t if not idle else 1,.10,.65)
  if not idle and .1<t<.65:feet['R'].z+=.07*math.sin(math.pi*(t-.1)/.55)
  for s in ('L','R'):
   hands[s]=(vec(-.23 if s=='L' else .23,.45,1.08),1 if idle else smooth((t-.2)/.6))
  contacts['foot_L']=True;contacts['foot_R']=idle or t>=.65
  for s in ('L','R'):contacts['hand_'+s]=idle or t>=.8
 elif name.startswith('Wall'):
  idle=name.endswith('Idle');u=1 if idle else smooth(t);q=2*math.pi*t
  # Back against vertical plane at y=-.22; hips shift back and away from feet.
  hip=vec(.045*u,-.13*u,.85-.045*u+(.004*math.sin(q) if idle else 0))
  lean=-.18*u;head_turn=.10*math.sin(q) if idle else .04*u
  feet['L']=moving(feet['L'],vec(-.18,.13,.09),t if not idle else 1,0,.42)
  feet['R']=moving(feet['R'],vec(.16,.07,.09),t if not idle else 1,.45,.85)
  contacts['foot_L']=idle or t>=.42;contacts['foot_R']=idle or t<=.45 or t>=.85
  for s in ('L','R'):hands[s]=(hip+vec(-.21 if s=='L' else .21,.10,.00),u*.65)
 elif name.startswith(('Car','Truck')):
  truck=name.startswith('Truck');floor=.42 if truck else .16;seat=floor+.40
  # Side-entry opening at y=.34; raised truck uses running-board contact. End facing +X.
  keys=[(0,(0,-.35,.86,0,0)),(.19,(0,-.22,.80,.20,0)),(.42,(0,.03,.79,.28,0)),(.64,(0,.40,seat+.16,.31,-.60)),(.84,(0,.62,seat+.04,.12,-1.35)),(1,(0,.66,seat+.04,.02,-math.pi/2))]
  x,y,z,lean,yaw=sample(keys,t);hip=vec(x,y,z);head_turn=.16*math.sin(math.pi*t)
  pf=[(0,(-.12,-.35,.09)),(.19,(-.12,-.35,.09)),(.42,(-.12,.21,floor+.09)),(.68,(-.12,.21,floor+.09)),(.84,(.40,.53,floor+.09)),(1,(.40,.53,floor+.09))]
  qf=[(0,(.12,-.35,.09)),(.42,(.12,-.35,.09)),(.64,(.12,.34,floor+.09)),(.84,(.12,.34,floor+.09)),(1,(.40,.78,floor+.09))]
  feet['L']=V(sample(pf,t));feet['R']=V(sample(qf,t))
  for s in ('L','R'):
   hands[s]=(vec(-.26 if s=='L' else .26,.32,1.32+floor*.55),smooth((t-.06)/.20)*(1-smooth((t-.56)/.22)))
  contacts['foot_L']=t<=.19 or .42<=t<=.68 or t>=.84;contacts['foot_R']=t<=.42 or .64<=t<=.84
  for s in ('L','R'):contacts['hand_'+s]=.26<=t<=.56
 else:
  # One rung cycle, 0.30m; move one extremity at a time, leaving three endpoint targets fixed.
  hip=vec(0,0,.83+.30*smooth(t));lean=.08;head_turn=.05*math.sin(math.pi*t)
  for s in ('L','R'):
   sign=-1 if s=='L' else 1;a,b=(.25,.49) if s=='L' else (.75,.99)
   # Foot reaches forward to rung; move away from ladder slightly when stepping.
   f=vec(sign*.13,.30,.17 if s=='L' else .47);g=f+vec(0,0,.30);feet[s]=moving(f,g,t,a,b)
   if a<t<b:feet[s].y-=.10*math.sin(math.pi*(t-a)/(b-a))
   contacts['foot_'+s]=not a<t<b
   a,b=(0,.24) if s=='L' else (.50,.74)
   h=vec(sign*.24,.36,1.37 if s=='L' else 1.67);k=h+vec(0,0,.30)
   target=moving(h,k,t,a,b)
   if a<t<b:target.y-=.08*math.sin(math.pi*(t-a)/(b-a))
   hands[s]=(target,1);contacts['hand_'+s]=not a<t<b
 lateral=vec(math.cos(yaw),math.sin(yaw),0);forward=vec(-math.sin(yaw),math.cos(yaw),0)
 torso=forward*math.sin(lean)+vec(0,0,math.cos(lean));sp=hip+torso*L['spine'];ch=sp+torso*L['chest'];neck=ch+vec(0,0,L['neck']);head=neck+vec(0,0,L['head'])
 segments={'spine':(hip,sp),'chest':(sp,ch),'neck':(ch,neck),'head':(neck,head)};res={};endpoints={}
 for s in ('L','R'):
  sign=-1 if s=='L' else 1;ha=hip+lateral*sign*.11;k,ank,e=two_link(ha,feet[s],L['thigh'],L['shin'],forward)
  segments['thigh.'+s]=(ha,k);segments['shin.'+s]=(k,ank);segments['foot.'+s]=(ank,ank+forward*L['foot']);res['foot_'+s]=e;endpoints['foot_'+s]=list(ank);targets['foot_'+s]=list(feet[s])
  shoulder=ch+lateral*sign*.19+vec(0,0,-.05);hand=shoulder+lateral*sign*.045+vec(0,0,-.50)
  if s in hands:hand=blend(hand,*hands[s])
  elbow,wrist,e=two_link(shoulder,hand,L['upper_arm'],L['forearm'],lateral*sign*.7-forward*.25-vec(0,0,.25))
  segments['upper_arm.'+s]=(shoulder,elbow);segments['forearm.'+s]=(elbow,wrist)
  segments['hand.'+s]=(wrist,wrist+(wrist-elbow).normalized()*L['hand']);res['hand_'+s]=e;endpoints['hand_'+s]=list(wrist);targets['hand_'+s]=list(hand)
 return segments,{'contacts':contacts,'residuals':res,'targets':targets,'endpoints':endpoints,'head_turn':head_turn+yaw}
