import bpy,sys,json,hashlib
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]);r=json.loads((out/'legacy-head-repair.json').read_text())
def sig(a,head=True):
 return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves if head or not f.data_path.startswith('pose.bones["head"]')]).encode()).hexdigest()
rig=bpy.data.objects['Jack_Motion_Proxy'];s=bpy.context.scene;maxgap=0
assert len(bpy.data.actions)==52
for a in bpy.data.actions:
 assert sig(a,False)==r['before_nonhead_hashes'][a.name]
 if a.name not in r['repaired']:assert sig(a)==r['before_full_hashes'][a.name]
 rig.animation_data.action=a
 for f in range(1,int(a.frame_range[1])+1):
  s.frame_set(f);bpy.context.view_layer.update();maxgap=max(maxgap,(rig.pose.bones['head'].head-rig.pose.bones['neck'].tail).length)
assert maxgap<.002,maxgap
(out/'final-verification.json').write_text(json.dumps({'result':'PASS','total_actions':len(bpy.data.actions),'repaired_legacy_actions':len(r['repaired']),'all_non_head_curves_unchanged':True,'max_saved_head_neck_gap_m':round(maxgap,7)},indent=2)+'\n')
print('PASS all',len(bpy.data.actions),'actions, head anchors connected, non-head curves unchanged.')
