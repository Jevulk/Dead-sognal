"""Provisional top/bottom ladder dismount, shared rig geometry; no physical simulation."""
import math
from mathutils import Vector as V
from motion_library import L,two_link,smooth
from ladder_contact import R,Y,WIDTH,SPACING,BASE,calc
from mount import curve,mix,u
D=2.8
PLATFORM=BASE+4*SPACING+R # top fixture shifts climb by 0.6 m => right boot at this height
SHIFT=.6
# climb END right is BASE+2*SPACING; +.6 = BASE+4*SPACING
TOP={'foot_L':(.22,.94),'foot_R':(1.12,1.72),'hand_L':(1.96,2.22),'hand_R':(2.16,2.42)}
BOTTOM={'foot_L':(.60,1.00),'foot_R':(.60,1.08),'hand_L':(.60,.94),'hand_R':(.60,.94)}
def initial(top):
 b,info=calc(1 if top else 0)
 if top:
  v=V((0,0,SHIFT))
  b={k:(a+v,c+v) for k,(a,c) in b.items()}
  for k,r in info['limbs'].items():
   r['target']=list(V(r['target'])+v);r['marker']=list(V(r['marker'])+v);r['rung_z']+=SHIFT
 return b,info
def pose(t,top):
 t=max(0,min(D,t));ib,ii=initial(top);events=TOP if top else BOTTOM
 if top:
  y=curve(t,[(0,0),(.22,0),(.58,.04),(.94,.17),(1.12,.21),(1.47,.32),(1.72,.43),(1.96,.49),(2.16,.56),(2.42,.65),(2.8,.71)])
  z=PLATFORM+curve(t,[(0,ib['spine'][0].z-PLATFORM),(.22,.51),(.58,.61),(.94,.65),(1.12,.67),(1.47,.72),(1.72,.75),(1.94,.77),(2.28,.83),(2.8,.85)])
  lean=curve(t,[(0,.06),(.22,.12),(.58,.23),(.94,.32),(1.47,.32),(1.72,.30),(1.96,.26),(2.16,.22),(2.42,.13),(2.8,.03)])
 else:
  y=curve(t,[(0,0),(.35,-.02),(.60,-.07),(.78,-.24),(1.00,-.38),(1.08,-.43),(1.27,-.46),(1.55,-.49),(2.8,-.49)])
  z=curve(t,[(0,.88),(.32,.79),(.60,.86),(.76,.94),(1.00,.79),(1.08,.72),(1.25,.67),(1.55,.83),(2.8,.85)])
  lean=curve(t,[(0,.06),(.32,.18),(.60,.11),(.78,-.12),(1.00,.18),(1.25,.28),(1.55,.09),(2.8,.03)])
 hip=V((0,y,z));torso=V((0,math.sin(lean),math.cos(lean)));sp=hip+torso*L['spine'];ch=sp+torso*L['chest'];neck=ch+V((0,0,L['neck']));head=neck+V((0,0,L['head']))
 bones={'spine':(hip,sp),'chest':(sp,ch),'neck':(ch,neck),'head':(neck,head)}
 info={'contacts':{},'ground':{},'limbs':{},'residuals':{}}
 for s in ('L','R'):
  sg=-1 if s=='L' else 1;k='foot_'+s;a,b=events[k];start=V(ii['limbs'][k]['target'])
  goal=V((sg*.13,(.64 if s=='L' else .79) if top else (-.42 if s=='L' else -.56),PLATFORM if top else 0))
  v=u(t,a,b);target=mix(start,goal,v)
  if a<t<b:
   # Lift to clear the platform lip before crossing; bottom toes retreat before lowering.
   if top:
    target.z=mix(start.z,PLATFORM+.12,u(t,a,a+.30)) if t<a+.30 else mix(PLATFORM+.12,PLATFORM,u(t,b-.20,b))
    target.y=mix(start.y,goal.y,u(t,a+.20,b-.08))
   else:
    target.y=mix(start.y,goal.y,u(t,a,b));target.z=mix(start.z,0,u(t,a,b))+.12*math.sin(math.pi*(t-a)/(b-a))
  ankle=target+V((0,-.10,.0775));ha=hip+V((sg*.11,0,0));knee,actual,err=two_link(ha,ankle,L['thigh'],L['shin'],V((0,1,0)))
  bones['thigh.'+s]=(ha,knee);bones['shin.'+s]=(knee,actual);bones['foot.'+s]=(actual,actual+V((0,L['foot'],0)))
  info['contacts'][k]=t<=a;info['ground'][k]=t>=b;info['residuals'][k]=err;info['limbs'][k]={'target':list(target),'marker':list(actual+V((0,.10,-.0775)))}
  k='hand_'+s;a,b=events[k];center=V(ii['limbs'][k]['target']);shoulder=ch+V((sg*.19,0,-.05));start=center+V((0,-.105,-.015))
  rest=shoulder+V((sg*.045,.04,-.49))
  if not top:
   w=smooth((t-.60)/.20)*(1-smooth((t-1.12)/.45));rest=shoulder+V((sg*(.045+.30*w),.04+.09*w,-.49+.20*w))
  wrist=mix(start,rest,u(t,a,b));elbow,actual,err=two_link(shoulder,wrist,L['upper_arm'],L['forearm'],V((sg*.7,-.25,-.25)))
  hand=mix(V((0,1,0)),(actual-elbow).normalized(),u(t,a,b)).normalized()
  bones['upper_arm.'+s]=(shoulder,elbow);bones['forearm.'+s]=(elbow,actual);bones['hand.'+s]=(actual,actual+hand*L['hand'])
  info['contacts'][k]=t<=a;info['residuals'][k]=err;info['limbs'][k]={'target':list(center),'marker':list(actual+V((0,.105,.015)))}
 return bones,info
