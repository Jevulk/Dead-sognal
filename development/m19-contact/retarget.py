"""Use V27 anatomy rig without changing source actions. Contact study, not skin/whole body.
blender -b ../jack-hand-v27/DEAD-SIGNAL-Jack-Anatomical-Left-Hand-v27.blend -t 2 --python retarget.py
"""
import bpy,math,json,hashlib,sys
from pathlib import Path
from mathutils import Vector as V,Matrix
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from rig import FINGERS,finger,data
angles=json.loads((p/'angles.json').read_text())
g=json.loads((p.parent/'m19-physical/geometry.json').read_text());f=g['fixture'];slot=g['terminal']['slots'][6]
def sig(a):return hashlib.sha256(repr([(x.data_path,x.array_index,[(tuple(k.co),k.interpolation) for k in x.keyframe_points]) for x in a.fcurves]).encode()).hexdigest()
old={a.name:sig(a) for a in bpy.data.actions};assert len(old)==89
src=bpy.data.objects['V27_Left_Hand_Rig'];scene=bpy.data.scenes.new('M19 R12 token contact study');bpy.context.window.scene=scene
rig=src.copy();rig.data=src.data.copy();rig.name='M19 V27-derived left hand';scene.collection.objects.link(rig);rig.animation_data_clear()
for o in list(src.children):
 new=o.copy();new.name='M19 '+o.name;scene.collection.objects.link(new);new.parent=rig
def mat(name,c):m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);return m
steel=mat('Terminal weathered steel proxy',(.25,.31,.27));dark=mat('Socket charcoal',(.065,.075,.065));metal=mat('Disc nickel',(.58,.60,.55));gripmat=mat('Grip rib steel',(.38,.40,.35))
# Hand local +Z is toward the wall; local +X is up, +Y is player's left.
# Translation places the token at the approved seventh socket in room D.
x,y=f['center'];sz=f['panel_z'][0]+(1-slot['xy'][1]/100)*(f['panel_z'][1]-f['panel_z'][0]);sy=y-(slot['xy'][0]/100-.5)*1.20
origin=V((x-.205,sy,sz))
basis=Matrix(((0,0,1),(0,-1,0),(1,0,0))).to_4x4() # determinant +1
world=Matrix.Translation(origin)@basis
def local_obj(o,n,loc,dim,m):
 o.name=n;o.data.materials.append(m);o.matrix_world=world@Matrix.Translation(V(loc));o.scale=dim;return o
def cube(n,loc,dim,m):
 bpy.ops.mesh.primitive_cube_add(size=1);return local_obj(bpy.context.object,n,loc,dim,m)
def disc(n,loc,r,depth,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=depth);return local_obj(bpy.context.object,n,loc,(1,1,1),m)
cube('Panel cutaway',(0,0,.032),(.30,.29,.05),steel)
disc('Socket seat',(0,0,.005),.055,.012,dark);disc('Socket rim',(0,0,.004),.059,.005,metal);disc('Recessed center',(0,0,.000),.055,.006,dark)
# Raised shallow central grip provision is an animator study, not locked artwork.
token=disc('Token study 102mm', (0,0,-.008),.051,.012,metal)
rib=cube('Trial 18mm central grip rib',(0,0,-.020),(.028,.018,.013),gripmat);bpy.context.view_layer.update();m=rib.matrix_world.copy();rib.parent=token;rib.matrix_world=m
mark=cube('Orientation notch',(.041,0,-.015),(.012,.008,.003),dark);bpy.context.view_layer.update();m=mark.matrix_world.copy();mark.parent=token;mark.matrix_world=m
# Use the previous anatomical rest lengths; solve 3-segment IK for opposing contacts.
rest,_,_,_=data(.38,angles)
openchains,_,_,_=data(.24,angles)
L={n:[(rest[n][i+1]-rest[n][i]).length for i in range(3)] for n in rest}
# Hand origin is relative to grip center. Pad centers rest outside the rib with known proxy radii.
center=V((-.035,-.034,.047))
targets={'index':center+V((0,.017,0)),'thumb':center+V((0,-.018,0))}
def fabrik(chain,lens,target):
 q=[v.copy() for v in chain];base=q[0].copy()
 assert (target-base).length<sum(lens)
 for _ in range(80):
  q[-1]=target.copy()
  for i in range(2,-1,-1):q[i]=q[i+1]+(q[i]-q[i+1]).normalized()*lens[i]
  q[0]=base.copy()
  for i in range(3):q[i+1]=q[i]+(q[i+1]-q[i]).normalized()*lens[i]
  if (q[-1]-target).length<1e-7:break
 return q
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
# 0-12 approach, 13-20 close, 21-32 seat, 33-48 rotate, 49-56 release, 57-66 withdraw.
act=bpy.data.actions.new('HAND_M19_Left_TokenSeatTurn_R12');act.use_fake_user=True;rig.animation_data_create();rig.animation_data.action=act
ta=bpy.data.actions.new('FIXTURE_M19_TokenSeatTurn_R12');ta.use_fake_user=True;token.animation_data_create();token.animation_data.action=ta
prev={};expected={}
# Place token local -Z by .10m before socket; as hand approaches, it is held stationary until grip.
for fr in range(1,67):
 grip=smooth((fr-12)/8)*(1-smooth((fr-48)/8));approach=smooth((fr-1)/11);seat=smooth((fr-20)/12);turn=math.pi/2*smooth((fr-32)/16);withdraw=smooth((fr-56)/10)
 # Token disc center z=-.008 seated; rib front z=-.0265.
 pos=V((0,0,-.008-.10*(1-seat)))
 rz=Matrix.Rotation(turn,4,'Z')
 token.matrix_world=world@Matrix.Translation(pos)@rz;token.rotation_mode='QUATERNION';token.keyframe_insert(data_path='location',frame=fr);token.keyframe_insert(data_path='rotation_quaternion',frame=fr)
 # Contact centers are in rib plane z=-.025; hand frame maps grip center to tab center.
 gripworld=pos+V((0,0,-.012))
 off=gripworld-rz.to_3x3()@center+V((-.055*(1-approach)-withdraw*.07,0,-.055*(1-approach)-withdraw*.055))
 xf=Matrix.Translation(off)@rz
 chains={}
 for n in rest:
  if n in targets:
   dest=openchains[n][-1].lerp(targets[n],grip)
   chains[n]=fabrik(rest[n],L[n],dest)
  else:
   # Non-contact fingers flex progressively but stop short of the token face.
   relaxed={'middle':[.05,.65,1.65],'ring':[.08,.80,1.70],'little':[.12,.94,1.83]}[n]
   chains[n]=finger(n,[a*grip+b*(1-grip) for a,b in zip(relaxed,[-.25,-.25,-.15])])
 orientations={'palm.L':(V((-.145,0,0)),V((-.061,0,0)))}
 for n,ps in chains.items():
  for j in range(3):orientations[n+'.'+str(j+1)+'.L']=(ps[j],ps[j+1])
 desired={n:xf@Matrix.Translation(a)@(b-a).to_track_quat('Y','Z').to_matrix().to_4x4() for n,(a,b) in orientations.items()}
 rig.matrix_world=world
 for n,(a,b) in orientations.items():
  pb=rig.pose.bones[n];pb.rotation_mode='QUATERNION';kw={'parent_matrix':desired[pb.parent.name],'parent_matrix_local':pb.parent.bone.matrix_local} if pb.parent else {}
  pb.matrix_basis=pb.bone.convert_local_to_pose(desired[n],pb.bone.matrix_local,invert=True,**kw)
  q=pb.rotation_quaternion.copy()
  if n in prev and q.dot(prev[n])<0:q.negate();pb.rotation_quaternion=q
  prev[n]=q.copy()
  for prop in ['location','rotation_quaternion','scale']:pb.keyframe_insert(data_path=prop,frame=fr,group=n)
 expected[fr]={'token':list(world@pos),'tips':{n:list(world@xf@chains[n][-1]) for n in targets},'grip':grip,'seat':seat,'turn':turn}
for a in [act,ta]:
 for fc in a.fcurves:
  for k in fc.keyframe_points:k.interpolation='LINEAR'
assert all(sig(bpy.data.actions[n])==v for n,v in old.items())
# Measure baked animation from evaluated pose, not calculated target only.
err=0;dist=[];centers=[];maxmotion=0
for fr in range(1,67):
 scene.frame_set(fr);bpy.context.view_layer.update();e=expected[fr];err=max(err,(token.location-V(e['token'])).length)
 for n in targets:err=max(err,(rig.matrix_world@rig.pose.bones[n+'.3.L'].tail-V(e['tips'][n])).length)
 if 20<=fr<=48:
  inv=token.matrix_world.inverted()
  for n in targets:
   tip=inv@(rig.matrix_world@rig.pose.bones[n+'.3.L'].tail);dist.append(abs(abs(tip.y)-(.017 if n=='index' else .018)));centers.append(tip.z)
assert err<.001,err
assert max(dist)<.001,max(dist)
audit={'status':'V27 derived skeletal rigid-volume proxy; not whole body or production hand','prior_actions_preserved':len(old),'new_actions':2,'frames':66,'max_baked_target_error_m':err,'locked_contact_lateral_error_m':max(dist),'contact_z_relative_token_range_m':[min(centers),max(centers)],'grip_complete_frame':20,'seat_starts_frame':21,'rotation_starts_frame':33,'rotation_complete_frame':48,'release_start_frame':49,'limitations':['central rib is candidate ergonomic detail, not approved final token art','rigid proxy volumes, no full skin/self-collision/forearm/standing stance validation','no power switch hand action in this pass']}
(p/'audit.json').write_text(json.dumps(audit,indent=2)+'\n')
# Oblique view at the real fixture local position, render three decision frames only.
bpy.ops.object.camera_add(location=world@V((-.15,-.23,-.31)));cam=bpy.context.object;cam.rotation_euler=(world@V((-.035,0,-.045))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=.39;scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH';sh=scene.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';scene.world=bpy.data.worlds.new('M19 study world');scene.world.color=(.08,.10,.09);sh.background_type='WORLD';scene.render.resolution_x=640;scene.render.resolution_y=480;scene.render.resolution_percentage=100;scene.render.fps=24;scene.frame_start=1;scene.frame_end=66;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=85
scene.frame_set(32);bpy.ops.wm.save_as_mainfile(filepath=str(p/'M19-token-contact-study.blend'))
for fr in [20,32,48]:
 scene.frame_set(fr);scene.render.filepath=str(p/f'contact-{fr}.jpg');bpy.ops.render.render(write_still=True)
print(json.dumps(audit))
