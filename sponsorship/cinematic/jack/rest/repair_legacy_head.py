"""Correct stale head anchor in legacy diagnostic actions only. Preserve all other curves."""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.append(str(Path(__file__).resolve().parent.parent))
sys.path.append(str(Path(__file__).resolve().parent.parent/'interactions'))
import motion_library as v1
import interaction_motion as v2
out=Path(sys.argv[sys.argv.index('--')+1]);rig=bpy.data.objects['Jack_Motion_Proxy'];scene=bpy.context.scene
baseline=json.loads((out/'baseline-action-sha256.json').read_text())
def sig(a,head=True):
 return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves if head or not f.data_path.startswith('pose.bones["head"]')]).encode()).hexdigest()
all_before={a.name:sig(a) for a in bpy.data.actions};nonhead={a.name:sig(a,False) for a in bpy.data.actions};assert all(all_before[n]==h for n,h in baseline.items())
def gap(a):
 rig.animation_data.action=a;maxgap=0
 for f in range(1,int(a.frame_range[1])+1):
  scene.frame_set(f);bpy.context.view_layer.update();maxgap=max(maxgap,(rig.pose.bones['head'].head-rig.pose.bones['neck'].tail).length)
 return maxgap
repairs={}
for name in baseline:
 a=bpy.data.actions[name];err=gap(a)
 if err<=.002:continue
 n=name.removeprefix('BODY_');assert n in v1.CLIPS or n in v2.CLIPS,(name,err)
 lib=v2 if n in v2.CLIPS else v1;end=int(a.frame_range[1])
 rig.animation_data.action=a
 for f in range(1,end+1):
  scene.frame_set(f);bpy.context.view_layer.update();seg,info=lib.pose(n,(f-1)/(end-1));h,t=seg['head']
  # Anchor to evaluated neck endpoint, use intended source head orientation with explicit yaw.
  anchor=rig.pose.bones['neck'].tail.copy();pb=rig.pose.bones['head'];pb.rotation_mode='QUATERNION'
  pb.matrix=Matrix.Translation(anchor)@Matrix.Rotation(info['head_turn'],4,'Z')@(t-h).to_track_quat('Y','Z').to_matrix().to_4x4()
  for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=f,group='head')
 for fc in a.fcurves:
  if fc.data_path.startswith('pose.bones["head"]'):
   for k in fc.keyframe_points:k.interpolation='LINEAR'
 newgap=gap(a);assert newgap<.002,(name,newgap);assert sig(a,False)==nonhead[name]
 repairs[name]={'before_max_gap_m':round(err,6),'after_max_gap_m':round(newgap,7)}
assert all(sig(a,False)==nonhead[a.name] for a in bpy.data.actions)
assert all(sig(a)==all_before[a.name] for a in bpy.data.actions if a.name not in repairs)
rig.animation_data.action=bpy.data.actions['BODY_Sit_Thighs_Rest'];scene.frame_set(1)
(out/'legacy-head-repair.json').write_text(json.dumps({'result':'PASS','legacy_actions_checked':len(baseline),'repaired':repairs,'unchanged_full_action_count':len(all_before)-len(repairs),'all_non_head_curves_unchanged':True,'original_v2_archive_preserved':True,'before_full_hashes':all_before,'before_nonhead_hashes':nonhead},indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'DEAD-SIGNAL-Jack-Rest-Foundation-v3.blend'))
print('PASS',len(repairs),'legacy head anchor repairs; all non-head curves unchanged.')
