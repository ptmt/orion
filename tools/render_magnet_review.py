"""Render actual R0 coils and compare the cruise envelopes at the same camera."""
import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector
r0,layout,out=map(lambda s:Path(s).resolve(),sys.argv[sys.argv.index('--')+1:])
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(layout))
sys_scene=bpy.context.scene
with bpy.data.libraries.load(str(r0),link=False) as (src,dst):
    if len(src.scenes)!=1: raise ValueError(src.scenes)
    dst.scenes=src.scenes
rscene=dst.scenes[0]
rscene.name='R0 / actual A–D racetrack models'
def active(s):bpy.context.window.scene=s
active(rscene)
rcols={c.name[:2]:c for c in rscene.collection.children}
def camera(s,n,at,tgt,scale):
    d=bpy.data.cameras.new(n);d.type='ORTHO';d.ortho_scale=scale
    o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=at
    o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler()
    return o
def sun(s,n,at,tgt,p,c):
    d=bpy.data.lights.new(n,'SUN');d.energy=p;d.angle=.032;d.color=c
    o=bpy.data.objects.new(n,d);s.collection.objects.link(o);o.location=at
    o.rotation_euler=(Vector(tgt)-o.location).to_track_quat('-Z','Y').to_euler()
def settings(s,w,h):
    s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False
    for v in s.view_layers:v.cycles.use_denoising=False
    s.render.film_transparent=True;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.view_settings.view_transform='AgX'
def draw(s,n):
    active(s);s.render.filepath=str(out/(n+'.png'));bpy.ops.render.render(write_still=True)
settings(rscene,920,650)
for o in rscene.objects:
    if o.type=='LIGHT':o.hide_render=True
sun(rscene,'Key for geometry review',(-10,-8,16),(4,0,0),3,(1,.91,.78))
sun(rscene,'Fill for geometry review',(2,9,-3),(4,0,0),.75,(.56,.74,1))
rscene.camera=camera(rscene,'R17 / pair A isolated',(-9,-7,8),(3.25,0,0),17.6)
for k,c in rcols.items():
    c.hide_render=k not in ('05','10')
draw(rscene,'pair-a')
for k,c in rcols.items():
    c.hide_render=k not in ('01','02','03','04','05','06','07','08','10')
rscene.camera=camera(rscene,'R17 / A–D in the forebody',(-8,-27,20),(6.1,0,0),30)
draw(rscene,'mounts')
# Actual radial extent of the upper/lower packages; no interpretation as interception.
deps=bpy.context.evaluated_depsgraph_get()
data={}
for k in ('05','06','07','08'):
    a=[]
    for o in rcols[k].objects:
        if 'racetrack cryostat flange' not in o.name: continue
        ev=o.evaluated_get(deps)
        mesh=ev.to_mesh()
        a.extend(ev.matrix_world @ q.co for q in mesh.vertices)
        ev.to_mesh_clear()
    assert a
    data['ABCD'[int(k)-5]]={'max_radial_m': max(math.hypot(p.y,p.z) for p in a),'width_y_m':max(p.y for p in a)-min(p.y for p in a)}
active(sys_scene)
settings(sys_scene,1800,410)
camera0=next(o for o in sys_scene.objects if o.type=='CAMERA' and o.name.startswith('02'))
sys_scene.camera=camera0
a,b=4.10,4.605
theta=math.radians(1)
col=next(c for c in sys_scene.collection.children if c.name.startswith('04'))
deps=bpy.context.evaluated_depsgraph_get()
limit={name:0 for name in ('worst_azimuth','tilt_in_plan')}
for o in col.objects:
    e=o.evaluated_get(deps)
    for v in e.data.vertices:
        x,y,z=e.matrix_world@v.co
        limit['worst_azimuth']=max(limit['worst_azimuth'],math.hypot(y,z)+x*math.tan(theta))
        limit['tilt_in_plan']=max(limit['tilt_in_plan'],math.hypot(y-x*math.tan(theta),z))
assert a<limit['tilt_in_plan']<=limit['worst_azimuth']<b
draw(sys_scene,'layout-a')
fore=next(c for c in sys_scene.collection.children if c.name.startswith('01'))
from mathutils import Matrix
scale=Matrix.Diagonal((1,b/a,b/a,1))
for o in fore.objects:
    if o.type=='MESH':
        # Apply the global YZ enlargement exactly to each mesh, not to its thickness along X.
        m=o.matrix_world.copy()
        o.data=o.data.copy()
        o.data.transform(m.inverted() @ scale @ m)
draw(sys_scene,'layout-b')
# Save B only as a review scene, retaining editable R0 detail in the same file.
active(rscene)
rscene.camera=next(o for o in rscene.objects if o.type=='CAMERA' and o.name=='R17 / A–D in the forebody')
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Orion-Coils-and-Load-Review.blend'),compress=True)
(out/'review-mesh.json').write_text(json.dumps({'R0_cryostat_flange':data,'Layout_A_wing_max_at_1deg_required_disc_radius_m':limit},indent=2)+'\n')

