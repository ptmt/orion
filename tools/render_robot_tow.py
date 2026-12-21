"""Blender orthographic comparison at the radial-to-axial turn."""
import json
from math import pi, sqrt
from pathlib import Path

import bpy

out = Path(__file__).resolve().parents[1]/"docs/evidence/mission"
data = json.loads((out/"robot-tow.json").read_text())
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.render.resolution_x, scene.render.resolution_y = 1500, 680
scene.render.resolution_percentage = 100
scene.view_settings.view_transform = "Standard"
scene.world = bpy.data.worlds.new("Background")
scene.world.color = (.006,.014,.032)
shading = scene.display.shading
shading.light = "STUDIO"
shading.color_type = "OBJECT"
shading.show_specular_highlight = False
bpy.ops.object.camera_add(location=(0,0,10))
scene.camera = bpy.context.object
scene.camera.data.type = "ORTHO"
scene.camera.data.ortho_scale = 8.4
white = (.9,.95,1,1)
blue = (.42,.65,.92,1)


def label(x,y,string,size,color=white):
    bpy.ops.object.text_add(location=(x,y,.6))
    obj = bpy.context.object
    obj.data.body = string
    obj.data.size = size
    obj.data.align_x = "CENTER"
    obj.color = color


def bar(x,y,z,length,angle,color):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x,y,z), rotation=(0,0,angle))
    obj = bpy.context.object
    obj.dimensions = (length,.04,.02)
    obj.color = color


label(0,1.48,"ORION    /    Tow clearance at the first 90-degree turn",.26)
label(0,1.14,"0.60 m robot diameter     +     0.10 m radial guard per robot",.17,blue)
for center,spacing in zip((-2.7,0,2.7), sorted({r["spacing_m"] for r in data["trials"]})):
    x,y = center-.42,.39
    d = spacing/2
    gap = spacing/sqrt(2)-2*data["radius_m"]
    tint = (.94,.21,.10,1) if gap < 0 else (.06,.68,.52,1)
    bar(x+.72,y,-.55,1.44,0,blue)
    bar(x,y-.72,-.55,1.44,pi/2,blue)
    bar(x+d/2,y-d/2,-.45,d*sqrt(2),pi/4,white)
    for u,v in ((x+d,y),(x,y-d)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=data["radius_m"],
                                            depth=.02, location=(u,v,-.36))
        bpy.context.object.color = tint
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.30, location=(u,v,0))
        bpy.context.object.color = blue
        bpy.ops.object.shade_smooth()
    label(center,-1.34,f"{spacing:.2f} m along route",.20)
    label(center,-1.61,f"{abs(gap):.3f} m guard " + ("overlap" if gap < 0 else "gap"),.18,tint)
scene.render.filepath = str(out/"robot-tow.png")
bpy.ops.render.render(write_still=True)
