"""Three provisional obstacle traversal animation fixtures; metres and normalized time."""
import math
from mathutils import Vector as V
from motion_library import L,two_link,smooth
from mount import curve,mix,u
MODES={
 'Controlled':{'H':.78,'duration':2.6,'hands':('L','R'),'plant':(.27,.29),'release':(.40,.40),'takeoff':.36,'land':(.75,.84)},
 'Running':{'H':.72,'duration':1.48,'hands':('R',),'plant':(.29,.30),'release':(.37,.37),'takeoff':.34,'land':(.70,.79)},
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
  hip=spline(t,[(0,(0,-1.00,.84)),(.18,(0,-.67,.85)),(.30,(0,-.42,.81)),(.36,(0,-.29,.879)),(.45,(0,-.15,1.10)),(.54,(0,.05,1.18)),(.62,(0,.27,1.12)),(.74,(0,.57,.86)),(.84,(0,.74,.75)),(1,(0,.92,.84))])
  lean=curve(t,[(0,.12),(.18,.23),(.30,.63),(.36,.94),(.45,1.14),(.54,1.02),(.62,.72),(.74,.36),(.84,.25),(1,.08)])
  la,ra=d['land'];a=d['takeoff']
  paths={
   'L':[(0,(-.13,-1.06,0)),(.05,(-.13,-1.06,0)),(.20,(-.13,-.47,0)),(a,(-.13,-.47,0)),(.46,(-.13,-.22,H+.15)),(.56,(-.13,.21,H+.16)),(.65,(-.13,.53,.48)),(la,(-.13,.76,0)),(1,(-.13,.76,0))],
   'R':[(0,(.13,-.73,0)),(.20,(.13,-.73,0)),(.30,(.13,-.21,0)),(a,(.13,-.21,0)),(.49,(.13,-.22,H+.12)),(.59,(.13,.18,H+.13)),(.68,(.13,.55,.47)),(ra,(.13,1.00,0)),(1,(.13,1.00,0))]
  }
  support={'L':[(0,.05,'ground'),(.20,a,'ground'),(la,1,'ground')],'R':[(0,.20,'ground'),(.30,a,'ground'),(ra,1,'ground')]}
  if speed:
   # Run vault has longer forward travel and one arm swings rather than sharing the rail.
   hip.z-=curve(t,[(0,0),(.60,0),(.69,.056),(.76,.025),(.84,0),(1,0)])
   hip.y+=curve(t,[(0,0),(.20,0),(.36,.005),(.55,.015),(.69,.02),(1,.025)])
 torso=V((0,math.sin(lean),math.cos(lean)));sp=hip+torso*L['spine'];ch=sp+torso*L['chest'];neck=ch+V((0,.025,L['neck'])).normalized()*L['neck'];head=neck+V((0,0,L['head']))
 bones={'spine':(hip,sp),'chest':(sp,ch),'neck':(ch,neck),'head':(neck,head)}
 info={'contacts':{},'limbs':{},'residuals':{},'H':H}
 for s in ('L','R'):
  sg=-1 if s=='L' else 1;k='foot_'+s
  target=spline(t,paths[s]);contact='none'
  for a,b,kind in support[s]:
   if a<=t<=b:contact=kind
  # add approach toe lift only during swing between ground anchors
  if not tall:
   a,b=(.05,.20) if s=='L' else (.20,.30)
   if a<t<b:target.z+=.12*math.sin(math.pi*(t-a)/(b-a))
  else:
   a,b=(.08,.19) if s=='L' else (.19,.29)
   if a<t<b:target.z+=.10*math.sin(math.pi*(t-a)/(b-a))
  ankle=target+V((0,-.10,.0775));ha=hip+V((sg*.11,0,0))
  # Knee points forward on ground, increasingly up during obstacle crossing.
  w=smooth((t-.31)/.13)*(1-smooth((t-(.69 if tall else .63))/.14));pole=V((sg*.15,1-.88*w,.15+1.0*w))
  if tall:
   v=smooth((t-.25)/.06)*(1-smooth((t-.52)/.11));pole=mix(pole,V((sg*.9,-.4,.7)),v)
  knee,actual,err=two_link(ha,ankle,L['thigh'],L['shin'],pole)
  bones['thigh.'+s]=(ha,knee);bones['shin.'+s]=(knee,actual);bones['foot.'+s]=(actual,actual+V((0,L['foot'],0)))
  info['contacts'][k]=contact;info['residuals'][k]=err;info['limbs'][k]={'target':list(target),'marker':list(actual+V((0,.10,-.0775)))}
  k='hand_'+s;idx=0 if s=='L' else 1;plant=d['plant'][idx];release=d['release'][idx];shoulder=ch+V((sg*.19,0,-.05))
  center=V((sg*.25,0,H));goal=center+V((0,-.10,.035))
  swing=.13*math.sin(t*math.pi*4+(0 if s=='L' else math.pi));rest=shoulder+V((sg*(.10+.17*w),swing,-.45+.13*w))
  weight=smooth((t-(plant-.17))/.17)*(1-smooth((t-release)/.075)) if s in d['hands'] else 0.
  wrist=mix(rest,goal,weight);elbow,actual,err=two_link(shoulder,wrist,L['upper_arm'],L['forearm'],V((sg*.8,-.30,.2)))
  hand=mix((actual-elbow).normalized(),V((0,.10,-.035)).normalized(),weight).normalized()
  bones['upper_arm.'+s]=(shoulder,elbow);bones['forearm.'+s]=(elbow,actual);bones['hand.'+s]=(actual,actual+L['hand']*hand)
  info['contacts'][k]='rail' if s in d['hands'] and plant<=t<=release else 'none';info['residuals'][k]=err;info['limbs'][k]={'target':list(center),'marker':list(actual+V((0,.10,-.035)))}
 return bones,info
