"""Orion fore thrust-route envelope and Blender review, not structural sizing."""
import bpy
import json
import math
import sys
from pathlib import Path
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
import check_brake_fit as bf
from check_brake_fit import config, query, shadow, check

out=Path(sys.argv[sys.argv.index('--')+1])
out.mkdir(parents=True,exist_ok=True)
azimuths=(45,135,225,315)
RADIUS=.08

# The original dry fit used mesh objects. Curves with generated surfaces
# (e.g. load rails and frames) are physical obstacles in the film model.
dg=bpy.context.evaluated_depsgraph_get()
for obj in bpy.context.scene.objects:
    if obj.type not in {'CURVE','SURFACE','FONT'} or obj.hide_render:
        continue
    e=obj.evaluated_get(dg)
    m=e.to_mesh()
    if m is None:
        continue
    m.calc_loop_triangles()
    vtx=[e.matrix_world @ w.co for w in m.vertices]
    faces=[tuple(t.vertices) for t in m.loop_triangles]
    e.to_mesh_clear()
    if vtx and faces:
        bf.meshes.append((obj.name,vtx,faces))

def v(x,r,az):
    a=math.radians(az)
    return Vector((x,r*math.cos(a),r*math.sin(a)))

fit={}
routes={}
a=.25*9.80665
side=a*math.tan(math.radians(35))
for i,az in enumerate(azimuths):
    old=check(2.25,az,35)
    assert any('Common load rail' in n for n in old['housing'])
    shifted=check(2.25,az-15,35)
    assert not any(shifted.values())
    p,d=config(2.25,az-15,35)
    occlusion=shadow(p,d)
    assert occlusion['blocked']==occlusion['rays']==3201
    rear=p-d*.75
    route=[rear,v(3.4,1.5,az-15),v(6.2,1.5,az),v(8.8,1.5,az),
           v(10.4,2.65,az),v(11.8,2.65,az),v(13,1.42,az)]
    direct=[rear,v(11.6,1.42,az)]
    hit_direct=query(*direct,RADIUS,RADIUS)
    assert 'Secondary shield volume reserved' in hit_direct
    hit=[query(e,f,RADIUS,RADIUS) for e,f in zip(route,route[1:])]
    assert hit==[[],[],[],[],[],["Longeron" if i==0 else "Longeron.%03d"%i]]
    force=-d*(a/math.cos(math.radians(35)))
    moment=(p-route[-1]).cross(force)
    fit[str(az)]=dict(old_mount=old,shifted_mount=shifted,shadow=occlusion,
        rejected_straight_hits=hit_direct,route_segment_hits=hit,
        route_xyz_m=[list(v) for v in route],nominal_force_kN_per_t=list(force),
        rail_local_moment_kNm_per_t=list(moment),rail_local_moment_norm=moment.length)
    routes[az]=(p,d,route,direct)
(out/'frame-fit.json').write_text(json.dumps(dict(evaluated_objects=len(bf.meshes),
    cylindrical_proxy_radius_m=RADIUS,rail_station_m=13.0,
    relative_mount_shift_deg=-15,checks_by_rail_azimuth=fit),indent=2)+'\n')

s=bpy.context.scene
s.timeline_markers.clear()
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=1200
s.render.resolution_y=480
s.render.resolution_percentage=100
s.display.shading.light='STUDIO'
s.display.shading.color_type='MATERIAL'
s.display.shading.show_shadows=False
s.display.shading.show_cavity=True
s.display.shading.cavity_type='BOTH'
s.display.shading.background_type='WORLD'
s.world.color=(.034,.052,.075)
s.display.render_aa='16'
s.render.film_transparent=False

def mat(name,rgb):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    return m

for m in bpy.data.materials:
    m.diffuse_color=(.21,.26,.31,1)
cyan=mat('Outboard route',(.07,.67,.91))
gold=mat('Reserved shield volume',(.66,.38,.07))
pink=mat('Rejected direct line',(.91,.18,.28))
bolt=mat('Proposed connection point',(.75,.84,.92))
raw=list(s.objects)
s.objects['Secondary shield volume reserved'].data.materials.clear()
s.objects['Secondary shield volume reserved'].data.materials.append(gold)

def rod(p,q,r,m,name):
    dv=q-p
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=dv.length,location=(p+q)/2)
    ob=bpy.context.object
    ob.name=name
    ob.rotation_euler=dv.to_track_quat('Z','Y').to_euler()
    ob.data.materials.append(m)
    return ob

def marker(p,r,m,name):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=r,location=p)
    ob=bpy.context.object
    ob.name=name
    ob.data.materials.append(m)

bpy.ops.object.camera_add()
cam=bpy.context.object
cam.data.type='ORTHO'
cam.data.ortho_scale=18.8
s.camera=cam

for cadre in ('context','cutaway'):
    for ob in raw:
        if ob.type in {'MESH','CURVE','SURFACE','FONT'} and cadre=='cutaway' and not ob.name.startswith(
            ('Placeholder absorber','Secondary shield','Longeron','Frame cross','Diagonal brace')):
            ob.hide_render=True
    for az in azimuths:
        p,d,route,direct=routes[az]
        if cadre=='context':
            rod(p-d*.75,p,.26,cyan,f'Generic outlet housing {az}')
            for q,w in zip(route,route[1:]):
                rod(q,w,RADIUS,cyan,f'Outboard envelope {az}')
            marker(route[-1],.145,bolt,f'Rail pickup proxy {az}')
        elif az in (45,225):
            rod(*direct,.05,pink,'Rejected straight route')
    if cadre=='cutaway':
        for ob in s.objects:
            if ob.name.startswith(('Generic outlet housing 135','Generic outlet housing 315','Outboard envelope 135','Outboard envelope 315','Rail pickup proxy 135','Rail pickup proxy 315')):
                ob.hide_render=True
    if cadre=='context':
        eye,aim=(1,-27,-14),(7.7,0,0)
    else:
        eye,aim=(8,-26,24),(7.7,0,0)
    cam.location=eye
    cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(out/(cadre+'.png'))
    bpy.ops.render.render(write_still=True)
