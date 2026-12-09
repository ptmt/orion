"""Orion: staged dust evidence. This script makes pictures, not impact physics."""
import bpy, math, sys, random
from mathutils import Vector
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--')+1]).resolve(); out.mkdir(parents=True,exist_ok=True)
b=bpy
def cfg(s, x=900,y=506):
    s.render.engine='CYCLES'; s.cycles.samples=56; s.cycles.use_denoising=False; s.view_layers[0].cycles.use_denoising=False
    s.render.resolution_x=x; s.render.resolution_y=y; s.render.resolution_percentage=100
    s.render.threads_mode='FIXED'; s.render.threads=8
    s.render.image_settings.file_format='PNG'; s.render.film_transparent=False
    s.view_settings.view_transform='AgX'; s.view_settings.exposure=0
def world(s,value=.002):
    s.world=b.data.worlds.new(s.name+' world'); s.world.use_nodes=True
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.24,.32,.49,1)
    s.world.node_tree.nodes.get('Background').inputs[1].default_value=value
def render(s,name):
    b.context.window.scene=s
    s.render.filepath=str(out/(name+'.png')); b.ops.render.render(write_still=True)
def bind(s,obj):
    s.collection.objects.link(obj)
    return obj
def aim(o,pt): o.rotation_euler=(Vector(pt)-o.location).to_track_quat('-Z','Y').to_euler()
def camera(s,name,pos,pt,lens):
    c=bind(s,b.data.objects.new(name,b.data.cameras.new(name))); c.location=pos; aim(c,pt); c.data.lens=lens; s.camera=c
def light(s,name,pos,pt,energy,color,size):
    d=b.data.lights.new(name,'AREA'); d.energy=energy; d.color=color; d.shape='DISK'; d.size=size
    o=bind(s,b.data.objects.new(name,d)); o.location=pos; aim(o,pt)
def mat(name,c,rough=.45,metal=.6,noisy=False):
    m=b.data.materials.new(name); m.use_nodes=True
    n=m.node_tree.nodes; l=m.node_tree.links; p=n.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*c,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rough
    if noisy:
        noise=n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value=160
        bump=n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=.28; bump.inputs['Distance'].default_value=.016
        l.new(noise.outputs['Fac'],bump.inputs['Height']); l.new(bump.outputs['Normal'],p.inputs['Normal'])
    return m
def mesh(s,name,v,f,m):
    d=b.data.meshes.new(name); d.from_pydata(v,[],f); d.update()
    o=bind(s,b.data.objects.new(name,d)); d.materials.append(m); return o
def cube(s,name,loc,dimensions,m,bevel=.02):
    x,y,z=[a/2 for a in dimensions]
    v=[(a*x,c*y,d*z) for d in (-1,1) for c in (-1,1) for a in (-1,1)]
    f=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
    o=mesh(s,name,v,f,m); o.location=loc
    q=o.modifiers.new('Machined edges','BEVEL'); q.width=bevel; q.segments=3
    o.modifiers.new('Weighted normals','WEIGHTED_NORMAL'); return o
pilot=b.context.scene; pilot.name='01 | Bridge / visual'
for obj in list(pilot.objects):
    if obj.name.startswith('Earth') or obj.type=='LIGHT': b.data.objects.remove(obj,do_unlink=True)
pilot.frame_set(170); cfg(pilot); world(pilot,.003)
pilot.objects['Display detail'].data.body='CRUISE  /  OBSERVATION'
light(pilot,'Faint ivory spill on sill',(-.8,1.3,.65),(0,.7,-.15),11,(.78,.86,1),.7)
light(pilot,'Dim practical left',(.42,.52,-.22),(.40,.98,-.38),2.3,(1,.59,.31),.32)
# Detached visual stars for composition, not a catalog or aberration simulation.
stars=b.data.materials.new('Illustrative stars'); stars.use_nodes=True
ns=stars.node_tree.nodes; ns.clear(); e=ns.new('ShaderNodeEmission'); e.inputs[0].default_value=(.73,.79,.92,1); e.inputs[1].default_value=1.5
stars.node_tree.links.new(e.outputs[0],ns.new('ShaderNodeOutputMaterial').inputs[0])
rng=random.Random(44); verts=[]; faces=[]
for _ in range(145):
    x,z=rng.uniform(-15,15),rng.uniform(-8,8); r=rng.uniform(.012,.036); i=len(verts)
    verts.extend([(x-r,35,z),(x,35,z+r),(x+r,35,z),(x,35,z-r)]); faces.append((i,i+1,i+2,i+3))
mesh(pilot,'Uncatalogued dim reference stars',verts,faces,stars)

s=b.data.scenes.new('03 | Inspection / locked camera'); cfg(s); world(s,.005)
alloy=mat('Weathered dark titanium, lookdev only',(.20,.22,.24),.4,.74,True)
edge=mat('Chamfered backing',(.075,.085,.10),.28,.72,True)
rail=mat('Dark rail',(.048,.055,.067),.35,.55)
bolt=mat('Fasteners',(.31,.33,.36),.27,.83)
mark=mat('Stenciled cream',(.53,.49,.40),.7,.0)
cube(s,'Backing', (0,0,-.11),(3.8,2.4,.18),edge,.08)
for x in (-1.9,1.9):
    cube(s,'Captive rail',(x,0,-.016),(.19,2.65,.18),rail,.03)
for y in (-1.175,1.175):
    cube(s,'Edge joint',(0,y,-.002),(3.6,.049,.069),edge,.01)
for x in (-1.67,1.67):
    for y in (-.93,-.33,.33,.93):
        p=[]; f=[]; sides=12
        for z in (.01,.085):
            p += [(x+math.cos(i*math.tau/sides)*.070,y+math.sin(i*math.tau/sides)*.070,z) for i in range(sides)]
        f.extend([tuple(reversed(range(sides))),tuple(range(sides,2*sides))])
        f.extend((i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides))
        o=mesh(s,'Locking fastener',p,f,bolt); mod=o.modifiers.new('Machined rim','BEVEL');mod.width=.008;mod.segments=2
for i in range(6):
    cube(s,'Survey scale mark',(-1.28+.17*i,-.78,.018),(.016,.11 if i%5==0 else .058,.001),mark,.0002)
for i in range(3):
    cube(s,'Coupon ID stencil bar',(1.18+.08*i,.78,.018),(.028,.16,.001),mark,.0002)
def patch():
    nx,ny=222,148
    v=[]; f=[]
    for j in range(ny+1):
        for i in range(nx+1):
            x=-1.795+3.59*i/nx; y=-1.141+2.282*j/ny
            v.append((x,y,.017+.0013*math.sin(48*x+33*y)*math.sin(64*y-19*x)))
            if i<nx and j<ny:
                k=j*(nx+1)+i; f.append((k,k+1,k+nx+2,k+nx+1))
    o=mesh(s,'Witness panel (not flown hardware)',v,f,alloy)
    impact=o.shape_key_add(name='Before'); after=o.shape_key_add(name='After / illustrative relief')
    for i,k in enumerate(after.data):
        x,y,z=v[i]; u=x-.43; w=y-.15
        a=math.atan2(w/.78,u); r=1.42*math.hypot(u,w/.78)
        r/=1+.11*math.sin(5*a)+.08*math.cos(3*a+.8)
        d=-.066*math.exp(-(r/.147)**2)+.028*math.exp(-((r-.21)/.041)**2)
        q=(.001*math.sin(130*x+40*y)+.002*math.cos(72*y-90*x)) * math.exp(-(r/.32)**4)
        k.co.z=z+d+q
    for p in o.data.polygons: p.use_smooth=True
    for frame,value in ((1,0),(2,1)):
        after.value=value; after.keyframe_insert(data_path='value',frame=frame)
    return o
patch()
camera(s,'Survey camera / fixed',(.25,-2.62,4.0),(.04,0,0),44)
light(s,'Grazing inspection light / fixed',(-3.1,-.28,.66),(0,0,0),290,(1,.85,.67),.36)
light(s,'Soft cold fill / fixed',(1.5,2.1,3.8),(0,0,0),40,(.60,.76,1),2.4)
b.context.window.scene=pilot
# Remove the deleted Earth assets from the distributable scene.
for _ in range(3):
    b.data.orphans_purge(do_local_ids=True,do_linked_ids=False,do_recursive=True)
b.ops.wm.save_as_mainfile(filepath=str(out/'Orion-Dust-Study.blend'),compress=True)
render(pilot,'eye')
s.frame_set(1); render(s,'before')
s.frame_set(2); render(s,'after')
