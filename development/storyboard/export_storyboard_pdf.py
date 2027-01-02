"""Printable pitch/review derivative generated from the same storyboard JSON."""
import json,sys,html,subprocess,tempfile
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'campaign_storyboard.json').read_text())
CS=D['cards'];MK=D['marketPositioning']
for n,f in [('DS','LiberationSans-Regular.ttf'),('DSB','LiberationSans-Bold.ttf'),('DSI','LiberationSans-Italic.ttf')]:
 pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/liberation/'+f))
pdfmetrics.registerFontFamily('DS',normal='DS',bold='DSB',italic='DSI',boldItalic='DSB')
W,H=1008,648;M=28;BG='#151e22';PANEL='#202b30';DARK='#10191d';TXT='#f2f2eb';MUT='#bac5c6';DIM='#a0b0b2';ACC='#e7b66d';LINE='#3b4b50'
outfile=Path(sys.argv[1]);outfile.parent.mkdir(parents=True,exist_ok=True)
tmp=tempfile.TemporaryDirectory();jpegs=Path(tmp.name)
for f in (ROOT/'art').glob('*.webp'):
 subprocess.run(['magick',str(f),'-strip','-quality','91',str(jpegs/(f.stem+'.jpg'))],check=True)
C=canvas.Canvas(str(outfile),pagesize=(W,H),pageCompression=1)
C.setTitle(D['title']);C.setAuthor('DEAD SIGNAL project');C.setSubject('Confidential full-campaign storyboard derived from R50')
def color(s):return HexColor(s)
def rect(x,y,w,h,fill,stroke=None):
 C.setFillColor(color(fill));C.setStrokeColor(color(stroke or fill));C.rect(x,y,w,h,fill=1,stroke=bool(stroke))
def line(x,y,w,col=LINE):
 C.setStrokeColor(color(col));C.setLineWidth(.7);C.line(x,y,x+w,y)
def p(s,x,y,w,size=11.5,leading=None,col=TXT,font='DS',after=0,markup=False):
 st=ParagraphStyle('p',fontName=font,fontSize=size,leading=leading or size*1.28,textColor=color(col),spaceAfter=0)
 s=s if markup else html.escape(str(s))
 flow=Paragraph(s,st);_,h=flow.wrap(w,900);flow.drawOn(C,x,y-h);return y-h-after
def label(s,x,y,w=400):return p(s.upper(),x,y,w,9.2,11,ACC,'DSB',3)
def block(title,body,x,y,w,size=11.2,col=TXT,space=9):
 y=label(title,x,y,w);return p(body,x,y,w,size,size*1.24,col,after=space)
def img(name,x,y,w,h,contain=False,topbias=0.5):
 f=jpegs/(Path(name).stem+'.jpg');r=ImageReader(str(f));iw,ih=r.getSize()
 fac=min(w/iw,h/ih) if contain else max(w/iw,h/ih);nw,nh=iw*fac,ih*fac
 C.saveState();path=C.beginPath();path.rect(x,y,w,h);C.clipPath(path,stroke=0,fill=0);rect(x,y,w,h,DARK)
 # Crop only for layout; bias permits covering upper portrait.
 C.drawImage(r,x+(w-nw)/2,y+(h-nh)*topbias,nw,nh,mask='auto');C.restoreState()
def base(kicker,title,sub=None):
 rect(0,0,W,H,BG);y=H-M; y=p(kicker.upper(),M,y,W-2*M,10.5,13,ACC,'DSB',7);y=p(title,M,y,W-2*M,30,32,TXT,'DSB',8)
 if sub:y=p(sub,M,y,W-2*M,12,15,TXT,after=13)
 return y
def footer(left,right=''):
 line(M,25,W-2*M);p(left,M,18,680,8.5,10,DIM);C.setFillColor(color(DIM));C.setFont('DS',8.5);C.drawRightString(W-M,8,right)
def end():C.showPage()
# Cover
rect(0,0,W,H,'#10191d');rect(0,0,10,H,ACC)
x=M+8;y=H-55
y=p('PRIVATE CAMPAIGN STORYBOARD / R50',x,y,455,12,15,ACC,'DSB',20)
y=p('DEAD',x,y,455,74,74,TXT,'DSB')
y=p('SIGNAL',x,y,455,74,74,ACC,'DSB',25)
y=p(MK['promise'],x,y,425,23,28,TXT,'DSB',20)
y=p(D['premise'],x,y,425,14,19,MUT,after=20)
y=p('21 numbered missions • four unnumbered finale and recovery sequences',x,y,425,12,16,ACC,'DSB',6)
y=p('Single-player, third-person action-adventure • planned 18–24 hours',x,y,425,11.5,15,MUT)
img('m01.webp',515,330,465,275);img('cover-jack.webp',515,54,465,268,topbias=.77)
footer('CONFIDENTIAL • FULL STORY SPOILERS • CONCEPT ART IS NOT FINAL GAMEPLAY','JANUARY 2027 / R50');end()
# Overview
y=base('Campaign orientation','One family. One valley. Nearly seven years.')
x=M;w=470;rx=530;rw=450
y1=block('Player promise',MK['shortPitch'],x,y,w,12.4)
y1=block('Gameplay and world',D['gameplay'],x,y1,w,11.3)
y1=block('Golden Age to containment','In 2042 GENESIS offers real medical benefits; HAVEN protects essential infrastructure. When the Night of Silence fractures the valley, the Ascended appear to offer salvation. Jack gradually uncovers coercive loss of individual choice.',x,y1,w,11.3)
y1=block('Parallel family thread — author only',D['parallelThread'],x,y1,w,10.8)
img('valley.webp',rx,y-181,rw,181)
p('Existing atlas artwork for visual context: no new map, pins or coordinates.',rx,y-189,rw,9,11,MUT)
y2=y-221
p('CANON AND WEATHER',rx,y2,rw,9.5,12,ACC,'DSB')
p('Titles and years follow the locked mission register; editorial phase labels organize review only. Exact weather is deliberately distinguished from the atmosphere in concept imagery. The finale is approved as a sequence, not numbered missions.',rx,y2-17,rw,11,14,MUT)
index_top=min(y1,y2-81)-7
p('CAMPAIGN INDEX',M,index_top,W-2*M,10,12,ACC,'DSB');index_top-=17
for i,c in enumerate(CS):
 col=i%5;row=i//5;cw=(W-2*M)/5;xx=M+col*cw;yy=index_top-29*row
 rect(xx,yy-25,cw-5,25,PANEL);p(f'{c["id"]}  {c["title"]}',xx+6,yy-5,cw-15,9.3,10.3,TXT,'DSB')
assert index_top-29*4-25>30,(index_top,y1)
footer('PRIVATE REVIEW • SOURCE: R50 DEVELOP 60af54642133','CAMPAIGN INDEX');end()
# Pitch sample 6 tiles
y=base('Initial audience pitch / spoiler-controlled shortlist','Why players will want to enter Ashford Valley',MK['shortPitch'])
cw=(W-2*M-20)/3;ch=205
for i,t in enumerate(MK['publicTeaserCards']):
 c=next(z for z in CS if z['id']==t['id']);xx=M+i%3*(cw+10);top=y-i//3*(ch+9)
 rect(xx,top-ch,cw,ch,PANEL)
 img(c['art'],xx,top-137,cw,137)
 q=p(t['headline'],xx+10,top-146,cw-20,13.8,15,TXT,'DSB',4)
 q=p(t['copy'],xx+10,q,cw-20,10.8,12.5,MUT,after=2)
 assert q>=top-ch+4,(t['id'],q,top-ch)
p('Proposed teaser selection only: no public-release approval, no final-gameplay claim. Reserve major reveals for the player.',M,55,W-2*M,10.5,13,ACC,'DSB')
footer('PRIVATE SPONSORSHIP PLANNING • FULL STORY FOLLOWS','SPOILER-CONTROLLED PREVIEW');end()
# Mission and finale cards
for i,c in enumerate(CS):
 rect(0,0,W,H,BG);k=('MISSION %02d'%c['mission']) if c['mission'] else 'FINALE / UNNUMBERED'
 y=p(k+' / '+c['phase'].upper(),M,H-M,W-2*M-155,10,12,ACC,'DSB',5)
 y=p(c['title'],M,y,W-2*M-155,29,31,TXT,'DSB',5)
 y=p(c['hook'],M,y,W-2*M-155,15.6,18,ACC,'DSB',5)
 y=p(c['description'],M,y,W-2*M-4,11.8,14.5,TXT,after=10)
 C.setFont('DSB',23);C.setFillColor(color(ACC));C.drawRightString(W-M,H-M-20,c['year'])
 p(c['season'],W-M-145,H-M-25,145,10.5,12.6,MUT)
 left=395;gap=21;rx=M+left+gap;rw=W-M-rx;top=y
 img(c['art'],M,top-219,left,219,contain=False)
 rect(M,top-219-3,left,3,ACC)
 captop=top-228
 yL=p(c['artType'].upper(),M,captop,left,8.0,10,ACC,'DSB',2)
 yL=p(c['artCaption'],M,yL,left,9.3,11.4,MUT,after=7)
 for lab,txt in [('Location',c['location']),('Characters / factions',c['cast']),('Weather / conditions',c['weather'])]:
  yL=p('<b>'+html.escape(lab.upper())+':</b> '+html.escape(txt),M,yL,left,10.2,12.5,MUT,after=4,markup=True)
 line(M,yL-2,left);yL-=8
 yL=block('Why it matters',c['importance'],M,yL,left,10.8,TXT,0)
 yR=label('Mission objectives / playable beats',rx,top,rw)
 for j,obj in enumerate(c['objectives']):
  C.setFillColor(color(ACC));C.setFont('DSB',10);C.drawString(rx,yR-9,str(j+1)+'.')
  yR=p(obj,rx+17,yR,rw-17,11.1,13.6,TXT,after=3)
 yR-=6
 yR=block('Battle / conflict',c['conflict'],rx,yR,rw,11.1,TXT,8)
 # Highlight evidence in one restrained panel.
 ee=Paragraph(html.escape(c['evidence']),ParagraphStyle('e',fontName='DS',fontSize=11,leading=13.5,textColor=color(TXT)))
 _,eh=ee.wrap(rw-19,900);bh=eh+28
 rect(rx,yR-bh,rw,bh,PANEL);rect(rx,yR-bh,3,bh,ACC)
 q=label('Evidence and knowledge gained',rx+10,yR-7,rw-19);ee.drawOn(C,rx+10,q-eh);yR-=bh+9
 yR=block('Continuity / review boundary',c['review'],rx,yR,rw,10.3,MUT,5)
 yR=p('Source: '+c['sources'],rx,yR,rw,8.8,10.7,DIM)
 # No content is allowed to slip into the transition bar.
 miny=min(yL,yR)
 assert miny>102,(c['id'],'content too tall',miny)
 n=CS[i+1] if i+1<len(CS) else None
 nt=('MISSION %02d — '%n['mission'] if n and n['mission'] else 'UNNUMBERED FINALE — ') + n['title'] if n else 'END OF CAMPAIGN'
 rect(M,35,W-2*M,62,DARK);rect(M,35,3,62,ACC)
 yT=label('Next story card' if n else 'Closing beat',M+12,92,320)
 yT=p(nt,M+12,yT,320,12.3,14,TXT,'DSB',1)
 yT=p(c['nextHook'],M+12,yT,320,10,12,ACC,'DSI')
 q=p(c['transition'],M+345,87,W-2*M-360,11.2,14,MUT)
 assert yT>36 and q>36,(c['id'],'transition too tall',yT,q)
 footer('DEAD SIGNAL / R50 / PRIVATE STORYBOARD',f'{i+1:02d} OF {len(CS)} STORY CARDS');end()
# Evidence ledger
y=base('Continuity audit','Seven evidence stages, one causal chain','Read the clues from Jack’s point of view. The story does not grant the player author-only knowledge before the corresponding evidence.')
ledger=[
('E01','Dispatch diversion / M06–07','Route 12 stub and required paper amendment; optional earlier 20:12 archived Claire voice. Dated annex presence if heard, not live contact or destination.'),
('E02','Signed transfer / M08–09','Claire’s signed handoff and Emma’s handwritten correction; the sibling van is not proof the family boarded.'),
('E03','Receiving and freight / M10–12','Count, institutional corruption and missing records. No confirmed family destination; no personal betrayal until M13.'),
('E04','Six military recordings / M16','Definitive Ascended recognition; Ellis then deploys Nexus. Not Helix location evidence.'),
('E05','Medical transport / M17–20','Operational identity corroborated via Ethan and Refuge communications; investigate forced procedures. E05 does not contain Claire’s video or location.'),
('E06','Captivity recording / M20','Claire conceals it in routine research archive; Emma helps sympathetic Ascended worker send a separate copy via supply network. Automatic playback after ambush; dated survival and marking, not live contact/address.'),
('E07','Evidence-wall deduction / M20','Recorded marking + original M14 freight diagram + M18 survey at home. Match, align, trace unique branch. Only success unlocks one Helix arrival marker and immediate M21.')]
for k,t,v in ledger:
 rect(M,y-55,W-2*M,52,PANEL);p(k,M+12,y-12,55,17,19,ACC,'DSB');p(t,M+70,y-9,240,12,14,TXT,'DSB');p(v,M+320,y-9,W-2*M-335,10.8,13,MUT);y-=57
p('Protected causal distinction: the Ascended attack Jack to stop interference with forced procedures, not to recover a video. Claire’s patient-protection safeguard unknowingly causes the hostile machine’s reversal and permanent failure. Only the M21 debrief explains the cause. Helix is the only lab; Site Zero remains separate.',M,y-7,W-2*M,11.4,14,ACC,'DSB')
footer('R43–R50 • EVIDENCE CHAIN AND REVEAL GATES','CONTINUITY AUDIT');end()
# Marketing benchmarks
y=base('Marketing benchmark / separate sponsorship workstream','Sell the relationship, the mystery and the player fantasy','Three public positioning examples informed this storyboard. These are transferable principles, not designs, characters or assets to copy.')
cw=(W-2*M-20)/3;h=332
for j,b in enumerate(MK['benchmarks']):
 xx=M+j*(cw+10);rect(xx,y-h,cw,h,PANEL)
 q=p(b['name'],xx+12,y-12,cw-24,19,22,ACC,'DSB',12)
 q=block('Audience reception',b['proof'],xx+12,q,cw-24,11,TXT,7)
 q=block('Observed strategy',b['strategy'],xx+12,q,cw-24,11,TXT,7)
 q=block('Applied to DEAD SIGNAL',b['application'],xx+12,q,cw-24,11,TXT,5)
 for label_,url in b['links']:
  q=p('<link href="'+html.escape(url,quote=True)+'" color="'+ACC+'">'+html.escape(label_)+'</link>',xx+12,q,cw-24,9.5,11,MUT,after=2,markup=True)
 assert q>y-h+6,(b['name'],q,y-h)
y-=h+11
y=block('Spoiler control',MK['withhold'],M,y,W-2*M,10.8,MUT,5)
y=p(MK['guardrail'],M,y,W-2*M,10.2,12.5,ACC,'DSB')
assert y>30,y
footer('PUBLISHER / DEVELOPER SOURCES • HISTORICAL SALES METRICS WITH DATED SCOPES','PRIVATE • NO EXTERNAL OUTREACH');end()
C.save()
print('Wrote 30 pages to',outfile)
