from pathlib import Path
import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.lines import Line2D
root=Path(__file__).parent
d=json.loads((root/'layout.json').read_text())
bg='#111b21'; fg='#e8eef0'; muted='#afc0c8'; cyan='#6bd3e1'; gold='#f4ce85'; green='#97d2a4'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'text.color':fg,'axes.labelcolor':muted,'xtick.color':muted,'ytick.color':muted})
fig=plt.figure(figsize=(13,10),facecolor=bg,dpi=105)
gs=fig.add_gridspec(3,2,height_ratios=[1,1.5,.18],width_ratios=[1.5,1],hspace=.33,wspace=.22,top=.86,bottom=.08,left=.06,right=.96)
a=fig.add_subplot(gs[0,:]);b=fig.add_subplot(gs[1,0]);c=fig.add_subplot(gs[1,1]);foot=fig.add_subplot(gs[2,:])
def axis(ax,xlim,ylim,title):
 ax.set_facecolor('#192a32');ax.set_xlim(*xlim);ax.set_ylim(*ylim);ax.set_aspect('equal');ax.grid(color='#60737b',alpha=.18);ax.set_title(title,loc='left',color=fg,fontweight='bold',pad=10)
 for s in ax.spines.values():s.set_color('#4a5d65')
 ax.set_xlabel('Local metres · not atlas coordinates')
def rooms(ax,show=True):
 for r in d['rooms']:
  x1,y1,x2,y2=r['rect'];ax.add_patch(Rectangle((x1,y1),x2-x1,y2-y1,facecolor=r['color'],edgecolor='#dde6e5',lw=.8,alpha=.87))
  if show and r['id'] in ('A','B','E2','H','P','DE','D','DV','C'):ax.text((x1+x2)/2,(y1+y2)/2,r['id'],ha='center',va='center',color='#132126',fontweight='bold',fontsize=10)
def path(ax,name,color,ls='-'):
 pts=d['candidate_paths'][name];ax.plot(*zip(*pts),color=color,ls=ls,lw=1.5,alpha=.95)
def anchor(ax,name,label,dx,dy,col=gold):
 x,y=d['anchors'][name];ax.scatter(x,y,s=23,color=col,edgecolors='#0f1a20',zorder=6);ax.annotate(label,(x,y),(x+dx,y+dy),color=fg,fontsize=8,arrowprops={'arrowstyle':'-','color':col,'lw':.7},zorder=7)
axis(a,(-70,245),(-39,20),'01  |  Site overview — 200 m crest candidate')
a.add_patch(Rectangle((0,4.5),200,25,facecolor='#28526a',alpha=.6));a.add_patch(Rectangle((0,-45),200,40.5,facecolor='#23404e',alpha=.6))
rooms(a,False);path(a,'bench_to_relay',cyan);path(a,'relay_to_farewell',green,'--')
a.annotate('',(200,10),(0,10),arrowprops={'arrowstyle':'<->','color':gold,'lw':1.4});a.text(100,12,'200 m crest span',ha='center',fontsize=10,color=gold,fontweight='bold')
a.text(-36,12,'NEAR BANK',ha='center',fontweight='bold');a.text(220,12,'FAR BANK',ha='center',fontweight='bold')
a.text(100,-20,'WATER BELOW · 50 m candidate visible height',ha='center',color=muted)
axis(b,(-69,8),(-40,9),'02  |  Near bank — workshop, shelter, powerhouse')
rooms(b);path(b,'arrival_to_bench',cyan);path(b,'bench_to_inspection',cyan);path(b,'protected_withdrawal',green);path(b,'bench_to_relay',cyan)
anchor(b,'inspection_point','Inspection apron',-15,12);anchor(b,'watcher','Watcher',-6,5)
anchor(b,'workshop_bench','Bench / BANK A',-15,-7);anchor(b,'shelter','Protected room',-16,-7,green);anchor(b,'powerhouse','Powerhouse',1,-13)
for k,o in d['opening_candidates'].items():
 x,y=o['at']
 if -69<x<8 and -40<y<9:b.scatter(x,y,s=21,marker='s',color=gold,zorder=9);b.text(x+.6,y+.9,k,fontsize=7,color='#ffffff',zorder=10)
axis(c,(198,242),(-22,9),'03  |  Far bank — relay and receiving worker')
rooms(c);path(c,'bench_to_relay',cyan);anchor(c,'relay_terminal','Wall relay (use position)',-12,-8);anchor(c,'bank_B_plaque','BANK B plaque',-12,8);anchor(c,'worker_B','Receiving worker',7,9,green)
for k,o in d['opening_candidates'].items():
 x,y=o['at']
 if 198<x<242 and -22<y<9:c.scatter(x,y,s=21,marker='s',color=gold,zorder=9);c.text(x+.4,y+.7,k,fontsize=7,color=fg,zorder=10)
foot.axis('off');foot.text(0,.95,'A supply forecourt   B workshop   E2 shelter   H service hall   P powerhouse   DE inspection   D relay   DV vestibule',transform=foot.transAxes,fontsize=10)
foot.text(0,.32,'I5 is a proposed local inspection opening, not approved. E4/E8 egress candidates require physical validation. No real dam controls.',transform=foot.transAxes,fontsize=10,color=muted)
fig.text(.06,.955,'HAWTHORNE DAM  /  LEVEL SCALE STUDY',fontsize=23,weight='bold');fig.text(.06,.916,'M19 BOTH BANKS · SUMMER 2048 · METRIC CANDIDATE · R11 WALL MOUNT',color=gold,fontsize=11,weight='bold')
fig.text(.06,.889,'Not a surveyed structure or new atlas. Existing geographic anchors unchanged.',color=muted,fontsize=10)
fig.savefig(root/'scale-plan.png',facecolor=bg)
