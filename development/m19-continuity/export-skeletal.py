"""Export actual reopened R19 world-space skeletons as quantized delta samples; no rendering."""
import bpy,json,base64,math
from pathlib import Path
from mathutils import Matrix,Vector
p=Path(__file__).resolve().parent
source=p.parent/'m19-terminal-motion'
clips=json.loads((source/'clips.json').read_text())['clips']
g=json.loads((p.parent/'m19-physical/geometry.json').read_text())
origin=Vector((*g['fixture']['center'],0))
r=bpy.data.objects['Jack_Motion_Proxy'];h=bpy.data.objects['M19 V27-derived left hand']
body=[b.name for b in r.pose.bones if b.name not in ('root','hand.L')]
hand=[b.name for b in h.pose.bones]
names=body+hand
stride=(len(names)+2)*6
def varint(n):
 while n>=128:
  yield (n&127)|128;n>>=7
 yield n
def compress(values):
 out=bytearray();i=0
 while i<len(values):
  v=values[i]
  if not v:
   k=i+1
   while k<len(values) and not values[k]:k+=1
   out.append(0);out.extend(varint(k-i));i=k
  else:
   out.extend(varint(2*v if v>0 else -2*v-1));i+=1
 return base64.b64encode(out).decode()
data={};maxerr=0;frames=0
for clip in clips:
 t=bpy.data.objects[clip['fixture']]
 r.matrix_world=Matrix(clip['base'])
 for obj,name in zip((r,h,t),clip['actions']):obj.animation_data.action=bpy.data.actions[name]
 prev=[0]*stride;values=[]
 for fr in range(1,clip['frames']+1):
  bpy.context.scene.frame_set(fr);bpy.context.view_layer.update()
  seg=[]
  for obj,bones in [(r,body),(h,hand)]:
   for n in bones:
    b=obj.pose.bones[n];seg.extend([obj.matrix_world@b.head,obj.matrix_world@b.tail])
  # fixture axes with common origin; actual fixture orientation, not invented hand motion
  pos=t.matrix_world.translation;seg.extend([pos,t.matrix_world@Vector((0,.05,0)),pos,t.matrix_world@Vector((0,0,.05))])
  coords=[v for pt in seg for v in pt-origin]
  q=[round(v*10000) for v in coords]
  maxerr=max(maxerr,max(abs(x/10000-y) for x,y in zip(q,coords)))
  assert len(q)==stride
  values.extend(x-y for x,y in zip(q,prev));prev=q;frames+=1
 data[clip['id']]={'frames':clip['frames'],'samples':compress(values)}
result={'schema':1,'units_per_meter':10000,'body':body,'hand':hand,'stride':stride,'clips':data,'frames':frames,'max_component_quantization_m':maxerr}
(p/'skeletal-samples.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
print('EXPORTED',frames,'frames',len(names),'bones','max component quantization',maxerr)
