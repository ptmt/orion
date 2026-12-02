import bpy, math, json, os
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "renders"
OUT.mkdir(exist_ok=True)
os.chdir(OUT)
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from math import sin,cos,pi
bpy.ops.wm.read_factory_settings(use_empty=True)
B=bpy.data; S=bpy.context.scene
S.name='ORION R0 | FORWARD SHIELD & A + 3'
S.unit_settings.system='METRIC'
def col(name):
 c=B.collections.new(name);S.collection.children.link(c);return c
def use(o,c,m):
 for k in list(o.users_collection):k.objects.unlink(o)
 c.objects.link(o)
 if m:o.data.materials.append(m)
 return o
def mat(name,c,metal=.22,rough=.43):
 m=B.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 n=m.node_tree.nodes.get('Principled BSDF')
 n.inputs['Base Color'].default_value=(*c,1);n.inputs['Metallic'].default_value=metal;n.inputs['Roughness'].default_value=rough
 return m
def bevel(o,r):
 a=o.modifiers.new('Edge radius','BEVEL');a.segments=2;a.width=r
 o.modifiers.new('Face normals','WEIGHTED_NORMAL')
 return o
def mesh(n,vs,fs,c,m):
 d=B.meshes.new(n);d.from_pydata(vs,[],fs);d.update()
 o=B.objects.new(n,d);c.objects.link(o);d.materials.append(m);return o
def tube(n,points,r,c,m,cyc=False):
 d=B.curves.new(n,'CURVE');d.dimensions='3D';d.bevel_depth=r;d.bevel_resolution=2
 sp=d.splines.new('POLY');sp.points.add(len(points)-1)
 for p,v in zip(sp.points,points):p.co=(*v,1)
 sp.use_cyclic_u=cyc; o=B.objects.new(n,d);c.objects.link(o);d.materials.append(m);return o
def cub(n,loc,dim,c,m,r=.05):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.name=n
 return bevel(use(o,c,m),r)
def disk(n,x,r,t,c,m):
 bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r,depth=t,location=(x,0,0),rotation=(0,pi/2,0))
 o=bpy.context.object;o.name=n
 for p in o.data.polygons:
  if len(p.vertices)==4:p.use_smooth=True
 return bevel(use(o,c,m),.032)
def hoop(n,x,r,w,c,m):
 return tube(n,[(x,r*cos(2*pi*i/96),r*sin(2*pi*i/96)) for i in range(96)],w,c,m,True)
carbon=mat('C/C appearance, material TBD',(.077,.089,.105),.20)
carbon2=mat('Alternate face sectors',(.108,.123,.139),.16)
steel=mat('Isolation flanges / titanium appearance',(.26,.32,.39),.60,.34)
bare=mat('Hot face module, schematic warm finish',(.26,.145,.083),.38)
pale=mat('Catcher face neutral / composition TBD',(.27,.34,.37),.40)
black=mat('Vacuum jackets',(.028,.042,.063),.25)
grey=mat('Support / feedthroughs',(.23,.30,.34),.5)
orange=mat('Thermal path identification only',(.54,.22,.078),.38)
blue=mat('Reference protected envelope',(.046,.15,.21),.36)
shield=col('01 | Sacrificial nose / removable sectors')
gap=col('02 | Standoff / separated interception layer')
back=col('03 | Rear catcher & radiant isolation')
support=col('04 | Common support + thermal return')
env=col('09 | Protected section envelope, NOT hull')
rig=col('10 | Review cameras & lights')
S['Flight assumption: beta ceiling']=.9
S['Shield aft-plane radius m']=4.10
S['Protected envelope radius at x=22 m']=3.0
S['Basis']='Requirement and spatial packaging only. Magnetic field, quench feasibility and impact performance not solved.'
for j in range(12):
 a0=j*2*pi/12+.006; a1=(j+1)*2*pi/12-.006
 prof=[(-4.62,.48),(-4.54,1.08),(-4.26,1.95),(-3.86,2.79),(-3.42,3.46),(-3.02,3.88),(-2.80,4.04)]
 N=10
 pts=[(x,r*cos(a0+(a1-a0)*k/N),r*sin(a0+(a1-a0)*k/N)) for x,r in prof for k in range(N+1)]
 faces=[(i*(N+1)+k,(i+1)*(N+1)+k,(i+1)*(N+1)+k+1,i*(N+1)+k+1) for i in range(len(prof)-1) for k in range(N)]
 o=mesh('Sacrificial sector %02d'%(j+1),pts,faces,shield,carbon if j%2 else carbon2)
 for p in o.data.polygons:p.use_smooth=True
 mod=o.modifiers.new('Visible packaging, thickness not sized','SOLIDIFY');mod.thickness=.11
 if j%3==0:
  for x,r in [(-3.82,2.87),(-2.97,3.93)]:
   k=(a0+a1)*.5;tube('Sector service stripe',[(x,r*cos(t),r*sin(t)) for t in (k-.07,k,k+.07)],.027,shield,orange)
disk('Central replaceable nose boss',-4.59,.54,.19,shield,carbon2)
disk('Continuous staggered backing, prevents open seams',-2.69,4.04,.18,shield,black)
hoop('Outer face retention band',-2.77,4.03,.087,shield,steel)
disk('Interception layer (material and thickness TBD)',-1.53,4.045,.29,gap,bare)
for x in [-1.70,-1.36]:hoop('Interceptor outer keeper',x,3.99,.09,gap,steel)
disk('Rear catcher, continuous reference plane',-.23,4.10,.46,back,pale)
hoop('Catcher edge / protected shadow boundary',-.04,4.045,.055,back,grey)
for k in range(12):
 a=k*pi/6+.11
 y,z=3.74*cos(a),3.74*sin(a)
 tube('Stand-off spacer at %02d'%k,[(-2.66,y,z),(-2.14,y,z),(-1.50,y,z),(-.23,y,z)],.086,gap,steel)
 if k%2==0:tube('Hot return guide, not cryogenic channel',[(-.22,y,z),(.75,y*.92,z*.92),(1.90,y*.76,z*.76)],.065,support,orange)
for y,z in [(-2.45,-2.04),(-2.45,2.04),(2.45,-2.04),(2.45,2.04)]:
 tube('Common load rail, failure propagation TBD',[(.01,y,z),(21.75,y,z)],.120,support,grey)
 for x in [1.4,4.7,8.0,11.3,14.6,17.9]:
  tube('Recessed truss diagonal',[(x,y,z),(x+2.10,y,-z)],.049,support,black)
for x in [1.36,4.75,8.1,11.45,14.78,17.95,21.8]:hoop('Cross frame / open',x,2.84,.082,support,steel)
hoop('22 m protected section outline (radius 3 m)',22,3,.069,env,blue)
for i in range(6):
 a=i*2*pi/6
 for x in (18.40,20.15):
  tube('Volume reference, dashed',[(x,3*cos(a),3*sin(a)),(x+.83,3*cos(a),3*sin(a))],.033,env,blue)
def turnpath(x,z,hx,hy,r):
 pts=[]
 for i,(u,v,a) in enumerate([(hx-r,hy-r,0),(-hx+r,hy-r,pi/2),(-hx+r,-hy+r,pi),(hx-r,-hy+r,3*pi/2)]):
  for j in range(13):
   t=a+j*(pi/2)/12
   pts.append((x+u+r*cos(t),v+r*sin(t),z))
 return pts
palette=[('A',3.26,(.78,.315,.114)),('B',6.63,(.080,.39,.53)),('C',10.00,(.088,.50,.43)),('D',13.37,(.31,.24,.57))]
for i,(tag,x,color) in enumerate(palette):
 c=col('0%d | %s %s / upper + lower winding, isolated services'%(5+i,tag,'MAIN' if not i else 'RESERVE'))
 copper=mat(tag+' / diagram colour on winding pack',color,.46,.37)
 for sign,side in [(1,'upper'),(-1,'lower')]:
  z=sign*4.18
  tube(tag+' '+side+' / racetrack cryostat flange',turnpath(x,z,.86,4.47,.57),.244,c,black,True)
  for j in range(8):
   rad=.02*j
   tube(tag+' '+side+' / schematic closed winding %02d'%(j+1),turnpath(x,z+sign*(.21+.013*j),.73+rad,4.34+rad,.49+rad),.025,c,copper,True)
  for y in [-3.0,0,3.0]:
   for xx in [-1,1]:cub(tag+' '+side+' / thermal break clamp',(x+.76*xx,y,z),(.48,.28,.52),c,steel,.055)
  for y in [-2.56,2.56]:
   tube(tag+' '+side+' / local vibration isolation',[(x,y,sign*2.05),(x,y,sign*3.56),(x,y,z)],.125,c,steel)
 for side in [-1,1]:
  y=side*3.52;z=.59*side
  cub(tag+' / local cryogenic / power service envelope',(x+.54,y,z),(1.38,.76,1.04),c,black,.115)
  for j in range(5):
   cub(tag+' / local service housing fin',(x+.09+j*.22,y+side*.40,z),(.075,.14,.77),c,copper,.016)
  tube(tag+' / separated feed to service package',[(x+.72,y,z),(x+1.28,y,z),(x+1.28,y,4.18*side),(x+.52,y,4.18*side)],.076,c,copper)
 # Property is documentation, not a simulated electrical control.
 c['Architecture']='Independent cryogenic, power and quench package required; displayed shape is spatial reservation.'
def camera(name,pos,target,scale):
 d=B.cameras.new(name);d.type='ORTHO';d.ortho_scale=scale
 o=B.objects.new(name,d);rig.objects.link(o);o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler();return o
def lamp(pos,energy,c,sz):
 d=B.lights.new('Studio / review only','AREA');d.energy=energy;d.size=sz;d.color=c
 o=B.objects.new(d.name,d);rig.objects.link(o);o.location=pos;o.rotation_euler=(Vector((6,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
cam=camera('01 / assembly reference',(-11,-29,22),(8.7,0,0),33)
top=camera('02 / longitudinal elevation',(8.46,-45,0),(8.46,0,0),31.4)
lamp((-9,-15,23),9000,(1,.89,.76),16);lamp((11,14,18),10500,(.67,.81,1),16);lamp((10,-18,-12),5100,(.64,.77,1),16)
S.world=B.worlds.new('Diffuse review environment');S.world.use_nodes=True
S.world.node_tree.nodes['Background'].inputs[0].default_value=(.19,.25,.34,1)
S.world.node_tree.nodes['Background'].inputs[1].default_value=.31
S.render.engine='CYCLES';S.cycles.samples=36;S.cycles.use_denoising=False;S.cycles.max_bounces=3
S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA'
S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast'
S.render.resolution_x=1400;S.render.resolution_y=740;S.render.resolution_percentage=100
S.camera=cam;S.render.filepath='//assembly.png'
readme=B.texts.new('START HERE | requirements and modelling limits')
with open(ROOT / 'docs' / 'shield-r0.md') as f:readme.write(f.read())
probe=B.texts.new('REFERENCE | normalized field probe')
probe.write((ROOT / 'tools' / 'probe.py').read_text())
for sc in B.screens:
 for a in sc.areas:
  if a.type=='VIEW_3D':
   a.spaces.active.region_3d.view_perspective='CAMERA';a.spaces.active.shading.color_type='MATERIAL'
for o in bpy.context.selected_objects:o.select_set(False)
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('Orion-Shield-R0.blend'))
coords={}
campts={'nose':(-4,0,1.7),'bumper':(-1.53,0,3.9),'catcher':(-.02,0,4.10),'env':(22,0,3)}
for label,x,_ in palette:campts[label]=(x,0,4.59)
for c,fn in [(cam,'assembly'),(top,'side')]:
 S.camera=c;S.render.filepath='//'+fn+'.png'
 if c==top:S.render.resolution_y=460
 bpy.context.view_layer.update()
 coords[fn]={k:[round(v,5) for v in world_to_camera_view(S,c,Vector(pt))[:2]] for k,pt in campts.items()}
 bpy.ops.render.render(write_still=True)
with open('anchors.json','w') as f:json.dump(coords,f)
