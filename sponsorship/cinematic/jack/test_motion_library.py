"""Run after opening the generated .blend in Blender background mode."""
import bpy, os, sys, json, math
from mathutils import Vector
sys.path.insert(0,os.path.dirname(__file__))
from motion_library import CLIPS,STATES,CHANNELS,pose,expression,L
rig=bpy.data.objects['Jack_Motion_Proxy']; scene=bpy.context.scene
expected={'BODY_'+n for n in CLIPS}|{'FACE_'+n for n in STATES}
assert expected=={a.name for a in bpy.data.actions}
worst=0; slide=0
for n in CLIPS:
 prev=None
 for i in range(101):
  seg,info=pose(n,i/100)
  for name,(a,b) in seg.items():
   assert abs((b-a).length-L[name.split('.')[0]])<.00001
  worst=max(worst,max(info['residuals'].values()))
  if prev:
   for c,on in info['contacts'].items():
    if on and prev['contacts'].get(c):slide=max(slide,(Vector(info['endpoints'][c])-Vector(prev['endpoints'][c])).length)
  prev=info
assert worst<.03 and slide<.00001
for name in STATES:
 for i in range(101):
  d=expression(name,i/100)
  assert all(math.isfinite(v) and -1<=v<=1 for v in d.values())
assert expression('Joy',.5)['smile']>.7
assert expression('Fear',.5)['brow_raise']>.7
assert expression('Neutral',.53)['blink']==1
def sample(n, f):
 rig.animation_data.action=bpy.data.actions[n];scene.frame_set(f);bpy.context.view_layer.update()
 return {b.name:[list(b.head),list(b.tail)] for b in rig.pose.bones if b.name!='root'}
preview={}
for n in ('Walk','Run','Crouch_Enter','Cover_Lean','Mantle_Up','Rifle_Raise','Pistol_Raise'):
 action=bpy.data.actions['BODY_'+n];end=int(action.frame_range[1])
 preview[n]=[sample(action.name,f) for f in range(1,end+1)]
 assert any(Vector(preview[n][0][k][0]).__sub__(Vector(preview[n][-1][k][0])).length>.01 for k in preview[n][0]) or n=='Cover_Lean'
assert preview['Mantle_Up'][-1]['spine'][0][2]-preview['Mantle_Up'][0]['spine'][0][2]>.45
sample('FACE_Neutral',31);neutral=float(rig['smile']); neutral_lip=bpy.data.objects['Mouth corner 1'].evaluated_get(bpy.context.evaluated_depsgraph_get()).location.y
sample('FACE_Joy',31);joy=float(rig['smile']);joy_lip=bpy.data.objects['Mouth corner 1'].evaluated_get(bpy.context.evaluated_depsgraph_get()).location.y
assert joy>neutral+.6 and joy_lip>neutral_lip+.01
out=os.environ.get('JACK_TEST_OUT','.')
with open(os.path.join(out,'preview-joints.json'),'w') as f:json.dump(preview,f)
report={'test':'PASS','saved_actions':len(expected),'dense_pose_samples_per_clip':101,'max_target_residual_m':round(worst,5),'max_analytic_stance_slide_m':round(slide,7),'evaluated_face_driver_change_m':round(joy_lip-neutral_lip,5),'limitations':'Transform/contact diagnostics only; no collision, mesh or engine test.'}
with open(os.path.join(out,'test-result.json'),'w') as f:json.dump(report,f,indent=2)
print(report)
