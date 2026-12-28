from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,subprocess
root=Path(__file__).resolve().parent;data=json.loads((root/'saved-preview.json').read_text())
W,H=1280,720
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def at(d,xy,s,n=19,c='#c5d2df',b=False):d.text(xy,s,fill=c,font=font(n,b))
def dot(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline='#132127',width=2)
def panel(d,p,side):
 cx=680 if side else 232;floor=589;scale=180
 def proj(v):return (cx+(v[1] if side else v[0])*scale,floor-v[2]*scale)
 def line(a,b,c,w):d.line([proj(a),proj(b)],fill=c,width=w)
 # both rails and rungs; viewed end-on in side panel
 for x in [-.34,.34]:line((x,.36,.025),(x,.36,2.43),'#647789',12)
 for i in range(8):
  z=.17+.3*i;line((-.34,.36,z),(.34,.36,z),'#91a2af',8)
  if side:
   x,yy=proj((0,.36,z));dot(d,x,yy,6,'#91a2af')
 if side:line((0,-1.18,0),(0,.65,0),'#819395',3)
 else:
  line((-.93,0,0),(.93,0,0),'#819395',3)
  d.line((cx,118,cx,floor),fill='#3b5768',width=1)
 for k,(a,b) in p['bones'].items():
  c='#ecb882' if k.endswith('.R') else '#9bdef2' if k.endswith('.L') else '#c6d4df';line(a,b,c,10);x,y=proj(a);dot(d,x,y,5,c)
 for k,m in p['markers'].items():
  c='#63e2ad' if p['contacts'][k] else '#a8bce1' if p['ground'].get(k) else '#f2ba71';x,y=proj(m);dot(d,x,y,9,c)
  if k.startswith('foot'):
   a=m.copy();b=m.copy()
   if side:a[1]-=.105;b[1]+=.105
   else:a[0]-=.055;b[0]+=.055
   line(a,b,c,6)
def frame(p,i):
 im=Image.new('RGB',(W,H),'#101923');d=ImageDraw.Draw(im)
 at(d,(28,16),'DEAD SIGNAL  /  PURPOSEFUL LADDER MOUNT V13',30,'#ffffff',True)
 at(d,(28,57),'Saved animation rig  •  contact geometry only  •  no final character artwork',18)
 for left,right in [(24,440),(457,886),(903,1256)]:d.rounded_rectangle((left,104,right,615),12,fill='#182632',outline='#344758')
 at(d,(42,109),'CENTERED REAR',18,b=True);at(d,(477,109),'APPROACH / SIDE VIEW',18,b=True)
 panel(d,p,False);panel(d,p,True)
 t=p['seconds'];phase='CLIMB' if p['phase']=='climb' else 'APPROACH' if t<.72 else 'REACH / LUNGE' if t<1.32 else 'CONTROLLED HOP' if t<1.56 else 'BOOT PLACEMENT' if t<1.80 else 'SETTLE INTO CLIMB'
 at(d,(925,128),phase,22,'#ffffff',True);at(d,(925,165),f'{t:.2f} s',22)
 seq=[(1.04,'Left hand grip'),(1.20,'Right hand grip'),(1.32,'Ground push-off'),(1.56,'Left boot lands'),(1.80,'Right boot lands'),(2.16,'Stable climb pose')]
 for j,(v,label) in enumerate(seq):
  yy=221+j*49;c='#63e2ad' if t>=v else '#8496a4';dot(d,934,yy+11,7,c);at(d,(953,yy),label,19,c,t>=v)
 at(d,(925,530),'Ladder contacts: '+str(sum(p['contacts'].values()))+'/4',19,'#63e2ad',True)
 at(d,(925,567),'Blue = ground support',16,'#a8bce1')
 at(d,(28,638),'Green = established ladder contact   •   Amber = moving limb   •   Blue = grounded boot',19)
 at(d,(28,675),'Proxy markers only; finger wrap, boot deformation, collisions and photorealism remain unverified.',16)
 return im
out='/mnt/data/DEAD-SIGNAL-Jack-Purposeful-Ladder-Mount-v13.mp4';p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i,f in enumerate(data):
 im=frame(f,i);p.stdin.write(im.tobytes())
 if i in [12,30,35,40,45,60]:im.save(root/f'preview-{i}.png')
p.stdin.close();assert p.wait()==0
