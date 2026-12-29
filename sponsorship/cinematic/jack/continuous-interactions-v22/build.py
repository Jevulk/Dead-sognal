import bpy,sys,hashlib,json,math
from pathlib import Path
from mathutils import Matrix,Vector as V
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from chains import *
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old={a.name:sig(a) for a in bpy.data.actions};assert len(old)==82
(root/'baseline-signatures.json').write_text(json.dumps(old,indent=2)+'\n')
names=['spine','chest','neck','head']+[k+'.'+s for s in 'LR' for k in ['thigh','shin','foot','upper_arm','forearm','hand']]
def source(name):
 a=bpy.data.actions[name];rig.animation_data.action=a
 start,end=a.frame_range;frames=round(end-start);data=[]
 for i in range(frames*4+1):
  f=start+i/4;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
  b={k:[list(rig.pose.bones[k].head),list(rig.pose.bones[k].tail)] for k in names}
  p={k:float(rig.get(k,0)) if any(fc.data_path=='["'+k+'"]' for fc in a.fcurves) else 0. for k in PROPS}
  data.append({'bones':b,'props':p})
 return data
cache={name:source(name) for parts in CHAINS.values() for name,_,_ in parts}
output={};manifest={}
for mode,parts in CHAINS.items():
 data=[];joins=[];segments=[]
 def add(seq,phase,kind,src=None,offset=0):
  offset_v=V((0,0,offset));seq=[dict(p,bones={k:[list(V(a)+offset_v),list(V(c)+offset_v)] for k,(a,c) in p['bones'].items()},phase=phase,kind=kind) for p in seq]
  if data:
   prev=data[-1];nxt=seq[0];err=max((V(prev['bones'][k][j])-V(nxt['bones'][k][j])).length for k in names for j in (0,1))
   pe=max(abs(prev['props'][k]-nxt['props'][k]) for k in PROPS)
   joins.append({'sample':len(data)-1,'from':prev['phase'],'to':phase,'source_endpoint_gap_m':err,'fixture_gap':pe})
   assert err<.001 and pe<.001,(mode,phase,err,pe)
  segments.append({'phase':phase,'kind':kind,'source':src,'offset_z':offset,'first_sample':max(0,len(data)-1),'last_sample':max(0,len(data)-1)+len(seq)-1})
  data.extend(seq if not data else seq[1:])
 first=cache[parts[0][0]][0];frames,dist,head=PARAMS[mode]
 def ext(end,approach):
  seq=[]
  for i in range(frames*4+1):
   src=cache[parts[0][0]] if approach else cache[parts[-1][0]]
   a,b=(src[0],src[1]) if approach else (src[-2],src[-1]);speed=max(0,(V(b['bones']['spine'][0])-V(a['bones']['spine'][0])).dot(head)*100)
   b,targets,plants=extension(end['bones'],i/(frames*4),dist,head,approach,speed,frames/25)
   seq.append({'bones':b,'props':end['props'],'ground_targets':targets,'plants':plants})
  return seq
 add(ext(first,True),'Approach','bridge')
 for name,off,phase in parts:
  if mode=='Pickup' and phase=='Exit pickup':
   add([cache[parts[0][0]][-1]]*61,'Seated pause','hold')
  add(cache[name],phase,'source',name,off)
 if mode!='Pickup':
  last=data[-1];add(ext(last,False),'Continue forward','bridge')
 if mode=='Pickup':
  smooth_pickup_elbow(data,309);smooth_pickup_elbow(data,1211)
 manifest[mode]={'segments':segments,'joins':joins,'samples':len(data),'duration_seconds':(len(data)-1)/100}
 output[mode]=data
 print(mode,manifest[mode],flush=True)
 # Bake from sampled poses to a new action. Existing actions remain intact.
 act=bpy.data.actions.new('BODY_Chain_'+mode+'_v22');act.use_fake_user=True;rig.animation_data.action=act;prev={}
 for i,p in enumerate(data):
  f=1+i/4;sc.frame_set(int(f),subframe=f-int(f))
  for key,val in p['props'].items():rig[key]=val;rig.keyframe_insert(data_path='["'+key+'"]',frame=f,group='Fixture')
  for k,(a,b) in p['bones'].items():
   a,b=V(a),V(b);pb=rig.pose.bones[k];pb.rotation_mode='QUATERNION';pb.matrix=Matrix.Translation(a)@(b-a).to_track_quat('Y','Z').to_matrix().to_4x4()
   q=pb.rotation_quaternion.copy()
   if k in prev and prev[k].dot(q)<0:q.negate();pb.rotation_quaternion=q
   prev[k]=q.copy()
   for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=f,group=k)
 for fc in act.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
assert len(bpy.data.actions)==86 and all(sig(bpy.data.actions[k])==v for k,v in old.items())
rig.animation_data.action=bpy.data.actions['BODY_Chain_Door_v22'];sc.frame_end=int(rig.animation_data.action.frame_range[1]);sc.frame_set(1)
(root/'chain-input.json').write_text(json.dumps(output));(root/'chain-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(root/'DEAD-SIGNAL-Jack-Continuous-Interactions-v22.blend'))
