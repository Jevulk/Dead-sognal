from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,subprocess
root=Path(__file__).resolve().parent;data=json.loads((root/'saved-preview.json').read_text())
W,H=1280,720
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def at(d,xy,s,n=19,c='#c5d2df',b=False):d.text(xy,s,fill=c,font=font(n,b))
def dot(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline='#132127',width=2)
def panel(d,p,side):
 top=p['top'];cx=631 if side else 232;floor=591;scale=140 if top else 185
 def proj(v):return (cx+(v[1] if side else v[0])*scale,floor-v[2]*scale)
 def line(a,b,c,w):d.line([proj(a),proj(b)],fill=c,width=w)
 if top and side:
  a=proj((0,.55,1.3975));b=proj((0,1.42,1.30));d.rectangle((a[0],a[1],b[0],b[1]),fill='#455364',outline='#79909c',width=2)
 for x in [-.34,.34]:line((x,.36,.025),(x,.36,2.80 if top else 2.40),'#647789',9)
 for i in range(9 if top else 8):
  z=.17+.3*i;line((-.34,.36,z),(.34,.36,z),'#91a2af',6)
  if side:
   x,yy=proj((0,.36,z));dot(d,x,yy,5,'#91a2af')
 if side:line((0,-.85,0),(0,1.42 if top else 1.0,0),'#819395',3)
 else:
  line((-.95,0,0),(.95,0,0),'#819395',3)
  if top:line((-.84,0,1.3975),(.84,0,1.3975),'#586c7a',4)
  d.line((cx,135,cx,floor),fill='#3b5768',width=1)
 for k,(a,b) in p['bones'].items():
  c='#ecb882' if k.endswith('.R') else '#9bdef2' if k.endswith('.L') else '#c6d4df';line(a,b,c,9);x,y=proj(a);dot(d,x,y,5,c)
 for k,m in p['markers'].items():
  c='#63e2ad' if p['contacts'][k] else '#a8bce1' if p['ground'].get(k) else '#f2ba71';x,y=proj(m);dot(d,x,y,8,c)
  if k.startswith('foot'):
   a=m.copy();b=m.copy()
   if side:a[1]-=.105;b[1]+=.105
   else:a[0]-=.055;b[0]+=.055
   line(a,b,c,5)
def frame(p):
 im=Image.new('RGB',(W,H),'#101923');d=ImageDraw.Draw(im)
 at(d,(28,16),'DEAD SIGNAL  /  BALANCED LADDER EXITS V15',30,'#ffffff',True)
 at(d,(28,57),'Saved animation rig  •  contact geometry only  •  not final character art',18)
 for left,right in [(24,440),(457,886),(903,1256)]:d.rounded_rectangle((left,104,right,615),12,fill='#182632',outline='#344758')
 at(d,(42,109),'CENTERED REAR',18,b=True);at(d,(477,109),'SIDE CONTACT VIEW',18,b=True)
 panel(d,p,False);panel(d,p,True)
 # projected trunk midpoint, geometric balance cue only
 px=631+p['projection'][1]*(140 if p['top'] else 185);py=591-p['projection'][2]*(140 if p['top'] else 185);d.line((px,py,px,591-(1.3975 if p['top'] else 0)*(140 if p['top'] else 185)),fill='#d6c677',width=2);dot(d,px,py,6,'#d6c677')
 top=p['top'];t=p['seconds'];at(d,(925,128),'FORWARD TOP EXIT' if top else 'BOTTOM HOP',24,'#ffffff',True);at(d,(925,169),f'{t:.2f} s',22)
 seq=[(.94,'Left boot supported'),(1.72,'Right boot supported'),(1.96,'Left hand releases'),(2.16,'Right hand releases')] if top else [(.32,'Load / knee bend'),(.60,'Push off / release'),(1.00,'Left boot lands'),(1.08,'Right boot lands')]
 for j,(v,label) in enumerate(seq):
  yy=225+j*59;c='#63e2ad' if t>=v else '#8496a4';dot(d,934,yy+11,7,c);at(d,(953,yy),label,18,c,t>=v)
 at(d,(925,489),'Ladder contacts: '+str(sum(p['contacts'].values()))+'/4',19,'#63e2ad',True)
 at(d,(925,531),'Surface support: '+str(sum(p['ground'].values()))+'/2',19,'#a8bce1',True)
 at(d,(925,569),'Airborne / no contacts' if not top and .60<t<1 else 'Surface / grip markers',16)
 at(d,(28,638),'Green = ladder contact   •   Blue = supported boot   •   Gold = trunk projection (not COM)',19)
 at(d,(28,675),'Proxy markers only; physical loads, collision, grip deformation and photorealism unverified.',16)
 return im
out='/mnt/data/DEAD-SIGNAL-Jack-Ladder-Dismounts-v15.mp4';p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i,f in enumerate(data):
 im=frame(f);p.stdin.write(im.tobytes())
 if i in [20,43,65,91,110,135]:im.save(root/f'preview-{i}.png')
p.stdin.close();assert p.wait()==0
