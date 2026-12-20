"""Light the measured engineering meshes without replacing the flight hardware."""

from mathutils import Vector
import bpy
from .finishes import coat


def plate(scene, camera, root):
    scene.render.engine = "CYCLES"
    scene.cycles.samples = 8
    scene.cycles.max_bounces = 3
    scene.cycles.use_denoising = True
    scene.world.use_nodes = True
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (
        0.035,
        0.055,
        0.095,
        1,
    )
    camera.data.type = "PERSP"
    camera.data.lens = 48
    camera.data.clip_end = 2000
    camera.location = (-61, -102, 42)
    camera.rotation_euler = (
        (Vector((42, 0, 0)) - camera.location).to_track_quat("-Z", "Y").to_euler()
    )
    materials = {}
    for obj in list(scene.collection.objects):
        if obj.type != "MESH":
            continue
        color = tuple(obj.color[:3])
        if obj.name.startswith("Working fluid"):
            color = (0.21, 0.38, 0.45) if obj.name.endswith("A") else (0.11, 0.23, 0.29)
        if obj.name == "Warm panel":
            color = (0.68, 0.7, 0.72)
        if color not in materials:
            mat = bpy.data.materials.new("Mission finish")
            mat.use_nodes = True
            coat(mat.name, color, 0.52, 0.33, 28, 0.002, 0.14)
            materials[color] = mat
        obj.data.materials.append(materials[color])
        for poly in obj.data.polygons:
            poly.use_smooth = len(poly.vertices) == 4 and not obj.name.startswith(
                "Radiator fin"
            )
    for energy, color, source in [
        (7, (1, 0.88, 0.72), (-1, -0.3, 1)),
        (2, (0.47, 0.72, 1), (0.2, -1, -0.5)),
    ]:
        lamp = bpy.data.lights.new("Sunlight" if energy == 7 else "Earth bounce", "SUN")
        lamp.energy = energy
        lamp.color = color
        obj = bpy.data.objects.new(lamp.name, lamp)
        scene.collection.objects.link(obj)
        obj.rotation_euler = Vector(source).to_track_quat("Z", "Y").to_euler()
    # Same Pacific photograph as the wide-orbit shot.
    bpy.ops.mesh.primitive_plane_add()
    plate = bpy.context.object
    plate.parent = camera
    plate.location = (0, -55, -800)
    plate.scale = (310, 206, 1)
    plate.visible_shadow = plate.visible_diffuse = plate.visible_glossy = False
    mat = bpy.data.materials.new("ISS036-E-036601")
    mat.use_nodes = True
    tree = mat.node_tree
    tex = tree.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str(root / "references/iss036e036601.jpg"))
    emission = tree.nodes.new("ShaderNodeEmission")
    emission.inputs["Strength"].default_value = 0.55
    tree.links.new(tex.outputs[0], emission.inputs[0])
    tree.links.new(emission.outputs[0], tree.nodes["Material Output"].inputs[0])
    plate.data.materials.append(mat)
