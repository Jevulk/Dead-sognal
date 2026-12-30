"""R16 nonfunctional fictional machinery art study on R15. Existing geometry unchanged.
blender -b ../m19-environment/hawthorne-environment-study.blend -t 4 --python model.py
"""
import bpy,math,json,hashlib
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent;c=json.loads((p/'candidate.json').read_text())
s=bpy.context.scene;s.frame_set(1);bpy.context.view_layer.update()
def sig(o):
 a=(tuple(round(v,6) for row in o.matrix_world for v in row),o.type)
 return a+(hashlib.sha256(repr([(tuple(round(vv,6) for vv in v.co)) for v in o.data.vertices]).encode()).hexdigest(),) if o.type=='MESH' else a
original={o.name:sig(o) for o in bpy.data.objects}
col=bpy.data.collections.new('R16 POWERHOUSE CANDIDATE');s.collection.children.link(col)
m=bpy.data.materials
steel=m['R15 aged olive enamel'];dark=m['R15 soot-dark painted steel'];nickel=m['R15 scuffed nickel'];concrete=m['R15 damp cast concrete'];brass=m['R15 tarnished brass']
def flat(name,color,rough,metal=0):
 a=m.new(name);a.use_nodes=True;b=a.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*color,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;return a
ochre=flat('R16 worn yellow maintenance rail',(.38,.25,.055),.65,.2)
black=flat('R16 dark fan cavities',(.012,.017,.015),.7,.12)
def own(o,n,mat=None):
 o.name='R16 '+n
 if mat:o.data.materials.append(mat)
 for group in list(o.users_collection):group.objects.unlink(o)
 col.objects.link(o);o['status']='fictional visual candidate, no functional machinery';return o
def box(n,loc,dim,mat,b=.02):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=own(bpy.context.object,n,mat);o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if b:mod=o.modifiers.new('soft cast edges','BEVEL');mod.width=b;mod.segments=2;o.modifiers.new('weighted normals','WEIGHTED_NORMAL')
 return o
def cylinder(n,a,b,r,mat,verts=32):
 a,b=Vector(a),Vector(b);v=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r,depth=v.length,location=(a+b)/2);o=own(bpy.context.object,n,mat);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
 for f in o.data.polygons:f.use_smooth=True
 return o
def label(n,txt,loc,mat):
 bpy.ops.object.text_add(location=loc,rotation=(math.pi/2,0,math.pi));o=own(bpy.context.object,n,mat);o.data.body=txt;o.data.align_x='CENTER';o.data.size=.19;return o
def group_parent(o,parent):
 mat=o.matrix_world.copy();o.parent=parent;o.matrix_world=mat
rotors=[]
for k,fp in enumerate(c['footprints'],1):
 a,b,d,e=fp['rect'];x=(a+d)/2;y=(b+e)/2
 box(f'unit {k} concrete foundation',(x,y,.15),(5.7,6.3,.30),concrete,.05)
 box(f'unit {k} base rails',(x,y,.42),(4.7,5.6,.25),dark,.04)
 # Oversized cast cylindrical industrial equipment silhouette, deliberately nonfunctional.
 cylinder(f'unit {k} main housing',(x,b+.95,1.55),(x,e-1.0,1.55),1.14,steel,64)
 for yy in [b+1.15,b+2.6,e-1.25]:
  cylinder(f'unit {k} bolted flange',(x,yy-.095,1.55),(x,yy+.095,1.55),1.23,dark,48)
  if yy==e-1.25:
   for i in range(12):
    q=i*math.tau/12;xx=x+1.13*math.cos(q);zz=1.55+1.13*math.sin(q)
    cylinder('flange fastener',(xx,yy+.105,zz),(xx,yy+.145,zz),.048,nickel,8)
 # Lengthwise casing fins and service cover.
 for i in range(10):
  q=i*math.tau/10;xx=x+1.13*math.cos(q);zz=1.55+1.13*math.sin(q)
  if zz>.52:
   cylinder('cast exterior rib',(xx,b+1.43,zz),(xx,e-1.48,zz),.062,steel,12)
 box('side access housing',(x+1.48,y,1.05),(.8,2.7,1.2),steel,.065)
 box('side access panel',(x+1.9,y,1.12),(.05,1.95,.75),dark,.025)
 box('side service cabinet',(x-1.83,y-.75,1.1),(1.28,2.0,1.65),steel,.065)
 for i in range(4):box('cabinet vent',(x-1.83,y+.27,1.45-i*.14),(.9,.07,.04),dark,.01)
 # Representative protected fan on forward face; no functional engineering data.
 cy=e-1.0;cz=1.55
 cylinder('fan ring',(x,cy,cz),(x,cy+.22,cz),.88,dark,48)
 cylinder('fan cavity',(x,cy+.205,cz),(x,cy+.23,cz),.77,black,48)
 bpy.ops.object.empty_add(type='PLAIN_AXES',location=(x,cy+.25,cz));rotor=own(bpy.context.object,f'unit {k} moving fan');rotors.append(rotor)
 for i in range(7):
  q=i*math.tau/7;xx=x+.40*math.cos(q);zz=cz+.40*math.sin(q)
  blade=box('fan blade',(xx,cy+.26,zz),(.62,.04,.135),nickel,.02);blade.rotation_euler.y=-q+.2;bpy.context.view_layer.update();group_parent(blade,rotor)
 cylinder('fan hub',(x,cy+.275,cz),(x,cy+.33,cz),.16,dark,24)
 # Front safety grille, leaving rotor visually visible between bars.
 for z in [cz-.57,cz-.38,cz-.19,cz,cz+.19,cz+.38,cz+.57]:
  leng=math.sqrt(max(.0,.76**2-(z-cz)**2));cylinder('protective grille',(x-leng,cy+.36,z),(x+leng,cy+.36,z),.017,dark,12)
 for xx in [x-.37,x+.37]:cylinder('protective vertical',(xx,cy+.36,cz-.63),(xx,cy+.36,cz+.63),.021,dark,12)
 box('unit identifier plate',(x,cy+.35,2.44),(.94,.04,.29),dark,.015)
 label('unit identifier',f'UNIT 0{k}',(x,cy+.378,2.37),nickel)
 # Dressing remains INSIDE tested footprint.
 for dx in [-2.55,2.55]:
  cylinder('low surface conduit',(x+dx,b+.45,.63),(x+dx,e-.45,.63),.085,steel,16)
  for yy in [b+1,b+3,e-1]:cylinder('conduit coupling',(x+dx,yy-.06,.63),(x+dx,yy+.06,.63),.104,dark,16)
for rotor in rotors:
 rotor.rotation_mode='XYZ';rotor.rotation_euler.y=0;rotor.keyframe_insert(data_path='rotation_euler',frame=1)
 rotor.rotation_euler.y=4*math.tau;rotor.keyframe_insert(data_path='rotation_euler',frame=121)
 for f in rotor.animation_data.action.fcurves:
  for k in f.keyframe_points:k.interpolation='LINEAR'
# Candidate high wall-supported catwalk; not navigable yet and no new ladder.
a,b,d,e=c['catwalk']['rect'];z=c['catwalk']['deck_z']
box('wall-supported maintenance deck',((a+d)/2,(b+e)/2,z),(d-a,e-b,.18),dark,.025)
for i in range(34):
 xx=a+.18+i*(d-a-.36)/33
 box('deck anti-slip crossbar',(xx,(b+e)/2,z+.103),(.035,e-b-.12,.025),nickel,.004)
for i in range(9):
 xx=a+.2+i*(d-a-.4)/8
 cylinder('wall-supported railing post',(xx,e-.07,z+.12),(xx,e-.07,z+1.15),.038,ochre,12)
 cylinder('cantilever brace',(xx,b+.1,z-.75),(xx,e-.13,z-.12),.08,dark,16)
for zz in [z+.60,z+1.15]:cylinder('service safety rail',(a+.1,e-.07,zz),(d-.1,e-.07,zz),.037,ochre,12)
# Add review lighting, not a new gameplay layout. Existing source objects are not modified.
def area(n,loc,target,energy,size,color):
 bpy.ops.object.light_add(type='AREA',location=loc);o=own(bpy.context.object,n);o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=energy;o.data.shape='DISK';o.data.size=size;o.data.color=color
area('soft practical fill',(-15,-24,5.7),(-15,-31,1.4),1200,4,(.82,.90,1))
area('warm unit light',(-7,-30,4.0),(-10,-31,1.8),450,2,(1,.79,.52))
s.frame_set(1);bpy.context.view_layer.update()
assert all(sig(bpy.data.objects[n])==v for n,v in original.items())
bpy.ops.object.camera_add();cam=own(bpy.context.object,'powerhouse camera');s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=48;s.cycles.use_denoising=False;s.cycles.max_bounces=5;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.view_settings.exposure=-.30
views=[('powerhouse-wide',(-23.4,-17.5,1.7),(-12.5,-31,2.3),24,760,460,48),('powerhouse-detail',(-16.1,-25.1,1.8),(-10.8,-30.9,1.7),35,640,420,32)]
for name,loc,target,lens,w,h,n in views:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens;s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=n;s.render.filepath=str(p/(name+'.jpg'));bpy.ops.render.render(write_still=True)
assert all(sig(bpy.data.objects[n])==v for n,v in original.items())
bpy.ops.wm.save_as_mainfile(filepath=str(p/'powerhouse-study.blend'))
a={'status':'candidate visual study','source_scene_sha256':hashlib.sha256((p.parent/'m19-environment/hawthorne-environment-study.blend').read_bytes()).hexdigest(),'preserved_source_object_count':len(original),'candidate_objects':len(col.objects),'fan_actions':len(rotors),'rendered_views':[v[0] for v in views],'candidate_footprints':c['footprints'],'limits':['no photoreal acceptance','no new accessible catwalk','no full character collision or combat cover behavior verified','fan keyframes authored, not cinematic playback verified']}
(p/'audit.json').write_text(json.dumps(a,indent=2)+'\n');print(a)
