"""Generate a nonfunctional 3D massing proxy in Blender. Requires Blender 4.x.
Run blender -b -t 2 --python blockout.py. Does not modify any existing game asset.
"""
from pathlib import Path
import json, math
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parent
d=json.loads((root/'layout.json').read_text())
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def color(hex):
 return tuple(int(hex[i:i+2],16)/255 for i in (1,3,5))+(1,)
def cube(name,loc,dim,hex):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
 o=bpy.context.object;o.name=name;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 o.color=color(hex);return o
cube('Visual dam body - not structural engineering',(100,0,-25),(200,9,50),'#89969b')
cube('Upstream reservoir proxy',(100,50,-10),(200,90,0.2),'#326f8c')
cube('Downstream water proxy',(100,-35,-50),(200,60,0.2),'#396b80')
cube('Near bank visual mass',(-35,0,-25),(70,80,50),'#56634d')
cube('Far bank visual mass',(222,0,-25),(44,80,50),'#56634d')
for r in d['rooms']:
 x1,y1,x2,y2=r['rect'];h=r['height']
 cube(r['id']+' '+r['name'],((x1+x2)/2,(y1+y2)/2,h/2),(x2-x1,y2-y1,h),r['color'])
# Generic proxy person, not Jack model.
cube('Generic human reference 1.8m',(-55,-15,.9),(.6,.6,1.8),'#f3cb7e')
cube('Generic human reference far bank',(234,-3,.9),(.6,.6,1.8),'#f3cb7e')
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
bpy.ops.object.camera_add(location=(115,-270,210));cam=bpy.context.object;cam.rotation_euler=(Vector((90,0,-14))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=345;scene.camera=cam
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.light='STUDIO';scene.display.shading.color_type='OBJECT';scene.display.shading.show_shadows=True;scene.display.shading.show_cavity=True;scene.display.shading.cavity_type='BOTH'
scene.display.shading.background_type='WORLD';scene.world.color=(.06,.09,.11)
scene.render.resolution_x=1200;scene.render.resolution_y=700;scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.filepath=str(root/'massing-preview.png')
bpy.ops.wm.save_as_mainfile(filepath=str(root/'massing-preview.blend'))
bpy.ops.render.render(write_still=True)
