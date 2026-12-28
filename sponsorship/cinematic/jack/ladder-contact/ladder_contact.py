"""Diagnostic IK contacts for one centered ladder cycle. Reuses existing segment sizes.
Metres. Foot sole pad and wrap points are provisional rigid marker geometry, not skin/fingers."""
import math
from mathutils import Vector as V
from motion_library import L,two_link,smooth
R=.0275; Y=.36; WIDTH=.68; SPACING=.30; BASE=.17
# Deliberate non-overlapping limb release intervals: continuous three point support.
SCHEDULE={'hand_L':(.06,.23),'foot_L':(.29,.46),'hand_R':(.52,.69),'foot_R':(.75,.92)}
def path(t,k):
 a,b=SCHEDULE[k];u=smooth((t-a)/(b-a));moving=a<t<b
 return u,math.sin(math.pi*(t-a)/(b-a)) if moving else 0.,not moving
def calc(t):
 hip=V((0,0,.88+SPACING*smooth(t)));forward=V((0,1,0));torso=V((0,math.sin(.06),math.cos(.06)))
 sp=hip+torso*L['spine'];ch=sp+torso*L['chest'];neck=ch+V((0,0,L['neck']));head=neck+V((0,0,L['head']))
 bones={'spine':(hip,sp),'chest':(sp,ch),'neck':(ch,neck),'head':(neck,head)}
 info={'contacts':{},'limbs':{},'residuals':{}}
 for s in ('L','R'):
  sg=-1 if s=='L' else 1
  k='foot_'+s;u,lift,planted=path(t,k);z=BASE+(SPACING if s=='R' else 0)+SPACING*u
  # Move the sole backward and upward during transfer. Ankle offset places sole underside exactly atop rung.
  sole=V((sg*.13,Y-.13*lift,z+R+.05*lift))
  ankle=sole+V((0,-.10,.0775));ha=hip+V((sg*.11,0,0))
  knee,actual,err=two_link(ha,ankle,L['thigh'],L['shin'],forward)
  bones['thigh.'+s]=(ha,knee);bones['shin.'+s]=(knee,actual);bones['foot.'+s]=(actual,actual+forward*L['foot'])
  actualsole=actual+V((0,.10,-.0775))
  info['contacts'][k]=planted;info['residuals'][k]=err;info['limbs'][k]={'target':list(V((sg*.13,Y,z+R))),'marker':list(actualsole),'rung_z':z,'ankle':list(actual)}
  k='hand_'+s;u,lift,planted=path(t,k);z=BASE+4*SPACING+(SPACING if s=='R' else 0)+SPACING*u
  # Wrist offset from rung, grasp center derived from solved wrist. Moving hand travels back before re-grip.
  center=V((sg*.23,Y-.13*lift,z));wrist=center+V((0,-.105,-.015))
  shoulder=ch+V((sg*.19,0,-.05));elbow,actual,err=two_link(shoulder,wrist,L['upper_arm'],L['forearm'],V((sg*.7,-.25,-.25)))
  bones['upper_arm.'+s]=(shoulder,elbow);bones['forearm.'+s]=(elbow,actual);bones['hand.'+s]=(actual,actual+forward*L['hand'])
  grasp=actual-V((0,-.105,-.015))
  # Represent palm/finger/thumb surround by finite-radius marker centres on rung cross section.
  # This is intentionally not a deforming anatomical hand.
  radius=R+.008+.028*lift
  wrap=[list(grasp+V((0,radius*math.cos(a),radius*math.sin(a)))) for a in [math.pi,2.65,2.10,1.55,1.0,.45,-.15,-.75,-1.35,-2.0,-2.6]]
  info['contacts'][k]=planted;info['residuals'][k]=err;info['limbs'][k]={'target':list(V((sg*.23,Y,z))),'marker':list(grasp),'rung_z':z,'wrist':list(actual),'wrap':wrap,'radius':radius}
 return bones,info
