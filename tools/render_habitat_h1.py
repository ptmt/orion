"""Orion H1: two transverse levels, with evaluated floor and camera checks."""
from pathlib import Path
import json
import math
import sys
import bpy
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view

out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.unit_settings.system = "METRIC"
UP = Vector((-1, 0, 0))
R = 5.78
GALLEY, MED = 29.30, 32.30
TRUNK_U, W, L = 2.20, 1.24, 1.50
BASIS = Matrix(((0, 0, -1), (1, 0, 0), (0, -1, 0)))
def pos(floor, u, v, h):
    return Vector((floor-h, u, -v))

def material(name, rgb, rough=.42, metal=0, emission=0):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb,1)
    m.use_nodes = True
    b = m.node_tree.nodes.get('Principled BSDF')
    for key, value in {'Base Color':(*rgb,1), 'Roughness':rough, 'Metallic':metal,
                       'Emission Color':(*rgb,1), 'Emission Strength':emission}.items():
        b.inputs[key].default_value = value
    return m

deck = material('Dark blue-grey structural deck', (.125,.167,.195), .65, .25)
trim = material('Brushed alloy', (.42,.49,.51), .35, .55)
shell = material('Painted mineral grey', (.29,.34,.35))
cab = material('Warm ceramic cabinet', (.44,.38,.28), .38)
rubber = material('Graphite grips', (.036,.047,.05), .75)
haz = material('Copper orange: guarded opening', (.75,.21,.045), .35, .10)
aqua = material('Blue-grey upholstery', (.065,.19,.22), .74)
suit = material('Crew / ecru flight clothing', (.61,.58,.47), .78)
skin = material('Crew / skin', (.28,.14,.088), .64)
lamp = material('Warm embedded light', (1,.82,.59), .32, 0, 2.0)
panel = material('Section signage', (.71,.85,.85), .44, 0, .8)

def finish(o,n,m):
    o.name=n
    o.data.materials.append(m)
    return o

def bevel(o, width):
    if width:
        b=o.modifiers.new('Edge radius','BEVEL'); b.width=width; b.segments=3
        b=o.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL'); b.keep_sharp=True
    return o

def box(n,f,u,v,h,w,d,z,m,rounding=.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos(f,u,v,h))
    o=bpy.context.object
    o.dimensions=(w,d,z)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler=BASIS.to_euler()
    return bevel(finish(o,n,m),rounding)

def tube(n,a,b,r,m,vertices=24):
    a,b=Vector(a),Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=(b-a).length,location=(a+b)/2)
    o=bpy.context.object
    o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
    return bevel(finish(o,n,m),.006 if r>.018 else .002)

def segment(n,f,a,b,r,m,vertices=24):
    return tube(n,pos(f,*a),pos(f,*b),r,m,vertices)

def sphere(n,f,u,v,h,scale,m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=pos(f,u,v,h))
    o=bpy.context.object
    o.rotation_euler=BASIS.to_euler()
    o.scale=scale
    for p in o.data.polygons: p.use_smooth=True
    return finish(o,n,m)

def plate(n,f,opening):
    o=tube(n,pos(f,0,0,-.20),pos(f,0,0,0),R,deck,128)
    o.modifiers.clear()
    cut=tube('Temporary centerline clearance',pos(f,0,0,-.30),pos(f,0,0,.12),.798,deck,128)
    cut.modifiers.clear()
    cuts=[cut]
    if opening:
        cuts.append(box('Temporary gated opening',f,TRUNK_U,0,-.10,W,L,.35,deck,0))
    for c in cuts:
        bpy.context.view_layer.objects.active=o
        mod=o.modifiers.new('Machined deck opening','BOOLEAN')
        mod.operation='DIFFERENCE'; mod.solver='EXACT'; mod.object=c
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.data.objects.remove(c,do_unlink=True)
    return bevel(o,.014)

plates=[plate('H1-03 Galley | transverse slab', GALLEY,True),
        plate('H1-04 Medical | transverse slab', MED,False)]
spine=tube('Bare spine proxy, keep visible', (26.5,0,0), (32.5,0,0), .78, trim,128)
for face in spine.data.polygons:
    face.use_smooth=len(face.vertices)==4
for f in (GALLEY,MED):
    for h in (.06,2.52):
        tube('Spine service collar',pos(f,0,0,h-.032),pos(f,0,0,h+.032),.826,rubber,128)

# A deliberate cutaway: flank shell panels omitted on the camera side.
for f in (GALLEY, MED):
    for i in range(13):
        a,b=[math.radians(1+j*11.5) for j in (i,i+1)]
        for h in (.18,2.56):
            segment('Panel mounting rib',f,(5.72*math.cos(a),5.72*math.sin(a),h),
                    (5.72*math.cos(b),5.72*math.sin(b),h),.038,trim)
        u,v=(5.74*(math.cos(a)+math.cos(b))/2,5.74*(math.sin(a)+math.sin(b))/2)
        o=box('Removable liner panel',f,u,v,1.35,1.08,.085,2.32,shell)
        o.rotation_euler=(BASIS @ Matrix.Rotation((a+b)/2+math.pi/2,3,'Z')).to_euler()
    for i in range(7):
        du=-2.50+i*.34
        box('Deck tread strip',f,du,-1.34,.005,.215,.035,.01,trim,.004)

# Four-place table: feet and fixed equipment have the same physical datum.
for u in (-1.88,-.73):
    segment('Table mount',GALLEY,(u,-2.74,.01),(u,-2.74,.75),.057,trim)
box('Four-place table',GALLEY,-1.31,-2.74,.79,1.64,.87,.10,cab,.078)
for u in (-1.82,-.79):
    for v in (-3.51,-1.99):
        box('Crew seat pedestal',GALLEY,u,v,.24,.25,.25,.48,deck,.025)
        box('Crew seat cushion',GALLEY,u,v,.49,.43,.42,.12,aqua,.052)
        box('Crew seat back',GALLEY,u,v+(.19 if v>-2.74 else -.19),.74,.42,.09,.38,aqua,.046)
        for k in (-1,1):
            segment('Crew seat armrest',GALLEY,(u+k*.195,v-.12,.66),(u+k*.195,v+.12,.66),.018,trim)
for u,v in ((-1.83,-2.89),(-.83,-2.60)):
    segment('Lidded galley mug',GALLEY,(u,v,.84),(u,v,.97),.065,trim)
    segment('Mug lid',GALLEY,(u,v,.965),(u,v,.977),.069,rubber)

# Galley casework and quiet practical lights.
for i in range(5):
    u=-1.65+i*.62
    box('Latched galley drawer case',GALLEY,u,-4.47,.45,.595,.63,.90,cab,.038)
    box('Inset drawer',GALLEY,u,-4.145,.58,.51,.035,.25,shell,.017)
    segment('Drawer pull',GALLEY,(u-.126,-4.111,.59),(u+.126,-4.111,.59),.014,trim)
    box('Upper stores locker',GALLEY,u,-4.49,1.84,.591,.36,.63,deck,.039)
for i in range(5):
    u=-1.65+i*.62
    box('Galley liner with equipment mounts',GALLEY,u,-4.88,1.37,.608,.10,2.66,shell,.017)
    segment('Casework support',GALLEY,(u,-4.82,.15),(u,-4.82,2.66),.022,trim)
box('Galley overhead light baffle',GALLEY,-.41,-4.03,2.66,3.16,1.65,.081,deck,.025)
box('Galley overhead strip',GALLEY,-.41,-3.36,2.603,2.46,.062,.025,lamp,.009)
box('Preparation counter',GALLEY,-.41,-4.46,.94,3.13,.69,.085,trim,.035)
box('Task light diffuser',GALLEY,-.42,-4.26,1.49,2.55,.085,.040,lamp,.013)

# Closed 1.10 m-high fall gate on the near side of the opening; other sides fixed.
u0,u1=TRUNK_U-W/2,TRUNK_U+W/2
v0,v1=-L/2,L/2
for u in (u0,u1):
    for v in (v0,v1):
        segment('Landing guard stanchion',GALLEY,(u,v,.02),(u,v,1.09),.030,haz)
for h in (.40,.72,1.09):
    for a,b,n in [((u0,v0,h),(u0,v1,h),'Closed swing guard'),
                  ((u1,v0,h),(u1,v1,h),'Fixed fall guard'),
                  ((u0,v1,h),(u1,v1,h),'Fixed fall guard'),
                  ((u0,v0,h),(u1,v0,h),'Fixed fall guard')]:
        segment(n,GALLEY,a,b,.023,haz)
for j in range(9):
    h=.05+j*.305
    segment('Axial stairwell rung',MED,(u0+.09,v1-.11,h),
            (u1-.09,v1-.11,h),.024,trim)
for u in (u0+.09,u1-.09):
    segment('Ladder grip rail',MED,(u,v1-.11,0),(u,v1-.11,4.0),.026,trim)
for v in (v0-.04,v1+.04):
    box('Recessed contrast threshold',GALLEY,TRUNK_U,v,.009,W+.15,.048,.018,haz,.005)

# Adjacent room is medical only; offset from the landing; no pressure-safety implications.
for u in (-2.80,2.80):
    box('Medical stores cabinet',MED,u,-3.18,.88,.62,.65,1.76,deck,.035)
    for h in (.55,1.33):
        segment('Medical case handle',MED,(u-.20,-2.83,h),(u+.20,-2.83,h),.016,trim)
box('Medical berth chassis',MED,.23,-2.60,.43,2.16,.83,.32,trim,.05)
box('Medical berth pad',MED,.23,-2.60,.65,2.10,.77,.15,aqua,.076)
box('Medical headrest',MED,-.61,-2.60,.76,.35,.60,.09,suit,.06)
for u in (-.57,1.02):
    box('Berth floor mount',MED,u,-2.60,.13,.24,.56,.26,deck)

# Physical witness (known sole and crown); local h always increases toward the nose.
pu,pv=-2.78,-.66
for u in (pu-.115,pu+.115):
    box('Crew boots | sole datum',GALLEY,u,pv,.067,.15,.25,.134,rubber,.039)
    segment('Crew trouser leg',GALLEY,(u,pv,.132),(u,pv,.91),.082,suit)
sphere('Crew torso',GALLEY,pu,pv,1.18,(.226,.124,.345),suit)
for s in (-1,1):
    segment('Crew upper sleeve',GALLEY,(pu+s*.18,pv,1.40),(pu+s*.27,pv,1.14),.061,suit)
    segment('Crew forearm',GALLEY,(pu+s*.27,pv,1.14),(pu+s*.25,pv+.041,.99),.051,suit)
    sphere('Crew hand',GALLEY,pu+s*.25,pv+.045,.956,(.040,.041,.067),skin)
segment('Crew collar',GALLEY,(pu,pv,1.42),(pu,pv,1.53),.071,rubber)
sphere('Crew head',GALLEY,pu,pv,1.626,(.093,.100,.119),skin)
sphere('Crew hair',GALLEY,pu,pv-.019,1.699,(.094,.088,.071),rubber)

def orient(obj, target, physical_up):
    f=(Vector(target)-obj.location).normalized()
    g=physical_up - f*physical_up.dot(f)
    if g.length<.05:
        raise ValueError('Axial camera requires a fixed in-deck roll datum')
    g.normalize()
    r=f.cross(g).normalized()
    basis=Matrix((r,g,-f)).transposed()
    assert abs(basis.determinant()-1)<1e-6
    obj.rotation_euler=basis.to_euler()
    return g

def area(n,f,u,v,h,target,watts,color,size):
    data=bpy.data.lights.new(n,'AREA')
    data.energy=watts; data.color=color; data.shape='DISK'; data.size=size
    obj=bpy.data.objects.new(n,data); S.collection.objects.link(obj)
    obj.location=pos(f,u,v,h)
    obj.rotation_euler=(pos(f,*target)-obj.location).to_track_quat('-Z','Y').to_euler()

for f in (GALLEY,MED):
    area('Soft forward ceiling',f,-2.75,.4,2.58,(-.8,-1.85,.30),470,(.78,.89,1),3.7)
    area('Warm corridor bounce',f,2.6,.5,2.47,(.2,0,.4),310,(1,.80,.61),2.9)
    area('Counter / berth luminaires',f,-.7,-4.0,2.46,(-1,-2,.6),205,(1,.88,.72),2.15)

def camera(n,point,target,roll=UP,lens=36,ortho=None):
    data=bpy.data.cameras.new(n)
    data.lens=lens; data.clip_start=.025
    if ortho: data.type='ORTHO'; data.ortho_scale=ortho
    obj=bpy.data.objects.new(n,data); S.collection.objects.link(obj)
    obj.location=point
    orient(obj,target,roll)
    return obj

eye=camera('GALLEY | physical up noseward',pos(GALLEY,-4.36,1.66,1.60),pos(GALLEY,-.70,-1.2,.96),lens=22)
section=camera('SECTION | stacked in ship X', pos(GALLEY,-14,-13,3.8),
               pos(GALLEY,0,0,-.68),ortho=16.5)
shaft=camera('LANDING | axial / fixed +Z roll datum',pos(GALLEY,TRUNK_U,0,2.14),
             pos(GALLEY,TRUNK_U,0,-2.45),roll=Vector((0,0,1)),lens=24)

S.render.engine='CYCLES'; S.cycles.samples=112
S.cycles.use_denoising=False
S.render.resolution_x=1440; S.render.resolution_y=900; S.render.resolution_percentage=100
S.render.image_settings.file_format='PNG'
S.world=bpy.data.worlds.new('Controlled studio ambience')
S.world.use_nodes=True
S.world.node_tree.nodes.get('Background').inputs[0].default_value=(.105,.135,.17,1)
S.world.node_tree.nodes.get('Background').inputs[1].default_value=.32

bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
floor_hits=[]
for slab,floor in zip(plates,(GALLEY,MED)):
    eo=slab.evaluated_get(dg)
    inv=eo.matrix_world.inverted()
    origin=pos(floor,-3.87,1.21,.40)
    direction=-UP
    hit,p,n,_=eo.ray_cast(inv@origin,inv.to_3x3()@direction)
    world=eo.matrix_world@p
    normal=eo.matrix_world.to_3x3()@n
    assert hit and abs(world.x-floor)<1e-5 and normal.normalized().dot(UP)>.9999
    floor_hits.append(float(world.x))

def extrema(prefix, op):
    objects=[o for o in S.objects if o.name.startswith(prefix)]
    return op((o.matrix_world@Vector(c)).x for o in objects for c in o.bound_box)
head=Vector((extrema('Crew hair', min),pu,-pv))
feet=Vector((extrema('Crew boots', max),pu,-pv))
assert head.x<feet.x and abs(floor_hits[0]-eye.location.x-1.6)<1e-5
proj_result={}
for cam in (eye,section):
    q,p=[world_to_camera_view(S,cam,j) for j in (head,feet)]
    assert all(0<a.x<1 and 0<a.y<1 and a.z>0 for a in (q,p))
    assert q.y>p.y
    proj_result[cam.name]={'head_ndc':list(q),'feet_ndc':list(p),'head_above_by_image_fraction':q.y-p.y}
eo=plates[0].evaluated_get(dg)
inv=eo.matrix_world.inverted()
assert not eo.ray_cast(inv@pos(GALLEY,TRUNK_U,0,.3),inv.to_3x3()@(-UP))[0]
assert eo.ray_cast(inv@pos(GALLEY,u0-.08,0,.3),inv.to_3x3()@(-UP))[0]

# Flat technical labels live next to the section camera, never on a cabin surface.
# Local X/Y are image axes; an orthographic unit is independent of lens depth.
def section_label(name,body,ndcx,ndcy,size):
    data=bpy.data.curves.new(name,'FONT')
    data.body=body; data.size=size
    obj=bpy.data.objects.new(name,data)
    S.collection.objects.link(obj)
    obj.rotation_euler=section.rotation_euler
    obj.location=section.location + section.rotation_euler.to_matrix() @ Vector((
        (ndcx-.5)*section.data.ortho_scale,
        (ndcy-.5)*section.data.ortho_scale*S.render.resolution_y/S.render.resolution_x,-1))
    obj.visible_shadow=False; obj.visible_glossy=False; obj.visible_diffuse=False
    data.materials.append(panel)

section_label('Section title','ORION / H1',.040,.919,.34)
section_label('Section datum','TWO TRANSVERSE DECKS',.040,.877,.192)
section_label('Upper level title','03  GALLEY',.049,.577,.21)
section_label('Lower level title','04  MEDICAL',.049,.301,.21)
section_label('Direction label','AFT / DOWN',.049,.119,.205)
section_label('Thrust label','0.10 g DEPARTURE',.049,.087,.157)
def section_line(name,a,b):
    scale=section.data.ortho_scale
    height=scale*S.render.resolution_y/S.render.resolution_x
    def point(p):
        return section.location + section.rotation_euler.to_matrix()@Vector(((p[0]-.5)*scale,(p[1]-.5)*height,-1))
    obj=tube(name,point(a),point(b),.016,panel)
    obj.visible_shadow=False; obj.visible_glossy=False; obj.visible_diffuse=False
section_line('Down direction',(.077,.236),(.077,.158))
section_line('Down arrow left',(.077,.158),(.068,.175))
section_line('Down arrow right',(.077,.158),(.086,.175))

report={'status':'Blender set and orientation check only; not a route / safety / pressure evaluation',
        'units':'metres','departure_apparent_down':[1,0,0],
        'evaluated_floor_x_m':floor_hits,'floor_pitch_m':floor_hits[1]-floor_hits[0],
        'galley_eye_height_m':floor_hits[0]-eye.location.x,
        'crew_head_x_m':head.x,'crew_feet_x_m':feet.x,
        'projection':proj_result,'shaft_roll_datum':[0,0,1]}
(out/'orientation.json').write_text(json.dumps(report,indent=2)+'\n')
S.camera=eye
S.render.filepath='//Orion-H1-galley.png'
bpy.ops.wm.save_as_mainfile(filepath=str(out/'Orion-H1.blend'),compress=True)
for cam, name in ((eye,'Orion-H1-galley'),(section,'Orion-H1-section')):
    S.camera=cam
    S.render.filepath=str(out/(name+'.png'))
    bpy.ops.render.render(write_still=True)
