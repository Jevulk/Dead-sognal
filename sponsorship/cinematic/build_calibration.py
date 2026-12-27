"""Run inside Blender, loading existing private Watcher rig. No source file is overwritten."""
import bpy, math, json, sys
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;s.frame_set(37);bpy.context.view_layer.update()
root=next(o for o in s.objects if o.name.startswith('Watcher silhouette'))
keep={root,*root.children_recursive}
# All values are provisional calibration assumptions, not canon engineering dimensions.
jack_h=1.80;van_h=2.30;watcher_h=jack_h
root.animation_data_clear();root.rotation_euler=(0,0,0);root.location=(0,0,0)
for o in list(s.objects):
 if o not in keep:bpy.data.objects.remove(o,do_unlink=True)
for o in list(root.children_recursive):
 if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
s.use_nodes=False;s.render.film_transparent=False;s.unit_settings.system='METRIC';s.unit_settings.scale_length=1

def bounds():
 bpy.context.view_layer.update();pts=[o.matrix_world@Vector(c) for o in root.children_recursive if o.type=='MESH' and not o.hide_render for c in o.bound_box];return [min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]
lo,hi=bounds();factor=watcher_h/(hi[2]-lo[2]);root.scale=root.scale*factor;lo,hi=bounds();root.location=(-1.65,0,-lo[2]);lo,hi=bounds()

def mat(n,c):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);return m
human=mat('UNAPPROVED stand-in scale marker',(.15,.22,.28));van=mat('UNAPPROVED vehicle bounding box',(.46,.47,.50));ground=mat('neutral stage',(.19,.21,.23));grid=mat('metre calibration grid',(.10,.11,.12))
def cube(n,loc,dim,m):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m);return o
# Standing human and vehicle boxes on the exact same physical plane. These are not final visual assets.
cube('Jack standing height marker — NOT likeness',(0,0,jack_h/2),(.48,.35,jack_h),human)
cube('Van height marker — NOT final van',(2.05,0,van_h/2),(1.9,1.6,van_h),van)
cube('shared ground plane',(0,0,-.04),(15,12,.08),ground)
for i in range(-5,6):cube('metre grid',(i,0,.002),(.012,10,.004),grid)
for i in range(-5,6):cube('metre grid',(0,i,.002),(11,.012,.004),grid)
def aim(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.object.camera_add(location=(.3,-9,1.15));cam=bpy.context.object;cam.name='same-plane calibration camera';aim(cam,(.1,0,1.15));cam.data.type='ORTHO';cam.data.ortho_scale=6.65;s.camera=cam
bpy.ops.object.light_add(type='AREA',location=(-3,-4,6));light=bpy.context.object;light.data.energy=450;light.data.shape='DISK';light.data.size=5;aim(light,(0,0,1))
bpy.ops.object.light_add(type='AREA',location=(3,2,4));light=bpy.context.object;light.data.energy=300;light.data.size=5;aim(light,(0,0,1))
s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.25,.25,.25,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.4
s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False;s.render.resolution_x=640;s.render.resolution_y=360;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB';s.render.threads_mode='FIXED';s.render.threads=4
s['calibration_notice']='PROVISIONAL STAGING ONLY. Equal standing-height visual reference; no approved numerical dimensions or character/vehicle asset.'
s['calibration_approval']='CPS-001; production workflow approved, scale values not approved.'
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [];out=Path(args[0]).resolve() if args else Path.cwd();out.mkdir(parents=True,exist_ok=True);s.render.filepath=str(out/'scale-review.png');s.frame_start=1;s.frame_end=120
actual=hi[2]-lo[2];report={'units':'metres (staging assumption only)','watcher_height':round(actual,4),'jack_marker_height':jack_h,'van_marker_height':van_h,'watcher_jack_ratio':round(actual/jack_h,4),'watcher_van_ratio':round(actual/van_h,4),'watcher_ground_z':round(lo[2],4),'ground_plane_z':0,'calibration_status':'measured provisional template; human visual approval pending','asset_status':'Watcher model remains provisional; Jack/van are geometric stand-ins','reference':'History.md B69/B71, approved six-view Watcher scale panel'}
assert abs(actual/jack_h-1)<.01 and abs(lo[2])<.01
(out/'scale-measurement.json').write_text(json.dumps(report,indent=2)+'\n');bpy.ops.wm.save_as_mainfile(filepath=str(out/'DEAD-SIGNAL-Scale-Calibration.blend'));bpy.ops.render.render(write_still=True)
