from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,math,subprocess
root=Path(__file__).resolve().parent
data=json.loads((root/'saved-preview.json').read_text())
w,h=960,540
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(size,b=False):return ImageFont.truetype(bold if b else font,size)
def at(d,xy,t,size=15,c='#c8d2dc',b=False):d.text(xy,t,fill=c,font=F(size,b))
def circle(d,x,y,r,fill,outline=None):d.ellipse((x-r,y-r,x+r,y+r),fill=fill,outline=outline,width=2)
def view(d,p,side=False):
 cx=548 if side else 190; floor=462; s=148
 def proj(v):return (cx+(v[1] if side else v[0])*s,floor-v[2]*s)
 def line(a,b,c,ww):d.line([proj(a),proj(b)],fill=c,width=ww)
 for x in [-.34,.34]:line((x,.36,.08),(x,.36,2.38),'#647789',8)
 for n in range(8):line((-.34,.36,.17+.3*n),(.34,.36,.17+.3*n),'#718493',6)
 line((-.46 if not side else 0,-.08,0),(.46 if not side else 0,.62,0),'#344758',2)
 for k,(a,b) in p['bones'].items():
  col='#f0c28a' if k.endswith('.R') else '#9ddbec' if k.endswith('.L') else '#c8d2dc'
  line(a,b,col,8);x,y=proj(a);circle(d,x,y,4,'#142433',col)
 for k,marker in p['markers'].items():
  c='#69deb2' if p['contacts'][k] else '#f2ba71';x,y=proj(marker);circle(d,x,y,7,c,'#18312c')
  if k.startswith('foot'):
   # sole pad schematic: marker corresponds underside, exactly atop rung when planted.
   a=marker.copy();b=marker.copy(); a[1]-=.105;b[1]+=.105
   if not side:a[0]-=.055;b[0]+=.055
   line(a,b,c,5)
 if not side:d.line((cx,75,cx,462),fill='#425969',width=1)
 at(d,(cx-83,66),'SIDE CONTACT VIEW' if side else 'CENTERED REAR VIEW',15,b=True)
def render(p,i):
 im=Image.new('RGB',(w,h),'#101923');d=ImageDraw.Draw(im)
 at(d,(22,15),'DEAD SIGNAL  /  LADDER CONTACT V12',22,'#ffffff',True)
 at(d,(22,43),'Saved-rig diagnostic • one-rung cycle • not final character art',14)
 d.rounded_rectangle((20,89,357,480),radius=10,fill='#182632',outline='#344758')
 d.rounded_rectangle((372,89,695,480),radius=10,fill='#182632',outline='#344758')
 view(d,p);view(d,p,True)
 # Marker cross-section for each hand: show circular rung and wrap points from actual marker model.
 at(d,(712,94),'HAND WRAP',15,'#ffffff',True);at(d,(712,113),'Cross-section, rigid proxy',12)
 for j,k in enumerate(['hand_L','hand_R']):
  cy=182+j*119;cx=816;row=p['limbs'][k];m=row['marker'];pl=p['contacts'][k];c='#69deb2' if pl else '#f2ba71'
  at(d,(712,cy-43),'LEFT' if j==0 else 'RIGHT',12,c,True)
  circle(d,cx,cy,15,'#647789','#b2c4d0')
  points=[]
  for a in row['wrap']:
   points.append((cx+(a[1]+p['markers'][k][1]-m[1]-.36)*550,cy-(a[2]+p['markers'][k][2]-m[2]-row['rung_z'])*550))
  d.line(points,fill=c,width=4)
  for x,y in points:circle(d,x,y,3,c)
  at(d,(712,cy+48),'CONTACT' if pl else 'TRANSFERRING',12,c,True)
 n=sum(p['contacts'].values());at(d,(712,399),f'{n}/4 SUPPORT POINTS',15,'#69deb2',True)
 at(d,(712,423),'Green = planted marker',12);at(d,(712,444),'Amber = limb transfer',12)
 at(d,(22,496),'L / R limb markers   •   boot sole on rung top   •   grip points around rung',14)
 at(d,(22,517),'No skin, real fingers, collision or load simulation. Mount/dismount remains open.',12)
 return im
output=Path('/mnt/data/DEAD-SIGNAL-Jack-Ladder-Contact-Diagnostic-v12.mp4')
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','24','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',str(output)],stdin=subprocess.PIPE)
for i,f in enumerate(data):
 im=render(f,i);p.stdin.write(im.tobytes())
 if i==42:im.save(root/'diagnostic-mid.png')
p.stdin.close();assert p.wait()==0
