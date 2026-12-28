"""Draw solid articulated proxy over saved animation samples, not final Jack art."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json, math, subprocess
root=Path(__file__).resolve().parent
data=json.loads((root/'saved-preview.json').read_text())
W,H=1280,720
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def txt(d,xy,s,n=20,c='#dce6eb',b=False):d.text(xy,s,font=font(n,b),fill=c)
def dot(d,p,r,c):
 x,y=p;d.ellipse((x-r,y-r,x+r,y+r),fill=c)
def panel(d,p,cx,angle):
 floor=555;sc=190
 def proj(v):
  x,y,z=v;return (cx+sc*(y*math.cos(angle)+x*math.sin(angle)),floor-sc*z+sc*.14*(x*math.cos(angle)-y*math.sin(angle)))
 def seg(a,b,color,w):
  a,b=proj(a),proj(b);d.line((a,b),fill=color,width=w);dot(d,a,w/2,color);dot(d,b,w/2,color)
 def capsule(a,b,r,c):
  seg(a,b,'#0c1319',int(sc*r*2)+4);seg(a,b,c,int(sc*r*2))
 h=p['H'];bones=p['bones']
 # Ground and real fence top, side/three-quarter views show the air gap.
 for y in [-1.2,-.6,0,.6,1.2]:seg((-1,y,0),(1,y,0),'#263a45',1)
 for x in [-.65,-.32,0,.32,.65]:seg((x,0,0),(x,0,h),'#536c79',6)
 seg((-.75,0,h),(.75,0,h),'#93a8af',9)
 for x in [-.65,.65]:seg((x,0,.03),(x,0,h+.025),'#8d9ba1',8)
 # Solid mannequin clothing in dark civilian workwear, neutral cap; no face claim.
 def limb(s,far):
  shade='#425260' if far else '#667888';pants='#3d454a' if far else '#596267'
  for name,r,c in [('thigh',.068,pants),('shin',.052,pants),('foot',.045,'#2a2523'),('upper_arm',.052,shade),('forearm',.041,shade),('hand',.037,'#b38b71')]:
   a,b=bones[name+'.'+s];capsule(a,b,r,c)
 far='R' if angle>=0 else 'L';near='L' if far=='R' else 'R'
 limb(far,True)
 hip=bones['spine'][0];ch=bones['chest'][1];neck=bones['neck'][1];head=bones['head'][1]
 capsule(hip,bones['spine'][1],.12,'#3b4954');capsule(bones['spine'][1],ch,.145,'#53616b')
 # connect hips and shoulders to make the yaw observable.
 capsule(bones['thigh.L'][0],bones['thigh.R'][0],.077,'#455056')
 capsule(bones['upper_arm.L'][0],bones['upper_arm.R'][0],.07,'#53616b')
 capsule(ch,neck,.05,'#af886b')
 capsule(neck,head,.081,'#b68f75');hp=proj(head);dot(d,hp,16,'#2e353a')
 brim=[head[0],head[1]+.12,head[2]-.035];seg(head,brim,'#2e353a',8)
 limb(near,False)
 # Hand and boot contacts indicated, not bone markers over every joint.
 for k,m in p['markers'].items():
  kind=p['contacts'][k]
  if kind!='none':dot(d,proj(m),5,'#70e1af' if kind=='rail' else '#9dcae8')
def frame(p,slow):
 im=Image.new('RGB',(W,H),'#101820');d=ImageDraw.Draw(im)
 txt(d,(30,18),'DEAD SIGNAL  /  VAULT MOTION V18',30,'#f1f3f4',True)
 txt(d,(30,62),'Momentum vault  •  solid motion proxy  •  not final character artwork',19)
 for a,b in [(25,625),(642,1255)]:d.rounded_rectangle((a,108,b,605),14,fill='#172630',outline='#354952')
 txt(d,(42,126),'SIDE',18,b=True);txt(d,(660,126),'THREE-QUARTER',18,b=True)
 panel(d,p,320,0.);panel(d,p,950,.68)
 t=p['t'];label='Approach' if t<.26 else 'Plant and push' if t<.34 else 'Jump and swing' if t<.60 else 'Extend to landing' if t<.76 else 'Absorb and recover'
 txt(d,(35,636),label,25,'#e7f0f4',True)
 txt(d,(825,638),('HALF SPEED' if slow else 'REAL TIME')+f'   {p["seconds"]:.2f}s',22,'#b1d9e5',True)
 d.rounded_rectangle((35,680,1245,690),5,fill='#35444b');d.rounded_rectangle((35,680,35+1210*t,690),5,fill='#77cdd1')
 return im
out='/mnt/data/DEAD-SIGNAL-Jack-Fence-Traversal-v18.mp4'
proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
for slow in (False,True):
 for i,p in enumerate(data):
  im=frame(p,slow)
  for _ in range(2 if slow else 1):proc.stdin.write(im.tobytes())
  if not slow and i in [8,11,15,18,23,26]:im.save(root/f'preview-{i}.png')
 for _ in range(12):proc.stdin.write(im.tobytes())
proc.stdin.close();assert proc.wait()==0
