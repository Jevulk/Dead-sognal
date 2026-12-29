"""Solid technical diagnostic of reopened V22 chains; not character art."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,math,subprocess
root=Path(__file__).resolve().parent;data=json.loads((root/'saved-preview.json').read_text())
W,H=1280,720
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def txt(d,xy,s,n=20,c='#dce6eb',b=False):d.text(xy,s,font=font(n,b),fill=c)
def dot(d,p,r,c):
 x,y=p;d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def panel(d,p,cx,side=False):
 mode=p['mode'];sc=85 if mode=='Ladder' else 90;cy=490 if mode=='Ladder' else 430
 # Isometric and side views, framing adjusted by fixture.
 offset=1.1 if mode=='Pickup' else 0
 def proj(v):
  x,y,z=v
  if side:return(cx+(x+offset if mode=='Pickup' else y)*sc,cy-z*sc)
  return(cx+sc*(x+offset+.57*y),cy-sc*(z+.35*y))
 def poly(vs,c,line=None):d.polygon([proj(v) for v in vs],fill=c,outline=line)
 def seg(a,b,c,w):
  a,b=proj(a),proj(b);d.line((a,b),fill=c,width=w);dot(d,a,w/2,c);dot(d,b,w/2,c)
 def capsule(a,b,r,c):
  seg(a,b,'#101a22',max(2,int(sc*r*2)+3));seg(a,b,c,max(2,int(sc*r*2)))
 def floor(x1,x2,y1,y2,z=0,c='#2a3b43'):
  if not side:poly([(x1,y1,z),(x2,y1,z),(x2,y2,z),(x1,y2,z)],c,'#536470')
  else:seg((x1,y1,z),(x2,y2,z),'#536470',3)
 if mode=='Pickup':
  dip=p['props']['pickup_compression'];floor(-3.5,.9,-1.4,1.4);floor(-.90,.90,-.59,.65,.63-dip,'#43545d');floor(-1.29,-.97,-.68,.44,.34-dip,'#8e9b9f')
  floor(-.71,-.27,-.25,.21,.95-dip,'#899599')
  for y in [-.59,.65]:seg((-.9,y,.66-dip),(-.9,y,1.9-dip),'#8ba2ac',5)
  seg((-.9,-.59,1.9-dip),(-.9,.65,1.9-dip),'#8ba2ac',5)
  a=p['props']['pickup_door_angle'];end=(-.9-1.10*math.sin(a),.65-1.10*math.cos(a));poly([(-.9,.65,.62-dip),(*end,.62-dip),(*end,1.54-dip),(-.9,.65,1.54-dip)],'#52636d','#a0b3bb')
 elif mode=='Door':
  floor(-1.3,1.3,-2.6,2.6);a=p['props']['building_door_angle'];end=(-.6+1.2*math.cos(a),1.2*math.sin(a));poly([(-.6,0,0),(*end,0),(*end,2.05),(-.6,0,2.05)],'#52605e','#b1a58d')
  for x in [-.6,.6]:seg((x,0,0),(x,0,2.05),'#9baeb1',5)
  dot(d,proj((-.6+1.07*math.cos(a),1.07*math.sin(a),1.04)),4,'#dcc28d')
 elif mode=='Fence':
  floor(-1.2,1.2,-2.6,2.7);h=.72
  for x in [-.6,-.3,0,.3,.6]:seg((x,0,0),(x,0,h),'#77868d',4)
  seg((-.6,0,h),(.6,0,h),'#bac4c9',5)
 else:
  floor(-1.2,1.2,-2.3,.35);floor(-.8,.8,.36,2.3,1.3975,'#53676b')
  # Three-cycle rungs, rails extend to the last hand contact.
  for x in [-.34,.34]:seg((x,.36,.0),(x,.36,2.65),'#a3b4b9',6)
  for i in range(9):
   z=.17+.3*i;seg((-.34,.36,z),(.34,.36,z),'#9aafb4',4)
 bones=p['bones']
 def limb(s,far):
  shade='#43535f' if far else '#768895';pants='#48535a' if far else '#66737a'
  for name,r,c in [('thigh',.069,pants),('shin',.054,pants),('foot',.045,'#292826'),('upper_arm',.051,shade),('forearm',.041,shade),('hand',.035,'#b9947a')]:
   a,b=bones[name+'.'+s];capsule(a,b,r,c)
 limb('R',True);hip=bones['spine'][0];ch=bones['chest'][1];neck=bones['neck'][1];head=bones['head'][1]
 capsule(hip,bones['spine'][1],.12,'#43515c');capsule(bones['spine'][1],ch,.145,'#61717c')
 capsule(bones['thigh.L'][0],bones['thigh.R'][0],.075,'#4b5962');capsule(bones['upper_arm.L'][0],bones['upper_arm.R'][0],.07,'#61717c')
 capsule(ch,neck,.05,'#ad876b');capsule(neck,head,.08,'#ba9577');dot(d,proj(head),8,'#2e373e');limb('L',False)
 for s,on in p['plants'].items():
  if on:dot(d,proj(p['feet'][s]),5,'#72dfac')
def frame(p):
 im=Image.new('RGB',(W,H),'#101820');d=ImageDraw.Draw(im)
 txt(d,(28,18),'DEAD SIGNAL / CONTINUOUS INTERACTIONS V22',29,'#f3f5f6',True)
 txt(d,(28,63),'Reopened animation data • technical proxy, not final Jack likeness',18)
 for a,b in [(25,625),(642,1255)]:d.rounded_rectangle((a,108,b,605),14,fill='#172630',outline='#354952')
 panel(d,p,325);panel(d,p,950,True)
 txt(d,(42,124),'FIXTURE CUTAWAY',18,b=True);txt(d,(660,124),'SIDE CONTACT VIEW',18,b=True)
 txt(d,(30,633),p['mode'].upper()+' / '+p['phase'],23,'#e7f0f4',True)
 txt(d,(990,634),f'{p["t"]:.2f}s',19,'#b1d9e5',True)
 d.rounded_rectangle((30,680,1250,690),5,fill='#35444b');d.rounded_rectangle((30,680,30+1220*p['t']/p['duration'],690),5,fill='#77cdd1')
 return im
out='/mnt/data/DEAD-SIGNAL-Jack-Continuous-Interactions-v22.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i,p in enumerate(data):
 im=frame(p);proc.stdin.write(im.tobytes())
 if i%125==0:im.save(root/f'preview-{i}.png')
 if i+1==len(data) or data[i+1]['mode']!=p['mode']:
  for _ in range(15):proc.stdin.write(im.tobytes())
proc.stdin.close();assert proc.wait()==0
