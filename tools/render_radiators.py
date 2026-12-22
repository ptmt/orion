"""Install baked thermal materials in Orion.blend and render matched stills."""

import sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from radiator_light import PHASES, temperatures, rgb, WHITE

OUTPUT = ROOT / "docs/evidence/current"
CAMERA = "Thermal comparison"


def material(bank, phases):
    mat = bpy.data.materials.new(f"Thermal faces {bank}")
    mat.use_nodes = True
    mat.diffuse_color = (0.07, 0.08, 0.09, 1)
    tree = mat.node_tree
    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (0.064, 0.074, 0.084, 1)
    bs.inputs["Roughness"].default_value = 0.62
    bs.inputs["Metallic"].default_value = 0.15

    def node(kind, label, x, y):
        item = tree.nodes.new("ShaderNode" + kind)
        item.label = label
        item.location = (x, y)
        return item

    def math(mode, label, x, y, socket, value):
        m = node("Math", label, x, y)
        m.operation = mode
        tree.links.new(socket, m.inputs[0])
        m.inputs[1].default_value = value
        return m.outputs[0]

    coords = node("TexCoord", "Ship coordinates", -1360, 0)
    axis = node("SeparateXYZ", "Metres", -1150, 0)
    tree.links.new(coords.outputs["Object"], axis.inputs[0])
    offset = math("SUBTRACT", "Forward edge", -940, 0, axis.outputs["X"], 81.15)
    fraction = math("DIVIDE", "Along blade", -710, 100, offset, 110.2 - 81.15)
    pitch = math("FLOORED_MODULO", "Seven panels", -710, -160, offset, 4.15)
    face = math("GREATER_THAN", "1.1% dark joints", -485, -210, pitch, 0.011 * 4.15)
    bump = node("Bump", "Flush joints", -245, -170)
    bump.inputs["Distance"].default_value = 0.006
    bump.inputs["Strength"].default_value = 0.35
    tree.links.new(face, bump.inputs["Height"])
    tree.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
    ramp = node("ValToRGB", "Planck × CIE 1931  /  linear RGB", -465, 150)
    ramp.width = 300
    tree.links.new(fraction, ramp.inputs["Fac"])
    colors = ramp.color_ramp.elements
    for i in range(1, 16):
        colors.new(i / 16)
    for frame, phase in enumerate(phases, 1):
        active = frame != 3 or bank == "A"
        for el in colors:
            temp = phase["peak_K"] + (phase["tip_K"] - phase["peak_K"]) * el.position
            el.color = (*rgb(temp), 1) if active else (0, 0, 0, 1)
            el.keyframe_insert(data_path="color", frame=frame)
    tree.links.new(ramp.outputs[0], bs.inputs["Emission Color"])
    tree.links.new(face, bs.inputs["Emission Strength"])
    return mat


def install(scene):
    if CAMERA in bpy.data.objects:
        raise ValueError("Thermal rig already installed.")
    phases = temperatures()
    banks = [material(tag, phases) for tag in "AB"]
    for i in range(8):
        mesh = bpy.data.objects[f"Radiator fin {i+1}"].data
        assert len(mesh.polygons) == 6
        mesh.materials.append(banks[i % 2])
        for poly in mesh.polygons:
            if poly.area > 100:
                poly.material_index = len(mesh.materials) - 1
        assert sum(p.material_index > 0 for p in mesh.polygons) == 2
    cam = bpy.data.objects.new(CAMERA, bpy.data.cameras.new(CAMERA))
    scene.collection.objects.link(cam)
    cam.location = (216, -108, 69)
    cam.rotation_euler = (
        (Vector((66, 0, 0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.rotation_euler.rotate_axis("Z", -0.29)
    cam.data.lens = 76
    cam.data.clip_end = 1000
    scene.camera = cam
    for obj in scene.collection.objects:
        if obj.type == "LIGHT" and obj.data.type == "SUN":
            obj.data.energy *= 0.5
    for area in bpy.context.screen.areas:
        if area.type == "VIEW_3D":
            area.spaces.active.region_3d.view_perspective = "CAMERA"
    scene.frame_start = 1
    scene.frame_end = 3
    for frame, (tag, row) in enumerate(zip(PHASES, phases), 1):
        scene.timeline_markers.new(f"{tag} | {row['peak_K']:.0f} K", frame=frame)
    scene["Thermal scale cd/m2"] = WHITE
    scene["Thermal study"] = (
        "Frames 1 departure, 2 coast, 3 braking on bank A. See docs/hot-return.md."
    )
    scene.render.resolution_x = 2880
    scene.render.resolution_y = 1180
    scene.render.resolution_percentage = 100
    scene.render.filepath = "//Thermal-"
    scene.cycles.samples = 80
    scene.cycles.adaptive_min_samples = 8
    scene.cycles.adaptive_threshold = 0.016
    scene.cycles.use_animated_seed = False
    scene.frame_set(1)


def render(scene, draft):
    if draft:
        scene.render.resolution_percentage = 36
        scene.cycles.samples = 4
        scene.cycles.adaptive_min_samples = 2
    for frame, (name, phase) in enumerate(zip(PHASES, temperatures(), strict=True), 1):
        scene.frame_set(frame)
        for bank in "AB":
            ramp = (
                bpy.data.materials["Thermal faces " + bank]
                .node_tree.nodes["Color Ramp"]
                .color_ramp
            )
            for el in ramp.elements:
                t = phase["peak_K"] + (phase["tip_K"] - phase["peak_K"]) * el.position
                expected = (0, 0, 0) if frame == 3 and bank == "B" else rgb(t)
                assert all(
                    abs(a - b) < max(1e-12, b * 1e-5)
                    for a, b in zip(el.color, expected)
                ), (frame, bank, t)
        path = Path("/tmp") if draft else OUTPUT
        scene.render.filepath = str(path / ("Orion-" + name.lower() + ".png"))
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    scene = bpy.context.scene
    if CAMERA not in bpy.data.objects:
        install(scene)
    render(scene, "--draft" in sys.argv)
