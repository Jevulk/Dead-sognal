"""R21 safe-room extraction and source V27 rigid-body mesh/motion sampling."""
import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector as V,Matrix
p=Path(__file__).resolve().parent;s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
origin=V((-40,-30,0))
def mesh(o,world=False,decimate=False):
 if decimate and len(o.data.polygons)>45:
  mod=o.modifiers.new('R21 technical export simplification','DECIMATE');mod.ratio=max(.04,min(1,45/len(o.data.polygons)))
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=ev.to_mesh();me.calc_loop_triangles()
 vertices=[list((o.matrix_world@v.co-origin) if world else v.co) for v in me.vertices]
 c=list(o.data.materials[0].diffuse_color[:3]) if o.data.materials and o.data.materials[0] else [.45,.45,.45]
 out={'name':o.name,'v':[[round(x,4) for x in v] for v in vertices],'t':[list(t.vertices) for t in me.loop_triangles],'c':[round(x,3) for x in c]};ev.to_mesh_clear();return out
room=[]
for o in list(s.objects):
 if o.type!='MESH' or o.hide_render:continue
 vs=[o.matrix_world@V(v) for v in o.bound_box];lo=[min(v[i] for v in vs) for i in range(3)];hi=[max(v[i] for v in vs) for i in range(3)]
 if hi[0]>=-48.2 and lo[0]<=-32.8 and hi[1]>=-36.2 and lo[1]<=-24.8 and hi[2]>=0 and lo[2]<3.6:room.append(mesh(o,True))
src=p.parent/'jack-hand-v27/DEAD-SIGNAL-Jack-Anatomical-Left-Hand-v27.blend';sha=hashlib.sha256(src.read_bytes()).hexdigest();assert sha=='f55408079127b9886a60c9fe73a1534539fae4ca461e3b3f4f9e7dc288244373'
names=['Jack_Motion_Proxy','Brow L','Brow R','Cheek L','Cheek R','Eye L','Eye R','Gaze L','Gaze R','Head neutral geometry','Joint forearm.L','Joint forearm.R','Joint shin.L','Joint shin.R','Joint thigh.L','Joint thigh.R','Joint upper_arm.L','Joint upper_arm.R','Lower lip center','Mouth corner -1','Mouth corner 1','Proxy chest','Proxy foot.L','Proxy foot.R','Proxy forearm.L','Proxy forearm.R','Proxy hand.L','Proxy hand.R','Proxy neck','Proxy shin.L','Proxy shin.R','Proxy spine','Proxy thigh.L','Proxy thigh.R','Proxy upper_arm.L','Proxy upper_arm.R','Upper lip center']
with bpy.data.libraries.load(str(src),link=False) as (a,b):b.objects=list(names);b.actions=['BODY_Walk','BODY_Idle']
for o in b.objects:s.collection.objects.link(o)
r=bpy.data.objects[names[0]];r.animation_data_clear();r.animation_data_create();parts=[bpy.data.objects[n] for n in names[1:]]
for o in parts:
 if o.animation_data:o.animation_data_clear()
meshes=[mesh(o,False,True) for o in parts]
def sig(a):return hashlib.sha256(repr([(fc.data_path,fc.array_index,[(tuple(k.co),k.interpolation) for k in fc.keyframe_points]) for fc in a.fcurves]).encode()).hexdigest()
actions={n:sig(bpy.data.actions[n]) for n in ['BODY_Walk','BODY_Idle']}
def mat(o,offset):
 m=Matrix.Translation(-offset)@o.matrix_world;return [round(m[i][j],5) for i in range(3) for j in range(4)]
walk=[];r.animation_data.action=bpy.data.actions['BODY_Walk'];s.frame_set(28);bpy.context.view_layer.update()
for f in range(2,28):
 s.frame_set(f);bpy.context.view_layer.update();v=r.matrix_world@r.pose.bones['spine'].head
 walk.append([mat(o,V((v.x,v.y,0))) for o in parts])
r.animation_data.action=bpy.data.actions['BODY_Idle'];s.frame_set(24);bpy.context.view_layer.update();idle=[mat(o,V((0,0,0))) for o in parts]
assert actions=={n:sig(bpy.data.actions[n]) for n in actions}
data={'origin':list(origin),'room':room,'body':meshes,'idle':idle,'walk':walk,'source_actor_sha256':sha,'source_actions':actions,'status':'R16 room export and V27 technical character; not final art'}
(p/'asset.js').write_text('const M19_3D_ASSET='+json.dumps(data,separators=(',',':'))+';\nif(typeof module!=="undefined")module.exports=M19_3D_ASSET;\n')
audit={'room_meshes':len(room),'room_triangles':sum(len(o['t']) for o in room),'body_parts':len(meshes),'body_triangles':sum(len(o['t']) for o in meshes),'walk_frames':len(walk),'source_actions':actions,'source_sha256':sha,'scope':'derivative geometry only; original sources unchanged'}
(p/'export-audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(audit)
