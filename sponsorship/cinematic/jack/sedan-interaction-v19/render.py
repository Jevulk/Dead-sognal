"""Two-view solid sedan cutaway from independently sampled saved rig/door animation."""
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,math,subprocess
root=Path(__file__).resolve().parent;data=json.loads((root/'saved-preview.json').read_text())
W,H=1280,720
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def txt(d,xy,s,n=20,c='#dce6eb',b=False):d.text(xy,s,font=font(n,b),fill=c)
def dot(d,p,r,c):
 x,y=p;d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def panel(d,p,cx,top=False):
 sc=112 if not top else 125
 def proj(v):
  x,y,z=v
  if top:return(cx+y*sc,350-x*sc)
  return(cx+sc*(y+.35*x),555-sc*(z-.30*x))
 def poly(vs,c,line=None):d.polygon([proj(v) for v in vs],fill=c,outline=line)
 def seg(a,b,c,w):
  a,b=proj(a),proj(b);d.line((a,b),fill=c,width=w);dot(d,a,w/2,c);dot(d,b,w/2,c)
 def capsule(a,b,r,c):
  seg(a,b,'#101a22',max(2,int(sc*r*2)+3));seg(a,b,c,max(2,int(sc*r*2)))
 # Car fixture, roof deliberately omitted on driver side for review.
 c='#344b58';edge='#718b97';glass='#536f7a'
 def rect(x1,x2,y1,y2,z,fill):poly([(x1,y1,z),(x2,y1,z),(x2,y2,z),(x1,y2,z)],fill,edge)
 rect(-.90,.90,-2.03,2.13,.25,'#243843')
 rect(-.90,.90,.65,2.13,.78,c);rect(-.90,.90,-2.03,-.60,.78,c)
 rect(-.82,.82,-.59,.65,.23,'#26333a')
 if not top:
  for y in [-1.39,1.49]:
   for x in [-.84,.84]:
    a=proj((x,y,.31));dot(d,a,34,'#0b1117');dot(d,a,17,'#647883')
  # Cabin far-side outline; leave entry side unoccluded above sill.
  poly([(.90,-.59,.30),(.90,.65,.30),(.90,.65,1.43),(.90,-.59,1.43)],'#263944',edge)
  for y in [-.59,.65]:seg((.90,y,.30),(.90,y,1.43),'#78909b',5)
  seg((.90,-.59,1.43),(.90,.65,1.43),edge,5)
  poly([(-.90,.65,.78),(.90,.65,.78),(.90,.43,1.43),(-.90,.43,1.43)],glass,edge)
 # drivers seat and right seat
 for x in [-.49,.49]:
  rect(x-.22,x+.22,-.25,.21,.55,'#69717a')
  if not top:poly([(x-.22,-.25,.55),(x+.22,-.25,.55),(x+.22,-.31,1.15),(x-.22,-.31,1.15)],'#505e65',edge)
  else:rect(x-.22,x+.22,-.37,-.25,.55,'#8c9ba0')
 # Steering wheel marker, sill and door frame.
 seg((-.68,.46,.91),(-.29,.46,.91),'#96a2a8',5);seg((-.90,-.59,.33),(-.90,.65,.33),'#90a0a6',5)
 if not top:
  for y in [-.59,.65]:seg((-.90,y,.33),(-.90,y,1.465),'#72909c',3)
  seg((-.90,-.59,1.465),(-.90,.65,1.465),'#72909c',3)
 angle=p['door_angle'];end=(-.90-math.sin(angle)*1.10,.65-math.cos(angle)*1.10)
 # Outline and translucent/cutaway door for both views.
 if top:seg((-.90,.65,.33),(*end,.33),'#c4d3db',7)
 else:
  poly([(-.90,.65,.33),(*end,.33),(*end,1.14),(-.90,.65,1.14)],'#465d68',edge)
  seg((-.90,.65,1.14),(*end,1.14),'#b1c1c8',4)
 for k,r in [('outer_handle',.86),('inner_handle',.38)]:
  hp=(-.9-math.sin(angle)*r,.65-math.cos(angle)*r,.98 if k=='outer_handle' else .91)
  dot(d,proj(hp),4,'#bdc8ca')
 bones=p['bones']
 def limb(s,far):
  shade='#43535f' if far else '#768895';pants='#48535a' if far else '#66737a'
  for name,r,c in [('thigh',.069,pants),('shin',.054,pants),('foot',.045,'#2a2826'),('upper_arm',.051,shade),('forearm',.041,shade),('hand',.035,'#b9947a')]:
   a,b=bones[name+'.'+s];capsule(a,b,r,c)
 limb('R',True)
 hip=bones['spine'][0];ch=bones['chest'][1];neck=bones['neck'][1];head=bones['head'][1]
 capsule(hip,bones['spine'][1],.12,'#43515c');capsule(bones['spine'][1],ch,.145,'#61717c')
 capsule(bones['thigh.L'][0],bones['thigh.R'][0],.075,'#4b5962');capsule(bones['upper_arm.L'][0],bones['upper_arm.R'][0],.07,'#61717c')
 capsule(ch,neck,.05,'#ad876b');capsule(neck,head,.08,'#ba9577');dot(d,proj(head),10,'#2e373e')
 limb('L',False)
 for k,m in p['markers'].items():
  kind=p['contacts'][k]
  if kind!='none':dot(d,proj(m),5,'#72dfac' if 'handle' in kind else '#93c6e1')
 if p['seat_contact']:dot(d,proj((hip[0],hip[1],hip[2]-.09)),5,'#72dfac')
def frame(p):
 im=Image.new('RGB',(W,H),'#101820');d=ImageDraw.Draw(im)
 txt(d,(28,18),'DEAD SIGNAL  /  SEDAN INTERACTION V19',30,'#f3f5f6',True)
 txt(d,(28,63),'Solid motion and moving-door fixture • not final vehicle or character art',18)
 for a,b in [(25,625),(642,1255)]:d.rounded_rectangle((a,108,b,605),14,fill='#172630',outline='#354952')
 txt(d,(42,124),'EXTERIOR CUTAWAY',18,b=True);txt(d,(660,124),'OVERHEAD CONTACT VIEW',18,b=True)
 panel(d,p,330);panel(d,p,950,True)
 t=p['t'];mode=p['mode']
 labels=(['Approach','Open door','Step in / duck','Seat and pivot','Pull door closed','Seated'] if mode=='Entry' else ['Seated','Open door','Pivot and step out','Stand clear','Close door','Step clear'])
 thresholds=([.14,.32,.60,.76,.95] if mode=='Entry' else [.05,.24,.40,.68,.86])
 label=labels[sum(t>=x for x in thresholds)]
 txt(d,(30,633),mode.upper()+'  /  '+label,24,'#e7f0f4',True)
 txt(d,(919,634),f'{p["seconds"]:.2f}s   |   {math.degrees(p["door_angle"]):.0f}° door',19,'#b1d9e5',True)
 d.rounded_rectangle((30,680,1250,690),5,fill='#35444b');d.rounded_rectangle((30,680,30+1220*t,690),5,fill='#77cdd1')
 return im
out='/mnt/data/DEAD-SIGNAL-Jack-Sedan-Interaction-v19.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i,p in enumerate(data):
 im=frame(p);proc.stdin.write(im.tobytes())
 if i in [17,39,65,92,120,150,175,205,241]:im.save(root/f'preview-{i}.png')
 if i in [120,len(data)-1]:
  for _ in range(14):proc.stdin.write(im.tobytes())
proc.stdin.close();assert proc.wait()==0
