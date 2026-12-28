"""Provisional sedan interaction, metres, normalized time, x lateral/y vehicle-forward/z up."""
import math
from mathutils import Vector as V
from motion_library import L,two_link,smooth
from mount import curve,mix
MODES={'Entry':{'duration':4.8},'Exit':{'duration':4.8}}
HINGE=V((-.90,.65,0));DOOR_LENGTH=1.10;SEAT=V((-.49,-.02,.55));SIDE=-.90
def spline(t,keys):return V(tuple(curve(t,[(a,v[i]) for a,v in keys]) for i in range(3)))
def door_angle(t):return curve(t,[(0,0),(.14,0),(.32,1.03),(.76,1.03),(.95,0),(1,0)])
def handle(angle,inner=False):
    r=.38 if inner else .86
    return HINGE+V((-math.sin(angle)*r,-math.cos(angle)*r,.91 if inner else .98))
def entry(t):
    angle=door_angle(t)
    # Approach, swing door open, step across sill, lower hips, rotate and sit.
    hip=spline(t,[(0,(-1.85,-.40,.86)),(.12,(-1.53,-.47,.85)),(.25,(-1.58,-.62,.84)),(.32,(-1.50,-.57,.83)),(.37,(-1.40,-.36,.74)),(.42,(-1.28,-.24,.72)),(.51,(-1.00,-.12,.66)),(.60,(-.69,-.04,.64)),(.68,(-.51,-.02,.64)),(.77,(-.57,-.02,.64)),(.88,(-.52,-.02,.64)),(1,(-.49,-.02,.64))])
    yaw=curve(t,[(0,1.25),(.14,1.57),(.32,1.57),(.46,1.26),(.57,.70),(.68,0),(1,0)])
    lean=curve(t,[(0,.12),(.14,.15),(.32,.12),(.37,.57),(.42,.79),(.51,.86),(.60,.43),(.68,.10),(.77,.10),(1,.05)])
    # Duck into cabin, lean left to pull the interior door handle.
    lean_out=curve(t,[(0,0),(.68,0),(.76,-.60),(.85,-.39),(.95,0),(1,0)])
    forward=V((math.sin(yaw),math.cos(yaw),0));lateral=V((math.cos(yaw),-math.sin(yaw),0))
    axis=(V((0,0,1))*math.cos(lean)+forward*math.sin(lean)+V((lean_out,.22*smooth((t-.18)/.10)*(1-smooth((t-.32)/.06)),0))).normalized()
    sp=hip+axis*L['spine'];ch=sp+axis*L['chest'];neck=ch+(axis*.7+V((0,0,.3))).normalized()*L['neck'];head=neck+(axis*.7+V((0,0,.3))).normalized()*L['head']
    bones={'spine':(hip,sp),'chest':(sp,ch),'neck':(ch,neck),'head':(neck,head)}
    # Distinct ground holds and air paths, sill crossed above .32 m before floor contact.
    paths={
     'L':[(0,(-1.92,-.24,0)),(.025,(-1.92,-.24,0)),(.11,(-1.50,-.39,0)),(.24,(-1.50,-.39,0)),(.31,(-1.42,-.34,0)),(.48,(-1.42,-.34,0)),(.55,(-1.18,-.25,.38)),(.62,(-.88,.06,.43)),(.70,(-.60,.34,.23)),(1,(-.60,.34,.23))],
     'R':[(0,(-1.72,-.53,0)),(.11,(-1.72,-.53,0)),(.19,(-1.56,-.70,0)),(.32,(-1.56,-.70,0)),(.39,(-1.18,-.26,.15)),(.45,(-.87,-.06,.41)),(.55,(-.36,.32,.23)),(1,(-.36,.32,.23))]
    }
    intervals={'L':[(0,.025,'ground'),(.11,.24,'ground'),(.31,.48,'ground'),(.70,1,'floor')],'R':[(0,.11,'ground'),(.19,.32,'ground'),(.55,1,'floor')]}
    info={'contacts':{},'markers':{},'targets':{},'residuals':{},'angle':angle,'seat_contact':t>=.68,'seat_marker':list(hip-V((0,0,.09)))}
    for s in 'LR':
     sg=-1 if s=='L' else 1;k='foot_'+s
     anchor=spline(t,paths[s]);kind='none'
     for a,b,c in intervals[s]:
      if a<=t<=b:kind=c
     for a,b in ((.025,.11),(.24,.31)) if s=='L' else ((.11,.19),):
      if a<t<b:anchor.z+=.10*math.sin(math.pi*(t-a)/(b-a))
     # Foot direction rotates only during swing; planted foot is constant world orientation.
     fy=curve(t,[(0,1.35),(.025,1.35),(.11,1.57),(.24,1.57),(.31,1.30),(.48,1.30),(.70,0),(1,0)]) if s=='L' else curve(t,[(0,1.35),(.11,1.35),(.19,1.57),(.32,1.57),(.55,0),(1,0)])
     fdir=V((math.sin(fy),math.cos(fy),0))
     offset=fdir*.10+V((0,0,-.0775));ankle=anchor-offset
     ha=hip+lateral*sg*.11
     pole=(forward+V((0,0,.10))).normalized()
     knee,actual,err=two_link(ha,ankle,L['thigh'],L['shin'],pole)
     bones['thigh.'+s]=(ha,knee);bones['shin.'+s]=(knee,actual);bones['foot.'+s]=(actual,actual+fdir*L['foot'])
     info['contacts'][k]=kind;info['markers'][k]=list(actual+offset);info['targets'][k]=list(anchor);info['residuals'][k]=err
     # Left hand follows outside then interior handle; right hand counterbalances/settles.
     k='hand_'+s;shoulder=ch+lateral*sg*.19+V((0,0,-.05))
     resting=shoulder+forward*.10+lateral*sg*.08+V((0,0,-.46))
     if t>.55:resting=mix(resting,hip+forward*.26+lateral*sg*.17+V((0,0,.07)),smooth((t-.55)/.14))
     outw=smooth((t-.035)/.105)*(1-smooth((t-.32)/.075)) if s=='L' else 0.
     inw=smooth((t-.65)/.11)*(1-smooth((t-.95)/.04)) if s=='L' else 0.
     target=handle(angle,False) if outw>=inw else handle(angle,True)
     handdir=(target-shoulder).normalized()
     goal=target-handdir*.10
     w=max(outw,inw);wrist=mix(resting,goal,w)
     pole=mix(lateral*sg*.7-forward*.4+V((0,0,-.25)),V((.8,-.20,-.55)),inw)
     elbow,actual,err=two_link(shoulder,wrist,L['upper_arm'],L['forearm'],pole)
     direction=mix((actual-elbow).normalized(),handdir,w).normalized()
     bones['upper_arm.'+s]=(shoulder,elbow);bones['forearm.'+s]=(elbow,actual);bones['hand.'+s]=(actual,actual+direction*L['hand'])
     info['contacts'][k]='outer_handle' if s=='L' and .14<=t<=.32 else 'inner_handle' if s=='L' and .76<=t<=.95 else 'none'
     info['markers'][k]=list(actual+direction*.10);info['targets'][k]=list(target);info['residuals'][k]=err
    return bones,info
def state(t,mode):
    # Same geometric contact sequence for exit, reverse pose order, explicit exit timing candidate.
    return entry(t if mode=='Entry' else 1-t)
