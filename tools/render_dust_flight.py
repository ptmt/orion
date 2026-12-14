"""Blender visual-wear demonstration driven by the flight ledger; not a damage solver."""
from pathlib import Path
import json
import sys
import bpy

folder=Path(sys.argv[sys.argv.index("--")+1])
ledger=json.loads((folder/"flight.json").read_text())
s=bpy.context.scene
s.frame_set(1)
camera=s.camera
assert camera.name.startswith("01 | Fore quarter")
materials={m.name for o in s.objects if o.type=="MESH" for m in o.data.materials if m}
assert "Graphite sectors" in materials
m=bpy.data.materials["Graphite sectors"]
nodes,links=m.node_tree.nodes,m.node_tree.links
bs=nodes.get("Principled BSDF")
shade=tuple(bs.inputs["Base Color"].default_value)
base_rough=bs.inputs["Roughness"].default_value
value=nodes.new("ShaderNodeValue")
value.label="Illustrative wear / normalized incident energy"
coord=nodes.new("ShaderNodeTexCoord")
tex=nodes.new("ShaderNodeTexVoronoi")
tex.inputs["Scale"].default_value=34
links.new(coord.outputs["Generated"],tex.inputs["Vector"])
th=nodes.new("ShaderNodeMath");th.operation="MULTIPLY"
links.new(value.outputs[0],th.inputs[0]);th.inputs[1].default_value=.31
pits=nodes.new("ShaderNodeMath");pits.operation="LESS_THAN"
links.new(tex.outputs["Distance"],pits.inputs[0]);links.new(th.outputs[0],pits.inputs[1])

noise=nodes.new("ShaderNodeTexNoise")
noise.inputs["Scale"].default_value=12
noise.inputs["Detail"].default_value=3
links.new(coord.outputs["Generated"],noise.inputs["Vector"])
weather=nodes.new("ShaderNodeMath");weather.operation="MULTIPLY"
links.new(noise.outputs["Fac"],weather.inputs[0]);links.new(value.outputs[0],weather.inputs[1])
patch=nodes.new("ShaderNodeMath");patch.operation="GREATER_THAN"
links.new(weather.outputs[0],patch.inputs[0]);patch.inputs[1].default_value=.53
strength=nodes.new("ShaderNodeMath");strength.operation="MULTIPLY_ADD"
links.new(patch.outputs[0],strength.inputs[0]);strength.inputs[1].default_value=.22
links.new(pits.outputs[0],strength.inputs[2])
mix=nodes.new("ShaderNodeMixRGB")
links.new(strength.outputs[0],mix.inputs[0]);mix.inputs[1].default_value=shade
mix.inputs[2].default_value=(.24,.185,.135,1)
links.new(mix.outputs[0],bs.inputs["Base Color"])
rough=nodes.new("ShaderNodeMath");rough.operation="MULTIPLY_ADD"
links.new(strength.outputs[0],rough.inputs[0]);rough.inputs[1].default_value=.22
rough.inputs[2].default_value=base_rough
links.new(rough.outputs[0],bs.inputs["Roughness"])
bump=nodes.new("ShaderNodeBump")
bump.invert=True
bump.inputs["Strength"].default_value=.22;bump.inputs["Distance"].default_value=.012
links.new(pits.outputs[0],bump.inputs["Height"])
if bs.inputs["Normal"].is_linked:
    previous=bs.inputs["Normal"].links[0].from_socket
    links.new(previous,bump.inputs["Normal"])
links.new(bump.outputs["Normal"],bs.inputs["Normal"])
s.name="Orion | Illustrative dust exposure timeline"
s.timeline_markers.clear()
s.frame_start,s.frame_end=1,241
s.render.fps=24
origin=ledger["elapsed_ship_years"]
for row in ledger["snapshots"]:
    frame=1+round(row["ship_years"]/origin*240)
    value.outputs[0].default_value=row["illustrative_wear_driver"]
    value.outputs[0].keyframe_insert("default_value",frame=frame)
    if row["marker"]!="Periodic sample":
        mark=s.timeline_markers.new(row["marker"],frame=frame)
        mark.camera=camera
s.render.resolution_x,s.render.resolution_y=2560,1440
s.render.resolution_percentage=100
s.render.use_border=True
s.render.use_crop_to_border=True
s.render.border_min_x,s.render.border_max_x=.1125,.5125
s.render.border_min_y,s.render.border_max_y=.1,.65
s.render.image_settings.file_format="PNG"
s.render.image_settings.color_mode="RGBA"
s.cycles.samples=48
s.cycles.use_denoising=False
for layer in s.view_layers:
    layer.cycles.use_denoising=False
for frame,name in ((1,"departure"),(121,"braking"),(241,"nominal-end")):
    s.frame_set(frame)
    s.render.filepath=str((folder/(name+".png")).resolve())
    bpy.ops.render.render(write_still=True)
s.frame_set(1)
s.render.filepath="//Orion-Dust-Flight-"
s["Scope"]="Illustrative wear driven by relative incoming energy; no calibrated damage, crater dimensions, dose, or survival."
bpy.ops.wm.save_as_mainfile(filepath=str((folder/"Orion-Dust-Flight.blend").resolve()),compress=True)
