"""Install the measured geometry in a separate Blender file and render matched views."""

import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from probe_generators import ROOT, OUT, SCENE, LENGTH, assembly

DRAFT = "--draft" in sys.argv
TARGET = Path("/tmp") if DRAFT else OUT


def material(name, color, stripes=False):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    tree = m.node_tree
    bs = tree.nodes["Principled BSDF"]
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Roughness"].default_value = 0.38
    bs.inputs["Metallic"].default_value = 0.35
    bs.inputs["Emission Color"].default_value = (*color, 1)
    bs.inputs["Emission Strength"].default_value = 0.18
    if stripes:
        split = tree.nodes.new("ShaderNodeSeparateXYZ")
        links = tree.links
        links.new(
            tree.nodes.new("ShaderNodeTexCoord").outputs["Generated"], split.inputs[0]
        )

        def op(kind, socket, value):
            node = tree.nodes.new("ShaderNodeMath")
            node.operation = kind
            links.new(socket, node.inputs[0])
            node.inputs[1].default_value = value
            return node.outputs[0]

        mask = op(
            "LESS_THAN", op("FRACT", op("MULTIPLY", split.outputs[0], 14), 0), 0.06
        )
        mix = tree.nodes.new("ShaderNodeMixRGB")
        mix.inputs[1].default_value = (*color, 1)
        mix.inputs[2].default_value = (0.014, 0.028, 0.052, 1)
        links.new(mask, mix.inputs[0])
        links.new(mix.outputs[0], bs.inputs["Base Color"])
        links.new(mix.outputs[0], bs.inputs["Emission Color"])
    return m


def install(s):
    panels = []
    for bank, color in [("A", (0.025, 0.96, 0.53)), ("B", (0.56, 0.19, 1))]:
        root = bpy.data.collections.new(f"Generator {bank}   /   100 kW")
        s.collection.children.link(root)
        body = material(bank + " module", color)
        face = material(bank + " panel", color, True)
        trim = material(
            bank + " control panel", tuple(0.45 + 0.55 * v for v in color), True
        )
        for label in ("Plant and feeders", "Cooling circuits", "Radiator panels"):
            group = bpy.data.collections.new(f"{bank}   {label}")
            root.children.link(group)
            if label == "Radiator panels":
                panels.append(group)
        plant, loops, surfaces = root.children
        for name, verts, faces in assembly(LENGTH):
            if name[0] != bank:
                continue
            kind = name.split()[1]
            data = bpy.data.meshes.new(name)
            data.from_pydata(verts, [], faces)
            obj = bpy.data.objects.new(name, data)
            if kind in ("panel", "trim"):
                surfaces.objects.link(obj)
                data.materials.append(trim if kind == "trim" else face)
            else:
                (loops if kind in ("main", "local") else plant).objects.link(obj)
                data.materials.append(body)
                for f in list(data.polygons)[2:]:
                    f.use_smooth = True
            if kind in ("plant", "trim", "panel"):
                bevel = obj.modifiers.new("Edge relief", "BEVEL")
                bevel.width = 0.05 if kind == "plant" else 0.009
                bevel.segments = 3
    return panels


def main():
    if Path(bpy.data.filepath).resolve() != SCENE:
        raise ValueError(f"Open {SCENE}")
    s = bpy.context.scene
    panels = install(s)
    s.frame_set(2)
    s.render.engine = "CYCLES"
    s.cycles.samples = 3 if DRAFT else 14
    s.cycles.adaptive_min_samples = 2 if DRAFT else 5
    s.cycles.max_bounces = 3
    s.cycles.use_denoising = True
    s.render.resolution_percentage = 42 if DRAFT else 100
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.render.film_transparent = True
    for ob in s.collection.objects:
        if ob.type == "LIGHT" and ob.data.type == "SUN":
            ob.data.energy *= 1.65

    def camera(name, target, offset, scale):
        data = bpy.data.cameras.new(name)
        data.type = "ORTHO"
        data.ortho_scale = scale
        data.clip_end = 500
        cam = bpy.data.objects.new(name, data)
        s.collection.objects.link(cam)
        cam.location = Vector(target) + Vector(offset)
        cam.rotation_euler = (-Vector(offset)).to_track_quat("-Z", "Y").to_euler()
        return cam

    profile = camera("Power profile", (57.5, 0, 0), (0, -130, 0), 121)
    detail = camera("Power detail", (10.4, 0, 0), (-13, -60, 4), 25)

    def shoot(cam, name, w, h):
        s.camera = cam
        s.render.resolution_x, s.render.resolution_y = w, h
        s.render.filepath = str(TARGET / ("generator-" + name + ".png"))
        bpy.ops.render.render(write_still=True)

    shoot(profile, "profile", 2560, 480)
    shoot(detail, "banks", 1280, 1120)
    for group in panels:
        group.hide_render = True
    shoot(detail, "modules", 1280, 1120)
    for group in panels:
        group.hide_render = False
    if not DRAFT:
        s.render.filepath = "//Generator-"
        s.render.film_transparent = False
        for area in bpy.context.screen.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(
            filepath=str(ROOT / "models/current/Orion-Power.blend"), compress=True
        )


if __name__ == "__main__":
    main()
