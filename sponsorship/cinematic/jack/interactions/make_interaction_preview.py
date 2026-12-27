"""Silent 640x360 diagnostic animation from evaluated Blender pose samples."""
import json,sys,math,subprocess
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
out=Path(sys.argv[1]);dest=Path(sys.argv[2]);data=json.loads((out/'preview-joints.json').read_text())
font=ImageFont.truetype('DejaVuSans.ttf',18);small=ImageFont.truetype('DejaVuSans.ttf',12)
p=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','640x360','-framerate','24','-i','-','-c:v','libx264','-crf','22','-pix_fmt','yuv420p','-movflags','+faststart',str(dest)],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
names=['Fence_Lean_Enter','Fence_Lean_Idle','Wall_Lean_Enter','Wall_Lean_Idle','Car_Enter','Truck_Enter','Ladder_Ascend','Ladder_Descend']
labels={'Fence_Lean_Enter':'FENCE / APPROACH & REST FOOT','Fence_Lean_Idle':'FENCE / RELAXED HOLD','Wall_Lean_Enter':'WALL / APPROACH & LEAN','Wall_Lean_Idle':'WALL / RELAXED HOLD','Car_Enter':'CAR / STEP IN & SIT','Truck_Enter':'TRUCK / ELEVATED ENTRY','Ladder_Ascend':'LADDER / ASCEND ONE RUNG CYCLE','Ladder_Descend':'LADDER / DESCEND ONE RUNG CYCLE'}
for n in names:
 frames=data[n];scale=96 if n.startswith('Ladder') else 133
 for f in frames+[frames[-1]]*6:
  im=Image.new('RGB',(640,360),'#151b23');d=ImageDraw.Draw(im)
  d.text((18,12),'DEAD SIGNAL  /  ENVIRONMENT INTERACTIONS',font=font,fill='#eef2f4');d.text((18,39),labels[n],font=small,fill='#afc4d0')
  d.text((18,337),'Evaluated joint motion • proxy geometry • not approved Jack likeness',font=small,fill='#b7c5ce')
  def P(v):
   x,y,z=v;return (275+scale*(.80*y+.68*x),308-scale*z+20*x-8*y)
  def line(a,b,color='#667f89',width=4):d.line((P(a),P(b)),fill=color,width=width)
  def poly(vs,fill='#2e414a',outline='#6e848c'):d.polygon([P(v) for v in vs],fill=fill,outline=outline)
  for y in (-.6,0,.6,1.2):line((-.9,y,0),(.9,y,0),'#344049',1)
  for x in (-.7,0,.7):line((x,-.6,0),(x,1.2,0),'#344049',1)
  if n.startswith('Fence'):
   for x in (-.58,.58):line((x,.45,0),(x,.45,1.08),width=7)
   line((-.58,.45,1.08),(.58,.45,1.08),width=9);line((-.58,.39,.18),(.58,.39,.18),width=7)
   for x in (-.3,0,.3):line((x,.45,.18),(x,.45,1.08),'#46616b',2)
  elif n.startswith('Wall'):
   poly([(-.72,-.26,0),(.72,-.26,0),(.72,-.26,1.9),(-.72,-.26,1.9)],'#29363e')
   for z in (.4,.8,1.2,1.6):line((-.72,-.26,z),(.72,-.26,z),'#3c515a',1)
  elif n.startswith(('Car','Truck')):
   floor=.42 if n.startswith('Truck') else .16;seat=floor+.40
   poly([(-.46,.21,floor),(.68,.21,floor),(.68,1.0,floor),(-.46,1.0,floor)])
   poly([(-.30,.48,seat),(.18,.48,seat),(.18,.89,seat),(-.30,.89,seat)],'#536772')
   poly([(-.30,.48,seat),(-.30,.89,seat),(-.30,.89,seat+.50),(-.30,.48,seat+.50)],'#3c515a')
   for x in (-.44,.63):line((x,.21,floor),(x,.21,1.47+floor*.4),width=7)
   line((-.44,.21,1.47+floor*.4),(.63,.21,1.47+floor*.4),width=7)
   d.text((430,82),'OPEN CAB / SEAT',font=small,fill='#93aab3')
  else:
   for x in (-.34,.34):line((x,.36,.04),(x,.36,2.40),width=7)
   for i in range(8):z=.17+.30*i;line((-.34,.36,z),(.34,.36,z),width=5)
  bones=f['bones']
  for bone,(a,b) in sorted(bones.items(),key=lambda it:it[0].endswith('.R')):
   color='#8cd0de' if bone.endswith('.R') else '#d0dfe1';A,B=P(a),P(b)
   d.line((A,B),fill=color,width=9 if bone in ('spine','chest') else 6);d.ellipse((A[0]-3,A[1]-3,A[0]+3,A[1]+3),fill='#d5a45d')
  a,b=bones['head'];h=P([(x+y)/2 for x,y in zip(a,b)]);d.ellipse((h[0]-12,h[1]-15,h[0]+12,h[1]+15),outline='#d0dfe1',width=3)
  for k,on in f['contacts'].items():
   if on:
    part,side=k.split('_');A=P(bones[('shin' if part=='foot' else 'forearm')+'.'+side][1]);d.ellipse((A[0]-5,A[1]-5,A[0]+5,A[1]+5),outline='#85dba4',width=2)
  d.text((18,313),'Green: planted/contact target',font=small,fill='#85dba4');p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
