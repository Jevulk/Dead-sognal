import json, math
from pathlib import Path
from collections import deque
p=Path(__file__).parent;d=json.loads((p/'geometry.json').read_text())
# Metric navigation clearance: 0.25m sample grid, 0.30m circular player, no real facility claim.
res=.25;r=d['player']['radius'];rooms=d['rooms'];walls=d['walls']
def inside(x,y):return any(a<=x<=c and b<=y<=e for a,b,c,e in [q['rect'] for q in rooms])
def open_at(x,y):
 if not all(inside(x+dx,y+dy) for dx,dy in [(0,0),(r,0),(-r,0),(0,r),(0,-r)]):return False
 for obstacle in d['collision_rects']:
  a,b,c,e=obstacle['rect']
  if math.hypot(max(a-x,0,x-c),max(b-y,0,y-e))<r:return False
 for w in walls:
  a,b=(x,y) if w['axis']=='x' else (y,x)
  if math.hypot(a-w['fixed'], max(w['lo']-b,0,b-w['hi']))<r+.08:return False
 return True
def key(x,y):return(round(x/res),round(y/res))
start=key(*d['anchors']['worker_A']);q=deque([start]);seen={start}
while q:
 x,y=q.popleft()
 for dx,dy in [(1,0),(-1,0),(0,1),(0,-1)]:
  n=(x+dx,y+dy)
  if n not in seen and open_at(n[0]*res,n[1]*res):seen.add(n);q.append(n)
checks={}
for label,xy in {**d['anchors'],**{'token_'+x['id']:x['xy'] for x in d['props']}}.items():
 x,y=key(*xy);checks[label]=any((x+i,y+j) in seen for i in range(-2,3) for j in range(-2,3))
assert all(checks.values()),checks
assert 'I5' not in d['openings']
assert len(d['props'])==9 and len({x['id'] for x in d['props']})==9
f=d['fixture'];assert f['token_diameter']<f['slot_diameter'];assert len(d['terminal']['slots'])==9
assert abs(f['center'][0]+f['depth']/2-f['mount']['wall_inner_x'])<1e-8
assert abs(f['panel_center_z']-d['player']['eye'])<1e-9
cx,cy=f['center'];assert any(w['room']=='D' and w['axis']=='x' and w['fixed']==224 and w['lo']<=cy-f['width']/2 and w['hi']>=cy+f['width']/2 for w in walls)
assert open_at(*f['interaction_stand']);assert not open_at(*f['center'])
assert math.dist(f['interaction_stand'],d['terminal']['terminal']['wall_mount']['plaque_xy'])>2
out=dict(wall_mount_checks=5,navigation_sample_metres=res,player_radius=r,reachable_samples=len(seen),reachable_anchors=checks,token_count=len(d['props']),excluded_candidate_opening='I5',limits='floor/wall and cabinet/workbench collision only; remaining prop and character collision deferred; local metric candidate, no physical gameplay verification')
(p/'validation.json').write_text(json.dumps(out,indent=2)+'\n');print(len(seen),'walkable samples;',len(checks),'anchors reachable')
