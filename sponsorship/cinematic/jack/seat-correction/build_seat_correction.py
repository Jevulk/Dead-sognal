"""Correct only seated arm curves, preserve other V3 motion, add palms-on-thighs variation."""
import bpy,sys,json,hashlib
from pathlib import Path
from mathutils import Matrix
sys.path.insert(0,str(Path(__file__).resolve().parent))
from seat_correction import CLIPS,NEW,pose
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
rig=bpy.data.objects['Jack_Motion_Proxy'];s=bpy.context.scene
def sig(a,skip=()):
 return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves if not any(f.data_path.startswith('pose.bones["'+b+'"]') for b in skip)]).encode()).hexdigest()
assert len(bpy.data.actions)==52
changed={'BODY_'+n for n in CLIPS if n!=NEW}
skip=tuple(x+'.'+side for side in ('L','R') for x in ('forearm','hand'))
baseline={a.name:{'full':sig(a),'non_corrected':sig(a,skip if a.name in changed else ())} for a in bpy.data.actions}
# Independent new variation retains all non-arm data of source resting action.
new=bpy.data.actions['BODY_Sit_Thighs_Rest'].copy();new.name='BODY_'+NEW;new.use_fake_user=True
for n,d in CLIPS.items():
 a=bpy.data.actions['BODY_'+n];rig.animation_data.action=a;end=int(a.frame_range[1])
 for f in range(1,end+1):
  s.frame_set(f);bpy.context.view_layer.update();seg,info,arm=pose(n,(f-1)/(end-1))
  for side in ('L','R'):
   for part in (('upper_arm','forearm','hand') if n==NEW else ('forearm','hand')):
    b=part+'.'+side;head,tail=seg[b];pb=rig.pose.bones[b];pb.rotation_mode='QUATERNION'
    pb.matrix=Matrix.Translation(head)@(tail-head).to_track_quat('Y','Z').to_matrix().to_4x4()
    for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=f,group=b)
 for fc in a.fcurves:
  if any(fc.data_path.startswith('pose.bones["'+b+'"]') for b in skip) or (n==NEW and 'upper_arm.' in fc.data_path):
   for k in fc.keyframe_points:k.interpolation='LINEAR'
assert all(sig(bpy.data.actions[n],skip if n in changed else ())==h['non_corrected'] for n,h in baseline.items())
(out/'baseline-hashes.json').write_text(json.dumps({'changed':sorted(changed),'skip':skip,'actions':baseline},indent=2)+'\n')
rig.animation_data.action=bpy.data.actions['BODY_Sit_Thighs_Rest'];s.frame_set(1);s.frame_end=85
bpy.ops.wm.save_as_mainfile(filepath=str(out/'DEAD-SIGNAL-Jack-Seated-Correction-v4.blend'))
