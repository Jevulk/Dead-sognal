"""R15 visual-only PBR materials and lighting pass for the existing Hawthorne physical scene.
Run: blender -b ../m19-physical/hawthorne-physical.blend -t 4 --python materials.py
No canonical geometry edits. No external textures or paid generation.
"""
import bpy, math, json, hashlib
from pathlib import Path
from mathutils import Vector
p=Path(__file__).resolve().parent
g=json.loads((p.parent/'m19-physical/geometry.json').read_text())
layout=json.loads((p.parent/'m19-scale/layout.json').read_text())
scene=bpy.context.scene
scene.frame_set(1)
def signature(o):
 return (tuple(round(v,6) for row in o.matrix_world for v in row),o.type,len(o.data.vertices) if o.type=='MESH' else None)
original={o.name:signature(o) for o in bpy.data.objects}
assert len([o for o in bpy.data.objects if o.name.startswith('Socket ') and 'bezel' in o.name])==9
assert len([o for o in bpy.data.objects if o.name.startswith('Token ') and len(o.name)==7])==9
def material(name,lo,hi,rough,metal=0,scale=4,bump=.018,fine=75):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=(*hi,1);n=m.node_tree.nodes;l=m.node_tree.links;bs=n.get('Principled BSDF')
 bs.inputs['Roughness'].default_value=rough;bs.inputs['Metallic'].default_value=metal
 tc=n.new('ShaderNodeTexCoord');noise=n.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=scale;noise.inputs['Detail'].default_value=4
 l.new(tc.outputs['Object'],noise.inputs['Vector'])
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.18;ramp.color_ramp.elements[0].color=(*lo,1);ramp.color_ramp.elements[1].position=.82;ramp.color_ramp.elements[1].color=(*hi,1)
 l.new(noise.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs[0],bs.inputs['Base Color'])
 grain=n.new('ShaderNodeTexNoise');grain.inputs['Scale'].default_value=fine;grain.inputs['Detail'].default_value=2;l.new(tc.outputs['Object'],grain.inputs['Vector'])
 b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.32;b.inputs['Distance'].default_value=bump;l.new(grain.outputs['Fac'],b.inputs['Height']);l.new(b.outputs['Normal'],bs.inputs['Normal'])
 return m
concrete=material('R15 damp cast concrete',(.095,.102,.093),(.43,.43,.37),.82,scale=1.6,bump=.025)
floor=material('R15 worn industrial concrete',(.055,.061,.055),(.26,.27,.23),.64,scale=2.0,bump=.012)
steel=material('R15 aged olive enamel',(.055,.067,.056),(.24,.29,.21),.54,.40,scale=5,bump=.006)
dark=material('R15 soot-dark painted steel',(.016,.021,.019),(.095,.115,.099),.47,.42,scale=8,bump=.004)
nickel=material('R15 scuffed nickel',(.18,.19,.17),(.58,.57,.5),.35,.78,scale=12,bump=.002)
wood=material('R15 scarred workbench timber',(.045,.027,.014),(.28,.17,.083),.70,scale=6,bump=.015)
brass=material('R15 tarnished brass',(.22,.13,.033),(.59,.40,.12),.46,.72,scale=7,bump=.002)
asphalt=material('R15 weathered crest surface',(.025,.03,.028),(.13,.145,.125),.86,scale=1.6,bump=.02)
bank=material('R15 scrub bank earth',(.045,.059,.025),(.18,.20,.095),.9,scale=.13,bump=.13,fine=8)
water=material('R15 moving water surface',(.008,.037,.05),(.023,.085,.10),.17,scale=.25,bump=.045,fine=2.0)
ws=water.node_tree.nodes.get('Principled BSDF');ws.inputs['IOR'].default_value=1.333
# Animate only the procedural grain coordinates; no simulated inundation or geographic changes.
nodes=water.node_tree.nodes;links=water.node_tree.links;tc=next(n for n in nodes if n.type=='TEX_COORD');mapping=nodes.new('ShaderNodeMapping');links.new(tc.outputs['Object'],mapping.inputs['Vector'])
for n in nodes:
 if n.type=='TEX_NOISE':links.new(mapping.outputs['Vector'],n.inputs['Vector'])
mapping.inputs['Location'].default_value=(0,0,0);mapping.inputs['Location'].keyframe_insert(data_path='default_value',frame=1)
mapping.inputs['Location'].default_value=(.65,.23,0);mapping.inputs['Location'].keyframe_insert(data_path='default_value',frame=121)
for f in water.node_tree.animation_data.action.fcurves:
 for k in f.keyframe_points:k.interpolation='LINEAR'
replacement={'Aged olive steel':steel,'Recessed charcoal':dark,'Stamped nickel':nickel,'Etched amber':brass,'Concrete':concrete,'Worn paving':floor,'Utility wood':wood}
for o in bpy.data.objects:
 if o.type not in ('MESH','FONT'):continue
 for slot in o.material_slots:
  if slot.material and slot.material.name in replacement:slot.material=replacement[slot.material.name]
 if o.name in ['Floor C','Floor R','Floor F','Floor L','Floor A','Floor NA','Floor NE','Floor FE']:o.data.materials[0]=asphalt
# Suppress original wall meshes only in render copy; rebuild an equivalent union
# from unchanged source intervals to avoid coincident faces across adjacent rooms.
duplicates=[o.name for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Wall ')]
for name in duplicates:bpy.data.objects[name].hide_render=True
# Additional render-only dressing is explicitly marked, separate from collision/approved props.
col=bpy.data.collections.new('R15 VISUAL CANDIDATES - noncollision');scene.collection.children.link(col)
def own(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o['status']='visual study only; no gameplay collision or approval';return o
def cube(name,loc,dim,mat,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name='R15 '+name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
 if bevel:
  modifier=o.modifiers.new('Soft industrial edges','BEVEL');modifier.width=bevel;modifier.segments=2;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return own(o)
# Draw physically equivalent wall union, including different room heights.
groups={}
for w in g['walls']:groups.setdefault((w['axis'],w['fixed']),[]).append(w)
for (axis,f),walls in groups.items():
 edges=sorted({v for w in walls for v in (w['lo'],w['hi'])})
 spans=[]
 for a,b in zip(edges,edges[1:]):
  h=max([w['height'] for w in walls if w['lo']<=(a+b)/2<=w['hi']] or [0])
  if h<=0:continue
  if spans and spans[-1][1]==a and spans[-1][2]==h:spans[-1]=(spans[-1][0],b,h)
  else:spans.append((a,b,h))
 for a,b,h in spans:
  loc=(f,(a+b)/2,h/2) if axis=='x' else ((a+b)/2,f,h/2)
  dim=(.16,b-a,h) if axis=='x' else (b-a,.16,h)
  cube('render wall union',loc,dim,concrete)
def pipe(name,a,b,r,mat):
 a,b=Vector(a),Vector(b);v=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=v.length,location=(a+b)/2);o=bpy.context.object;o.name='R15 '+name;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.data.materials.append(mat)
 for face in o.data.polygons:face.use_smooth=True
 return own(o)
def area(name,loc,target,power,color,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name='R15 '+name;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();o.data.energy=power;o.data.color=color;o.data.shape='DISK';o.data.size=size;return own(o)
em=bpy.data.materials.new('R15 frosted working industrial lamp');em.use_nodes=True;bs=em.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=(.7,.71,.62,1);bs.inputs['Emission Color'].default_value=(1,.87,.62,1);bs.inputs['Emission Strength'].default_value=3
for room in g['rooms']:
 if room['height']<2:continue
 a,b,c,d=room['rect'];h=room['height'];cx=(a+c)/2;cy=(b+d)/2
 # Ceilings occupy only the top of the existing volume.
 cube('ceiling '+room['id'],(cx,cy,h+.10),(c-a,d-b,.20),concrete)
 for yy in ([cy] if d-b<15 else [b+(d-b)*.25,b+(d-b)*.75]):
  cube('luminaire housing '+room['id'],(cx,yy,h-.18),(1.45,.3,.12),dark,.025)
  cube('lamp lens '+room['id'],(cx,yy,h-.25),(1.25,.22,.05),em,.01)
  area('overhead '+room['id'],(cx,yy,h-.30),(cx,yy,0),1800 if room['id']!='P' else 5000,(1,.88,.72),2.3)
 # High surface-mounted service conduits end inside room perimeter, clear of doorway heights.
 for k in range(2):
  zz=h-.45-k*.15
  pipe('upper service conduit '+room['id'],(a+.22,b+.23,zz),(c-.22,b+.23,zz),.035,steel)
# Warm but restrained practicals, no invented windows.
area('relay task light',(220.0,-9.0,2.8),(223.55,-8.9,1.65),420,(.79,.86,1),1.4)
area('workshop practical',(-42,-13,2.6),(-42,-15,.8),650,(1,.79,.52),1.2)
area('shelter ambient',(-40,-30,2.8),(-40,-29,.6),420,(1,.83,.65),2)
# Workshop tools on existing prop surface; never cover token H at the middle.
for i in range(3):
 pipe('bench tool shaft '+str(i),(-42.29,-15.18+i*.085,.907),(-42.12,-15.18+i*.085,.907),.011,nickel)
# Candidate high-level powerhouse equipment, above movement/actor clearance; ground remains unchanged.
for y in [-31,-23,-14]:
 pipe('upper industrial pipe',(-24.3,y,5.7),(-3.8,y,5.7),.24,steel)
 for x in [-20,-13,-6]:pipe('pipe coupling',(x-.09,y,5.7),(x+.09,y,5.7),.29,dark)
for x in [-20,-10]:
 cube('upper steel beam',(x,-22.5,7.5),(.32,26.5,.48),dark,.025)
# Exterior visual mass based on R10/R11 blockout; lower top 0.22m to avoid coplanar floor faces in render study only.
cube('dam body proxy',(100,0,-25.11),(200,9,49.78),concrete)
cube('upstream reservoir proxy',(100,50,-10),(200,90,.2),water)
cube('downstream water proxy',(100,-35,-50),(200,60,.2),water)
cube('near bank proxy',(-35,0,-25.11),(70,80,49.78),bank)
cube('far bank proxy',(222,0,-25.11),(44,80,49.78),bank)
bpy.ops.object.light_add(type='SUN',location=(30,50,70));sun=bpy.context.object;sun.name='R15 summer overcast directional';sun.rotation_euler=(math.radians(28),math.radians(-20),math.radians(-25));sun.data.energy=1.25;sun.data.angle=math.radians(16);own(sun)
scene.world.use_nodes=True;bg=scene.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.35,.41,.48,1);bg.inputs[1].default_value=.45
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.cycles.max_bounces=5
scene.render.resolution_x=640;scene.render.resolution_y=400;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=87
scene.view_settings.view_transform='AgX';scene.view_settings.exposure=.0
camera=scene.camera
assert all(signature(bpy.data.objects[n])==s for n,s in original.items()),'Original geometry/transform changed'
scene.frame_set(1)
# Reusable, independent render views; retain previous scene safety.
views={
 'communications':((217.8,-11.0,1.67),(223.46,-8.9,1.52),32),
 'workshop':((-46.7,-20.1,1.65),(-36.3,-12.6,1.32),28),
 'powerhouse':((-23.3,-29,1.68),(-7.2,-14,4.5),24),
 'safe-room':((-46.5,-34.5,1.65),(-35.2,-26.4,1.4),28),
 'crest':((5,-2.5,1.7),(125,1,-1.1),27)
}
# Camera is part of original scene; use a new camera rather than mutate it.
bpy.ops.object.camera_add();camera=own(bpy.context.object);camera.name='R15 review camera';scene.camera=camera
for name,(loc,target,lens) in views.items():
 camera.location=loc;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=lens;scene.render.filepath=str(p/(name+'.jpg'));bpy.ops.render.render(write_still=True)
# Save with primary communications review camera active.
loc,target,lens=views['communications'];camera.location=loc;camera.rotation_euler=(Vector(target)-camera.location).to_track_quat('-Z','Y').to_euler();camera.data.lens=lens
assert all(signature(bpy.data.objects[n])==s for n,s in original.items())
bpy.ops.wm.save_as_mainfile(filepath=str(p/'hawthorne-environment-study.blend'))
audit={'status':'candidate procedural visual study, not approved production art','source_geometry_sha256':hashlib.sha256((p.parent/'m19-physical/geometry.json').read_bytes()).hexdigest(),'source_scene_sha256':hashlib.sha256((p.parent/'m19-physical/hawthorne-physical.blend').read_bytes()).hexdigest(),'original_objects_preserved':len(original),'nine_tokens_preserved':True,'new_candidate_objects':len(col.objects),'rendered_views':list(views),'original_walls_hidden_render_only':len(duplicates),'render_wall_union':True,'water_material_motion_frames':[1,121],'limitations':['no full actor or production runtime','decorative additions not collision-tested or approved','exterior water level reused from provisional blockout; render-only mass tops lowered 0.22m to avoid coincident floors','still images; animated flow not visually verified']}
(p/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print('R15 AUDIT',audit)
