"""CPS-001 / Jack motion foundation. Artistic keyframes, not real-world weapon instruction.
Coordinates: X lateral, Y forward, Z up; provisional metre units. No character likeness or exact dimensions approved.
"""
import math
from mathutils import Vector
V=Vector
L={'thigh':.43,'shin':.43,'upper_arm':.29,'forearm':.27,'spine':.24,'chest':.26,'neck':.10,'head':.20,'foot':.20,'hand':.12}
def clamp(v,a,b):return min(max(v,a),b)
def smooth(x):x=clamp(x,0,1);return x*x*(3-2*x)
def blend(a,b,w):return a*(1-w)+b*w
# Analytic two-link fit: exact segment lengths, pole direction resolves bending; clamp unreachable targets and report residual.
def two_link(a,target,l1,l2,pole):
 a,target,pole=map(V,(a,target,pole));d=target-a;raw=d.length;u=d.normalized() if raw>1e-7 else V((0,0,-1));dist=clamp(raw,abs(l1-l2)+1e-5,l1+l2-1e-5);end=a+u*dist
 m=(l1*l1-l2*l2+dist*dist)/(2*dist);h=math.sqrt(max(0,l1*l1-m*m));v=pole-u*pole.dot(u)
 if v.length<1e-6:v=u.cross(V((1,0,0)))
 if v.length<1e-6:v=u.cross(V((0,1,0)))
 joint=a+u*m+v.normalized()*h;return joint,end,abs(raw-dist)

def feet_gait(t,stride,duty,lift,side):
 phase=t+(0 if side=='L' else .5);n=math.floor(phase);p=phase-n;offset=0 if side=='L' else .5;anchor=(n-offset)*stride+duty*stride/2
 if p<duty:return V((-.12 if side=='L' else .12,anchor,.09)),True
 u=(p-duty)/(1-duty);return V((-.12 if side=='L' else .12,anchor+stride*smooth(u),.09+lift*math.sin(math.pi*u))),False

def pose(clip,t):
 # named motion target; t normalized, author reviewed timings remain provisional
 y=0;z=.88;lean=0;turn=0;arm=0;crouch=0;contact={};feet={s:V((-.12 if s=='L' else .12,0,.09)) for s in ('L','R')};hands={};prop='none'
 if clip in ('Walk','Run','Sprint'):
  stride,duty,lift=({'Walk':(1.04,.64,.11),'Run':(1.55,.43,.21),'Sprint':(1.78,.40,.26)})[clip];y=t*stride;z=.86+(.025 if clip=='Walk' else .037)*math.cos(4*math.pi*t);lean=.07 if clip=='Walk' else .22;arm=.30 if clip=='Walk' else .48
  for s in feet:feet[s],contact['foot_'+s]=feet_gait(t,stride,duty,lift,s)
 elif clip=='Crouch_Enter':crouch=smooth(t)
 elif clip=='Crouch_Exit':crouch=1-smooth(t)
 elif clip=='Crouch_Idle':crouch=1;lean=.045*math.sin(2*math.pi*t)
 elif clip=='Cover_Lean':crouch=1;lean=.12*math.sin(math.pi*t);turn=.25*math.sin(math.pi*t)
 elif clip=='Turn_In_Place':turn=.55*math.sin(math.pi*t)
 elif clip in ('Rifle_Raise','Rifle_Lower','Pistol_Raise','Pistol_Lower'):
  arm=smooth(t) if clip.endswith('Raise') else 1-smooth(t);prop='rifle' if clip.startswith('Rifle') else 'pistol'
 elif clip in ('Step_Up','Mantle_Up'):
  # separate explicit contact phases; height/object dimensions illustrative solely for animation tests.
  h=.40 if clip=='Step_Up' else .55
  keys=[(0,-.40,.83,-.4,.09,-.4,.09),(.22,-.24,.78,-.40,.09,-.10,.19),(.44,-.10,.80,.18,h+.09,-.40,.09),(.68,.18,1.06,.18,h+.09,.12,h+.09),(1,.31,h+.86,.27,h+.09,.37,h+.09)]
  for a,b in zip(keys,keys[1:]):
   if t<=b[0]+1e-8:
    u=smooth((t-a[0])/(b[0]-a[0]));_,y,z,ly,lz,ry,rz=[blend(x,w,u) for x,w in zip(a,b)];feet={'L':V((-.12,ly,lz)),'R':V((.12,ry,rz))};break
  lean=.28*math.sin(math.pi*t)
  if clip=='Mantle_Up':
   # Lower loaded torso before releasing hand contact and lifting to the new surface.
   z-=.11*smooth((t-.05)/.16)*(1-smooth((t-.37)/.18));
   a=smooth((t-.04)/.20)*(1-smooth((t-.34)/.15));hands={'L':(V((-.24,.06,h+.035)),a),'R':(V((.24,.06,h+.035)),a)}
 elif clip=='Jump_Land':
  if t<.18:crouch=.65*smooth(t/.18)
  elif t<.70:
   u=(t-.18)/.52;y=.48*u;z+=.33*math.sin(math.pi*u);feet={s:V((-.12 if s=='L' else .12,y,.09+.33*math.sin(math.pi*u))) for s in feet}
  else:y=.48;crouch=.65*(1-smooth((t-.70)/.30));feet={s:V((-.12 if s=='L' else .12,y,.09)) for s in feet}
 z-=.30*crouch;lean+=.18*crouch
 if clip in ('Walk','Run','Sprint'):
  for s,f in feet.items():
   x=-.11 if s=='L' else .11;dist2=(f.x-x)**2+(f.y-y)**2;z=min(z,f.z+math.sqrt(max(.01,(L['thigh']+L['shin']-.006)**2-dist2)))
 hip=V((0,y,z));sp=hip+V((0,math.sin(lean)*L['spine'],math.cos(lean)*L['spine']));ch=sp+V((0,math.sin(lean)*L['chest'],math.cos(lean)*L['chest']));neck=ch+V((0,0,L['neck']));head=neck+V((0,0,L['head']));segments={'spine':(hip,sp),'chest':(sp,ch),'neck':(ch,neck),'head':(neck,head)};res={};endpoints={}
 lateral=V((math.cos(turn),math.sin(turn),0));forward=V((-math.sin(turn),math.cos(turn),0))
 for s in ('L','R'):
  sign=-1 if s=='L' else 1;ha=hip+V((sign*.11,0,0));k,ank,err=two_link(ha,feet[s],L['thigh'],L['shin'],(0,1,0));segments['thigh.'+s]=(ha,k);segments['shin.'+s]=(k,ank);segments['foot.'+s]=(ank,ank+V((0,L['foot'],0)));res['foot_'+s]=err;endpoints['foot_'+s]=list(ank)
  shoulder=ch+lateral*sign*.19+V((0,0,-.05));hand=shoulder+V((sign*.045,0,-.53))
  if clip in ('Walk','Run','Sprint'):
   angle=arm*math.sin(2*math.pi*t+(math.pi if s=='L' else 0));hand=shoulder+lateral*sign*.045+forward*(.50*math.sin(angle))+V((0,0,-.50*math.cos(angle)))
  if crouch:hand=blend(hand,hip+V((sign*.21,.26,.05)),crouch)
  if prop!='none':
   goal=ch+forward*(.39 if prop=='rifle' else .41)+lateral*(sign*.10)+V((0,0,-.13 if prop=='rifle' else -.08));hand=blend(hand,goal,arm)
  if s in hands:hand=blend(hand,*hands[s])
  elbow,wrist,err=two_link(shoulder,hand,L['upper_arm'],L['forearm'],(sign*.7,-.3,-.25));segments['upper_arm.'+s]=(shoulder,elbow);segments['forearm.'+s]=(elbow,wrist);segments['hand.'+s]=(wrist,wrist+(wrist-elbow).normalized()*L['hand']);res['hand_'+s]=err;endpoints['hand_'+s]=list(wrist)
 return segments,{'residuals':res,'contacts':contact,'endpoints':endpoints,'prop':prop,'head_turn':turn,'root_y':y}

CLIPS={'Idle':2.0,'Walk':1.1,'Run':.82,'Sprint':.70,'Crouch_Enter':.85,'Crouch_Idle':2,'Crouch_Exit':.85,'Cover_Lean':1.6,'Turn_In_Place':1.2,'Step_Up':1.6,'Mantle_Up':2.2,'Jump_Land':1.0,'Rifle_Raise':.85,'Rifle_Lower':.85,'Pistol_Raise':.7,'Pistol_Lower':.7}
# Independent normalized controls; provisional expression vocabulary. Numeric values are illustrative artistic weights.
CHANNELS=['brow_raise','brow_knit','eye_squint','blink','gaze_x','gaze_z','smile','frown','jaw_open','lip_press','cheek_raise','breath']
STATES={
'Neutral':{},'Fear':{'brow_raise':.75,'brow_knit':.30,'eye_squint':.05,'jaw_open':.30,'lip_press':.16,'breath':.60},
'Grief':{'brow_raise':.45,'brow_knit':.65,'frown':.50,'eye_squint':.28,'gaze_z':-.30,'jaw_open':.13,'breath':.32},
'Joy':{'smile':.80,'cheek_raise':.75,'eye_squint':.35,'jaw_open':.10},'Affection':{'smile':.35,'cheek_raise':.30,'eye_squint':.18,'gaze_x':.15},
'Anger':{'brow_knit':.80,'eye_squint':.55,'lip_press':.68,'frown':.35,'breath':.55},'Relief':{'brow_raise':.12,'smile':.32,'eye_squint':.25,'breath':.58},
'Guilt':{'brow_knit':.43,'frown':.32,'gaze_z':-.50,'gaze_x':-.30,'lip_press':.35},'Resolve':{'brow_knit':.32,'lip_press':.37,'eye_squint':.20,'breath':.15},
'Concealed_Mixed':{'brow_knit':.24,'smile':.14,'frown':.15,'lip_press':.40,'gaze_x':-.20,'breath':.25}}
def expression(state,t):
 w=smooth(t/.28)*(1-.65*smooth((t-.76)/.24));d={k:STATES[state].get(k,0)*w for k in CHANNELS};d['blink']=max(0,1-abs(t-.53)/.055);d['breath']+=.08*(1+math.sin(2*math.pi*t));return d
