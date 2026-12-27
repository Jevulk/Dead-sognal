"""Low-cost diagnostic preview from saved Blender evaluated joint samples."""
import json,sys,subprocess,math
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
out=Path(sys.argv[1]);dest=Path(sys.argv[2]);data=json.loads((out/'preview-joints.json').read_text())
font=ImageFont.truetype('DejaVuSans.ttf',19);small=ImageFont.truetype('DejaVuSans.ttf',12)
p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','640x360','-framerate','24','-i','-','-c:v','libx264','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
for name,frames in data.items():
 for f in frames+[frames[-1]]*9:
  im=Image.new('RGB',(640,360),'#151b23');d=ImageDraw.Draw(im)
  d.text((18,12),'DEAD SIGNAL  /  MOTION DIAGNOSTIC',font=font,fill='#eef2f4');d.text((18,40),name.replace('_',' ').upper(),font=small,fill='#afc4d0')
  d.text((18,337),'Evaluated Blender rig • geometric proxy, not final Jack',font=small,fill='#b7c5ce')
  def proj(v):x,y,z=v;return (252+95*y+45*x,306-120*z+18*x)
  d.line((30,306,610,306),fill='#65717a',width=2)
  if name=='Mantle_Up':
   a=proj((0,.06,.55));b=proj((0,1.12,0));d.rectangle((a[0],a[1],b[0],b[1]),fill='#394b52',outline='#8ba0a5')
  for bone,(a,b) in sorted(f.items(),key=lambda it:it[0].endswith('.R')):
   color='#8cd0de' if bone.endswith('.R') else '#c1d6da'
   A,B=proj(a),proj(b);d.line((A,B),fill=color,width=7 if bone in ('spine','chest') else 5)
   d.ellipse((A[0]-3,A[1]-3,A[0]+3,A[1]+3),fill='#d5a45d')
  a,b=f['head'];h=proj([(x+y)/2 for x,y in zip(a,b)]);d.ellipse((h[0]-11,h[1]-13,h[0]+11,h[1]+13),outline='#c1d6da',width=3)
  if name in ('Rifle_Raise','Pistol_Raise'):
   a,b=f['hand.R'];A,B=proj(a),proj(b);dx,dy=B[0]-A[0],B[1]-A[1];l=math.hypot(dx,dy) or 1;length=48 if name=='Rifle_Raise' else 20;d.line((B,(B[0]+dx/l*length,B[1]+dy/l*length)),fill='#ca9d64',width=5)
  p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
# facial review sheet produced solely from diagnostic render stills, not a likeness concept.
names=['Neutral','Fear','Grief','Joy','Anger','Relief','Concealed_Mixed']
sheet=Image.new('RGB',(960,440),'#151b23');d=ImageDraw.Draw(sheet);d.text((12,10),'FACIAL CONTROL STUDY  /  PROXY ONLY — NOT JACK LIKENESS',font=font,fill='white')
for i,name in enumerate(names):
 x=(i%4)*240;y=42+i//4*195
 im=Image.open(out/('Face_'+name+'.png')).convert('RGB');im.thumbnail((238,160));sheet.paste(im,(x+(240-im.width)//2,y));d.text((x+12,y+143),name.replace('_',' '),font=small,fill='white')
sheet.save(out/'facial-control-review.png')
