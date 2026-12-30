"""Generate the nonfunctional game geometry from the existing metric candidate and R8 approved props."""
from pathlib import Path
import json
p=Path(__file__).parent
layout=json.loads((p.parent/'m19-scale/layout.json').read_text())
terminal=json.loads((p.parent/'m19-terminal/terminal.json').read_text())
rooms={r['id']:r for r in layout['rooms']}
interior=['B','E2','H','P','DE','D','DV']
walls=[]
for rid in interior:
 r=rooms[rid];x1,y1,x2,y2=r['rect']
 for axis,fixed,lo,hi in [('x',x1,y1,y2),('x',x2,y1,y2),('y',y1,x1,x2),('y',y2,x1,x2)]:
  gaps=[]
  for name,o in layout['opening_candidates'].items():
   if name=='I5' or rid not in o['connects']:continue
   x,y=o['at'];a,b=(x,y) if axis=='x' else (y,x)
   if abs(a-fixed)<1e-8 and lo<b<hi:gaps.append((b-o['clear_width']/2,b+o['clear_width']/2))
  pos=lo
  for a,b in sorted(gaps)+[(hi,hi)]:
   if a>pos:walls.append(dict(room=rid,axis=axis,fixed=fixed,lo=pos,hi=a,height=r['height']))
   pos=max(pos,b)
# Display dimensions are candidate art scale, not real facility engineering.
props=[]
for t in terminal['tokens']:
 r=t['location'];props.append(dict(id=t['id'],room=r['room'],xy=r['xy'],name=r['prop'],height=.88 if t['id']!='D' else 1.1))
design=dict(status='local 3D candidate; no actual dam operational details',rooms=list(rooms.values()),walls=walls,openings={k:v for k,v in layout['opening_candidates'].items() if k!='I5'},props=props,collision_rects=[{'id':'cabinet','rect':[223.62,-9.53,223.92,-8.27]},{'id':'workbench','rect':[220.85,-8.55,221.95,-6.85]}],terminal=terminal,fixture=dict(center=terminal['terminal']['wall_mount']['center'],interaction_stand=terminal['terminal']['xy'],mount=terminal['terminal']['wall_mount'],height=.86,width=1.26,depth=.30,face='west',panel_z=[1.31,1.99],panel_center_z=1.65,slot_diameter=.11,token_diameter=.102,token_thickness=.012),player=dict(radius=.30,eye=1.65),anchors=layout['anchors'])
(p/'geometry.json').write_text(json.dumps(design,indent=2)+'\n')
