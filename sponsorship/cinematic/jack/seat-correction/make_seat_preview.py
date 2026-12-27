"""Comparison of saved old/new evaluated poses and corrected movement (silent 640x360)."""
import json,sys,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
out=Path(sys.argv[1]);old=json.loads(Path(sys.argv[2]).read_text());new=json.loads((out/'preview-joints.json').read_text());dest=Path(sys.argv[3])
font=ImageFont.truetype('DejaVuSans.ttf',18);med=ImageFont.truetype('DejaVuSans.ttf',13);small=ImageFont.truetype('DejaVuSans.ttf',11)
p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','640x360','-framerate','24','-i','-','-c:v','libx264','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
def canvas(title):
 im=Image.new('RGB',(640,360),'#131b22');d=ImageDraw.Draw(im)
 d.text((15,10),'DEAD SIGNAL  /  SEATED ARM CORRECTION',font=font,fill='#e8eff2');d.text((15,37),title,font=med,fill='#b8d4de')
 d.text((15,337),'Evaluated Blender joints • technical proxy only • not final Jack',font=small,fill='#a6bdc7')
 return im,d
def draw(d,frame,cx,scale,color):
 def P(v):
  x,y,z=v;return (cx+scale*(.88*y+.30*x),308-scale*z+12*x)
 h=frame['seat_height']
 def poly(vs,fill):d.polygon([P(v) for v in vs],fill=fill,outline='#74848c')
 poly([(-.45,-.535,h),(.45,-.535,h),(.45,-.025,h),(-.45,-.025,h)],'#4a606a')
 poly([(-.45,-.025,h),(.45,-.025,h),(.45,-.025,0),(-.45,-.025,0)],'#2c3d45')
 poly([(-.45,-.535,h),(-.45,-.025,h),(-.45,-.025,0),(-.45,-.535,0)],'#354a52')
 d.line((P((-.5,-.7,0)),P((-.5,.8,0))),fill='#4a616b',width=2)
 bones=frame['bones']
 for n,(a,b) in sorted(bones.items(),key=lambda it:it[0].endswith('.R')):
  col=color if n.startswith(('upper_arm','forearm','hand')) else '#9bc5d0' if n.endswith('.R') else '#cfdee2'
  A,B=P(a),P(b);d.line((A,B),fill=col,width=9 if n in ('spine','chest') else 6);d.ellipse((A[0]-3,A[1]-3,A[0]+3,A[1]+3),fill='#d1a45c')
 a,b=bones['head'];x,y=P([(i+j)/2 for i,j in zip(a,b)]);d.ellipse((x-11,y-13,x+11,y+13),outline='#d3e4e7',width=3)
 for k,on in frame['contacts'].items():
  if not on:continue
  tag,side=k.split('_');b={'foot':'shin','elbow':'upper_arm','palm':'hand'}[tag]+'.'+side;A,B=bones[b];pt=[(x+y)/2 for x,y in zip(A,B)] if tag=='palm' else B
  x,y=P(pt);d.ellipse((x-5,y-5,x+5,y+5),outline='#7be2aa',width=2)
im,d=canvas('BEFORE AND AFTER — SAME SEATED SUPPORT')
d.text((35,62),'V3 / BACK-FOLDED FOREARM',font=med,fill='#e6ad82');d.text((343,62),'V4 / NATURAL FORWARD BEND',font=med,fill='#8ee1b3');d.line((320,78,320,325),fill='#3c4d57')
draw(d,old['Sit_Thighs_Rest'][42],146,146,'#e9a57f');draw(d,new['Sit_Thighs_Rest'][42],466,146,'#8ee1b3')
for _ in range(72):p.stdin.write(im.tobytes())
for n,title in [('Sit_Down','SIT DOWN / ARMS MOVE NATURALLY'),('Sit_Thighs_Rest','ELBOWS SUPPORTED / HANDS RELAX FORWARD'),('Sit_Face_Cover_Enter','RAISE HANDS TO FACE'),('Sit_Face_Cover_Hold','FACE COVER / EMOTION OR EXHAUSTION'),('Sit_Face_Cover_Release','LOWER HANDS TO RELAXED POSITION'),('Sit_Palms_On_Thighs','ALTERNATIVE / PALMS ON THIGHS, ELBOWS FREE')]:
 frames=new[n]
 if n.endswith(('Hold','Rest','Thighs')):frames=frames[:48]
 for frame in frames:
  im,d=canvas(title);draw(d,frame,305,158,'#8ee1b3');d.text((15,317),'Green markers: supported joints / palms',font=small,fill='#8ee1b3');p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
