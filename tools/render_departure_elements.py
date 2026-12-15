"""Render animatic elements; the source Blender shot is not modified."""
import sys, math
from pathlib import Path
import bpy
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
s=bpy.context.scene
mode=sys.argv[sys.argv.index('--')+2]
if mode=='earth':
    s.frame_set(72)
    ship=[ob for c in s.collection.children if c.name[:2] in ('01','02','03','04','05','06') for ob in c.all_objects]
    for o in ship: o.hide_render=True
    s.render.resolution_x,s.render.resolution_y=1000,564
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    s.render.film_transparent=False
    s.cycles.samples=28
    s.cycles.use_denoising=False
    s.render.filepath=str(out/'earth.png')
    bpy.ops.render.render(write_still=True)

elif mode=='shield':
    keep={o.name for c in s.collection.children if c.name.startswith('01') for o in list(c.all_objects) if o}
    for o in list(s.objects):
        if o.name not in keep:
            bpy.data.objects.remove(o,do_unlink=True)
    bpy.ops.object.camera_add(location=(-12,0,1.27))
    cam=bpy.context.object
    cam.rotation_euler=Vector((1,0,-.045)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=18
    cam.data.sensor_width=36
    cam.data.clip_end=300
    s.camera=cam
    s.render.engine='BLENDER_WORKBENCH'
    s.render.film_transparent=True
    s.render.resolution_x,s.render.resolution_y=960,540
    s.view_settings.view_transform='Standard'
    sh=s.display.shading
    sh.light='STUDIO'
    sh.background_type='WORLD'
    sh.color_type='SINGLE'
    sh.single_color=(.17,.23,.29)
    sh.show_cavity=True
    sh.cavity_type='BOTH'
    sh.show_shadows=True
    s.render.filepath=str(out/'shield.png')
    bpy.ops.render.render(write_still=True)

elif mode=='cabin':
    bpy.ops.object.camera_add()
    cam=bpy.context.object
    s.camera=cam
    s.render.engine='BLENDER_WORKBENCH'
    s.render.film_transparent=True
    s.render.resolution_x,s.render.resolution_y=960,540
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    s.view_settings.view_transform='Standard'
    sh=s.display.shading
    sh.light='STUDIO'
    sh.background_type='WORLD'
    sh.show_cavity=True
    sh.cavity_type='BOTH'
    # From this point the cockpit is an independent previs set, not the vehicle interior design.
    for o in list(s.objects):
        if o!=cam:
            bpy.data.objects.remove(o,do_unlink=True)
    cam.location=(0,-4,1.45)
    cam.rotation_euler=Vector((0,1,0)).to_track_quat('-Z','Y').to_euler()
    cam.data.lens=24
    sh.color_type='OBJECT'
    sh.show_shadows=False
    dark=(.030,.052,.072)
    steel=(.105,.157,.182)
    trim=(.22,.259,.26)
    blue=(.24,.64,.73)
    amber=(.91,.54,.24)
    def cube(name,loc,dimensions,col,bevel=.03,angle=0):
        bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
        ob=bpy.context.object
        ob.name=name
        ob.dimensions=dimensions
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        ob.rotation_euler.y=angle
        ob.color=(*col,1)
        if bevel:
            m=ob.modifiers.new('Edges','BEVEL');m.width=bevel;m.segments=2
        return ob
    def quad(name,a,b,c,d,col):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([a,b,c,d],[],[(0,1,2,3)])
        mesh.update()
        ob=bpy.data.objects.new(name,mesh)
        s.collection.objects.link(ob)
        ob.color=(*col,1)
    def beam(name,a,b,width,col):
        a,b=Vector(a),Vector(b)
        ob=cube(name,(a+b)/2,(width,width,(b-a).length),col,.018)
        ob.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler()
        return ob
    def set_view(side):
        for o in list(s.objects):
            if o!=cam: bpy.data.objects.remove(o,do_unlink=True)
        if side:
            poly=[(-2.01,.80),(-2.19,1.21),(-1.91,2.52),(1.62,2.61),(2.14,2.15),(2.01,.84)]
        else:
            poly=[(-1.85,.86),(-2.18,1.34),(-1.78,2.63),(1.78,2.63),(2.18,1.34),(1.85,.86)]
        ext=[(-8,-5),(-8,1.25),(-8,7),(8,7),(8,1.25),(8,-5)]
        for j in range(len(poly)):
            k=(j+1)%len(poly)
            a,b=poly[j],poly[k]
            ex,ey=ext[j],ext[k]
            quad('Pressure wall silhouette',(a[0],.05,a[1]),(ex[0],.05,ex[1]),(ey[0],.05,ey[1]),(b[0],.05,b[1]),dark)
            beam('Viewport rim',(a[0],-.08,a[1]),(b[0],-.08,b[1]),.14,steel)
        if side:
            beam('Side viewport reinforcement',(.53,-.11,.86),(.36,-.11,2.55),.14,steel)
            cube('Window sill',(.07,-.24,.80),(4.1,.35,.13),trim,.05)
            for i in range(12):
                cube('Sill fastener',(-1.85+i*.35,-.43,.814),(.027,.027,.027),trim,.005)
        else:
            cube('Fore console', (0,-.62,.76),(4.6,.59,.22),steel,.05)
            cube('Aux monitor case',(-1.11,-.94,.97),(.97,.09,.43),dark,.055)
            cube('Aux monitor screen',(-1.11,-.998,.97),(.84,.018,.32),(.045,.15,.19),.022)
            cube('Pilot display case',(1.18,-.9,.95),(.83,.10,.39),dark,.05)
            cube('Pilot display',(1.18,-.968,.95),(.7,.018,.27),(.055,.105,.15),.015)
            for i in range(6):
                cube('Locked key',(0.13+i*.11,-.98,.805),(.053,.03,.044),amber if i==0 else blue,.008)
            beam('Central sight bar',(0,-.07,2.63),(0,-.07,2.41),.042,trim)
        s.render.filepath=str(out/('port-cabin.png' if side else 'forward-cabin.png'))
        bpy.ops.render.render(write_still=True)
    set_view(False)
    set_view(True)
else: raise ValueError(mode)
