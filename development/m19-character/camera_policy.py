"""Metric camera/character clearance against existing fictional dam geometry + candidate R16 footprints."""
import math,json
from pathlib import Path
p=Path(__file__).resolve().parent
g=json.loads((p.parent/'m19-physical/geometry.json').read_text())
r16=json.loads((p.parent/'m19-powerhouse/candidate.json').read_text())
cfg=json.loads((p/'camera.json').read_text())['camera']
rects=[q['rect'] for q in g['rooms']]
walls=g['walls']
obstacles=g['collision_rects']+[{'id':x['id'],'rect':x['rect']} for x in r16['footprints']]
def clear(x,y,r):
 if not all(any(a<=x+dx<=c and b<=y+dy<=d for a,b,c,d in rects) for dx,dy in [(0,0),(r,0),(-r,0),(0,r),(0,-r)]):return False
 if any(math.hypot(max(a-x,0,x-c),max(b-y,0,y-d))<r for a,b,c,d in [o['rect'] for o in obstacles]):return False
 return not any(math.hypot((x if w['axis']=='x' else y)-w['fixed'],max(w['lo']-(y if w['axis']=='x' else x),0,(y if w['axis']=='x' else x)-w['hi']))<r+.08 for w in walls)
def camera(pos,forward):
 # Sample from the character toward the desired over-shoulder point, shortening at obstruction.
 x,y=pos;fx,fy=forward;norm=math.hypot(fx,fy);fx/=norm;fy/=norm
 bx=-fx*cfg['boom_m']-fy*cfg['shoulder_m'];by=-fy*cfg['boom_m']+fx*cfg['shoulder_m']
 length=math.hypot(bx,by);n=math.ceil(length/cfg['step_m']);last=(x,y);distance=0
 for i in range(1,n+1):
  q=(x+bx*i/n,y+by*i/n)
  if not clear(*q,cfg['radius_m']):break
  last=q;distance=length*i/n
 return {'position':[*last,cfg['height_m']],'target':[x,y,cfg['target_height_m']],'boom':distance,'obstructed':distance<length-1e-6,'valid':distance>=cfg['minimum_boom_m'] and clear(*last,cfg['radius_m'])}
