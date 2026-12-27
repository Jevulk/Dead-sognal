"""Independent saved-file check, dense target validation and actual evaluated keys."""
import bpy,sys,os,json,hashlib,math
from pathlib import Path
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
from interaction_motion import CLIPS,pose,L
out=Path(sys.argv[sys.argv.index('--')+1]);baseline=json.loads((out/'baseline-action-sha256.json').read_text())
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
assert len(bpy.data.actions)==38
assert all(sig(bpy.data.actions[n])==v for n,v in baseline.items())
rig=bpy.data.objects['Jack_Motion_Proxy'];s=bpy.context.scene;preview={};audit={}
for n,duration in CLIPS.items():
 prev=None;maxres=0;maxslide=0;maxbone=0;min_contacts=4
 for i in range(201):
  seg,m=pose(n,i/200);maxres=max(maxres,max(m['residuals'].values()))
  for name,(a,b) in seg.items():assert abs((b-a).length-L[name.split('.')[0]])<1e-5
  if prev:
   for k,on in m['contacts'].items():
    if on and prev['contacts'].get(k):maxslide=max(maxslide,(Vector(m['endpoints'][k])-Vector(prev['endpoints'][k])).length)
  min_contacts=min(min_contacts,sum(m['contacts'].values()));prev=m
 assert maxres<.025 and maxslide<.015,(n,maxres,maxslide)
 if n.startswith('Ladder'):assert min_contacts>=3
 else:assert min_contacts>=1,(n,min_contacts)
 action=bpy.data.actions['BODY_'+n];rig.animation_data.action=action;end=int(action.frame_range[1]);samples=[]
 for f in range(1,end+1):
  s.frame_set(f);bpy.context.view_layer.update()
  actual={b.name:[list(b.head),list(b.tail)] for b in rig.pose.bones if b.name!='root'}
  for b in rig.pose.bones:
   if b.name!='root':maxbone=max(maxbone,abs((b.tail-b.head).length-b.bone.length))
  _,m=pose(n,(f-1)/(end-1));samples.append({'bones':actual,'contacts':m['contacts']})
 assert maxbone<.002
 if n.startswith('Ladder'):
  dz=samples[-1]['bones']['spine'][0][2]-samples[0]['bones']['spine'][0][2];assert abs(abs(dz)-.30)<.001
 if n=='Fence_Lean_Idle':
  assert all(all(f['contacts'].values()) for f in samples)
  assert samples[0]['bones']['shin.R'][1][2]-samples[0]['bones']['shin.L'][1][2]>.15
 preview[n]=samples;audit[n]={'duration_s':duration,'frames':end,'max_target_residual_m':round(maxres,6),'max_consecutive_analytic_contact_drift_m':round(maxslide,7),'min_contact_markers':min_contacts,'max_evaluated_bone_length_error_m':round(maxbone,7)}
(out/'preview-joints.json').write_text(json.dumps(preview))
(out/'interaction-test-result.json').write_text(json.dumps({'result':'PASS','preserved_original_action_hashes':len(baseline),'added_body_actions':len(CLIPS),'total_actions':len(bpy.data.actions),'dense_samples_per_clip':201,'clips':audit,'limitations':'Endpoint pose diagnostics only; props and contact surfaces illustrative; no collision, hand deformation, physical load, approved Jack likeness, or engine verification.'},indent=2)+'\n')
print('PASS',len(baseline),'original actions intact,',len(CLIPS),'interaction actions validated.')
