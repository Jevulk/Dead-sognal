import bpy,sys,hashlib,json
from pathlib import Path
from mathutils import Matrix
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from vehicle import state,MODES,HINGE,DOOR_LENGTH
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old={a.name:sig(a) for a in bpy.data.actions};assert len(old)==78
# Separate neutral fixture geometry, one shared angle property drives the hinge.
rig['pickup_door_angle']=0.0
rig['pickup_compression']=0.0
prior=bpy.data.collections.get('V19 Sedan interaction fixture')
if prior:prior.hide_viewport=True;prior.hide_render=True
col=bpy.data.collections.new('V20 Pickup interaction fixture');sc.collection.children.link(col)
def box(name,pos,scale):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=name;o.scale=scale
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);return o
chassis=bpy.data.objects.new('V20_Chassis',None);col.objects.link(chassis)
d=chassis.driver_add('location',2).driver;d.type='SCRIPTED';d.expression='-c';v=d.variables.new();v.name='c';v.type='SINGLE_PROP';v.targets[0].id=rig;v.targets[0].data_path='["pickup_compression"]'
pivot=bpy.data.objects.new('V20_Door_Hinge',None);col.objects.link(pivot);pivot.parent=chassis;pivot.location=HINGE
driver=pivot.driver_add('rotation_euler',2).driver;driver.type='SCRIPTED';driver.expression='-a';var=driver.variables.new();var.name='a';var.type='SINGLE_PROP';var.targets[0].id=rig;var.targets[0].data_path='["pickup_door_angle"]'
door=box('V20_Driver_Door',(0,0,0),(.055,DOOR_LENGTH,.92));door.parent=pivot;door.location=(0,-DOOR_LENGTH/2,1.08)
def body_box(name,pos,scale):
 o=box(name,pos,scale);o.parent=chassis;o.location=pos;return o
body_box('V20_Seat_Cushion',(-.49,-.02,.91),(.43,.46,.08))
body_box('V20_Floor',(-.46,.20,.59),(.84,1.22,.08))
body_box('V20_Sill',(-.90,.03,.65),(.07,1.24,.08))
body_box('V20_Roof_Edge',(-.90,.03,1.91),(.08,1.24,.05))
body_box('V20_A_Pillar',(-.9,.65,1.27),(.07,.07,1.24))
body_box('V20_B_Pillar',(-.9,-.59,1.27),(.07,.07,1.24))
body_box('V20_Grab_Handle',(-.90,-.48,1.49),(.055,.17,.07))
body_box('V20_Running_Board',(-1.13,-.12,.31),(.32,1.12,.06))
for mode,d in MODES.items():
 name='BODY_Pickup_'+mode+'_v20';act=bpy.data.actions.new(name);act.use_fake_user=True;rig.animation_data.action=act;frames=round(d['duration']*25);N=frames*8;previous={}
 for i in range(N+1):
  f=1+i/8;t=i/N;bones,info=state(t,mode);assert max(info['residuals'].values())<.002
  sc.frame_set(int(f),subframe=f-int(f))
  rig["pickup_door_angle"]=info["angle"];rig.keyframe_insert(data_path='["pickup_door_angle"]',frame=f,group="Vehicle fixture")
  rig['pickup_compression']=info['compression'];rig.keyframe_insert(data_path='["pickup_compression"]',frame=f,group='Vehicle fixture')
  for k,(a,b) in bones.items():
   pb=rig.pose.bones[k];pb.rotation_mode='QUATERNION';pb.matrix=Matrix.Translation(a)@(b-a).to_track_quat('Y','Z').to_matrix().to_4x4()
   q=pb.rotation_quaternion.copy()
   if k in previous and q.dot(previous[k])<0:q.negate();pb.rotation_quaternion=q
   previous[k]=q.copy()
   for field in ('location','rotation_quaternion','scale'):pb.keyframe_insert(data_path=field,frame=f,group=k)
 for fc in act.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
assert all(sig(bpy.data.actions[k])==v for k,v in old.items())
rig.animation_data.action=bpy.data.actions['BODY_Pickup_Entry_v20'];sc.render.fps=25;sc.frame_end=141;sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(root/'DEAD-SIGNAL-Jack-Pickup-Interaction-v20.blend'))
(root/'baseline-signatures.json').write_text(json.dumps(old,indent=2)+'\n')
