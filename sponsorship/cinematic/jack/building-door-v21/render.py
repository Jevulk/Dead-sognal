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
 sc=120 if not top else 115
 def proj(v):
  x,y,z=v
  return (cx+x*sc,382-y*sc) if top else (cx+sc*(x+.55*y),535-sc*(z+.30*y))
 def poly(vs,c,line=None):d.polygon([proj(v) for v in vs],fill=c,outline=line)
 def seg(a,b,c,w):
  a,b=proj(a),proj(b);d.line((a,b),fill=c,width=w);dot(d,a,w/2,c);dot(d,b,w/2,c)
 def capsule(a,b,r,c):
  seg(a,b,'#101a22',max(2,int(sc*r*2)+3));seg(a,b,c,max(2,int(sc*r*2)))
 poly([(-1.3,-1.5,0),(1.3,-1.5,0),(1.3,0,0),(-1.3,0,0)],'#263844','#536470')
 poly([(-1.3,0,0),(1.3,0,0),(1.3,1.95,0),(-1.3,1.95,0)],'#30413d','#536470')
 for x in [-.6,.6]:
  if not top:seg((x,0,0),(x,0,2.05),'#95a6ac',10)
  else:seg((x,0,0),(x+(-.7 if x<0 else .7),0,0),'#82959d',10)
 if not top:seg((-.6,0,2.05),(.6,0,2.05),'#95a6ac',10)
 a=p['angle'];end=(-.6+1.2*math.cos(a),1.2*math.sin(a),0)
 if top:seg((-.6,0,0),end,'#b1a58d',8)
 else:
  poly([(-.6,0,0),end,(end[0],end[1],2.05),(-.6,0,2.05)],'#52605e','#b1a58d')
  seg((-.6,0,2.05),(end[0],end[1],2.05),'#bdad8e',4)
 dot(d,proj(p['handle']),5,'#e1c78b')
 bones=p['bones']
 def limb(s,far):
  shade='#43535f' if far else '#768895';pants='#48535a' if far else '#66737a'
  for name,r,c in [('thigh',.069,pants),('shin',.054,pants),('foot',.045,'#292826'),('upper_arm',.051,shade),('forearm',.041,shade),('hand',.035,'#b9947a')]:
   a,b=bones[name+'.'+s];capsule(a,b,r,c)
 limb('R',True)
 hip=bones['spine'][0];ch=bones['chest'][1];neck=bones['neck'][1];head=bones['head'][1]
 capsule(hip,bones['spine'][1],.12,'#43515c');capsule(bones['spine'][1],ch,.145,'#61717c')
 capsule(bones['thigh.L'][0],bones['thigh.R'][0],.075,'#4b5962');capsule(bones['upper_arm.L'][0],bones['upper_arm.R'][0],.07,'#61717c')
 capsule(ch,neck,.05,'#ad876b');capsule(neck,head,.08,'#ba9577');dot(d,proj(head),10,'#2e373e')
 limb('L',False)
 for k,m in p['markers'].items():
  kind=p['contacts'][k]
  if kind!='none':dot(d,proj(m),5,'#72dfac' if kind=='handle' else '#93c6e1')
def frame(p):
 im=Image.new('RGB',(W,H),'#101820');d=ImageDraw.Draw(im)
 txt(d,(28,18),'DEAD SIGNAL  /  BUILDING DOOR V21',30,'#f3f5f6',True)
 txt(d,(28,63),'Technical contact study • provisional body proxy, not final Jack likeness',18)
 for a,b in [(25,625),(642,1255)]:d.rounded_rectangle((a,108,b,605),14,fill='#172630',outline='#354952')
 txt(d,(42,124),'DOORWAY CUTAWAY',18,b=True);txt(d,(660,124),'OVERHEAD CONTACT VIEW',18,b=True)
 panel(d,p,325);panel(d,p,950,True)
 t=p['t'];label=['Approach','Open','Step around leaf','Close','Continue'][sum(t>=x for x in [.20,.42,.68,.87])]
 txt(d,(30,633),p['mode'].replace('_',' / ').upper()+'  •  '+label,23,'#e7f0f4',True)
 txt(d,(930,634),f'{p["seconds"]:.2f}s | {math.degrees(p["angle"]):.0f}°',19,'#b1d9e5',True)
 d.rounded_rectangle((30,680,1250,690),5,fill='#35444b');d.rounded_rectangle((30,680,30+1220*t,690),5,fill='#77cdd1')
 return im
out='/mnt/data/DEAD-SIGNAL-Jack-Building-Door-v21.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i,p in enumerate(data):
 im=frame(p);proc.stdin.write(im.tobytes())
 if i in [35,65,85,115,135,210,240,275,300,330]:im.save(root/f'preview-{i}.png')
 if i==len(data)-1 or (i+1<len(data) and p['mode']!=data[i+1]['mode']):
  for _ in range(10):proc.stdin.write(im.tobytes())
proc.stdin.close();assert proc.wait()==0
