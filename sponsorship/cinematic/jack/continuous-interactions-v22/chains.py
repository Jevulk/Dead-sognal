"""V22 chain manifest and contact-aware endpoint locomotion extension.
Preserve core actions and source timing. Grounded strides only, not a true running gait.
"""
import math
from mathutils import Vector as V
from motion_library import L,two_link,smooth
# source action, vertical offset, phase name
CHAINS={
'Door':[
 ('BODY_BuildingDoor_Push_Casual_v21',0,'Open / pass / close')],
'Fence':[
 ('BODY_Fence_Running_v18',0,'Momentum vault')],
'Ladder':[
 ('BODY_Ladder_Purposeful_Mount_v13',0,'Purposeful mount'),
 ('BODY_Ladder_Contact_Ascend_v12',0,'Climb rung 1'),
 ('BODY_Ladder_Contact_Ascend_v12',.3,'Climb rung 2'),
 ('BODY_Ladder_Contact_Ascend_v12',.6,'Climb rung 3'),
 ('BODY_Ladder_Top_Forward_Dismount_v15',0,'Forward dismount')],
'Pickup':[
 ('BODY_Pickup_Entry_v20',0,'Enter pickup'),
 ('BODY_Pickup_Exit_v20',0,'Exit pickup')]}
PROPS=['building_door_angle','pickup_door_angle','pickup_compression']
# Heading fixed in world coordinates; pickup departure not extended.
PARAMS={'Door':(44,1.15,V((0,1,0))), 'Fence':(32,1.45,V((0,1,0))), 'Ladder':(44,1.10,V((0,1,0))), 'Pickup':(44,1.15,V((.975,.222,0)))}
def vpair(b,k):return [V(x) for x in b[k]]
def direction(b,k):a,c=vpair(b,k);return (c-a).normalized()
def marker(b,s):
 a,c=vpair(b,'foot.'+s);return a+(c-a).normalized().to_track_quat('Y','Z')@V((0,.10,-.0775))
def linear(a,b,t):return a*(1-t)+b*t
def extension(endpoint,t,dist,heading,approach,endpoint_speed=0.,duration=1.76):
 # Outbound from boundary; time reversal converts the spatially reversed lead-in into forward approach.
 u=1-t if approach else t;travel=-heading if approach else heading
 if u<=1e-8:
  return {k:[list(x) for x in vpair(endpoint,k)] for k in endpoint},{s:list(marker(endpoint,s)) for s in 'LR'},dict.fromkeys('LR',True)
 k=min(2.7,max(0,endpoint_speed*duration/dist));shift=travel*dist*(smooth(u)+k*u*(1-u)**2)
 # Four alternating swings, each to a distinct fixed world anchor, no world-space foot skating.
 # Both feet begin at the exact saved pose, heel/toe heading converges only while airborne.
 anchors={};directions={};planted={};lat=V((heading.y,-heading.x,0))
 hip0=V(endpoint['spine'][0]);ground=sum(marker(endpoint,s).z for s in 'LR')/2
 for s,sg in [('L',-1),('R',1)]:
  begin=marker(endpoint,s);d0=direction(endpoint,'foot.'+s)
  events=[(.04,.24,.30),(.48,.70,.81)] if s=='L' else [(.25,.47,.56),(.72,.94,1.0)]
  p=begin;fd=d0;planted[s]=True
  for a,b,at in events:
   if u<=a:break
   q=V((hip0.x,hip0.y,ground))+lat*sg*.13+travel*dist*at
   if u<b:
    w=smooth((u-a)/(b-a));p=linear(p,q,w);p.z+=.11*math.sin(math.pi*(u-a)/(b-a));fd=linear(fd,heading,w).normalized();planted[s]=False;break
   p=q;fd=heading
  anchors[s]=p;directions[s]=fd
 # Bound hip elevation by both legs' actual reach. No scale changes.
 hip=hip0+shift;hip.z=linear(hip0.z,ground+.85,smooth(u/.24))+.02*math.sin(u*math.pi*4)**2
 for s in 'LR':
  a,_=vpair(endpoint,'thigh.'+s);ha=a-hip0+hip;ank=anchors[s]-directions[s].to_track_quat('Y','Z')@V((0,.10,-.0775))
  hip.z=min(hip.z,ank.z-(ha.z-hip.z)+math.sqrt(max(.001,.856**2-(ha.x-ank.x)**2-(ha.y-ank.y)**2)))
 delta=hip-hip0;bones={}
 for k in ['spine','chest','neck','head']:
  a,c=vpair(endpoint,k);bones[k]=(a+delta,c+delta)
 for s,sg in [('L',-1),('R',1)]:
  a,knee=vpair(endpoint,'thigh.'+s);ha=a+delta
  ank=anchors[s]-directions[s].to_track_quat('Y','Z')@V((0,.10,-.0775))
  pole=heading+lat*sg*.10;k,actual,err=two_link(ha,ank,L['thigh'],L['shin'],pole)
  bones['thigh.'+s]=(ha,k);bones['shin.'+s]=(k,actual);bones['foot.'+s]=(actual,actual+directions[s]*L['foot'])
  # Swing arms around shoulder, reusing exact saved joint orientation at endpoint.
  from mathutils import Quaternion
  q=Quaternion(lat,sg*.30*math.sin(4*math.pi*u)*smooth(u/.15))
  shoulder=V(endpoint['upper_arm.'+s][0]);start=shoulder+delta
  for k in ['upper_arm','forearm','hand']:
   a,c=vpair(endpoint,k+'.'+s);bones[k+'.'+s]=(start+q@(a-shoulder),start+q@(c-shoulder))
 return {k:[list(a),list(c)] for k,(a,c) in bones.items()},{s:list(anchors[s]) for s in 'LR'},planted
def smooth_pickup_elbow(data,center,window=20):
 """Localized pole interpolation preserving shoulder/wrist/hand targets; source action untouched."""
 from mathutils import Quaternion
 lo=center-window;hi=center+window
 def radial(p):
  a,b=vpair(p['bones'],'upper_arm.L');_,c=vpair(p['bones'],'forearm.L');axis=(c-a).normalized();v=b-a;return (v-axis*v.dot(axis)).normalized()
 p0=radial(data[lo]);p1=radial(data[hi]);mid=data[center]['bones'];a,b=vpair(mid,'upper_arm.L');_,c=vpair(mid,'forearm.L');axis=(c-a).normalized()
 # Select one consistent rotational branch across the correction window.
 d0=(p0-axis*p0.dot(axis)).normalized();d1=(p1-axis*p1.dot(axis)).normalized();ref=math.atan2(axis.dot(d0.cross(d1)),d0.dot(d1))
 for i in range(lo+1,hi):
  b=data[i]['bones'];a,_=vpair(b,'upper_arm.L');_,w=vpair(b,'forearm.L');axis=(w-a).normalized()
  d0=(p0-axis*p0.dot(axis)).normalized();d1=(p1-axis*p1.dot(axis)).normalized()
  theta=math.atan2(axis.dot(d0.cross(d1)),d0.dot(d1))
  while theta-ref>math.pi:theta-=2*math.pi
  while theta-ref<-math.pi:theta+=2*math.pi
  pole=Quaternion(axis,theta*smooth((i-lo)/(hi-lo)))@d0
  elbow,_,err=two_link(a,w,L['upper_arm'],L['forearm'],pole)
  assert err<.002
  b['upper_arm.L']=[list(a),list(elbow)];b['forearm.L']=[list(elbow),list(w)]
