"""Purposeful ladder mount, contact-aware technical proxy (metres, seconds)."""
import math
from mathutils import Vector as V
from motion_library import L,two_link,smooth
from ladder_contact import R,Y,WIDTH,SPACING,BASE,calc as climb
DURATION=2.4
EVENTS={'left_hand':1.04,'right_hand':1.20,'takeoff':1.32,'left_boot':1.56,'right_boot':1.80,'settled':2.16}
def mix(a,b,u):return a*(1-u)+b*u
def u(t,a,b):return smooth((t-a)/(b-a))
def curve(t,keys):
 # Cubic Hermite with centered, slope-limited tangents; no artificial stop at all keys.
 for i in range(len(keys)-1):
  a,x=keys[i];b,y=keys[i+1]
  if t<=b:
   m=(y-x)/(b-a)
   def slope(j):
    if j==len(keys)-1:return 0
    if j==0:return (keys[1][1]-keys[0][1])/(keys[1][0]-keys[0][0])
    l=(keys[j][1]-keys[j-1][1])/(keys[j][0]-keys[j-1][0]);r=(keys[j+1][1]-keys[j][1])/(keys[j+1][0]-keys[j][0])
    return 0 if l*r<=0 else 2*l*r/(l+r)
   v=max(0,min(1,(t-a)/(b-a)));return (2*v**3-3*v*v+1)*x+(v**3-2*v*v+v)*(b-a)*slope(i)+(-2*v**3+3*v*v)*y+(v**3-v*v)*(b-a)*slope(i+1)
 return keys[-1][1]
def sole(t,s):
 # Two purposefully planted approach steps, no foot skating, then sequential rung placement.
 if s=='L':
  start,step,stepend,land=-1.02,-.40,.48,1.56
  y=mix(start,step,u(t,.06,stepend));z=.12*math.sin(math.pi*max(0,min(1,(t-.06)/(stepend-.06))))
  ground=not .06<t<stepend and t<=1.32
  rung=BASE
 else:
  start,step,stepend,land=-.68,-.05,.92,1.80
  y=mix(start,step,u(t,.50,stepend));z=.13*math.sin(math.pi*max(0,min(1,(t-.50)/(stepend-.50))))
  ground=not .50<t<stepend and t<=1.32
  rung=BASE+SPACING
 if t>1.32:
  a=u(t,1.32,land);y=mix(step,Y,a);z=(rung+R)*a+.10*math.sin(math.pi*max(0,min(1,(t-1.32)/(land-1.32))))
 return V((-.13 if s=='L' else .13,y,z)),ground,t>=land,rung
def pose(t):
 t=max(0,min(DURATION,t));final=climb(0)[0]
 y=curve(t,[(0,-.91),(.48,-.53),(.92,-.27),(1.18,-.14),(1.32,-.12),(1.46,-.055),(1.60,-.015),(1.80,0),(2.16,0)])
 z=curve(t,[(0,.84),(.25,.85),(.48,.83),(.70,.86),(.92,.83),(1.18,.77),(1.32,.78),(1.49,.98),(1.64,.91),(1.82,.85),(2.16,.88)])
 lean=curve(t,[(0,.10),(.48,.12),(.92,.23),(1.20,.32),(1.32,.26),(1.55,.13),(1.80,.08),(2.16,.06)])
 hip=V((0,y,z));torso=V((0,math.sin(lean),math.cos(lean)));sp=hip+torso*L['spine'];ch=sp+torso*L['chest'];neck=ch+V((0,0,L['neck']));head=neck+V((0,0,L['head']))
 bones={'spine':(hip,sp),'chest':(sp,ch),'neck':(ch,neck),'head':(neck,head)}
 info={'contacts':{},'ground':{},'limbs':{},'residuals':{}}
 for s in ('L','R'):
  sg=-1 if s=='L' else 1
  target,ground,planted,rung=sole(t,s);ankle=target+V((0,-.10,.0775));ha=hip+V((sg*.11,0,0))
  knee,actual,err=two_link(ha,ankle,L['thigh'],L['shin'],V((0,1,0)))
  bones['thigh.'+s]=(ha,knee);bones['shin.'+s]=(knee,actual);bones['foot.'+s]=(actual,actual+V((0,L['foot'],0)))
  k='foot_'+s;info['contacts'][k]=planted;info['ground'][k]=ground;info['residuals'][k]=err;info['limbs'][k]={'target':list(target),'marker':list(actual+V((0,.10,-.0775))),'rung_z':rung}
  k='hand_'+s;reach=1.04 if s=='L' else 1.20;start=.52 if s=='L' else .66;rz=BASE+4*SPACING+(0 if s=='L' else SPACING)
  shoulder=ch+V((sg*.19,0,-.05));swing=.16*math.sin(2*math.pi*t/.90+(0 if s=='R' else math.pi));rest=shoulder+V((sg*.045,swing,-.46))
  center=V((sg*.23,Y,rz));goal=center+V((0,-.105,-.015));wrist=mix(rest,goal,u(t,start,reach));elbow,actual,err=two_link(shoulder,wrist,L['upper_arm'],L['forearm'],V((sg*.7,-.25,-.25)))
  hand_dir=mix((actual-elbow).normalized(),V((0,1,0)),u(t,start,reach)).normalized()
  bones['upper_arm.'+s]=(shoulder,elbow);bones['forearm.'+s]=(elbow,actual);bones['hand.'+s]=(actual,actual+hand_dir*L['hand'])
  marker=actual+V((0,.105,.015));info['contacts'][k]=t>=reach;info['residuals'][k]=err;info['limbs'][k]={'target':list(center),'marker':list(marker),'rung_z':rz}
 return bones,info
