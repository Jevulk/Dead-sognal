"""Low-res silent video of evaluated Blender keyframes, not a realistic Jack representation."""
import sys,subprocess,json,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
out=Path(sys.argv[1]);dest=Path(sys.argv[2]);data=json.loads((out/'preview-joints.json').read_text())
font=ImageFont.truetype('DejaVuSans.ttf',18);label=ImageFont.truetype('DejaVuSans.ttf',14);small=ImageFont.truetype('DejaVuSans.ttf',11)
p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','640x360','-framerate','24','-i','-','-c:v','libx264','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
names=['Sit_Down','Sit_Thighs_Rest','Sit_Face_Cover_Enter','Sit_Face_Cover_Hold','Sit_Face_Cover_Release','Sit_Stand','Shoulder_Rest_Enter','Shoulder_Rest_Idle','Shoulder_Right_Idle']
labels=['SIT DOWN','REST / ELBOWS ON KNEES • HANDS ON THIGHS','RAISE HANDS / KEEP ELBOWS SUPPORTED','EXHAUSTION / HANDS OVER FACE','LOWER HANDS','STAND UP','CROSS LEGS / REST ON ONE SHOULDER','RELAXED LEFT SHOULDER REST','MIRRORED RIGHT SHOULDER REST']
for n,title in zip(names,labels):
 frames=data[n]
 if n.endswith(('Idle','Hold','Rest')) and len(frames)>67:frames=frames[:67]
 seated=n.startswith('Sit');scale=150
 for f in frames+[frames[-1]]*3:
  im=Image.new('RGB',(640,360),'#101921');d=ImageDraw.Draw(im)
  d.text((16,10),'DEAD SIGNAL  /  REST & EMOTIONAL PERFORMANCE',font=font,fill='#e8eff2')
  d.text((16,37),title,font=label,fill='#b1cfda')
  d.text((16,339),'Evaluated Blender joints • illustrative support surfaces • not final Jack',font=small,fill='#acbec6')
  def P(q):
   x,y,z=q
   return (315+scale*((.30*x+.93*y) if seated else (.98*x+.24*y)),314-scale*z+(19*x-8*y if seated else -12*y))
  def line(a,b,color='#566d78',width=3):d.line([P(a),P(b)],fill=color,width=width)
  def poly(vs,fill,outline='#728b97'):d.polygon([P(v) for v in vs],fill=fill,outline=outline)
  for y in (-.6,0,.6):line((-.85,y,0),(.85,y,0),'#34434c',1)
  for x in (-.65,0,.65):line((x,-.6,0),(x,.6,0),'#34434c',1)
  if seated:
   h=f['seat_height'];poly([(-.45,-.535,h),(.45,-.535,h),(.45,-.025,h),(-.45,-.025,h)],'#49616a')
   poly([(-.45,-.025,h),(.45,-.025,h),(.45,-.025,0),(-.45,-.025,0)],'#2a3c45')
   poly([(-.45,-.535,h),(-.45,-.025,h),(-.45,-.025,0),(-.45,-.535,0)],'#354a53')
  else:
   x=.50 if 'Right' in n else -.50;poly([(x,-.6,0),(x,.6,0),(x,.6,1.65),(x,-.6,1.65)],'#2a3c45')
   for z in (.4,.8,1.2):line((x,-.6,z),(x,.6,z),'#425a63',1)
  bones=f['bones']
  # A broad torso and rounded head marker, limbs remain visible as a diagnostic.
  for bone,(a,b) in sorted(bones.items(),key=lambda item:item[0].endswith('.R')):
   A,B=P(a),P(b);color='#9bc3cf' if bone.endswith('.R') else '#d3e4e7';width=13 if bone in ('spine','chest') else 8 if 'thigh' in bone else 6
   d.line((A,B),fill=color,width=width);d.ellipse((A[0]-3,A[1]-3,A[0]+3,A[1]+3),fill='#dda759')
  a,b=bones['head'];center=[(x+y)/2 for x,y in zip(a,b)];h=P(center);d.ellipse((h[0]-13,h[1]-15,h[0]+13,h[1]+15),outline='#d3e4e7',width=3)
  for k,on in f['contacts'].items():
   if not on:continue
   q,side=k.split('_');point=bones[{'foot':'shin','elbow':'upper_arm','shoulder':'upper_arm'}[q]+'.'+side][0 if q=='shoulder' else 1];a,b=P(point);d.ellipse((a-6,b-6,a+6,b+6),outline='#7ee2a9',width=2)
  d.text((16,316),'Green: supported joint marker',font=small,fill='#7ee2a9')
  p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
