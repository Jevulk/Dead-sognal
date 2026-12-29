from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon, Circle
import matplotlib.patheffects as pe
OUT=Path(__file__).with_name('hawthorne-dam-floorplan-r3.png')
BG='#101820'; PANEL='#17232d'; LINE='#9aaab4'; W='#f1f5f7'; MUT='#aebec9'; WATER='#21475d'; LAND='#344d43'; CYAN='#4fd2f2'; AMBER='#f4bb65'; RED='#f67870'; GREEN='#87d3a0'
fig=plt.figure(figsize=(14,14),facecolor=BG,dpi=145)
gs=fig.add_gridspec(3,1,top=.855,bottom=.085,left=.04,right=.96,hspace=.25,height_ratios=[.86,1.15,.76])
ax=fig.add_subplot(gs[0]); bx=fig.add_subplot(gs[1]); cx=fig.add_subplot(gs[2])
def setax(a,x,y):
 a.set_xlim(*x);a.set_ylim(*y);a.set_aspect('equal');a.axis('off');a.set_facecolor(PANEL)
def rect(a,x,y,w,h,fill=PANEL,edge=LINE,lw=1.5):
 a.add_patch(Rectangle((x,y),w,h,facecolor=fill,edgecolor=edge,lw=lw,zorder=2))
def tx(a,x,y,s,c=W,sz=10,ha='center',v='center',bold=False):
 a.text(x,y,s,color=c,fontsize=sz,ha=ha,va=v,weight='bold' if bold else 'normal',zorder=8)
def path(a,pts,col,ls='-',lw=2.7):
 for p,q in zip(pts,pts[1:]):
  a.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=14,linewidth=lw,color=col,linestyle=ls,zorder=6,shrinkA=1,shrinkB=1))
def tag(a,x,y,s,col=LINE):
 a.text(x,y,s,color=BG,fontsize=8.4,weight='bold',ha='center',va='center',zorder=10,bbox=dict(boxstyle='round,pad=.23',fc=col,ec=BG,lw=.8))
def door(a,x,y,s,axis='v',col=CYAN):
 if axis=='v':a.plot([x,x],[y-1.35,y+1.35],color=PANEL,lw=7,zorder=5);a.plot([x,x],[y-1.1,y+1.1],color=col,lw=2.6,zorder=6)
 else:a.plot([x-1.35,x+1.35],[y,y],color=PANEL,lw=7,zorder=5);a.plot([x-1.1,x+1.1],[y,y],color=col,lw=2.6,zorder=6)
 tag(a,x+(2.2 if axis=='v' else 0),y+(0 if axis=='v' else 2.4),s,col)
setax(ax,(0,140),(0,47))
ax.add_patch(Rectangle((0,0),140,47,fc=LAND,ec='none',zorder=0))
ax.add_patch(Polygon([(44,47),(112,47),(101,31),(89,23),(80,0),(62,0),(66,16),(47,30)],closed=True,fc=WATER,ec='none',zorder=1))
tx(ax,73,40,'UPSTREAM RESERVOIR',MUT,11,bold=True);tx(ax,71,5,'DOWNSTREAM\nRIVER',MUT,9)
# Roads and existing crest crossing, diagram not geographic
ax.plot([0,17,27,46],[22,22,25,25],color='#75848a',lw=10,solid_capstyle='butt',zorder=1)
ax.plot([94,110,123,140],[25,25,31,31],color='#75848a',lw=10,solid_capstyle='butt',zorder=1)
rect(ax,46,21.5,48,7.0,'#82919a','#d5dee4')
rect(ax,46,16.5,48,4.4,'#52646f',LINE,.8)
tx(ax,70,27.4,'DAM CREST',BG,9,bold=True);tx(ax,70,18.7,'FLOWING WATER BELOW',W,8)
rect(ax,24,28,19,10,'#293e48',LINE);tx(ax,33.5,33,'B · WALTER\nWORKSHOP',W,10,bold=True)
rect(ax,34,21,5,7,'#293e48',LINE,.8);rect(ax,23,10,21,11,'#293e48',LINE);tx(ax,33.5,15.5,'P · POWERHOUSE\nENCOUNTER',W,10,bold=True)
rect(ax,98,12,20,10,'#4b4435',AMBER);tx(ax,108,17,'D · OLD RELAY\nBENT MAST / SOOT',W,9,bold=True)
tag(ax,8,25,'E1');tx(ax,8,17,'NEAR-BANK\nROAD ACCESS',W,8)
tag(ax,43,25,'E3');tag(ax,95,25,'E5');tag(ax,132,34,'E6')
tx(ax,126,40,'FAR-BANK\nAPPROACH',W,9)
# Watcher icon near landing
ax.add_patch(Circle((49.8,26.6),1.5,fc='#e6e4d6',ec=BG,zorder=11));ax.text(49.8,26.6,'W',color=BG,fontsize=8,weight='bold',ha='center',va='center',zorder=12);ax.plot([50,52,52],[28.2,33,36],color=W,lw=1.1,zorder=6);tx(ax,54,35,'WATCHER ON ROAD\nWARNING / LOSS',W,8,ha='left')
path(ax,[(3,22),(17,22),(23,25)],CYAN)
path(ax,[(36,25),(46,25),(94,25),(106,22)],CYAN,'--')
path(ax,[(137,31),(112,25.7),(95,26.5),(55,26.5),(48,24),(43,19)],RED,lw=2.5)
tx(ax,111,35.8,'3 SENTINELS + 1 OBSERVER',RED,8.5,bold=True)
tx(ax,20,42,'A / E · SUPPLY WORKER / FAREWELL',W,10,bold=True)
tx(ax,20,7,'E4 · SAFE RETURN TO ROAD',GREEN,8,bold=True)
tx(ax,101,6,'FAR-BANK RECEIVING WORKER\n(SHELTERED IN RELAY)',W,8)
tx(ax,0,48.5,'01  SITE FLOW  /  RELATIVE BANKS ONLY',W,12,ha='left',bold=True)
# Near-bank building floor plan
setax(bx,(0,140),(0,66))
bx.add_patch(Rectangle((0,0),140,66,fc=PANEL,ec='none',zorder=0))
# exterior
rect(bx,0,13,28,39,'#34443e',LAND);tx(bx,12,46,'NEAR-BANK\nFORECOURT',W,10,bold=True)
rect(bx,115,13,25,39,'#34443e',LAND);tx(bx,128,46,'CREST\nLANDING',W,10,bold=True)
# building: workshops left, central passage, powerhouse right
rect(bx,28,13,87,39,'#75818b','#c5d1d8',2.0)
rect(bx,29,14,27,16,'#2f4e42',GREEN);tx(bx,42.5,27,'SAFE ROOM',W,11,bold=True);tx(bx,42.5,17.8,'Walter, boy +\nworker A',GREEN,9)
rect(bx,29,31,27,20,'#253746',LINE);tx(bx,42.5,44,'WORKSHOP',W,11,bold=True);rect(bx,33,33.6,18,4.4,'#697782',LINE,.8);tx(bx,42,35.8,'SUPERVISED BENCH',BG,7.3,bold=True)
rect(bx,57,14,15,37,'#40515e',LINE);tx(bx,64.5,43,'SERVICE\nHALL',W,9,bold=True)
rect(bx,73,14,41,37,'#33434c',LINE);tx(bx,93.5,44,'POWERHOUSE',W,12,bold=True)
tx(bx,93.5,39,'Playable encounter space',MUT,9)
# nonfunctional set dressing islands
for x in (80,96):
 rect(bx,x,19,11,12,'#68747a',LINE,1);tx(bx,x+5.5,25,'SET\nPIECE',BG,8,bold=True)
# Entry / exit points: fresh openings between actual rectangles and exterior
door(bx,28,43,'E1');door(bx,56.5,39,'I1');door(bx,56.5,23,'E2',col=GREEN)
door(bx,28,21,'E4',col=GREEN);door(bx,72.5,34,'I2');door(bx,115,34,'E3',col=RED)
path(bx,[(5,43),(27,43),(33,43)],CYAN)
path(bx,[(42,40),(56,39),(64,39),(64,23),(56,23),(44,23)],GREEN,lw=2.6)
path(bx,[(38,21),(28,21),(5,21)],GREEN,'--',2.2)
path(bx,[(137,34),(115,34),(105,34)],RED,lw=2.8)
path(bx,[(65,34),(73,34),(90,34)],CYAN,lw=2.6)
tx(bx,12,34,'Jack + supply\nworker A',CYAN,9);tx(bx,126.5,27,'Sentinels enter\nfrom road',RED,9)
tx(bx,42.5,9,'E4 · secondary personnel egress (proposed)',GREEN,9)
tx(bx,93.5,9,'After safe confirmation: exit E3 → crest → E5',CYAN,9)
tx(bx,0,67.5,'02  NEAR-BANK WORKSHOP + POWERHOUSE  /  PROPOSED PLAYABLE INTERIOR',W,12,ha='left',bold=True)
# Far-bank relay interior: fictional room adjacency, no actual dam-control interfaces.
setax(cx,(0,140),(0,43))
cx.add_patch(Rectangle((0,0),140,43,fc=PANEL,ec='none',zorder=0))
rect(cx,0,8,30,26,'#34443e',LAND);tx(cx,15,27,'E5 · CREST\nAPPROACH',W,10,bold=True)
rect(cx,110,8,30,26,'#34443e',LAND);tx(cx,125,27,'FAR-BANK\nSERVICE AREA',W,10,bold=True)
rect(cx,30,8,80,26,'#697780',LINE,1.8)
rect(cx,31,9,22,24,'#384650',LINE);tx(cx,42,26,'ENTRY /\nINSPECTION',W,10,bold=True);tx(cx,42,15,'Soot / old damage',AMBER,8)
rect(cx,54,9,36,24,'#273945',LINE);tx(cx,72,27,'COMMUNICATIONS',W,10,bold=True);rect(cx,59,12,26,6,'#696f71',AMBER);tx(cx,72,15,'Fictional paired terminal',BG,8,bold=True)
rect(cx,91,9,18,24,'#3b474d',LINE);tx(cx,100,26,'SERVICE\nVESTIBULE',W,9,bold=True);tx(cx,100,13,'Worker B\nwaits here',GREEN,7.2)
door(cx,30,21,'E7');door(cx,53.5,21,'I3');door(cx,90.5,21,'I4');door(cx,110,21,'E8',col=GREEN)
path(cx,[(7,21),(30,21),(53,21),(72,21)],CYAN)
path(cx,[(73,21),(90,21),(110,21),(132,21)],GREEN,'--',2.2)
tx(cx,70,3,'E7 entry  •  E8 candidate secondary egress; return via verified crest route  •  no operational water controls',MUT,9)
tx(cx,0,44.5,'03  OPPOSITE-BANK RELAY  /  ORIGINAL DAMAGE + PLAYER PUZZLE',W,12,ha='left',bold=True)
# headers, legend, note
fig.text(.04,.961,'HAWTHORNE DAM',fontsize=29,weight='bold',color=W,ha='left')
fig.text(.04,.927,'MISSION 19  /  BOTH BANKS   •   SUMMER 2048   •   LEVEL DESIGN R3',fontsize=12,color=AMBER,weight='bold')
fig.text(.04,.898,'PROPOSED GAME FLOOR PLAN — not an engineering drawing, not a calibrated atlas map',fontsize=10,color=MUT)
for x,c,line in [(0.04,CYAN,'Jack / repair path'),(.29,GREEN,'Protected / secondary egress'),(.56,RED,'Authored attacker direction'),(.82,AMBER,'Damaged relay')]:
 fig.text(x,.066,'●',color=c,fontsize=14,va='center');fig.text(x+.018,.066,line,color=W,fontsize=9,va='center')
fig.text(.04,.038,'E1 near-bank entrance  •  E2 safe-room door  •  E3 crest/powerhouse access  •  E4 secondary exit  •  E5 far-bank crest exit  •  E6 far-bank road  •  E7 relay entry  •  E8 relay exit',color=MUT,fontsize=8.5)
fig.text(.04,.018,'Source: approved atlas artwork and Story Lock B142. Relative bank layout, selected roster and doors require graybox / asset validation.',color=MUT,fontsize=8.5)
fig.savefig(OUT,facecolor=BG,dpi=145)
print(OUT)
