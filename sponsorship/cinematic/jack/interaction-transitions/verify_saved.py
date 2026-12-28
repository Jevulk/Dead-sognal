import bpy,sys,json,hashlib
from pathlib import Path
p=Path(sys.argv[sys.argv.index('--')+1]);d=json.loads((p/'interaction-transition-audit.json').read_text())
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
assert len(bpy.data.actions)==63
assert all(sig(bpy.data.actions[k])==v for k,v in d['legacy_signatures'].items())
rig=bpy.data.objects['Jack_Motion_Proxy'];s=bpy.context.scene
for row in d['bridges']:
 a=bpy.data.actions[row['action']];assert tuple(a.frame_range)==(1.,17.);rig.animation_data.action=a
 prior=None; maxstep=0
 for f in range(1,18):
  s.frame_set(f);bpy.context.view_layer.update();mark={b.name:b.head.copy() for b in rig.pose.bones if b.name!='root'}
  if prior:maxstep=max(maxstep,max((mark[k]-prior[k]).length for k in mark))
  prior=mark
 assert abs(maxstep-row['max_blended_frame_marker_step_m'])<.002,(row['action'],maxstep)
d['saved_file_verification']='PASS: 53 original signatures unchanged; 10 bridge clips reopened and adjacent marker displacement reproduced. No physical contact validation.'
(p/'interaction-transition-audit.json').write_text(json.dumps(d,indent=2)+'\n')
print(d['saved_file_verification'])
