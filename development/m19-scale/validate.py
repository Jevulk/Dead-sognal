import json, math
from pathlib import Path
d=json.loads(Path(__file__).with_name("layout.json").read_text())
def length(p):return sum(math.dist(a,b) for a,b in zip(p,p[1:]))
p={k:round(length(v),1) for k,v in d["candidate_paths"].items()}
main=sum(p[k] for k in ["arrival_to_bench","bench_to_inspection","shelter_to_bench","bench_to_relay","relay_to_farewell"])
# Includes neither combat nor movement to shelter, so lower-bound modeled player route.
fixed=main-2*d["crest_span"]
r=[{"crest_m":c,"local_route_m":round(fixed+2*c,1),"walk_min_at_1_4_mps":round((fixed+2*c)/1.4/60,2),"brisk_min_at_2_4_mps":round((fixed+2*c)/2.4/60,2)} for c in (180,200,240)]
assert d["crest_width"]==9 and d["visible_height"]==50
assert len(d["rooms"])==len({x["id"] for x in d["rooms"]})
assert d["anchors"]["watcher"][0]>0
assert [0,0] in d["candidate_paths"]["bench_to_relay"] and [200,0] in d["candidate_paths"]["bench_to_relay"]
assert [200,0] in d["candidate_paths"]["relay_to_farewell"] and [0,0] in d["candidate_paths"]["relay_to_farewell"]
assert d["anchors"]["worker_B"][0]>200 and d["anchors"]["shelter"][0]<0
assert d["opening_candidates"]["E2"]["connects"]==["H","E2"]
assert d["opening_candidates"]["I3"]["connects"]==["DE","D"]
assert all(x["clear_width"]>=1.5 for x in d["opening_candidates"].values())
# Check each defined room-to-room opening touches both rectangles' boundaries.
rooms={r["id"]:r["rect"] for r in d["rooms"]}
def inside(p,rect):return rect[0]-1e-7<=p[0]<=rect[2]+1e-7 and rect[1]-1e-7<=p[1]<=rect[3]+1e-7
for oid,o in d["opening_candidates"].items():
 for rid in o["connects"]:
  if rid in rooms:assert inside(o["at"],rooms[rid]),(oid,rid,o["at"])
# Validate sampled player paths remain on candidate room/road surfaces, with inspection landing exception
# (north apron links workshop to near-bank road).
surfaces=list(rooms.values())+[[-48,-9,-25,-4.5]]
for name,points in d["candidate_paths"].items():
 for a,b in zip(points,points[1:]):
  n=max(1,math.ceil(math.dist(a,b)*4))
  for i in range(n+1):
   x=(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n)
   assert any(inside(x,rect) for rect in surfaces),(name,x)
out={"status":"candidate arithmetic and topology checks passed; no physical or runtime validation","path_m":p,"main_route_m_without_combat_or_shelter_approach":round(main,1),"scale_comparison":r}
Path(__file__).with_name("scale-results.json").write_text(json.dumps(out,indent=2)+"\n")
print(json.dumps(out,indent=2))
