"""Independent 0.25 m route and clearance test over canonical geometry plus candidate footprints."""
from pathlib import Path
from collections import deque
import json,math
p=Path(__file__).parent;g=json.loads((p.parent/'m19-physical/geometry.json').read_text());c=json.loads((p/'candidate.json').read_text());res=.25;radius=g['player']['radius']
rects=[q['rect'] for q in g['rooms']];walls=g['walls'];obstacles=g['collision_rects']+[{'rect':x['rect']} for x in c['footprints']]
pr=next(q['rect'] for q in g['rooms'] if q['id']==c['room'])
for f in c['footprints']:
 a,b,d,e=f['rect'];assert pr[0]<a<d<pr[2] and pr[1]<b<e<pr[3]
 assert all(not(a-radius<=x<=d+radius and b-radius<=y<=e+radius) for x,y in c['required_locations'].values())
def test(x,y):
 if not all(any(a<=x+dx<=d and b<=y+dy<=e for a,b,d,e in rects) for dx,dy in [(0,0),(radius,0),(-radius,0),(0,radius),(0,-radius)]):return False
 if any(math.hypot(max(a-x,0,x-d),max(b-y,0,y-e))<radius for a,b,d,e in [o['rect'] for o in obstacles]):return False
 return not any(math.hypot((x if w['axis']=='x' else y)-w['fixed'],max(w['lo']-(y if w['axis']=='x' else x),0,(y if w['axis']=='x' else x)-w['hi']))<radius+.08 for w in walls)
def key(x,y):return round(x/res),round(y/res)
def run():
 start=key(*g['anchors']['worker_A']);q=deque([start]);seen={start}
 while q:
  x,y=q.popleft()
  for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
   n=(x+dx,y+dy)
   if n not in seen and test(n[0]*res,n[1]*res):seen.add(n);q.append(n)
 anchors={**g['anchors'],**{'token_'+x['id']:x['xy'] for x in g['props']},**{'candidate_'+k:v for k,v in c['required_locations'].items()}}
 checks={}
 for name,xy in anchors.items():
  x,y=key(*xy);checks[name]=any((x+i,y+j) in seen for i in range(-2,3) for j in range(-2,3))
 assert all(checks.values()),checks
 return {'reachable_samples':len(seen),'sample_spacing_m':res,'player_radius_m':radius,'reachable_checks':checks,'checked_anchors':len(checks),'limits':'candidate floor footprints only; not full mesh/character collision, sightline or combat-cover acceptance'}
out=run();(p/'navigation-audit.json').write_text(json.dumps(out,indent=2)+'\n');print(out['reachable_samples'],out['checked_anchors'])
