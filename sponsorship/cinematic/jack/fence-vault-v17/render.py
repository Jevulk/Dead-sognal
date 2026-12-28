from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,subprocess,math
root=Path(__file__).resolve().parent;data=json.loads((root/'saved-preview.json').read_text())
W,H=1280,720
def font(n,b=False):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if b else '')+'.ttf',n)
def at(d,xy,s,n=19,c='#c5d2df',b=False):d.text(xy,s,fill=c,font=font(n,b))
def dot(d,x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),fill=c,outline='#132127',width=2)
def panel(d,p,side):
 cx=343 if side else 800;floor=586;scale=173
 def proj(v):
  if side:return (cx+v[1]*scale,floor-v[2]*scale)
  return (cx+(v[0]+v[1]*.75)*scale,floor-(v[2]+v[1]*.15)*scale)
 def line(a,b,c,w):d.line([proj(a),proj(b)],fill=c,width=w)
 H=p['H']
 line((0,-1.25,0),(0,1.27,0),'#667d88',3)
 if side:
  line((0,0,0),(0,0,H),'#728698',9);x,y=proj((0,0,H));dot(d,x,y,7,'#b2c0c8')
 else:
  for x in [-.62,-.31,0,.31,.62]:line((x,0,0),(x,0,H),'#526b7b',5)
  line((-.7,0,H),(.7,0,H),'#8b9eac',10)
 if p['mode']=='Tall':line((-.18,-.25,.46),(.18,-.25,.46),'#92a4ae',10)
 for k,(a,b) in p['bones'].items():
  c='#ecb882' if k.endswith('.R') else '#9bdef2' if k.endswith('.L') else '#c6d4df';line(a,b,c,9);x,y=proj(a);dot(d,x,y,5,c)
 for k,m in p['markers'].items():
  kind=p['contacts'][k]
  c='#63e2ad' if kind in ('rail','foothold','cap') else '#a8bce1' if kind=='ground' else '#f2ba71';x,y=proj(m);dot(d,x,y,8,c)
  if k.startswith('foot'):
   a=m.copy();b=m.copy();a[1]-=.09;b[1]+=.09;line(a,b,c,4)
def frame(p,slow=False):
 im=Image.new('RGB',(W,H),'#101923');d=ImageDraw.Draw(im)
 at(d,(28,16),'DEAD SIGNAL  /  FENCE TRAVERSAL V17',30,'#ffffff',True)
 at(d,(28,57),'Saved animation rig  •  contact and plane-clearance study  •  not final character art',18)
 for left,right in [(24,620),(635,1010),(1025,1256)]:d.rounded_rectangle((left,104,right,615),12,fill='#182632',outline='#344758')
 at(d,(42,109),'SIDE VIEW',18,b=True);at(d,(653,109),'ANGLED VIEW',18,b=True)
 panel(d,p,True);panel(d,p,False)
 mode=p['mode'];labels={'Controlled':'CONTROLLED','Running':'MOMENTUM','Tall':'HIGH OBSTACLE'};at(d,(1040,129),labels[mode],21,'#ffffff',True)
 t=p['t'];at(d,(1040,170),f'{p["seconds"]:.2f} s',22);at(d,(1040,202),'HALF SPEED' if slow else 'REAL TIME',16,'#a9d8ed',True)
 seq=([(.23,'Hand plant'),(.36,'Foothold'),(.58,'Top cap step'),(.84,'Landing')] if mode=='Tall' else [(.24 if mode=='Controlled' else .26,'Hand plant'),(.34,'Push-off'),(.55,'Legs swing over'),(.76,'Landing')])
 for j,(v,label) in enumerate(seq):
  yy=240+j*60;c='#63e2ad' if t>=v else '#8496a4';dot(d,1048,yy+10,7,c);at(d,(1064,yy),label,17,c,t>=v)
 at(d,(1040,505),f'Fixture: {p["H"]:.2f} m',17)
 at(d,(1040,544),'Contact markers:',16)
 at(d,(1040,570),str(sum(v!='none' for v in p['contacts'].values())),22,'#63e2ad',True)
 at(d,(28,638),'Green = obstacle contact   •   Amber = moving limb   •   Blue = supported boot',19)
 at(d,(28,675),'Centerline and marker checks only. Mesh collision, weight, grip, locomotion and photorealism remain open.',16)
 return im
out='/mnt/data/DEAD-SIGNAL-Jack-Fence-Traversal-v17.mp4';p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','25','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
for mode in ('Controlled','Running'):
 seq=[f for f in data if f['mode']==mode]
 for slow in (False,True):
  for i,f in enumerate(seq):
   im=frame(f,slow)
   for _ in range(2 if slow else 1):p.stdin.write(im.tobytes())
   if not slow and i in [round(len(seq)*.34),round(len(seq)*.48),round(len(seq)*.55),round(len(seq)*.76)]:im.save(root/f'preview-{mode}-{i}.png')
  for _ in range(12):p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
