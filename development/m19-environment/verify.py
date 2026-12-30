"""Independent structural verification after reopening either original or derived scene.
blender -b <source-or-derived.blend> -t 2 --python verify.py
"""
import bpy,json,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
def object_geometry(o):
 d={'type':o.type,'matrix':[round(v,6) for row in o.matrix_world for v in row],'dimensions':[round(v,6) for v in o.dimensions]}
 if o.type=='MESH':d['mesh']=hashlib.sha256(repr([(tuple(round(c,6) for c in v.co)) for v in o.data.vertices]).encode()+repr([tuple(f.vertices) for f in o.data.polygons]).encode()).hexdigest()
 if o.type=='FONT':d['text']=o.data.body
 return d
bpy.context.scene.frame_set(1);bpy.context.view_layer.update()
if 'hawthorne-environment-study' not in bpy.data.filepath:
 a={o.name:object_geometry(o) for o in bpy.data.objects}
 (p/'source-signatures.json').write_text(json.dumps(a,sort_keys=True))
else:
 old=json.loads((p/'source-signatures.json').read_text())
 got={name:object_geometry(bpy.data.objects[name]) for name in old}
 max_font_bounds=0
 for name in old:
  a,b=old[name].copy(),got[name].copy()
  if a['type']=='FONT':
   d=max(abs(x-y) for x,y in zip(a.pop('dimensions'),b.pop('dimensions')))
   max_font_bounds=max(max_font_bounds,d)
   assert d<.0002,(name,d)
  assert a==b,(name,a,b)

 water=bpy.data.materials['R15 moving water surface'].node_tree.animation_data.action
 assert len(water.fcurves)==3 and all([k.co.x for k in f.keyframe_points]==[1,121] for f in water.fcurves)
 assert any(abs(f.keyframe_points[0].co.y-f.keyframe_points[1].co.y)>.1 for f in water.fcurves)
 assert bpy.data.materials['Green inactive lens'].use_nodes==False and bpy.data.materials['Red inactive lens'].use_nodes==False
 geometry=json.loads((p.parent/'m19-physical/geometry.json').read_text())
 # Verify the replacement render-wall union on each source interval partition.
 groups={}
 for w in geometry['walls']:groups.setdefault((w['axis'],w['fixed']),[]).append(w)
 repl=[o for o in bpy.data.objects if o.name.startswith('R15 render wall union')]
 checks=0
 for (axis,f),walls in groups.items():
  edges=sorted({v for w in walls for v in (w['lo'],w['hi'])})
  i,j=(0,1) if axis=='x' else (1,0)
  for a,b in zip(edges,edges[1:]):
   mid=(a+b)/2
   expect=max([w['height'] for w in walls if w['lo']<=mid<=w['hi']] or [0])
   actual=max([o.dimensions.z for o in repl if abs(o.location[i]-f)<1e-5 and abs(o.dimensions[i]-.16)<1e-5 and abs(o.location[j]-mid)<=o.dimensions[j]/2+1e-5] or [0])
   assert abs(actual-expect)<1e-5,(axis,f,mid,actual,expect)
   checks+=1

 result={'source_object_count':len(old),'unchanged_original_meshes_text_and_transforms':True,'water_mapping_keyframes':True,'terminal_lamps_inactive':True,'max_evaluated_font_bounds_difference_m':max_font_bounds,'render_wall_interval_checks':checks,'note':'No full scene collision, photorealism, gameplay or visual flow certification.'}
 (p/'saved-verification.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
