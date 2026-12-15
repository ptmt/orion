"""Generate an independent Orion blockout, not an edit to the film scene."""
import math, sys
from pathlib import Path
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index('--')+1:]
out = Path(args[0]).resolve()
out.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(Path(__file__).parent))
from check_integrated_layout import CORES, INNER, X0, X1, outer

bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
def color(o,c,name):
    o.name=name
    o.color=(*c,1)
    return o
def cyl(name,x0,x1,r,c,y=0,z=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=r,depth=x1-x0,location=((x0+x1)/2,y,z),rotation=(0,math.pi/2,0))
    return color(bpy.context.object,c,name)
def mesh(name,verts,faces,col):
    m=bpy.data.meshes.new(name)
    m.from_pydata(verts,[],faces)
    m.update()
    o=bpy.data.objects.new(name,m)
    bpy.context.collection.objects.link(o)
    return color(o,col,name)
def rod(name,p1,p2,r,c):
    a,b=Vector(p1),Vector(p2)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=(b-a).length,location=(a+b)/2)
    o=bpy.context.object
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    return color(o,c,name)
def radial(x,r,a,h=0):
    return x,r*math.cos(a)-h*math.sin(a),r*math.sin(a)+h*math.cos(a)
alloy=(.27,.36,.48)
shield=(.64,.72,.84)
hot=(.77,.27,.11)
rim=(.97,.59,.19)
drive=(.20,.60,.69)
for i,(l,h,r) in enumerate(CORES):
    cyl(['Forward spine envelope','Protected cabin envelope','Aft spine envelope','Aft drive envelope'][i],l,h,r,[alloy,(.64,.69,.79),alloy,drive][i])
for j in range(4):
    a=math.radians(45+90*j)
    for i in range(10):
        x1=X0+(X1-X0)*i/10
        x2=X0+(X1-X0)*(i+1)/10
        corners=[(x1,INNER),(x2,INNER),(x2,outer(x2,0)),(x1,outer(x1,0))]
        verts=[radial(x,r,a,h) for h in (-.023,.023) for x,r in corners]
        mesh(f'Hot loop panel {j+1}.{i+1}: visual seams',verts,
            [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],hot if i%2 else (.68,.21,.08))
    rod(f'Outer frame {j+1}: display only',radial(X0,outer(X0,0),a),radial(X1,outer(X1,0),a),.035,rim)
    rod(f'Inner header {j+1}: display only',radial(X0,INNER,a),radial(X1,INNER,a),.055,rim)
    for x in (X0+.1,(X0+X1)/2,X1-.1):
        rod(f'Panel mount {j+1}: display only',radial(x,1.36,a),radial(x,INNER+.06,a),.055,alloy)
cyl('Nose disk: geometric idealization',0,.47,4.10,shield)
cyl('Forward face wear layer: cosmetic',-.07,.01,3.98,(.42,.51,.63))
cyl('Secondary shield reservation: cosmetic',9.9,10.48,2.52,shield)
for j in range(4):
    a=math.radians(45+90*j)
    rod('Shield spine rail: display only',radial(.40,1.35,a),radial(10.2,1.35,a),.077,alloy)
    for x in (1.0,3.8,6.6):
        rod('Shield spine diagonal: display only',radial(x,1.35,a),radial(x+2.55,1.35,a+math.pi/2),.045,alloy)

for x in (19.0,20.8,24.0,25.9):
    cyl('Cabin ring: visual datum',x,x+.1,3.02,alloy)
for i in range(4):
    a=math.radians(30+90*i)
    y,z=3.70*math.cos(a),3.70*math.sin(a)
    cyl('Forward braking envelope: unverified',2.1,2.8,.26,drive,y,z)
    rod('Brake mount: graphical link only',(2.5,y,z),(4.1,.8*math.cos(a),.8*math.sin(a)),.045,alloy)
cyl('Aft nozzle proxy: no plume modeled',56.4,57.5,1.31,drive)
cyl('Aft nozzle cap: appearance only',57.5,57.57,1.01,(.08,.16,.22))
s=bpy.context.scene
s.render.engine='BLENDER_WORKBENCH'
s.render.image_settings.file_format='PNG'
sh=s.display.shading
sh.light='STUDIO'
sh.studiolight_rotate_z=0.4
sh.color_type='OBJECT'
sh.background_type='WORLD'
sh.show_shadows=True
sh.show_cavity=True
sh.cavity_type='BOTH'
sh.show_specular_highlight=True
s.world.color=(.014,.021,.036)
s.view_settings.view_transform='Standard'
s.render.resolution_percentage=100
bpy.ops.object.camera_add()
cam=bpy.context.object
cam.data.type='ORTHO'
s.camera=cam

def frame(name,loc,at,scale,w,h):
    cam.location=loc
    cam.rotation_euler=(Vector(at)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)

frame('quarter',(-15,-74,33),(28,0,0),63,1280,370)
frame('aft',(73,-6,3),(22,0,0),14,380,320)
# Leave the editable file in the three-quarter setup.
cam.location=(-15,-74,33)
cam.rotation_euler=(Vector((28,0,0))-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.ortho_scale=63
s.render.resolution_x,s.render.resolution_y=1280,370
s.render.filepath='//Orion-Balance-R0.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Orion-Balance-R0.blend'),compress=True)
