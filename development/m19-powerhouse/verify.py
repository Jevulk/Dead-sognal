"""Reopen source and derivative separately to verify saved geometry and candidate mesh bounds."""
import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
p=Path(__file__).parent;c=json.loads((p/'candidate.json').read_text())
def sig(o):
 return {'type':o.type,'matrix':[round(v,6) for row in o.matrix_world for v in row],'mesh':hashlib.sha256(repr([tuple(round(vv,6) for vv in v.co) for v in o.data.vertices]).encode()+repr([tuple(f.vertices) for f in o.data.polygons]).encode()).hexdigest() if o.type=='MESH' else None,'text':o.data.body if o.type=='FONT' else None}
bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
if 'powerhouse-study' not in bpy.data.filepath:
 (p/'source-signatures.json').write_text(json.dumps({o.name:sig(o) for o in bpy.data.objects},sort_keys=True))
else:
 prior=json.loads((p/'source-signatures.json').read_text())
 assert all(sig(bpy.data.objects[n])==v for n,v in prior.items())
 low=0;outside=[]
 for o in bpy.data.objects:
  if not o.name.startswith('R16 ') or o.type not in ['MESH','FONT']:continue
  corners=[o.matrix_world@Vector(v) for v in o.bound_box]
  if min(v.z for v in corners)>=2.7:continue
  low+=1
  if not any(all(a-.001<=v.x<=d+.001 and b-.001<=v.y<=e+.001 for v in corners) for a,b,d,e in [f['rect'] for f in c['footprints']]):outside.append(o.name)
 assert not outside,outside
 rotors=[o for o in bpy.data.objects if o.name.startswith('R16 unit ') and 'moving fan' in o.name];assert len(rotors)==2
 for o in rotors:
  f=next(f for f in o.animation_data.action.fcurves if f.array_index==1)
  assert [k.co.x for k in f.keyframe_points]==[1,121]
  assert abs(f.keyframe_points[1].co.y-4*math.tau)<1e-4
 out={'original_objects_preserved':len(prior),'candidate_low_mesh_bounds_checked':low,'outside_candidate_footprints':outside,'fan_actions_verified':len(rotors),'limits':'bounds checked at frame 1; not dynamic player/AI collision acceptance'}
 (p/'saved-verification.json').write_text(json.dumps(out,indent=2)+'\n');print(out)
