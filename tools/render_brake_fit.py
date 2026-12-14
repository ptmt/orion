"""Render one matched forebody review plate. Run in Blender, not system Python."""
import bpy
import sys
import math
from pathlib import Path
from mathutils import Vector

sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_brake_fit import config, rings, N

root=Path(sys.argv[sys.argv.index('--')+1])
root.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
s.timeline_markers.clear()  # Film markers would override the review camera.
s.render.engine='BLENDER_WORKBENCH'
s.render.resolution_x=960
s.render.resolution_y=480
s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGB'
s.render.film_transparent=False
s.display.shading.light='STUDIO'
s.display.shading.studio_light='paint.sl'
s.display.shading.color_type='MATERIAL'
s.display.shading.show_shadows=False
s.display.shading.show_cavity=True
s.display.shading.cavity_type='BOTH'
s.display.shading.background_type='WORLD'
s.world.color=(.030,.047,.063)
s.display.render_aa='16'
s.view_settings.view_transform='Standard'

for m in bpy.data.materials:
    if m.use_nodes:
        p=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if p:
            rgb=p.inputs['Base Color'].default_value[:3]
            m.diffuse_color=tuple(.07+.66*t for t in rgb)+(1,)

def material(name,rgb):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    return m

m_body=material('Brake study | provisional housing',(.10,.51,.73))
m_lip=material('Brake study | opening',(.026,.055,.092))
m_flow=material('Brake study | ideal plume envelope',(.95,.48,.085))

def rod(name,p,q,r,mat):
    dv=q-p
    bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r,depth=dv.length,location=(p+q)/2)
    ob=bpy.context.object
    ob.name=name
    ob.rotation_euler=dv.to_track_quat('Z','Y').to_euler()
    ob.data.materials.append(mat)
    return ob

def curve(name,pts,loop=False):
    c=bpy.data.curves.new(name,'CURVE')
    c.dimensions='3D'
    c.bevel_depth=.014
    c.bevel_resolution=1
    sp=c.splines.new('POLY')
    sp.points.add(len(pts)-1)
    for k,p in enumerate(pts):
        sp.points[k].co=(*p,1)
    sp.use_cyclic_u=loop
    ob=bpy.data.objects.new(name,c)
    s.collection.objects.link(ob)
    ob.data.materials.append(m_flow)
    return ob

def parts(p,d):
    items=[rod('Housing envelope',p-d*.75,p,.26,m_body),
           rod('Outlet marker',p,p+d*.022,.15,m_lip)]
    length=4
    vertices,_=rings(p,p+d*length,.15,.15+length*math.tan(math.radians(10)))
    for k in range(0,N,12):
        items.append(curve('Plume guide',[vertices[k],vertices[k+N]]))
    items.append(curve('Envelope section',vertices[N:],True))
    return items

bpy.ops.object.camera_add()
cam=bpy.context.object
cam.data.type='ORTHO'
cam.data.ortho_scale=19.8
s.camera=cam

for name,x,phi,c,r in [('face',-.85,45,0,2.7),('rim',2.25,45,35,3.7)]:
    proxy=[]
    for i in [0,180]:
        proxy.extend(parts(*config(x,phi+i,c,r)))
    for angle,eye,aim in [
        ('side',(1,-23,0),(1,0,0)),
        ('quarter',(-13,-20,-7),(1,0,0))]:
        cam.location=eye
        cam.rotation_euler=(Vector(aim)-cam.location).to_track_quat('-Z','Y').to_euler()
        s.render.filepath=str(root/(name+'-'+angle+'.png'))
        bpy.ops.render.render(write_still=True)
    for ob in proxy:
        bpy.data.objects.remove(ob,do_unlink=True)
