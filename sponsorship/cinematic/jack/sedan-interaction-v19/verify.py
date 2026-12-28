"""Independent reopen of saved body and hinge data; marker tests and sampled geometry only."""
import bpy,sys,json,hashlib,math
from pathlib import Path
from mathutils import Vector as V
root=Path(__file__).resolve().parent;sys.path.insert(0,str(root))
from vehicle import state,MODES,HINGE,DOOR_LENGTH,SIDE,handle
rig=bpy.data.objects['Jack_Motion_Proxy'];sc=bpy.context.scene;door=bpy.data.objects['V19_Door_Hinge']
def sig(a):return hashlib.sha256(repr([(f.data_path,f.array_index,[(tuple(k.co),k.interpolation) for k in f.keyframe_points]) for f in a.fcurves]).encode()).hexdigest()
old=json.loads((root/'baseline-signatures.json').read_text());assert len(bpy.data.actions)==78 and all(sig(bpy.data.actions[k])==v for k,v in old.items())
audit={};preview=[];ends={}
for mode,d in MODES.items():
 rig.animation_data.action=bpy.data.actions['BODY_Sedan_'+mode+'_v19'];frames=round(d['duration']*25);N=frames*8
 maxpose=maxcontact=maxangle=maxhinge=maxdrift=seaterr=0.;doorclear=10.;sill=10.;roof=10.;rear=10.;front=10.;seen=set();prev=None;events={};markers={}
 for i in range(N+1):
  f=1+i/8;t=i/N;sc.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
  b,inf=state(t,mode);actual={k:[list(rig.pose.bones[k].head),list(rig.pose.bones[k].tail)] for k in b}
  angle=rig['vehicle_door_angle'];maxangle=max(maxangle,abs(angle-inf['angle']));maxhinge=max(maxhinge,abs(door.evaluated_get(bpy.context.evaluated_depsgraph_get()).rotation_euler.z+angle))
  maxpose=max(maxpose,max((V(actual[k][j])-b[k][j]).length for k in b for j in (0,1)))
  for k,kind in inf['contacts'].items():
   part,s=k.split('_');a,c=map(V,actual[part+'.'+s]);direction=(c-a).normalized()
   marker=a+direction*.10+(V((0,0,-.0775)) if part=='foot' else V((0,0,0)));markers[k]=list(marker)
   if kind!='none':
    seen.add(kind);events.setdefault(kind,[t,t])[1]=t
    expected=handle(angle,kind=='inner_handle') if 'handle' in kind else V(inf['targets'][k])
    maxcontact=max(maxcontact,(marker-expected).length)
    if prev and prev[0][k]==kind and kind in ('ground','floor'):maxdrift=max(maxdrift,(marker-V(prev[1][k])).length)
  hip=V(actual['spine'][0]);seat=hip-V((0,0,.09))
  if inf['seat_contact']:seaterr=max(seaterr,abs(seat.z-.55));assert -.715<seat.x<-.265 and -.25<seat.y<.21
  dv=V((-math.sin(angle),-math.cos(angle),0))
  for k,(a,c) in actual.items():
   a,c=V(a),V(c)
   if not k.startswith('hand') and (a.x-SIDE)*(c.x-SIDE)<0:
    q=a+(c-a)*(SIDE-a.x)/(c.x-a.x)
    sill=min(sill,q.z-.33);roof=min(roof,1.465-q.z);rear=min(rear,q.y-(-.59));front=min(front,.65-q.y)
   if k.startswith(('hand','forearm')):continue
   for j in range(11):
    q=a+(c-a)*j/10;v=q-HINGE;r=v.dot(dv)
    if 0<r<DOOR_LENGTH and .32<q.z<1.14:doorclear=min(doorclear,abs(v.x*dv.y-v.y*dv.x))
  if i%8==0:preview.append({'mode':mode,'t':t,'seconds':(f-1)/25,'bones':actual,'markers':dict(markers),'contacts':inf['contacts'],'door_angle':angle,'seat_contact':inf['seat_contact']})
  if i==0 or i==N:ends[mode+str(i==N)]=actual
  prev=(inf['contacts'],dict(markers))
 assert maxpose<.006 and maxcontact<.005 and maxdrift<.005 and maxangle<.001 and maxhinge<.001
 assert min(sill,roof,rear,front,doorclear)>.025 and seaterr<.003,(mode,sill,roof,rear,front,doorclear,seaterr)
 assert seen=={'ground','floor','outer_handle','inner_handle'}
 audit[mode]={'samples':N+1,'duration_seconds':frames/25,'max_pose_error_m':maxpose,'max_contact_error_m':maxcontact,'max_planted_foot_drift_m':maxdrift,'max_angle_error_rad':maxangle,'max_hinge_driver_error_rad':maxhinge,'max_seat_marker_height_error_m':seaterr,'sampled_door_panel_centerline_margin_m':doorclear,'doorway_centerline_margins_m':{'sill':sill,'roof':roof,'rear':rear,'front':front},'contact_intervals_normalized':events,'support_types':sorted(seen)}
join=max((V(ends['EntryTrue'][k][j])-V(ends['ExitFalse'][k][j])).length for k in ends['EntryTrue'] for j in (0,1));assert join<.001
out={'status':'PASS: reopened marker, hinge and sampled centerline tests only','existing_actions_unchanged':76,'new_provisional_actions':2,'total_actions':78,'entry_exit_join_error_m':join,'actions':audit,'limitations':['illustrative sedan dimensions, no final vehicle asset','exit reuses reversed entry transfer; independent exit acting and locomotion blending open','hand markers are not skinned grips; no forces, seat/suspension compression, swept-volume mesh collision, photoreal likeness or gameplay verification']}
(root/'vehicle-audit.json').write_text(json.dumps(out,indent=2)+'\n');(root/'saved-preview.json').write_text(json.dumps(preview));print(json.dumps(out))
