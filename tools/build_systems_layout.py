"""Blender 4.3 | blender -b -t 10 --python tools/build_systems_layout.py -- OUTPUT_DIRECTORY"""
import bpy, math, sys
from pathlib import Path
from mathutils import Vector
from math import sin, cos, pi
out=Path(sys.argv[sys.argv.index('--')+1]).resolve(); out.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.name='Orion / Axial cruise concept'
s.unit_settings.system='METRIC'
def group(name):
    global col
    col=bpy.data.collections.new(name);s.collection.children.link(col)
def tag(o,n,m):
    o.name=n; o.data.materials.append(m)
    for c in list(o.users_collection): c.objects.unlink(o)
    col.objects.link(o)
    return o
def mat(n,c,metal=0,r=.4):
    m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=r
    return m
def bevel(o,b):
    if b:
        m=o.modifiers.new('Machined edges','BEVEL');m.width=b;m.segments=2
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o
def lathe(n,profile,m,N=64,b=0):
    v=[(x,r*cos(2*pi*i/N),r*sin(2*pi*i/N)) for x,r in profile for i in range(N)]
    f=[tuple(reversed(range(N)))]+[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(len(profile)-1) for i in range(N)]+[tuple(range(len(v)-N,len(v)))]
    mesh=bpy.data.meshes.new(n);mesh.from_pydata(v,[],f);mesh.update()
    o=bpy.data.objects.new(n,mesh);col.objects.link(o);mesh.materials.append(m)
    for p in mesh.polygons: p.use_smooth=len(p.vertices)==4
    return bevel(o,b)
def ring(n,x,r,t,m):
    bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=10,major_radius=r,minor_radius=t,location=(x,0,0),rotation=(0,pi/2,0))
    return tag(bpy.context.object,n,m)
def rod(n,p,q,r,m,N=12):
    p,q=Vector(p),Vector(q);d=q-p
    bpy.ops.mesh.primitive_cylinder_add(vertices=N,radius=r,depth=d.length,location=(p+q)/2)
    o=tag(bpy.context.object,n,m);o.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return o
def box(n,p,d,m,b=.025):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p)
    o=tag(bpy.context.object,n,m);o.dimensions=d
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return bevel(o,b)
def text(n,body,loc,sz,m,rot):
    d=bpy.data.curves.new(n,'FONT');d.body=body;d.size=sz
    o=bpy.data.objects.new(n,d);col.objects.link(o);o.location=loc;o.rotation_euler=rot;d.materials.append(m)
    return o
alloy=mat('Satin titanium',(.37,.45,.51),.64,.32)
white=mat('Warm ceramic',(.86,.82,.71),.20,.32)
black=mat('Carbon and cavity',(.025,.034,.045),.32,.56)
coal=mat('Graphite sectors',(.10,.12,.13),.18,.70)
blue=mat('Cryostat blue-grey',(.14,.28,.39),.52,.38)
heat=mat('Radiator dark ceramic',(.18,.079,.062),.22,.7)
rail=mat('Oxidized copper pipe jacket',(.45,.15,.058),.62,.36)
gold=mat('Amber hardware flags',(.94,.38,.07),.33,.33)
group('01 | Physical forebody, geometric radius 4.10 m')
lathe('Placeholder absorber envelope',[(0,3.98),(.12,4.10),(.50,4.10),(.83,3.87),(1.04,3.2)],coal,b=.025)
ring('Rim datum R4.10 (outer)',.37,4.035,.065,alloy)
ring('Back rim',.93,3.64,.075,white)
for i in range(24):
    a=2*pi*i/24
    o=box('Replaceable sector rim %02d'%(i+1),(.48,4.065*cos(a),4.065*sin(a)),(.48,.068,.62),black if i%4 else gold,.014)
    o.rotation_euler.x=a
for i in range(12):
    a=2*pi*i/12
    rod('Face panel seam',(-.015,.83*cos(a),.83*sin(a)),(-.015,3.9*cos(a),3.9*sin(a)),.018,black)
ring('Witness plate inner seam',-.02,.85,.025,alloy)
group('02 | A + B/C/D cryostat envelopes; no field solved')
lathe('Fore module core',[(1.04,1.08),(9.9,1.15),(11,1.33)],black)
for i,(x,r) in enumerate([(2.95,3.37),(5.05,3.37),(7.15,2.95),(9.25,2.95)]):
    lab='ABCD'[i]
    for j in range(4):
        a=j*pi/2
        rod('Cryostat load strut '+lab,(x,1.12*cos(a),1.12*sin(a)),(x,r*cos(a),r*sin(a)),.105,alloy)
    # Visible module outlines, not a reconstruction of R1 winding geometry.
    ring('Cryostat envelope '+lab,x,r,.22,blue)
    ring('Cryostat flange '+lab,x-.23,r,.075,white)
    ring('Cryostat flange '+lab,x+.23,r,.075,alloy)
    for j in range(8):
        a=j*pi/4
        o=box('Inspection block '+lab,(x,r*cos(a),r*sin(a)),(.82,.48,.39),black,.04);o.rotation_euler.x=a
lathe('Secondary shield volume reserved',[(10.4,1.25),(10.75,2.46),(11.25,2.46),(11.7,1.21)],alloy,b=.04)
group('03 | Axial structure and protected volume')
lathe('Axial service spine',[(10.9,.63),(19.8,.63),(26.3,.80),(53.1,.80)],black)
def corners(r):
    return [(r*cos(pi/4+i*pi/2),r*sin(pi/4+i*pi/2)) for i in range(4)]
for lo,hi,r,count in [(11.6,18.5,1.42,4),(26.2,51.2,1.54,10)]:
    cs=corners(r)
    for y,z in cs: rod('Longeron',(lo,y,z),(hi,y,z),.095,alloy)
    for k in range(count+1):
        a=lo+(hi-lo)*k/count
        for i,(y,z) in enumerate(cs):
            y1,z1=cs[(i+1)%4]
            rod('Frame cross member',(a,y,z),(a,y1,z1),.072,alloy)
            if k<count: rod('Diagonal brace',(a,y,z),(a+(hi-lo)/count,y1,z1),.052,blue)
lathe('Protected volume envelope / x22',[(18.5,1.06),(19.02,2.1),(19.65,2.78),(20.3,3),(24.32,3),(24.93,2.78),(25.7,1.35),(26.2,.9)],white,b=.04)
for x,r in [(19.65,2.78),(20.35,3.01),(23.95,3.01),(24.31,3.01)]:
    ring('Protected module rib',x,r,.065,black)
for j in range(8):
    a=j*pi/4
    o=box('Service panel',(22.12,2.97*cos(a),2.97*sin(a)),(2.5,.075,.68),alloy);o.rotation_euler.x=a
text('Hull stencil','O R I O N  /  01',(20.61,-.95,3.01),.31,black,(0,0,0))
group('04 | Heat rejection, parallel wings')
for side in [-1,1]:
    def yy(v):return side*v
    for i in range(11):
        x=28+2*i+.975
        box('Emitter surface %s %02d'%(side,i+1),(x,yy(2.825),0),(1.95,1.65,.05),heat,.012)
        for ii in range(4):
            box('Panel backing seam',(x-.72+ii*.48,yy(2.825),.029),(.013,1.58,.005),rail,.001)
    for y in (1.97,3.68):
        rod('Longitudinal radiator header',(27.9,yy(y),0),(50,yy(y),0),.04,rail,N=16)
    for x in (28,34,40,46,49.95):
        rod('Panel standoff',(x,yy(1.09),.83),(x,yy(3.68),0),.07,alloy)
        rod('Panel standoff tie',(x,yy(1.09),-.8),(x,yy(1.97),0),.068,alloy)
group('05 | Propulsion and energy bays, unallocated design')
lathe('Integral aft thrust frame / not load verified',[(50.8,1.04),(51.4,2.16),(52.2,2.2),(52.55,1.35)],alloy,b=.04)
for j in range(4):
    a=pi/4+j*pi/2
    y,z=1.48*cos(a),1.48*sin(a)
    for x in [46.3,48.45]:
        rod('Isolated energy-bay canister / placeholder',(x,y,z),(x+1.63,y,z),.36,alloy,N=32)
        rod('Energy bay ID band',(x+.16,y,z),(x+.27,y,z),.365,gold,N=32)
lathe('Shaded drive bay envelope only',[(52,1.17),(52.65,1.65),(54.35,1.65),(55.1,2.02),(56,2.43)],black,b=.04)
ring('Aft notional exhaust boundary',56,2.31,.115,alloy)
ring('Drive bay inspection band',53.6,1.67,.075,alloy)
for j in range(12):
    a=j*pi/6
    rod('Drive bay exterior brace',(52,1.67*cos(a),1.67*sin(a)),(55.85,2.36*cos(a),2.36*sin(a)),.064,alloy)
group('06 | Cameras and lighting')
def track(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def cam(n,at,look,scale):
    d=bpy.data.cameras.new(n);o=bpy.data.objects.new(n,d);col.objects.link(o);o.location=at;track(o,look);d.type='ORTHO';d.ortho_scale=scale;d.clip_end=350
    return o
hero=cam('01 | Whole ship, three-quarter',(3,-78,46),(27.3,0,0),62)
profile=cam('02 | Orthographic, plan',(28,0,85),(28,0,0),62)
# Top view with x aft to the right.
profile.rotation_euler=(0,0,0)
def light(n,pos,target,energy,size,color):
    d=bpy.data.lights.new(n,'AREA');d.energy=energy;d.shape='DISK';d.size=size;d.color=color
    o=bpy.data.objects.new(n,d);col.objects.link(o);o.location=pos;track(o,target)
sun=bpy.data.lights.new('Hard neutral local sunlight','SUN');sun.energy=3.0;sun.angle=.008;sun.color=(1,.91,.80)
o=bpy.data.objects.new(sun.name,sun);col.objects.link(o);o.location=(7,-35,58);track(o,(27,0,0))
# Weak bounce for legibility; not a naturalistic interstellar light level.
light('Preview bounce only',(22,20,13),(23,0,0),1600,25,(.50,.65,1))
s.world.color=(.09,.09,.09)
s.cycles.samples=24
s.cycles.use_denoising=False
for vl in s.view_layers: vl.cycles.use_denoising=False
s.render.engine='CYCLES'
s.render.film_transparent=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.view_settings.view_transform='AgX'
s.render.resolution_x=1800;s.render.resolution_y=650;s.render.resolution_percentage=100
s.camera=hero
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':area.spaces.active.region_3d.view_perspective='CAMERA'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Orion-Systems-Layout.blend'),compress=True)
for name,camera in [('hero',hero),('plan',profile)]:
    s.camera=camera;s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)

