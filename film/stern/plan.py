"""Orthographic vehicle layer for the flight display, from the film geometry."""

from pathlib import Path
import bpy
from mathutils import Vector

out = Path(__file__).resolve().parents[2] / "renders/stern/long"
scene = bpy.context.scene
scene.frame_set(1)
camera = scene.camera
camera.animation_data_clear()
camera.location = (57.5, 0, 170)
camera.rotation_euler = (0, 0, 0)
camera.data.type = "ORTHO"
camera.data.ortho_scale = 118
# Diffuse inspection lighting keeps the vehicle readable at instrument scale.
for ob in scene.objects:
    if ob.type == "LIGHT":
        ob.hide_render = True
for direction, energy in [((-0.2, 0.75, 0.9), 2.45), ((0.2, -0.5, 0.4), 0.47)]:
    data = bpy.data.lights.new("Inspection", "SUN")
    data.energy, data.angle = energy, 0.22
    sun = bpy.data.objects.new("Inspection", data)
    scene.collection.objects.link(sun)
    sun.rotation_euler = Vector(direction).to_track_quat("Z", "Y").to_euler()
scene.view_settings.exposure = 0.25
scene.render.use_motion_blur = False
scene.cycles.samples = 8
scene.cycles.device = "CPU"
scene.render.resolution_x, scene.render.resolution_y = 2360, 440
scene.render.image_settings.media_type = "IMAGE"
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.render.image_settings.color_depth = "8"
scene.render.filepath = str(out / "plan.png")
bpy.ops.render.render(write_still=True)
