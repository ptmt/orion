"""Orion: liveable-volume cutaway, not a pressure vessel or flight layout.

blender -b -t 4 --python-exit-code 1 -P tools/render_habitat_cutaway.py -- /tmp/orion-habitat
"""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector

OUT = Path(sys.argv[sys.argv.index("--") + 1])
OUT.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.unit_settings.system = 'METRIC'
def material(name, rgb, metal=0, rough=.42):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    b.inputs['Base Color'].default_value = (*rgb, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    return m

shell = material("Ink / shell", (.07,.15,.22), .45)
deck = material("Warm ceramic panels", (.40,.31,.23))
warm = material("Light linen", (.75,.61,.43))
steel = material("Service grey", (.19,.26,.30), .45)
gold = material("Oxide orange", (.91,.26,.085), .28)
teal = material("Protected teal", (.12,.51,.51), .25)
crew = material("Crew scale / light blue", (.24,.65,.82))
screen = material("Instrument glass", (.034,.10,.13), .25)
white = material("Annotation", (.87,.94,.98))
ink = material("Technical background", (.014,.026,.043))
route = material("Passage guide", (.075,.29,.39))
def box(name, pos, size, material, bevel=.045):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos)
    o=bpy.context.object
    o.name=name
    o.dimensions=size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    if bevel:
        b=o.modifiers.new("Edge radius, graphic only", 'BEVEL')
        b.width=bevel
        b.segments=2
        n=o.modifiers.new("Surface normals",'WEIGHTED_NORMAL')
    return o
def rod(name, a,b,r,m):
    delta=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=r, depth=delta.length, location=(Vector(a)+Vector(b))*.5)
    o=bpy.context.object
    o.name=name
    o.rotation_euler=delta.to_track_quat('Z','Y').to_euler()
    o.data.materials.append(m)
    for p in o.data.polygons:
        p.use_smooth=len(p.vertices)==4
    return o

# Same flight x coordinates and frustum silhouette as the film generator.
# Draw only the removed shell's lower arc; do not model pressure boundaries.
profile = [(18.5,1.6),(18.94,3.45),(19.71,5.12),(20.5,5.94),(38.5,5.94),(39.84,4),(40.5,1.6)]
vertices=[(x,r*math.cos(math.pi + j*math.pi/48),r*math.sin(math.pi + j*math.pi/48)) for x,r in profile for j in range(49)]
faces=[]
for i in range(len(profile)-1):
    for j in range(48):
        k=49*i+j
        faces.append((k,k+1,k+50,k+49))
mesh=bpy.data.meshes.new("Film radius profile / lower half")
mesh.from_pydata(vertices,[],faces)
mesh.update()
hull=bpy.data.objects.new("Sectioned film envelope",mesh)
S.collection.objects.link(hull)
hull.data.materials.append(shell)
solid=hull.modifiers.new("Diagrammatic shell skin",'SOLIDIFY')
solid.thickness=.06
gross=sum(math.pi*(b-a)*(r*r+r*q+q*q)/3 for ((a,r),(b,q)) in zip(profile,profile[1:]))
# These horizontal staging surfaces make volume legible in the cutaway.
# They are not occupied flight decks; deck orientation remains separate.
stations=[20.5+3*j for j in range(7)]
for i in range(6):
    x=stations[i]+1.5
    box("Bay %02d / staging surface"%(i+1),(x,1.55,-.96),(2.93,6.1,.18),deck)
    box("Bay %02d / offset route guide"%(i+1),(x,-2.62,-.87),(2.96,1.24,.07),route,.01)
for x in stations:
    box("Back bay index",(x,4.52,-.30),(.085,.18,1.2),steel)
    box("Bay index at cut edge",(x,-3.39,-.77),(.065,.19,.15),gold,.015)
spine=rod("Authored spine / toggleable keep-out",(18,0,0),(40.5,0,0),.78,gold)
spine["scope"]="Orbit proxy shown clipped to cutaway; full film span x=10.9 to 67.4 m. Not a fitted structural member."
c=bpy.data.collections.new("01 - Toggle film spine keep-out")
S.collection.children.link(c)
for old in list(spine.users_collection):
    old.objects.unlink(spine)
c.objects.link(spine)
for x in [18.5,40.5]:
    bpy.ops.mesh.primitive_torus_add(major_segments=64,minor_segments=12,major_radius=.88,minor_radius=.065,location=(x,0,0),rotation=(0,math.pi/2,0))
    ring=bpy.context.object
    ring.name="Film hatch face datum / not clear opening" if x==18.5 else "Aft access datum / not fitted"
    ring.data.materials.append(gold)
# Fit trial components stay on the far side of the solid centerline proxy.
# Positions are packaging cues, not equipment or safety specs.
def prop(name,x,y,w,d,h,m,z=None):
    return box(name,(x,y,-.87+h/2 if z is None else z),(w,d,h),m)
for y in [1.50,3.22]:
    prop("Flight console",21.22,y,.63,1.04,.99,steel)
    prop("Display",21.02,y,.11,.82,.39,screen,z=.55)
    prop("Flight restraint",22.10,y,.48,.48,.60,warm)
for x in [24.23,25.65]:
    for y in [1.86,3.70]:
        prop("Personal berth",x,y,1.12,1.72,.38,warm)
        prop("Privacy partition",x+.57,y,.08,1.72,.95,steel)
for y in [1.41,2.38,3.35]:
    prop("Galley cabinetry",26.90,y,.57,.91,1.38,teal)
prop("Galley common table",28.12,2.62,1.35,1.05,.12,warm,z=-.06)
prop("Table plinth",28.12,2.62,.49,.42,.80,steel)
for x in [27.75,28.49]:
    for y in [1.76,3.49]:
        prop("Four table restraints",x,y,.45,.45,.48,teal)
prop("Medical couch",30.57,2.55,1.05,2,.61,warm)
prop("Emergency locker",31.98,3.55,.65,1.01,1.25,teal)
prop("Service bench",33.15,3.82,.76,1.11,1.05,warm)
prop("Equipment rack",34.10,3.73,.80,1.00,1.77,steel)
service=prop("Rack withdrawal / swept volume guide",34.10,2.59,.83,1.08,.04,gold)
for x in [36.02,36.85,37.68]:
    for y in [1.49,2.76,4.01]:
        prop("Bulk store block",x,y,.65,1.06,1.20,steel)
        prop("Storage retention strap",x,y,.09,1.09,.025,warm,z=.34)

# Four 1.8 m graphic references on a staging plane, not a microgravity pose.
def figure(i,x,y):
    base=-.87
    p=lambda a,b,c:(x+a,y+b,base+c)
    for dx in [-.11,.11]:
        rod("Figure %d / leg"%i,p(dx,0,.08),p(dx,0,.82),.077,steel)
        rod("Figure %d / arm"%i,p(dx*2.35,0,1.36),p(dx*2.75,.02,.94),.065,crew)
    prop("Figure %d / torso"%i,x,y,.37,.24,.63,crew,z=base+1.11)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.13,location=p(0,0,1.67),segments=24,ring_count=12)
    head=bpy.context.object
    head.name="Figure %d / head"%i
    head.data.materials.append(warm)
for i,(x,y) in enumerate([(21.8,-1.30),(25.2,-1.34),(30,-1.35),(36.55,-1.35)],1):
    figure(i,x,y)

box("Background plate",(29.5,0,-6.25),(200,200,.20),ink,0)
def camera(name,pos,target,lens=None,ortho=None):
    d=bpy.data.cameras.new(name)
    o=bpy.data.objects.new(name,d); S.collection.objects.link(o)
    o.location=pos;o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
    if ortho:
        d.type='ORTHO';d.ortho_scale=ortho
    else:d.lens=lens
    return o
cam=camera("01 / Habitat cutaway",(29.5,-30,29),(29.5,0,-.55),ortho=25.8)
S.camera=cam
rot=cam.rotation_euler.to_quaternion()
# Title/labels are camera-facing vector text objects, not generated lettering.
label_materials={}
def label(s,x,y,size,align='CENTER',m=white):
    if m.name not in label_materials:
        flat=bpy.data.materials.new("Graphic emission / "+m.name)
        flat.use_nodes=True
        nodes=flat.node_tree.nodes
        e=nodes.new("ShaderNodeEmission")
        e.inputs[0].default_value=m.diffuse_color
        e.inputs[1].default_value=1.35
        flat.node_tree.links.new(e.outputs[0],nodes.get("Material Output").inputs["Surface"])
        label_materials[m.name]=flat
    d=bpy.data.curves.new(s,'FONT')
    d.body=s;d.size=size;d.align_x=align
    o=bpy.data.objects.new(s,d);S.collection.objects.link(o)
    o.location=cam.location+rot @ Vector((x,y,-15))
    o.rotation_euler=cam.rotation_euler
    d.materials.append(label_materials[m.name])
label("ORION / HABITAT", -11.9,5.74,.51,'LEFT')
label("H0  /  ROOM AND ACCESS STUDY     |     4 CREW     |     12 x 22 m", -11.9,5.13,.27,'LEFT')
for i,name in enumerate(["FLIGHT","PRIVATE BERTHS","GALLEY","MED / SHELTER","WORKSHOP","BULK STORES"]):
    label("%02d / %s"%(i+1,name),-7.5+3*i,4.64,.285)
label("NOSE  <       OFFSET ROUTE GUIDE / 1.24 m NOMINAL", -11.9,-4.83,.29,'LEFT',crew)
label("ORANGE = FILM SPINE KEEP-OUT / FORWARD TRANSFER UNRESOLVED", -11.9,-5.34,.275,'LEFT',gold)
label("STAGING PLANES ONLY / NOT A PRESSURE OR FLIGHT-DECK DESIGN", -11.9,-5.82,.255,'LEFT')
def light(name,position,power,size,color):
    l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=color
    o=bpy.data.objects.new(name,l);S.collection.objects.link(o);o.location=position
    o.rotation_euler=(Vector((29.5,0,0))-o.location).to_track_quat('-Z','Y').to_euler()
light("Cool key",(26,-9,16),4900,14,(.80,.91,1))
light("Warm interior fill",(31,9,13),4800,12,(1,.79,.60))
light("Forward edge",(14,-8,8),1350,8,(.78,.86,1))
world=bpy.data.worlds.new("Studio world");world.use_nodes=True
world.node_tree.nodes['Background'].inputs[0].default_value=(.24,.28,.36,1)
world.node_tree.nodes['Background'].inputs[1].default_value=.31
S.world=world
S.render.engine='CYCLES';S.cycles.samples=40;S.cycles.use_denoising=False
S.view_settings.view_transform='AgX'
S.render.resolution_x=2200;S.render.resolution_y=1180;S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'
S.render.filepath=str(OUT/"Orion-Habitat-H0.png")
facts={"nominal_shell_diameter_m":12,"nominal_shell_length_m":22,"gross_taper_proxy_m3":round(gross,2),
       "bay_boundaries_x_m":stations,"visible_crew_refs":4,"staging_route_width_m":1.24,
       "route_near_edge_from_axis_m":2.0,"route_to_spine_lateral_clearance_m":1.22,
       "route_scope":"Straight barrel only; does not reach either hatch or validate evacuation.",
       "film_hatch_face_radius_m":.88,"film_spine_radius_m":.78,
       "forward_transfer":"UNRESOLVED; neither decorative face nor ring is a clear opening."}
assert math.isclose(2.62-1.24/2-.78, facts["route_to_spine_lateral_clearance_m"])
(OUT/"Orion-Habitat-H0.json").write_text(json.dumps(facts,indent=2)+"\n")
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/"Orion-Habitat-H0.blend"))
bpy.ops.render.render(write_still=True)
