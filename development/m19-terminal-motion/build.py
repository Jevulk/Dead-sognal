"""R19 isolated multi-target contact actions, built from R18 saved technical study."""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector as V,Matrix
p=Path(__file__).resolve().parent;s=bpy.context.scene
g=json.loads((p.parent/'m19-physical/geometry.json').read_text());f=g['fixture']
body=bpy.data.objects['Jack_Motion_Proxy'];hand=bpy.data.objects['M19 V27-derived left hand'];token=bpy.data.objects['Token study 102mm'];toggle=bpy.data.objects['Power toggle']
def signature(a):return hashlib.sha256(repr([(fc.data_path,fc.array_index,[(tuple(k.co),k.interpolation) for k in fc.keyframe_points]) for fc in a.fcurves]).encode()).hexdigest()
old={a.name:signature(a) for a in bpy.data.actions};s.frame_set(1);bpy.context.view_layer.update()
for a in bpy.data.actions:a.use_fake_user=True
original={o.name:(o.type,tuple(round(x,5) for row in o.matrix_world for x in row)) for o in bpy.data.objects if o not in [body,hand,token,toggle] and o.parent not in [body,hand,token]}
samples={}
for n in range(43,109):
 s.frame_set(n);bpy.context.view_layer.update();samples[n]=(hand.matrix_world.copy(),{b.name:b.matrix.copy() for b in hand.pose.bones},token.matrix_world.copy())
with bpy.data.libraries.load(str(p.parent/'jack-hand-v27/DEAD-SIGNAL-Jack-Anatomical-Left-Hand-v27.blend'),link=False) as (src,dst):dst.actions=['BODY_Idle']
bpy.data.actions['BODY_Idle'].use_fake_user=True
body.animation_data.action=bpy.data.actions['BODY_Idle'];s.frame_set(24);bpy.context.view_layer.update()
idle={b.name:b.matrix.copy() for b in body.pose.bones}
# Neutral standing reusable body. Source left hand proxy is replaced by the detailed hand.
s.frame_set(1);bpy.context.view_layer.update();switch0=toggle.matrix_world.copy();s.frame_set(14);bpy.context.view_layer.update();switch1=toggle.matrix_world.copy()
# R18 turn matrix applied around seated token; undo it when reusing the release motion for placement.
seat=samples[74][2];rotated=samples[90][2];unturn=seat@rotated.inverted()
def phase(n,kind):
 h,ps,t=samples[n if kind!='remove' else 43]
 return h,ps,t
def interp(a,b,t):return a.lerp(b,t)
def spec(kind,k):
 # 24 fps frames 1..37; physically authored phases mapped from R18, not automatic puzzle operations.
 # grip 10, detent 26, release 37. place/remove traverse 100 mm, rotate 90 degrees.
 if kind=='place':
  if k<=10:n=round(43+(62-43)*(k-1)/9);xf=Matrix.Identity(4)
  elif k<=26:n=round(62+(74-62)*(k-10)/16);xf=Matrix.Identity(4)
  else:n=round(90+(108-90)*(k-26)/11);xf=unturn
 elif kind=='rotate':
  if k<=10:n=round(43+(62-43)*(k-1)/9);xf=seat@samples[n][2].inverted()
  elif k<=26:n=round(74+(90-74)*(k-10)/16);xf=Matrix.Identity(4)
  else:n=round(90+(108-90)*(k-26)/11);xf=Matrix.Identity(4)
 else: # remove: reverse separate place action
  return spec('place',38-k)
 h,ps,t=samples[n];return xf@h,ps,xf@t
def arm(a,w,pole,l1,l2):
 d=w-a;dist=d.length;v=d.normalized();x=(l1*l1-l2*l2+dist*dist)/(2*dist);h=math.sqrt(max(0,l1*l1-x*x));u=pole-a;u=(u-v*u.dot(v)).normalized();return a+v*x+u*h
def orient(h,t):return Matrix.Translation(h)@(t-h).to_track_quat('Y','Z').to_matrix().to_4x4()
def key_pose(r,mat,fr):
 for b in r.pose.bones:
  kw={'parent_matrix':mat[b.parent.name],'parent_matrix_local':b.parent.bone.matrix_local} if b.parent else {}
  b.rotation_mode='QUATERNION';b.matrix_basis=b.bone.convert_local_to_pose(mat[b.name],b.bone.matrix_local,invert=True,**kw)
  for k in ['location','rotation_quaternion','scale']:b.keyframe_insert(data_path=k,frame=fr,group=b.name)
def key_obj(o,m,fr):
 o.matrix_world=m;o.rotation_mode='QUATERNION'
 for k in ['location','rotation_quaternion','scale']:o.keyframe_insert(data_path=k,frame=fr)
def clear(v,r):
 x,y=v[:2]
 if not(213+r<=x<=224-r and -18+r<=y<=-6-r):return False
 for ob in g['collision_rects']:
  a,b,c,d=ob['rect'];dx=x-max(a,min(x,c));dy=y-max(b,min(y,d))
  if math.hypot(dx,dy)<r:return False
 return True
l1=body.data.bones['upper_arm.L'].length;l2=body.data.bones['forearm.L'].length
def stance(motions,y):
 best=None
 for x in [223.22,223.19,223.16,223.13,223.10,223.07,223.04]:
  for dy in [-.29,-.24,-.19,-.14,-.09,-.04,.01]:
   base=Matrix.Translation(V((x,y+dy,0)))@Matrix.Rotation(-math.pi/2,4,'Z')
   if not clear(base@idle['spine'].translation,.3):continue
   if not all(clear(base@idle[k].translation,.13) for k in ['foot.L','foot.R']):continue
   a=base@idle['upper_arm.L'].translation
   lengths=[(hw@ps['palm.L'].translation-a).length for hw,ps,_ in motions]
   margin=min(l1+l2-max(lengths),min(lengths)-abs(l1-l2))
   if best is None or margin>best[0]:best=(margin,base)
 assert best and best[0]>.003,('unreachable',y,best)
 return best
def add_action(o,name):
 o.animation_data_clear();o.animation_data_create();a=bpy.data.actions.new(name);a.use_fake_user=True;o.animation_data.action=a;return a
def bake(name,motions,y,fixture,switch=False):
 margin,base=stance(motions,y);body.matrix_world=base
 acts=[add_action(o,name+'_'+k) for o,k in [(body,'BODY'),(hand,'HAND'),(fixture,'FIXTURE')]]
 for fr,(hw,ps,tm) in enumerate(motions,1):
  bm={k:v.copy() for k,v in idle.items()};a=bm['upper_arm.L'].translation;w=base.inverted()@hw@ps['palm.L'].translation
  e=arm(a,w,V((-.50,.10,1.0)),l1,l2)
  bm['upper_arm.L']=orient(a,e);bm['forearm.L']=orient(e,w);bm['hand.L']=base.inverted()@hw@ps['palm.L']
  key_pose(body,bm,fr);key_obj(hand,hw,fr);key_pose(hand,ps,fr);key_obj(fixture,tm,fr)
 for a in acts:
  for fc in a.fcurves:
   for k in fc.keyframe_points:k.interpolation='LINEAR'
 return {'id':name,'frames':len(motions),'base':[list(row) for row in base],'actions':[a.name for a in acts],'fixture':fixture.name,'reach_margin_m':margin}
clips=[]
for sl in g['terminal']['slots']:
 x,y=f['center'];sx=sl['xy'];sy=y-(sx[0]/100-.5)*1.20;sz=f['panel_z'][0]+(1-sx[1]/100)*.68
 shift=Matrix.Translation(V((0,sy-seat.translation.y,sz-seat.translation.z)))
 for kind in ['place','rotate','remove']:
  motions=[]
  for k in range(1,38):
   h,ps,t=spec(kind,k);motions.append((shift@h,ps,shift@t))
  clips.append(bake(f'R19_S{sl["id"]:02}_{kind}',motions,sy,token))
# Switch contact: align the R18 index/thumb opposing grip to the toggle's side surfaces.
# Real switch proxy dimensions .045 x .018 x .065; .017/.018 pad-center lateral separation.
griph,gripps,gript=samples[74]
# R12 local token Y lateral, transformed to world -Y; token +Z points toward panel.
# Place grip center on front of toggle x face, then follow fixture's actual angle.
localGrip=V((0,0,-.012));gripcenter=gript@localGrip
neutral=Matrix.Translation(V((switch0.translation.x-.024,switch0.translation.y,switch0.translation.z))-gripcenter)@griph
for kind in ['on','off']:
 motions=[]
 for k in range(1,21):
  alpha=max(0,min(1,(k-10)/4));alpha=alpha*alpha*(3-2*alpha)
  if kind=='off':alpha=1-alpha
  tm=Matrix.Translation(switch0.translation)@switch0.to_quaternion().slerp(switch1.to_quaternion(),alpha).to_matrix().to_4x4()
  follow=tm@switch0.inverted()
  # reach and withdraw backwards by 45mm while fixture is stationary.
  ext=.045*(1-max(0,min(1,(k-1)/6)))+.045*max(0,min(1,(k-14)/6))
  hw=Matrix.Translation(V((-ext,0,0)))@follow@neutral
  motions.append((hw,gripps,tm))
 clips.append(bake('R19_POWER_'+kind,motions,switch0.translation.y,toggle,True))
# Preserve original fixture action and reset token to separate review clip for opening the file.
# Do not change source action curves, hook only the candidate copies in this file.
assert all(signature(bpy.data.actions[k])==v for k,v in old.items())
(p/'clips.json').write_text(json.dumps({'status':'candidate standalone action library; not final skin or runtime','source_actions_preserved':len(old),'clips':clips},indent=2)+'\n')
# Separate action selection (fixture switch restored except for switch clip)
c=clips[0];body.matrix_world=Matrix(c['base'])
for obj,n in zip([body,hand,token],c['actions']):obj.animation_data.action=bpy.data.actions[n]
toggle.animation_data.action=bpy.data.actions['FIXTURE_M19_Terminal_Toggle_Proxy'];s.frame_start=1;s.frame_end=37;s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=str(p/'terminal-motion-study.blend'))
print('BAKED',len(clips),'min reach',min(c['reach_margin_m'] for c in clips),flush=True)
