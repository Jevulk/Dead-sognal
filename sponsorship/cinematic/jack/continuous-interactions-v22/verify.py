"""Reopen V22 and verify source action fingerprints, evaluated poses, fixture channels, and anchored bridge soles."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from chains import *
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old=json.loads((root/'baseline-signatures.json').read_text());assert len(bpy.data.actions)==86 and all(sig(bpy.data.actions[k])==v for k,v in old.items())
manifest=json.loads((root/'chain-manifest.json').read_text());data=json.loads((root/'chain-input.json').read_text());audit={};preview=[]
for mode,seq in data.items():
 rig.animation_data.action=bpy.data.actions['BODY_Chain_'+mode+'_v22'];pose=props=contact=drift=0.;prev=None;hip=[];minsole=100;maxstep=0.
 for i,p in enumerate(seq):
  f=1+i/4;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
  act={k:[list(rig.pose.bones[k].head),list(rig.pose.bones[k].tail)] for k in p['bones']};pr={k:float(rig[k]) for k in PROPS}
  pose=max(pose,max((V(act[k][j])-V(p['bones'][k][j])).length for k in act for j in (0,1)))
  props=max(props,max(abs(pr[k]-p['props'][k]) for k in PROPS));hip.append(V(act['spine'][0]));marks={s:list(marker(act,s)) for s in 'LR'}
  if p['kind']=='bridge':
   for s in 'LR':
    contact=max(contact,(V(marks[s])-V(p['ground_targets'][s])).length)
    if p['plants'][s] and prev and prev[0]['kind']=='bridge' and prev[0]['plants'][s] and prev[0]['phase']==p['phase']:drift=max(drift,(V(marks[s])-V(prev[1][s])).length)
  if prev:
   maxstep=max(maxstep,max((V(act[k][j])-V(prev[2][k][j])).length for k in act for j in (0,1)))
  if i%4==0:preview.append({'mode':mode,'t':i/100,'duration':manifest[mode]['duration_seconds'],'phase':p['phase'],'kind':p['kind'],'bones':act,'props':pr,'feet':marks,'plants':p.get('plants',{})})
  prev=(p,marks,act)
 seams=[]
 for j in manifest[mode]['joins']:
  i=j['sample'];before=(hip[i]-hip[i-1])*100;after=(hip[i+1]-hip[i])*100
  seams.append(dict(j,hip_speed_before_mps=before.length,hip_speed_after_mps=after.length,hip_velocity_delta_mps=(after-before).length))
 audit[mode]={'samples':len(seq),'max_baked_pose_error_m':pose,'max_fixture_channel_error':props,'max_bridge_sole_error_m':contact,'max_bridge_planted_drift_per_sample_m':drift,'max_joint_step_per_10ms_m':maxstep,'joins':seams}
 print(mode,audit[mode],flush=True)
 assert pose<.006 and props<.001 and contact<.004 and drift<.004 and maxstep<.15,(mode,audit[mode])
out={'status':'PASS: source fingerprints, pose and fixture replay, grounded bridge markers and geometric joins; velocity measured not accepted','prior_actions_unchanged':82,'new_chain_actions':4,'total_actions':86,'samples':sum(x['samples'] for x in audit.values()),'chains':audit,'limitations':['No runtime or motion matching, full mesh collision, force simulation, skin, facial likeness or cloth verification.','Fence approach/departure are fast grounded strides, not independently validated running gait; source motion has authored ease/holds.','Pickup shared reverse transfer retained; two localized elbow pole interpolations preserve wrist targets, deliberate seated pause. Ladder three translated cycles preserve original contact geometry.','Join speed changes measured, not proof of natural velocity continuity.']}
(root/'chain-audit.json').write_text(json.dumps(out,indent=2)+'\n');(root/'saved-preview.json').write_text(json.dumps(preview))
