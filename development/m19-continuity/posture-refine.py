"""Screen the existing R19 skeleton for technical wrist bend and elbow motion.
No changed hand mesh, no clinical joint limits, no claim of final natural motion.
Requires NumPy; existing skeletal-samples.json is immutable.
"""
import json,base64,math,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
d=json.loads((p/'skeletal-samples.json').read_text());b=d['body'];h=d['hand'];n=len(b)+len(h);stride=d['stride']
def decode(c):
 raw=base64.b64decode(c['samples']);i=0;v=[]
 def read():
  nonlocal i
  x=0;s=0
  while True:
   z=raw[i];i+=1;x+=(z&127)<<s;s+=7
   if z<128:return x
 while i<len(raw):
  z=read()
  if z==0:v.extend([0]*read())
  else:v.append(-(z+1)//2 if z%2 else z//2)
 assert len(v)==c['frames']*stride
 return np.cumsum(np.array(v).reshape(-1,stride),axis=0).reshape(-1,n+2,2,3)/d['units_per_meter']
def norm(x):return float(np.linalg.norm(x))
def angle(a,b):return math.degrees(math.acos(np.clip(np.dot(a,b)/norm(a)/norm(b),-1,1)))
def rotate(v,axis,theta):return v*math.cos(theta)+np.cross(axis,v)*math.sin(theta)+axis*np.dot(v,axis)*(1-math.cos(theta))
def pointseg(p,a,b):
 u=b-a;return norm(p-(a+np.clip(np.dot(p-a,u)/np.dot(u,u),0,1)*u))
aidx=b.index('upper_arm.L');fidx=b.index('forearm.L');pidx=len(b)+h.index('palm.L')
def candidates(f):
 a=f[aidx,0];e0=f[aidx,1];w=f[fidx,1];v=w-a;v/=norm(v);palm=f[pidx,1]-f[pidx,0]
 def clear(e):return min(pointseg(e,*f[b.index(k)]) for k in ['spine','chest','neck'])
 base=angle(w-e0,palm);baseClear=clear(e0);ret={}
 for q in range(-60,61,5):
  e=a+rotate(e0-a,v,q*math.pi/180);bend=angle(w-e,palm)
  # Engineering screening choices, not definitive anatomical limits.
  if q==0 or (norm(e-e0)<=.13 and clear(e)>=max(.08,baseClear-.01) and max(e[0],w[0])<=-.15 and bend<=base+.05):
   ret[q]=(e,bend)
 return ret
def step_ok(f0,f1,q0,q1,e0,e1):
 # Screen the exact runtime interpolation at three quarter-frame positions.
 # Require no abrupt elbow correction between source samples.
 prev=e0;prevSource=f0[aidx,1]
 for k in [.25,.5,.75,1.]:
  f=f0*(1-k)+f1*k;a=f[aidx,0];orig=f[aidx,1];w=f[fidx,1];v=w-a;v/=norm(v);palm=f[pidx,1]-f[pidx,0]
  e=e1 if k==1 else a+rotate(orig-a,v,(q0*(1-k)+q1*k)*math.pi/180)
  if norm(e-prev)>max(.012,norm(orig-prevSource)+.006):return False
  if norm(e-orig)>.13 or max(e[0],w[0])>-.15:return False
  if angle(w-e,palm)>angle(w-orig,palm)+.049:return False
  baseline=min(pointseg(orig,*f[b.index(z)]) for z in ['spine','chest','neck'])
  if min(pointseg(e,*f[b.index(z)]) for z in ['spine','chest','neck'])<max(.08,baseline-.01):return False
  prev=e;prevSource=orig
 return True
def analyze_angles(arr):
 rows=[]
 for q in [1,2,3]:
  minmargin=10;worst=0;unreachable=0
  for f in arr:
   a=f[aidx,0];e0=f[aidx,1];w0=f[fidx,1];center=f[n,0];axis=f[n+1,1]-center;axis/=norm(axis);theta=q*math.pi/2
   w=center+rotate(w0-center,axis,theta);palmd=rotate(f[pidx,1]-f[pidx,0],axis,theta)
   l1=norm(e0-a);l2=norm(w0-e0);v=w-a;dist=norm(v);margin=min(l1+l2-dist,dist-abs(l1-l2));minmargin=min(minmargin,margin)
   if margin<.003:unreachable+=1;continue
   v/=dist;x=(l1*l1-l2*l2+dist*dist)/(2*dist);u=e0-a;u-=v*np.dot(u,v)
   if norm(u)<1e-8:unreachable+=1;continue
   u/=norm(u);e=a+v*x+u*math.sqrt(max(0,l1*l1-x*x));worst=max(worst,angle(w-e,palmd))
  rows.append({'startDegrees':q*90,'minReachMarginM':minmargin,'unreachableFrames':unreachable,'maxReachableWristBendDegrees':worst if unreachable<len(arr) else None,'passesBlindRetargetScreen':unreachable==0 and worst<=90})
 return rows
out={};alternative={};all_base=[];all_ref=[]
for id,c in d['clips'].items():
 arr=decode(c);cs=[candidates(f) for f in arr];bends=[k[0][1] for k in cs];states={q:(v[1],v[1]**2,q*q,[q]) for q,v in cs[0].items()}
 for i in range(1,len(cs)):
  new={};speed=norm(cs[i][0][0]-cs[i-1][0][0])
  for q,(e,bend) in cs[i].items():
   for prev,s in states.items():
    if abs(q-prev)>10 or norm(e-cs[i-1][prev][0])>max(.035,speed+.012):continue
    if (q or prev) and not step_ok(arr[i-1],arr[i],prev,q,cs[i-1][prev][0],e):continue
    v=(max(s[0],bend),s[1]+bend*bend,s[2]+q*q,s[3]+[q])
    if q not in new or v[:3]<new[q][:3]:new[q]=v
  states=new
 best=min(states.values(),key=lambda x:x[:3]);result=[cs[i][q][1] for i,q in enumerate(best[3])]
 out[id]={'offsetDegrees':best[3],'baselineMaxBendDegrees':max(bends),'refinedMaxBendDegrees':max(result),'baselineMeanBendDegrees':float(np.mean(bends)),'refinedMeanBendDegrees':float(np.mean(result))}
 all_base+=bends;all_ref+=result
 if 'POWER' not in id:alternative[id]=analyze_angles(arr)
e={'scope':'R19 baseline source endpoint-derived elbow pole refinement only; not final skin, actual wrist articulation or collision; other start angles remain fallback','thresholds':{'maxOffsetDegrees':60,'stepDegrees':5,'maxConsecutiveDegrees':10,'maxElbowDisplacementM':.13,'minTorsoClearanceM':.08,'maxTorsoClearanceLossM':.01,'minimumFixturePlaneClearanceM':.15,'maxExtraFrameStepM':.012,'blindRetargetReachMarginM':.003,'blindRetargetWristBendScreenDegrees':90},'clips':out,'alternativeStartScreen':alternative,'summary':{'clips':len(out),'refinedClips':sum(any(x['offsetDegrees']) for x in out.values()),'unchangedClips':sum(not any(x['offsetDegrees']) for x in out.values()),'frames':len(all_base),'baselineMeanBendDegrees':float(np.mean(all_base)),'refinedMeanBendDegrees':float(np.mean(all_ref)),'baselineMaxBendDegrees':max(all_base),'refinedMaxBendDegrees':max(all_ref),'alternativeCases':sum(len(x) for x in alternative.values()),'alternativesPassed':sum(y['passesBlindRetargetScreen'] for x in alternative.values() for y in x)}}
(p/'posture-refinement.json').write_text(json.dumps(e,indent=2)+'\n')
print(e['summary'])
