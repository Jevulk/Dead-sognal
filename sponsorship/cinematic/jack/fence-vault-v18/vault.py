"""Three provisional obstacle traversal animation fixtures; metres and normalized time."""
import math
from mathutils import Quaternion
from mathutils import Vector as V
from motion_library import L,two_link,smooth
from mount import curve,mix,u
MODES={
 'Controlled':{'H':.78,'duration':1.72,'hands':('L','R'),'plant':(.24,.26),'release':(.38,.38),'takeoff':.34,'land':(.76,.82)},
 'Running':{'H':.72,'duration':1.28,'hands':('R',),'plant':(.24,.26),'release':(.38,.38),'takeoff':.34,'land':(.76,.82)},
 'Tall':{'H':1.08,'duration':3.5,'hands':('L','R'),'plant':(.23,.25),'release':(.45,.45),'takeoff':.30,'land':(.84,.94)}
}
def spline(t,keys):
 return V(tuple(curve(t,[(a,v[i]) for a,v in keys]) for i in range(3)))
def state(t,mode):
 d=MODES[mode];H=d['H'];tall=mode=='Tall';speed=mode=='Running'
 if tall:
  hip=spline(t,[(0,(0,-.86,.84)),(.18,(0,-.49,.82)),(.30,(0,-.33,.84)),(.43,(0,-.26,1.11)),(.55,(0,-.09,1.43)),(.64,(0,.15,1.50)),(.74,(0,.38,1.38)),(.84,(0,.56,.91)),(.94,(0,.70,.78)),(1,(0,.79,.83))])
  lean=curve(t,[(0,.10),(.18,.25),(.30,.54),(.43,.73),(.55,1.07),(.64,.98),(.74,.64),(.84,.38),(1,.08)])
  paths={
   'L':[(0,(-.13,-.84,0)),(.08,(-.13,-.84,0)),(.19,(-.13,-.40,0)),(.30,(-.13,-.40,0)),(.36,(-.13,-.25,.46)),(.47,(-.13,-.25,.46)),(.54,(-.13,-.17,1.23)),(.58,(-.13,0,H)),(.64,(-.13,0,H)),(.69,(-.13,.24,H+.13)),(.75,(-.13,.53,.75)),(.84,(-.13,.72,0)),(1,(-.13,.72,0))],
   'R':[(0,(.13,-.59,0)),(.19,(.13,-.59,0)),(.29,(.13,-.24,0)),(.34,(.13,-.24,0)),(.48,(.13,-.17,.77)),(.60,(.13,-.12,1.18)),(.67,(.13,.16,1.22)),(.77,(.13,.46,.92)),(.94,(.13,.94,0)),(1,(.13,.94,0))]
  }
  support={'L':[(0,.08,'ground'),(.19,.30,'ground'),(.36,.47,'foothold'),(.58,.64,'cap'),(.84,1,'ground')],'R':[(0,.19,'ground'),(.29,.34,'ground'),(.94,1,'ground')]}
 else:
  # Jump-and-swing vault: no footholds, no serial knee climb, both boots airborne.
  # Pelvis momentum carries the pair sideways and then down into a staggered landing.
  hip=spline(t,[(0,(0,-.90,.85)),(.16,(0,-.63,.82)),(.30,(0,-.39,.76)),(.34,(0,-.29,.84)),(.43,(-.08,-.14,1.10)),(.52,(-.12,.08,1.30)),(.61,(-.08,.31,1.20)),(.76,(0,.65,.88)),(.82,(0,.76,.76)),(.93,(0,.86,.85)),(1,(0,.89,.85))])
  lean=curve(t,[(0,.16),(.16,.27),(.30,.59),(.34,.83),(.43,1.04),(.52,.87),(.61,.61),(.76,.37),(.82,.29),(1,.10)])
  la,ra=d['land'];a=d['takeoff']
  paths={
   'L':[(0,(-.13,-.99,0)),(.04,(-.13,-.99,0)),(.22,(-.13,-.32,0)),(a,(-.13,-.32,0)),(.40,(-.31,-.32,.47)),(.48,(-.48,-.17,H+.26)),(.55,(-.48,.20,H+.31)),(.64,(-.30,.49,.65)),(la,(-.13,.78,0)),(1,(-.13,.78,0))],
   'R':[(0,(.13,-.63,0)),(.13,(.13,-.63,0)),(.28,(.13,-.43,0)),(.31,(.13,-.43,0)),(.40,(-.02,-.43,.40)),(.48,(-.26,-.23,H+.19)),(.56,(-.22,.19,H+.27)),(.66,(-.10,.48,.67)),(ra,(.13,.98,0)),(1,(.13,.98,0))]
  }
  if speed:
   paths['L']=[(0,(-.13,-.99,0)),(.04,(-.13,-.99,0)),(.22,(-.13,-.32,0)),(a,(-.13,-.32,0)),(.40,(-.32,-.34,.42)),(.48,(-.50,-.16,H+.20)),(.55,(-.48,.22,H+.25)),(.64,(-.26,.56,.58)),(la,(-.13,.78,0)),(1,(-.13,.78,0))]
   paths['R']=[(0,(.13,-.63,0)),(.13,(.13,-.63,0)),(.28,(.13,-.43,0)),(.31,(.13,-.43,0)),(.40,(-.03,-.42,.32)),(.48,(-.29,-.24,H+.18)),(.56,(-.23,.20,H+.24)),(.66,(-.08,.60,.57)),(ra,(.13,.98,0)),(1,(.13,.98,0))]
  support={'L':[(0,.04,'ground'),(.22,a,'ground'),(la,1,'ground')],'R':[(0,.13,'ground'),(.28,.31,'ground'),(ra,1,'ground')]}
 # Rotate the pelvis toward the leg swing and counter-rotate the upper body.
 if speed:
  pivot=smooth((t-.33)/.16)*(1-smooth((t-.57)/.19))
  hip_yaw=-.68*pivot;shoulder_yaw=.27*pivot
 else:pivot=hip_yaw=shoulder_yaw=0.
 hip_axis=V((math.cos(hip_yaw),math.sin(hip_yaw),.12*pivot)).normalized()
 shoulder_axis=V((math.cos(shoulder_yaw),math.sin(shoulder_yaw),-.10*pivot)).normalized()
 torso=V((0 if tall else .33*smooth((t-.34)/.13)*(1-smooth((t-.55)/.18)),math.sin(lean),math.cos(lean))).normalized();sp=hip+torso*L['spine'];ch=sp+torso*L['chest'];neck=ch+V((-.04*pivot,.025,L['neck'])).normalized()*L['neck'];head=neck+V((-.08*pivot,.14*pivot,1)).normalized()*L['head']
 bones={'spine':(hip,sp),'chest':(sp,ch),'neck':(ch,neck),'head':(neck,head)}
 info={'contacts':{},'limbs':{},'residuals':{},'H':H}
 for s in ('L','R'):
  sg=-1 if s=='L' else 1;k='foot_'+s
  target=spline(t,paths[s]);contact='none'
  for a,b,kind in support[s]:
   if a<=t<=b:contact=kind
  # add approach toe lift only during swing between ground anchors
  if not tall:
   a,b=(.04,.22) if s=='L' else (.13,.28)
   if a<t<b:target.z+=.12*math.sin(math.pi*(t-a)/(b-a))
  else:
   a,b=(.08,.19) if s=='L' else (.19,.29)
   if a<t<b:target.z+=.10*math.sin(math.pi*(t-a)/(b-a))
  # Roll from the toe at launch, tuck the trailing foot, then extend toward ground.
  if speed:
   pitch=curve(t,[(0,0),(.13,0),(.25,0),(.30,-.18),(.34,-.40),(.41,-.52),(.49,-.10),(.57,.22),(.65,.15),(.73,0),(.82,0),(1,0)]) if s=='L' else curve(t,[(0,0),(.13,0),(.28,0),(.31,-.30),(.40,-.55),(.50,-.18),(.60,.18),(.73,0),(1,0)])
   yaw=-.60*pivot
   direction=V((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
   foot_q=direction.to_track_quat('Y','Z');offset=foot_q@V((0,.10,-.0775))
  else:direction=V((0,1,0));offset=V((0,.10,-.0775))
  ankle=target-offset;ha=hip+hip_axis*sg*.11
  # Knee points forward on ground, increasingly up during obstacle crossing.
  w=smooth((t-.31)/.13)*(1-smooth((t-(.69 if tall else .63))/.14));pole=V((sg*.15,1-.88*w,.15+1.0*w))
  if not tall:
   v=smooth((t-.32)/.10)*(1-smooth((t-.62)/.14));pole=mix(pole,V((-.9,.15,.9)),v)
  if tall:
   v=smooth((t-.25)/.06)*(1-smooth((t-.52)/.11));pole=mix(pole,V((sg*.9,-.4,.7)),v)
  knee,actual,err=two_link(ha,ankle,L['thigh'],L['shin'],pole)
  bones['thigh.'+s]=(ha,knee);bones['shin.'+s]=(knee,actual);bones['foot.'+s]=(actual,actual+direction*L['foot'])
  info['contacts'][k]=contact;info['residuals'][k]=err;info['limbs'][k]={'target':list(target),'marker':list(actual+offset)}
  k='hand_'+s;idx=0 if s=='L' else 1;plant=d['plant'][idx];release=d['release'][idx];shoulder=ch+shoulder_axis*sg*.19+V((0,0,-.05))
  center=V((sg*.25,0,H));goal=center+V((0,-.10,.035))
  swing=.13*math.sin(t*math.pi*4+(0 if s=='L' else math.pi));rest=shoulder+V((sg*(.10+.17*w),swing,-.45+.13*w))
  if speed and s=='L':rest.z+=.17*smooth((t-.26)/.08)*(1-smooth((t-.55)/.14))
  weight=smooth((t-(plant-.17))/.17)*(1-smooth((t-release)/(.075 if tall else .045))) if s in d['hands'] else 0.
  wrist=mix(rest,goal,weight);elbow,actual,err=two_link(shoulder,wrist,L['upper_arm'],L['forearm'],V((sg*.8,-.30,.2)))
  hand=mix((actual-elbow).normalized(),V((0,.10,-.035)).normalized(),weight).normalized()
  bones['upper_arm.'+s]=(shoulder,elbow);bones['forearm.'+s]=(elbow,actual);bones['hand.'+s]=(actual,actual+L['hand']*hand)
  info['contacts'][k]='rail' if s in d['hands'] and plant<=t<=release else 'none';info['residuals'][k]=err;info['limbs'][k]={'target':list(center),'marker':list(actual+V((0,.10,-.035)))}
 return bones,info
