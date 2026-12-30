"""Reusable visual-only Blender game environment, no real control system. blender -b -t 2 --python model.py."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector
p=Path(__file__).parent;d=json.loads((p/'geometry.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(n,col):
 m=bpy.data.materials.new(n);m.diffuse_color=(*col,1);return m
steel=mat('Aged olive steel',(.29,.34,.30));dark=mat('Recessed charcoal',(.07,.09,.08));metal=mat('Stamped nickel',(.57,.59,.55));brass=mat('Etched amber',(.69,.52,.24));concrete=mat('Concrete',(.44,.46,.43));floor=mat('Worn paving',(.28,.30,.28));wood=mat('Utility wood',(.36,.26,.17));green=mat('Green inactive lens',(.09,.27,.12));red=mat('Red inactive lens',(.34,.09,.07))
def apply(o,n,m):
 o.name=n;o.data.materials.append(m);o.color=m.diffuse_color;return o
def cube(n,loc,dim,m,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=apply(bpy.context.object,n,m);o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bevel:
  mod=o.modifiers.new('Worn rounded edges','BEVEL');mod.width=bevel;mod.segments=2;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def disc(n,loc,r,depth,m,vertical=True):
 bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=depth,location=loc,rotation=(0,math.pi/2,0) if vertical else (0,0,0));return apply(bpy.context.object,n,m)
def label(n,txt,loc,size,m):
 bpy.ops.object.text_add(location=loc,rotation=(math.pi/2,0,-math.pi/2));o=bpy.context.object;o.data.body=txt;o.data.size=size;o.data.align_x='CENTER';return apply(o,n,m)
for q in d['rooms']:
 a,b,c,e=q['rect'];cube('Floor '+q['id'],((a+c)/2,(b+e)/2,-.10),(c-a,e-b,.20),floor)
for w in d['walls']:
 axis=w['axis'];f=w['fixed'];a,b=w['lo'],w['hi'];h=w['height'];loc=(f,(a+b)/2,h/2) if axis=='x' else ((a+b)/2,f,h/2);dim=(.16,b-a,h) if axis=='x' else (b-a,.16,h);cube('Wall '+w['room'],loc,dim,concrete)
for n,o in d['openings'].items():
 if n in ['E5','E6']:continue
 # header only; no new opening or operational structure
 x,y=o['at'];axis=next((w['axis'] for w in d['walls'] if w['room'] in o['connects'] and w['fixed'] in [x,y]),'x')
 # existing walls define gaps; omit header where ambiguous.
# Wall-mounted fixture, flush against east wall with front toward room (west).
f=d['fixture'];x,y=f['center'];z=f['panel_center_z']
cube('Wall-mounted terminal enclosure',(x,y,z),(f['depth'],f['width'],f['height']),steel,.025)
cube('Inset terminal face',(x-.161,y,z),(.035,1.20,.68),dark,.011)
for a in [-.59,.59]:
 for b in [-.39,.39]:disc('Recessed enclosure fastener',(x-.156,y+a,z+b),.012,.007,metal)
# Decorative room-integrated mounting backplate; purely fictional visual dressing.
cube('Mounting surround',(223.905,y,z),(.03,1.36,.96),dark,.01)
cube('Communications workbench',(221.4,-7.7,.46),(1.05,1.65,.92),steel,.024)
cube('Workbench top',(221.4,-7.7,.94),(1.1,1.7,.07),wood,.012)

def panel(v):
 return (x-.19,y-(v[0]/100-.5)*1.20,f["panel_z"][0]+(1-v[1]/100)*.68)
def strip(n,a,b):
 pos1=Vector(panel(a));pos2=Vector(panel(b));pos1.x-=.004;pos2.x-=.004
 o=cube(n,(pos1+pos2)/2,(.008,.014,(pos2-pos1).length),brass);o.rotation_euler=(pos2-pos1).to_track_quat('Z','Y').to_euler()
for a,b in [([3,23],[68,23]),([68,23],[68,69]),([68,69],[3,69])]:strip('Engraved abstract connection',a,b)
for slot in d['terminal']['slots']:
 loc=panel(slot['xy']);disc('Socket %02d bezel'%slot['id'],loc,.059,.025,metal);disc('Socket %02d recess'%slot['id'],(loc[0]-.014,*loc[1:]),.051,.014,dark)
 cube('Index notch '+str(slot['id']),(loc[0]-.029,loc[1],loc[2]+.058),(.012,.009,.013),brass)
for name,m in [('green',green),('red',red)]:
 loc=panel(d['terminal']['terminal']['lamps'][name]);disc(name+' bezel',loc,.028,.03,metal);disc(name+' lens',(loc[0]-.022,*loc[1:]),.022,.028,m)
label('Green label','OK',(x-.194,y-.43,1.80),.025,metal);label('Red label','ERR',(x-.194,y-.52,1.80),.025,metal)
loc=panel(d['terminal']['terminal']['power']);disc('Switch base',loc,.039,.025,metal);toggle=cube('Power toggle',(loc[0]-.034,loc[1],loc[2]-.018),(.045,.018,.065),dark,.004)
# Fixture-only action; user switch event will trigger at detent. No animated hand claimed.
toggle.rotation_euler[1]=0;toggle.keyframe_insert(data_path='rotation_euler',frame=1);toggle.keyframe_insert(data_path='rotation_euler',frame=10);toggle.rotation_euler[1]=-.5;toggle.keyframe_insert(data_path='rotation_euler',frame=14);toggle.keyframe_insert(data_path='rotation_euler',frame=22);toggle.animation_data.action.name='FIXTURE_M19_Terminal_Toggle_Proxy'
label('Cabinet plate','HAWTHORNE  /  LINK RELAY',(x-.194,y+.22,1.98),.039,metal)
label('Bank A','BANK A',(x-.194,y+.48,1.71),.031,metal);label('Bank B','BANK B',(x-.194,y+.48,1.39),.031,metal)
label('Intermediate marker 1','TRIANGLE',(x-.194,y-.075,1.89),.018,brass);label('Intermediate marker 2','SQUARE',(x-.194,y-.075,1.46),.018,brass)
# All nine unique props at approved locations; visible disc inside/at prop for technical review.
tokens={}
for t in d['props']:
 a,b=t['xy'];h=t['height'];cube(t['name'],(a,b,h/2),(.76,.55,h),wood if t['id'] in ['H','C','G','I'] else steel,.025)
 o=disc('Token '+t['id'],(a,b,h+.017),.051,.012,metal,False);tokens[t['id']]=o
 # stamp direction/index mark as separate child to keep unique instance movable
 mark=cube('Token '+t['id']+' stamped notch',(a,b+.039,h+.026),(.010,.012,.005),dark);mark.parent=o;mark.matrix_parent_inverse=o.matrix_world.inverted()
 # Two distinct stamped glyphs at authored local orientation; visual-only.
 td=next(v for v in d['terminal']['tokens'] if v['id']==t['id'])
 for side,glyph in [(td['entry'],td['inGlyph']),(td['exit'],td['outGlyph'])]:
  dirs=[(0,1),(1,0),(0,-1),(-1,0)];dx,dy=dirs[side]
  bpy.ops.object.text_add(location=(a+dx*.028,b+dy*.028,h+.024))
  stamp=apply(bpy.context.object,'Token '+t['id']+' glyph '+glyph,dark);stamp.data.body={'A':'○=','B':'△≡','wave':'≈','ring':'○','triangle':'△','cross':'+','square':'□','star':'✦'}[glyph];stamp.data.size=.018;stamp.data.align_x='CENTER';stamp.data.align_y='CENTER';stamp.parent=o;stamp.matrix_parent_inverse=o.matrix_world.inverted()
# 3D reusable prop mesh and contact targets (not a hand animation).
for n,q in [('Grip target',(-.13,0,0)),('Seat target',(0,0,0)),('Release target',(-.09,0,.04))]:
 bpy.ops.object.empty_add(type='PLAIN_AXES',location=(x-.21+q[0],y+q[1],z+q[2]));bpy.context.object.name=n
# Camera in D looking toward the console, no walls removed for this closeup.
scene=bpy.context.scene;scene.unit_settings.system='METRIC';scene.frame_set(1)
bpy.ops.object.camera_add(location=(220.7,-10.9,1.70));cam=bpy.context.object;cam.rotation_euler=(Vector((x,y,z))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=43;scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH';sh=scene.display.shading;sh.light='STUDIO';sh.color_type='MATERIAL';sh.show_shadows=True;sh.show_cavity=True;sh.cavity_type='BOTH';sh.background_type='WORLD';scene.world.color=(.07,.09,.10)
scene.render.resolution_x=1000;scene.render.resolution_y=700;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=88
scene.render.filepath=str(p/'terminal-preview.jpg');bpy.ops.wm.save_as_mainfile(filepath=str(p/'hawthorne-physical.blend'));bpy.ops.render.render(write_still=True)
cam.location=(217.5,-12.5,1.65);cam.rotation_euler=(Vector((223.2,-8.5,1.20))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=35;scene.render.filepath=str(p/'wall-context.jpg');bpy.ops.render.render(write_still=True)
print('MODEL',len(bpy.data.objects),'objects',len(tokens),'recoverable tokens')
