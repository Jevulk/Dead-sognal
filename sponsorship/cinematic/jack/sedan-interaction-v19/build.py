import bpy,sys,hashlib,json
from pathlib import Path
from mathutils import Matrix
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from vehicle import state,MODES,HINGE,DOOR_LENGTH
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old={a.name:sig(a) for a in bpy.data.actions};assert len(old)==76
# Separate neutral fixture geometry, one shared angle property drives the hinge.
rig['vehicle_door_angle']=0.0
col=bpy.data.collections.new('V19 Sedan interaction fixture');sc.collection.children.link(col)
def box(name,pos,scale):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=name;o.scale=scale
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);return o
pivot=bpy.data.objects.new('V19_Door_Hinge',None);col.objects.link(pivot);pivot.location=HINGE
driver=pivot.driver_add('rotation_euler',2).driver;driver.type='SCRIPTED';driver.expression='-a';var=driver.variables.new();var.name='a';var.type='SINGLE_PROP';var.targets[0].id=rig;var.targets[0].data_path='["vehicle_door_angle"]'
door=box('V19_Driver_Door',(0,0,0),(.055,DOOR_LENGTH,.82));door.parent=pivot;door.location=(0,-DOOR_LENGTH/2,.73)
box('V19_Seat_Cushion',(-.49,-.02,.51),(.43,.46,.08));box('V19_Floor',(-.46,.20,.19),(.84,1.22,.08));box('V19_Sill',(-.90,.03,.29),(.07,1.24,.08));box('V19_Roof_Edge',(-.90,.03,1.49),(.08,1.24,.05));box('V19_A_Pillar',(-.9,.65,.90),(.07,.07,1.18));box('V19_B_Pillar',(-.9,-.59,.90),(.07,.07,1.18))
for mode,d in MODES.items():
 name='BODY_Sedan_'+mode+'_v19';act=bpy.data.actions.new(name);act.use_fake_user=True;rig.animation_data.action=act;frames=round(d['duration']*25);N=frames*8;previous={}
 for i in range(N+1):
  f=1+i/8;t=i/N;bones,info=state(t,mode);assert max(info['residuals'].values())<.002
  sc.frame_set(int(f),subframe=f-int(f))
  rig["vehicle_door_angle"]=info["angle"];rig.keyframe_insert(data_path='["vehicle_door_angle"]',frame=f,group="Vehicle fixture")
  for k,(a,b) in bones.items():
   pb=rig.pose.bones[k];pb.rotation_mode='QUATERNION';pb.matrix=Matrix.Translation(a)@(b-a).to_track_quat('Y','Z').to_matrix().to_4x4()
   q=pb.rotation_quaternion.copy()
   if k in previous and q.dot(previous[k])<0:q.negate();pb.rotation_quaternion=q
   previous[k]=q.copy()
   for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=f,group=k)
 for fc in act.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
assert all(sig(bpy.data.actions[k])==v for k,v in old.items())
rig.animation_data.action=bpy.data.actions['BODY_Sedan_Entry_v19'];sc.render.fps=25;sc.frame_end=121;sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'DEAD-SIGNAL-Jack-Sedan-Interaction-v19.blend'))
(root/'baseline-signatures.json').write_text(json.dumps(old,indent=2)+'\n')
