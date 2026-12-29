"""Building door contact study. Metres, seconds normalized. Door swings inward +Y."""
import math
from mathutils import Vector as V
from motion_library import L,two_link,smooth
from mount import curve,mix
HINGE=V((-.60,0,0));DOOR_LENGTH=1.20
MODES={'Push_Casual':{'duration':6.4},'Pull_Cautious':{'duration':7.6}}
# Push: follow outside face, go around tip, close from room side.
# Pull: enter from room, open from same side, walk around leaf tip, then close from other side.
def path_xy(t,push):
 side=-1 if push else 1
 a=angle(t)
 def arc(a,sign):
  r=.76+.27*math.sin(a)
  return V((HINGE.x+r*math.cos(a)-sign*.50*math.sin(a),r*math.sin(a)+sign*.50*math.cos(a)))
 start=arc(0,side);end=arc(0,-side);op=arc(math.pi/2,side);cl=arc(math.pi/2,-side)
 if t<.20:return mix(V((start.x,side*1.16)),start,smooth(t/.15))
 if t<=.42:return arc(a,side)
 if t<.68:
  # Walk around free edge before taking the other face.
  return spline(t,[(.42,op),(.49,V((op.x,1.65))),(.55,V((HINGE.x,1.79))),(.61,V((cl.x,1.65))),(.68,cl)])
 if t<=.87:return arc(a,-side)
 return mix(end,V((end.x,-side*1.16)),smooth((t-.90)/.10))
def direction_yaw(t,push):
 side=-1 if push else 1
 a=angle(t)
 # Face toward handle on both swings.
 if t<=.42:return -a if push else math.pi-a
 if t>=.68:
  base=math.pi-a if push else -a
  dest=0 if push else math.pi
  return mix(base,dest,smooth((t-.91)/.09))
 return curve(t,[(.42,-math.pi/2 if push else math.pi/2),(.49,0),(.55,-math.pi/2 if push else math.pi/2),(.61,-math.pi if push else math.pi),(.68,-3*math.pi/2 if push else 3*math.pi/2)])
def spline(t,keys):return V(tuple(curve(t,[(a,v[i]) for a,v in keys]) for i in range(len(keys[0][1]))))
def angle(t):return curve(t,[(0,0),(.20,0),(.42,math.pi/2),(.68,math.pi/2),(.87,0),(1,0)])
def handle(a):return HINGE+V((1.07*math.cos(a),1.07*math.sin(a),1.04))
def state(t,mode):
 push=mode=='Push_Casual';xy=path_xy(t,push)
 yaw=direction_yaw(t,push);fwd=V((math.sin(yaw),math.cos(yaw),0));lat=V((math.cos(yaw),-math.sin(yaw),0))
 # Staggered steps with fixed world-space plant targets, sampled from the path.
 feet={};plant={};dirs={}
 for s,sg in [('L',-1),('R',1)]:
  starts=[0]+[.035+i*.075+(.0375 if s=='R' else 0) for i in range(13) if .035+i*.075+(.0375 if s=='R' else 0)<.94]
  positions=[]
  for a in starts:
   aa=min(1,a+.052);p=path_xy(aa,push);y=direction_yaw(aa,push)
   positions.append((V((p.x,p.y,0))+V((math.cos(y),-math.sin(y),0))*sg*.12+V((math.sin(y),math.cos(y),0))*.01,y))
  idx=max(i for i,a in enumerate(starts) if a<=t);p,y=positions[idx];plant[s]=True
  if idx and starts[idx]<=t<starts[idx]+.034:
   w=smooth((t-starts[idx])/.034);p0,y0=positions[idx-1];p=mix(p0,p,w);p.z+=.095*math.sin(math.pi*(t-starts[idx])/.034);y=y0+math.atan2(math.sin(y-y0),math.cos(y-y0))*w;plant[s]=False
  feet[s]=p;dirs[s]=V((math.sin(y),math.cos(y),0))
 # Adjust height to reachable planted foot anchors, without scaling limbs.
 hip=V((xy.x,xy.y,.86-(.035 if not push else 0)+.012*math.cos(t*2*math.pi*19)))
 for s,sg in [('L',-1),('R',1)]:
  ankle=feet[s]-dirs[s]*.10+V((0,0,.0775));ha=hip+lat*sg*.11
  hip.z=min(hip.z,ankle.z+math.sqrt(max(.01,.844**2-(ha.x-ankle.x)**2-(ha.y-ankle.y)**2)))
 a=angle(t);target=handle(a);w=smooth((t-.13)/.07)*(1-smooth((t-.42)/.055))+smooth((t-.61)/.07)*(1-smooth((t-.87)/.05))
 # Select the reaching hand by phase. Lean subtly toward the moving knob.
 reach=(target-hip);reach.z=0
 axis=(V((0,0,1))+fwd*.07+reach.normalized()*.16*w).normalized()
 sp=hip+axis*L['spine'];ch=sp+axis*L['chest'];neck=ch+V((0,0,L['neck']));head=neck+V((0,0,L['head']))
 bones={'spine':(hip,sp),'chest':(sp,ch),'neck':(ch,neck),'head':(neck,head)}
 info={'angle':a,'contacts':{},'targets':{},'residuals':{}}
 # First reach right hand for push, left hand for pull, second opposite.
 active=('R' if push else 'L') if t<.55 else ('L' if push else 'R')
 for s,sg in [('L',-1),('R',1)]:
  k='foot_'+s;ha=hip+lat*sg*.11;ankle=feet[s]-dirs[s]*.10+V((0,0,.0775));knee,actual,err=two_link(ha,ankle,L['thigh'],L['shin'],fwd)
  bones['thigh.'+s]=(ha,knee);bones['shin.'+s]=(knee,actual);bones['foot.'+s]=(actual,actual+dirs[s]*L['foot'])
  info['contacts'][k]='ground' if plant[s] else 'none';info['targets'][k]=list(feet[s]);info['residuals'][k]=err
  k='hand_'+s;shoulder=ch+lat*sg*.19+V((0,0,-.05));hw=w if active==s else 0
  rest=shoulder+lat*sg*.025+fwd*(-.10+.07*math.sin(t*math.pi*18+sg))+V((0,0,-.45))
  hd=(target-shoulder).normalized();goal=target-hd*.10
  elbow,actual,err=two_link(shoulder,mix(rest,goal,hw),L['upper_arm'],L['forearm'],lat*sg*(.7-.85*hw)-fwd*.3+V((0,0,-.45)))
  direction=mix((actual-elbow).normalized(),hd,hw).normalized();bones['upper_arm.'+s]=(shoulder,elbow);bones['forearm.'+s]=(elbow,actual);bones['hand.'+s]=(actual,actual+direction*L['hand'])
  info['contacts'][k]='handle' if hw>.999999 else 'none';info['targets'][k]=list(target);info['residuals'][k]=err
 return bones,info
